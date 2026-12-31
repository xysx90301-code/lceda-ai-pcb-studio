"""Universal EasyEDA Pro (.epcb2) Physical, Electrical & Geometry Audit Engine.

Directly parses ANY multi-section .epcb2 file (embedded FOOTPRINT sections + active PCB
primitives with delete-tombstone replay) and optional Gerber ZIP to audit:
  1. IPC-2221 trace current estimate (dT <= 20C, 1oz outer / 0.5oz inner) & via ampacity
  2. Outward-ray acute-angle acid traps (< 88 deg at any junction/pad/via) & non-45 deg traces
  3. 2-layer / 4-layer Via-in-Pad violations (auto-exempts 6L+ JLCPCB resin-plugged vias)
  4. Same-layer passive component passthrough (signal trace sneaking between 2 SMD pads)
  5. Inner reference-plane contamination (signal traces on dedicated In1/In2 planes)
  6. Differential-pair & 4-wire Kelvin sense length skew (Delta-L)
  7. Annotated 2D SVG diagnostic overlay with exact (x, y) callout markers

Usage:
  python tools/physics_audit.py --epcb2 cases/01_breath555_matrix_v2/project/pcb/PCB1.epcb2 --svg tmp/diag.svg
  python tools/physics_audit.py --case cases/01_breath555_matrix_v2 --json tmp/matrix_physics.json --svg tmp/matrix_diag.svg
"""
from __future__ import annotations

import argparse
from html import escape
import json
import math
import re
import sys
from collections import defaultdict
from pathlib import Path
from typing import Any

MIL_TO_MM = 0.0254
OUTER_CU_THICK_MIL = 1.378  # 1 oz copper
INNER_CU_THICK_MIL = 0.689  # 0.5 oz copper


def ipc2152_ampacity(width_mm: float, is_outer: bool = True, dt_c: float = 20.0) -> float:
    """IPC-2221 empirical trace screen. Legacy function and JSON names retained."""
    w_mil = max(0.1, width_mm / MIL_TO_MM)
    thick_mil = OUTER_CU_THICK_MIL if is_outer else INNER_CU_THICK_MIL
    area_sq_mil = w_mil * thick_mil
    k = 0.048 if is_outer else 0.024
    return round(k * (dt_c ** 0.44) * (area_sq_mil ** 0.725), 2)


def _point_to_seg_dist(px: float, py: float, x1: float, y1: float, x2: float, y2: float) -> float:
    dx, dy = x2 - x1, y2 - y1
    l2 = dx * dx + dy * dy
    if l2 < 1e-12:
        return math.hypot(px - x1, py - y1)
    t = max(0.0, min(1.0, ((px - x1) * dx + (py - y1) * dy) / l2))
    return math.hypot(px - (x1 + t * dx), py - (y1 + t * dy))


def _segments_intersect(a1: tuple[float, float], a2: tuple[float, float], b1: tuple[float, float], b2: tuple[float, float]) -> bool:
    def ccw(p1: tuple[float, float], p2: tuple[float, float], p3: tuple[float, float]) -> float:
        return (p3[1] - p1[1]) * (p2[0] - p1[0]) - (p2[1] - p1[1]) * (p3[0] - p1[0])

    d1, d2 = ccw(a1, a2, b1), ccw(a1, a2, b2)
    d3, d4 = ccw(b1, b2, a1), ccw(b1, b2, a2)
    if ((d1 > 0 and d2 < 0) or (d1 < 0 and d2 > 0)) and ((d3 > 0 and d4 < 0) or (d3 < 0 and d4 > 0)):
        return True
    return False


def _parse_poly_path_mm(path: Any) -> list[tuple[float, float]]:
    """Extract (x, y) vertices in mm from EasyEDA Pro POLY/FILL path arrays without misreading arc angles."""
    if not isinstance(path, list) or len(path) < 2:
        return []
    pts: list[tuple[float, float]] = []
    i = 0
    if isinstance(path[0], (int, float)) and isinstance(path[1], (int, float)):
        pts.append((float(path[0]) * MIL_TO_MM, float(path[1]) * MIL_TO_MM))
        i = 2
    cmd = "L"
    while i < len(path):
        el = path[i]
        if isinstance(el, str):
            cmd = el.upper()
            i += 1
            continue
        if cmd in ("L", "M"):
            if i + 1 < len(path) and isinstance(path[i + 1], (int, float)):
                pts.append((float(path[i]) * MIL_TO_MM, float(path[i + 1]) * MIL_TO_MM))
                i += 2
            else:
                i += 1
        elif cmd in ("ARC", "CARC"):
            if i + 2 < len(path) and isinstance(path[i + 1], (int, float)) and isinstance(path[i + 2], (int, float)):
                pts.append((float(path[i + 1]) * MIL_TO_MM, float(path[i + 2]) * MIL_TO_MM))
                i += 3
            else:
                i += 1
        elif cmd == "R":
            if i + 3 < len(path) and all(isinstance(path[i + k], (int, float)) for k in range(4)):
                x, y = float(path[i]) * MIL_TO_MM, float(path[i + 1]) * MIL_TO_MM
                w, h = float(path[i + 2]) * MIL_TO_MM, float(path[i + 3]) * MIL_TO_MM
                pts.extend([(x, y), (x + w, y), (x + w, y - h), (x, y - h)])
                i += 6
            else:
                i += 1
        elif cmd == "CIRCLE":
            if i + 2 < len(path) and all(isinstance(path[i + k], (int, float)) for k in range(3)):
                cx, cy, r = float(path[i]) * MIL_TO_MM, float(path[i + 1]) * MIL_TO_MM, float(path[i + 2]) * MIL_TO_MM
                pts.extend([(cx - r, cy - r), (cx + r, cy + r)])
                i += 3
            else:
                i += 1
        else:
            i += 1
    return pts


