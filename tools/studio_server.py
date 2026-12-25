"""Zero-config local HTTP server for LCEDA AI PCB Studio interactive 3D & Phase 0 previews.

Usage:
  python tools/studio_server.py
  python tools/studio_server.py --port 8765 --no-browser
"""
from __future__ import annotations

import argparse
import functools
import http.server
import socketserver
import webbrowser
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class QuietHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, format: str, *args) -> None:
        pass


def main() -> int:
    ap = argparse.ArgumentParser(description="Serve interactive 3D PBR Studios & Phase 0 HTML previews.")
    ap.add_argument("--port", type=int, default=8765, help="Local port (default: 8765, 0 = auto)")
    ap.add_argument("--no-browser", action="store_true", help="Do not auto-open the system browser")
    args = ap.parse_args()

    handler = functools.partial(QuietHandler, directory=str(ROOT))
    with socketserver.ThreadingTCPServer(("127.0.0.1", args.port), handler) as httpd:
        port = httpd.server_address[1]
        base = f"http://127.0.0.1:{port}"
        print(f"LCEDA AI PCB Studio server running at: {base}/studio/")
        print(f"  - Studio Hub (All Previews) : {base}/studio/")
        print(f"  - Studio V3 (White PBR 3D)  : {base}/studio/matrix_studio_v3.html")
        print(f"  - Cinema V2 (Dark Gold 3D)  : {base}/studio/matrix_cinema_v2.html")
        print(f"  - Case 1 Schematic Review   : {base}/cases/01_breath555_matrix_v2/outputs/BREATH_555_Matrix_V2_Schematic_Review.html")
        print(f"  - Case 3 FK723 4L Preview   : {base}/cases/03_fk723_radar_4layer/docs/V2_preview.html")
        print("Press Ctrl+C to stop.")
        if not args.no_browser:
            webbrowser.open(f"{base}/studio/")
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\nServer stopped.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
