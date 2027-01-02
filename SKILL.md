---
name: lceda-ai-pcb-studio
description: >-
  EasyEDA Pro / JLCEDA Pro (.eprj3 / .epcb2) AI PCB design & sign-off skill:
  Phase 0 HTML-first pre-review, 19-guard "0-DRC dead board" physics/courtyard/BOM-PnP/JLCPCB-DFM
  auditor, semantic revision diff with BASELINE_DRIFT anti-cheat, 5-tool read-only MCP stdio
  server, and 3-second single-file 3D PBR exploded review + LCSC C-code iBOM generator.
---

# LCEDA AI PCB Studio — Root Skill Entrypoint

> **#嘉立创EDA AI生态热身赛** · Full engineering playbook: [`skills/lceda-ai-pcb-studio/SKILL.md`](skills/lceda-ai-pcb-studio/SKILL.md)

## Quick Routing Map (Progressive Loading)

Load only what the current hardware task needs to keep context lean:

| Task | Load / Execute |
| :--- | :--- |
| Full Phase 0 → 4 AI PCB design discipline, anti-pattern blacklist & CLI quirks | [`skills/lceda-ai-pcb-studio/SKILL.md`](skills/lceda-ai-pcb-studio/SKILL.md) |
| Consolidated PCB engineering knowledge & JLCPCB economy bounds | [`skills/lceda-ai-pcb-studio/references/knowledge_base.md`](skills/lceda-ai-pcb-studio/references/knowledge_base.md) |
| Copy-ready 4-stage schematic/PCB/review prompts | [`skills/lceda-ai-pcb-studio/references/prompt_templates.md`](skills/lceda-ai-pcb-studio/references/prompt_templates.md) |
| 3D PBR / ray-traced hardware demo video workflow | [`skills/lceda-ai-pcb-studio/references/video_production_guide.md`](skills/lceda-ai-pcb-studio/references/video_production_guide.md) |
| 3-minute verification walkthrough & judge assertions | [`docs/JUDGES_GUIDE.md`](docs/JUDGES_GUIDE.md) |

## Zero-Build CLI & Read-Only MCP Commands

```bash
# Unified CLI (after `pip install .`) or `python -m tools.cli ...`
lceda-studio verify --case all                                         # 9/9 cases · 19/19 negative controls
lceda-studio audit --case cases/00_pd100w_smartpower_6l --expect-layers 6 --strict
lceda-studio physics --case cases/00_pd100w_smartpower_6l --svg tmp/diag.svg --strict
lceda-studio diff --base revA/PCB1.epcb2 --head revB/PCB1.epcb2 --fail-on-drift --fail-on-regression
lceda-studio 3d --case cases/00_pd100w_smartpower_6l --out tmp/review_3d.html
lceda-studio mcp                                                       # 5 read-only JSON-RPC 2.0 MCP tools
```

## Non-Negotiable Red Lines

1. **Tri-state honesty (`PASS / FAIL / UNMEASURED`)**: Never fake `PASS` when BOM, PnP, Gerber, or checkout-page parameters are absent.
2. **Anti-cheat (`BASELINE_DRIFT`)**: Never "fix" DRC/audit failures by deleting components or dropping nets; verify every revision with `tools/eprj3_diff.py`.
3. **Read-only safety**: Audit, diff, 3D generation, and MCP tools never mutate source `.eprj3` files and never invoke any ordering/checkout APIs.
