"""LCEDA AI PCB Studio — 5-Case Automated Verification & Fault-Injection Test Suite.

Covers all competition reproducibility requirements (>= 3 runnable cases + exception/fault handling):
  Case 1 (matrix_v2)   : 2-layer 60x35mm BREATH-555 Matrix V2 (.eprj3 + Gerber + BOM + PnP + CAD geometry + DRC 6->0 + 1016-DPI PBR)
  Case 2 (ring_v1)     : 2-layer 52x45mm BREATH-555 Ring V1 (.eprj3 + Gerber + BOM + PnP + Phase 0 HTML)
  Case 3 (fk723_4layer): 4-layer 96x78mm STM32H723 + 4D mmWave Radar Carrier (.eprj3 + 4L solid G1/G2 pours + BOM + PnP + V2_preview)
  Case 4 (fault_guard) : Negative-control & exception-handling guard (5 injected faults caught + tri-state UNMEASURED gate)
  Case 5 (gerber_pbr)  : Live RS-274X Gerber -> 7-layer 1016-DPI PBR rasterization end-to-end verification

Usage:
  python tools/verify_cases.py
  python tools/verify_cases.py --case fault_guard
"""
from __future__ import annotations

import argparse
import copy
import json
import re
import sys
import tempfile
import zipfile
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from tools.eprj3_audit import audit_cad_geometry, audit_case_dir, audit_gerber_zip
from tools.gerber_to_pbr import rasterize_gerber_zip


def case_matrix_v2() -> bool:
    case_dir = ROOT / "cases" / "01_breath555_matrix_v2"
    report = audit_case_dir(case_dir, expect_layers=2)
    assert report["overall_verdict"] == "PASS", f"Case 1 audit failed: {json.dumps(report, ensure_ascii=False)}"

    outline = report["gerber"]["outline"]
    assert abs(outline["width_mm"] - 60.0) < 0.05 and abs(outline["height_mm"] - 35.0) < 0.05, outline
    assert report["gerber"]["g36_solid_pours"]["Gerber_TopLayer.GTL"] >= 1
    assert report["gerber"]["g36_solid_pours"]["Gerber_BottomLayer.GBL"] >= 1
    assert report["gerber"]["drill_hits"].get("Drill_PTH_Through_Via.DRL") == 71

    cad_json = ROOT / "studio" / "video_assets" / "matrix_cinema_cad_data.json"
    assert cad_json.is_file(), f"Missing CAD JSON: {cad_json}"
    cad = json.loads(cad_json.read_text(encoding="utf-8"))
    geom = audit_cad_geometry(cad, allow_vip=False)
    assert geom["verdict"] == "PASS", f"Case 1 geometry failed: {geom}"
    assert geom["components"] == 57
    assert geom["non45_count"] == 0 and geom["via_in_pad_count"] == 0
    assert cad.get("drcBefore") == 6 and cad.get("drcAfter") == 0 and cad.get("drcState") == "passed"

    by_des = {c["des"]: c for c in cad["components"]}
    cols_x = [by_des[k]["x"] for k in ("LED3", "R12", "R19", "LED10")]
    pitches = [round(cols_x[i + 1] - cols_x[i], 2) for i in range(3)]
    assert all(abs(p - 4.80) < 0.05 for p in pitches), f"Matrix pitches off 4.80mm: {pitches}"

    non_horiz_rc = [c["des"] for c in cad["components"] if re.match(r"^(R\d+|C\d+)$", c["des"]) and (c["rot"] % 180) != 0]
    assert not non_horiz_rc, f"Non-horizontal fixed R/C found: {non_horiz_rc}"

    tex_dir = ROOT / "studio" / "textures_matrix"
    for fn in ("top_copper.png", "top_mask.png", "top_silk.png", "bot_copper.png", "bot_mask.png", "bot_silk.png", "drill_mask.png"):
        im = Image.open(tex_dir / fn)
        assert im.size == (2400, 1400), f"Unexpected texture size {fn}: {im.size}"

    sch_rev = case_dir / "outputs" / "BREATH_555_Matrix_V2_Schematic_Review.html"
    assert sch_rev.is_file(), f"Missing official schematic review report: {sch_rev}"

    print(
        f"[PASS] Case 1 (matrix_v2): 60.0x35.0mm 2L .eprj3 + Gerber (G36 Top={report['gerber']['g36_solid_pours']['Gerber_TopLayer.GTL']}/Bot={report['gerber']['g36_solid_pours']['Gerber_BottomLayer.GBL']}, vias=71), "
        f"DRC 6->0 (passed), 57 comps, matrix_pitch={pitches}mm, via_in_pad=0, non45=0, 7x 2400x1400 PBR textures."
    )
    return True


