#!/usr/bin/env bash
# sync-upstream.sh - Pull latest skills from upstream sources
# Usage: ./scripts/sync-upstream.sh [--dry-run]
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(dirname "$SCRIPT_DIR")"
SOURCES_FILE="$REPO_ROOT/upstream-sources.json"
SKILLS_DIR="$REPO_ROOT/skills"
TEMP_DIR=$(mktemp -d)
DRY_RUN=false

[[ "${1:-}" == "--dry-run" ]] && DRY_RUN=true

cleanup() { rm -rf "$TEMP_DIR"; }
trap cleanup EXIT

echo "=== Skills Upstream Sync ==="
echo "Repo root: $REPO_ROOT"
echo "Dry run: $DRY_RUN"
echo ""

# Read sources config
if [[ ! -f "$SOURCES_FILE" ]]; then
    echo "ERROR: $SOURCES_FILE not found"
    exit 1
fi

# Process each source
SOURCES=$(python3 -c "
import json, sys
with open('$SOURCES_FILE') as f:
    data = json.load(f)
for src in data['sources']:
    skills = ','.join(src.get('skills', []))
    print(f\"{src['name']}|{src['repo']}|{src['branch']}|{src.get('path', '')}|{skills}\")
")

SYNCED_COUNT=0
SOURCES_MD="# Upstream Sources\n\nLast synced: $(date -u '+%Y-%m-%d %H:%M:%S UTC')\n\n"

while IFS='|' read -r name repo branch path skills; do
    echo "--- Source: $name ($repo) ---"

    # Get latest commit SHA
    LATEST_SHA=$(gh api "repos/$repo/commits/$branch" --jq '.sha' 2>/dev/null || echo "unknown")
    echo "  Latest commit: ${LATEST_SHA:0:12}"

    SOURCES_MD+="## $name\n- Repo: \`$repo\`\n- Branch: \`$branch\`\n- Commit: \`${LATEST_SHA:0:12}\`\n- Skills: "

    # Clone into temp dir (sparse checkout)
    CLONE_DIR="$TEMP_DIR/$name"
    git clone --depth 1 --filter=blob:none --sparse \
        "https://github.com/$repo.git" "$CLONE_DIR" -b "$branch" 2>/dev/null

    cd "$CLONE_DIR"

    # Set up sparse checkout for selected skills
    IFS=',' read -ra SKILL_LIST <<< "$skills"
    for skill in "${SKILL_LIST[@]}"; do
        [[ -z "$skill" ]] && continue
        skill_path="$path/$skill"
        git sparse-checkout add "$skill_path" 2>/dev/null || true
    done

    # Copy skills
    SKILL_NAMES=""
    for skill in "${SKILL_LIST[@]}"; do
        [[ -z "$skill" ]] && continue
        src_path="$CLONE_DIR/$path/$skill"
        dst_path="$SKILLS_DIR/$skill"

        if [[ -d "$src_path" ]]; then
            if $DRY_RUN; then
                echo "  [DRY RUN] Would sync: $skill"
            else
                # Check for local overrides
                if [[ -f "$dst_path/.local-lock" ]]; then
                    echo "  SKIPPED (locked): $skill"
                    continue
                fi

                # Sync the skill
                rm -rf "$dst_path"
                cp -r "$src_path" "$dst_path"
                echo "  Synced: $skill"
                SYNCED_COUNT=$((SYNCED_COUNT + 1))
            fi
            SKILL_NAMES+="$skill, "
        else
            echo "  NOT FOUND: $skill (path: $src_path)"
        fi
    done

    SOURCES_MD+="\`${SKILL_NAMES%, }\`\n\n"
    cd "$REPO_ROOT"

done <<< "$SOURCES"

# Write SOURCES.md
if ! $DRY_RUN; then
    echo -e "$SOURCES_MD" > "$REPO_ROOT/SOURCES.md"

    # Update lastSync in upstream-sources.json
    python3 -c "
import json
from datetime import datetime, timezone
with open('$SOURCES_FILE', 'r') as f:
    data = json.load(f)
data['lastSync'] = datetime.now(timezone.utc).isoformat()
with open('$SOURCES_FILE', 'w') as f:
    json.dump(data, f, indent=2)
"
fi

echo ""
echo "=== Sync Complete ==="
echo "Skills synced: $SYNCED_COUNT"
echo "SOURCES.md updated"
echo ""
echo "To install locally: ./scripts/install-local.sh"
