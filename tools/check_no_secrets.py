"""Repository privacy, secret, and hardcoded-local-path hygiene scanner.

Scans text files in the repository to prevent accidental leaks of API keys,
tokens, private keys, personal emails, or machine-specific absolute paths.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

TEXT_EXTS = {
    ".py", ".md", ".txt", ".json", ".yml", ".yaml", ".html", ".css", ".js",
    ".mjs", ".cjs", ".sh", ".bat", ".ps1", ".toml", ".cfg", ".ini", ".csv",
}

SKIP_DIRS = {".git", "node_modules", "__pycache__", ".venv", "venv", "tmp", ".tmp", "out_render"}

PATTERNS = [
    ("GITHUB_TOKEN", re.compile(r"\b(ghp_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,})\b")),
    ("OPENAI_OR_API_KEY", re.compile(r"\bsk-[A-Za-z0-9]{24,}\b")),
    ("GOOGLE_API_KEY", re.compile(r"\bAIza[0-9A-Za-z_-]{35}\b")),
    ("AWS_KEY", re.compile(r"\bAKIA[0-9A-Z]{16}\b")),
    ("PRIVATE_KEY", re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----")),
    ("WIN_USER_PATH", re.compile(r"[A-Za-z]:\\Users\\Administrator", re.IGNORECASE)),
    ("LOCAL_BRAIN_PATH", re.compile(r"\.gemini[/\\]antigravity[/\\]brain", re.IGNORECASE)),
    ("LOCAL_DOWNLOADS_PATH", re.compile(r"[A-Za-z]:[/\\]Downloads[/\\]", re.IGNORECASE)),
    ("PERSONAL_QQ_EMAIL", re.compile(r"\b\d{6,}@qq\.com\b", re.IGNORECASE)),
]


def scan_repo(root: Path = ROOT) -> list[tuple[str, int, str, str]]:
    hits: list[tuple[str, int, str, str]] = []
    self_path = Path(__file__).resolve()
    for p in sorted(root.rglob("*")):
        if any(part in SKIP_DIRS for part in p.parts):
            continue
        if not p.is_file() or p.resolve() == self_path:
            continue
        if p.suffix.lower() not in TEXT_EXTS:
            continue
        # Skip massive CAD/schematic files > 5 MB
        if p.stat().st_size > 5 * 1024 * 1024:
            continue
        rel = p.relative_to(root).as_posix()
        try:
            text = p.read_text(encoding="utf-8", errors="replace")
        except Exception:
            continue
        for lineno, line in enumerate(text.splitlines(), 1):
            for name, rx in PATTERNS:
                if rx.search(line):
                    hits.append((rel, lineno, name, line.strip()[:120]))
    return hits


def main() -> int:
    hits = scan_repo(ROOT)
    if hits:
        print(f"[FAIL] Secret / hygiene scan found {len(hits)} violation(s):")
        for rel, ln, name, snippet in hits:
            print(f"  {rel}:{ln} [{name}] {snippet}")
        return 1
    print("[PASS] Secret & hardcoded-path hygiene scan clean (0 violations).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