def case_ring_v1() -> bool:
    case_dir = ROOT / "cases" / "02_breath555_ring_v1"
    report = audit_case_dir(case_dir, expect_layers=2)
    assert report["overall_verdict"] == "PASS", f"Case 2 audit failed: {json.dumps(report, ensure_ascii=False)}"

    outline = report["gerber"]["outline"]
    assert abs(outline["width_mm"] - 52.0) < 0.05 and abs(outline["height_mm"] - 45.0) < 0.05, outline
    assert report["gerber"]["g36_solid_pours"]["Gerber_TopLayer.GTL"] >= 1
    assert report["gerber"]["g36_solid_pours"]["Gerber_BottomLayer.GBL"] >= 1
    assert report["gerber"]["drill_hits"].get("Drill_PTH_Through_Via.DRL") == 127

    preview_html = case_dir / "docs" / "BREATH_555_Fresh_Preview.html"
    assert preview_html.is_file(), f"Missing Phase 0 HTML preview: {preview_html}"

    print(
        f"[PASS] Case 2 (ring_v1): 52.0x45.0mm 2L .eprj3 + Gerber (G36 Top={report['gerber']['g36_solid_pours']['Gerber_TopLayer.GTL']}/Bot={report['gerber']['g36_solid_pours']['Gerber_BottomLayer.GBL']}, vias=127), "
        f"BOM ({report['bom']['rows']} rows) & PnP ({report['pnp']['rows']} rows) + Phase 0 HTML verified."
    )
    return True


def case_fk723_4layer() -> bool:
    case_dir = ROOT / "cases" / "03_fk723_radar_4layer"
    report = audit_case_dir(case_dir, expect_layers=4)
    assert report["overall_verdict"] == "PASS", f"Case 3 audit failed: {json.dumps(report, ensure_ascii=False)}"

    outline = report["gerber"]["outline"]
    assert abs(outline["width_mm"] - 96.0) < 0.05 and abs(outline["height_mm"] - 78.0) < 0.05, outline
    g36 = report["gerber"]["g36_solid_pours"]
    assert g36["Gerber_TopLayer.GTL"] >= 1 and g36["Gerber_BottomLayer.GBL"] >= 1
    assert g36["Gerber_InnerLayer1.G1"] >= 1 and g36["Gerber_InnerLayer2.G2"] >= 1
    assert report["gerber"]["drill_hits"].get("Drill_PTH_Through_Via.DRL") == 81

    preview_html = case_dir / "docs" / "V2_preview.html"
    assert preview_html.is_file(), f"Missing FK723 Phase 0 HTML preview: {preview_html}"

    print(
        f"[PASS] Case 3 (fk723_4layer): 96.0x78.0mm 4L .eprj3 + Gerber (G36 Top={g36['Gerber_TopLayer.GTL']}/In1={g36['Gerber_InnerLayer1.G1']}/In2={g36['Gerber_InnerLayer2.G2']}/Bot={g36['Gerber_BottomLayer.GBL']}, vias=81), "
        f"BOM ({report['bom']['rows']} rows) & PnP ({report['pnp']['rows']} rows) + V2 HTML preview verified."
    )
    return True


