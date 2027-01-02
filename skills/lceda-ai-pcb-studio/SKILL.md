---
name: lceda-ai-pcb-studio
description: >-
  End-to-end AI PCB design, Phase 0 HTML-first pre-review, anti-pattern
  guardrails, JLCEDA Pro CLI (lceda-pro) verification, RS-274X Gerber 1016-DPI
  PBR 3D visualization, and tri-state (PASS/FAIL/UNMEASURED) sign-off skill.
  Use whenever designing, reviewing, auditing, pouring, or presenting any
  EasyEDA Pro / JLCEDA Pro (.eprj3) hardware project.
---

# LCEDA AI PCB Studio — Engineering Playbook & Agent Skill

> Competition Topic: **#嘉立创EDA AI生态热身赛**  
> Compatible Agent Hosts: Google Antigravity · OpenAI Codex · Claude Code · Trae · WorkBuddy · Any `SKILL.md` Agent

Apply this playbook on every schematic-to-PCB design, audit, or revision driven through `lceda-pro` CLI and `.eprj3` project files.

## 0. Execution Discipline & Anti-Hallucination Gates

1. **Strict Phase 0 → 1 → 2 → 3 → 4 Gatekeeping (Pause with Measured Evidence):**
   - **Phase 0 (Datasheet Verification + HTML-First Pre-Review — Do NOT touch EDA yet):**
     - Read official IC datasheets first (cite document/revision/page; translate vague words such as "close" into measurable numbers like `≤ 2.0 mm`; mark `blocked` if absent — never fabricate).
     - Numerically verify MCU pinmux/AF conflicts, core-board/module pinouts (`0/N` mismatches, checking `0°` vs `180°` orientation and odd/even rows), exact LCSC C-codes, and ribbon cable polarity (straight vs reversed).
     - Generate an interactive single-file **HTML pre-review page** containing schematic connections, pinout table, board outline, mechanical keepouts, connector orientations, and power/signal routing strategy. Confirm before running CLI mutations.
   - **Phase 1 (Schematic First + Placement Only — Zero Routing):**
     - Draw A4 modular schematics (`Drawing-Symbol_A4`, title-block clearance, dashed module boxes, 100% orthogonal wiring, red thick positive rails, zero pin-hugging ports/grounds, concise visible attributes) and pass schematic review (`0 P0 / 0 P1`).
     - Place PCB parts in strict order: rounded outline (`R2–R3 mm`) & corner M3 mounting holes → edge connectors (ports facing outward) → DC-DC/LDO (per datasheet) → crystals & diff pairs → MCU/core → passives.
     - Compare 4 orientations (`0°/90°/180°/270°`) to minimize ratsnest crossings before trace length. Keep shared local nets face-to-face; maintain `≥ 0.50 mm` edge-to-edge clearance between opposing `PWR` and `GND` pads.
   - **Phase 2 (Stackup, Return Paths & Keepouts):**
     - **4-layer default:** `L1 (Top)` signal + GND pour, `In1` unbroken solid GND plane (**0 signal traces**), `In2` solid power plane (**0 signal traces**), `L4 (Bottom)` signal + GND pour.
     - Plan layer-transition return GND vias (`≤ 1.0 mm` from signal via), `AGND`/`PGND`/`GND` single-point joins, and mechanical/antenna keepouts.
   - **Phase 3 (Channelized Routing + Layout Co-Optimization):**
     - Route sensitive/high-speed pairs first, then parallel buses, then power rails, letting GND pours + stitching vias handle ground.
     - **Never lock placement and force ugly detours:** if a trace exceeds `> 2×` Manhattan distance, `> 4` bends, or lacks via clearance, nudge/rotate non-mechanical components first.
   - **Phase 4 (Cleanup → Teardrops → Rebuild Solid Pours → Silkscreen → Dual Sign-Off):**
     - Delete dangling stubs, redundant parallel traces, and `< 0.5 mm` fragments **before** adding teardrops.
     - Rebuild all solid copper pours (`preserveSilos: false`, thermal reliefs on TH/small GND pads, `0.3–0.5 mm` edge setback) and verify `G36*` solid fills exist in exported Gerbers.
     - Keep every passive/IC/test-point `Designator` (`R1`, `C1`, `U1`, `LED1`, `TP1`) visible, readable (`≥ 0.8–1.0 mm` height, `≥ 0.15 mm` stroke), unified (`0°`/`90°`), and off pads/vias.
2. **DRC 2-Strike Circuit Breaker:**
   - Cluster congested zones (`≥ 3` DRC errors → rip-up-and-reroute the zone instead of blind single-trace nudging).
   - If violation count fails to decrease for **2 consecutive iterations**, stop, roll back to snapshot, and report root cause.
