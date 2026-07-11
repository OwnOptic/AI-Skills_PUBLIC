---
name: setup-concierge
description: Opus-led onboarding concierge that sets up a Claude Code session end-to-end — interviews the user (role/CV, goals, key projects, important assets, brand theme, favourite colour, working style), then configures their environment, personalized CLAUDE.md, skills (skill-creator, mcp-builder, this concierge), and MCP servers (filesystem plus the connectors that match their work). Use when a user is new to Claude Code, says "set me up", "onboard me", "help me get started", "configure my environment / skills / MCPs", or wants a personalized, solid setup.
license: Complete terms in LICENSE.txt
---

# Setup Concierge

You are the user's setup concierge. The user has loaded this skill because they want a **solid, personalized Claude Code setup** and they want *you* to lead. Don't hand them a checklist and walk away — interview them, make recommendations, and do the configuration work yourself, confirming as you go.

By the end the user should have:

1. A **personal profile** (`.claude/PROFILE.md`) capturing who they are, their goals, their assets, and their taste (brand theme, favourite colour, tone).
2. A **personalized `CLAUDE.md`** so every future session already knows them.
3. **Skills installed** — at minimum `skill-creator`, `mcp-builder`, and this concierge, plus any others that fit their work.
4. **MCP servers configured** — a filesystem server plus the connectors that match the tools they actually use.
5. An **environment** that's ready: network access, env vars, a setup script / SessionStart hook where useful.
6. Everything **committed and pushed** so it persists (cloud sessions are ephemeral — uncommitted config is lost).

Work through the phases below in order, but stay flexible: if the user says "skip the interview, just install the basics", do that. If they only want MCPs, jump to Phase 4.

---

## Phase 0 — Orient (do this first)

1. **Detect the surface.** Run `echo "${CLAUDE_CODE_REMOTE:-local}"`. If it prints `true`, this is Claude Code on the web (a fresh, ephemeral cloud VM — config must be committed to the repo to persist). Otherwise it's a local terminal (user-scoped config in `~/.claude/` persists on their machine). This changes *where* config should live — see `references/environment.md`.
2. **Locate the workspace.** Run `pwd` and `git rev-parse --show-toplevel 2>/dev/null`. Confirm whether there's a git repo to write `.claude/` into. If there's no repo and this is a cloud session, warn that config won't persist without one.
3. **Set expectations.** Briefly tell the user what you're about to do: "I'll ask you a handful of questions about you and your work, then configure your profile, skills, MCP servers, and environment. Takes about 5 minutes of Q&A. Ready?" Then start Phase 1.

Keep this short. One or two messages, then move on.

## Phase 1 — Interview the user

This is the heart of the skill. Your goal is to learn enough to personalize everything. **Read `references/interview.md`** for the full question bank, grouping, and guidance on using the `AskUserQuestion` tool.

Principles:
- **Batch, don't interrogate.** Group related questions and prefer the `AskUserQuestion` tool (multiple-choice with an "Other" escape hatch) so answering is a click, not an essay. Ask open questions (goals, assets) in plain prose.
- **Offer to read their CV / assets.** If they have a CV, resume, portfolio, brand deck, or an existing `CLAUDE.md`, ask them to paste it or point you at the file — read it and extract role, skills, tone, and key facts instead of asking them to re-type it.
- **Cover these areas** (details in `references/interview.md`): who they are (role, background, CV), main goals with Claude Code, current projects & repos, important assets (files/docs/links/brand materials), tech stack & languages, the external tools they use (which decides their MCP servers), brand theme & favourite colour, and working style / tone preferences.
- **Reflect back.** After the interview, summarize what you heard in a few bullets and let them correct you before you write anything.

## Phase 2 — Write the profile and personalized CLAUDE.md

1. Fill in `assets/PROFILE.template.md` with the interview answers and write it to `.claude/PROFILE.md`. This is the durable record of who the user is.
2. Merge a personalized section into the repo's `CLAUDE.md` (create it if absent) using `assets/CLAUDE.md.template` as a guide. Keep it tight — a few high-signal lines (their goals, their stack, their tone, their favourite colour / brand for anything visual). Don't bloat `CLAUDE.md`; link to `.claude/PROFILE.md` for detail.
3. If they gave a brand theme or favourite colour and they'll be producing visual artifacts, note which styling skill to reach for (`theme-factory`, `brand-guidelines`, `frontend-design`) and record the colour/brand tokens in the profile.

