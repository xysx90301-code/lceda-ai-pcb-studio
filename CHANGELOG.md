# Changelog

All notable changes to **LCEDA AI PCB Studio** are documented here.

## [v2.2.0] — 2026-12-26

### Added & Fixed
- **Mechanical Courtyard Collision P0 Gate (`COURTYARD_OVERLAP`) in `tools/physics_audit.py`**:
  - Added full `.epcb2` `POLY`/`FILL` path parser (`L`/`M`/`ARC`/`CARC`/`R`/`CIRCLE`) extracting real embedded Layer-48 physical component bodies and Layer-3 silkscreen outlines from every footprint.
  - Added 2-tier same-side mechanical clearance checker: **P0 blocking `COURTYARD_OVERLAP`** when physical component bodies overlap `> 0.25 mm`, and **P1 `SILK_COURTYARD_OVERLAP`** for silkscreen outline grazes; upgraded `tools/verify_cases.py` to **11/11 deterministic negative controls** (`Fault 11: COURTYARD_OVERLAP`).
- **Case 0 (`PD100W_SmartPower_6L`) V2 Complete Mechanical, Layout, Routing & Silkscreen Overhaul**:
  - Eliminated every V1 mechanical courtyard collision uncovered by visual review (`D1↔ENC1`, `ENC1↔Q1`, `C2↔C3`, `J2↔RS2`, `C14↔R12`, `C16↔R33`, `R24↔U3`): relocated `D1` south of `J1` (`17 mm` clear of `ENC1`), re-aligned symmetrical `Q1/Q2 – L1 – Q3/Q4` power bridge, and re-architected all 60 bottom passives into **100% uniform `0°` horizontal grid rows** with dedicated `1.7 mm` silkscreen aisles (`tightest clearance >= +0.47 mm`).
  - Re-routed natively with SuperSO8 polygon thermal pad keepouts (`4.65 × 4.75 mm`) and `ENC1` mechanical shaft keepouts to **official strict PCB DRC = 0 (`passed: true`, independent reopen verified)**: `347` standardized `0.30/0.60 mm` vias, `16` rebuilt solid 6-layer pours, `0 P0`, `0` courtyard overlaps, `0` non-45°, `0` component passthroughs, `0` inner-plane signal contamination, P1 warnings reduced from `16 → 9`, and tighter differential/Kelvin length matching (`INA_SP/N = 0.100 mm`, `SNS1P/N = 0.121 mm`, `USB_DP/DM = 0.122 mm`).
  - Placed **95/95 uniform `0°` non-overlapping silkscreen designators** (`alignMode=5`, pad/courtyard/text collision-free) and fixed JLCEDA Pro Layer-4 auto-mirror double-inversion (`mirror: false`) verified via 1016-DPI bottom-view Gerber rasterization.
- **3D Studio & Documentation Refinement**:
  - Updated `tools/build_3d_studio.py` KPI card (`外框碰撞 / 阻容穿线`) and rebuilt `studio/review_pd100w_6l.html`.
  - Refined repository title, GitHub About description, and `README.md` structure following top community open-source hardware engineering conventions.

## [v2.1.0] — 2026-12-26

### Added
- **Flagship 6-Layer 100W USB-C PD 3.1 Smart Power Supply (`Case 0: cases/00_pd100w_smartpower_6l/`)**:
  - Complete end-to-end 6-layer `70.0 × 50.0 mm` ENIG engineering package (`STM32G431CBU6` native UCPD + `SC8815QDER` 4-MOSFET synchronous buck-boost + `INA226AIDGSR` 4-wire Kelvin metrology + `TPS54302` / `ME6211` aux rails + `SMBJ28A` / `USBLC6-2SC6` protection): 95 components (34 live-verified LCSC C-codes), 61 nets, 346 pins, 3-sheet A4 schematic (official SCH DRC 0 errors, official `easyeda-schematic-review` **0 P0 / 0 P1**).
  - Converged official JLCEDA Pro strict PCB DRC from **681 → 0 violations** (`passed: true`, 8/8 DRC groups at 0) verified via independent **save → close → fresh reopen → readback**; 349 standardized `0.30/0.60 mm` vias, 1,708 traces, and 16 rebuilt solid 6-layer copper pours (`G36*`: `GTL=24 / GBL=17 / G1=1 / G2=0 / G3=6 / G4=1`).
  - Native `.epcb2` physics audit **PASS** (`0 P0`, `0` non-45°, `0` component passthrough, `0` signal traces on In1/In3/In4 reference/power planes, all 3 differential/Kelvin pairs matched: `INA_SP/N = 0.085 mm`, `SNS1P/N = 0.154 mm`, `USB_DP/DM = 0.201 mm`) + 2D diagnostic SVG (`docs/images/pd100w_6l_physics_diag.svg`).
  - Live **6-layer 4-inner-plane exploded WebGL 3D PBR + 95-component interactive iBOM Studio** (`studio/review_pd100w_6l.html`).
