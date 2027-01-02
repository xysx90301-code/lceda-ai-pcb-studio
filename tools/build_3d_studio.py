"""Universal Any-Board Interactive 3D PBR Review, iBOM & Physics Audit Studio Generator.

Takes ANY EasyEDA Pro (.epcb2) + RS-274X Gerber ZIP (2-layer, 4-layer, or 6-layer) and
generates a self-contained interactive WebGL 3D PCB Review & Soldering Workbench HTML:
  - Real RS-274X Gerber PBR textures (Top/Bottom Copper, Solder Mask, Silkscreen, Drills,
    plus real Inner Copper Planes In1/In2/... for 4L/6L boards)
  - Smooth 2L/4L/6L layer-explosion slider + 4 solder-mask colorways + Top/Bottom flip
  - Interactive iBOM table: click any component to fly the 3D camera & highlight it
  - Click-to-Fly Physics Audit Pins: click any P0/P1 finding to fly to exact (x, y) mm

Usage:
  python tools/build_3d_studio.py --case cases/01_breath555_matrix_v2 --out studio/review_matrix_v2.html
  python tools/build_3d_studio.py --case cases/02_breath555_ring_v1 --out studio/review_ring_v1.html
"""
from __future__ import annotations

import argparse
import base64
from html import escape
import json
import sys
import zipfile
from pathlib import Path
from typing import Any

import cv2
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from tools.eprj3_audit import _read_csv_dict_rows, audit_gerber_zip, audit_jlcpcb_dfm_cost
from tools.gerber_to_pbr import BoardRasterizer, detect_board_bounds
from tools.physics_audit import parse_epcb2, run_physics_audit


def _load_bom_lcsc_map(bom_path: Path | None) -> dict[str, dict[str, str]]:
    if bom_path is None or not bom_path.is_file():
        return {}
    mapping: dict[str, dict[str, str]] = {}
    for row in _read_csv_dict_rows(bom_path):
        cc = (row.get("Supplier Part") or row.get("LCSC Part") or "").strip().upper()
        fp = (row.get("Footprint") or "").strip()
        mpn = (row.get("Manufacturer Part") or "").strip()
        for d in (row.get("Designator") or "").split(","):
            ds = d.strip()
            if ds:
                mapping[ds] = {"lcsc": cc, "footprint": fp, "mpn": mpn}
    return mapping


def _png_b64(img: np.ndarray, max_dim: int = 1200) -> str:
    h, w = img.shape[:2]
    if max(h, w) > max_dim:
        scale = max_dim / float(max(h, w))
        img = cv2.resize(img, (max(16, int(round(w * scale))), max(16, int(round(h * scale)))), interpolation=cv2.INTER_AREA)
    ok, buf = cv2.imencode(".png", img, [cv2.IMWRITE_PNG_COMPRESSION, 9])
    if not ok:
        raise RuntimeError("PNG encoding failed")
    return "data:image/png;base64," + base64.b64encode(buf.tobytes()).decode("ascii")


def _rasterize_bundle_from_gerber(gerber_zip: Path, px_per_mm: float = 20.0) -> tuple[dict[str, float], dict[str, str], list[dict[str, str]]]:
    """Rasterize Top/Bottom PBR masks + any Inner Copper Planes (G1..G4) into compact data URIs."""
    with zipfile.ZipFile(gerber_zip) as zf:
        names = set(zf.namelist())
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
        textures: dict[str, str] = {}
        for k, fn in layer_map.items():
            if fn in names:
                im = rast.rasterize_gerber(zf.read(fn).decode("utf-8", errors="replace"))
            else:
                im = np.zeros((rast.img_h, rast.img_w), dtype=np.uint8)
            textures[k] = _png_b64(im, max_dim=1200)

        drl_files = [n for n in sorted(names) if n.lower().endswith(".drl")]
        drill_img, _ = rast.rasterize_drills([zf.read(n).decode("utf-8", errors="replace") for n in drl_files])
        textures["drill_mask"] = _png_b64(drill_img, max_dim=1200)

        inner_planes: list[dict[str, str]] = []
        for idx in (1, 2, 3, 4):
            fn = f"Gerber_InnerLayer{idx}.G{idx}"
            if fn in names:
                im = rast.rasterize_gerber(zf.read(fn).decode("utf-8", errors="replace"))
                inner_planes.append({
                    "name": f"Inner Layer {idx} (G{idx})",
                    "img": _png_b64(im, max_dim=1024),
                })

    bounds = {
        "min_x": round(min_x, 3),
        "max_x": round(max_x, 3),
        "min_y": round(min_y, 3),
        "max_y": round(max_y, 3),
        "width_mm": round(max_x - min_x, 3),
        "height_mm": round(max_y - min_y, 3),
    }
    return bounds, textures, inner_planes


def _classify_comp_height(des: str, val: str, device: str, w: float, h: float) -> tuple[float, str]:
    d = des.upper()
    s = f"{val} {device}".upper()
    if d.startswith(("J", "P", "CN", "USB", "HDR", "XT")):
        if "TYPE-C" in s or "USB" in d or "USB" in s:
            return 3.2, "metal"
        if "2X30" in s or "HDR" in s or "2.54" in s:
            return 8.5, "header"
        return 4.5, "conn"
    if d.startswith(("SW", "KEY", "ENC", "EC")):
        return 3.6, "switch"
    if d.startswith(("RV", "VR", "POT")):
        return 2.6, "brass"
    if d.startswith("L") and max(w, h) >= 4.0:
        return 4.2, "inductor"
    if d.startswith("LED"):
        return 0.85, "led"
    if d.startswith(("U", "IC", "Q")):
        return 1.15 if max(w, h) >= 4.0 else 0.95, "ic"
    if d.startswith(("D", "F")):
        return 1.1, "diode"
    if d.startswith("C"):
        return 1.35 if max(w, h) >= 3.0 else 0.85, "cap"
    if d.startswith("R"):
        return 0.65, "res"
    if d.startswith("TP"):
        return 0.25, "gold"
    return 0.9, "ic"