def case_fault_guard() -> bool:
    """Anti-circular-reasoning negative controls: inject 5 real PCB/CAM defects and prove deterministic rejection."""
    clean_zip = ROOT / "cases" / "01_breath555_matrix_v2" / "outputs" / "BREATH_555_Matrix_V2_Gerber.zip"
    clean_cad = json.loads((ROOT / "studio" / "video_assets" / "matrix_cinema_cad_data.json").read_text(encoding="utf-8"))

    with tempfile.TemporaryDirectory(prefix="lceda_fault_") as td:
        tmp = Path(td)

        # Fault 1: Strip G36* solid copper pours from TopLayer (simulates unrebuilt empty copper outline trap)
        f1_zip = tmp / "fault_empty_pour.zip"
        with zipfile.ZipFile(clean_zip, "r") as zin, zipfile.ZipFile(f1_zip, "w", zipfile.ZIP_DEFLATED) as zout:
            for item in zin.infolist():
                data = zin.read(item.filename)
                if item.filename == "Gerber_TopLayer.GTL":
                    text = data.decode("utf-8", errors="replace").replace("G36*", "G04 STRIPPED*")
                    data = text.encode("utf-8")
                zout.writestr(item, data)
        r1 = audit_gerber_zip(f1_zip, expect_layers=2)
        assert r1["verdict"] == "FAIL" and any(f["code"] == "MISSING_SOLID_POUR" for f in r1["findings"]), r1

        # Fault 2: Drop mandatory BoardOutline .GKO layer
        f2_zip = tmp / "fault_missing_gko.zip"
        with zipfile.ZipFile(clean_zip, "r") as zin, zipfile.ZipFile(f2_zip, "w", zipfile.ZIP_DEFLATED) as zout:
            for item in zin.infolist():
                if item.filename == "Gerber_BoardOutlineLayer.GKO":
                    continue
                zout.writestr(item, zin.read(item.filename))
        r2 = audit_gerber_zip(f2_zip, expect_layers=2)
        assert r2["verdict"] == "FAIL" and any(f["code"] == "MISSING_REQUIRED_LAYERS" for f in r2["findings"]), r2

        # Fault 3: Inject arbitrary non-45° active trace (22.5° diagonal > 0.20mm)
        bad_cad_angle = copy.deepcopy(clean_cad)
        bad_cad_angle["segs"].append({"x1": 10.0, "y1": 10.0, "x2": 14.0, "y2": 11.65, "layer": 1, "w": 0.25})
        r3 = audit_cad_geometry(bad_cad_angle, allow_vip=False)
        assert r3["verdict"] == "FAIL" and r3["non45_count"] >= 1, r3

        # Fault 4: Inject Via-in-Pad directly on an SMD pad center (forbidden on 2/4-layer economy boards)
        bad_cad_vip = copy.deepcopy(clean_cad)
        pad_target = next(p for c in bad_cad_vip["components"] for p in c.get("localPads", []) if p.get("w", 0) > 0.3)
        bad_cad_vip["vias"].append({"x": pad_target["x"], "y": pad_target["y"]})
        r4 = audit_cad_geometry(bad_cad_vip, allow_vip=False)
        assert r4["verdict"] == "FAIL" and r4["via_in_pad_count"] >= 1, r4

        # Fault 5: Tri-state UNMEASURED gate when BOM/PnP are absent (must NOT fake PASS)
        partial_case = tmp / "partial_no_bom"
        (partial_case / "outputs").mkdir(parents=True)
        (partial_case / "outputs" / "Board_Gerber.zip").write_bytes(clean_zip.read_bytes())
        r5 = audit_case_dir(partial_case, expect_layers=2)
        assert r5["overall_verdict"] == "UNMEASURED" and r5["bom"]["verdict"] == "UNMEASURED" and r5["pnp"]["verdict"] == "UNMEASURED", r5

    print(
        "[PASS] Case 4 (fault_guard): 5/5 negative controls verified — caught empty G36* pour, missing GKO layer, "
        "non-45° trace, 2L Via-in-Pad, and enforced tri-state UNMEASURED gate when BOM/PnP missing."
    )
    return True


def case_gerber_pbr() -> bool:
    """Live end-to-end RS-274X Gerber -> 7-layer 1016-DPI PBR texture rasterization test."""
    src_zip = ROOT / "cases" / "01_breath555_matrix_v2" / "outputs" / "BREATH_555_Matrix_V2_Gerber.zip"
    with tempfile.TemporaryDirectory(prefix="lceda_pbr_") as td:
        out_dir = Path(td) / "pbr"
        meta = rasterize_gerber_zip(src_zip, out_dir, px_per_mm=40.0, write_preview=True)
        assert meta["resolution"] == [2400, 1400], meta
        assert meta["drill_count"] >= 71, meta
        for layer in ("top_copper", "top_mask", "top_silk", "bot_copper", "bot_mask", "bot_silk", "drill_mask"):
            assert meta["nonzero_pixels"][layer] > 1000, f"Sparse/empty layer {layer}: {meta}"
            assert (out_dir / f"{layer}.png").is_file()
        assert (out_dir / "composite_preview.png").is_file()

    print(
        f"[PASS] Case 5 (gerber_pbr): live 1016-DPI rasterization succeeded -> {meta['resolution'][0]}x{meta['resolution'][1]} px, "
        f"7 PBR masks + composite preview, drill_hits={meta['drill_count']}."
    )
    return True


def main() -> int:
    ap = argparse.ArgumentParser(description="Run LCEDA AI PCB Studio automated verification suite.")
    ap.add_argument(
        "--case",
        choices=["all", "matrix_v2", "ring_v1", "fk723_4layer", "fault_guard", "gerber_pbr"],
        default="all",
    )
    args = ap.parse_args()

    runners = {
        "matrix_v2": case_matrix_v2,
        "ring_v1": case_ring_v1,
        "fk723_4layer": case_fk723_4layer,
        "fault_guard": case_fault_guard,
        "gerber_pbr": case_gerber_pbr,
    }
    order = list(runners.keys()) if args.case == "all" else [args.case]
    for name in order:
        runners[name]()
    print(f"\nALL {len(order)}/{len(order)} VERIFICATION CASE(S) PASSED.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