def parse_epcb2(epcb2_path: Path) -> dict[str, Any]:
    """Parse multi-section EasyEDA Pro .epcb2 into normalized millimeter geometry."""
    footprints: dict[str, dict[str, dict[str, Any]]] = {}
    footprint_bodies: dict[str, dict[str, list[tuple[float, float]]]] = {}
    footprint_silks: dict[str, dict[str, list[tuple[float, float]]]] = {}
    pcb_records: dict[tuple[str, str], dict[str, Any]] = {}

    cur_doc_type: str | None = None
    cur_doc_uuid: str | None = None

    with epcb2_path.open("r", encoding="utf-8", errors="replace") as f:
        for raw in f:
            if "||" not in raw:
                continue
            head, payload = raw.split("||", 1)
            payload = payload.rstrip("|\r\n")
            try:
                jh = json.loads(head)
            except Exception:
                continue
            rtype = str(jh.get("type", ""))
            rid = str(jh.get("id", ""))

            if rtype == "DOCHEAD" and payload:
                try:
                    jd = json.loads(payload)
                except Exception:
                    continue
                cur_doc_type = jd.get("docType")
                cur_doc_uuid = str(jd.get("uuid", ""))
                if cur_doc_type == "FOOTPRINT" and cur_doc_uuid:
                    footprints.setdefault(cur_doc_uuid, {})
                    footprint_bodies.setdefault(cur_doc_uuid, {})
                    footprint_silks.setdefault(cur_doc_uuid, {})
                continue

            if cur_doc_type == "FOOTPRINT" and cur_doc_uuid:
                if rtype == "PAD":
                    if payload:
                        try:
                            footprints[cur_doc_uuid][rid] = json.loads(payload)
                        except Exception:
                            pass
                    else:
                        footprints[cur_doc_uuid].pop(rid, None)
                elif rtype in ("POLY", "FILL"):
                    if payload:
                        try:
                            jv = json.loads(payload)
                            lid = int(jv.get("layerId", 0) or 0)
                            if lid in (3, 48):
                                pts = _parse_poly_path_mm(jv.get("path"))
                                if pts:
                                    if lid == 48:
                                        footprint_bodies[cur_doc_uuid][f"{rtype}:{rid}"] = pts
                                    else:
                                        footprint_silks[cur_doc_uuid][f"{rtype}:{rid}"] = pts
                        except Exception:
                            pass
                    else:
                        footprint_bodies[cur_doc_uuid].pop(f"{rtype}:{rid}", None)
                        footprint_silks[cur_doc_uuid].pop(f"{rtype}:{rid}", None)
            elif cur_doc_type == "PCB":
                if payload:
                    try:
                        pcb_records[(rtype, rid)] = json.loads(payload)
                    except Exception:
                        pass
                else:
                    pcb_records.pop((rtype, rid), None)

    # Active copper layers
    copper_layers: dict[int, dict[str, Any]] = {}
    for (t, _), v in pcb_records.items():
        if t == "LAYER" and v.get("use") and v.get("layerType") in ("TOP", "BOTTOM", "INNER", "SIGNAL", "PLANE"):
            lid = int(v["layerId"])
            copper_layers[lid] = {
                "layer_id": lid,
                "layer_type": v.get("layerType"),
                "name": v.get("layerName", f"L{lid}"),
            }

    # Map ATTR (Designator / Footprint) and PAD_NET by component id
    attrs_by_parent: dict[str, dict[str, str]] = defaultdict(dict)
    pad_nets: dict[tuple[str, str], str] = {}
    for (t, rid), v in pcb_records.items():
        if t == "ATTR":
            pid = str(v.get("parentId") or "")
            if pid and v.get("key"):
                attrs_by_parent[pid][str(v["key"])] = str(v.get("value") or "")
        elif t == "PAD_NET":
            try:
                arr = json.loads(rid)
                if isinstance(arr, list) and len(arr) >= 4:
                    pad_nets[(str(arr[1]), str(arr[3]))] = str(v.get("padNet") or "")
            except Exception:
                pass

    # Reconstruct components & exact world-space pads (in mm)
    components: list[dict[str, Any]] = []
    all_pads: list[dict[str, Any]] = []
    for (t, cid), v in pcb_records.items():
        if t != "COMPONENT":
            continue
        cx_mm = float(v.get("x", 0.0)) * MIL_TO_MM
        cy_mm = float(v.get("y", 0.0)) * MIL_TO_MM
        ang_deg = float(v.get("angle", 0.0))
        layer_id = int(v.get("layerId", 1))
        a_map = attrs_by_parent.get(cid, {})
        raw_attrs = v.get("attrs") or {}
        des = a_map.get("Designator") or raw_attrs.get("Designator") or cid[:6]
        val = raw_attrs.get("Name") or a_map.get("Name") or ""
        fp_uuid = a_map.get("Footprint", "")
        dev_name = ""
        dn_raw = raw_attrs.get("DeviceName", "")
        if dn_raw:
            try:
                dev_name = json.loads(dn_raw).get("name", "")
            except Exception:
                dev_name = str(dn_raw)

        rad = math.radians(ang_deg)
        ca, sa = math.cos(rad), math.sin(rad)
        mirror = -1.0 if layer_id == 2 else 1.0

        comp_pads: list[dict[str, Any]] = []
        fp_pad_map = footprints.get(fp_uuid, {})
        for pid, pv in fp_pad_map.items():
            lx = float(pv.get("centerX", 0.0)) * MIL_TO_MM * mirror
            ly = float(pv.get("centerY", 0.0)) * MIL_TO_MM
            wx = cx_mm + lx * ca - ly * sa
            wy = cy_mm + lx * sa + ly * ca
            dp = pv.get("defaultPad") or {}
            pw = float(dp.get("width", 24.0)) * MIL_TO_MM
            ph = float(dp.get("height", dp.get("width", 24.0))) * MIL_TO_MM
            rotation = math.radians(float(pv.get("padAngle") or 0) * mirror) + math.atan2(sa, ca)
            ac, asi = abs(math.cos(rotation)), abs(math.sin(rotation))
            pw, ph = ac * pw + asi * ph, asi * pw + ac * ph
            if dp.get("padType") == "POLYGON":
                vertices = _parse_poly_path_mm(dp.get("path"))
                if vertices:
                    xs = [cx_mm + x * mirror * ca - y * sa for x, y in vertices]
                    ys = [cy_mm + x * mirror * sa + y * ca for x, y in vertices]
                    wx, wy = (min(xs)+max(xs))/2, (min(ys)+max(ys))/2
                    pw, ph = max(xs)-min(xs), max(ys)-min(ys)
            hole = pv.get("hole")
            hole_mm = float(hole.get("width", 0.0)) * MIL_TO_MM if isinstance(hole, dict) else 0.0
            pad_layer = int(pv.get("layerId", layer_id))
            if hole_mm > 0 or pad_layer == 12:
                eff_layer = 12  # Multi-layer TH
            else:
                eff_layer = 2 if (layer_id == 2 and pad_layer == 1) else (1 if (layer_id == 2 and pad_layer == 2) else pad_layer)
            net = pad_nets.get((cid, pid), "")
            pad_obj = {
                "des": des,
                "pin": str(pv.get("num", "")),
                "x": round(wx, 3),
                "y": round(wy, 3),
                "w": round(pw, 3),
                "h": round(ph, 3),
                "hole": round(hole_mm, 3),
                "layer": eff_layer,
                "net": net,
            }
            comp_pads.append(pad_obj)
            all_pads.append(pad_obj)

        body_xs: list[float] = []
        body_ys: list[float] = []
        for p in comp_pads:
            body_xs.extend([p["x"] - p["w"] * 0.5, p["x"] + p["w"] * 0.5])
            body_ys.extend([p["y"] - p["h"] * 0.5, p["y"] + p["h"] * 0.5])
        for pts in footprint_bodies.get(fp_uuid, {}).values():
            for lx, ly in pts:
                lxm = lx * mirror
                body_xs.append(cx_mm + lxm * ca - ly * sa)
                body_ys.append(cy_mm + lxm * sa + ly * ca)

        silk_xs, silk_ys = list(body_xs), list(body_ys)
        for pts in footprint_silks.get(fp_uuid, {}).values():
            for lx, ly in pts:
                lxm = lx * mirror
                silk_xs.append(cx_mm + lxm * ca - ly * sa)
                silk_ys.append(cy_mm + lxm * sa + ly * ca)

        if body_xs and body_ys:
            min_x, max_x = min(body_xs), max(body_xs)
            min_y, max_y = min(body_ys), max(body_ys)
            bw, bh = max(1.2, max_x - min_x), max(1.2, max_y - min_y)
            courtyard = [round(min_x, 3), round(max_x, 3), round(min_y, 3), round(max_y, 3)]
            silk_box = [round(min(silk_xs), 3), round(max(silk_xs), 3), round(min(silk_ys), 3), round(max(silk_ys), 3)]
        else:
            bw, bh = 2.0, 1.4
            courtyard = [round(cx_mm - 1.0, 3), round(cx_mm + 1.0, 3), round(cy_mm - 0.7, 3), round(cy_mm + 0.7, 3)]
            silk_box = list(courtyard)

        components.append({
            "id": cid,
            "des": des,
            "val": val,
            "device": dev_name,
            "x": round(cx_mm, 3),
            "y": round(cy_mm, 3),
            "angle": round(ang_deg, 1),
            "layer": layer_id,
            "w": round(bw, 3),
            "h": round(bh, 3),
            "courtyard": courtyard,
            "silk_box": silk_box,
            "pads": comp_pads,
        })

    # Reconstruct active copper traces (LINE on active copper layers)
    traces: list[dict[str, Any]] = []
    for (t, tid), v in pcb_records.items():
        if t != "LINE":
            continue
        lid = int(v.get("layerId", 0))
        if lid not in copper_layers:
            continue
        x1 = float(v.get("startX", 0.0)) * MIL_TO_MM
        y1 = float(v.get("startY", 0.0)) * MIL_TO_MM
        x2 = float(v.get("endX", 0.0)) * MIL_TO_MM
        y2 = float(v.get("endY", 0.0)) * MIL_TO_MM
        w_mm = float(v.get("width", 10.0)) * MIL_TO_MM
        length = math.hypot(x2 - x1, y2 - y1)
        traces.append({
            "id": tid,
            "net": str(v.get("netName") or ""),
            "layer": lid,
            "x1": round(x1, 3),
            "y1": round(y1, 3),
            "x2": round(x2, 3),
            "y2": round(y2, 3),
            "width_mm": round(w_mm, 3),
            "length_mm": round(length, 3),
        })

    # Reconstruct active vias
    vias: list[dict[str, Any]] = []
    for (t, vid), v in pcb_records.items():
        if t != "VIA":
            continue
        vias.append({
            "id": vid,
            "net": str(v.get("netName") or ""),
            "x": round(float(v.get("centerX", 0.0)) * MIL_TO_MM, 3),
            "y": round(float(v.get("centerY", 0.0)) * MIL_TO_MM, 3),
            "drill_mm": round(float(v.get("holeDiameter", 12.0)) * MIL_TO_MM, 3),
            "od_mm": round(float(v.get("viaDiameter", 24.0)) * MIL_TO_MM, 3),
        })

    pours = []
    for (kind, _), rec in pcb_records.items():
        if kind != "POUR" or rec.get("layerId") not in copper_layers:
            continue
        paths = rec.get("path") or []
        rect = paths[0] if len(paths) == 1 and isinstance(paths[0], list) else []
        area = None
        if len(rect) >= 5 and rect[0] == "R" and not any(rect[5:]):
            area = round(abs(rect[3] * rect[4]) * MIL_TO_MM**2, 3)
        elif len(rect) >= 7 and isinstance(rect[0], (int, float)) and rect[2] == "L":
            coords = [float(v) for v in rect if isinstance(v, (int, float))]
            pts = [(coords[k] * MIL_TO_MM, coords[k + 1] * MIL_TO_MM) for k in range(0, len(coords) - 1, 2)]
            if len(pts) >= 3:
                s = sum(pts[k][0] * pts[(k + 1) % len(pts)][1] - pts[(k + 1) % len(pts)][0] * pts[k][1] for k in range(len(pts)))
                area = round(abs(s) * 0.5, 3)
        lid = rec["layerId"]
        pours.append({"net": rec.get("netName"), "layer": lid,
                      "name": rec.get("name") or copper_layers[lid]["name"],
                      "outline_area_mm2": area})

    # Source outline. R encodes top-left, width, height, rotation and corner radius.
    out_xs: list[float] = []
    out_ys: list[float] = []
    for (t, _), v in pcb_records.items():
        if int(v.get("layerId", 0)) == 11:
            if t == "LINE":
                out_xs.extend([float(v.get("startX", 0)) * MIL_TO_MM, float(v.get("endX", 0)) * MIL_TO_MM])
                out_ys.extend([float(v.get("startY", 0)) * MIL_TO_MM, float(v.get("endY", 0)) * MIL_TO_MM])
            elif t == "POLY":
                for x, y in _parse_poly_path_mm(v.get("path")):
                    out_xs.append(x)
                    out_ys.append(y)
            elif t == "RECT":
                for kx in ("dotX1", "dotX2", "x"):
                    if isinstance(v.get(kx), (int, float)):
                        out_xs.append(float(v[kx]) * MIL_TO_MM)
                for ky in ("dotY1", "dotY2", "y"):
                    if isinstance(v.get(ky), (int, float)):
                        out_ys.append(float(v[ky]) * MIL_TO_MM)

    if not out_xs or (max(out_xs) - min(out_xs)) < 5.0:
        pts_x = [c["x"] for c in components] + [t["x1"] for t in traces] + [v["x"] for v in vias]
        pts_y = [c["y"] for c in components] + [t["y1"] for t in traces] + [v["y"] for v in vias]
        min_x, max_x = (min(pts_x) - 2.0, max(pts_x) + 2.0) if pts_x else (0.0, 50.0)
        min_y, max_y = (min(pts_y) - 2.0, max(pts_y) + 2.0) if pts_y else (0.0, 50.0)
    else:
        min_x, max_x = min(out_xs), max(out_xs)
        min_y, max_y = min(out_ys), max(out_ys)

    return {
        "source": epcb2_path.name,
        "layer_count": max(2, len(copper_layers)),
        "copper_layers": copper_layers,
        "bounds_mm": {
            "min_x": round(min_x, 3),
            "max_x": round(max_x, 3),
            "min_y": round(min_y, 3),
            "max_y": round(max_y, 3),
            "width_mm": round(max_x - min_x, 3),
            "height_mm": round(max_y - min_y, 3),
        },
        "components": components,
        "pads": all_pads,
        "pours": pours,
        "traces": traces,
        "vias": vias,
    }


