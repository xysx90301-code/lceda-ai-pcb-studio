"""Portable .eprj3 / Gerber / BOM / PnP auditor with strict tri-state verdicts.

Verdicts follow competition anti-hallucination rules:
  - PASS       : Verified directly against real artifacts with 0 violations.
  - FAIL       : Real defect, missing mandatory layer, empty pour, or geometry violation found.
  - UNMEASURED : External file (e.g., BOM / PnP / CAD geometry) absent; never fakes PASS.

Usage:
  python tools/eprj3_audit.py --case cases/01_breath555_matrix_v2 --strict
  python tools/eprj3_audit.py --gerber path/to/Gerber.zip --json report.json
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import re
import sys
import zipfile
from pathlib import Path
from typing import Any


REQUIRED_2L_LAYERS = {
    "Gerber_TopLayer.GTL",
    "Gerber_BottomLayer.GBL",
    "Gerber_TopSolderMaskLayer.GTS",
    "Gerber_BottomSolderMaskLayer.GBS",
    "Gerber_TopSilkscreenLayer.GTO",
    "Gerber_BottomSilkscreenLayer.GBO",
    "Gerber_BoardOutlineLayer.GKO",
}

INNER_4L_LAYERS = {
    "Gerber_InnerLayer1.G1",
    "Gerber_InnerLayer2.G2",
}

INNER_6L_LAYERS = {
    "Gerber_InnerLayer1.G1",
    "Gerber_InnerLayer2.G2",
    "Gerber_InnerLayer3.G3",
    "Gerber_InnerLayer4.G4",
}


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest().upper()


def parse_gko_bounds_mm(gko_text: str) -> dict[str, float] | None:
    dec_x = dec_y = 5
    m_fs = re.search(r"%FS[^%]*X\d(\d)Y\d(\d)", gko_text)
    if m_fs:
        dec_x, dec_y = int(m_fs.group(1)), int(m_fs.group(2))
    scale_x = 10 ** dec_x
    scale_y = 10 ** dec_y

    xs: list[float] = []
    ys: list[float] = []
    cx: float | None = None
    cy: float | None = None
    for line in gko_text.splitlines():
        s = line.strip()
        if not s or s.startswith(("G04", "%")):
            continue
        mx = re.search(r"X([+-]?\d+)", s)
        my = re.search(r"Y([+-]?\d+)", s)
        if mx:
            cx = int(mx.group(1)) / scale_x
        if my:
            cy = int(my.group(1)) / scale_y
        if (mx or my) and cx is not None and cy is not None:
            xs.append(cx)
            ys.append(cy)
    if not xs or not ys:
        return None
    return {
        "min_x": round(min(xs), 3),
        "max_x": round(max(xs), 3),
        "min_y": round(min(ys), 3),
        "max_y": round(max(ys), 3),
        "width_mm": round(max(xs) - min(xs), 3),
        "height_mm": round(max(ys) - min(ys), 3),
    }


def audit_gerber_zip(gerber_zip: Path, expect_layers: int | None = None) -> dict[str, Any]:
    findings: list[dict[str, Any]] = []
    if not gerber_zip.is_file():
        return {
            "verdict": "FAIL",
            "path": str(gerber_zip),
            "findings": [{"severity": "P0", "code": "MISSING_GERBER_ZIP", "message": f"Gerber ZIP not found: {gerber_zip}"}],
        }

    with zipfile.ZipFile(gerber_zip) as zf:
        names = set(zf.namelist())
        missing = sorted(REQUIRED_2L_LAYERS - names)
        if missing:
            findings.append({
                "severity": "P0",
                "code": "MISSING_REQUIRED_LAYERS",
                "message": f"Missing required Gerber layers: {missing}",
            })

        drl_files = sorted(n for n in names if n.lower().endswith(".drl"))
        if not drl_files:
            findings.append({
                "severity": "P0",
                "code": "MISSING_DRILL_FILE",
                "message": "No Excellon .DRL file found in Gerber archive.",
            })

        has_inner_6l = INNER_6L_LAYERS.issubset(names)
        has_inner_4l = INNER_4L_LAYERS.issubset(names)
        layer_count = 6 if has_inner_6l else (4 if has_inner_4l else 2)
        if expect_layers is not None and layer_count != expect_layers:
            findings.append({
                "severity": "P0",
                "code": "LAYER_COUNT_MISMATCH",
                "message": f"Expected {expect_layers}-layer Gerber set, detected {layer_count}-layer.",
            })

        outline = None
        if "Gerber_BoardOutlineLayer.GKO" in names:
            gko_txt = zf.read("Gerber_BoardOutlineLayer.GKO").decode("utf-8", errors="replace")
            outline = parse_gko_bounds_mm(gko_txt)
            if not outline or outline["width_mm"] <= 1.0 or outline["height_mm"] <= 1.0:
                findings.append({
                    "severity": "P0",
                    "code": "INVALID_OUTLINE",
                    "message": "Board outline .GKO has invalid or degenerate dimensions.",
                })

        copper_layers = ["Gerber_TopLayer.GTL", "Gerber_BottomLayer.GBL"]
        if has_inner_6l:
            copper_layers.extend([
                "Gerber_InnerLayer1.G1",
                "Gerber_InnerLayer2.G2",
                "Gerber_InnerLayer3.G3",
                "Gerber_InnerLayer4.G4",
            ])
        elif has_inner_4l:
            copper_layers.extend(["Gerber_InnerLayer1.G1", "Gerber_InnerLayer2.G2"])

        g36_counts: dict[str, int] = {}
        for cl in copper_layers:
            if cl in names:
                txt = zf.read(cl).decode("utf-8", errors="replace")
                commands = [c.strip() for c in txt.split("*")]
                cnt = commands.count("G36")
                if cnt != commands.count("G37"):
                    findings.append({"severity": "P0", "code": "UNBALANCED_REGION",
                                     "message": f"Unmatched G36/G37 in {cl}"})
                g36_counts[cl] = cnt
                # On 6-layer SIG_HS (G2) signal-only layer, G36* pour is optional (solid traces ok);
                # outer layers & dedicated reference/power planes MUST have G36* solid polygon fills.
                is_6l_sig_inner = has_inner_6l and cl == "Gerber_InnerLayer2.G2"
                if cnt < 1 and not is_6l_sig_inner:
                    findings.append({
                        "severity": "P0",
                        "code": "MISSING_SOLID_POUR",
                        "message": f"Copper layer {cl} has 0 solid G36* polygon fills (unrebuilt pour trap).",
                    })

        drill_counts: dict[str, int] = {}
        drill_tools_mm: dict[str, list[float]] = {}
        g85_slots: dict[str, int] = {}
        for df in drl_files:
            txt = zf.read(df).decode("utf-8", errors="replace")
            info = parse_excellon_drl_meta(txt)
            drill_counts[df] = info["hits"]
            drill_tools_mm[df] = info["tool_diameters_mm"]
            g85_slots[df] = info["g85_slots"]

    verdict = "FAIL" if any(f["severity"] == "P0" for f in findings) else "PASS"
    return {
        "verdict": verdict,
        "file_count": len(names),
        "layer_count": layer_count,
        "outline": outline,
        "g36_solid_pours": g36_counts,
        "drill_hits": drill_counts,
        "drill_tools_mm": drill_tools_mm,
        "g85_slots": g85_slots,
        "sha256": sha256_file(gerber_zip),
        "findings": findings,
    }


def audit_eprj3_dir(project_dir: Path) -> dict[str, Any]:
    findings: list[dict[str, Any]] = []
    if not project_dir.is_dir():
        return {"verdict": "UNMEASURED", "reason": "No .eprj3 project directory present", "findings": []}

    eprj_files = sorted(project_dir.glob("*.eprj3"))
    if not eprj_files:
        return {
            "verdict": "FAIL",
            "findings": [{"severity": "P0", "code": "MISSING_EPRJ3", "message": f"No .eprj3 manifest in {project_dir}"}],
        }

    eprj_file = eprj_files[0]
    try:
        manifest = json.loads(eprj_file.read_text(encoding="utf-8"))
    except Exception as exc:
        return {
            "verdict": "FAIL",
            "findings": [{"severity": "P0", "code": "INVALID_EPRJ3_JSON", "message": str(exc)}],
        }

    esch_files = sorted(project_dir.rglob("*.esch2"))
    epcb_files = sorted(project_dir.rglob("*.epcb2"))
    if not esch_files:
        findings.append({"severity": "P0", "code": "MISSING_ESCH2", "message": "No .esch2 schematic sheet found."})
    if not epcb_files:
        findings.append({"severity": "P0", "code": "MISSING_EPCB2", "message": "No .epcb2 PCB file found."})

    # Parse active records from append-only .epcb2 (properly handling delete tombstones)
    active_counts: dict[str, int] = {}
    if epcb_files:
        active_by_id: dict[tuple[str, str], str] = {}
        in_pcb = False
        with epcb_files[0].open("r", encoding="utf-8", errors="replace") as f:
            for raw in f:
                if "||" not in raw:
                    continue
                head, payload = raw.split("||", 1)
                payload = payload.rstrip("|\r\n")
                try:
                    jh = json.loads(head)
                except Exception:
                    continue
                rec_id = str(jh.get("id", ""))
                rec_type = str(jh.get("type", ""))
                if rec_type == "DOCHEAD":
                    try:
                        in_pcb = json.loads(payload).get("docType") == "PCB"
                    except (ValueError, AttributeError):
                        in_pcb = False
                    continue
                if not in_pcb or not rec_id:
                    continue
                if payload:
                    active_by_id[rec_type, rec_id] = rec_type
                else:
                    active_by_id.pop((rec_type, rec_id), None)
        if not active_by_id:
            findings.append({"severity": "P0", "code": "EMPTY_PCB", "message": "No active PCB records."})
        for t in active_by_id.values():
            active_counts[t] = active_counts.get(t, 0) + 1

    verdict = "FAIL" if any(f["severity"] == "P0" for f in findings) else "PASS"
    return {
        "verdict": verdict,
        "manifest": eprj_file.name,
        "project_title": manifest.get("title") or manifest.get("name") or eprj_file.stem,
        "esch2_sheets": [p.name for p in esch_files],
        "epcb2_files": [p.name for p in epcb_files],
        "epcb2_active_primitives": {
            "COMPONENT": active_counts.get("COMPONENT", 0),
            "LINE": active_counts.get("LINE", 0),
            "VIA": active_counts.get("VIA", 0),
            "PAD": active_counts.get("PAD", 0),
            "TEARDROP": active_counts.get("TEARDROP", 0),
            "POUR": active_counts.get("POUR", 0),
            "STRING": active_counts.get("STRING", 0),
        },
        "findings": findings,
    }


def audit_cad_geometry(cad_data: dict[str, Any], allow_vip: bool = False) -> dict[str, Any]:
    """Audit active trace angles (45/90 deg hygiene) and Via-in-Pad geometry."""
    findings: list[dict[str, Any]] = []
    comps = cad_data.get("components", [])
    segs = cad_data.get("segs", [])
    vias = cad_data.get("vias", [])

    non45_hits: list[dict[str, Any]] = []
    for s in segs:
        dx = float(s["x2"]) - float(s["x1"])
        dy = float(s["y2"]) - float(s["y1"])
        length = math.hypot(dx, dy)
        if length <= 0.20:
            continue
        ang = math.degrees(math.atan2(dy, dx)) % 180.0
        if not any(abs(ang - t) <= 1.5 for t in (0.0, 45.0, 90.0, 135.0, 180.0)):
            non45_hits.append({
                "x1": round(float(s["x1"]), 3),
                "y1": round(float(s["y1"]), 3),
                "x2": round(float(s["x2"]), 3),
                "y2": round(float(s["y2"]), 3),
                "angle_deg": round(ang, 2),
                "length_mm": round(length, 3),
            })
    if non45_hits:
        findings.append({
            "severity": "P0",
            "code": "NON_45_TRACE",
            "count": len(non45_hits),
            "samples": non45_hits[:5],
            "message": f"Detected {len(non45_hits)} non-45° active trace segments (>0.20mm).",
        })

    vip_hits: list[dict[str, Any]] = []
    if not allow_vip:
        for v in vias:
            vx, vy = float(v["x"]), float(v["y"])
            for c in comps:
                for p in c.get("localPads", []):
                    pw, ph = float(p.get("w", 0.0)), float(p.get("h", 0.0))
                    if pw <= 0 or ph <= 0:
                        continue
                    if abs(vx - float(p["x"])) < pw * 0.45 and abs(vy - float(p["y"])) < ph * 0.45:
                        vip_hits.append({
                            "designator": c.get("des", "?"),
                            "via_xy": [round(vx, 3), round(vy, 3)],
                            "pad_xy": [round(float(p["x"]), 3), round(float(p["y"]), 3)],
                        })
    if vip_hits:
        findings.append({
            "severity": "P0",
            "code": "VIA_IN_PAD",
            "count": len(vip_hits),
            "samples": vip_hits[:5],
            "message": f"Detected {len(vip_hits)} Via-in-Pad violation(s) on 2/4-layer SMD pads.",
        })

    verdict = "FAIL" if any(f["severity"] == "P0" for f in findings) else "PASS"
    return {
        "verdict": verdict,
        "components": len(comps),
        "segments": len(segs),
        "vias": len(vias),
        "non45_count": len(non45_hits),
        "via_in_pad_count": len(vip_hits),
        "drc_state": cad_data.get("drcState", "unknown"),
        "drc_after": cad_data.get("drcAfter"),
        "findings": findings,
    }


def audit_csv_artifact(csv_path: Path | None, kind: str) -> dict[str, Any]:
    if csv_path is None or not csv_path.is_file():
        return {
            "verdict": "UNMEASURED",
            "kind": kind,
            "reason": f"External {kind} CSV absent; tri-state rule forbids reporting PASS without evidence.",
        }
    rows = 0
    for enc in ("utf-8-sig", "utf-16", "gb18030", "latin-1"):
        try:
            with csv_path.open("r", encoding=enc, newline="") as f:
                sample = f.read(2048)
                f.seek(0)
                delim = "\t" if sample.count("\t") > sample.count(",") else ","
                reader = list(csv.reader(f, delimiter=delim))
                rows = max(0, len([r for r in reader if any(cell.strip() for cell in r)]) - 1)
            break
        except Exception:
            continue
    if rows <= 0:
        return {"verdict": "FAIL", "kind": kind, "path": csv_path.name, "rows": 0, "reason": f"{kind} CSV has 0 data rows."}
    return {"verdict": "PASS", "kind": kind, "path": csv_path.name, "rows": rows, "sha256": sha256_file(csv_path)}


def _read_csv_dict_rows(csv_path: Path) -> list[dict[str, str]]:
    raw = csv_path.read_bytes()
    encs = ("utf-16",) if raw.startswith((b"\xff\xfe", b"\xfe\xff")) else ("utf-8-sig", "utf-8", "gb18030", "utf-16", "latin-1")
    for enc in encs:
        try:
            txt = raw.decode(enc)
            lines = [ln for ln in txt.splitlines() if ln.strip()]
            if not lines:
                return []
            delim = "\t" if lines[0].count("\t") > lines[0].count(",") else ","
            rows = list(csv.DictReader(lines, delimiter=delim))
            if rows and any(k and "designator" in k.lower() for k in rows[0].keys()):
                return rows
        except Exception:
            continue
    return []


def audit_bom_pnp_consistency(bom_path: Path | None, pnp_path: Path | None) -> dict[str, Any]:
    """3-way BOM <-> PickAndPlace designator reconciliation + LCSC C-code conflict & SMT feeder-fee audit."""
    if bom_path is None or pnp_path is None or not bom_path.is_file() or not pnp_path.is_file():
        return {
            "verdict": "UNMEASURED",
            "reason": "Both BOM and PickAndPlace CSV are required for 3-way reconciliation.",
            "findings": [],
        }
    bom_rows = _read_csv_dict_rows(bom_path)
    pnp_rows = _read_csv_dict_rows(pnp_path)
    if not bom_rows or not pnp_rows:
        return {"verdict": "FAIL", "reason": "BOM or PickAndPlace CSV could not be parsed.", "findings": []}

    non_bom_rx = re.compile(r"^(TP|FID|H|MH)\d+$", re.IGNORECASE)
    bom_des: set[str] = set()
    c_code_specs: dict[str, set[tuple[str, str, str]]] = {}
    val_fp_codes: dict[tuple[str, str], set[str]] = {}

    for r in bom_rows:
        for d in (r.get("Designator") or "").split(","):
            ds = d.strip()
            if ds:
                bom_des.add(ds)
        cc = (r.get("Supplier Part") or r.get("LCSC Part") or "").strip().upper()
        val = (r.get("Value") or r.get("Comment") or "").strip()
        fp = (r.get("Footprint") or "").strip()
        mpn = (r.get("Manufacturer Part") or "").strip()
        if cc:
            spec_key = (fp, mpn) if mpn else (val, fp)
            c_code_specs.setdefault(cc, set()).add(spec_key)
        if val and fp and cc:
            val_fp_codes.setdefault((val.lower(), fp.lower()), set()).add(cc)

    pnp_des = {(r.get("Designator") or "").strip() for r in pnp_rows if (r.get("Designator") or "").strip()}
    bom_only = sorted(bom_des - pnp_des)
    pnp_only_all = sorted(pnp_des - bom_des)
    pnp_non_bom = [d for d in pnp_only_all if non_bom_rx.match(d)]
    pnp_only_real = [d for d in pnp_only_all if not non_bom_rx.match(d)]

    conflicts = {k: sorted(list(v)) for k, v in c_code_specs.items() if len(v) > 1}
    dup_feeders = {f"{k[0]}@{k[1]}": sorted(list(v)) for k, v in val_fp_codes.items() if len(v) > 1}

    findings: list[dict[str, Any]] = []
    if bom_only or pnp_only_real:
        findings.append({
            "severity": "P0",
            "code": "BOM_PNP_MISMATCH",
            "bom_only": bom_only,
            "pnp_only": pnp_only_real,
            "message": f"Designator mismatch between BOM and PnP (bom_only={len(bom_only)}, pnp_only={len(pnp_only_real)}).",
        })
    if conflicts:
        findings.append({
            "severity": "P0",
            "code": "C_CODE_SPEC_CONFLICT",
            "conflicts": conflicts,
            "message": f"{len(conflicts)} LCSC C-code(s) mapped to conflicting Value/Footprint/MPN specifications.",
        })
    if dup_feeders:
        findings.append({
            "severity": "P1",
            "code": "DUPLICATE_FEEDER_CODE",
            "duplicates": dup_feeders,
            "message": f"{len(dup_feeders)} Value+Footprint group(s) split across multiple LCSC C-codes (extra SMT feeder fee).",
        })

    verdict = "FAIL" if any(f["severity"] == "P0" for f in findings) else "PASS"
    return {
        "verdict": verdict,
        "bom_designators": len(bom_des),
        "pnp_designators": len(pnp_des),
        "bom_only": bom_only,
        "pnp_only": pnp_only_real,
        "pnp_non_bom_features": pnp_non_bom,
        "c_code_conflicts": len(conflicts),
        "duplicate_feeder_codes": len(dup_feeders),
        "findings": findings,
    }


def parse_excellon_drl_meta(drl_text: str) -> dict[str, Any]:
    """Parse Excellon .DRL tool diameters (mm), drill hit count, and G85 slot count."""
    is_inch = False
    tools: list[float] = []
    hits = 0
    g85_slots = 0
    for raw in drl_text.splitlines():
        s = raw.strip()
        if not s or s.startswith(";"):
            continue
        upper = s.upper()
        if upper.startswith("INCH"):
            is_inch = True
            continue
        if upper.startswith("METRIC"):
            is_inch = False
            continue
        m_tool = re.match(r"^T\d+C([0-9]*\.?[0-9]+)", upper)
        if m_tool:
            dia = float(m_tool.group(1))
            if is_inch:
                dia *= 25.4
            tools.append(round(dia, 4))
            continue
        if "G85" in upper:
            g85_slots += 1
            hits += 1
            continue
        if re.match(r"^X[+-]?[0-9.]+Y[+-]?[0-9.]+", upper):
            hits += 1
    return {
        "unit": "INCH" if is_inch else "METRIC",
        "hits": hits,
        "g85_slots": g85_slots,
        "tool_diameters_mm": sorted(set(tools)),
    }


def audit_jlcpcb_dfm_cost(
    gerber_res: dict[str, Any],
    recon_res: dict[str, Any] | None = None,
    bom_path: Path | None = None,
) -> dict[str, Any]:
    """Deterministic JLCPCB economy & free-prototyping DFM/cost pre-check with strict tri-state separation.

    Separates locally measured Gerber/DRL/BOM geometry from checkout-page-only parameters
    (board thickness, copper weight, solder mask / ENIG area, panelization), which remain UNMEASURED.
    """
    if not gerber_res or gerber_res.get("verdict") == "UNMEASURED":
        return {
            "verdict": "UNMEASURED",
            "reason": "Gerber archive is required for JLCPCB DFM/cost pre-check.",
            "findings": [],
        }

    findings: list[dict[str, Any]] = []
    layer_count = int(gerber_res.get("layer_count", 2) or 2)
    outline = gerber_res.get("outline") or {}
    w_mm = float(outline.get("width_mm", 0.0) or 0.0)
    h_mm = float(outline.get("height_mm", 0.0) or 0.0)
    within_100 = (w_mm > 0.0 and h_mm > 0.0 and w_mm <= 100.05 and h_mm <= 100.05)
    if w_mm > 100.05 or h_mm > 100.05:
        findings.append({
            "severity": "P1",
            "code": "ECONOMY_BOARD_OVERSIZED",
            "width_mm": w_mm,
            "height_mm": h_mm,
            "message": f"Board size {w_mm:.2f}x{h_mm:.2f}mm exceeds 100x100mm JLCPCB free/economy prototyping bound.",
        })

    # Collect drill sizes from Excellon headers
    tools_map = gerber_res.get("drill_tools_mm") or {}
    slots_map = gerber_res.get("g85_slots") or {}
    all_drills: list[float] = []
    via_drills: list[float] = []
    pth_g85_slots = 0
    npth_g85_slots = 0
    for df, tlist in tools_map.items():
        all_drills.extend(tlist)
        if "via" in df.lower():
            via_drills.extend(tlist)
    for df, scnt in slots_map.items():
        if "npth" in df.lower():
            npth_g85_slots += int(scnt)
        else:
            pth_g85_slots += int(scnt)

    min_drill_mm = min(all_drills) if all_drills else None
    min_via_mm = min(via_drills) if via_drills else min_drill_mm
    # Allow 0.005 mm rounding floor for mil->mm conversion (e.g. 11.81 mil = 0.29997 mm -> 0.30 mm nominal)
    economy_min_via = 0.30 if layer_count <= 2 else 0.20
    via_floor = economy_min_via - 0.005
    if min_via_mm is not None and min_via_mm < via_floor:
        findings.append({
            "severity": "P1",
            "code": "VIA_DRILL_SURCHARGE_RISK",
            "min_via_drill_mm": round(min_via_mm, 4),
            "economy_min_via_mm": economy_min_via,
            "message": f"Min via/drill {min_via_mm:.3f}mm is below {layer_count}L JLCPCB economy threshold ({economy_min_via:.2f}mm); triggers drill surcharge.",
        })

    unique_c_codes: int | None = None
    dup_feeders: int | None = None
    if bom_path is not None and bom_path.is_file():
        bom_rows = _read_csv_dict_rows(bom_path)
        codes = {
            (r.get("Supplier Part") or r.get("LCSC Part") or "").strip().upper()
            for r in bom_rows
            if (r.get("Supplier Part") or r.get("LCSC Part") or "").strip()
        }
        unique_c_codes = len(codes)
    if recon_res and recon_res.get("verdict") != "UNMEASURED":
        dup_feeders = int(recon_res.get("duplicate_feeder_codes", 0) or 0)

    local_eligible = (
        gerber_res.get("verdict") == "PASS"
        and within_100
        and layer_count in (2, 4, 6)
        and not any(f["code"] == "VIA_DRILL_SURCHARGE_RISK" for f in findings)
    )
    verdict = "FAIL" if any(f["severity"] == "P0" for f in findings) else "PASS"

    return {
        "verdict": verdict,
        "free_prototype_local_eligible": local_eligible,
        "verified_local": {
            "layer_count": layer_count,
            "board_size_mm": [w_mm, h_mm],
            "within_100x100_mm": within_100,
            "min_drill_mm": round(min_drill_mm, 4) if min_drill_mm is not None else None,
            "min_via_drill_mm": round(min_via_mm, 4) if min_via_mm is not None else None,
            "economy_min_via_mm": economy_min_via,
            "pth_g85_slots": pth_g85_slots,
            "npth_g85_slots": npth_g85_slots,
            "unique_lcsc_c_codes": unique_c_codes,
            "duplicate_feeder_codes": dup_feeders,
            "smt_feeder_status": "PASS" if (dup_feeders == 0 and unique_c_codes is not None) else ("UNMEASURED" if unique_c_codes is None else "WARN"),
        },
        "checkout_unmeasured": {
            "board_thickness_mm": "UNMEASURED (verify 1.6mm at JLCPCB checkout)",
            "copper_weight_oz": "UNMEASURED (verify 1oz outer / 0.5oz inner at checkout)",
            "surface_finish_and_mask": "UNMEASURED (green HASL vs black ENIG free-coupon area <= 100x100mm)",
            "panelization_and_coupon": "UNMEASURED (single piece & monthly free coupon eligibility)",
        },
        "findings": findings,
    }


def audit_case_dir(case_dir: Path, expect_layers: int | None = None) -> dict[str, Any]:
    out_dir = case_dir / "outputs"
    proj_dir = case_dir / "project"
    gerber_candidates = sorted(out_dir.glob("*Gerber*.zip")) if out_dir.is_dir() else []
    bom_candidates = sorted(out_dir.glob("*BOM*.csv")) if out_dir.is_dir() else []
    pnp_candidates = sorted(
        list(out_dir.glob("*PnP*.csv")) + list(out_dir.glob("*PickAndPlace*.csv"))
    ) if out_dir.is_dir() else []

    eprj_res = audit_eprj3_dir(proj_dir)
    gerber_res = (
        audit_gerber_zip(gerber_candidates[0], expect_layers=expect_layers)
        if gerber_candidates
        else {"verdict": "UNMEASURED", "reason": "No Gerber ZIP found in outputs/"}
    )
    bom_res = audit_csv_artifact(bom_candidates[0] if bom_candidates else None, "BOM")
    pnp_res = audit_csv_artifact(pnp_candidates[0] if pnp_candidates else None, "PickAndPlace")
    recon_res = audit_bom_pnp_consistency(
        bom_candidates[0] if bom_candidates else None,
        pnp_candidates[0] if pnp_candidates else None,
    )
    dfm_cost_res = audit_jlcpcb_dfm_cost(
        gerber_res,
        recon_res=recon_res,
        bom_path=bom_candidates[0] if bom_candidates else None,
    )

    sub_verdicts = [
        eprj_res["verdict"],
        gerber_res["verdict"],
        bom_res["verdict"],
        pnp_res["verdict"],
        recon_res["verdict"],
    ]
    if "FAIL" in sub_verdicts:
        overall = "FAIL"
    elif "UNMEASURED" in sub_verdicts:
        overall = "UNMEASURED"
    else:
        overall = "PASS"

    return {
        "case": case_dir.name,
        "overall_verdict": overall,
        "eprj3": eprj_res,
        "gerber": gerber_res,
        "bom": bom_res,
        "pnp": pnp_res,
        "bom_pnp_reconciliation": recon_res,
        "jlcpcb_dfm_cost": dfm_cost_res,
    }


def main() -> int:
    ap = argparse.ArgumentParser(description="LCEDA AI PCB Studio — .eprj3 / Gerber / BOM / PnP Tri-State Auditor")
    ap.add_argument("--case", type=Path, help="Case directory containing project/ and outputs/")
    ap.add_argument("--gerber", type=Path, help="Direct path to a RS-274X Gerber ZIP")
    ap.add_argument("--expect-layers", type=int, choices=[2, 4, 6], default=None)
    ap.add_argument("--json", type=Path, help="Optional output path for JSON audit report")
    ap.add_argument("--strict", action="store_true", help="Exit non-zero unless overall verdict is PASS")
    args = ap.parse_args()

    if args.case:
        report = audit_case_dir(args.case, expect_layers=args.expect_layers)
        verdict = report["overall_verdict"]
    elif args.gerber:
        report = audit_gerber_zip(args.gerber, expect_layers=args.expect_layers)
        verdict = report["verdict"]
    else:
        ap.error("Provide either --case <dir> or --gerber <zip>.")
        return 2

    if args.json:
        args.json.parent.mkdir(parents=True, exist_ok=True)
        args.json.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")

    print(json.dumps(report, indent=2, ensure_ascii=False))
    if args.strict and verdict != "PASS":
        return 1
    if verdict == "FAIL":
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
