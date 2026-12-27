"""Portable RS-274X Gerber & Excellon Drill -> 1016-DPI 7-Layer PBR Texture Rasterizer.

Automatically detects board outline bounding box from Gerber_BoardOutlineLayer.GKO so it
works on any 2-layer or 4-layer EasyEDA Pro / JLCEDA Pro Gerber ZIP without hardcoded sizes.

Usage:
  python tools/gerber_to_pbr.py --gerber cases/01_breath555_matrix_v2/outputs/BREATH_555_Matrix_V2_Gerber.zip --out tmp/pbr_out
"""
from __future__ import annotations

import argparse
import json
import math
import re
import sys
import zipfile
from pathlib import Path
from typing import Any

import cv2
import numpy as np


def parse_coord(val_str: str, dec: int = 5) -> float:
    sign = -1 if val_str.startswith("-") else 1
    s = val_str.lstrip("+-")
    return sign * (int(s) / (10 ** dec))


def detect_board_bounds(gko_text: str) -> tuple[float, float, float, float]:
    dec_x = dec_y = 5
    m_fs = re.search(r"%FS[^%]*X\d(\d)Y\d(\d)", gko_text)
    if m_fs:
        dec_x, dec_y = int(m_fs.group(1)), int(m_fs.group(2))
    xs: list[float] = []
    ys: list[float] = []
    cx = cy = None
    for line in gko_text.splitlines():
        s = line.strip()
        if not s or s.startswith(("G04", "%")):
            continue
        mx = re.search(r"X([+-]?\d+)", s)
        my = re.search(r"Y([+-]?\d+)", s)
        if mx:
            cx = parse_coord(mx.group(1), dec_x)
        if my:
            cy = parse_coord(my.group(1), dec_y)
        if (mx or my) and cx is not None and cy is not None:
            xs.append(cx)
            ys.append(cy)
    if not xs or not ys:
        raise ValueError("Failed to detect board outline coordinates from .GKO")
    return min(xs), max(xs), min(ys), max(ys)


