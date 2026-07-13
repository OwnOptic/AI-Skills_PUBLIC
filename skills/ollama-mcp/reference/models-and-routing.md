# Models and Routing

**Always confirm the live inventory with `ollama_list_models` (or `ollama list`) before
trusting any name here - the cloud roster changes constantly.** The tables below are a
snapshot (2026) taken straight from a signed-in account. Treat them as a starting point.

## Cloud vs local - how to tell them apart

Run `ollama list`. The **size column** tells you which is which:

- **Cloud** models show `0.0GB` and carry a `:cloud` or `-cloud` tag (e.g. `glm-5.2:cloud`,
  `deepseek-v3.1:671b-cloud`). They run free on Ollama's servers - you just need to
  `ollama signin`. Prompts leave your machine (see privacy note in SETUP.md).
- **Local** models show a real size in GB (e.g. `smollm:latest  1.0GB`). They were pulled to
  disk with `ollama pull <name>` and run fully offline on your hardware.

Many model **families** offer both: a huge cloud tag plus small size tags you can pull
locally (e.g. `gemma3:1b`, `qwen3.5:4b`, `ministral-3:3b`, `nemotron-3-nano:4b`). Pull a
small one if you want an offline option for that family.

## Routing by task

| Task | Reach for (cloud) | Why |
|------|-------------------|-----|
| Fast drafting / summarizing | `gemma4:31b-cloud`, `gpt-oss:20b-cloud` | Low latency, good enough for first drafts |
| Deep reasoning | `deepseek-v4-pro:cloud`, `glm-5.2:cloud`, `deepseek-v3.1:671b-cloud` | Frontier multi-step reasoning, thinking mode |
| Coding / agentic | `qwen3-coder:480b-cloud`, `kimi-k2.7-code:cloud`, `minimax-m2.7:cloud`, `devstral-2:123b-cloud` | Tool use, long-horizon codebase editing |
| Multilingual, translation, structured output | `qwen3.5:397b-cloud` | Strongest DE/EN/FR and JSON adherence |
| Vision / OCR | `qwen3-vl:235b-instruct-cloud`, `gemma4:31b-cloud`, `minimax-m3:cloud`, `gemini-3-flash-preview:cloud` | Native image input |
| Web search | `qwen3.5:397b-cloud`, `gpt-oss:120b-cloud` | Drives Ollama's web_search tool |
| Embeddings (RAG) | `nomic-embed-text` (local) | Fast local vector embeddings |
| Fully offline fallback | `smollm` (local) | Runs with no network / no account |

## Current cloud roster (snapshot)

Capabilities: `V`=vision, `T`=tools, `K`=thinking. All are `0.0GB` (run on Ollama servers).

