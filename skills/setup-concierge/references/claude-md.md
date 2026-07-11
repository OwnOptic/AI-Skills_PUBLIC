# Writing the personalized CLAUDE.md and PROFILE.md

The interview is only useful if it lands in files that future sessions read automatically. Two artifacts:

- **`.claude/PROFILE.md`** — the durable, detailed record of who the user is (from the interview). Not auto-loaded, but the concierge and the user can point to it.
- **`CLAUDE.md`** — auto-loaded into every session's context. Keep it **short and high-signal**; link to `PROFILE.md` for detail.

## Principles for a good CLAUDE.md

- **Terse.** It's in the context window of every message. A few tight sections, not an essay. If it's getting long, move detail to `PROFILE.md`.
- **Actionable.** Prefer instructions Claude can follow ("Use conventional commits", "British spelling", "Run `pytest -q` before claiming tests pass") over biography.
- **Additive, not destructive.** If a `CLAUDE.md` already exists, merge a clearly-marked personalization section rather than overwriting the user's existing content. Show the diff before committing.
- **Stack-specific facts** save the most tokens later — where the tests are, how to run the app, the package manager, house style.

## Suggested CLAUDE.md personalization section

Fill from the interview and append to (or create) `CLAUDE.md`:

```markdown
## About me
- Name / call me: <name>
- Role: <role>, working on <domain / current project>
- Main goals with Claude Code: <goals>
- Full profile: see `.claude/PROFILE.md`

## How I like to work
- Communication: <terse | detailed | friendly | formal>
- Autonomy: <just do it and report | check in on non-trivial changes | plan first>
- Hard rules: <e.g. conventional commits, no force-push, always run tests, TS only, British spelling>

## Stack
- Languages / frameworks: <...>
- Package manager / test runner: <...>
- Run the app: <command>; run tests: <command>

## Visual / brand defaults (for artifacts, docs, UIs)
- Brand / favourite colour: <hex or name>  (accent for anything I design)
- Aesthetic: <minimal | bold | playful | corporate>
- Reach for: <theme-factory | brand-guidelines | frontend-design> when styling matters
```

Only include sections you have real answers for — don't pad with empty headers.

## PROFILE.md

Use `assets/PROFILE.template.md`. It captures everything from the interview, including the fuller asset list, tool inventory, and brand tokens, so the setup is reproducible and a teammate could understand this user's setup at a glance.

## Note on brand & colour

The favourite colour / brand tokens matter most for **visual output** — artifacts, slides, charts, landing pages, UIs. Record them once here, and downstream skills (`theme-factory`, `brand-guidelines`, `frontend-design`, `dataviz`) can pick them up as the default accent instead of asking again. If the user has a formal brand guidelines doc, read it and record the exact hex/font tokens rather than approximating.
