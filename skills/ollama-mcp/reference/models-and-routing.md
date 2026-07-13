# Models and Routing

**Always confirm the live inventory with `ollama_list_models` (or `ollama list`) before
trusting any name here - the cloud roster changes often.** The names below are the defaults
the server ships with; treat them as a template, not gospel.

## Routing by task

| Task | Reach for | Why |
|------|-----------|-----|
| Fast drafting, summarizing | a small/fast general model (e.g. `gemma4:31b-cloud`) | Low latency, good enough for first drafts |
| Deep reasoning, code | a large reasoning model (e.g. `deepseek-v3.1:671b-cloud`) | Handles multi-step logic and code |
| Multilingual, translation, structured output | a strong multilingual model (e.g. `qwen3.5:397b-cloud`) | Best DE/EN/FR and JSON adherence |
| Vision / OCR | any vision-capable model (e.g. `gemma4:31b-cloud`, `qwen3.5:397b-cloud`) | Needs image input support |
| Web search | a capable general model with tool use (e.g. `qwen3.5:397b-cloud`) | Drives Ollama's web_search tool |
| Offline fallback | a local model (e.g. `smollm`, `llama3.1`) | Runs with no network / no account |

## Overriding a default

Every tool accepts a `model` argument. Pass the exact name from `ollama_list_models`:

```
ollama_generate(prompt="...", model="deepseek-v3.1:671b-cloud")
ollama_translate(text="...", target_lang="German", model="qwen3.5:397b-cloud")
```

To change the *baseline* defaults, edit the `model: str = "..."` values at the top of each
`@mcp.tool()` in `server/ollama_mcp.py`, then restart the MCP server.

## Board of advisors roster

`ollama_board` fans a question across a roster (default ~7 models) in parallel and returns
every answer for the orchestrating model to synthesize. Override the roster with a
comma-separated `models` string:

```
ollama_board(question="...", models="deepseek-v3.1:671b-cloud,qwen3.5:397b-cloud,gpt-oss:120b-cloud")
```

- `reduce=False` (default): returns all raw perspectives. Use this inside an agent.
- `reduce=True`: adds a second aggregation pass by 2 models (~120s). Only run this outside a
  timeout-bound agent context - it will otherwise exceed the MCP timeout.
- `map_timeout` (default 45s): per-model HTTP timeout in the MAP stage.

## Local vs cloud

- **Cloud** (`*-cloud`): free with `ollama signin`, larger models, needs network. Prompts
  leave your machine (see privacy note in SETUP.md).
- **Local** (no `-cloud` suffix): fully offline, private, bounded by your own hardware. Pull
  with `ollama pull <name>`. Set these as defaults if you want the server to never touch the
  network.