def run_physics_audit(
    board: dict[str, Any],
    power_budgets_a: dict[str, float] | None = None,
    allow_vip: bool | None = None,
) -> dict[str, Any]:
    """Run physical, electrical & geometry checks on normalized board data."""
    layer_count = int(board["layer_count"])
    if allow_vip is None:
        allow_vip = layer_count >= 6  # JLCPCB 6L+ supports free resin-plugged Via-in-Pad

    findings: list[dict[str, Any]] = []
    traces = board["traces"]
    vias = board["vias"]
    components = board["components"]

    # 1. Non-45° active trace check (> 0.25 mm)
    non45_hits = []
    for s in traces:
        if s["length_mm"] <= 0.25:
            continue
        ang = math.degrees(math.atan2(s["y2"] - s["y1"], s["x2"] - s["x1"])) % 180.0
        if not any(abs(ang - target) <= 2.0 for target in (0.0, 45.0, 90.0, 135.0, 180.0)):
            non45_hits.append(s)
            findings.append({
                "severity": "P1",
                "code": "NON_45_TRACE",
                "net": s["net"],
                "layer": s["layer"],
                "x": round((s["x1"] + s["x2"]) * 0.5, 2),
                "y": round((s["y1"] + s["y2"]) * 0.5, 2),
                "message": f"Non-45° trace on {s['net'] or 'UNNAMED'} (L{s['layer']}, {round(ang,1)}°, len={s['length_mm']}mm)",
            })

    # 2. Outward-ray acute-angle acid-trap check (< 85 deg between rays sharing a vertex on same layer & net)
    node_rays: dict[tuple[int, int, int], list[tuple[float, str, float, float]]] = defaultdict(list)
    for s in traces:
        if s["length_mm"] < 0.25:
            continue
        k1 = (s["layer"], int(round(s["x1"] * 20)), int(round(s["y1"] * 20)))
        k2 = (s["layer"], int(round(s["x2"] * 20)), int(round(s["y2"] * 20)))
        a12 = math.degrees(math.atan2(s["y2"] - s["y1"], s["x2"] - s["x1"])) % 360.0
        a21 = (a12 + 180.0) % 360.0
        node_rays[k1].append((a12, s["net"], s["x1"], s["y1"]))
        node_rays[k2].append((a21, s["net"], s["x2"], s["y2"]))

    acute_count = 0
    for (lid, _, _), rays in node_rays.items():
        if len(rays) < 2:
            continue
        # Skip intentional M3 mounting-hole 8-via radial GND spoke hubs (>=4 GND rays at same vertex)
        if len(rays) >= 4 and all((r[1] or "").upper() in ("GND", "PGND", "AGND", "DGND") for r in rays):
            continue
        rays_sorted = sorted(rays, key=lambda r: r[0])
        for i in range(len(rays_sorted)):
            a1, net1, rx, ry = rays_sorted[i]
            a2, net2, _, _ = rays_sorted[(i + 1) % len(rays_sorted)]
            diff = (a2 - a1) % 360.0
            if 5.0 < diff < 85.0:
                acute_count += 1
                findings.append({
                    "severity": "P1",
                    "code": "OUTWARD_ACUTE_ANGLE",
                    "net": net1 or net2,
                    "layer": lid,
                    "x": round(rx, 2),
                    "y": round(ry, 2),
                    "message": f"Acute outward-ray angle ({diff:.1f}°) acid-trap risk on {net1 or 'UNNAMED'} (L{lid})",
                })

    # 3. Via-in-Pad check (P0 on 2L/4L boards)
    vip_count = 0
    for v in vias:
        vx, vy = v["x"], v["y"]
        hit = None
        for c in components:
            for p in c["pads"]:
                if p["hole"] > 0 or p["layer"] == 12:
                    continue
                if abs(vx - p["x"]) < p["w"] * 0.42 and abs(vy - p["y"]) < p["h"] * 0.42:
                    hit = (c["des"], p["pin"], p["net"])
                    break
            if hit:
                break
        if hit:
            vip_count += 1
            if not allow_vip:
                findings.append({
                    "severity": "P0",
                    "code": "VIA_IN_PAD_2L_4L",
                    "net": v["net"] or hit[2],
                    "designator": hit[0],
                    "layer": 1,
                    "x": vx,
                    "y": vy,
                    "message": f"Via-in-Pad on {hit[0]}.{hit[1]} ({v['net'] or hit[2]}) forbidden on {layer_count}L economy PCB",
                })

    # 4. Same-layer 2-pin passive component passthrough check
    passthrough_count = 0
    for c in components:
        if not re.match(r"^(R|C|L|F|D)\d+$", c["des"], re.IGNORECASE):
            continue
        smd_pads = [p for p in c["pads"] if p["hole"] == 0 and p["layer"] in (1, 2)]
        if len(smd_pads) != 2:
            continue
        p1, p2 = smd_pads[0], smd_pads[1]
        if p1["layer"] != p2["layer"]:
            continue
        pad_dist = math.hypot(p2["x"] - p1["x"], p2["y"] - p1["y"])
        if not (0.5 <= pad_dist <= 4.0):
            continue
        pad_nets_set = {p1["net"], p2["net"]} - {""}
        mx, my = (p1["x"] + p2["x"]) * 0.5, (p1["y"] + p2["y"]) * 0.5
        for s in traces:
            if s["layer"] != p1["layer"] or s["length_mm"] < 0.25:
                continue
            if s["net"] and s["net"] in pad_nets_set:
                continue
            if _segments_intersect((p1["x"], p1["y"]), (p2["x"], p2["y"]), (s["x1"], s["y1"]), (s["x2"], s["y2"])) or \
               _point_to_seg_dist(mx, my, s["x1"], s["y1"], s["x2"], s["y2"]) <= 0.25:
                passthrough_count += 1
                findings.append({
                    "severity": "P1",
                    "code": "COMPONENT_PASSTHROUGH",
                    "net": s["net"],
                    "designator": c["des"],
                    "layer": p1["layer"],
                    "x": round(mx, 2),
                    "y": round(my, 2),
                    "message": f"Same-layer trace {s['net'] or 'UNNAMED'} passes underneath {c['des']} pads on L{p1['layer']}",
                })
                break

    # 5. Inner reference-plane signal contamination
    # 4L: In1/In2 (all inner layers) carry 0 routed signal tracks > 0.15 mm.
    # 6L: L1=Top, In1(15)=GND1, In2(16)=SIG_HS (shielded routing allowed), In3(17)=PWR_SPLIT, In4(18)=GND2, L6=Bottom
    #     -> Dedicated reference planes In1/In3/In4 must carry 0 non-power/non-GND routed signal tracks > 0.15 mm.
    inner_signal_count = 0
    if layer_count == 4:
        for s in traces:
            if s["layer"] not in (1, 2) and s["length_mm"] > 0.15:
                inner_signal_count += 1
                findings.append({
                    "severity": "P0",
                    "code": "INNER_PLANE_SIGNAL_TRACE",
                    "net": s["net"],
                    "layer": s["layer"],
                    "x": round((s["x1"] + s["x2"]) * 0.5, 2),
                    "y": round((s["y1"] + s["y2"]) * 0.5, 2),
                    "message": f"Signal trace {s['net'] or 'UNNAMED'} (len={s['length_mm']}mm) contaminates 4L inner plane L{s['layer']}",
                })
    elif layer_count == 6:
        sorted_inner_ids = sorted(lid for lid in board["copper_layers"] if lid not in (1, 2))
        # Dedicated reference planes: In1 (idx 0 = GND1), In3 (idx 2 = PWR), In4 (idx 3 = GND2)
        plane_ids = {sorted_inner_ids[i] for i in (0, 2, 3) if i < len(sorted_inner_ids)}
        for s in traces:
            if s["layer"] in plane_ids and s["length_mm"] > 0.15:
                inner_signal_count += 1
                findings.append({
                    "severity": "P0",
                    "code": "INNER_PLANE_SIGNAL_TRACE",
                    "net": s["net"],
                    "layer": s["layer"],
                    "x": round((s["x1"] + s["x2"]) * 0.5, 2),
                    "y": round((s["y1"] + s["y2"]) * 0.5, 2),
                    "message": f"Signal trace {s['net'] or 'UNNAMED'} (len={s['length_mm']}mm) contaminates 6L reference plane L{s['layer']}",
                })

    # 6. IPC-2221 Power-rail ampacity & via-array budget check
    power_net_rx = re.compile(r"^(VIN|VBUS|VBAT|VOUT|5V|3V3|3\.3V|12V|20V|24V|SW\d*|VDD.*|VCC.*)(?:_.*)?$", re.IGNORECASE)
    net_stats: dict[str, dict[str, Any]] = {}
    for s in traces:
        net = s["net"]
        if not net:
            continue
        is_outer = s["layer"] in (1, 2)
        amp = ipc2152_ampacity(s["width_mm"], is_outer=is_outer, dt_c=20.0)
        st = net_stats.setdefault(net, {"min_w_mm": s["width_mm"], "max_w_mm": s["width_mm"], "min_amp": amp, "total_len_mm": 0.0, "vias": 0, "sample_xy": (s["x1"], s["y1"]), "layer": s["layer"]})
        st["total_len_mm"] += s["length_mm"]
        st["min_w_mm"] = min(st["min_w_mm"], s["width_mm"])
        if amp < st["min_amp"]:
            st["min_amp"] = amp
            st["sample_xy"] = (round((s["x1"] + s["x2"]) * 0.5, 2), round((s["y1"] + s["y2"]) * 0.5, 2))
            st["layer"] = s["layer"]
        st["max_w_mm"] = max(st["max_w_mm"], s["width_mm"])
    for v in vias:
        if v["net"] in net_stats:
            net_stats[v["net"]]["vias"] += 1

    power_report: dict[str, dict[str, Any]] = {}
    budgets = power_budgets_a or {}
    for net, st in sorted(net_stats.items()):
        if not (power_net_rx.match(net) or net in budgets):
            continue
        req_a = budgets.get(net)
        via_cap_a = round(st["vias"] * 0.5, 2) if st["vias"] > 0 else None
        status = "UNMEASURED" if req_a is None else "PASS"
        if req_a is not None:
            if st["min_amp"] < req_a:
                status = "FAIL"
                findings.append({
                    "severity": "P0",
                    "code": "IPC2152_AMPACITY_UNDERSIZED",
                    "net": net,
                    "layer": st["layer"],
                    "x": st["sample_xy"][0],
                    "y": st["sample_xy"][1],
                    "message": f"Power net {net} min width {st['min_w_mm']:.2f}mm carries ~{st['min_amp']}A (< required {req_a}A @ dT=20°C)",
                })
            if via_cap_a is not None and via_cap_a < req_a:
                status = "FAIL"
                findings.append({
                    "severity": "P1",
                    "code": "VIA_ARRAY_UNDERSIZED",
                    "net": net,
                    "layer": st["layer"],
                    "x": st["sample_xy"][0],
                    "y": st["sample_xy"][1],
                    "message": f"Power net {net} has {st['vias']} via(s) (~{via_cap_a}A) < required {req_a}A budget",
                })
        power_report[net] = {
            "min_width_mm": round(st["min_w_mm"], 3),
            "max_width_mm": round(st["max_w_mm"], 3),
            "ipc2152_max_amp_dt20c": st["min_amp"],
            "via_count": st["vias"],
            "total_len_mm": round(st["total_len_mm"], 2),
            "pours": [p for p in board.get("pours", []) if p["net"] == net],
            "via_sum_assuming_parallel_a": via_cap_a,
            "path_status": "UNMEASURED",
            "required_amp": req_a,
            "status": status,
        }

    missing_budgets = sorted(set(budgets) - power_report.keys())

    # 7. Differential-pair & Kelvin sense length skew + same-group same-layer check
    net_layers: dict[str, set[int]] = defaultdict(set)
    for s in traces:
        if s["net"]:
            net_layers[s["net"]].add(s["layer"])

    diff_pairs: list[dict[str, Any]] = []
    seen_pairs: set[str] = set()
    split_group_layer_count = 0
    for net in sorted(net_stats):
        m = re.match(r"^(.+?)(_SP|_DP|_D\+|_P|_H|1P|2P|\+)$", net, re.IGNORECASE)
        if not m:
            continue
        prefix, suf = m.group(1), m.group(2).upper()
        partner_sufs = {"_SP": "_SN", "_DP": "_DM", "_D+": "_D-", "_P": "_N", "_H": "_L", "1P": "1N", "2P": "2N", "+": "-"}
        partner = prefix + partner_sufs[suf]
        if partner in net_stats and prefix not in seen_pairs:
            seen_pairs.add(prefix)
            lp = round(net_stats[net]["total_len_mm"], 3)
            ln = round(net_stats[partner]["total_len_mm"], 3)
            skew = round(abs(lp - ln), 3)
            layers_p = sorted(net_layers.get(net, set()))
            layers_n = sorted(net_layers.get(partner, set()))
            same_layers = layers_p == layers_n
            if not same_layers:
                split_group_layer_count += 1
                findings.append({
                    "severity": "P0",
                    "code": "SPLIT_GROUP_LAYER",
                    "net": f"{net}/{partner}",
                    "layer": net_stats[net]["layer"],
                    "x": net_stats[net]["sample_xy"][0],
                    "y": net_stats[net]["sample_xy"][1],
                    "message": f"Matched pair {net}/{partner} split across copper layers ({layers_p} vs {layers_n})",
                })
            pair_status = "PASS" if (skew <= 1.0 and same_layers) else "FAIL"
            if skew > 1.0:
                findings.append({
                    "severity": "P1",
                    "code": "DIFF_PAIR_SKEW",
                    "net": f"{net}/{partner}",
                    "layer": net_stats[net]["layer"],
                    "x": net_stats[net]["sample_xy"][0],
                    "y": net_stats[net]["sample_xy"][1],
                    "message": f"Differential/Kelvin pair {net}/{partner} length skew {skew:.2f}mm (> 1.00mm limit)",
                })
            diff_pairs.append({
                "pair": f"{net} / {partner}",
                "len_p_mm": lp,
                "len_n_mm": ln,
                "skew_mm": skew,
                "layers_p": layers_p,
                "layers_n": layers_n,
                "same_layer": same_layers,
                "status": pair_status,
            })

    # 8. Same-layer mechanical body collision (P0: Layer 48 + PAD overlap > 0.25mm) & silkscreen box graze (P1)
    courtyard_overlap_count = 0
    silk_overlap_count = 0
    for i in range(len(components)):
        a = components[i]
        ca = a.get("courtyard")
        sa = a.get("silk_box") or ca
        if not ca or len(ca) != 4:
            continue
        for j in range(i + 1, len(components)):
            b = components[j]
            if a["layer"] != b["layer"]:
                continue
            cb = b.get("courtyard")
            sb = b.get("silk_box") or cb
            if not cb or len(cb) != 4:
                continue
            ox = min(ca[1], cb[1]) - max(ca[0], cb[0])
            oy = min(ca[3], cb[3]) - max(ca[2], cb[2])
            if round(min(ox, oy), 6) > 0.25:
                courtyard_overlap_count += 1
                mx = round((max(ca[0], cb[0]) + min(ca[1], cb[1])) * 0.5, 2)
                my = round((max(ca[2], cb[2]) + min(ca[3], cb[3])) * 0.5, 2)
                findings.append({
                    "severity": "P0",
                    "code": "COURTYARD_OVERLAP",
                    "net": f"{a['des']}/{b['des']}",
                    "designator": a["des"],
                    "layer": a["layer"],
                    "x": mx,
                    "y": my,
                    "message": f"Mechanical body collision between {a['des']} and {b['des']} on L{a['layer']} (overlap {ox:.2f}x{oy:.2f}mm)",
                })
            elif sb and len(sb) == 4:
                sox = min(sa[1], sb[1]) - max(sa[0], sb[0])
                soy = min(sa[3], sb[3]) - max(sa[2], sb[2])
                if sox > 0.25 and soy > 0.25:
                    silk_overlap_count += 1
                    mx = round((max(sa[0], sb[0]) + min(sa[1], sb[1])) * 0.5, 2)
                    my = round((max(sa[2], sb[2]) + min(sa[3], sb[3])) * 0.5, 2)
                    findings.append({
                        "severity": "P1",
                        "code": "SILK_COURTYARD_OVERLAP",
                        "net": f"{a['des']}/{b['des']}",
                        "designator": a["des"],
                        "layer": a["layer"],
                        "x": mx,
                        "y": my,
                        "message": f"Silkscreen outline overlap between {a['des']} and {b['des']} on L{a['layer']} ({sox:.2f}x{soy:.2f}mm)",
                    })

    # 9. Net naming hygiene (official Dec 30 net_naming rule: uppercase ASCII, no $, spaces, or NET# placeholders)
    net_naming_issues = [
        n for n in sorted(net_stats)
        if (
            not n.isascii()
            or " " in n
            or "__" in n
            or n.startswith("_")
            or n.endswith("_")
            or "$" in n
            or n != n.upper()
            or (n.startswith("NET") and n[3:].isdigit())
        )
    ]

    # 10. RT-32 Unsplit T-junction check (trace endpoint landing inside another same-net same-layer segment)
    unsplit_t_count = 0
    traces_by_nl: dict[tuple[str, int], list[dict[str, Any]]] = defaultdict(list)
    for s in traces:
        if s["net"]:
            traces_by_nl[(s["net"], s["layer"])].append(s)
    for (net, layer), segs in traces_by_nl.items():
        for i, s1 in enumerate(segs):
            for px, py in ((s1["x1"], s1["y1"]), (s1["x2"], s1["y2"])):
                for j, s2 in enumerate(segs):
                    if i == j:
                        continue
                    ax, ay, bx, by = s2["x1"], s2["y1"], s2["x2"], s2["y2"]
                    if math.hypot(px - ax, py - ay) < 0.02 or math.hypot(px - bx, py - by) < 0.02:
                        continue
                    vx, vy = bx - ax, by - ay
                    l2 = vx * vx + vy * vy
                    if l2 < 1e-8:
                        continue
                    t = ((px - ax) * vx + (py - ay) * vy) / l2
                    if 0.02 < t < 0.98 and math.hypot(px - (ax + t * vx), py - (ay + t * vy)) < 0.02:
                        unsplit_t_count += 1
                        findings.append({
                            "severity": "P1",
                            "code": "UNSPLIT_T_JUNCTION",
                            "net": net,
                            "layer": layer,
                            "x": round(px, 2),
                            "y": round(py, 2),
                            "message": f"RT-32 unsplit T-junction on {net} L{layer} at ({px:.2f}, {py:.2f})",
                        })
                        break

    p0_cnt = sum(1 for f in findings if f["severity"] == "P0")
    p1_cnt = sum(1 for f in findings if f["severity"] == "P1")
    verdict = "FAIL" if p0_cnt > 0 else "PASS"
    if not p0_cnt and (missing_budgets or not traces or not components):
        verdict = "UNMEASURED"

    return {
        "verdict": verdict,
        "summary": {
            "layer_count": layer_count,
            "board_size_mm": [board["bounds_mm"]["width_mm"], board["bounds_mm"]["height_mm"]],
            "components": len(components),
            "traces": len(traces),
            "sub_10um_traces": sum(t["length_mm"] < 0.01 for t in traces),
            "vias": len(vias),
            "p0_blocking": p0_cnt,
            "p1_warnings": p1_cnt,
            "non45_count": len(non45_hits),
            "outward_acute_count": acute_count,
            "via_in_pad_count": vip_count,
            "via_in_pad_exempt_6l": allow_vip,
            "passthrough_count": passthrough_count,
            "inner_plane_signal_count": inner_signal_count,
            "courtyard_overlap_count": courtyard_overlap_count,
            "split_group_layer_count": split_group_layer_count,
            "unsplit_t_count": unsplit_t_count,
            "net_naming_issue_count": len(net_naming_issues),
        },
        "unmeasured_budgets": missing_budgets,
        "power_model": "IPC-2221 trace estimate only, 20 C rise. Via sum assumes 0.5 A per parallel via. Pour areas are design envelopes.",
        "power_rails_ipc2152": power_report,
        "differential_pairs": diff_pairs,
        "findings": findings,
    }


