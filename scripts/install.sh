#!/usr/bin/env bash
# LCEDA AI PCB Studio — One-line macOS / Linux Skill Installer
# Usage:
#   curl -fsSL https://raw.githubusercontent.com/xysx90301-code/lceda-ai-pcb-studio/main/scripts/install.sh | bash
# Optional: LCEDA_STUDIO_TARGET=codex|claude|local|agents
set -euo pipefail

REPO_URL="https://github.com/xysx90301-code/lceda-ai-pcb-studio.git"
TARGET="${LCEDA_STUDIO_TARGET:-agents}"

case "$TARGET" in
  codex)  BASE_DIR="$HOME/.codex/skills" ;;
  claude) BASE_DIR="$HOME/.claude/skills" ;;
  local)  BASE_DIR="$(pwd)/.agents/skills" ;;
  *)      BASE_DIR="$HOME/.agents/skills" ;;
esac

SKILL_DEST="$BASE_DIR/lceda-ai-pcb-studio"
TMP_DIR="$(mktemp -d)"
trap 'rm -rf "$TMP_DIR"' EXIT

echo "[LCEDA AI PCB Studio] Installing skill -> $SKILL_DEST"
mkdir -p "$BASE_DIR"
git clone --depth 1 --branch main "$REPO_URL" "$TMP_DIR" >/dev/null
rm -rf "$SKILL_DEST"
cp -R "$TMP_DIR/skills/lceda-ai-pcb-studio" "$SKILL_DEST"
echo "[OK] Skill installed at: $SKILL_DEST"
