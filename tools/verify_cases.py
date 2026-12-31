"""LCEDA AI PCB Studio — 7-Case Automated Verification & 15-Fault Negative-Control Suite.

Covers competition reproducibility requirements (>= 3 runnable cases + exception/fault handling):
  Case 0 (pd100w_6l)    : 6-layer 70x50mm 100W USB-C PD 3.1 Smart Power Supply V7 (95 comps, 292 vias, 614 teardrops, DRC 681->0, 0 P0 / 0 P1, 0 net-naming / 0 split-layer / 0 unsplit-T / 95-95 BOM-PnP)
  Case 1 (matrix_v2)    : 2-layer 60x35mm BREATH-555 Matrix V2 (.eprj3 + Gerber + BOM + PnP + DRC 6->0 + 1016-DPI PBR)
  Case 2 (ring_v1)      : 2-layer 52x45mm BREATH-555 Ring V1 (.eprj3 + Gerber + BOM + PnP + Phase 0 HTML)
  Case 3 (fault_guard)  : 7 CAM, BOM/PnP & tri-state negative controls (empty pour, missing GKO, non-45, 2L VIP, UNMEASURED gate, BOM/PnP mismatch, same-C-code spec conflict)
  Case 4 (gerber_pbr)   : Live RS-274X Gerber -> 7-layer 1016-DPI PBR rasterization end-to-end verification
  Case 5 (physics_guard): Native .epcb2 IPC-2152/geometry baselines + 8 injected physics/courtyard/same-layer/RT-32 faults (15/15 total guards) + SVG
  Case 6 (studio_gen)   : Live universal any-board 3D PBR + iBOM + click-to-fly error pin HTML generator smoke test

Usage:
  python tools/verify_cases.py
  python tools/verify_cases.py --case pd100w_6l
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

from tools.build_3d_studio import build_3d_studio_html
from tools.eprj3_audit import audit_bom_pnp_consistency, audit_cad_geometry, audit_case_dir, audit_gerber_zip
from tools.gerber_to_pbr import BoardRasterizer, rasterize_gerber_zip
from tools.physics_audit import parse_epcb2, render_diagnostic_svg, run_physics_audit


def case_pd100w_6l() -> bool:
    """Flagship 6-layer 70x50mm 100W USB-C PD 3.1 Buck-Boost Smart Power Supply end-to-end audit."""
    case_dir = ROOT / "cases" / "00_pd100w_smartpower_6l"
    report = audit_case_dir(case_dir, expect_layers=6)
    assert report["overall_verdict"] == "PASS", f"Case 0 audit failed: {json.dumps(report, ensure_ascii=False)}"

    outline = report["gerber"]["outline"]
    assert abs(outline["width_mm"] - 70.0) < 0.05 and abs(outline["height_mm"] - 50.0) < 0.05, outline
    assert report["gerber"]["layer_count"] == 6, report["gerber"]
    g36 = report["gerber"]["g36_solid_pours"]
    for req_layer in (
        "Gerber_TopLayer.GTL",
        "Gerber_BottomLayer.GBL",
        "Gerber_InnerLayer1.G1",
        "Gerber_InnerLayer3.G3",
        "Gerber_InnerLayer4.G4",
    ):
        assert g36.get(req_layer, 0) >= 1, f"Missing G36* solid pour on {req_layer}: {g36}"
    assert report["gerber"]["drill_hits"].get("Drill_PTH_Through_Via.DRL") == 292, report["gerber"]["drill_hits"]
    assert report["pnp"]["rows"] == 95, report["pnp"]

    epcb2 = case_dir / "project" / "pcb" / "PCB1.epcb2"
    board = parse_epcb2(epcb2)
    phys = run_physics_audit(board)
    s = phys["summary"]
    assert phys["verdict"] == "PASS" and s["p0_blocking"] == 0 and s["p1_warnings"] == 0, phys
    assert s["board_size_mm"] == [outline["width_mm"], outline["height_mm"]]
    assert report["eprj3"]["epcb2_active_primitives"]["TEARDROP"] >= 600
    assert s["sub_10um_traces"] == 0
    assert run_physics_audit(board, power_budgets_a={"ABSENT": 1})["verdict"] == "UNMEASURED"
    assert s["traces"] == 1014 and len(board["pours"]) == 16
    rails = phys["power_rails_ipc2152"]
    assert all(r["status"] == r["path_status"] == "UNMEASURED" for r in rails.values())
    assert rails["VBUS"]["via_sum_assuming_parallel_a"] == 6.5
    assert rails["VOUT"]["via_count"] == 15
    assert {p["layer"]: p["outline_area_mm2"] for p in rails["VBUS"]["pours"]} == {1: 125.8, 17: 346.5}
    assert [p["layer"] for p in rails["SW1"]["pours"]] == [1]
    assert all(p["outline_area_mm2"] and p["outline_area_mm2"] > 0 for p in rails["VOUT_INT"]["pours"])
    assert s["layer_count"] == 6 and s["components"] == 95 and s["vias"] == 292, s
    assert s["non45_count"] == 0 and s["outward_acute_count"] == 0 and s["passthrough_count"] == 0 and s["inner_plane_signal_count"] == 0, s
    assert s.get("courtyard_overlap_count", 0) == 0, s
    assert s.get("split_group_layer_count", 0) == 0 and s.get("unsplit_t_count", 0) == 0 and s.get("net_naming_issue_count", 0) == 0, s
    recon = report["bom_pnp_reconciliation"]
    assert recon["verdict"] == "PASS" and recon["bom_designators"] == 95 and recon["pnp_designators"] == 95, recon
    assert recon["c_code_conflicts"] == 0 and recon["duplicate_feeder_codes"] == 0, recon
    assert len(phys["differential_pairs"]) == 3, phys["differential_pairs"]
    for dp in phys["differential_pairs"]:
        assert dp["status"] == "PASS" and dp["skew_mm"] <= 0.05 and dp["same_layer"], dp

    assert (case_dir / "docs" / "PD100W_Phase0_Preview.html").is_file()
    assert (case_dir / "outputs" / "PD100W_SmartPower_6L_Schematic_Review.html").is_file()
    assert (ROOT / "studio" / "review_pd100w_6l.html").is_file()

    gerber_zip = case_dir / "outputs" / "PD100W_SmartPower_6L_Gerber.zip"
    with tempfile.TemporaryDirectory(prefix="lceda_6l_") as td:
        out_html = Path(td) / "review_6l_smoke.html"
        info = build_3d_studio_html(epcb2, gerber_zip, out_html, title="PD100W 6L CI Smoke", px_per_mm=12.0)
        assert info["layer_count"] == 6 and info["inner_planes"] == 4 and info["components"] == 95 and info["physics_verdict"] == "PASS", info

    skews = ", ".join(f"{dp['pair'].split('/')[0].strip()}={dp['skew_mm']}mm" for dp in phys["differential_pairs"])
    print(
        f"[PASS] Case 0 (pd100w_6l): 70.0x50.0mm 6L V7 .eprj3 + Gerber (G36 GTL={g36['Gerber_TopLayer.GTL']}/GBL={g36['Gerber_BottomLayer.GBL']}/"
        f"G1={g36['Gerber_InnerLayer1.G1']}/G3={g36['Gerber_InnerLayer3.G3']}/G4={g36['Gerber_InnerLayer4.G4']}, vias=292, teardrops={report['eprj3']['epcb2_active_primitives']['TEARDROP']}), "
        f"95 comps (BOM=95/PnP=95, 0 C-code conflicts), 0 P0 / 0 P1 / 0 courtyard / 0 split-layer / 0 unsplit-T / 0 net-naming / 0 acute, diff/Kelvin skew ({skews}), 6L 4-inner-plane 3D studio verified."
    )
    return True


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


def case_fault_guard() -> bool:
    """5 CAM & tri-state negative controls: inject real PCB/CAM defects and prove deterministic rejection."""
    clean_zip = ROOT / "cases" / "01_breath555_matrix_v2" / "outputs" / "BREATH_555_Matrix_V2_Gerber.zip"
    clean_cad = json.loads((ROOT / "studio" / "video_assets" / "matrix_cinema_cad_data.json").read_text(encoding="utf-8"))

    with tempfile.TemporaryDirectory(prefix="lceda_fault_") as td:
        tmp = Path(td)

        # Fault 1: Strip G36* solid copper pours from TopLayer
        f1_zip = tmp / "fault_empty_pour.zip"
        with zipfile.ZipFile(clean_zip, "r") as zin, zipfile.ZipFile(f1_zip, "w", zipfile.ZIP_DEFLATED) as zout:
            for item in zin.infolist():
                data = zin.read(item.filename)
                if item.filename == "Gerber_TopLayer.GTL":
                    data = data.decode("utf-8", errors="replace").replace("G36*", "G04 STRIPPED*").encode("utf-8")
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

        # Fault 3: Inject arbitrary non-45° active trace
        bad_cad_angle = copy.deepcopy(clean_cad)
        bad_cad_angle["segs"].append({"x1": 10.0, "y1": 10.0, "x2": 14.0, "y2": 11.65, "layer": 1, "w": 0.25})
        r3 = audit_cad_geometry(bad_cad_angle, allow_vip=False)
        assert r3["verdict"] == "FAIL" and r3["non45_count"] >= 1, r3

        # Fault 4: Inject Via-in-Pad directly on a 2L SMD pad center
        bad_cad_vip = copy.deepcopy(clean_cad)
        pad_target = next(p for c in bad_cad_vip["components"] for p in c.get("localPads", []) if p.get("w", 0) > 0.3)
        bad_cad_vip["vias"].append({"x": pad_target["x"], "y": pad_target["y"]})
        r4 = audit_cad_geometry(bad_cad_vip, allow_vip=False)
        assert r4["verdict"] == "FAIL" and r4["via_in_pad_count"] >= 1, r4

        # Fault 5: Tri-state UNMEASURED gate when external BOM/PnP are absent
        partial_case = tmp / "partial_no_bom"
        (partial_case / "outputs").mkdir(parents=True)
        (partial_case / "outputs" / "Board_Gerber.zip").write_bytes(clean_zip.read_bytes())
        r5 = audit_case_dir(partial_case, expect_layers=2)
        assert r5["overall_verdict"] == "UNMEASURED" and r5["bom"]["verdict"] == "UNMEASURED" and r5["pnp"]["verdict"] == "UNMEASURED", r5

        # Fault 6: BOM vs PickAndPlace designator mismatch (missing U1 in PnP)
        bom6 = tmp / "bom6.csv"
        pnp6 = tmp / "pnp6.csv"
        bom6.write_text("Designator,Value,Footprint,Manufacturer Part,Supplier Part\nU1,STM32,QFN48,STM32G431,C529076\nR1,10k,0603,0603WAF1002,C25804\n", encoding="utf-8")
        pnp6.write_text("Designator,Mid X,Mid Y,Layer,Rotation\nR1,10,10,TopLayer,0\n", encoding="utf-8")
        r6 = audit_bom_pnp_consistency(bom6, pnp6)
        assert r6["verdict"] == "FAIL" and any(f["code"] == "BOM_PNP_MISMATCH" for f in r6["findings"]), r6

        # Fault 7: Same LCSC C-code mapped to conflicting Value/Footprint specs
        bom7 = tmp / "bom7.csv"
        pnp7 = tmp / "pnp7.csv"
        bom7.write_text("Designator,Value,Footprint,Manufacturer Part,Supplier Part\nR1,10k,0603,0603WAF1002,C25804\nR2,100k,0603,0603WAF1003,C25804\n", encoding="utf-8")
        pnp7.write_text("Designator,Mid X,Mid Y,Layer,Rotation\nR1,10,10,TopLayer,0\nR2,15,10,TopLayer,0\n", encoding="utf-8")
        r7 = audit_bom_pnp_consistency(bom7, pnp7)
        assert r7["verdict"] == "FAIL" and any(f["code"] == "C_CODE_SPEC_CONFLICT" for f in r7["findings"]), r7

    print(
        "[PASS] Case 3 (fault_guard): 7/7 CAM, BOM/PnP & tri-state negative controls verified — caught empty G36* pour, missing GKO, "
        "non-45° trace, 2L Via-in-Pad, tri-state UNMEASURED gate, BOM/PnP mismatch, and same-C-code spec conflict."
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
        f"[PASS] Case 4 (gerber_pbr): live 1016-DPI rasterization succeeded -> {meta['resolution'][0]}x{meta['resolution'][1]} px, "
        f"7 PBR masks + composite preview, drill_hits={meta['drill_count']}."
    )
    return True


def case_physics_guard() -> bool:
    """Native .epcb2 IPC-2152 & geometry audit baselines + 5 injected physics negative controls (10/10 total)."""
    m2_epcb2 = ROOT / "cases" / "01_breath555_matrix_v2" / "project" / "pcb" / "PCB1.epcb2"
    v1_epcb2 = ROOT / "cases" / "02_breath555_ring_v1" / "project" / "pcb" / "PCB1.epcb2"

    m2_board = parse_epcb2(m2_epcb2)
    m2_audit = run_physics_audit(m2_board, power_budgets_a={"VBUS": 1.0, "VBAT": 1.0, "3V3": 0.5})
    assert m2_audit["verdict"] == "PASS" and m2_audit["summary"]["p0_blocking"] == 0, m2_audit

    v1_board = parse_epcb2(v1_epcb2)
    v1_audit = run_physics_audit(v1_board, power_budgets_a={"VBUS": 1.0, "VBAT": 1.0})
    assert v1_audit["verdict"] == "PASS" and v1_audit["summary"]["p0_blocking"] == 0, v1_audit

    # Physics Fault 1: Undersized VBUS trace vs 3.0A IPC-2152 budget
    b1 = copy.deepcopy(m2_board)
    b1["traces"].append({"id": "f_amp", "net": "VBUS", "layer": 1, "x1": 10.0, "y1": 10.0, "x2": 20.0, "y2": 10.0, "width_mm": 0.20, "length_mm": 10.0})
    r1 = run_physics_audit(b1, power_budgets_a={"VBUS": 3.0})
    assert r1["verdict"] == "FAIL" and any(f["code"] == "IPC2152_AMPACITY_UNDERSIZED" for f in r1["findings"]), r1

    # Physics Fault 2: Signal trace polluting 4L inner reference plane (In1, layerId=15)
    b2 = copy.deepcopy(m2_board)
    b2["layer_count"] = 4
    b2["traces"].append({"id": "f_in1", "net": "SPI_SCK", "layer": 15, "x1": 15.0, "y1": 15.0, "x2": 25.0, "y2": 15.0, "width_mm": 0.25, "length_mm": 10.0})
    r2 = run_physics_audit(b2)
    assert r2["verdict"] == "FAIL" and any(f["code"] == "INNER_PLANE_SIGNAL_TRACE" for f in r2["findings"]), r2

    # Physics Fault 3: Acute 45° outward-ray acid trap on a signal junction
    b3 = copy.deepcopy(m2_board)
    b3["traces"].extend([
        {"id": "f_ac1", "net": "SIG_TEST", "layer": 1, "x1": 30.0, "y1": 20.0, "x2": 36.0, "y2": 20.0, "width_mm": 0.25, "length_mm": 6.0},
        {"id": "f_ac2", "net": "SIG_TEST", "layer": 1, "x1": 30.0, "y1": 20.0, "x2": 34.0, "y2": 24.0, "width_mm": 0.25, "length_mm": 5.657},
    ])
    r3 = run_physics_audit(b3)
    assert any(f["code"] == "OUTWARD_ACUTE_ANGLE" and f["net"] == "SIG_TEST" for f in r3["findings"]), r3

    # Physics Fault 4: Same-layer alien trace passing between two SMD pads of a 2-pin resistor
    b4 = copy.deepcopy(m2_board)
    r_target = next(c for c in b4["components"] if re.match(r"^R\d+$", c["des"]) and len([p for p in c["pads"] if p["hole"] == 0]) == 2)
    p1, p2 = [p for p in r_target["pads"] if p["hole"] == 0][:2]
    mx, my = (p1["x"] + p2["x"]) * 0.5, (p1["y"] + p2["y"]) * 0.5
    dx, dy = p2["x"] - p1["x"], p2["y"] - p1["y"]
    nx, ny = -dy, dx
    b4["traces"].append({"id": "f_pt", "net": "ALIEN_CLK", "layer": p1["layer"], "x1": mx - nx, "y1": my - ny, "x2": mx + nx, "y2": my + ny, "width_mm": 0.20, "length_mm": 2.0})
    r4 = run_physics_audit(b4)
    assert any(f["code"] == "COMPONENT_PASSTHROUGH" and f.get("designator") == r_target["des"] for f in r4["findings"]), r4

    # Physics Fault 5: High-speed differential / Kelvin pair length skew > 1.0 mm
    b5 = copy.deepcopy(m2_board)
    b5["traces"].extend([
        {"id": "f_dp", "net": "USB_DP", "layer": 1, "x1": 20.0, "y1": 10.0, "x2": 30.0, "y2": 10.0, "width_mm": 0.25, "length_mm": 10.0},
        {"id": "f_dm", "net": "USB_DM", "layer": 1, "x1": 20.0, "y1": 11.0, "x2": 33.0, "y2": 11.0, "width_mm": 0.25, "length_mm": 13.0},
    ])
    r5 = run_physics_audit(b5)
    assert any(f["code"] == "DIFF_PAIR_SKEW" and "USB_DP" in f["net"] for f in r5["findings"]), r5

    # Physics Fault 6: Same-layer mechanical body collision (e.g., TVS body crashing into encoder housing)
    b6 = copy.deepcopy(m2_board)
    c_a, c_b = b6["components"][0], b6["components"][1]
    c_b["layer"] = c_a["layer"]
    ca = c_a["courtyard"]
    c_b["courtyard"] = [ca[0] + 0.1, ca[1] + 0.5, ca[2] + 0.1, ca[3] + 0.5]
    r6 = run_physics_audit(b6)
    assert r6["verdict"] == "FAIL" and any(f["code"] == "COURTYARD_OVERLAP" for f in r6["findings"]), r6

    b6["components"] = [c_a, c_b]
    c_a["courtyard"] = [0, 1, 0, 1]
    for start, expected in [(0.75, 0), (0.749, 1), (1, 0)]:
        c_b["courtyard"] = [start, 2, 0, 1]
        assert run_physics_audit(b6)["summary"]["courtyard_overlap_count"] == expected
    c_b["layer"] = 3 - c_a["layer"]
    c_b["courtyard"] = c_a["courtyard"]
    assert run_physics_audit(b6)["summary"]["courtyard_overlap_count"] == 0

    # Physics Fault 7: Same-group same-layer violation (USB_DP on L1 while USB_DM on L2)
    b7 = copy.deepcopy(m2_board)
    b7["traces"].extend([
        {"id": "f_sl1", "net": "USB_DP", "layer": 1, "x1": 20.0, "y1": 10.0, "x2": 30.0, "y2": 10.0, "width_mm": 0.20, "length_mm": 10.0},
        {"id": "f_sl2", "net": "USB_DM", "layer": 2, "x1": 20.0, "y1": 10.5, "x2": 30.0, "y2": 10.5, "width_mm": 0.20, "length_mm": 10.0},
    ])
    r7 = run_physics_audit(b7)
    assert r7["verdict"] == "FAIL" and any(f["code"] == "SPLIT_GROUP_LAYER" for f in r7["findings"]), r7

    # Physics Fault 8: RT-32 unsplit T-junction (branch endpoint landing inside main trunk)
    b8 = copy.deepcopy(m2_board)
    b8["traces"].extend([
        {"id": "f_ut1", "net": "SPI_MOSI", "layer": 1, "x1": 10.0, "y1": 25.0, "x2": 30.0, "y2": 25.0, "width_mm": 0.20, "length_mm": 20.0},
        {"id": "f_ut2", "net": "SPI_MOSI", "layer": 1, "x1": 20.0, "y1": 25.0, "x2": 20.0, "y2": 32.0, "width_mm": 0.20, "length_mm": 7.0},
    ])
    r8 = run_physics_audit(b8)
    assert any(f["code"] == "UNSPLIT_T_JUNCTION" and f["net"] == "SPI_MOSI" for f in r8["findings"]), r8

    with tempfile.TemporaryDirectory(prefix="lceda_svg_") as td:
        svg_p = Path(td) / "diag.svg"
        render_diagnostic_svg(m2_board, m2_audit, svg_p)
        assert svg_p.is_file() and "<svg" in svg_p.read_text(encoding="utf-8")

    print(
        "[PASS] Case 5 (physics_guard): real .epcb2 IPC-2152 & geometry baselines PASS + 8/8 injected physics faults caught "
        "(IPC-2152 undersized, inner-plane signal, outward acute trap, R-passthrough, diff-pair skew, courtyard overlap, split-group layer, RT-32 unsplit-T) + SVG verified."
    )
    return True


def case_studio_gen() -> bool:
    """Live end-to-end Universal Any-Board 3D PBR + iBOM + 3D-Audit-Pin Workbench HTML generator test."""
    raster = BoardRasterizer(0, 10, 0, 10, px_per_mm=10)
    pixels = raster.rasterize_gerber(
        "G36*X100000Y100000D02*X900000Y100000D01*X900000Y900000D01*X100000Y900000D01*X100000Y100000D01*"
        "X300000Y300000D02*X300000Y700000D01*X700000Y700000D01*X700000Y300000D01*X300000Y300000D01*G37*"
    )
    assert pixels[20, 20] == 255 and pixels[50, 50] == 0
    m2_epcb2 = ROOT / "cases" / "01_breath555_matrix_v2" / "project" / "pcb" / "PCB1.epcb2"
    m2_zip = ROOT / "cases" / "01_breath555_matrix_v2" / "outputs" / "BREATH_555_Matrix_V2_Gerber.zip"
    with tempfile.TemporaryDirectory(prefix="lceda_3d_") as td:
        out_html = Path(td) / "review_matrix.html"
        info = build_3d_studio_html(m2_epcb2, m2_zip, out_html, title="Matrix </script> & V2", px_per_mm=16.0)
        assert info["layer_count"] == 2 and info["components"] == 57 and info["physics_verdict"] == "PASS", info
        assert out_html.is_file() and out_html.stat().st_size > 100_000
        html = out_html.read_text("utf8")
        assert "Matrix </script>" not in html and "Matrix &lt;/script&gt;" in html

    print(
        f"[PASS] Case 6 (studio_gen): live universal 3D PBR + iBOM HTML generated "
        f"({info['size_kb']} KB, {info['components']} 3D comps, {info['vias']} vias, verdict={info['physics_verdict']})."
    )
    return True


def main() -> int:
    ap = argparse.ArgumentParser(description="Run LCEDA AI PCB Studio automated verification suite.")
    ap.add_argument(
        "--case",
        choices=["all", "pd100w_6l", "matrix_v2", "ring_v1", "fault_guard", "gerber_pbr", "physics_guard", "studio_gen"],
        default="all",
    )
    args = ap.parse_args()

    runners = {
        "pd100w_6l": case_pd100w_6l,
        "matrix_v2": case_matrix_v2,
        "ring_v1": case_ring_v1,
        "fault_guard": case_fault_guard,
        "gerber_pbr": case_gerber_pbr,
        "physics_guard": case_physics_guard,
        "studio_gen": case_studio_gen,
    }
    order = list(runners.keys()) if args.case == "all" else [args.case]
    for name in order:
        runners[name]()
    print(f"\nALL {len(order)}/{len(order)} VERIFICATION CASE(S) PASSED.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
