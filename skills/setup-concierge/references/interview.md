# The Interview

The interview is what makes this setup *personal*. Your job is to learn enough about the user to configure Claude Code around them — their goals, their tools, their taste. Lead it like a thoughtful concierge, not a form.

## How to run it

- **Prefer `AskUserQuestion` for choices.** For anything with a small set of sensible answers (primary role, working style, which tools they use, favourite colour family), use the `AskUserQuestion` tool. It renders clickable chips and always offers an "Other" escape hatch, so the user answers in one tap. Set `multiSelect: true` when several answers can apply (e.g. "which of these tools do you use?").
- **Ask open questions in prose.** Goals, important assets, and "anything else I should know" are better as plain questions — let the user talk.
- **Batch 2–4 questions per turn.** Don't send twelve questions at once and don't drip them one at a time. Group by theme.
- **Read, don't re-ask.** If the user has a CV, résumé, LinkedIn export, portfolio, brand deck, or an existing `CLAUDE.md`, ask them to paste it or point you at the path. Read it and extract what you can, then only ask about gaps.
- **Adapt.** If someone says "I'm a solo indie hacker building a Next.js SaaS", you already know a lot — skip the questions it answers.

## What to cover

Group the questions roughly like this. Not every user needs every question — use judgement.

### 1. Who they are (identity & background)
- Their name / what to call them.
- Primary role (e.g. software engineer, designer, PM, founder, researcher, data scientist, writer, student).
- Seniority / years, and domain (fintech, health, gamedev, ML, etc.) — light touch.
- **Offer:** "Paste your CV/résumé or a LinkedIn blurb and I'll pull the rest from it." This is the fastest path — one paste replaces five questions.

### 2. Main goals with Claude Code
- What do they mainly want to accomplish here? (ship features, review code, write docs, build MCP servers, do research, design UIs, automate chores, learn.)
- Any specific near-term project or outcome they'd call a win in the next few weeks.
- This drives which skills and MCP servers you recommend.

### 3. Current projects & repositories
- What are they working on right now? Which repos/languages/frameworks?
- Is there a primary repo this setup should target?
- Their stack (languages, frameworks, package managers, test runners) — this informs the environment setup script and SessionStart hook.

### 4. Important assets
- Files, folders, docs, or links Claude should know about or have access to: design systems, API docs, a knowledge base, brand guidelines, a `docs/` folder, notion/wiki, spec sheets.
- Where do these live? (A local directory → filesystem MCP; a SaaS tool → a connector MCP; a URL → note it in the profile.)
- Anything Claude should *never* touch (secrets dirs, production configs).

### 5. External tools they use → their MCP servers
Ask which of these they actually use day to day (multi-select). Each maps to a recommended MCP server (see `mcp-servers.md`):
- Issue tracking / PRs: GitHub, GitLab, Jira, Linear
- Docs & knowledge: Notion, Confluence, Google Drive
- Chat: Slack, Discord
- Design: Figma
- Monitoring/data: Sentry, a SQL database (Postgres/MySQL), analytics
- Local files: a directory they want Claude to read/write (→ filesystem MCP)
Only recommend servers for tools they say they use.

### 6. Brand theme & favourite colour (taste)
This personalizes anything visual — artifacts, slides, docs, UIs, charts.
- Do they have a brand? If so: primary colour(s) as hex, accent, fonts, logo, any brand guidelines doc (offer to read it).
- **Favourite colour** — ask directly; use `AskUserQuestion` with a few colour families plus "Other" for a specific hex. Record it; it becomes the default accent when they haven't specified a brand.
- Overall aesthetic: minimal / bold / playful / corporate / technical.
- Record these as tokens in `PROFILE.md` and note which styling skill to reach for (`theme-factory`, `brand-guidelines`, `frontend-design`).

### 7. Working style & tone
- How should Claude communicate? (terse & to-the-point / detailed & explanatory / friendly / formal.)
- Level of autonomy: should Claude just do things and report, or check in before changes?
- Any hard rules? (conventional commits, no force-push, always run tests, TypeScript only, no comments unless asked, British vs American spelling.)
- Preferred model / effort if they have a view.

## After the interview

1. **Reflect it back.** Summarize what you heard as a short bullet list and ask the user to correct anything before you write config. People catch mistakes faster than they recall details.
2. Carry the confirmed answers into Phase 2 (`PROFILE.md` + `CLAUDE.md`), and let the tool/brand answers drive Phases 3–5.

## Example `AskUserQuestion` groupings

- **Q1 (role):** "What best describes your primary work?" → Software engineer / Designer / PM or founder / Data or research. (single-select)
- **Q2 (tools):** "Which of these do you use regularly?" → GitHub, Notion, Slack, Figma, a database, Sentry, Linear/Jira. (multi-select)
- **Q3 (autonomy):** "How hands-on should I be?" → Just do it and report / Check in on anything non-trivial / Plan first, then execute. (single-select)
- **Q4 (colour):** "Favourite colour for anything I design for you?" → Blue, Green, Purple, Warm (red/orange), Monochrome, Other-(hex). (single-select)

Keep option labels short (1–5 words). Put your recommended default first and mark it "(Recommended)" when there's a clear best choice.
