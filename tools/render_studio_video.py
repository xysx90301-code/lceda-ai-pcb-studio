"""Portable 76.8s 1080p 30fps Industrial White-Studio PBR Video Renderer (Studio V3).

Features:
  - 100% original procedural 125 BPM soundtrack & tactile hardware foley via Python DSP (zero copyrighted MP3 dependencies).
  - Headless Chromium / Chrome CDP deterministic frame capture piped directly into FFmpeg (H.264 CRF 17 + AAC 48kHz stereo).
  - Fully portable relative paths (Windows / macOS / Linux).

Usage:
  python tools/render_studio_video.py --out out_render/BREATH_555_Matrix_Studio_V3.mp4
"""
from __future__ import annotations

import argparse
import base64
import functools
import http.server
import json
import math
import os
import shutil
import socket
import socketserver
import struct
import subprocess
import tempfile
import threading
import time
import urllib.request
import wave
from pathlib import Path

import imageio_ffmpeg
import numpy as np
from scipy.signal import butter, lfilter

ROOT = Path(__file__).resolve().parents[1]
STUDIO_DIR = ROOT / "studio"
DURATION = 76.80  # 40 bars @ 125 BPM
FPS = 30
TOTAL_FRAMES = int(round(DURATION * FPS))


def find_chrome(override: str | None = None) -> str:
    if override and Path(override).is_file():
        return override
    candidates = [
        shutil.which("google-chrome"),
        shutil.which("chromium"),
        shutil.which("chromium-browser"),
        shutil.which("chrome"),
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
        "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    ]
    for c in candidates:
        if c and Path(c).is_file():
            return c
    raise FileNotFoundError("Chrome/Chromium executable not found. Pass --chrome <path>.")


def compose_studio_v3_audio(wav_path: Path) -> None:
    """Synthesize 100% original 76.8s 125-BPM Rhodes/Kalimba groove + DSP hardware foley."""
    sr = 48000
    n = int(round(DURATION * sr))
    beat = 60.0 / 125.0
    bar = beat * 4.0
    rng = np.random.default_rng(20261225)

    bgm = np.zeros((n, 2), dtype=np.float64)
    sfx = np.zeros((n, 2), dtype=np.float64)

    def midi_hz(m: float) -> float:
        return 440.0 * (2.0 ** ((m - 69.0) / 12.0))

    def add_buf(target: np.ndarray, t0: float, sig: np.ndarray, gain: float = 1.0, pan: float = 0.5) -> None:
        i0 = int(round(t0 * sr))
        if i0 >= n or i0 < 0:
            return
        i1 = min(n, i0 + len(sig))
        if i1 <= i0:
            return
        seg = sig[: i1 - i0] * gain
        if seg.ndim == 1:
            target[i0:i1, 0] += seg * math.sqrt(max(0.0, 1.0 - pan))
            target[i0:i1, 1] += seg * math.sqrt(max(0.0, pan))
        else:
            target[i0:i1, 0] += seg[:, 0]
            target[i0:i1, 1] += seg[:, 1]

    def make_kick() -> np.ndarray:
        L = int(0.32 * sr)
        tt = np.arange(L) / sr
        f_inst = 46.0 + 115.0 * np.exp(-tt / 0.028)
        ph = 2.0 * np.pi * np.cumsum(f_inst) / sr
        body = np.sin(ph) * np.exp(-tt / 0.115)
        click = np.sin(2.0 * np.pi * 1650.0 * tt) * np.exp(-tt / 0.0035) * 0.35
        return np.tanh((body + click) * 1.45) * 0.78

    def make_rim() -> np.ndarray:
        L = int(0.14 * sr)
        tt = np.arange(L) / sr
        wood = (np.sin(2 * np.pi * 410 * tt) + 0.55 * np.sin(2 * np.pi * 960 * tt)) * np.exp(-tt / 0.014)
        b, a = butter(2, [1400 / (sr / 2), 6800 / (sr / 2)], btype="band")
        nz = lfilter(b, a, rng.standard_normal(L)) * np.exp(-tt / 0.032) * 0.65
        return (wood * 0.55 + nz) * 0.85

    def make_hat(closed: bool = True) -> np.ndarray:
        L = int((0.065 if closed else 0.22) * sr)
        tt = np.arange(L) / sr
        b, a = butter(3, 6200 / (sr / 2), btype="high")
        nz = lfilter(b, a, rng.standard_normal(L))
        return nz * np.exp(-tt / (0.015 if closed else 0.072)) * (0.42 if closed else 0.52)

    def make_rhodes(midi_note: float, dur_s: float = 1.65) -> np.ndarray:
        L = int(dur_s * sr)
        tt = np.arange(L) / sr
        f0 = midi_hz(midi_note)
        mod = np.sin(2.0 * np.pi * f0 * 2.0 * tt) * (1.8 * np.exp(-tt / 0.12) + 0.25)
        car = np.sin(2.0 * np.pi * f0 * tt + mod)
        bell = np.sin(2.0 * np.pi * f0 * 3.0 * tt) * np.exp(-tt / 0.08) * 0.16
        env = np.minimum(1.0, tt / 0.008) * np.exp(-tt / 0.95)
        fo = int(0.06 * sr)
        if fo < L:
            env[-fo:] *= np.linspace(1.0, 0.0, fo)
        return (car + bell) * env * 0.22

    def make_pluck(midi_note: float, dur_s: float = 0.38) -> np.ndarray:
        L = int(dur_s * sr)
        tt = np.arange(L) / sr
        f0 = midi_hz(midi_note)
        sig = np.sin(2 * np.pi * f0 * tt) + 0.28 * np.sin(2 * np.pi * f0 * 2 * tt) * np.exp(-tt / 0.05)
        return sig * np.minimum(1.0, tt / 0.003) * np.exp(-tt / 0.11) * 0.28

    def make_bass(midi_note: float, dur_s: float = 0.92) -> np.ndarray:
        L = int(dur_s * sr)
        tt = np.arange(L) / sr
        f0 = midi_hz(midi_note)
        raw = np.sin(2 * np.pi * f0 * tt) + 0.35 * np.sin(2 * np.pi * f0 * 2 * tt)
        env = np.minimum(1.0, tt / 0.012) * np.exp(-tt / 0.65)
        return np.tanh(raw * 1.15) * env * 0.42

    def make_switch_snap() -> np.ndarray:
        L = int(0.09 * sr)
        tt = np.arange(L) / sr
        c1 = np.sin(2 * np.pi * 2800 * tt) * np.exp(-tt / 0.0025) + rng.standard_normal(L) * np.exp(-tt / 0.004) * 0.6
        c2 = np.roll(np.sin(2 * np.pi * 1950 * tt) * np.exp(-tt / 0.004) * 1.2, int(0.022 * sr))
        c2[: int(0.022 * sr)] = 0
        return (c1 + c2) * 0.85

    def make_knob_tick(pitch: float = 1.0) -> np.ndarray:
        L = int(0.045 * sr)
        tt = np.arange(L) / sr
        return (np.sin(2 * np.pi * 2100 * pitch * tt) + 0.5 * np.sin(2 * np.pi * 4300 * pitch * tt)) * np.exp(-tt / 0.0045) * 0.65

    def make_drc_alert() -> np.ndarray:
        L = int(0.68 * sr)
        out = np.zeros(L)
        for t0, dur, f in [(0.0, 0.08, 1046.5), (0.14, 0.08, 1046.5), (0.28, 0.24, 784.0)]:
            i0, ln = int(t0 * sr), int(dur * sr)
            tt = np.arange(ln) / sr
            env = np.minimum(1, tt / 0.006) * np.minimum(1, (dur - tt) / 0.012)
            out[i0 : i0 + ln] += np.sin(2 * np.pi * f * tt) * env * 0.45
        return out

    def make_dsp_whoosh(dur_s: float = 0.55) -> np.ndarray:
        L = int(dur_s * sr)
        tt = np.arange(L) / sr
        b, a = butter(2, [280 / (sr / 2), 2600 / (sr / 2)], btype="band")
        nz = lfilter(b, a, rng.standard_normal(L))
        env = np.sin(np.pi * tt / dur_s) ** 1.6
        return nz * env * 0.55

    def make_dsp_chime() -> np.ndarray:
        L = int(0.9 * sr)
        tt = np.arange(L) / sr
        return (np.sin(2 * np.pi * 1046.5 * tt) + 0.5 * np.sin(2 * np.pi * 1568.0 * tt)) * np.exp(-tt / 0.28) * 0.35

    def make_dsp_impact() -> np.ndarray:
        L = int(0.65 * sr)
        tt = np.arange(L) / sr
        f = 38.0 + 95.0 * np.exp(-tt / 0.035)
        ph = 2 * np.pi * np.cumsum(f) / sr
        return np.tanh(np.sin(ph) * np.exp(-tt / 0.18) * 1.6) * 0.78

    kick, rim = make_kick(), make_rim()
    hat_c, hat_o = make_hat(True), make_hat(False)
    sw_snap, drc_beep = make_switch_snap(), make_drc_alert()
    whoosh, chime, impact = make_dsp_whoosh(), make_dsp_chime(), make_dsp_impact()

    chords = [
        (41, [53, 57, 60, 64, 67]),
        (40, [52, 55, 59, 62, 67]),
        (38, [50, 53, 57, 60, 64]),
        (36, [48, 52, 55, 59, 62]),
    ]
    arp_scale = [60, 62, 64, 67, 69, 72, 74, 76]

    for b_idx in range(40):
        t_bar = b_idx * bar
        root, notes = chords[b_idx % 4]
        is_intro = b_idx == 0
        is_drop = 1 <= b_idx <= 2
        is_cad = 3 <= b_idx <= 17
        is_heal = 18 <= b_idx <= 21
        is_xray = 22 <= b_idx <= 25
        is_macro = 26 <= b_idx <= 30
        is_color = 31 <= b_idx <= 34
        is_fin = b_idx >= 35

        if not is_intro:
            cg = 0.62 if is_heal else (0.88 if is_color else 0.76)
            for k, mn in enumerate(notes):
                pan_n = 0.25 + (k / max(1, len(notes) - 1)) * 0.50
                add_buf(bgm, t_bar, make_rhodes(mn, 1.55 if not is_fin else 1.85), cg, pan_n)
                if not is_fin and not is_heal:
                    add_buf(bgm, t_bar + beat * 2.5, make_rhodes(mn, 0.72), cg * 0.60, 1.0 - pan_n)
        else:
            for k, mn in enumerate(notes[:3]):
                add_buf(bgm, t_bar + 0.05, make_rhodes(mn, 1.75), 0.44, 0.35 + k * 0.15)

        if not is_intro and b_idx < 38:
            bg = 0.45 if is_heal else (0.95 if (is_drop or is_xray or is_color) else 0.72)
            add_buf(bgm, t_bar, make_bass(root, 0.90), bg, 0.50)
            if is_drop or is_xray or is_color or is_cad:
                add_buf(bgm, t_bar + beat * 2.5, make_bass(root + 7 if b_idx % 2 else root, 0.62), bg * 0.78, 0.50)

            kg = 0.92 if (is_drop or is_xray or is_color) else (0.55 if is_heal else 0.78)
            add_buf(bgm, t_bar, kick, kg, 0.50)
            add_buf(bgm, t_bar + beat * 2.0, kick, kg * 0.92, 0.50)
            if not is_heal and not is_macro:
                add_buf(bgm, t_bar + beat * 3.5, kick, kg * 0.65, 0.50)
            rg = 0.52 if is_macro else 0.76
            add_buf(bgm, t_bar + beat * 1.0, rim, rg, 0.56)
            add_buf(bgm, t_bar + beat * 3.0, rim, rg, 0.44)
            for s16 in range(16):
                if is_heal and s16 % 4 != 0:
                    continue
                if s16 % 2 == 0 or (s16 in (3, 7, 11, 15) and not is_macro):
                    is_open = s16 == 14 and (is_drop or is_color)
                    hg = (0.36 if s16 % 4 == 2 else 0.20) * (0.65 if is_macro else 1.0)
                    add_buf(bgm, t_bar + s16 * (beat / 4.0), hat_o if is_open else hat_c, hg, 0.36 if s16 % 2 == 0 else 0.64)
        elif is_intro:
            for q in range(4):
                add_buf(bgm, t_bar + q * beat, hat_c, 0.22, 0.50)

        if is_cad or is_xray or is_color:
            pat = [0, 2, 4, 5, 4, 2, 3, 6]
            for e8 in range(8):
                mn = arp_scale[(pat[e8] + (b_idx % 3)) % len(arp_scale)]
                add_buf(bgm, t_bar + e8 * (beat * 0.5), make_pluck(mn, 0.32), 0.32 if is_cad else 0.42, 0.32 + (e8 % 4) * 0.12)

    for k, mn in enumerate([48, 55, 60, 64, 67, 71, 74]):
        add_buf(bgm, 38 * bar, make_rhodes(mn, 3.6), 0.65, 0.20 + k * 0.10)

    # Key storyboard hardware cues
    add_buf(sfx, 1.88, sw_snap, 0.92, 0.50)
    add_buf(sfx, 1.93, chime, 0.36, 0.50)
    add_buf(sfx, 4.55, whoosh, 0.42, 0.35)
    add_buf(sfx, 14.35, whoosh, 0.34, 0.50)
    add_buf(sfx, 21.00, chime, 0.44, 0.65)
    for i in range(28):
        add_buf(sfx, 22.8 + i * 0.16, make_pluck(arp_scale[i % len(arp_scale)], 0.18), 0.22, 0.28 + (i % 5) * 0.11)
    add_buf(sfx, 34.55, drc_beep, 0.68, 0.55)
    add_buf(sfx, 36.60, whoosh, 0.42, 0.50)
    add_buf(sfx, 40.72, chime, 0.50, 0.55)
    add_buf(sfx, 45.20, whoosh, 0.48, 0.50)
    add_buf(sfx, 50.02, impact, 0.72, 0.50)
    for i in range(9):
        add_buf(sfx, 54.15 + i * 0.36, make_knob_tick(0.88 + i * 0.07), 0.56, 0.42)
    add_buf(sfx, 58.42, whoosh, 0.44, 0.50)
    for i, mn in enumerate([64, 67, 71, 72]):
        add_buf(sfx, 60.8 + i * 1.6, make_pluck(mn + 12, 0.55), 0.42, 0.30 + i * 0.14)
    add_buf(sfx, 71.25, chime, 0.45, 0.50)

    t = np.arange(n, dtype=np.float64) / sr
    duck = 1.0 - 0.52 * np.exp(-((t - 50.05) / 0.22) ** 2)
    fade_in = np.minimum(1.0, t / 0.06)
    fade_out = np.where(t > 72.2, np.clip((DURATION - t) / 4.6, 0.0, 1.0) ** 0.9, 1.0)

    bgm_rms = math.sqrt(float(np.mean(bgm[int(6 * sr) : int(68 * sr)] ** 2)) + 1e-12)
    bgm *= (10.0 ** (-18.5 / 20.0)) / bgm_rms
    mix = (bgm * duck[:, None] + sfx * 0.58) * fade_in[:, None] * fade_out[:, None]

    b_sub, a_sub = butter(2, 28 / (sr / 2), btype="high")
    mix = np.column_stack([lfilter(b_sub, a_sub, mix[:, 0]), lfilter(b_sub, a_sub, mix[:, 1])])
    mix = np.tanh(mix * 1.15) * 0.87

    with wave.open(str(wav_path), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes((mix * 32767.0).astype(np.int16).tobytes())


class QuietHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, format: str, *args) -> None:
        pass


class SimpleCDP:
    def __init__(self, ws_url: str):
        rest = ws_url.split("ws://", 1)[1]
        host_port, path = rest.split("/", 1)
        host, port = host_port.split(":")
        self.sock = socket.create_connection((host, int(port)), timeout=30)
        key = base64.b64encode(os.urandom(16)).decode()
        self.sock.sendall(
            (
                f"GET /{path} HTTP/1.1\r\nHost: {host_port}\r\nUpgrade: websocket\r\n"
                f"Connection: Upgrade\r\nSec-WebSocket-Key: {key}\r\nSec-WebSocket-Version: 13\r\n\r\n"
            ).encode()
        )
        buf = b""
        while b"\r\n\r\n" not in buf:
            buf += self.sock.recv(4096)
        self.extra = buf.split(b"\r\n\r\n", 1)[1]
        self.mid = 0

    def _recv_exact(self, n: int) -> bytes:
        out = bytearray()
        if self.extra:
            take = min(n, len(self.extra))
            out += self.extra[:take]
            self.extra = self.extra[take:]
        while len(out) < n:
            c = self.sock.recv(min(65536, n - len(out)))
            if not c:
                raise EOFError("ws closed")
            out += c
        return bytes(out)

    def _send_text(self, text: str) -> None:
        data = text.encode("utf-8")
        mask = os.urandom(4)
        L = len(data)
        h = bytearray([0x81])
        if L < 126:
            h.append(0x80 | L)
        elif L < 65536:
            h.append(0x80 | 126)
            h += struct.pack("!H", L)
        else:
            h.append(0x80 | 127)
            h += struct.pack("!Q", L)
        h += mask
        self.sock.sendall(bytes(h) + bytes(b ^ mask[i & 3] for i, b in enumerate(data)))

    def _recv_msg(self) -> str:
        chunks = []
        while True:
            b1, b2 = self._recv_exact(2)
            fin, op, ln = (b1 & 0x80) != 0, b1 & 0x0F, b2 & 0x7F
            if ln == 126:
                ln = struct.unpack("!H", self._recv_exact(2))[0]
            elif ln == 127:
                ln = struct.unpack("!Q", self._recv_exact(8))[0]
            p = self._recv_exact(ln)
            if op == 8:
                raise EOFError("close")
            if op == 9:
                continue
            chunks.append(p)
            if fin:
                return b"".join(chunks).decode("utf-8", errors="replace")

    def call(self, method: str, params: dict | None = None) -> dict:
        self.mid += 1
        cid = self.mid
        self._send_text(json.dumps({"id": cid, "method": method, "params": params or {}}))
        while True:
            msg = json.loads(self._recv_msg())
            if msg.get("id") == cid:
                if "error" in msg:
                    raise RuntimeError(msg["error"])
                return msg.get("result", {})

    def close(self) -> None:
        try:
            self.sock.close()
        except Exception:
            pass


def main() -> int:
    ap = argparse.ArgumentParser(description="Render 76.8s 1080p Studio V3 MP4 from studio/matrix_studio_v3.html.")
    ap.add_argument("--out", type=Path, default=ROOT / "out_render" / "BREATH_555_Matrix_Studio_V3.mp4")
    ap.add_argument("--chrome", type=str, default=None, help="Optional Chrome/Chromium binary path")
    ap.add_argument("--cdp-port", type=int, default=9294)
    args = ap.parse_args()

    chrome_exe = find_chrome(args.chrome)
    ffmpeg_exe = imageio_ffmpeg.get_ffmpeg_exe()
    args.out.parent.mkdir(parents=True, exist_ok=True)

    with tempfile.TemporaryDirectory(prefix="lceda_v3_") as td:
        tmp = Path(td)
        wav_path = tmp / "soundtrack_v3.wav"
        compose_studio_v3_audio(wav_path)
        print(f"Synthesized original 125-BPM DSP audio -> {wav_path.name}", flush=True)

        handler = functools.partial(QuietHandler, directory=str(STUDIO_DIR))
        httpd = socketserver.ThreadingTCPServer(("127.0.0.1", 0), handler)
        http_port = httpd.server_address[1]
        threading.Thread(target=httpd.serve_forever, daemon=True).start()

        udir = tmp / "_chrome_prof"
        chrome_proc = subprocess.Popen(
            [
                chrome_exe, "--headless=new", f"--remote-debugging-port={args.cdp_port}", f"--user-data-dir={udir}",
                "--window-size=1920,1080", "--enable-webgl", "--ignore-gpu-blocklist", "--hide-scrollbars",
                "--disable-background-timer-throttling", "--disable-renderer-backgrounding",
                f"http://127.0.0.1:{http_port}/matrix_studio_v3.html?capture=1&t=0",
            ],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        t0 = time.time()
        try:
            ws_url = None
            for _ in range(60):
                try:
                    tabs = json.loads(urllib.request.urlopen(f"http://127.0.0.1:{args.cdp_port}/json", timeout=1).read())
                    for tb in tabs:
                        if tb.get("type") == "page" and "matrix_studio_v3.html" in tb.get("url", ""):
                            ws_url = tb["webSocketDebuggerUrl"]
                            break
                    if ws_url:
                        break
                except Exception:
                    pass
                time.sleep(0.25)
            if not ws_url:
                raise RuntimeError("Failed to attach to headless Chrome CDP.")

            cdp = SimpleCDP(ws_url)
            cdp.call("Emulation.setDeviceMetricsOverride", {"width": 1920, "height": 1080, "deviceScaleFactor": 1, "mobile": False})
            for _ in range(120):
                r = cdp.call("Runtime.evaluate", {"expression": "window.__CINEMA_ERROR ? ('ERR:' + window.__CINEMA_ERROR) : Boolean(window.__CINEMA_READY)", "returnByValue": True})
                val = r.get("result", {}).get("value")
                if isinstance(val, str) and val.startswith("ERR:"):
                    raise RuntimeError(val)
                if val is True:
                    break
                time.sleep(0.25)
            else:
                raise RuntimeError("Timed out waiting for __CINEMA_READY")

            ff_proc = subprocess.Popen(
                [
                    ffmpeg_exe, "-y",
                    "-f", "image2pipe", "-vcodec", "mjpeg", "-framerate", str(FPS), "-i", "-",
                    "-i", str(wav_path),
                    "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p",
                    "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
                    "-shortest", "-movflags", "+faststart",
                    str(args.out),
                ],
                stdin=subprocess.PIPE,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.PIPE,
            )
            assert ff_proc.stdin is not None and ff_proc.stderr is not None
            for fi in range(TOTAL_FRAMES):
                sec = fi / FPS
                cdp.call("Runtime.evaluate", {"expression": f"window.seekVideo({sec:.5f}); new Promise(r => requestAnimationFrame(r))", "awaitPromise": True})
                res = cdp.call("Page.captureScreenshot", {"format": "jpeg", "quality": 95})
                ff_proc.stdin.write(base64.b64decode(res["data"]))
                if (fi + 1) % 230 == 0 or fi == TOTAL_FRAMES - 1:
                    print(f"Rendered {fi + 1}/{TOTAL_FRAMES} ({(fi + 1) * 100 / TOTAL_FRAMES:.0f}%) - {time.time() - t0:.1f}s", flush=True)
            ff_proc.stdin.close()
            err = ff_proc.stderr.read().decode("utf-8", errors="replace")
            if ff_proc.wait() != 0:
                raise RuntimeError(f"FFmpeg error: {err[-500:]}")
            cdp.close()
        finally:
            chrome_proc.terminate()
            try:
                chrome_proc.wait(timeout=5)
            except Exception:
                chrome_proc.kill()
            httpd.shutdown()

    print(f"Rendered MP4 successfully -> {args.out} ({args.out.stat().st_size / (1024 * 1024):.2f} MB)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
