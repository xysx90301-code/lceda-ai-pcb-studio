"""Semantic .epcb2 Revision Diff, Snapshot Fingerprinting & BASELINE_DRIFT Anti-Cheat Gate.

Compares two EasyEDA Pro .epcb2 snapshots (base -> head) to catch:
  1. BASELINE_DRIFT_COMPONENT_REMOVED (P0): AI silently deleting components to "fix" DRC/collisions
  2. BASELINE_DRIFT_NET_REMOVED (P0): Active electrical nets silently dropped between revisions
  3. PHYSICS_P0_REGRESSION (P0): New blocking physical/geometry defects introduced in head
  4. Component moves/rotations/layer flips/value changes, pad-net rebindings, and primitive deltas
  5. Auditable Waivers (--waiver waivers.json) with mandatory reason, owner, and expiry validation

Usage:
  python tools/eprj3_diff.py --base revA/PCB1.epcb2 --head revB/PCB1.epcb2 --fail-on-drift
  python tools/eprj3_diff.py --base revA/PCB1.epcb2 --head revB/PCB1.epcb2 --waiver waivers.json --md diff.md
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import math
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from tools.eprj3_audit import sha256_file
from tools.physics_audit import parse_epcb2, run_physics_audit


def compute_structural_fingerprint(board: dict[str, Any]) -> str:
    """Deterministic SHA-256 fingerprint of normalized board topology & placement."""
    canonical = {
        "layer_count": board.get("layer_count"),
        "bounds_mm": board.get("bounds_mm"),
        "components": sorted(
            [
                {
                    "des": c["des"],
                    "val": c.get("val", ""),
                    "device": c.get("device", ""),
                    "layer": c["layer"],
                    "x": round(float(c["x"]), 3),
                    "y": round(float(c["y"]), 3),
                    "angle": round(float(c["angle"]), 1),
                    "pads": sorted((str(p["pin"]), str(p.get("net", ""))) for p in c.get("pads", [])),
                }
                for c in board.get("components", [])
            ],
            key=lambda item: item["des"],
        ),
        "trace_count": len(board.get("traces", [])),
        "via_count": len(board.get("vias", [])),
        "pour_count": len(board.get("pours", [])),
    }
    blob = json.dumps(canonical, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")
    return hashlib.sha256(blob).hexdigest().upper()


def _finding_sig(f: dict[str, Any]) -> tuple[str, str, str, int]:
    return (
        str(f.get("severity", "")),
        str(f.get("code", "")),
        str(f.get("net") or f.get("designator") or ""),
        int(f.get("layer", 0) or 0),
    )


def _evaluate_waivers(
    waivers: list[dict[str, Any]] | None,
    today_iso: str | None = None,
) -> tuple[dict[tuple[str, str], dict[str, Any]], list[dict[str, Any]]]:
    """Validate auditable waivers; reject entries missing metadata or past expiry date."""
    if not waivers:
        return {}, []
    today = dt.date.fromisoformat(today_iso) if today_iso else dt.date.today()
    valid: dict[tuple[str, str], dict[str, Any]] = {}
    rejected: list[dict[str, Any]] = []
    for w in waivers:
        code = str(w.get("code", "")).strip().upper()
        target = str(w.get("target", "")).strip()
        reason = str(w.get("reason", "")).strip()
        owner = str(w.get("owner", "")).strip()
        expires = str(w.get("expires", "")).strip()
        if not (code and target and reason and owner and expires):
            rejected.append({**w, "reject_reason": "missing_required_waiver_fields"})
            continue
        try:
            exp_date = dt.date.fromisoformat(expires)
        except ValueError:
            rejected.append({**w, "reject_reason": "invalid_expires_iso_date"})
            continue
        if exp_date < today:
            rejected.append({**w, "reject_reason": f"expired_on_{expires}"})
            continue
        valid[(code, target)] = {
            "code": code,
            "target": target,
            "reason": reason,
            "owner": owner,
            "expires": expires,
        }
    return valid, rejected


def diff_boards(
    base_board: dict[str, Any],
    head_board: dict[str, Any],
    base_path: Path | None = None,
    head_path: Path | None = None,
    waivers: list[dict[str, Any]] | None = None,
    today_iso: str | None = None,
) -> dict[str, Any]:
    """Compute semantic revision diff, BASELINE_DRIFT guards, and physics delta."""
    valid_waivers, rejected_waivers = _evaluate_waivers(waivers, today_iso=today_iso)
    waivers_applied: list[dict[str, Any]] = []

    base_fp = compute_structural_fingerprint(base_board)
    head_fp = compute_structural_fingerprint(head_board)

    base_comps = {c["des"]: c for c in base_board.get("components", [])}
    head_comps = {c["des"]: c for c in head_board.get("components", [])}

    added_comps = sorted(set(head_comps) - set(base_comps))
    removed_comps = sorted(set(base_comps) - set(head_comps))
    moved_comps: list[dict[str, Any]] = []
    rotated_comps: list[dict[str, Any]] = []
    layer_changed_comps: list[dict[str, Any]] = []
    value_changed_comps: list[dict[str, Any]] = []
    pad_net_changes: list[dict[str, Any]] = []

    for des in sorted(set(base_comps) & set(head_comps)):
        bc, hc = base_comps[des], head_comps[des]
        dist = math.hypot(float(hc["x"]) - float(bc["x"]), float(hc["y"]) - float(bc["y"]))
        if dist > 0.05:
            moved_comps.append({
                "des": des,
                "from_xy": [bc["x"], bc["y"]],
                "to_xy": [hc["x"], hc["y"]],
                "delta_mm": round(dist, 3),
            })
        ang_diff = abs((float(hc["angle"]) - float(bc["angle"]) + 180.0) % 360.0 - 180.0)
        if ang_diff > 0.5:
            rotated_comps.append({"des": des, "from_deg": bc["angle"], "to_deg": hc["angle"]})
        if bc["layer"] != hc["layer"]:
            layer_changed_comps.append({"des": des, "from_layer": bc["layer"], "to_layer": hc["layer"]})
        if (bc.get("val") or "") != (hc.get("val") or "") or (bc.get("device") or "") != (hc.get("device") or ""):
            value_changed_comps.append({
                "des": des,
                "from": {"val": bc.get("val", ""), "device": bc.get("device", "")},
                "to": {"val": hc.get("val", ""), "device": hc.get("device", "")},
            })
        bpads = {str(p["pin"]): str(p.get("net", "")) for p in bc.get("pads", [])}
        hpads = {str(p["pin"]): str(p.get("net", "")) for p in hc.get("pads", [])}
        for pin in sorted(set(bpads) | set(hpads)):
            if bpads.get(pin, "") != hpads.get(pin, ""):
                pad_net_changes.append({
                    "pin": f"{des}.{pin}",
                    "from_net": bpads.get(pin, ""),
                    "to_net": hpads.get(pin, ""),
                })

    def _active_nets(board: dict[str, Any]) -> set[str]:
        nets = {str(p.get("net") or "") for p in board.get("pads", [])}
        nets.update(str(t.get("net") or "") for t in board.get("traces", []))
        nets.discard("")
        return nets

    base_nets = _active_nets(base_board)
    head_nets = _active_nets(head_board)
    added_nets = sorted(head_nets - base_nets)
    removed_nets = sorted(base_nets - head_nets)

    base_phys = run_physics_audit(base_board)
    head_phys = run_physics_audit(head_board)
    base_sigs = {_finding_sig(f) for f in base_phys["findings"]}
    head_sigs = {_finding_sig(f) for f in head_phys["findings"]}
    new_findings = [f for f in head_phys["findings"] if _finding_sig(f) not in base_sigs]
    resolved_findings = [f for f in base_phys["findings"] if _finding_sig(f) not in head_sigs]

    guards: list[dict[str, Any]] = []

    def _check_waiver(code: str, target: str) -> bool:
        hit = valid_waivers.get((code, target)) or valid_waivers.get((code, "*"))
        if hit:
            waivers_applied.append({"code": code, "target": target, "owner": hit["owner"], "reason": hit["reason"], "expires": hit["expires"]})
            return True
        return False

    for des in removed_comps:
        if not _check_waiver("BASELINE_DRIFT_COMPONENT_REMOVED", des):
            guards.append({
                "severity": "P0",
                "code": "BASELINE_DRIFT_COMPONENT_REMOVED",
                "target": des,
                "message": f"Component {des} was removed in head without an auditable waiver (anti-cheat BASELINE_DRIFT block).",
            })

    for net in removed_nets:
        if not _check_waiver("BASELINE_DRIFT_NET_REMOVED", net):
            guards.append({
                "severity": "P0",
                "code": "BASELINE_DRIFT_NET_REMOVED",
                "target": net,
                "message": f"Active net {net} disappeared in head without an auditable waiver (anti-cheat BASELINE_DRIFT block).",
            })

    for f in new_findings:
        if f.get("severity") == "P0":
            tgt = str(f.get("net") or f.get("designator") or f.get("code"))
            if not _check_waiver("PHYSICS_P0_REGRESSION", tgt):
                guards.append({
                    "severity": "P0",
                    "code": "PHYSICS_P0_REGRESSION",
                    "target": tgt,
                    "underlying_code": f.get("code"),
                    "message": f"New P0 physics regression introduced in head: {f.get('code')} — {f.get('message')}",
                })

    has_drift = any(g["code"].startswith("BASELINE_DRIFT_") for g in guards)
    has_p0_regression = any(g["code"] == "PHYSICS_P0_REGRESSION" for g in guards)
    verdict = "FAIL" if guards else "PASS"

    return {
        "verdict": verdict,
        "has_baseline_drift": has_drift,
        "has_p0_regression": has_p0_regression,
        "fingerprints": {
            "base_file_sha256": sha256_file(base_path) if (base_path and base_path.is_file()) else None,
            "head_file_sha256": sha256_file(head_path) if (head_path and head_path.is_file()) else None,
            "base_structural_sha256": base_fp,
            "head_structural_sha256": head_fp,
            "identical_structure": base_fp == head_fp,
        },
        "primitives_delta": {
            "components": {"base": len(base_comps), "head": len(head_comps), "delta": len(head_comps) - len(base_comps)},
            "traces": {"base": len(base_board.get("traces", [])), "head": len(head_board.get("traces", [])), "delta": len(head_board.get("traces", [])) - len(base_board.get("traces", []))},
            "vias": {"base": len(base_board.get("vias", [])), "head": len(head_board.get("vias", [])), "delta": len(head_board.get("vias", [])) - len(base_board.get("vias", []))},
            "pours": {"base": len(base_board.get("pours", [])), "head": len(head_board.get("pours", [])), "delta": len(head_board.get("pours", [])) - len(base_board.get("pours", []))},
        },
        "components_diff": {
            "added": added_comps,
            "removed": removed_comps,
            "moved_count": len(moved_comps),
            "moved": moved_comps[:20],
            "rotated_count": len(rotated_comps),
            "rotated": rotated_comps[:20],
            "layer_changed": layer_changed_comps,
            "value_changed": value_changed_comps,
        },
        "connectivity_diff": {
            "added_nets": added_nets,
            "removed_nets": removed_nets,
            "pad_net_changes_count": len(pad_net_changes),
            "pad_net_changes": pad_net_changes[:20],
        },
        "physics_delta": {
            "base_verdict": base_phys["verdict"],
            "head_verdict": head_phys["verdict"],
            "p0_before": base_phys["summary"]["p0_blocking"],
            "p0_after": head_phys["summary"]["p0_blocking"],
            "p1_before": base_phys["summary"]["p1_warnings"],
            "p1_after": head_phys["summary"]["p1_warnings"],
            "new_findings_count": len(new_findings),
            "resolved_findings_count": len(resolved_findings),
            "new_findings": new_findings[:15],
            "resolved_findings": resolved_findings[:15],
        },
        "waivers_applied": waivers_applied,
        "waivers_rejected": rejected_waivers,
        "guards": guards,
    }


def render_diff_markdown(report: dict[str, Any]) -> str:
    """Render a concise PR-ready Markdown revision diff summary."""
    pd = report["primitives_delta"]
    cd = report["components_diff"]
    nd = report["connectivity_diff"]
    ph = report["physics_delta"]
    fp = report["fingerprints"]
    lines = [
        f"## Semantic `.epcb2` Revision Diff — Verdict: **{report['verdict']}**",
        "",
        f"- Structural Fingerprint: `{fp['base_structural_sha256'][:12]}` → `{fp['head_structural_sha256'][:12]}` (`identical={fp['identical_structure']}`)",
        f"- Physics Delta: P0 `{ph['p0_before']} → {ph['p0_after']}`, P1 `{ph['p1_before']} → {ph['p1_after']}` (new={ph['new_findings_count']}, resolved={ph['resolved_findings_count']})",
        "",
        "| Metric | Base | Head | Delta |",
        "| :--- | ---: | ---: | ---: |",
    ]
    for k in ("components", "traces", "vias", "pours"):
        d = pd[k]
        sign = "+" if d["delta"] > 0 else ""
        lines.append(f"| {k} | {d['base']} | {d['head']} | {sign}{d['delta']} |")
    lines.extend([
        "",
        f"- Components: `+{len(cd['added'])}` added, `-{len(cd['removed'])}` removed, `{cd['moved_count']}` moved, `{cd['rotated_count']}` rotated",
        f"- Nets: `+{len(nd['added_nets'])}` added, `-{len(nd['removed_nets'])}` removed, `{nd['pad_net_changes_count']}` pad-net changes",
    ])
    if report["guards"]:
        lines.append("\n### Blocking Guards (`BASELINE_DRIFT` / Regressions)")
        for g in report["guards"]:
            lines.append(f"- **[{g['severity']}] `{g['code']}`** (`{g['target']}`): {g['message']}")
    if report["waivers_applied"]:
        lines.append("\n### Auditable Waivers Applied")
        for w in report["waivers_applied"]:
            lines.append(f"- `{w['code']}` on `{w['target']}` — owner `{w['owner']}`, expires `{w['expires']}`: {w['reason']}")
    return "\n".join(lines) + "\n"


def main() -> int:
    ap = argparse.ArgumentParser(description="Semantic .epcb2 revision diff & BASELINE_DRIFT anti-cheat gate.")
    ap.add_argument("--base", type=Path, required=True, help="Baseline PCB1.epcb2 path")
    ap.add_argument("--head", type=Path, required=True, help="Candidate/revised PCB1.epcb2 path")
    ap.add_argument("--waiver", type=Path, default=None, help="Optional JSON file containing auditable waivers list")
    ap.add_argument("--json", type=Path, default=None, help="Optional JSON output path")
    ap.add_argument("--md", type=Path, default=None, help="Optional Markdown summary output path")
    ap.add_argument("--fail-on-drift", action="store_true", help="Exit non-zero if unwaived BASELINE_DRIFT is detected")
    ap.add_argument("--fail-on-regression", action="store_true", help="Exit non-zero if unwaived P0 physics regression is detected")
    args = ap.parse_args()

    waivers = None
    if args.waiver:
        raw = json.loads(args.waiver.read_text(encoding="utf-8"))
        waivers = raw if isinstance(raw, list) else raw.get("waivers", [])

    base_board = parse_epcb2(args.base)
    head_board = parse_epcb2(args.head)
    report = diff_boards(base_board, head_board, base_path=args.base, head_path=args.head, waivers=waivers)

    if args.json:
        args.json.parent.mkdir(parents=True, exist_ok=True)
        args.json.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    if args.md:
        args.md.parent.mkdir(parents=True, exist_ok=True)
        args.md.write_text(render_diff_markdown(report), encoding="utf-8")

    print(json.dumps(report, indent=2, ensure_ascii=False))
    if args.fail_on_drift and report["has_baseline_drift"]:
        return 1
    if args.fail_on_regression and report["has_p0_regression"]:
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