| Family | Example tag | Caps | Best for |
|--------|-------------|------|----------|
| **glm-5.2 / 5.1 / 5** | `glm-5.2:cloud` | T K | Flagship long-horizon agentic + coding |
| **glm-4.7 / 4.6** | `glm-4.7:cloud` | T K | Strong coding |
| **deepseek-v4-pro / flash** | `deepseek-v4-pro:cloud` | T K | Frontier MoE reasoning, 1M context (flash) |
| **deepseek-v3.2 / v3.1** | `deepseek-v3.1:671b-cloud` | T K | Heavy reasoning, hybrid thinking |
| **cogito-2.1** | `cogito-2.1:671b-cloud` | T K | Large-scale reasoning |
| **qwen3.5** | `qwen3.5:397b-cloud` | V T K | Multilingual, translation, structured output, vision |
| **qwen3-vl** | `qwen3-vl:235b-instruct-cloud` | V T | Vision-language / OCR |
| **qwen3-coder / -next** | `qwen3-coder:480b-cloud` | T | Long-context agentic coding |
| **qwen3-next** | `qwen3-next:80b-cloud` | T | Efficient general/coding |
| **kimi-k2.7-code** | `kimi-k2.7-code:cloud` | V T K | Coding-focused agentic (lower thinking-token use) |
| **kimi-k2.6 / k2.5** | `kimi-k2.6:cloud` | V T K | Native multimodal agentic |
| **kimi-k2 / k2-thinking** | `kimi-k2:1t-cloud` | T K | 1T-param agentic; thinking variant |
| **minimax-m3** | `minimax-m3:cloud` | V T K | Coding/agentic, 1M context, multimodal |
| **minimax-m2.7 / 2.5 / 2.1 / 2** | `minimax-m2.7:cloud` | T K | Coding, agentic workflows, multilingual |
| **gpt-oss** | `gpt-oss:120b-cloud`, `gpt-oss:20b-cloud` | T K | Open-weight reasoning + agentic, versatile |
| **gemini-3-flash-preview** | `gemini-3-flash-preview:cloud` | V T K | Frontier intelligence at speed |
| **gemma4** | `gemma4:31b-cloud` | V T K (audio) | Fast frontier general + multimodal |
| **gemma3** | `gemma3:27b-cloud` | V | Single-GPU-class, vision |
| **mistral-large-3** | `mistral-large-3:675b-cloud` | V T | General-purpose multimodal MoE, enterprise |
| **devstral-2 / small-2** | `devstral-2:123b-cloud` | (V) T | Tool-use codebase agents |
| **ministral-3** | `ministral-3:8b-cloud` | V T | Edge-class, small + multimodal |
| **nemotron-3-super / nano** | `nemotron-3-super:cloud` | T K | Efficient MoE for multi-agent apps |
| **rnj-1** | `rnj-1:8b-cloud` | - | Small general |

## Local models (this snapshot)

| Tag | Size | Use |
|-----|------|-----|
| `smollm:latest` | ~1.0GB | Offline fallback, tiny general model |
| `nomic-embed-text:latest` | ~0.3GB | Text embeddings for RAG / semantic search |

Want more offline coverage? Pull a small size tag from any family above, e.g.
`ollama pull gemma3:4b` or `ollama pull qwen3.5:4b`.

## Overriding a default

Every tool accepts a `model` argument - pass the exact tag from `ollama_list_models`:

```
ollama_generate(prompt="...", model="deepseek-v4-pro:cloud")
ollama_translate(text="...", target_lang="German", model="qwen3.5:397b-cloud")
ollama_vision(image_path="/abs/path.png", model="qwen3-vl:235b-instruct-cloud")
```

To change the *baseline* defaults, edit the `model: str = "..."` values at the top of each
`@mcp.tool()` in `server/ollama_mcp.py`, then restart the MCP server. The shipped defaults
(`gemma4:31b-cloud`, `qwen3.5:397b-cloud`, `deepseek-v3.1:671b-cloud`) all map to real tags
in this snapshot.

## Board of advisors roster

`ollama_board` fans a question across a roster (default ~7 models) in parallel and returns
every answer for the orchestrating model to synthesize. Override with a comma-separated
`models` string of exact tags:

```
ollama_board(question="...", models="deepseek-v4-pro:cloud,glm-5.2:cloud,qwen3.5:397b-cloud,gpt-oss:120b-cloud,minimax-m2.7:cloud")
```

- `reduce=False` (default): returns all raw perspectives. Use this inside an agent.
- `reduce=True`: adds a second aggregation pass by 2 models (~120s). Only run outside a
  timeout-bound agent context - it will otherwise exceed the MCP timeout.
- `map_timeout` (default 45s): per-model HTTP timeout in the MAP stage. Mix strong and fast
  models so a slow one does not stall the whole board.

## Local vs cloud - the tradeoff

- **Cloud** (`*-cloud`): free with `ollama signin`, frontier-scale models, needs network,
  prompts leave your machine.
- **Local** (real size): fully offline and private, bounded by your own hardware. Set a local
  model as the default in `server/ollama_mcp.py` if you want the server to never touch the
  network.
