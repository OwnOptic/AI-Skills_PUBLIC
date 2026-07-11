#!/bin/bash
# bootstrap.sh — copy skills from this curated repo into a target .claude/skills/ directory.
#
# Idempotent: skips a skill that already exists at the destination unless --force is given.
# Prints exactly what it copied.
#
# Usage:
#   bootstrap.sh --target repo  --skills skill-creator,mcp-builder,setup-concierge
#   bootstrap.sh --target user  --skills skill-creator,mcp-builder
#   bootstrap.sh --target /abs/path/.claude/skills --skills skill-creator --force
#
# --target repo  -> <git repo root>/.claude/skills   (best for web / shared setups; commit it)
# --target user  -> $HOME/.claude/skills             (local-only personal setup)
# --target <dir> -> that directory verbatim
#
# Defaults: --target repo, --skills skill-creator,mcp-builder,setup-concierge

set -euo pipefail

TARGET_ARG="repo"
SKILLS="skill-creator,mcp-builder,setup-concierge"
FORCE=0

while [ $# -gt 0 ]; do
  case "$1" in
    --target) TARGET_ARG="${2:-}"; shift 2 ;;
    --skills) SKILLS="${2:-}"; shift 2 ;;
    --force)  FORCE=1; shift ;;
    -h|--help) grep '^#' "$0" | sed 's/^# \{0,1\}//'; exit 0 ;;
    *) echo "Unknown argument: $1" >&2; exit 2 ;;
  esac
done

# This script lives at skills/setup-concierge/scripts/bootstrap.sh.
# The curated skills library is two directories up from scripts/.
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SKILLS_LIB="$(cd "$SCRIPT_DIR/../.." && pwd)"

if [ ! -d "$SKILLS_LIB/skill-creator" ]; then
  echo "Error: expected the curated skills library at '$SKILLS_LIB' but didn't find skill-creator there." >&2
  echo "Run this script from within the AI-Skills repo, or pass skills you know exist." >&2
  exit 1
fi

# Resolve the destination.
case "$TARGET_ARG" in
  repo)
    REPO_ROOT="$(git rev-parse --show-toplevel 2>/dev/null || true)"
    if [ -z "$REPO_ROOT" ]; then
      echo "Error: --target repo but not inside a git repository. Pass an explicit path instead." >&2
      exit 1
    fi
    DEST="$REPO_ROOT/.claude/skills"
    ;;
  user) DEST="$HOME/.claude/skills" ;;
  *)    DEST="$TARGET_ARG" ;;
esac

mkdir -p "$DEST"
echo "Installing into: $DEST"
echo "From library:    $SKILLS_LIB"
echo

IFS=',' read -ra WANTED <<< "$SKILLS"
copied=0; skipped=0; missing=0
for name in "${WANTED[@]}"; do
  name="$(echo "$name" | tr -d '[:space:]')"
  [ -z "$name" ] && continue
  src="$SKILLS_LIB/$name"
  dst="$DEST/$name"
  if [ ! -d "$src" ]; then
    echo "  ✗ $name — not found in library, skipping"
    missing=$((missing+1)); continue
  fi
  if [ -d "$dst" ] && [ "$FORCE" -ne 1 ]; then
    echo "  = $name — already installed (use --force to overwrite)"
    skipped=$((skipped+1)); continue
  fi
  rm -rf "$dst"
  cp -r "$src" "$dst"
  echo "  ✓ $name"
  copied=$((copied+1))
done

echo
echo "Done. Copied $copied, skipped $skipped, missing $missing."
echo "Contents of $DEST:"
ls -1 "$DEST"
if [ "$TARGET_ARG" = "repo" ]; then
  echo
  echo "Remember to commit .claude/skills/ so it persists (essential for Claude Code on the web)."
fi