def render_diagnostic_svg(board: dict[str, Any], audit: dict[str, Any], svg_path: Path) -> None:
    """Render an annotated 2D PCB diagnostic SVG with red/amber callout rings."""
    b = board["bounds_mm"]
    pad_margin = 4.0
    w_mm = b["width_mm"] + pad_margin * 2
    h_mm = b["height_mm"] + pad_margin * 2
    scale = 12.0
    svg_w, svg_h = int(round(w_mm * scale)), int(round(h_mm * scale))

    def tx(x: float) -> float:
        return (x - b["min_x"] + pad_margin) * scale

    def ty(y: float) -> float:
        return (b["max_y"] - y + pad_margin) * scale

    layer_colors = {1: "#ef4444", 2: "#3b82f6", 15: "#10b981", 16: "#f59e0b", 17: "#a855f7", 18: "#06b6d4"}
    lines = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{svg_w}" height="{svg_h}" viewBox="0 0 {svg_w} {svg_h}" style="background:#0f172a;font-family:Consolas,monospace">',
        f'<rect x="{tx(b["min_x"]):.1f}" y="{ty(b["max_y"]):.1f}" width="{b["width_mm"]*scale:.1f}" height="{b["height_mm"]*scale:.1f}" rx="12" fill="#1e293b" stroke="#94a3b8" stroke-width="2"/>',
    ]

    for s in board["traces"]:
        if s["length_mm"] < 0.05:
            continue
        col = layer_colors.get(s["layer"], "#cbd5e1")
        sw = max(1.2, s["width_mm"] * scale)
        lines.append(f'<line x1="{tx(s["x1"]):.1f}" y1="{ty(s["y1"]):.1f}" x2="{tx(s["x2"]):.1f}" y2="{ty(s["y2"]):.1f}" stroke="{col}" stroke-width="{sw:.1f}" stroke-linecap="round" opacity="0.82"/>')

    for p in board["pads"]:
        pw, ph = max(2.5, p["w"] * scale), max(2.5, p["h"] * scale)
        lines.append(f'<rect x="{tx(p["x"])-pw/2:.1f}" y="{ty(p["y"])-ph/2:.1f}" width="{pw:.1f}" height="{ph:.1f}" rx="1.5" fill="#eab308" opacity="0.88"/>')

    for v in board["vias"]:
        lines.append(f'<circle cx="{tx(v["x"]):.1f}" cy="{ty(v["y"]):.1f}" r="{max(2.0, v["od_mm"]*0.5*scale):.1f}" fill="#f8fafc" stroke="#334155" stroke-width="1"/>')

    for c in board["components"]:
        lines.append(f'<text x="{tx(c["x"]):.1f}" y="{ty(c["y"])-4:.1f}" fill="#e2e8f0" font-size="9" text-anchor="middle" opacity="0.85">{escape(c["des"])}</text>')

    for idx, f in enumerate(audit["findings"], 1):
        col = "#ff2d55" if f["severity"] == "P0" else "#fb923c"
        fx, fy = tx(float(f["x"])), ty(float(f["y"]))
        lines.append(f'<circle cx="{fx:.1f}" cy="{fy:.1f}" r="14" fill="none" stroke="{col}" stroke-width="2.5" stroke-dasharray="4 2"/>')
        lines.append(f'<circle cx="{fx+11:.1f}" cy="{fy-11:.1f}" r="8" fill="{col}"/>')
        lines.append(f'<text x="{fx+11:.1f}" y="{fy-8:.1f}" fill="#ffffff" font-size="9" font-weight="bold" text-anchor="middle">{idx}</text>')

    title = f"LCEDA Physics Audit: {board['source']} ({board['layer_count']}L {b['width_mm']}x{b['height_mm']}mm) | Verdict={audit['verdict']} | P0={audit['summary']['p0_blocking']} P1={audit['summary']['p1_warnings']}"
    lines.append(f'<rect x="8" y="8" width="{min(svg_w-16, 760)}" height="24" rx="5" fill="#020617" opacity="0.88"/>')
    lines.append(f'<text x="16" y="24" fill="#f8fafc" font-size="12" font-weight="bold">{escape(title)}</text>')
    lines.append("</svg>")

    svg_path.parent.mkdir(parents=True, exist_ok=True)
    svg_path.write_text("\n".join(lines), encoding="utf-8")