HTML_TEMPLATE = r"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>__TITLE__ — LCEDA AI PCB Studio 3D Review &amp; iBOM</title>
<style>
  :root {
    --bg: #eef1f5; --panel: #ffffff; --ink: #111827; --muted: #64748b;
    --border: #dde3ec; --accent: #ff4f00; --ok: #10b981; --warn: #f59e0b; --err: #ef4444;
  }
  * { box-sizing: border-box; margin: 0; padding: 0; }
  html, body { width: 100%; height: 100%; overflow: hidden; background: var(--bg); color: var(--ink);
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", "PingFang SC", "Microsoft YaHei", sans-serif; }
  #app { display: grid; grid-template-columns: 1fr 370px; width: 100%; height: 100%; }
  #viewport-wrap { position: relative; width: 100%; height: 100%; overflow: hidden; }
  #gl { width: 100%; height: 100%; display: block; }
  .top-bar {
    position: absolute; top: 14px; left: 16px; right: 16px; display: flex; justify-content: space-between;
    align-items: center; pointer-events: none; gap: 12px; flex-wrap: wrap;
  }
  .pill {
    pointer-events: auto; background: rgba(255,255,255,0.92); backdrop-filter: blur(10px);
    border: 1px solid var(--border); border-radius: 12px; padding: 8px 14px;
    box-shadow: 0 6px 20px rgba(15,23,42,0.08); display: flex; align-items: center; gap: 10px;
  }
  .tag { background: #fff1eb; color: var(--accent); font-weight: 800; font-size: 11px; padding: 3px 8px; border-radius: 999px; }
  .title { font-weight: 800; font-size: 15px; letter-spacing: -0.01em; }
  .meta { font-size: 12px; color: var(--muted); font-family: Consolas, monospace; }
  .controls-bar {
    position: absolute; bottom: 16px; left: 16px; right: 16px; display: flex; justify-content: center;
    pointer-events: none;
  }
  .ctrl-inner {
    pointer-events: auto; background: rgba(255,255,255,0.94); backdrop-filter: blur(10px);
    border: 1px solid var(--border); border-radius: 14px; padding: 10px 16px;
    box-shadow: 0 10px 28px rgba(15,23,42,0.10); display: flex; align-items: center; gap: 14px; flex-wrap: wrap;
  }
  .btn {
    border: 1px solid var(--border); background: #fff; color: var(--ink); border-radius: 8px;
    padding: 6px 11px; font-size: 12px; font-weight: 700; cursor: pointer; transition: 0.14s;
  }
  .btn:hover { background: #f8fafc; border-color: #cbd5e1; }
  .btn.active { background: var(--ink); color: #fff; border-color: var(--ink); }
  .swatch { width: 20px; height: 20px; border-radius: 50%; border: 2px solid #fff; box-shadow: 0 0 0 1px #cbd5e1; cursor: pointer; }
  .swatch.active { box-shadow: 0 0 0 2px var(--accent); transform: scale(1.1); }
  .slider-wrap { display: flex; align-items: center; gap: 8px; font-size: 12px; font-weight: 700; color: #334155; }
  input[type="range"] { width: 120px; accent-color: var(--accent); cursor: pointer; }
  #sidebar {
    background: var(--panel); border-left: 1px solid var(--border); display: flex; flex-direction: column;
    height: 100%; overflow: hidden;
  }
  .tabs { display: grid; grid-template-columns: 1fr 1fr 1fr; border-bottom: 1px solid var(--border); }
  .tab {
    padding: 12px 8px; text-align: center; font-size: 12px; font-weight: 800; color: var(--muted);
    cursor: pointer; border-bottom: 2px solid transparent; background: #fafbfc;
  }
  .tab.active { color: var(--ink); border-bottom-color: var(--accent); background: #fff; }
  .panel-body { flex: 1; overflow-y: auto; padding: 14px; }
  .kpi-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 8px; margin-bottom: 14px; }
  .kpi { border: 1px solid var(--border); border-radius: 10px; padding: 10px; background: #f8fafc; }
  .kpi .k { font-size: 11px; color: var(--muted); font-weight: 700; }
  .kpi .v { font-size: 17px; font-weight: 800; font-family: Consolas, monospace; margin-top: 2px; }
  .v.pass { color: var(--ok); } .v.fail { color: var(--err); } .v.warn { color: var(--warn); }
  .sec-h { font-size: 12px; font-weight: 800; text-transform: uppercase; letter-spacing: 0.04em; color: #334155; margin: 12px 0 8px; }
  .list-item {
    border: 1px solid var(--border); border-radius: 10px; padding: 9px 10px; margin-bottom: 7px;
    cursor: pointer; transition: 0.14s; background: #fff;
  }
  .list-item:hover { border-color: var(--accent); background: #fffaf7; }
  .list-item.selected { border-color: var(--accent); box-shadow: 0 0 0 2px rgba(255,79,0,0.14); }
  .row-top { display: flex; justify-content: space-between; align-items: center; gap: 6px; }
  .sev { font-size: 10px; font-weight: 800; padding: 2px 6px; border-radius: 4px; color: #fff; }
  .sev.P0 { background: var(--err); } .sev.P1 { background: var(--warn); } .sev.OK { background: var(--ok); }
  .lcsc-pill { font-family: Consolas, monospace; font-size: 10px; font-weight: 800; padding: 1px 6px; border-radius: 999px; background: #e0f2fe; color: #0369a1; margin-left: 6px; }
  .dfm-card { border: 1px solid var(--border); border-radius: 10px; padding: 9px 10px; margin: 10px 0; background: #f8fafc; font-size: 11.5px; line-height: 1.5; }
  .dfm-muted { color: var(--muted); font-size: 11px; margin-top: 4px; }
  .msg { font-size: 12px; color: #334155; margin-top: 4px; line-height: 1.4; }
  .coord { font-family: Consolas, monospace; font-size: 11px; color: var(--muted); }
  .search {
    width: 100%; padding: 8px 10px; border: 1px solid var(--border); border-radius: 8px;
    font-size: 12px; margin-bottom: 10px; outline: none;
  }
  .search:focus { border-color: var(--accent); }
  table { width: 100%; border-collapse: collapse; font-size: 11.5px; font-family: Consolas, monospace; }
  th, td { text-align: left; padding: 6px 5px; border-bottom: 1px solid #eef2f7; }
  th { color: var(--muted); font-weight: 700; }
  .check-bom { accent-color: var(--ok); margin-right: 6px; cursor: pointer; }
  .back-link { text-decoration: none; font-size: 12px; font-weight: 700; color: var(--accent); }
  #load-note { position:absolute; top:40%; left:10%; right:10%; text-align:center; background:white; padding:12px; z-index:5; }
  @media (max-width: 900px) {
    .top-bar { gap:4px; }
    .pill { min-width:0; flex-wrap:wrap; padding:5px; gap:3px; }
    .title { max-width:100%; overflow:hidden; text-overflow:ellipsis; white-space:nowrap; }
    .tag { display:none; }
    .back-link { white-space:nowrap; }
    .ctrl-inner { padding:5px; gap:6px; max-height:22vh; overflow:auto; }
    .tab { font-size:12px; padding:8px 4px; }
    #app { grid-template-columns: 1fr; grid-template-rows: 58% 42%; }
    #sidebar { border-left: none; border-top: 1px solid var(--border); }
  }
</style>
<script type="importmap">
{
  "imports": {
    "three": "https://cdn.jsdelivr.net/npm/three@0.187.0/build/three.module.js",
    "three/addons/": "https://cdn.jsdelivr.net/npm/three@0.187.0/examples/jsm/"
  }
}
</script>
</head>
<body>
<div id="app">
  <div id="viewport-wrap">
    <div id="gl"></div><div id="load-note" role="status">正在加载 3D 模型…</div>
    <div class="top-bar">
      <div class="pill">
        <span class="tag">#嘉立创EDA AI生态热身赛</span>
        <span class="title" id="hdr-title"></span>
        <span class="meta" id="hdr-meta"></span>
      </div>
      <div class="pill">
        <a class="back-link" href="./index.html">← 返回展厅导航</a>
      </div>
    </div>
    <div class="controls-bar">
      <div class="ctrl-inner">
        <div class="slider-wrap">
          <span>层爆炸</span>
          <input id="explode" type="range" min="0" max="100" value="0" />
          <span id="explode-val">0%</span>
        </div>
        <button class="btn" id="btn-top">顶视图</button>
        <button class="btn" id="btn-bot">底视图</button>
        <button class="btn" id="btn-iso">3D 轴测</button>
        <button class="btn active" id="btn-comps">3D 器件</button>
        <div style="display:flex;align-items:center;gap:6px;" title="切换阻焊颜色">
          <span class="swatch active" data-mask="black" style="background:#181b20"></span>
          <span class="swatch" data-mask="green" style="background:#0d5c32"></span>
          <span class="swatch" data-mask="red" style="background:#9e1c20"></span>
          <span class="swatch" data-mask="white" style="background:#f1f5f9"></span>
        </div>
      </div>
    </div>
  </div>
  <aside id="sidebar">
    <div class="tabs">
      <div class="tab active" data-tab="audit">物理审计</div>
      <div class="tab" data-tab="ibom">交互 iBOM</div>
      <div class="tab" data-tab="power">电源</div>
    </div>
    <div class="panel-body" id="panel-body"></div>
  </aside>
</div>

<script id="studio-payload" type="application/json">__PAYLOAD_JSON__</script>
<script>
window.studioTimer = setTimeout(() => {
  document.getElementById('load-note').textContent = '3D 加载超时，请检查 jsDelivr 网络连接及浏览器 WebGL 支持后刷新。';
}, 12000);
</script>
<script type="module">
function esc(value) {
  const node = document.createElement('span');
  node.textContent = String(value);
  return node.innerHTML.replaceAll('"', '&quot;');
}
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';

const DATA = JSON.parse(document.getElementById('studio-payload').textContent);
const BW = DATA.bounds.width_mm;
const BH = DATA.bounds.height_mm;
const CX = DATA.bounds.min_x + BW * 0.5;
const CY = DATA.bounds.min_y + BH * 0.5;
const BOARD_T = 1.6;

document.getElementById('hdr-title').textContent = DATA.title;
document.getElementById('hdr-meta').textContent = `${DATA.layer_count}L · ${BW.toFixed(1)}×${BH.toFixed(1)}mm · ${DATA.components.length} 器件 · ${DATA.vias.length} 过孔 · ${DATA.inner_planes.length} 内层`;

// Scene setup (Apple / TE clean white industrial studio)
const wrap = document.getElementById('gl');
const renderer = new THREE.WebGLRenderer({ antialias: true, powerPreference: 'high-performance' });
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
renderer.setSize(wrap.clientWidth, wrap.clientHeight);
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.12;
renderer.shadowMap.enabled = true;
wrap.appendChild(renderer.domElement);

const scene = new THREE.Scene();
scene.background = new THREE.Color(0xeef1f5);

const camera = new THREE.PerspectiveCamera(32, wrap.clientWidth / wrap.clientHeight, 0.5, 1000);
const maxDim = Math.max(BW, BH);
camera.position.set(maxDim * 0.72, maxDim * 0.92, maxDim * 0.88);

const controls = new OrbitControls(camera, renderer.domElement);
controls.enableDamping = true;
controls.dampingFactor = 0.08;

// Studio lighting
scene.add(new THREE.HemisphereLight(0xffffff, 0xcad2de, 1.05));
const key = new THREE.DirectionalLight(0xfffcf5, 2.0);
key.position.set(maxDim * 0.8, maxDim * 1.4, maxDim * 0.7);
key.castShadow = true;
scene.add(key);
const fill = new THREE.DirectionalLight(0xdeecff, 0.9);
fill.position.set(-maxDim, maxDim * 0.7, -maxDim * 0.6);
scene.add(fill);
const under = new THREE.DirectionalLight(0xf8fafc, 1.1);
under.position.set(0, -maxDim * 1.2, maxDim * 0.4);
scene.add(under);

// Subtle studio drafting grid floor
const grid = new THREE.GridHelper(maxDim * 3.2, 24, 0xcbd5e1, 0xdbe2ec);
grid.position.y = -BOARD_T * 2.2;
scene.add(grid);

// Load Gerber data-URI PNGs onto canvases to composite crisp real PBR textures
function loadImg(src) {
  return new Promise((res, rej) => { const im = new Image(); im.onload = () => res(im); im.onerror = rej; im.src = src; });
}

const MASK_PALETTES = {
  black: { base: [24, 27, 32], copper: [37, 41, 47], silk: [246, 248, 252] },
  green: { base: [12, 84, 46], copper: [21, 118, 64], silk: [248, 250, 252] },
  red:   { base: [138, 22, 27], copper: [168, 36, 40], silk: [250, 250, 252] },
  white: { base: [236, 240, 245], copper: [218, 224, 232], silk: [22, 27, 36] },
};

const rawImgs = {};
for (const [k, uri] of Object.entries(DATA.textures)) rawImgs[k] = await loadImg(uri);
const innerImgs = [];
for (const p of DATA.inner_planes) innerImgs.push({ name: p.name, img: await loadImg(p.img) });

function buildSurfaceCanvas(side, paletteKey) {
  const pal = MASK_PALETTES[paletteKey];
  const cu = rawImgs[side + '_copper'], mk = rawImgs[side + '_mask'], sk = rawImgs[side + '_silk'], dr = rawImgs.drill_mask;
  const w = cu.width, h = cu.height;
  const c = document.createElement('canvas'); c.width = w; c.height = h;
  const ctx = c.getContext('2d');
  const getD = (im) => { const tc = document.createElement('canvas'); tc.width = w; tc.height = h; const tx = tc.getContext('2d'); tx.drawImage(im, 0, 0, w, h); return tx.getImageData(0, 0, w, h).data; };
  const dCu = getD(cu), dMk = getD(mk), dSk = getD(sk), dDr = getD(dr);
  const out = ctx.createImageData(w, h);
  const px = out.data;
  for (let i = 0; i < px.length; i += 4) {
    const isCu = dCu[i] > 100, isMk = dMk[i] > 100, isSk = dSk[i] > 100, isDr = dDr[i] > 100;
    let r = pal.base[0], g = pal.base[1], b = pal.base[2];
    if (isCu) { r = pal.copper[0]; g = pal.copper[1]; b = pal.copper[2]; }
    if (isCu && isMk) { r = 236; g = 186; b = 78; } // 24K ENIG Gold pad
    else if (isSk && !isMk) { r = pal.silk[0]; g = pal.silk[1]; b = pal.silk[2]; }
    if (isDr) { r = 18; g = 22; b = 28; }
    px[i] = r; px[i+1] = g; px[i+2] = b; px[i+3] = 255;
  }
  ctx.putImageData(out, 0, 0);
  const tex = new THREE.CanvasTexture(c);
  tex.colorSpace = THREE.SRGBColorSpace;
  tex.anisotropy = 8;
  return tex;
}

function buildCopperLayerTex(im, rgb) {
  const c = document.createElement('canvas'); c.width = im.width; c.height = im.height;
  const ctx = c.getContext('2d'); ctx.drawImage(im, 0, 0);
  const id = ctx.getImageData(0, 0, c.width, c.height);
  const d = id.data;
  for (let i = 0; i < d.length; i += 4) {
    const on = d[i] > 80;
    d[i] = rgb[0]; d[i+1] = rgb[1]; d[i+2] = rgb[2]; d[i+3] = on ? 235 : 0;
  }
  ctx.putImageData(id, 0, 0);
  const tex = new THREE.CanvasTexture(c); tex.colorSpace = THREE.SRGBColorSpace; tex.anisotropy = 8;
  return tex;
}

// Assemble layered PCB strata (all movable via Explosion Slider!)
const boardGroup = new THREE.Group();
scene.add(boardGroup);

const topMat = new THREE.MeshStandardMaterial({ map: buildSurfaceCanvas('top', 'black'), roughness: 0.34, metalness: 0.28 });
const botMat = new THREE.MeshStandardMaterial({ map: buildSurfaceCanvas('bot', 'black'), roughness: 0.34, metalness: 0.28 });
const coreMat = new THREE.MeshStandardMaterial({ color: 0xd9c28c, roughness: 0.52, metalness: 0.05, transparent: true, opacity: 0.90 });

const coreMesh = new THREE.Mesh(new THREE.BoxGeometry(BW, BOARD_T, BH), coreMat);
boardGroup.add(coreMesh);

const topSkin = new THREE.Mesh(new THREE.PlaneGeometry(BW, BH), topMat);
topSkin.rotation.x = -Math.PI / 2;
boardGroup.add(topSkin);

const botSkin = new THREE.Mesh(new THREE.PlaneGeometry(BW, BH), botMat);
botSkin.rotation.x = Math.PI / 2;
// Bottom Gerber is viewed from top in RS-274X, flipping Y on +PI/2 rotation aligns directly
botSkin.scale.y = -1;
boardGroup.add(botSkin);

// Separate pure-copper reveal sheets + real Inner Planes (for 4L/6L!)
const topCuSheet = new THREE.Mesh(
  new THREE.PlaneGeometry(BW, BH),
  new THREE.MeshStandardMaterial({ map: buildCopperLayerTex(rawImgs.top_copper, [222, 134, 88]), transparent: true, side: THREE.DoubleSide, roughness: 0.25, metalness: 0.85 })
);
topCuSheet.rotation.x = -Math.PI / 2;
boardGroup.add(topCuSheet);

const botCuSheet = new THREE.Mesh(
  new THREE.PlaneGeometry(BW, BH),
  new THREE.MeshStandardMaterial({ map: buildCopperLayerTex(rawImgs.bot_copper, [64, 178, 128]), transparent: true, side: THREE.DoubleSide, roughness: 0.25, metalness: 0.85 })
);
botCuSheet.rotation.x = -Math.PI / 2;
boardGroup.add(botCuSheet);

const innerMeshes = innerImgs.map((p, idx) => {
  const palette = [[56, 189, 248], [245, 158, 11], [168, 85, 247], [20, 184, 166]][idx % 4];
  const m = new THREE.Mesh(
    new THREE.PlaneGeometry(BW, BH),
    new THREE.MeshStandardMaterial({ map: buildCopperLayerTex(p.img, palette), transparent: true, side: THREE.DoubleSide, roughness: 0.3, metalness: 0.8 })
  );
  m.rotation.x = -Math.PI / 2;
  boardGroup.add(m);
  return m;
});

// Via gold pillars
const viaGroup = new THREE.Group();
const viaMat = new THREE.MeshStandardMaterial({ color: 0xf4c44e, metalness: 0.92, roughness: 0.2 });
const viaGeo = new THREE.CylinderGeometry(0.24, 0.24, BOARD_T + 0.14, 10);
for (const v of DATA.vias) {
  const vm = new THREE.Mesh(viaGeo, viaMat);
  vm.position.set(v.x - CX, 0, -(v.y - CY));
  viaGroup.add(vm);
}
boardGroup.add(viaGroup);

// 3D Components (Top & Bottom groups)
const topCompGroup = new THREE.Group();
const botCompGroup = new THREE.Group();
boardGroup.add(topCompGroup, botCompGroup);

const COMP_MATS = {
  ic:       new THREE.MeshStandardMaterial({ color: 0x1e242d, roughness: 0.38, metalness: 0.14 }),
  res:      new THREE.MeshStandardMaterial({ color: 0x252c36, roughness: 0.42, metalness: 0.2 }),
  cap:      new THREE.MeshStandardMaterial({ color: 0xb68b56, roughness: 0.36, metalness: 0.2 }),
  led:      new THREE.MeshStandardMaterial({ color: 0xf8fafc, emissive: 0xff3b30, emissiveIntensity: 0.35, roughness: 0.2 }),
  metal:    new THREE.MeshStandardMaterial({ color: 0xdbe4ef, roughness: 0.22, metalness: 0.92 }),
  header:   new THREE.MeshStandardMaterial({ color: 0x171a20, roughness: 0.45, metalness: 0.1 }),
  conn:     new THREE.MeshStandardMaterial({ color: 0xebe8df, roughness: 0.45, metalness: 0.08 }),
  switch:   new THREE.MeshStandardMaterial({ color: 0x334155, roughness: 0.35, metalness: 0.5 }),
  brass:    new THREE.MeshStandardMaterial({ color: 0xe6b848, roughness: 0.24, metalness: 0.88 }),
  inductor: new THREE.MeshStandardMaterial({ color: 0x475569, roughness: 0.4, metalness: 0.5 }),
  diode:    new THREE.MeshStandardMaterial({ color: 0x191d24, roughness: 0.4, metalness: 0.15 }),
  gold:     new THREE.MeshStandardMaterial({ color: 0xf4c44e, roughness: 0.2, metalness: 0.92 }),
};

const compMeshMap = new Map();
for (const c of DATA.components) {
  const mat = COMP_MATS[c.kind] || COMP_MATS.ic;
  const mesh = new THREE.Mesh(new THREE.BoxGeometry(Math.max(0.8, c.w * 0.86), c.height_mm, Math.max(0.8, c.h * 0.86)), mat);
  mesh.castShadow = true;
  const isBot = c.layer === 2;
  mesh.position.set(c.x - CX, isBot ? -(c.height_mm * 0.5) : (c.height_mm * 0.5), -(c.y - CY));
  // Width and height already describe the rotated board-space envelope.
  (isBot ? botCompGroup : topCompGroup).add(mesh);
  compMeshMap.set(c.des, mesh);
}

// 3D Pulsing Beacon Pin for Click-to-Fly Audit Errors & iBOM Focus
const beaconGroup = new THREE.Group();
beaconGroup.visible = false;
const beaconRing = new THREE.Mesh(
  new THREE.TorusGeometry(2.2, 0.22, 12, 32),
  new THREE.MeshBasicMaterial({ color: 0xff4f00 })
);
beaconRing.rotation.x = Math.PI / 2;
const beaconStem = new THREE.Mesh(
  new THREE.CylinderGeometry(0.18, 0.18, 9.0, 12),
  new THREE.MeshBasicMaterial({ color: 0xff4f00 })
);
beaconStem.position.y = 4.5;
const beaconTip = new THREE.Mesh(
  new THREE.SphereGeometry(0.85, 16, 16),
  new THREE.MeshBasicMaterial({ color: 0xff4f00 })
);
beaconTip.position.y = 9.0;
beaconGroup.add(beaconRing, beaconStem, beaconTip);
scene.add(beaconGroup);

// Layer explosion layout updater
let explodePct = 0;
function applyExplode() {
  const e = explodePct / 100.0;
  const nIn = innerMeshes.length;
  const gap = e * (nIn >= 4 ? 10.5 : 7.5);
  coreMesh.material.opacity = Math.max(0.16, 0.92 - e * (nIn >= 4 ? 0.72 : 0.45));
  topSkin.position.y = BOARD_T * 0.5 + 0.03 + gap * 1.65;
  topCuSheet.position.y = BOARD_T * 0.5 + 0.015 + gap * 1.05;
  topCuSheet.visible = e > 0.02;
  topCompGroup.position.y = BOARD_T * 0.5 + gap * 2.45;
  botSkin.position.y = -(BOARD_T * 0.5 + 0.03 + gap * 1.65);
  botCuSheet.position.y = -(BOARD_T * 0.5 + 0.015 + gap * 1.05);
  botCuSheet.visible = e > 0.02;
  botCompGroup.position.y = -(BOARD_T * 0.5 + gap * 2.45);
  viaGroup.scale.y = 1.0 + e * (nIn >= 4 ? 4.6 : 3.2);

  innerMeshes.forEach((m, idx) => {
    const frac = nIn === 1 ? 0 : (0.5 - idx / (nIn - 1));
    m.position.y = frac * gap * (nIn >= 4 ? 1.45 : 1.1);
    m.visible = e > 0.04;
  });
}
applyExplode();

// Smooth camera fly-to
let flyAnim = null;
function flyTo(xMm, yMm, colorHex = 0xff4f00, zoom = 26) {
  const tx = xMm - CX, tz = -(yMm - CY);
  beaconGroup.visible = true;
  beaconGroup.position.set(tx, BOARD_T * 0.5 + 0.2 + (explodePct / 100) * 12, tz);
  [beaconRing, beaconStem, beaconTip].forEach(m => m.material.color.setHex(colorHex));
  flyAnim = {
    t0: performance.now(), dur: 520,
    p0: camera.position.clone(), p1: new THREE.Vector3(tx + zoom * 0.45, zoom * 0.95, tz + zoom * 0.72),
    c0: controls.target.clone(), c1: new THREE.Vector3(tx, 0, tz),
  };
}

// UI Controls
const expEl = document.getElementById('explode');
expEl.addEventListener('input', () => {
  explodePct = Number(expEl.value);
  document.getElementById('explode-val').textContent = explodePct + '%';
  applyExplode();
});
document.getElementById('btn-top').onclick = () => { flyAnim = { t0: performance.now(), dur: 450, p0: camera.position.clone(), p1: new THREE.Vector3(0, maxDim * 1.45, 0.01), c0: controls.target.clone(), c1: new THREE.Vector3(0,0,0) }; };
document.getElementById('btn-bot').onclick = () => { flyAnim = { t0: performance.now(), dur: 450, p0: camera.position.clone(), p1: new THREE.Vector3(0, -maxDim * 1.45, 0.01), c0: controls.target.clone(), c1: new THREE.Vector3(0,0,0) }; };
document.getElementById('btn-iso').onclick = () => { flyAnim = { t0: performance.now(), dur: 450, p0: camera.position.clone(), p1: new THREE.Vector3(maxDim*0.72, maxDim*0.92, maxDim*0.88), c0: controls.target.clone(), c1: new THREE.Vector3(0,0,0) }; };
document.getElementById('btn-comps').onclick = (ev) => {
  const on = !topCompGroup.visible;
  topCompGroup.visible = on; botCompGroup.visible = on;
  ev.currentTarget.classList.toggle('active', on);
};
document.querySelectorAll('.swatch').forEach(sw => {
  sw.onclick = () => {
    document.querySelectorAll('.swatch').forEach(x => x.classList.remove('active'));
    sw.classList.add('active');
    const mk = sw.dataset.mask;
    topMat.map = buildSurfaceCanvas('top', mk); topMat.needsUpdate = true;
    botMat.map = buildSurfaceCanvas('bot', mk); botMat.needsUpdate = true;
  };
});

// Sidebar Tabs
let curTab = 'audit';
const checkedBom = new Set();
const panelBody = document.getElementById('panel-body');

function renderSidebar() {
  const ph = DATA.physics;
  const s = ph.summary;
  if (curTab === 'audit') {
    const verdictCls = ph.verdict === 'PASS' ? 'pass' : ph.verdict === 'FAIL' ? 'fail' : 'warn';
    let html = `
      <div class="kpi-grid">
        <div class="kpi"><div class="k">几何筛查</div><div class="v ${verdictCls}">${ph.verdict}</div></div>
        <div class="kpi"><div class="k">P0 阻断 / P1 警告</div><div class="v ${s.p0_blocking ? 'fail' : (s.p1_warnings ? 'warn' : 'pass')}">${s.p0_blocking} / ${s.p1_warnings}</div></div>
        <div class="kpi"><div class="k">外框碰撞 / 阻容穿线</div><div class="v ${(s.courtyard_overlap_count || s.passthrough_count) ? 'fail' : 'pass'}">${s.courtyard_overlap_count || 0} / ${s.passthrough_count}</div></div>
        <div class="kpi"><div class="k">非45°线 / 内层违例</div><div class="v pass">${s.non45_count} / ${s.inner_plane_signal_count}</div></div>
      </div>
      <div class="msg">盘中孔候选 ${s.via_in_pad_count} 处${s.via_in_pad_exempt_6l ? ' · 已按层数豁免，需核实塞孔工艺' : ''}</div>
      ${DATA.dfm_cost && DATA.dfm_cost.verified_local ? (() => {
        const vl = DATA.dfm_cost.verified_local;
        const elig = DATA.dfm_cost.free_prototype_local_eligible;
        return `<div class="dfm-card">
          <div class="row-top"><b>JLCPCB 经济工艺预检</b><span class="sev ${elig ? 'OK' : 'P1'}">${elig ? '本地项合规' : '需核查加价'}</span></div>
          <div>尺寸 ${vl.board_size_mm[0]}×${vl.board_size_mm[1]}mm · 最小过孔 ${vl.min_via_drill_mm ?? 'N/A'}mm（门槛 ≥${vl.economy_min_via_mm}mm）· G85 槽孔 ${vl.pth_g85_slots}${vl.unique_lcsc_c_codes != null ? ' · 立创料号 ' + vl.unique_lcsc_c_codes + ' 种' : ''}</div>
          <div class="dfm-muted">待结账页人工确认（UNMEASURED）：板厚 1.6mm · 铜厚 1oz · 阻焊/沉金面积 · 单片免费券</div>
        </div>`;
      })() : ''}
      <div class="sec-h">点击条目 3D 飞镜精确定位（共 ${ph.findings.length} 条）</div>
    `;
    if (ph.findings.length === 0) {
      html += `<div class="list-item"><div class="row-top"><span class="sev OK">CLEAN</span><span class="coord">0 项几何/物理违规</span></div><div class="msg">当前筛查范围内未发现异常。</div></div>`;
    } else {
      ph.findings.forEach((f, idx) => {
        html += `<div class="list-item" data-find="${idx}">
          <div class="row-top"><span class="sev ${f.severity}">${f.severity} · ${f.code}</span><span class="coord">(${f.x}, ${f.y}) mm</span></div>
          <div class="msg">${esc(f.message)}</div>
        </div>`;
      });
    }
    panelBody.innerHTML = html;
    panelBody.querySelectorAll('[data-find]').forEach(el => {
      el.onclick = () => {
        const f = ph.findings[Number(el.dataset.find)];
        flyTo(f.x, f.y, f.severity === 'P0' ? 0xef4444 : 0xff4f00, 24);
      };
    });
  } else if (curTab === 'ibom') {
    const sorted = [...DATA.components].sort((a, b) => a.des.localeCompare(b.des, undefined, { numeric: true }));
    panelBody.innerHTML = `
      <input class="search" id="bom-q" placeholder="搜索位号 / 阻容值 / 立创 C 编号 / 封装..." />
      <div class="sec-h">焊接进度：<span id="bom-prog">${checkedBom.size} / ${sorted.length}</span>（支持 C 编号速搜 · 点击 3D 定位）</div>
      <div id="bom-list"></div>
    `;
    const drawList = (q = '') => {
      const ql = q.trim().toLowerCase();
      const filtered = sorted.filter(c => !ql || c.des.toLowerCase().includes(ql) || (c.val||'').toLowerCase().includes(ql) || (c.device||'').toLowerCase().includes(ql) || (c.lcsc||'').toLowerCase().includes(ql) || (c.footprint||'').toLowerCase().includes(ql));
      const box = document.getElementById('bom-list');
      if (!filtered.length) {
        box.textContent = '没有匹配的器件，请尝试位号、型号或立创 C 编号。';
        return;
      }
      box.innerHTML = filtered.map(c => `
        <div class="list-item" data-des="${esc(c.des)}">
          <div class="row-top">
            <label style="display:flex;align-items:center;font-weight:800;font-size:13px;">
              <input type="checkbox" class="check-bom" data-chk="${esc(c.des)}" ${checkedBom.has(c.des) ? 'checked' : ''}/> ${esc(c.des)}${c.lcsc ? `<span class="lcsc-pill">${esc(c.lcsc)}</span>` : ''}
            </label>
            <span class="coord">L${c.layer} · (${c.x.toFixed(1)}, ${c.y.toFixed(1)})</span>
          </div>
          <div class="msg">${esc(c.val || c.device || 'SMD')}${c.footprint ? ' · ' + esc(c.footprint) : ''}</div>
        </div>
      `).join('');
      box.querySelectorAll('[data-des]').forEach(el => {
        el.onclick = (ev) => {
          if (ev.target.tagName === 'INPUT') return;
          const c = DATA.components.find(x => x.des === el.dataset.des);
          if (c) flyTo(c.x, c.y, 0x10b981, 22);
        };
      });
      box.querySelectorAll('[data-chk]').forEach(cb => {
        cb.onchange = () => {
          if (cb.checked) checkedBom.add(cb.dataset.chk); else checkedBom.delete(cb.dataset.chk);
          document.getElementById('bom-prog').textContent = `${checkedBom.size} / ${sorted.length}`;
        };
      });
    };
    drawList();
    document.getElementById('bom-q').oninput = (e) => drawList(e.target.value);
  } else {
    const rails = Object.entries(ph.power_rails_ipc2152 || {});
    const diffs = ph.differential_pairs || [];
    panelBody.innerHTML = `
      <div class="sec-h">电源网络 · 整条路径载流未测</div>
      <div class="msg">按 IPC-2221 经验式估算各线段，取最低值。温升假设 20°C。矩形铺铜面积按设计边界计算，未扣除避让。过孔合计假设全部并联，每孔 0.5 A。实际分流、铜颈与温升仍需验证。</div>
      ${rails.map(([net,r]) => `<div class="list-item">
        <b>${esc(net)}</b> · 最窄 ${r.min_width_mm} mm · 线段估算最低 ${r.ipc2152_max_amp_dt20c} A
        <div class="msg">${r.pours.map(p => esc(p.name) + (p.outline_area_mm2 == null ? ' 面积未测' : ' ' + p.outline_area_mm2 + ' mm²')).join(' · ') || '未检出同网铺铜'}</div>
        <div class="msg">${r.via_count} 个过孔${r.via_count ? ' · 假设并联合计 ' + r.via_sum_assuming_parallel_a + ' A' : ''}</div>
      </div>`).join('') || '未检测到命名电源轨'}
      <div class="sec-h" style="margin-top:16px;">差分对 / 开尔文等长核验</div>
      <table><thead><tr><th>线对</th><th>P / N 长度</th><th>偏差 ΔL</th></tr></thead><tbody>
        ${diffs.map(d => `<tr><td><b>${esc(d.pair)}</b></td><td>${d.len_p_mm}/${d.len_n_mm}</td><td style="color:${d.status==='PASS'?'#10b981':'#f59e0b'}">${d.skew_mm}mm</td></tr>`).join('') || '<tr><td colspan="3">当前板卡无差分/开尔文对</td></tr>'}
      </tbody></table>
    `;
  }
}

document.querySelectorAll('.tab').forEach(t => {
  t.onclick = () => {
    document.querySelectorAll('.tab').forEach(x => x.classList.remove('active'));
    t.classList.add('active');
    curTab = t.dataset.tab;
    renderSidebar();
  };
});
renderSidebar();

window.addEventListener('resize', () => {
  camera.aspect = wrap.clientWidth / wrap.clientHeight;
  camera.updateProjectionMatrix();
  renderer.setSize(wrap.clientWidth, wrap.clientHeight);
});

function animate(now) {
  requestAnimationFrame(animate);
  if (flyAnim) {
    const u = Math.min(1, (now - flyAnim.t0) / flyAnim.dur);
    const e = 1 - Math.pow(1 - u, 3);
    camera.position.lerpVectors(flyAnim.p0, flyAnim.p1, e);
    controls.target.lerpVectors(flyAnim.c0, flyAnim.c1, e);
    if (u >= 1) flyAnim = null;
  }
  if (beaconGroup.visible) {
    const pulse = 1.0 + 0.16 * Math.sin(now * 0.008);
    beaconRing.scale.set(pulse, pulse, 1);
  }
  controls.update();
  renderer.render(scene, camera);
}
animate(performance.now());
clearTimeout(window.studioTimer);
document.getElementById('load-note').hidden = true;
</script>
</body>
</html>
"""


def build_3d_studio_html(
    epcb2_path: Path,
    gerber_zip: Path,
    out_html: Path,
    title: str,
    budgets: dict[str, float] | None = None,
    px_per_mm: float = 20.0,
    bom_path: Path | None = None,
) -> dict[str, Any]:
    board = parse_epcb2(epcb2_path)
    physics = run_physics_audit(board, power_budgets_a=budgets)
    gko_bounds, textures, inner_planes = _rasterize_bundle_from_gerber(gerber_zip, px_per_mm=px_per_mm)
    if bom_path is None and gerber_zip.parent.is_dir():
        bom_cands = sorted(gerber_zip.parent.glob("*BOM*.csv"))
        if bom_cands:
            bom_path = bom_cands[0]
    bom_map = _load_bom_lcsc_map(bom_path)
    gerber_meta = audit_gerber_zip(gerber_zip)
    dfm_cost = audit_jlcpcb_dfm_cost(gerber_meta, bom_path=bom_path)

    comp_light = []
    for c in board["components"]:
        h_mm, kind = _classify_comp_height(c["des"], c["val"], c["device"], c["w"], c["h"])
        bmeta = bom_map.get(c["des"], {})
        comp_light.append({
            "des": c["des"],
            "val": c["val"],
            "device": c["device"],
            "lcsc": bmeta.get("lcsc", ""),
            "footprint": bmeta.get("footprint", ""),
            "x": c["x"],
            "y": c["y"],
            "angle": c["angle"],
            "layer": c["layer"],
            "w": c["w"],
            "h": c["h"],
            "height_mm": h_mm,
            "kind": kind,
        })

    payload = {
        "title": title,
        "layer_count": max(board["layer_count"], 2 + len(inner_planes)),
        "bounds": gko_bounds,
        "textures": textures,
        "inner_planes": inner_planes,
        "components": comp_light,
        "vias": [{"x": v["x"], "y": v["y"]} for v in board["vias"]],
        "physics": physics,
        "dfm_cost": dfm_cost,
    }

    html = HTML_TEMPLATE.replace("__TITLE__", escape(title)).replace(
        "__PAYLOAD_JSON__", json.dumps(payload, ensure_ascii=False).replace("<", r"\u003c")
    )
    out_html.parent.mkdir(parents=True, exist_ok=True)
    out_html.write_text(html, encoding="utf-8")
    return {
        "out_html": str(out_html),
        "size_kb": round(out_html.stat().st_size / 1024.0, 1),
        "layer_count": payload["layer_count"],
        "components": len(comp_light),
        "vias": len(board["vias"]),
        "inner_planes": len(inner_planes),
        "lcsc_tagged_components": sum(1 for c in comp_light if c["lcsc"]),
        "physics_verdict": physics["verdict"],
    }


def main() -> int:
    ap = argparse.ArgumentParser(description="Generate a single-file interactive 3D PBR Review & iBOM Studio HTML from any .eprj3 + Gerber ZIP.")
    ap.add_argument("--case", type=Path, help="Case directory containing project/ and outputs/")
    ap.add_argument("--epcb2", type=Path, help="Direct .epcb2 path")
    ap.add_argument("--gerber", type=Path, help="Direct Gerber ZIP path")
    ap.add_argument("--bom", type=Path, default=None, help="Optional BOM CSV path for LCSC C-code iBOM search")
    ap.add_argument("--title", type=str, default=None, help="Display title")
    ap.add_argument("--out", type=Path, required=True, help="Output HTML file path")
    ap.add_argument("--px-per-mm", type=float, default=20.0, help="Texture raster resolution (default 20 px/mm = 508 DPI for fast web load)")
    args = ap.parse_args()

    epcb2_path = args.epcb2
    gerber_zip = args.gerber
    bom_path = args.bom
    title = args.title
    if args.case:
        if not epcb2_path:
            epcb2_path = sorted((args.case / "project").rglob("*.epcb2"))[0]
        if not gerber_zip:
            gerber_zip = sorted((args.case / "outputs").glob("*Gerber*.zip"))[0]
        if not bom_path:
            bom_cands = sorted((args.case / "outputs").glob("*BOM*.csv"))
            bom_path = bom_cands[0] if bom_cands else None
        if not title:
            title = args.case.name
    if not epcb2_path or not gerber_zip:
        ap.error("Provide --case <dir> or both --epcb2 and --gerber.")

    info = build_3d_studio_html(epcb2_path, gerber_zip, args.out, title=title or epcb2_path.stem, px_per_mm=args.px_per_mm, bom_path=bom_path)
    print(json.dumps(info, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
