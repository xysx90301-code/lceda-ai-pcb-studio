"""Zero-Dependency Read-Only MCP stdio Server for LCEDA AI PCB Studio.

Implements standard JSON-RPC 2.0 over stdio (supporting both newline-delimited MCP
stdio framing and Content-Length framing) using Python stdlib only — zero extra
pip dependencies, strictly read-only on source .eprj3 projects, and never calls
any ordering/checkout APIs.

Exposed Read-Only Tools (5):
  1. audit_board_case          : Full tri-state .eprj3 / Gerber / BOM / PnP + JLCPCB DFM audit
  2. audit_epcb2_physics       : Native .epcb2 geometry, courtyard, same-layer, RT-32 & power audit
  3. check_jlcpcb_dfm_cost     : Dedicated JLCPCB economy & free-prototyping DFM/cost pre-check
  4. diff_epcb2_revisions      : Semantic .epcb2 diff + BASELINE_DRIFT anti-cheat & auditable waivers
  5. generate_3d_review_studio : Generate single-file interactive 3D PBR + iBOM HTML at target path

Usage:
  python tools/mcp_server.py
"""
from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from tools.build_3d_studio import build_3d_studio_html
from tools.eprj3_audit import audit_bom_pnp_consistency, audit_case_dir, audit_gerber_zip, audit_jlcpcb_dfm_cost
from tools.eprj3_diff import diff_boards
from tools.physics_audit import parse_epcb2, run_physics_audit

SERVER_INFO = {
    "name": "lceda-ai-pcb-studio",
    "version": "2.5.0",
}
PROTOCOL_VERSION = "2024-11-05"

TOOL_SPECS: list[dict[str, Any]] = [
    {
        "name": "audit_board_case",
        "description": "Run strict tri-state (PASS/FAIL/UNMEASURED) .eprj3, RS-274X Gerber, BOM/PnP C-code reconciliation, and JLCPCB economy DFM/cost pre-check on a board case directory.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "case_dir": {"type": "string", "description": "Path to board case directory (relative to repo root or absolute)."},
                "expect_layers": {"type": "integer", "enum": [2, 4, 6], "description": "Optional expected copper layer count (2, 4, or 6)."},
            },
            "required": ["case_dir"],
        },
    },
    {
        "name": "audit_epcb2_physics",
        "description": "Run native .epcb2 physical, courtyard collision, same-group same-layer, RT-32 unsplit-T, net-naming, differential/Kelvin skew, and IPC-2221 trace audit.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "epcb2_path": {"type": "string", "description": "Path to PCB1.epcb2 file."},
                "power_budgets_a": {
                    "type": "object",
                    "description": "Optional net-name to required current (A) mapping, e.g. {\"VBUS\": 1.0}.",
                    "additionalProperties": {"type": "number"},
                },
            },
            "required": ["epcb2_path"],
        },
    },
    {
        "name": "check_jlcpcb_dfm_cost",
        "description": "Run transparent JLCPCB economy & free-prototyping DFM pre-check (board dims, Excellon min drill, G85 slots, SMT feeder consolidation) separating locally verified metrics from UNMEASURED checkout items.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "gerber_zip": {"type": "string", "description": "Path to RS-274X Gerber ZIP archive."},
                "bom_csv": {"type": "string", "description": "Optional BOM CSV path for LCSC C-code & feeder count."},
                "pnp_csv": {"type": "string", "description": "Optional PickAndPlace CSV path for reconciliation."},
                "expect_layers": {"type": "integer", "enum": [2, 4, 6]},
            },
            "required": ["gerber_zip"],
        },
    },
    {
        "name": "diff_epcb2_revisions",
        "description": "Compute semantic .epcb2 revision diff with SHA-256 structural fingerprints, BASELINE_DRIFT anti-cheat blocking, physics delta, and auditable waiver verification.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "base_epcb2": {"type": "string", "description": "Baseline PCB1.epcb2 path."},
                "head_epcb2": {"type": "string", "description": "Revised/candidate PCB1.epcb2 path."},
                "waivers": {
                    "type": "array",
                    "description": "Optional list of auditable waivers ({code, target, reason, owner, expires}).",
                    "items": {"type": "object"},
                },
            },
            "required": ["base_epcb2", "head_epcb2"],
        },
    },
    {
        "name": "generate_3d_review_studio",
        "description": "Generate a standalone interactive WebGL 3D PBR exploded review workbench + LCSC C-code searchable iBOM HTML from any .epcb2 + Gerber ZIP (read-only on source files).",
        "inputSchema": {
            "type": "object",
            "properties": {
                "epcb2_path": {"type": "string", "description": "Path to source PCB1.epcb2."},
                "gerber_zip": {"type": "string", "description": "Path to RS-274X Gerber ZIP."},
                "out_html": {"type": "string", "description": "Output HTML file path."},
                "bom_csv": {"type": "string", "description": "Optional BOM CSV path to populate LCSC C-codes in iBOM."},
                "title": {"type": "string", "description": "Display title for the 3D studio header."},
                "px_per_mm": {"type": "number", "description": "Raster resolution in px/mm (default 16.0)."},
            },
            "required": ["epcb2_path", "gerber_zip", "out_html"],
        },
    },
]


def _resolve_path(raw: str) -> Path:
    p = Path(raw)
    return p if p.is_absolute() else (ROOT / p).resolve()