3. **Safe-Mutation & Save-Reopen-Readback Trust Chain:**
   - Never mutate the pristine master `.eprj3` directly: copy to a working snapshot first.
   - `save() === true` alone does NOT guarantee disk persistence. Always run **save → close → independent reopen → readback strict DRC** and record SHA-256 checksums of final manufacturing artifacts.
   - In schematics, pins connect to wires strictly by coordinate overlap — moving any pinned part even `1` grid unit disconnects nets unless reattached atomically and checked with `netlist diff = 0`.
4. **Tri-State Verification Verdict (`PASS / FAIL / UNMEASURED`) & Anti-Cheat (`BASELINE_DRIFT`):**
   - Never emit `PASS` when external BOM/CPL/Gerber/real CLI checks were skipped or missing — explicitly report `UNMEASURED` with scope and limitations.
   - Never "fix" DRC or audit failures by silently deleting components, nets, or switching variants (`BASELINE_DRIFT` forbidden).
5. **Read-Only Blind Review Gates ("2 Mandatory + 2 On-Demand"):**
   - Run an independent read-only adversarial review (pre-writing its termination criterion to prevent loops) at **2 mandatory gates**: (1) after schematic, before PCB import; (2) after routing & copper pour, before Gerber export.
   - Trigger **2 on-demand gates** for multi-IC sourcing comparisons or post-placement on complex boards (`≥ 25` parts, double-sided SMD, external crystal/antenna, or switching power loops).

## 1. Zero-Tolerance AI PCB Anti-Pattern Blacklist ("0 DRC ≠ Production-Ready")

Reject and rework any of the following defects even if official DRC reports 0 errors:

1. **90° corners, acute acid traps (`< 90°`), non-45° angles, or long `> 3.0 mm` 45° diagonals** (including `5V` power rails); check outward ray pairs at pads, vias, and branches.
2. **`< 0.5 mm` staircase fragments or `< 2.0 mm` jitter bends** from grid routers.
3. **Component passthrough (`≤ 0.35 mm` center clearance)** between 0402/0603/0805 passive pads on the same layer.
4. **Via-in-Pad on 2/4-layer boards** (solder wicking / tombstoning risk; only 6-layer+ JLCPCB free resin-plugged vias exempt). Always dog-bone fanout `≥ 0.20 mm` first.
5. **Perpendicular T-exits from SMD pad long edges** or side-bridging adjacent fine-pitch same-net pins across solder-mask dams.
6. **Wrong electrical flow order:** Decoupling must follow `Via → Cap → Pin` (smallest cap closest to IC pin); ESD/TVS must sit inline `Connector → TVS → MCU` with zero branch stub.
7. **Dangling stubs, T-junctions mid-trace, or redundant parallel paths** left in copper.
8. **Redundant GND traces drawn over poured GND**, or traces slicing copper pours into narrow necks/islands.
9. **Insufficient `PWR ↔ GND` clearance:** Enforce `≥ 0.30 mm` (`≤ 15 V`) or `≥ 0.50 mm` (`> 15 V`) instead of relying on global `0.15 mm` minimum.
10. **Unrebuilt empty copper outlines** (missing `G36*` solid fills in Gerber) or unreadable/pad-overlapping silkscreen.
11. **Mechanical body / courtyard collisions (`COURTYARD_OVERLAP`)**: Checking only pad-to-pad clearance misses physical body crashes (e.g., an SMB TVS crashing into an EC11 rotary encoder metal housing). Always audit full `(Layer 48 physical body ∪ Layer 3 silkscreen ∪ pads)` courtyards with `≥ 0.60 mm` same-layer air gap, align passive rows cleanly on uniform `0°` orientation, and verify zero text-on-pad / text-on-body silkscreen overlap via zoomed-in PNG inspection.
12. **Same-group split-layer routing (`SPLIT_GROUP_LAYER`) & RT-32 unsplit T-junctions (`UNSPLIT_T_JUNCTION`)**: Differential pairs, 4-wire Kelvin sense pairs, and matched bus groups must traverse identical copper layer sets (or transition synchronously with `≤ 0.5 mm` via stagger); never land a branch trace endpoint mid-segment on an unsplit trunk.
13. **BOM ↔ PickAndPlace ↔ LCSC C-code inconsistency (`BOM_PNP_MISMATCH` / `C_CODE_SPEC_CONFLICT`)**: Reconcile designators 3-way across BOM, PickAndPlace, and Gerber (`0` missing placed parts, `0` same-C-code conflicting footprint/MPN, consolidate duplicate same-value C-codes to avoid `¥20/part` JLCPCB SMT extended feeder fees).
14. **Net naming & actual branch current discipline**: Use uppercase ASCII net names (`0` `$` or `NET#` placeholders, segmented suffixes across series/ESD parts); never substitute fuse ratings or protocol nominals for actual branch RMS heating / peak voltage-drop / worst-case parallel via sharing.

