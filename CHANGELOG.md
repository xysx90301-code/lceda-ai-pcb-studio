# Changelog

All notable changes to **LCEDA AI PCB Studio** are documented here.

## [v2.0.0] — 2026-12-25

### Added
- **Universal Native `.epcb2` Physical & Electrical Audit Engine (`tools/physics_audit.py`)**:
  - Zero-dependency multi-section `.epcb2` parser (reconstructs embedded `FOOTPRINT` local pad libraries, replays append-only delete tombstones, transforms Top/Bottom pads to millimeter world coordinates).
  - IPC-2152 trace current capacity (`ΔT = 20°C`, 1 oz outer / 0.5 oz inner) & power via-array budget auditor.
  - Outward-ray acute-angle acid-trap detector (`< 85°`) with automatic M3 mounting-hole 8-via radial GND spoke hub exemption (eliminated 64 false positives on Matrix V2, converging cleanly to 2 real GND hits).
  - 2L/4L Via-in-Pad detector (auto-exempts 6L+ JLCPCB free resin-plugged vias), same-layer passive component passthrough detector, 4L inner-plane signal contamination detector, and differential/Kelvin pair length-skew (`ΔL`) checker.
  - Automated 2D red-circle diagnostic SVG generator (`docs/images/fk723_physics_diag.svg`, `matrix_v2_physics_diag.svg`).
- **Universal Any-Board Interactive 3D PBR + iBOM + Click-to-Fly Audit Studio Generator (`tools/build_3d_studio.py`)**:
  - One CLI command transforms any `.epcb2` + RS-274X Gerber ZIP (2L/4L/6L) into a single-file interactive WebGL 3D PCB Review Workbench HTML (real inner copper plane explosion, 4 solder-mask colorways, interactive soldering iBOM with progress tracking, and click-to-fly 3D camera error beacon pins).
  - Generated and published live GitHub Pages studios for all 3 real boards (`review_fk723_4layer.html`, `review_matrix_v2.html`, `review_ring_v1.html`).
- **Expanded Verification Suite (`tools/verify_cases.py`, 7/7 PASS)**:
  - Added `Case 6 (physics_guard)` with 5 injected physical/electrical faults (total **10/10 deterministic negative controls** across CAM + Physics + Tri-State).
  - Added `Case 7 (studio_gen)` live end-to-end 4-layer 3D workbench generation smoke test.
- **One-Line Cross-Host Skill Installers**: `scripts/install.ps1` (Windows) and `scripts/install.sh` (macOS/Linux), plus `npx skills add` compatibility.

## [v1.0.0] — 2026-12-25

### Added
- Initial public release for **#嘉立创EDA AI生态热身赛** (AI Agent Track).
- Installable Phase 0–4 AI PCB engineering Skill (`skills/lceda-ai-pcb-studio/`), knowledge base, and 4-stage prompt templates.
- Portable `.eprj3` / Gerber / BOM / PnP tri-state auditor (`tools/eprj3_audit.py`) and generic 1016-DPI RS-274X Gerber PBR rasterizer (`tools/gerber_to_pbr.py`).
- Three verified 0-DRC real `.eprj3` benchmark cases (`BREATH_555_MATRIX_V2` 2L, `BREATH_555_V1` 2L, `FK723_ExpBoard` 4L) + `Case 4 (fault_guard)` 5-fault negative controls.
- Industrial white-studio 9-act interactive Three.js showcase (`studio/matrix_studio_v3.html`), dark-gold cinema edition (`studio/matrix_cinema_v2.html`), pure Python DSP 125 BPM video renderer (`tools/render_studio_video.py`), and orphan `media` branch hosting 76.8s 1080p MP4 & covers.
- Dual-version Python 3.11 / 3.12 GitHub Actions CI with automated secret/path hygiene scan (`tools/check_no_secrets.py`).
