<div align="center">

<p><a href="README.md"><b>简体中文</b></a> · <b>English</b></p>

# LCEDA AI PCB Studio

**Zero-build 3-second 3D PBR Exploded PCB Workbench, Interactive iBOM, Native `.epcb2` Physics & Courtyard Auditor, and Cross-Host AI Agent Skill for EasyEDA Pro / JLCEDA Pro (`lceda-pro` CLI)**

<p>
  <b>#嘉立创EDA AI生态热身赛</b> · <b>v2.5.1 (6L Flagship V7 · 19/19 Negative Controls · Read-Only MCP · Unified CLI · PR Action)</b>
</p>

[![CI](https://github.com/xysx90301-code/lceda-ai-pcb-studio/actions/workflows/ci.yml/badge.svg)](https://github.com/xysx90301-code/lceda-ai-pcb-studio/actions/workflows/ci.yml)
[![Automated Suite](https://img.shields.io/badge/Automated%20Suite-9%2F9%20PASS-10b981.svg)](tools/verify_cases.py)
[![Fault Guards](https://img.shields.io/badge/Negative%20Controls-19%2F19%20Caught-0f766e.svg)](cases/04_fault_injection_guard/README.md)
[![MCP stdio](https://img.shields.io/badge/MCP%20stdio-5%20Read--Only%20Tools-7c3aed.svg)](tools/mcp_server.py)
[![6L Flagship V7](https://img.shields.io/badge/6L%20100W%20PD%203.1%20V7-0%20DRC%20%C2%B7%200%20P0%20%C2%B7%200%20P1-ff4f00.svg)](cases/00_pd100w_smartpower_6l/README.md)
[![License: MIT](https://img.shields.io/badge/License-MIT-slate.svg)](LICENSE)

<p>
  <a href="https://xysx90301-code.github.io/lceda-ai-pcb-studio/studio/review_pd100w_6l.html"><b>🌐 Live 6L 3D Exploded Studio</b></a>
  &nbsp;·&nbsp;
  <a href="docs/JUDGES_GUIDE.md"><b>🏆 3-Min Judges Guide</b></a>
  &nbsp;·&nbsp;
  <a href="https://xysx90301-code.github.io/lceda-ai-pcb-studio/studio/"><b>Online Showcase</b></a>
  &nbsp;·&nbsp;
  <a href="ACCEPTANCE.md"><b>Acceptance Matrix (95%)</b></a>
  &nbsp;·&nbsp;
  <a href="CHANGELOG.md"><b>Changelog</b></a>
</p>

<a href="https://xysx90301-code.github.io/lceda-ai-pcb-studio/studio/review_pd100w_6l.html">
  <img src="docs/images/hero_demo.webp" alt="6-Layer 100W USB-C PD 3.1 Auto-Playing Demo: 3D Explode -> 1,014 Traces -> 6-Zone Power Plane -> Strict DRC (0) -> Native 3D" width="92%" />
</a>

</div>

---

## Why Star This Repo?

Whether you design boards daily in **EasyEDA Pro / JLCEDA Pro** or use **Claude Code / OpenAI Codex / Cursor / Antigravity / Trae** for AI-assisted hardware design, this repo ships **three zero-build, production-ready tools**:

1. **3-Second 3D PBR Exploded Viewer + LCSC C-Code Searchable iBOM (`tools/build_3d_studio.py`)**
   - Feed any 2/4/6-layer `.epcb2` + RS-274X Gerber ZIP (+ optional BOM CSV) and get a single-file interactive WebGL HTML workbench: **1016-DPI real copper/solder-mask/silkscreen textures**, 4-inner-plane explosion slider, 4 solder-mask colors, **LCSC `Cxxxx`-searchable soldering checklist iBOM**, JLCPCB economy DFM card, and click-to-fly 3D error beacons.
2. **Native `.epcb2` Auditor, JLCPCB Economy DFM & Semantic Revision Diff (`tools/physics_audit.py` + `tools/eprj3_audit.py` + `tools/eprj3_diff.py`)**
   - Catches hidden **"0-DRC dead board"** defects and silent AI deletions (`BASELINE_DRIFT`) missed by default EDA DRC:
     - Same-side physical body collisions (`COURTYARD_OVERLAP` from embedded Layer-48 footprints)
     - 3-way BOM ↔ PickAndPlace ↔ LCSC C-code reconciliation (`BOM_PNP_MISMATCH`, `C_CODE_SPEC_CONFLICT`, duplicate SMT feeder fees) & Excellon `.DRL`/`G85` JLCPCB economy drill/oversize pre-checks
     - Semantic `.epcb2` revision diff with structural SHA-256 fingerprints, `BASELINE_DRIFT` blocking, and expiry-checked auditable waivers
     - Same-group same-layer check (`SPLIT_GROUP_LAYER`), RT-32 unsplit T-junctions (`UNSPLIT_T_JUNCTION`), net naming hygiene, 2L/4L Via-in-Pad, passive passthroughs, outward acute acid traps, inner reference-plane signal contamination, empty `G36*` copper pours, and differential/Kelvin skew
   - Enforces honest **tri-state verdicts (`PASS / FAIL / UNMEASURED`)** and proves every checker with **19/19 deterministic fault-injection negative controls**.
3. **Cross-Host AI Agent Skill & Zero-Dependency Read-Only MCP stdio Server (`skills/` + `tools/mcp_server.py`)**
   - Install in one command into Claude Code, Codex, Cursor, or Antigravity, or connect directly over JSON-RPC 2.0 stdio (`python tools/mcp_server.py`) to expose **5 strictly read-only EDA tools** with zero extra pip dependencies.

---

## 30-Second Quick Start

### Option A: One-Line AI Agent Skill Install

```bash
npx skills add xysx90301-code/lceda-ai-pcb-studio
```

Or send this sentence to your AI coding agent (Claude Code / Codex / Cursor / Antigravity):

```text
Install the lceda-ai-pcb-studio skill from github.com/xysx90301-code/lceda-ai-pcb-studio, run `python tools/verify_cases.py --case all` to verify 9/9 PASS, then audit my EasyEDA Pro .eprj3 / Gerber project and build its 3D review HTML.
```

### Option B: Run Locally on Your Own Board (Python 3.11+, Zero Node Build)

```bash
git clone https://github.com/xysx90301-code/lceda-ai-pcb-studio.git
cd lceda-ai-pcb-studio
pip install .

# Run all 9 automated verification cases (including 19/19 negative controls & live MCP stdio)
lceda-studio verify --case all

# Generate a 3D PBR + LCSC C-code iBOM workbench, 2D SVG & revision diff for YOUR own board
lceda-studio 3d --epcb2 /path/to/PCB1.epcb2 --gerber /path/to/Gerber.zip --bom /path/to/BOM.csv --out tmp/my_board_3d.html
lceda-studio physics --epcb2 /path/to/PCB1.epcb2 --svg tmp/my_board_diag.svg --strict
lceda-studio diff --base revA/PCB1.epcb2 --head revB/PCB1.epcb2 --fail-on-drift --fail-on-regression
```

### Option C: Drop into GitHub Actions PRs (`action.yml`)

```yaml
- uses: xysx90301-code/lceda-ai-pcb-studio@main
  with:
    case-dir: cases/my_board
    expect-layers: "4"
```

---

## Flagship 6-Layer Reference Board (`Case 0 V7`)

- **Design**: `70.0 × 50.0 mm` 6-layer ENIG **100W USB-C PD 3.1 Buck-Boost Smart Power Supply** (`STM32G431CBU6` + `SC8815` + `INA226` + `TPS54302` + `USBLC6`)
- **Measured Closure**: 95 components, 292 vias, 1,014 traces, **614 native teardrops**, 4 inner planes (`In1 PGND / In2 HS+Kelvin / In3 6-rail PWR / In4 GND`), independent reopen official strict PCB DRC **`681 → 0`**, **`0 P0 / 0 P1`**, `BOM=95/PnP=95` (`0` C-code conflicts), `60/60` clean net names, `3/3` same-layer diff/Kelvin pairs (`0.001–0.004 mm` skew), and `0` RT-32 unsplit T-junctions.
- **Try Live**: [**Interactive 6L 3D Exploded Studio →**](https://xysx90301-code.github.io/lceda-ai-pcb-studio/studio/review_pd100w_6l.html)

---

## License & Contributing

MIT License — PRs, issues, and new board cases are welcome! See [CONTRIBUTING.md](CONTRIBUTING.md).