class BoardRasterizer:
    def __init__(self, min_x: float, max_x: float, min_y: float, max_y: float, px_per_mm: float = 40.0):
        self.min_x = min_x
        self.min_y = min_y
        self.width_mm = max_x - min_x
        self.height_mm = max_y - min_y
        self.px_per_mm = px_per_mm
        self.img_w = max(16, int(round(self.width_mm * px_per_mm)))
        self.img_h = max(16, int(round(self.height_mm * px_per_mm)))

    def mm_to_px(self, x_mm: float, y_mm: float) -> tuple[int, int]:
        px = int(round((x_mm - self.min_x) * self.px_per_mm))
        py = int(round((self.height_mm - (y_mm - self.min_y)) * self.px_per_mm))
        return px, py

    def draw_aperture(self, img: np.ndarray, ap: dict[str, Any], x_mm: float, y_mm: float, color: int) -> None:
        kind = ap["type"]
        cx, cy = self.mm_to_px(x_mm, y_mm)
        if kind == "C":
            r = max(1, int(round(ap["d"] * 0.5 * self.px_per_mm)))
            cv2.circle(img, (cx, cy), r, color, -1, cv2.LINE_AA)
        elif kind == "R":
            hw, hh = ap["w"] * 0.5, ap["h"] * 0.5
            p1 = self.mm_to_px(x_mm - hw, y_mm + hh)
            p2 = self.mm_to_px(x_mm + hw, y_mm - hh)
            cv2.rectangle(img, p1, p2, color, -1)
        elif kind == "O":
            w, h = ap["w"], ap["h"]
            if w >= h:
                r = max(1, int(round(h * 0.5 * self.px_per_mm)))
                d = (w - h) * 0.5
                p1, p2 = self.mm_to_px(x_mm - d, y_mm), self.mm_to_px(x_mm + d, y_mm)
            else:
                r = max(1, int(round(w * 0.5 * self.px_per_mm)))
                d = (h - w) * 0.5
                p1, p2 = self.mm_to_px(x_mm, y_mm - d), self.mm_to_px(x_mm, y_mm + d)
            cv2.line(img, p1, p2, color, max(1, r * 2), cv2.LINE_AA)
        elif kind == "Rect":
            w, h, ang = ap["w"], ap["h"], ap["ang"]
            rad = math.radians(ang)
            ca, sa = math.cos(rad), math.sin(rad)
            hw, hh = w * 0.5, h * 0.5
            corners = [(-hw, -hh), (hw, -hh), (hw, hh), (-hw, hh)]
            pts = np.array(
                [self.mm_to_px(x_mm + dx * ca - dy * sa, y_mm + dx * sa + dy * ca) for dx, dy in corners],
                np.int32,
            )
            cv2.fillPoly(img, [pts], color)
        elif kind == "RoundRect":
            d, x1, y1, x2, y2 = ap["params"]
            r = max(1, int(round(d * 0.5 * self.px_per_mm)))
            c4 = [(x1, y1), (x2, y2), (-x1, -y1), (-x2, -y2)]
            pts = np.array([self.mm_to_px(x_mm + dx, y_mm + dy) for dx, dy in c4], np.int32)
            cv2.fillPoly(img, [pts], color)
            for i in range(4):
                cv2.line(img, tuple(pts[i]), tuple(pts[(i + 1) % 4]), color, max(1, r * 2), cv2.LINE_AA)

    @staticmethod
    def sample_arc(x0: float, y0: float, x1: float, y1: float, i_off: float, j_off: float, cw: bool = True) -> list[tuple[float, float]]:
        cx, cy = x0 + i_off, y0 + j_off
        r = math.hypot(x0 - cx, y0 - cy)
        if r < 1e-6:
            return [(x1, y1)]
        a0 = math.atan2(y0 - cy, x0 - cx)
        a1 = math.atan2(y1 - cy, x1 - cx)
        if cw:
            da = a0 - a1
            if da <= 1e-6:
                da += 2 * math.pi
            steps = max(4, int(math.ceil(r * da * 6)))
            return [(cx + r * math.cos(a0 - da * k / steps), cy + r * math.sin(a0 - da * k / steps)) for k in range(1, steps + 1)]
        da = a1 - a0
        if da <= 1e-6:
            da += 2 * math.pi
        steps = max(4, int(math.ceil(r * da * 6)))
        return [(cx + r * math.cos(a0 + da * k / steps), cy + r * math.sin(a0 + da * k / steps)) for k in range(1, steps + 1)]

    def rasterize_gerber(self, text: str) -> np.ndarray:
        img = np.zeros((self.img_h, self.img_w), dtype=np.uint8)
        dec_x = dec_y = 5
        apertures: dict[int, dict[str, Any]] = {}
        cur_ap: dict[str, Any] | None = None
        cur_x = cur_y = 0.0
        interp = 1
        in_region = False
        contours: list[np.ndarray] = []
        region_pts: list[tuple[float, float]] = []
        color = 255

        tokens: list[tuple[str, str]] = []
        i, n = 0, len(text)
        while i < n:
            ch = text[i]
            if ch in " \t\r\n":
                i += 1
                continue
            if ch == "%":
                j = text.find("%", i + 1)
                if j < 0:
                    break
                tokens.append(("EXT", text[i + 1 : j]))
                i = j + 1
            else:
                j = text.find("*", i)
                if j < 0:
                    break
                tokens.append(("CMD", text[i:j].strip()))
                i = j + 1

        re_add = re.compile(r"^ADD(\d+)([A-Za-z_][A-Za-z0-9_]*),?(.*)$")
        re_coord = re.compile(r"([XYIJ])([+-]?\d+)")
        re_d = re.compile(r"D0?(\d+)")
        re_g = re.compile(r"G0?(\d+)")

        for kind, body in tokens:
            if kind == "EXT":
                if body.startswith("FS"):
                    m = re.search(r"X\d(\d)Y\d(\d)", body)
                    if m:
                        dec_x, dec_y = int(m.group(1)), int(m.group(2))
                elif body.startswith("LPD"):
                    color = 255
                elif body.startswith("LPC"):
                    color = 0
                elif body.startswith("ADD"):
                    m = re_add.match(body.rstrip("*"))
                    if m:
                        code, shape, pstr = int(m.group(1)), m.group(2), m.group(3)
                        nums = [float(v) for v in pstr.split("X") if v] if pstr else []
                        if shape == "C" and nums:
                            apertures[code] = {"type": "C", "d": nums[0]}
                        elif shape == "R" and len(nums) >= 2:
                            apertures[code] = {"type": "R", "w": nums[0], "h": nums[1]}
                        elif shape == "O" and len(nums) >= 2:
                            apertures[code] = {"type": "O", "w": nums[0], "h": nums[1]}
                        elif shape == "Rect" and len(nums) >= 3:
                            apertures[code] = {"type": "Rect", "w": nums[0], "h": nums[1], "ang": nums[2]}
                        elif shape == "RoundRect" and len(nums) >= 5:
                            apertures[code] = {"type": "RoundRect", "params": nums[:5]}
                        else:
                            apertures[code] = {"type": "C", "d": nums[0] if nums else 0.2}
            else:
                if not body or body.startswith("G04"):
                    continue
                for gm in re_g.finditer(body):
                    gc = int(gm.group(1))
                    if gc in (1, 2, 3):
                        interp = gc
                    elif gc == 36:
                        contours.clear()
                        in_region = True
                        region_pts = []
                    elif gc == 37:
                        if len(region_pts) >= 3:
                            pts = np.array([self.mm_to_px(px, py) for px, py in region_pts], np.int32)
                            contours.append(pts)
                        # Fill all contours together so nested cutouts retain their previous pixels.
                        if contours:
                            cv2.fillPoly(img, contours, color)
                        in_region = False
                        region_pts = []

                dm = re_d.search(body)
                dcode = int(dm.group(1)) if dm else None
                if dcode is not None and dcode >= 10:
                    cur_ap = apertures.get(dcode)
                    continue

                coords = {cm.group(1): cm.group(2) for cm in re_coord.finditer(body)}
                if not coords and dcode is None:
                    continue

                nx = parse_coord(coords["X"], dec_x) if "X" in coords else cur_x
                ny = parse_coord(coords["Y"], dec_y) if "Y" in coords else cur_y
                ioff = parse_coord(coords["I"], dec_x) if "I" in coords else 0.0
                joff = parse_coord(coords["J"], dec_y) if "J" in coords else 0.0

                if in_region:
                    if dcode == 2:
                        if len(region_pts) >= 3:
                            pts = np.array([self.mm_to_px(px, py) for px, py in region_pts], np.int32)
                            contours.append(pts)
                        region_pts = [(nx, ny)]
                    elif dcode == 1 or (dcode is None and coords):
                        if not region_pts:
                            region_pts = [(cur_x, cur_y)]
                        if interp == 1:
                            region_pts.append((nx, ny))
                        else:
                            region_pts.extend(self.sample_arc(cur_x, cur_y, nx, ny, ioff, joff, cw=(interp == 2)))
                else:
                    if dcode == 3 and cur_ap:
                        self.draw_aperture(img, cur_ap, nx, ny, color)
                    elif dcode == 1 and cur_ap:
                        w_px = max(1, int(round(cur_ap.get("d", cur_ap.get("w", 0.15)) * self.px_per_mm)))
                        if interp == 1:
                            cv2.line(img, self.mm_to_px(cur_x, cur_y), self.mm_to_px(nx, ny), color, w_px, cv2.LINE_AA)
                        else:
                            pts = [(cur_x, cur_y)] + self.sample_arc(cur_x, cur_y, nx, ny, ioff, joff, cw=(interp == 2))
                            arr = np.array([self.mm_to_px(px, py) for px, py in pts], np.int32)
                            cv2.polylines(img, [arr], False, color, w_px, cv2.LINE_AA)
                cur_x, cur_y = nx, ny
        return img

    def rasterize_drills(self, texts: list[str]) -> tuple[np.ndarray, list[tuple[float, float, float]]]:
        img = np.zeros((self.img_h, self.img_w), dtype=np.uint8)
        holes: list[tuple[float, float, float]] = []
        for text in texts:
            tools: dict[int, float] = {}
            cur_d = 0.3
            for raw in text.splitlines():
                line = raw.strip()
                if not line or line.startswith(";"):
                    continue
                m_def = re.match(r"^T(\d+)C([0-9.]+)", line)
                if m_def:
                    tools[int(m_def.group(1))] = float(m_def.group(2))
                    continue
                m_sel = re.match(r"^T(\d+)$", line)
                if m_sel:
                    cur_d = tools.get(int(m_sel.group(1)), 0.3)
                    continue
                m_xy = re.match(r"^X([+-]?[0-9.]+)Y([+-]?[0-9.]+)", line)
                if m_xy:
                    x_mm, y_mm = float(m_xy.group(1)), float(m_xy.group(2))
                    r = max(2, int(round(cur_d * 0.5 * self.px_per_mm)))
                    cv2.circle(img, self.mm_to_px(x_mm, y_mm), r, 255, -1, cv2.LINE_AA)
                    holes.append((x_mm, y_mm, cur_d))
        return img, holes


