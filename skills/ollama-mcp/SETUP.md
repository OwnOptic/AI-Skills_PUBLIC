# Ollama MCP - Setup Guide

Get the Ollama MCP server running and registered in Claude Code (or any MCP client).
Takes about 10 minutes. Cloud models are free with a signed-in Ollama account; local
models run entirely offline.

---

## 1. Install Ollama

Download and install from [ollama.com/download](https://ollama.com/download), or:

- **macOS**: `brew install ollama`
- **Linux**: `curl -fsSL https://ollama.com/install.sh | sh`
- **Windows**: download the installer from the site.

Start the daemon (the desktop app starts it automatically; otherwise run `ollama serve`).
Verify it is listening:

```bash
curl http://127.0.0.1:11434/api/tags
```

You should get a JSON list of models (empty is fine at this point).

## 2. Sign in for cloud models (free)

The default tools use `*-cloud` models, which run on Ollama's servers at no cost but need a
free account. Create one at [ollama.com](https://ollama.com), then:

```bash
ollama signin
```

Skip this step if you only want **local** models - in that case pull a local model instead
(e.g. `ollama pull llama3.1`) and change the defaults in `server/ollama_mcp.py` to that name.

Check what you have available:

```bash
ollama list
```

In the output, **cloud** models show `0.0GB` and a `:cloud` / `-cloud` tag (they run on
Ollama's servers); **local** models show a real size in GB (pulled to your disk, run offline).
See `reference/models-and-routing.md` for the full current roster and per-task routing.

> Model names drift over time. The server ships one working roster as defaults; if a name
> 404s, run `ollama list` and edit the defaults in `server/ollama_mcp.py` to match.

## 3. Install the Python dependency

The server needs the MCP SDK. Python 3.10+ recommended.

```bash
pip install mcp
```

(Everything else it uses - `urllib`, `json`, `base64`, `asyncio` - is in the standard library.)

## 4. Put the server somewhere stable

Copy `server/ollama_mcp.py` (and optionally `server/ollama_preprocess.py`) to a permanent
location, for example:

- macOS/Linux: `~/mcp-servers/ollama-mcp/ollama_mcp.py`
- Windows: `C:\mcp-servers\ollama-mcp\ollama_mcp.py`

Note the **absolute path** and the **absolute path to your Python interpreter**
(`which python3` / `where python`).

## 5. Register it in Claude Code

### Option A - CLI (simplest)

```bash
claude mcp add ollama --scope user -- /absolute/path/to/python /absolute/path/to/ollama_mcp.py
```

### Option B - edit the MCP config JSON

Add an entry under `mcpServers` in your Claude Code config
(`~/.claude/.mcp.json`, or the project `.mcp.json`):

```json
{
  "mcpServers": {
    "ollama": {
      "command": "C:/path/to/python.exe",
      "args": ["C:/path/to/ollama-mcp/ollama_mcp.py"],
      "timeout": 180
    }
  }
}
```

Use forward slashes even on Windows. The `timeout: 180` gives cloud calls room to finish.

Restart Claude Code (or reload MCP servers) so it picks up the new server.

## 6. Verify

In a Claude Code session, ask it to run `ollama_list_models`. A healthy result lists your
models. Then try a quick generation:

> "Use ollama_generate to write a one-line haiku about MCP servers."

If you get text back, you are done.

---

## Other MCP clients

The server speaks standard stdio MCP, so it also works with Claude Desktop, Cursor, or any
MCP-capable client - just point that client's MCP config at the same
`command` + `args` shown above.

---

## Troubleshooting

| Symptom | Cause | Fix |
|---------|-------|-----|
| `[Ollama error: ...]` / "All models failed" | Daemon not running | Start Ollama (`ollama serve` or the desktop app) |
| Cloud model 404 / unauthorized | Not signed in, or bad model name | `ollama signin`; check `ollama list` and update defaults |
| Server not listed in Claude Code | Config not loaded | Confirm JSON path + syntax, restart the client |
| `ModuleNotFoundError: mcp` | SDK missing in that interpreter | `pip install mcp` into the **same** Python you registered |
| Vision returns "File not found" | Relative path passed | Pass an **absolute** path to the image |
| Calls time out | Heavy model / long prompt | Shorten the prompt; keep `ollama_board` at `reduce=False`; raise `timeout` in config |

## Notes on privacy

Cloud models send your prompt to Ollama's servers. The tools auto-scrub emails and phone
numbers before sending (disable with `pii=False`), but that is **not** full redaction - it
does not catch names, secrets, or confidential content. For anything sensitive, use a local
model or do not route it through Ollama at all.
