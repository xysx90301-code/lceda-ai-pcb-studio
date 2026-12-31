# Changelog

All notable changes to **LCEDA AI PCB Studio** are documented here.

## [v2.4.0] — 2026-12-31

### Added & Hardened
- **4 New Industry-Standard Verification Gates & 15/15 Negative Controls (`11/11 → 15/15`)**:
  - `tools/eprj3_audit.py`: Added `audit_bom_pnp_consistency()` for 3-way BOM ↔ PickAndPlace designator reconciliation (`BOM_PNP_MISMATCH` P0, cleanly excluding non-BOM board features `TP*/FID*/H*/MH*`), same-LCSC-C-code Footprint/MPN conflict detection (`C_CODE_SPEC_CONFLICT` P0), and duplicate same-Value+Footprint feeder-code detection (`DUPLICATE_FEEDER_CODE` P1).
  - `tools/physics_audit.py`: Added **Same-Group Same-Layer Pair Gate** (`SPLIT_GROUP_LAYER` P0 — verifies matched differential/Kelvin pairs traverse identical copper layer sets), **RT-32 Unsplit T-Junction Gate** (`UNSPLIT_T_JUNCTION` P1), and **Net Naming Hygiene Audit** (`net_naming_issue_count` — uppercase ASCII, zero `$` / `NET#` placeholders).
  - `tools/verify_cases.py`: Upgraded to **15/15 deterministic negative controls** (7/7 in `fault_guard` + 8/8 in `physics_guard`), and verified Case 0 (`PD100W_SmartPower_6L` V7) passes all 4 new gates cleanly: **`BOM=95/PnP=95` (0 conflicts, 0 duplicate feeder C-codes), `60/60` clean net names, `3/3` differential/Kelvin pairs on identical layers `[2, 16]`, and `0` RT-32 unsplit T-junctions**.
- **Agent Skill & Knowledge Base Upgrade (`skills/lceda-ai-pcb-studio/SKILL.md`)**:
  - Integrated "2 mandatory + 2 on-demand" read-only blind review gates, `BASELINE_DRIFT` anti-cheat rule, same-group same-layer & RT-32 unsplit-T checks, BOM/PnP/C-code reconciliation, and actual branch current (RMS/peak/worst-case via share) guidance; rebuilt `studio/review_pd100w_6l.html` and `docs/images/pd100w_6l_physics_diag.svg`.

## [v2.3.0] — 2026-12-27

### Added & Fixed
- **Case 0 (`PD100W_SmartPower_6L`) V7 Dual-Model Cross-Audit Electrical & Layout Closure (`0 DRC / 0 P0 / 0 P1`)**:
  - **Electrical Fixes Verified Across Schematic & PCB (322/322 connected pins 0 mismatches)**: Connected `SC8815` `VDRV` (`U2.25`) to `SC_VCC` (`U2.24`) per Southchip datasheet (`~8.28 mA` average gate-drive current for 4× BSC059N04LS6 at 450 kHz); returned `C18.2`, `U2.12/13`, and `R12.2` to `PGND`; swapped `R8`/`R9` star-ground bridges from `2.2 Ω` to verified LCSC `C21189` (`0603WAF0000T5E` `0 Ω`); corrected `C4/C5/C7` (`C12891`) labels from `35 V` to `25 V` and removed overstated `28V/5A` silkscreen from `J1` (`C165948`).
  - **RF/Analog/Power Layout & Routing Overhaul**: Pulled crystal `Y1` + `C21/C22` beside `U1` (`OSC_IN+OSC_OUT` cut from `26.5 → 14.1 mm`, 0 vias, 100% G4 solid ground plane underneath); pulled `C18/C19` beside `U2.24/25` (`1.80 / 2.68 mm`, 0 vias); moved feedback divider `R11/R12` beside `U2.14` to shorten `SC_FB` away from switching copper; widened high-current corridors (`VOUT_INT` 1.60 mm + expanded L1 pour, `VBUS_PWR` 1.65 mm, `VOUT` 1.60–1.80 mm, `SW1/SW2` 1.05–1.40 mm) and gate drives (`0.32 mm`); added **614 native teardrops**.
  - **Independent Verification**: Official 3-sheet SCH DRC = `0`, official `easyeda-schematic-review` = **`0 P0 / 0 P1`**, independent fresh-reopen official strict PCB DRC = **`0` (`passed: true`, 8/8 groups at 0)**, vias reduced `347 → 292`, traces simplified `1,641 → 1,014` (`0` sub-10µm slivers), native `.epcb2` physics audit **`0 P0 / 0 P1`** (`0` courtyard overlap, `0` outward acute angles, `0` non-45°, `0` passthrough, `0` inner-plane signal traces), and differential/Kelvin length skews tightened to **`0.001 / 0.001 / 0.004 mm`**.