def rasterize_gerber_zip(gerber_zip: Path, out_dir: Path, px_per_mm: float = 40.0, write_preview: bool = False) -> dict[str, Any]:
    out_dir.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(gerber_zip) as zf:
        gko = zf.read("Gerber_BoardOutlineLayer.GKO").decode("utf-8", errors="replace")
        min_x, max_x, min_y, max_y = detect_board_bounds(gko)
        rast = BoardRasterizer(min_x, max_x, min_y, max_y, px_per_mm=px_per_mm)

        layer_map = {
            "top_copper": "Gerber_TopLayer.GTL",
            "top_mask": "Gerber_TopSolderMaskLayer.GTS",
            "top_silk": "Gerber_TopSilkscreenLayer.GTO",
            "bot_copper": "Gerber_BottomLayer.GBL",
            "bot_mask": "Gerber_BottomSolderMaskLayer.GBS",
            "bot_silk": "Gerber_BottomSilkscreenLayer.GBO",
        }
        imgs: dict[str, np.ndarray] = {}
        nonzero: dict[str, int] = {}
        for k, fn in layer_map.items():
            txt = zf.read(fn).decode("utf-8", errors="replace")
            im = rast.rasterize_gerber(txt)
            imgs[k] = im
            nonzero[k] = int(np.count_nonzero(im))
            cv2.imwrite(str(out_dir / f"{k}.png"), im)

        drl_files = [n for n in sorted(zf.namelist()) if n.lower().endswith(".drl")]
        drl_texts = [zf.read(n).decode("utf-8", errors="replace") for n in drl_files]
        drill_img, holes = rast.rasterize_drills(drl_texts)
        nonzero["drill_mask"] = int(np.count_nonzero(drill_img))
        cv2.imwrite(str(out_dir / "drill_mask.png"), drill_img)

    if write_preview:
        def _comp(copper: np.ndarray, mask: np.ndarray, silk: np.ndarray, drills: np.ndarray, flip_x: bool = False) -> np.ndarray:
            h, w = copper.shape
            out = np.full((h, w, 3), (24, 21, 19), dtype=np.uint8)
            out[copper > 100] = (34, 30, 27)
            out[(copper > 100) & (mask > 100)] = (92, 185, 226)
            out[(silk > 100) & (mask <= 100)] = (245, 245, 248)
            out[drills > 100] = (12, 12, 14)
            return cv2.flip(out, 1) if flip_x else out

        top_p = _comp(imgs["top_copper"], imgs["top_mask"], imgs["top_silk"], drill_img, flip_x=False)
        bot_p = _comp(imgs["bot_copper"], imgs["bot_mask"], imgs["bot_silk"], drill_img, flip_x=True)
        cv2.imwrite(str(out_dir / "composite_preview.png"), np.hstack([top_p, bot_p]))

    meta = {
        "gerber_zip": gerber_zip.name,
        "width_mm": round(rast.width_mm, 3),
        "height_mm": round(rast.height_mm, 3),
        "px_per_mm": px_per_mm,
        "dpi": round(px_per_mm * 25.4, 1),
        "resolution": [rast.img_w, rast.img_h],
        "drill_count": len(holes),
        "nonzero_pixels": nonzero,
    }
    (out_dir / "metadata.json").write_text(json.dumps(meta, indent=2), encoding="utf-8")
    return meta


def main() -> int:
    ap = argparse.ArgumentParser(description="Rasterize RS-274X Gerber ZIP into 7-layer PBR PNG textures.")
    ap.add_argument("--gerber", type=Path, required=True, help="Path to Gerber ZIP archive")
    ap.add_argument("--out", type=Path, required=True, help="Output directory for 7 PBR PNG masks")
    ap.add_argument("--px-per-mm", type=float, default=40.0, help="Resolution in px/mm (default 40.0 = 1016 DPI)")
    ap.add_argument("--preview", action="store_true", help="Also write composite_preview.png")
    args = ap.parse_args()

    meta = rasterize_gerber_zip(args.gerber, args.out, px_per_mm=args.px_per_mm, write_preview=args.preview)
    print(json.dumps(meta, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