- **6-Layer Tooling & CI Upgrades**:
  - `tools/eprj3_audit.py`: Full 6-layer Gerber (`G1..G4`) detection & solid `G36*` verification (allowing signal-only `Gerber_InnerLayer2.G2`).
  - `tools/physics_audit.py`: 6-layer reference-plane contamination checking (`In1/In3/In4` must remain 0 signal traces; `In2` shielded routing allowed) + Kelvin/diff pair auto-matching.
  - `tools/build_3d_studio.py`: Enhanced 6-layer 4-inner-plane explosion spacing (`10.5x`), translucent FR-4 core, and `4.6x` via column elongation.
  - `tools/verify_cases.py` & `.github/workflows/ci.yml`: Upgraded to **7/7 automated verification cases** including full Case 0 6-layer CAM, physics, and 3D studio checks; `ACCEPTANCE.md` `G7` promoted to `PASS` (**weighted completion `95%`**).

## [v2.0.0] — 2026-12-25

### Added
- **Universal Native `.epcb2` Physical & Electrical Audit Engine (`tools/physics_audit.py`)**:
  - Zero-dependency multi-section `.epcb2` parser (reconstructs embedded `FOOTPRINT` local pad libraries, replays append-only delete tombstones, transforms Top/Bottom pads to millimeter world coordinates).
  - IPC-2152 trace current capacity (`ΔT = 20°C`, 1 oz outer / 0.5 oz inner) & power via-array budget auditor.
  - Outward-ray acute-angle acid-trap detector (`< 85°`) with automatic M3 mounting-hole 8-via radial GND spoke hub exemption (eliminated 64 false positives on Matrix V2, converging cleanly to 2 real GND hits).
  - 2L/4L Via-in-Pad detector (auto-exempts 6L+ JLCPCB free resin-plugged vias), same-layer passive component passthrough detector, inner-plane signal contamination detector, and differential/Kelvin pair length-skew (`ΔL`) checker.
  - Automated 2D red-circle diagnostic SVG generator (`docs/images/matrix_v2_physics_diag.svg`).
- **Universal Any-Board Interactive 3D PBR + iBOM + Click-to-Fly Audit Studio Generator (`tools/build_3d_studio.py`)**:
  - One CLI command transforms any `.epcb2` + RS-274X Gerber ZIP (2L/4L/6L) into a single-file interactive WebGL 3D PCB Review Workbench HTML (real inner copper plane explosion, 4 solder-mask colorways, interactive soldering iBOM with progress tracking, and click-to-fly 3D camera error beacon pins).
  - Generated and published live GitHub Pages studios (`review_matrix_v2.html`, `review_ring_v1.html`).
- **Expanded Verification Suite (`tools/verify_cases.py`, 6/6 PASS)**:
  - Added `Case 5 (physics_guard)` with 5 injected physical/electrical faults (total **10/10 deterministic negative controls** across CAM + Physics + Tri-State).
  - Added `Case 6 (studio_gen)` live end-to-end universal 3D workbench generation smoke test.
- **One-Line Cross-Host Skill Installers**: `scripts/install.ps1` (Windows) and `scripts/install.sh` (macOS/Linux), plus `npx skills add` compatibility.

## [v1.0.0] — 2026-12-25

### Added
- Initial public release for **#嘉立创EDA AI生态热身赛** (AI Agent Track).
- Installable Phase 0–4 AI PCB engineering Skill (`skills/lceda-ai-pcb-studio/`), knowledge base, and 4-stage prompt templates.
- Portable `.eprj3` / Gerber / BOM / PnP tri-state auditor (`tools/eprj3_audit.py`) and generic 1016-DPI RS-274X Gerber PBR rasterizer (`tools/gerber_to_pbr.py`).
- Verified 0-DRC real `.eprj3` benchmark cases (`BREATH_555_MATRIX_V2`, `BREATH_555_V1`) + 5-fault CAM/tri-state negative controls.
- Industrial white-studio 9-act interactive Three.js showcase (`studio/matrix_studio_v3.html`), dark-gold cinema edition (`studio/matrix_cinema_v2.html`), pure Python DSP 125 BPM video renderer (`tools/render_studio_video.py`), and orphan `media` branch hosting 76.8s 1080p MP4 & covers.
- Dual-version Python 3.11 / 3.12 GitHub Actions CI with automated secret/path hygiene scan (`tools/check_no_secrets.py`).