- **Core Auditor, PBR Rasterizer, 3D Workbench & CI Hardening (Codex + Antigravity)**:
  - `tools/physics_audit.py`: Fixed `R`-format board outline parsing (`70.0 × 50.0 mm` exact match with GKO), added shoelace polygon pour area calculation (`L1_VOUT_INT`), added `POUR` area + parallel via-array reporting, prevented false `PASS` on unbudgeted power rails (`UNMEASURED`), added sub-10µm trace counter, and fixed rotated/polygon pad envelopes with boundary & cross-layer courtyard tests.
  - `tools/gerber_to_pbr.py`: Fixed multi-contour `G36*` Gerber inner-hole rasterization (`BoardRasterizer` unit test added).
  - `tools/build_3d_studio.py`: Fixed 3D component box double-rotation, added HTML/XSS escaping, added vias & inner-layer header counters, loading timeout status, mobile responsive layout, and empty iBOM search states; rebuilt all live studio HTMLs.
  - `.github/workflows/ci.yml`: Upgraded to `actions/checkout@v6` and `actions/setup-python@v6` with explicit `permissions: contents: read` (eliminates Node.js 20 deprecation warnings).
  - Documentation: Added `docs/review_v2_2.md`, expanded `docs/multi_model_eval.md` with Codex cross-audit results, and redesigned `README.md` with user-first 30-second self-board guide, 7-catch dual-model audit table, V5c→V7 visual comparisons, and concise English summary.

## [v2.2.0] — 2026-12-26

### Added & Fixed
- **Mechanical Courtyard Collision P0 Gate (`COURTYARD_OVERLAP`) in `tools/physics_audit.py`**:
  - Added full `.epcb2` `POLY`/`FILL` path parser (`L`/`M`/`ARC`/`CARC`/`R`/`CIRCLE`) extracting real embedded Layer-48 physical component bodies and Layer-3 silkscreen outlines from every footprint.
  - Added 2-tier same-side mechanical clearance checker: **P0 blocking `COURTYARD_OVERLAP`** when physical component bodies overlap `> 0.25 mm`, and **P1 `SILK_COURTYARD_OVERLAP`** for silkscreen outline grazes; upgraded `tools/verify_cases.py` to **11/11 deterministic negative controls** (`Fault 11: COURTYARD_OVERLAP`).
- **Case 0 (`PD100W_SmartPower_6L`) V2 Complete Mechanical, Layout, Routing & Silkscreen Overhaul**:
  - Eliminated every V1 mechanical courtyard collision uncovered by visual review (`D1↔ENC1`, `ENC1↔Q1`, `C2↔C3`, `J2↔RS2`, `C14↔R12`, `C16↔R33`, `R24↔U3`), aligned all 60 bottom passives to uniform `0°` horizontal grid rows, placed 95/95 uniform `0°` silkscreen designators, and fixed JLCEDA Pro Layer-4 auto-mirror double-inversion (`mirror: false`).

## [v2.1.0] — 2026-12-26

### Added
- **Flagship 6-Layer 100W USB-C PD 3.1 Smart Power Supply (`Case 0: cases/00_pd100w_smartpower_6l/`)** initial 0-DRC landing (`681 → 0`), 6-layer auditor & 4-inner-plane exploded 3D studio upgrades, and 7/7 CI matrix.

## [v2.0.0] — 2026-12-25

### Added
- Universal native `.epcb2` physical & electrical audit engine (`tools/physics_audit.py`), universal any-board 3D PBR + iBOM + click-to-fly audit studio generator (`tools/build_3d_studio.py`), 10/10 negative controls, and one-line cross-host Skill installers.

## [v1.0.0] — 2026-12-25

### Added
- Initial public release for **#嘉立创EDA AI生态热身赛** (AI Agent Track): installable Phase 0–4 Skill, `eprj3_audit.py`, `gerber_to_pbr.py`, `BREATH_555_MATRIX_V2` & `BREATH_555_V1` 0-DRC cases, white-studio Three.js showcase & 76.8s 1080p MP4 on orphan `media` branch.