def main() -> int:
    ap = argparse.ArgumentParser(description="Universal .epcb2 physical, electrical & geometry auditor.")
    ap.add_argument("--epcb2", type=Path, help="Direct path to PCB1.epcb2")
    ap.add_argument("--case", type=Path, help="Case directory containing project/pcb/*.epcb2")
    ap.add_argument("--budget", action="append", default=[], help="Power net ampacity budget, e.g. --budget 5V=1.5 --budget VBUS=5.0")
    ap.add_argument("--json", type=Path, help="Optional JSON report output path")
    ap.add_argument("--svg", type=Path, help="Optional annotated 2D SVG diagnostic map output path")
    ap.add_argument("--strict", action="store_true", help="Exit non-zero if P0 blocking errors exist")
    args = ap.parse_args()

    epcb2_path = args.epcb2
    if not epcb2_path and args.case:
        cands = sorted((args.case / "project").rglob("*.epcb2"))
        if not cands:
            ap.error(f"No .epcb2 found under {args.case / 'project'}")
        epcb2_path = cands[0]
    if not epcb2_path or not epcb2_path.is_file():
        ap.error("Provide a valid --epcb2 or --case path.")

    budgets: dict[str, float] = {}
    for item in args.budget:
        k, _, v = item.partition("=")
        try:
            amps = float(v)
        except ValueError:
            ap.error("Expected --budget NET=AMPS")
        if not k.strip() or not math.isfinite(amps) or amps <= 0:
            ap.error("Expected a net and positive finite amperage")
        budgets[k.strip()] = amps

    board = parse_epcb2(epcb2_path)
    audit = run_physics_audit(board, power_budgets_a=budgets)

    if args.svg:
        render_diagnostic_svg(board, audit, args.svg)
    if args.json:
        args.json.parent.mkdir(parents=True, exist_ok=True)
        args.json.write_text(json.dumps(audit, indent=2, ensure_ascii=False), encoding="utf-8")

    print(json.dumps(audit, indent=2, ensure_ascii=False))
    if args.strict and audit["verdict"] != "PASS":
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
