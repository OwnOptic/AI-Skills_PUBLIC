---
name: ollama-mcp
description: Route work to a local/cloud Ollama MCP server to save tokens, work offline, and get multi-model perspectives. Use when the user wants to draft, summarize, translate, OCR or analyze an image, run a web search, do structured "thinking", or poll a board of advisors through Ollama - or when a long, low-stakes generation task (first drafts, bulk translation, summarizing transcripts) should be offloaded from the main model. Also use when setting up, registering, or troubleshooting the Ollama MCP server itself.
license: MIT (see LICENSE.txt)
---

# Ollama MCP

## What this is

A small Python MCP server (`server/ollama_mcp.py`) that exposes 8 tools backed by
[Ollama](https://ollama.com). Cloud models run free on Ollama's servers; local models run
on your machine as an offline fallback. Every tool auto-scrubs PII (emails, phone numbers)
before sending unless you pass `pii=False`.

If the server is not installed yet, read **SETUP.md** and walk the user through it.

## When to reach for it

Use Ollama as a **cheap, parallel, offloaded** tier - it proposes, the orchestrating model
disposes. Good fits:

- **Drafting** - first drafts of emails, docs, posts, code that you will refine afterward.
- **Bulk / long text** - summarizing transcripts, translating documents, condensing logs.
- **Vision / OCR** - extract text from a screenshot, describe a UI, assess layout.
- **Web search** - current-events lookups without a separate search provider.
- **Structured thinking** - force a model through a named framework before you decide.
- **Board of advisors** - fan one question across many models, then synthesize the answers.

Do **not** send anything that must not leave your environment to cloud models. The PII
scrubber only masks emails and phone numbers, not names, secrets, or confidential content.
For sensitive material, either use a local-only model or handle it in the main model directly.

## The 8 tools

| Tool | Purpose | Default model |
|------|---------|---------------|
| `ollama_generate` | Free-form text generation | `gemma4:31b-cloud` (fast) |
| `ollama_vision` | Analyze an image / OCR (abs. path) | `gemma4:31b-cloud` |
| `ollama_summarize` | Condense text to `max_words` | `gemma4:31b-cloud` |
| `ollama_translate` | Translate (strongest for DE/EN/FR) | `qwen3.5:397b-cloud` |
| `ollama_web_search` | Web search + reasoning | `qwen3.5:397b-cloud` |
| `ollama_think` | Structured framework thinking | `deepseek-v3.1:671b-cloud` |
| `ollama_board` | Multi-model advisory (map/reduce) | roster of ~7 models |
| `ollama_list_models` | List installed cloud + local models | n/a |

Model names drift. Before trusting a default, run `ollama_list_models` - it is the live
inventory. See `reference/models-and-routing.md` for how to pick a model per task.

## Usage patterns

**Draft, then refine (the core loop).** Offload the long generation, keep the judgment:

1. Call `ollama_generate` (or `_summarize` / `_translate`) to produce a draft.
2. Read it critically in the main model, fix errors, tighten, apply house style.
3. Never ship raw Ollama output to a user or client - always pass it through your own review.

**Structured thinking.** `ollama_think(strategy, question, context)` sends a rich,
phase-by-phase prompt to a heavy model. Valid strategies: `coding`, `architecture`,
`debugging`, `client-research`, `general` (OODA). Use it to pressure-test an approach
before you commit to code or a decision.

**Board of advisors.** `ollama_board(question, context)` queries a roster of models in
parallel (MAP stage) and returns every perspective for you to synthesize. Keep `reduce=False`
(the default) when calling from inside an agent - `reduce=True` runs a second aggregation
stage that will exceed the MCP timeout. Use the board for genuinely open, high-stakes
decisions where multiple viewpoints add signal, not for simple lookups.

**Vision.** `ollama_vision(image_path, prompt)` takes an **absolute** path to an image
under ~10MB. Good for pulling text out of a screenshot or getting a quick UX read.

## Guardrails

- **PII / confidentiality**: scrubber covers emails + phones only. Anything more sensitive
  stays local-only or in the main model. Pass `pii=False` only when you are sure the input
  is safe to send in the clear.
- **Never parallelize a single rate-limited endpoint**: the board already fans out; do not
  wrap Ollama tools in your own additional swarm against the same daemon.
- **Timeouts**: cloud calls can take tens of seconds. `ollama_board` with `reduce=True` and
  very long generations may hit the MCP timeout - keep prompts tight and `reduce=False`.
- **Verify availability**: if calls fail, run `ollama_list_models` first - a `[... error]`
  or "All models failed" result almost always means the Ollama daemon is not running or you
  are not signed in for cloud models. See SETUP.md.

## Files in this skill

- `SETUP.md` - install Ollama, install the server, register it in Claude Code, sign in for cloud.
- `server/ollama_mcp.py` - the MCP server (the 8 tools).
- `server/ollama_preprocess.py` - optional helper to add summarize/translate flags to *other* MCP servers.
- `reference/models-and-routing.md` - model roster and per-task routing guidance.
