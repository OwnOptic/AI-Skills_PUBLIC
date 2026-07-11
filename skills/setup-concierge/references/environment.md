# Environment & Hooks

How you configure the environment depends on the surface. Detect it first: `echo "${CLAUDE_CODE_REMOTE:-local}"` → `true` means Claude Code on the web.

## Cloud (web) sessions — the mental model

Each web session is a **fresh, ephemeral, Anthropic-managed VM** with the repo cloned in. Consequences you must design around:

- **Only committed config survives.** `CLAUDE.md`, `.claude/settings.json`, `.claude/skills|agents|commands/`, `.claude/rules/`, and `.mcp.json` come from the clone and work. Anything in `~/.claude/` on the user's laptop, or servers added with `claude mcp add` to local user config, do **not**.
- **Skills enabled on claude.ai** load into cloud sessions automatically. Org **server-managed settings** arrive from Anthropic's servers.
- **No secrets store yet.** Environment variables and setup scripts are stored in the environment config and are visible to anyone who can edit that environment. Put secrets there only with that in mind.

### Configuring a cloud environment

Environments control **network access**, **environment variables**, and the **setup script**. They're edited from the web UI (open the environment selector → add/edit) or, for the default, `/remote-env` in the terminal. Walk the user through:

1. **Network access level:**
   - **Trusted** (default) — allowlisted domains: package registries (npm, PyPI, RubyGems, crates.io, …), GitHub, cloud SDKs, container registries. Covers almost all dependency installs.
   - **None** — no outbound access (package installs will fail).
   - **Full** — any domain.
   - **Custom** — your own allowlist, optionally on top of the defaults (one domain per line, `*.` wildcards allowed).
   - MCP connector traffic is routed through Anthropic's servers, so enabled connectors work **without** adding their hosts to the allowlist.
2. **Environment variables:** `.env` format, one `KEY=value` per line, **no quotes** (quotes become part of the value). Example:
   ```text
   NODE_ENV=development
   LOG_LEVEL=debug
   DATABASE_URL=postgres://localhost:5432/myapp
   ```
3. **Setup script:** Bash, runs as root on Ubuntu 24.04 **before** Claude Code launches, only when no cached environment exists. Use it to install things the cloud lacks but the repo needs. Its filesystem output is **cached** (~7 days, or until you change the script/allowlist), so installs don't repeat every session. Keep it under ~5 minutes. Non-zero exit fails session start — append `|| true` to non-critical commands. See `assets/setup-script.sh`.

### What's already installed in cloud sessions

Common runtimes and tools ship pre-installed — Python (pip/poetry/uv/pytest/ruff/black/mypy), Node 20/21/22 (npm/yarn/pnpm), Ruby, PHP, Java, Go, Rust, C/C++ toolchains, Docker, PostgreSQL 16, Redis 7, and utilities (git, jq, ripgrep, tmux). **Don't** reinstall these in a setup script. Databases are installed but not running — start them per session (`service postgresql start`, `service redis-server start`). Ask Claude to run `check-tools` in a cloud session for exact versions.

## Local sessions

- Persistent user config lives in `~/.claude/` (`settings.json`, `CLAUDE.md`, `skills/`, etc.) and follows the user across projects — but does **not** reach cloud sessions.
- For simple settings (theme, model, effort) suggest `/config`. For permissions, hooks, and env vars in `settings.json`, the `update-config` skill (if present) is the clean path.
- Personal MCP servers can go in `~/.claude.json` via `--scope user`.

## SessionStart hooks (both surfaces)

A SessionStart hook lives in the **repo** (`.claude/settings.json`) and runs after Claude Code launches, on every session including resumed ones, **local and cloud**. Use it for project setup that should happen everywhere — e.g. `npm install`, `pip install -r requirements.txt`.

- If the **`session-start-hook`** skill is available, defer to it — it walks through creating, registering, and validating the hook properly.
- Otherwise, register in `.claude/settings.json`:
  ```json
  {
    "hooks": {
      "SessionStart": [
        {
          "matcher": "startup|resume",
          "hooks": [
            { "type": "command", "command": "\"$CLAUDE_PROJECT_DIR\"/scripts/install_pkgs.sh" }
          ]
        }
      ]
    }
  }
  ```
- Make the script executable (`chmod +x`), keep it idempotent (check before reinstalling), and gate cloud-only work on `CLAUDE_CODE_REMOTE`:
  ```bash
  #!/bin/bash
  if [ "${CLAUDE_CODE_REMOTE:-}" != "true" ]; then exit 0; fi
  npm install
  ```
- Persist env vars for later Bash commands by writing to `$CLAUDE_ENV_FILE`:
  ```bash
  echo 'export PYTHONPATH="."' >> "$CLAUDE_ENV_FILE"
  ```

### Setup script vs SessionStart hook — which to use

| | Setup script | SessionStart hook |
| --- | --- | --- |
| Attached to | The cloud environment | The repo |
| Configured in | Cloud environment UI | `.claude/settings.json` |
| Runs | Before launch, only when no cache | After launch, every session |
| Scope | Cloud only | Local **and** cloud |
| Cached | Yes (fast on later sessions) | No (runs each start — keep it fast) |

Use a **setup script** for cloud-only system deps (a CLI, a runtime the repo needs). Use a **SessionStart hook** for project setup that should run everywhere (`npm install`).

## Committing

On the web, none of `.claude/settings.json`, `.mcp.json`, or `.claude/skills/` matters until it's committed to a branch the session can clone. End the environment phase by committing and pushing.
