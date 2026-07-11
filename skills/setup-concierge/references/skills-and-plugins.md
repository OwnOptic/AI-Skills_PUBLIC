# Installing Skills (and Plugins)

## Where skills live, and why the target depends on the surface

There are three ways a skill reaches a Claude Code session. Which one you use depends on whether the user works **on the web** (ephemeral cloud VM) or **locally** (persistent machine).

| Location | Loads in local sessions | Loads in cloud (web) sessions | Notes |
| --- | --- | --- | --- |
| Repo `.claude/skills/<name>/` | Yes | **Yes** (part of the clone) | The reliable choice for web. Commit it. |
| User `~/.claude/skills/<name>/` | Yes | **No** (lives on your machine, not the repo) | Fine for local-only personal skills. |
| Enabled on claude.ai | — | **Yes** (loaded into cloud sessions automatically) | Toggle in claude.ai settings; good for org-curated skills. |

**Rule of thumb:** if the user does *any* work on the web, put shared skills in the repo's `.claude/skills/`. User-scoped skills won't follow them to the cloud.

## The core trio (always install)

1. **`skill-creator`** — lets the user create, edit, and evaluate their own skills later. The natural next step after onboarding.
2. **`mcp-builder`** — scaffolds high-quality MCP servers (Python/TypeScript) when the user needs to connect a tool that has no off-the-shelf server.
3. **`setup-concierge`** (this skill) — so the user can re-run onboarding, tune their setup, or onboard a teammate.

## Recommend the rest by fit

Pull from this repo's catalog based on the interview:

- **Web / frontend dev** → `webapp-testing` (Playwright), `frontend-design`, `web-artifacts-builder`.
- **Design / brand / visual** → `theme-factory`, `brand-guidelines`, `canvas-design`, `algorithmic-art`.
- **Building on the API** → `claude-api`.
- **Writing / docs** → `doc-coauthoring`.
- **Slack culture** → `slack-gif-creator`.

Confirm the shortlist with the user before installing. Don't install all fourteen "just in case" — a solid setup is a *fitted* setup.

## How to install

### Option A — the bootstrap script (fastest)

From this repo's root, `scripts/bootstrap.sh` copies the requested sibling skills into the target `.claude/skills/` idempotently:

```bash
# Into the current repo's .claude/skills (best for web / shared setups):
./skills/setup-concierge/scripts/bootstrap.sh --target repo --skills skill-creator,mcp-builder,setup-concierge

# Into the user's ~/.claude/skills (local-only personal setup):
./skills/setup-concierge/scripts/bootstrap.sh --target user --skills skill-creator,mcp-builder
```

The script refuses to overwrite an existing skill unless you pass `--force`, and it prints exactly what it copied.

### Option B — manual copy

```bash
mkdir -p .claude/skills
cp -r skills/skill-creator .claude/skills/
cp -r skills/mcp-builder   .claude/skills/
cp -r skills/setup-concierge .claude/skills/
```

If the user isn't inside this curated repo, the skills can also be fetched from `anthropics/skills` on GitHub (see the repo README's sync scripts) — but the simplest path is to copy from wherever this concierge skill itself lives.

### Option C — enable on claude.ai (web, org-managed)

If the user's skills are curated in claude.ai, have them toggle the skills on in claude.ai settings; those load into cloud sessions automatically. Use this for org-wide skills; use the repo `.claude/skills/` path for project-specific ones.

## Plugins (optional, more advanced)

Plugins bundle skills, agents, commands, and even MCP servers, and are declared in `.claude/settings.json` (`enabledPlugins`) from a marketplace. Relevant here:

- The official **`mcp-server-dev`** plugin scaffolds MCP servers via `/plugin install mcp-server-dev@claude-plugins-official` then `/mcp-server-dev:build-mcp-server`. `mcp-builder` in this repo covers the same ground without a marketplace dependency — offer whichever the user prefers.
- Plugins enabled only in **user** settings don't reach cloud sessions; declare them in the repo's `.claude/settings.json` for web.
- Enabling plugins requires network access to reach the marketplace source at session start.

## After installing

- List what landed: `ls .claude/skills/`.
- Remind the user that skills trigger from their `description` — they don't need to invoke them manually, but `/skill-creator` (etc.) works too.
- Commit `.claude/skills/` so it persists (critical on the web).
