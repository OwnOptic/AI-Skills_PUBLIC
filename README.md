# AI-Skills_PUBLIC

Curated collection of AI skills for Claude Code, sourced from [anthropics/skills](https://github.com/anthropics/skills) and community contributions.

## Skills

### Development & Technical
| Skill | Description |
|-------|-------------|
| `mcp-builder` | Guide for creating MCP servers (Python/TypeScript) |
| `claude-api` | Claude API/SDK patterns for multiple languages |
| `webapp-testing` | Playwright-based web app testing |
| `frontend-design` | Production-grade UI design |
| `web-artifacts-builder` | React/Vite/Tailwind artifact creation |
| `skill-creator` | Meta-skill for creating and optimizing skills |
| `setup-concierge` | Opus-led onboarding: interviews the user, then configures their profile, CLAUDE.md, skills, MCP servers, and environment |

### Design & Creative
| Skill | Description |
|-------|-------------|
| `algorithmic-art` | Generative art with p5.js |
| `canvas-design` | Static visual design (PDF/PNG) |
| `theme-factory` | 10 professional themes toolkit |
| `brand-guidelines` | Anthropic brand consistency |
| `slack-gif-creator` | Animated GIF creation for Slack |

### Communication & Workflow
| Skill | Description |
|-------|-------------|
| `doc-coauthoring` | Collaborative documentation workflow |

### AI Infrastructure & Local LLMs
| Skill | Description |
|-------|-------------|
| `ollama-mcp` | Route work to a local/cloud [Ollama](https://ollama.com) MCP server (8 tools: generate, vision, summarize, translate, web search, structured thinking, board of advisors, list models) to save tokens, work offline, and get multi-model perspectives. Ships the server + a full setup guide. |

## Installation

### Via sync script
```bash
./scripts/sync-upstream.sh    # Pull latest from upstream sources
./scripts/install-local.sh    # Install skills to ~/.claude/.skills/
```

### Manual
Copy any skill folder into `~/.claude/.skills/`:
```bash
cp -r skills/mcp-builder ~/.claude/.skills/
```

## Upstream Sources
See [SOURCES.md](SOURCES.md) for attribution and last-synced commit SHAs.

Skills sourced from upstream are listed in [`upstream-sources.json`](upstream-sources.json)
and are overwritten by `sync-upstream.sh`. **Original skills** (e.g. `ollama-mcp`) are not
listed there and are never touched by the sync - edit them freely in this repo.

## License
Skills sourced from anthropics/skills are Apache 2.0 unless noted otherwise. See individual skill folders for specific license files.
