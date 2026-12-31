<div align="center">

<p><a href="README.md"><b>简体中文</b></a> · <b>English</b></p>

# LCEDA AI PCB Studio

**Zero-build 3-second 3D PBR Exploded PCB Workbench, Interactive iBOM, Native `.epcb2` Physics & Courtyard Auditor, and Cross-Host AI Agent Skill for EasyEDA Pro / JLCEDA Pro (`lceda-pro` CLI)**

<p>
  <b>#嘉立创EDA AI生态热身赛</b> · <b>v2.4.0 (6L Flagship V7 · 15/15 Negative Controls)</b>
</p>

[![CI](https://github.com/xysx90301-code/lceda-ai-pcb-studio/actions/workflows/ci.yml/badge.svg)](https://github.com/xysx90301-code/lceda-ai-pcb-studio/actions/workflows/ci.yml)
[![Automated Suite](https://img.shields.io/badge/Automated%20Suite-7%2F7%20PASS-10b981.svg)](tools/verify_cases.py)
[![Fault Guards](https://img.shields.io/badge/Negative%20Controls-15%2F15%20Caught-0f766e.svg)](cases/04_fault_injection_guard/README.md)
[![6L Flagship V7](https://img.shields.io/badge/6L%20100W%20PD%203.1%20V7-0%20DRC%20%C2%B7%200%20P0%20%C2%B7%200%20P1-ff4f00.svg)](cases/00_pd100w_smartpower_6l/README.md)
[![License: MIT](https://img.shields.io/badge/License-MIT-slate.svg)](LICENSE)

<p>
  <a href="https://xysx90301-code.github.io/lceda-ai-pcb-studio/studio/review_pd100w_6l.html"><b>Live 6L 3D Exploded Studio</b></a>
  &nbsp;·&nbsp;
  <a href="https://xysx90301-code.github.io/lceda-ai-pcb-studio/studio/"><b>Online Showcase</b></a>
  &nbsp;·&nbsp;
  <a href="ACCEPTANCE.md"><b>Acceptance Matrix (95%)</b></a>
  &nbsp;·&nbsp;
  <a href="CHANGELOG.md"><b>Changelog</b></a>
</p>

<img src="docs/images/pd100w_6l_v7_3d_explode.png" alt="6-Layer 100W USB-C PD 3.1 3D Exploded PCB Studio" width="90%" />

</div>

---

## Why Star This Repo?

Whether you design boards daily in **EasyEDA Pro / JLCEDA Pro** or use **Claude Code / OpenAI Codex / Cursor / Antigravity / Trae** for AI-assisted hardware design, this repo ships **three zero-build, production-ready tools**:

1. **3-Second 3D PBR Exploded Viewer + Interactive iBOM (`tools/build_3d_studio.py`)**
   - Feed any 2/4/6-layer `.epcb2` + RS-274X Gerber ZIP and get a single-file interactive WebGL HTML workbench: **1016-DPI real copper/solder-mask/silkscreen textures**, 4-inner-plane explosion slider, 4 solder-mask colors, interactive soldering checklist iBOM, and click-to-fly 3D error beacons.
2. **Native `.epcb2` & Fabrication Auditor (`tools/physics_audit.py` + `tools/eprj3_audit.py`)**
   - Catches hidden **"0-DRC dead board"** defects that default EDA DRC misses:
     - Same-side physical body collisions (`COURTYARD_OVERLAP` from embedded Layer-48 footprints)
     - 3-way BOM ↔ PickAndPlace ↔ LCSC C-code reconciliation (`BOM_PNP_MISMATCH`, `C_CODE_SPEC_CONFLICT`, duplicate SMT feeder fees)
     - Same-group same-layer check (`SPLIT_GROUP_LAYER`), RT-32 unsplit T-junctions (`UNSPLIT_T_JUNCTION`), net naming hygiene
     - 2L/4L Via-in-Pad, passive component passthroughs, outward acute acid traps, inner reference-plane signal contamination, empty `G36*` copper pours, and differential/Kelvin length skew
   - Enforces honest **tri-state verdicts (`PASS / FAIL / UNMEASURED`)** and proves every checker with **15/15 deterministic fault-injection negative controls**.
3. **Cross-Host AI Agent Skill (`skills/lceda-ai-pcb-studio/SKILL.md`)**
   - Install in one command into Claude Code, Codex, Cursor, or Antigravity to enforce Phase 0 datasheet & LCSC C-code verification, 2-mandatory+2-on-demand read-only blind reviews, `BASELINE_DRIFT` anti-cheat, and save-close-reopen DRC readback.

---

## 30-Second Quick Start

### Option A: One-Line AI Agent Skill Install

```bash
npx skills add xysx90301-code/lceda-ai-pcb-studio
```

Or send this sentence to your AI coding agent (Claude Code / Codex / Cursor / Antigravity):

```text
Install the lceda-ai-pcb-studio skill from github.com/xysx90301-code/lceda-ai-pcb-studio, run `python tools/verify_cases.py --case all` to verify 7/7 PASS, then audit my EasyEDA Pro .eprj3 / Gerber project and build its 3D review HTML.
```

### Option B: Run Locally on Your Own Board (Python 3.11+, Zero Node Build)

```bash
git clone https://github.com/xysx90301-code/lceda-ai-pcb-studio.git
cd lceda-ai-pcb-studio
pip install -r requirements.txt

# Run all 7 automated verification cases (including 15/15 negative controls)
python tools/verify_cases.py --case all

# Generate a 3D PBR + iBOM review workbench & 2D diagnostic SVG for YOUR own board
python tools/build_3d_studio.py --epcb2 /path/to/PCB1.epcb2 --gerber /path/to/Gerber.zip --out tmp/my_board_3d.html
python tools/physics_audit.py --epcb2 /path/to/PCB1.epcb2 --svg tmp/my_board_diag.svg --strict
```

---

## Flagship 6-Layer Reference Board (`Case 0 V7`)

- **Design**: `70.0 × 50.0 mm` 6-layer ENIG **100W USB-C PD 3.1 Buck-Boost Smart Power Supply** (`STM32G431CBU6` + `SC8815` + `INA226` + `TPS54302` + `USBLC6`)
- **Measured Closure**: 95 components, 292 vias, 1,014 traces, **614 native teardrops**, 4 inner planes (`In1 PGND / In2 HS+Kelvin / In3 6-rail PWR / In4 GND`), independent reopen official strict PCB DRC **`681 → 0`**, **`0 P0 / 0 P1`**, `BOM=95/PnP=95` (`0` C-code conflicts), `60/60` clean net names, `3/3` same-layer diff/Kelvin pairs (`0.001–0.004 mm` skew), and `0` RT-32 unsplit T-junctions.
- **Try Live**: [**Interactive 6L 3D Exploded Studio →**](https://xysx90301-code.github.io/lceda-ai-pcb-studio/studio/review_pd100w_6l.html)

---

## License & Contributing

MIT License — PRs, issues, and new board cases are welcome! See [CONTRIBUTING.md](CONTRIBUTING.md).