def dispatch_tool(name: str, arguments: dict[str, Any]) -> dict[str, Any]:
    if name == "audit_board_case":
        case_dir = _resolve_path(str(arguments["case_dir"]))
        expect_layers = arguments.get("expect_layers")
        return audit_case_dir(case_dir, expect_layers=expect_layers)

    if name == "audit_epcb2_physics":
        epcb2 = _resolve_path(str(arguments["epcb2_path"]))
        budgets = arguments.get("power_budgets_a")
        board = parse_epcb2(epcb2)
        return run_physics_audit(board, power_budgets_a=budgets)

    if name == "check_jlcpcb_dfm_cost":
        gerber_zip = _resolve_path(str(arguments["gerber_zip"]))
        bom = _resolve_path(str(arguments["bom_csv"])) if arguments.get("bom_csv") else None
        pnp = _resolve_path(str(arguments["pnp_csv"])) if arguments.get("pnp_csv") else None
        gerber_res = audit_gerber_zip(gerber_zip, expect_layers=arguments.get("expect_layers"))
        recon_res = audit_bom_pnp_consistency(bom, pnp) if (bom and pnp) else None
        return audit_jlcpcb_dfm_cost(gerber_res, recon_res=recon_res, bom_path=bom)

    if name == "diff_epcb2_revisions":
        base_p = _resolve_path(str(arguments["base_epcb2"]))
        head_p = _resolve_path(str(arguments["head_epcb2"]))
        waivers = arguments.get("waivers")
        return diff_boards(
            parse_epcb2(base_p),
            parse_epcb2(head_p),
            base_path=base_p,
            head_path=head_p,
            waivers=waivers,
        )

    if name == "generate_3d_review_studio":
        epcb2 = _resolve_path(str(arguments["epcb2_path"]))
        gerber_zip = _resolve_path(str(arguments["gerber_zip"]))
        out_html = _resolve_path(str(arguments["out_html"]))
        bom = _resolve_path(str(arguments["bom_csv"])) if arguments.get("bom_csv") else None
        title = str(arguments.get("title") or epcb2.stem)
        px_per_mm = float(arguments.get("px_per_mm", 16.0))
        return build_3d_studio_html(epcb2, gerber_zip, out_html, title=title, px_per_mm=px_per_mm, bom_path=bom)

    raise KeyError(f"Unknown tool: {name}")


def handle_request(req: dict[str, Any]) -> dict[str, Any] | None:
    req_id = req.get("id")
    method = str(req.get("method", ""))
    params = req.get("params") or {}

    # Notifications (no id) do not receive responses
    if req_id is None and method.startswith("notifications/"):
        return None

    try:
        if method == "initialize":
            client_proto = str(params.get("protocolVersion") or PROTOCOL_VERSION)
            result = {
                "protocolVersion": client_proto,
                "capabilities": {"tools": {"listChanged": False}},
                "serverInfo": SERVER_INFO,
            }
        elif method == "ping":
            result = {}
        elif method == "tools/list":
            result = {"tools": TOOL_SPECS}
        elif method == "tools/call":
            tname = str(params.get("name", ""))
            targs = params.get("arguments") or {}
            if not isinstance(targs, dict):
                raise ValueError("Tool arguments must be a JSON object.")
            payload = dispatch_tool(tname, targs)
            result = {
                "content": [{"type": "text", "text": json.dumps(payload, ensure_ascii=False)}],
                "structuredContent": payload,
                "isError": False,
            }
        else:
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "error": {"code": -32601, "message": f"Method not found: {method}"},
            }
        return {"jsonrpc": "2.0", "id": req_id, "result": result}
    except KeyError as exc:
        return {"jsonrpc": "2.0", "id": req_id, "error": {"code": -32602, "message": str(exc)}}
    except Exception as exc:
        if method == "tools/call":
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {
                    "content": [{"type": "text", "text": json.dumps({"error": str(exc)}, ensure_ascii=False)}],
                    "isError": True,
                },
            }
        return {"jsonrpc": "2.0", "id": req_id, "error": {"code": -32603, "message": str(exc)}}


def _read_message(stream: Any) -> tuple[dict[str, Any] | None, str]:
    """Read either a Content-Length framed message or a newline-delimited JSON-RPC line."""
    while True:
        line = stream.readline()
        if not line:
            return None, "jsonl"
        text = line.decode("utf-8", errors="replace").strip() if isinstance(line, bytes) else line.strip()
        if not text:
            continue
        if text.lower().startswith("content-length:"):
            length = int(text.split(":", 1)[1].strip())
            while True:
                hdr = stream.readline()
                if not hdr:
                    return None, "cl"
                h_txt = hdr.decode("utf-8", errors="replace").strip() if isinstance(hdr, bytes) else hdr.strip()
                if not h_txt:
                    break
            body = stream.read(length)
            raw = body.decode("utf-8", errors="replace") if isinstance(body, bytes) else body
            return json.loads(raw), "cl"
        return json.loads(text), "jsonl"


def _write_message(stream: Any, msg: dict[str, Any], mode: str) -> None:
    encoded = json.dumps(msg, ensure_ascii=False).encode("utf-8")
    if mode == "cl":
        header = f"Content-Length: {len(encoded)}\r\n\r\n".encode("ascii")
        stream.write(header + encoded)
    else:
        stream.write(encoded + b"\n")
    stream.flush()


def main() -> int:
    stdin = sys.stdin.buffer
    stdout = sys.stdout.buffer
    while True:
        try:
            req, mode = _read_message(stdin)
        except Exception as exc:
            _write_message(stdout, {"jsonrpc": "2.0", "id": None, "error": {"code": -32700, "message": str(exc)}}, "jsonl")
            continue
        if req is None:
            break
        resp = handle_request(req)
        if resp is not None:
            _write_message(stdout, resp, mode)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