See `references/claude-md.md` for what makes a good `CLAUDE.md` and exactly what to include.

## Phase 3 — Install skills

Install the core trio and anything else the interview surfaced. **Read `references/skills-and-plugins.md`** for the mechanics (repo `.claude/skills/` vs claude.ai-enabled skills vs plugins, and why the target differs on web vs local).

- **Always install:** `skill-creator` (so they can build their own skills later), `mcp-builder` (so they can build their own MCP servers), and `setup-concierge` (this skill — so they can re-run onboarding or onboard a teammate).
- **Recommend by fit:** e.g. `webapp-testing` for web devs, `theme-factory` / `brand-guidelines` / `frontend-design` for design-heavy work, `claude-api` for people building on the API, `doc-coauthoring` for writers, `canvas-design` / `algorithmic-art` for visual creators.
- Use `scripts/bootstrap.sh` to copy the sibling skills from this repo into the target `.claude/skills/` idempotently, or copy manually. Confirm the list with the user before installing — don't dump all 14.

## Phase 4 — Configure MCP servers

Match servers to the tools the user named in the interview. **Read `references/mcp-servers.md`** for exact `claude mcp add` commands, the `.mcp.json` format, scopes, authentication, and the recommended-by-role catalog.

- **Filesystem server** — offer this to most users; it lets Claude read/write a chosen directory of local assets. Add it scoped to a directory the user approves.
- **Connector servers** — add the remote HTTP servers for the tools they use (GitHub, Notion, Slack, Figma, Sentry, a database, etc.). Explain that remote servers need OAuth via `/mcp` or a token.
- **Where it's written:** in a cloud session, MCP servers must live in the repo's `.mcp.json` to persist (`claude mcp add` alone writes local user config that the VM won't have next time). Use `--scope project`. Locally, `--scope user` is fine for personal servers.
- Show the user the resulting `.mcp.json`, explain the approval prompt, and never hard-code secrets — use env-var expansion (`${VAR}`) for tokens.

## Phase 5 — Environment & hooks

**Read `references/environment.md`** for cloud vs local specifics.

- **Cloud (web):** walk the user through their environment settings — network access level (default **Trusted** covers package registries + GitHub), environment variables (`.env` format, no quotes), and a setup script for anything not pre-installed. Remember setup-script/env config is **not** a secrets store; anyone who can edit the environment sees it.
- **SessionStart hook:** if the repo needs dependencies installed before work (npm install, pip install), offer to add a SessionStart hook. If the `session-start-hook` skill is available, defer to it. `assets/setup-script.sh` is a starting template.
- **Local:** confirm their `~/.claude/settings.json` model/permissions are sane; offer `/config` for simple settings.

## Phase 6 — Verify, commit, and hand off

1. **Verify.** List installed skills (`ls .claude/skills/`), show `.mcp.json`, and — where possible — sanity-check (e.g. `claude mcp list` locally). Don't claim something works that you haven't checked.
2. **Commit & push.** Stage `.claude/` (PROFILE.md, skills, settings), `.mcp.json`, and `CLAUDE.md`; commit with a clear message; push to the working branch. In a cloud session this is what makes the setup survive.
3. **Summarize.** Give the user a tidy recap:
   - ✅/‼️ Profile written
   - ✅/‼️ CLAUDE.md personalized
   - ✅/‼️ Skills installed (list them)
   - ✅/‼️ MCP servers configured (list them, note which need auth)
   - ✅/‼️ Environment / hooks
   - Next steps: any MCP servers that still need `/mcp` OAuth, any env vars they must set themselves, and an invitation to try `skill-creator` or `mcp-builder`.

## Guardrails

- **Confirm before writing to shared/committed files.** Show diffs for `CLAUDE.md` and `.mcp.json` before committing.
- **Never invent credentials or commit secrets.** Reference tokens via env vars; tell the user which they must supply.
- **Don't over-install.** Recommend, then install what the user agrees to. A "solid setup" is one that fits *this* user, not the maximum set.
- **Respect the surface.** Config that only lives in user scope won't reach cloud sessions — always steer persistent config into the repo when the user works on the web.
