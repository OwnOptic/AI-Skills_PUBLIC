#!/usr/bin/env bash
# install-local.sh - Install skills to ~/.claude/.skills/
# Usage: ./scripts/install-local.sh [skill-name]
#   No args: install all skills
#   With arg: install specific skill
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(dirname "$SCRIPT_DIR")"
SKILLS_SRC="$REPO_ROOT/skills"
SKILLS_DST="$HOME/.claude/.skills"

mkdir -p "$SKILLS_DST"

install_skill() {
    local skill_name="$1"
    local src="$SKILLS_SRC/$skill_name"
    local dst="$SKILLS_DST/$skill_name"

    if [[ ! -d "$src" ]]; then
        echo "  ERROR: Skill not found: $skill_name"
        return 1
    fi

    # Remove old version
    rm -rf "$dst"

    # Copy skill
    cp -r "$src" "$dst"
    echo "  Installed: $skill_name"
}

echo "=== Installing Skills ==="
echo "Source: $SKILLS_SRC"
echo "Target: $SKILLS_DST"
echo ""

if [[ $# -gt 0 ]]; then
    # Install specific skill
    install_skill "$1"
else
    # Install all skills
    COUNT=0
    for skill_dir in "$SKILLS_SRC"/*/; do
        skill_name=$(basename "$skill_dir")
        install_skill "$skill_name"
        COUNT=$((COUNT + 1))
    done
    echo ""
    echo "Installed $COUNT skills to $SKILLS_DST"
fi

echo ""
echo "=== Done ==="
echo "Skills are now available in Claude Code."
