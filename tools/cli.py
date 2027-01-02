"""Unified CLI entrypoint (`lceda-studio`) for LCEDA AI PCB Studio.

Usage:
  lceda-studio audit   --case cases/00_pd100w_smartpower_6l --expect-layers 6 --strict
  lceda-studio physics --case cases/00_pd100w_smartpower_6l --svg tmp/diag.svg --strict
  lceda-studio diff    --base A.epcb2 --head B.epcb2 --fail-on-drift --fail-on-regression
  lceda-studio 3d      --case cases/00_pd100w_smartpower_6l --out tmp/review_3d.html
  lceda-studio mcp
  lceda-studio verify  --case all
  lceda-studio serve
  lceda-studio check-secrets
"""
from __future__ import annotations

import importlib
import sys

SUBCOMMANDS: dict[str, tuple[str, str]] = {
    "audit": ("tools.eprj3_audit", "Tri-state .eprj3 / Gerber / BOM / PnP & JLCPCB DFM auditor"),
    "physics": ("tools.physics_audit", "Native .epcb2 geometry, courtyard, same-layer, RT-32 & power auditor"),
    "diff": ("tools.eprj3_diff", "Semantic .epcb2 revision diff, SHA-256 fingerprint & BASELINE_DRIFT gate"),
    "3d": ("tools.build_3d_studio", "Generate single-file WebGL 3D PBR exploded + LCSC C-code iBOM HTML"),
    "pbr": ("tools.gerber_to_pbr", "Rasterize RS-274X Gerber ZIP into 1016-DPI PBR masks"),
    "mcp": ("tools.mcp_server", "Start zero-dependency 5-tool read-only MCP stdio server"),
    "verify": ("tools.verify_cases", "Run all 9 automated verification cases & 19 negative controls"),
    "serve": ("tools.studio_server", "Start local interactive 3D showcase server"),
    "check-secrets": ("tools.check_no_secrets", "Scan repository for secrets & hardcoded local paths"),
}


def _print_help() -> None:
    print("LCEDA AI PCB Studio — Unified CLI (lceda-studio v2.5.1)\n")
    print("Usage: lceda-studio <command> [args...]\n")
    print("Commands:")
    for cmd, (_, desc) in SUBCOMMANDS.items():
        print(f"  {cmd:<14} {desc}")
    print("\nRun `lceda-studio <command> --help` for subcommand options.")


def main(argv: list[str] | None = None) -> int:
    args = list(sys.argv[1:] if argv is None else argv)
    if not args or args[0] in ("-h", "--help", "help"):
        _print_help()
        return 0
    cmd = args[0]
    if cmd not in SUBCOMMANDS:
        print(f"Unknown command: {cmd}\n", file=sys.stderr)
        _print_help()
        return 2
    mod_name = SUBCOMMANDS[cmd][0]
    mod = importlib.import_module(mod_name)
    old_argv = sys.argv
    try:
        sys.argv = [f"lceda-studio {cmd}"] + args[1:]
        rc = mod.main()
        return int(rc) if isinstance(rc, int) else 0
    finally:
        sys.argv = old_argv


if __name__ == "__main__":
    raise SystemExit(main())