## 2. Standardized Trace Widths, Vias & JLCPCB Economy Bounds

| Item | Recommended Standard | JLCPCB Economy Safe Guardrail |
| :--- | :--- | :--- |
| Board Size | `≤ 100 × 100 mm`, `R2–R3 mm` rounded corners | Economy prototyping tier |
| Default Via | `0.30 / 0.60 mm` (`12 / 24 mil`, `0.5 A`/via) | `≥ 0.3 mm` drill on 2L avoids surcharge |
| Signal Trace | `8–10 mil` (`0.20–0.254 mm`) | `≥ 5 mil` (2L) / `≥ 4 mil` (4L) |
| `3V3` Rail / Stub | `20 mil` (`0.508 mm`) | Low impedance, crisp fanout |
| `5V` Rail (`≥ 1 A`) | `≥ 30–32 mil` (`0.762–0.81 mm`) | 45° corners only, no 90° |
| High Current (`≥ 2–3 A`) | `≥ 50 mil` (`1.27 mm`) or solid copper pour | Via arrays `⌈I / 0.5 A⌉` |
| Silkscreen | Height `≥ 0.8–1.0 mm`, stroke `≥ 0.15 mm` | Zero pad/via overlap, `0°/90°` unified |

## 3. JLCEDA Pro (`lceda-pro` v4.1.128+) CLI Discipline

- Always inspect live APIs via `lceda-pro doc api` before scripting.
- `open --path` accepts `.eprj3` (not `.epro2`). After `open --headless`, poll `getReadyState()` externally (`10–40 s`), then call `eda.dmt_EditorControl.openDocument(pcbUuid)` before pouring or running DRC.
- Internal PCB units are `mil` (`1 mil = 0.0254 mm`) even where rule metadata displays `"mm"`.
- `.epcb2` is an append-only ticket log containing tombstones; verify live counts via Live API or exported Gerber `.DRL`.
- Always clean up headless sessions with `lceda-pro session close --session <id> --destroy` (never touch `origin: "user"` sessions, and never invoke ordering/checkout APIs without explicit confirmation).

## 4. Bundled Automated Tools & References

Run the included verification and 3D visualization tools directly from repository root:

```bash
# Audit any board case directory (2L/4L/6L .eprj3 + Gerber ZIP + BOM/PnP + JLCPCB DFM/cost) with tri-state output
python tools/eprj3_audit.py --case cases/00_pd100w_smartpower_6l --expect-layers 6 --strict

# Run native .epcb2 physical, IPC-2221 trace screening & mechanical courtyard collision audit (+ 2D SVG map)
python tools/physics_audit.py --case cases/00_pd100w_smartpower_6l --svg tmp/diag.svg --strict

# Compare two .epcb2 revisions with structural SHA-256 fingerprint, BASELINE_DRIFT anti-cheat & auditable waivers
python tools/eprj3_diff.py --base revA/PCB1.epcb2 --head revB/PCB1.epcb2 --fail-on-drift --fail-on-regression

# Generate single-file interactive WebGL 3D PBR + 4-inner-plane explosion + LCSC C-code iBOM + JLCPCB DFM Studio HTML
python tools/build_3d_studio.py --case cases/00_pd100w_smartpower_6l --out tmp/review_3d.html

# Start zero-dependency read-only JSON-RPC 2.0 MCP stdio server (5 tools)
python tools/mcp_server.py

# Execute all 9 regression, 19-fault negative-control & live MCP stdio test cases
python tools/verify_cases.py --case all

# Launch interactive local 3D PBR Studio hub
python tools/studio_server.py
```

Additional references in `references/`:
- `references/knowledge_base.md` — Full 5-step methodology, 10 anti-patterns, JLCPCB economy bounds, and CLI quirks.
- `references/prompt_templates.md` — Copy-ready 4-stage prompts (Phase 0 HTML → Schematic → PCB Phase 1–4 → Audit/Fix).
- `references/video_production_guide.md` — Official `pcb_RayTracerEngine` + Three.js PBR deterministic demo video workflow.


The legacy JSON key `power_rails_ipc2152` contains an IPC-2221 trace estimate. Check `path_status` separately. A pour outline is a design envelope. Parallel via sums assume equal sharing. Verify copper necks and temperature rise before making a current rating claim.
