# Configuring MCP Servers

MCP (Model Context Protocol) servers give Claude Code access to the user's tools, data, and local files. Add the ones that match the tools the user named in the interview — not a maximal set.

## Where to write them (surface matters)

- **Local sessions:** `claude mcp add ...` writes to your user config (`~/.claude.json`) and persists on your machine. `--scope user` for personal servers, `--scope project` to share via the repo.
- **Cloud (web) sessions:** a server only persists if it's declared in the repo's **`.mcp.json`** (`--scope project`). `claude mcp add` writing to local user config does **not** carry to the next cloud VM. So for web users, always use `--scope project` (or edit `.mcp.json` directly) and commit it.

```bash
# Scopes: local (default, this project, just you) | project (.mcp.json, shared) | user (~/.claude.json, all your projects)
claude mcp add --scope project ...
```

Precedence when a name/endpoint is defined more than once: local → project → user → plugin → claude.ai connector.

## The `.mcp.json` format

Project-scoped servers live here, at the repo root, and are meant to be committed:

```json
{
  "mcpServers": {
    "filesystem": {
      "command": "npx",
      "args": ["-y", "@modelcontextprotocol/server-filesystem", "${CLAUDE_PROJECT_DIR:-.}/assets"]
    },
    "notion": {
      "type": "http",
      "url": "https://mcp.notion.com/mcp"
    },
    "secure-api": {
      "type": "http",
      "url": "https://api.example.com/mcp",
      "headers": { "Authorization": "Bearer ${MY_API_TOKEN}" }
    }
  }
}
```

Key rules:
- A stdio server has a `command` (+ optional `args`, `env`). A remote server has a `type` (`http`, `sse`, or `ws`) **and** a `url`. An entry with a `url` but no `type` is an error — Claude Code treats it as stdio and skips it.
- `http` is the recommended remote transport. `type: "streamable-http"` is an accepted alias, so config copied from a vendor's docs works unchanged. `sse` is deprecated.
- **Never hard-code secrets.** Use env-var expansion (`${VAR}` or `${VAR:-default}`) in `command`, `args`, `env`, `url`, and `headers`. Tell the user which variables they must set (locally in their shell, in the cloud environment's variables — remembering that env isn't a secrets store).
- For local stdio servers that need the project root, use `${CLAUDE_PROJECT_DIR:-.}` (the `:-.` default is required in project/user `.mcp.json` because the variable is set in the server's env, not Claude Code's).

## The filesystem server (offer to most users)

Gives Claude read/write access to a specific directory of the user's assets. Scope it narrowly to a directory the user approves — never the whole home directory.

```bash
# Add filesystem access to an assets directory, shared via .mcp.json:
claude mcp add --scope project --transport stdio filesystem \
  -- npx -y @modelcontextprotocol/server-filesystem "${CLAUDE_PROJECT_DIR:-.}/assets"
```

Note the `--` separating Claude's own flags from the command that runs the server. Confirm the target directory with the user first.

## Add a remote (HTTP) connector

```bash
# Basic remote server:
claude mcp add --scope project --transport http notion https://mcp.notion.com/mcp

# With a bearer token (prefer an env var over a literal):
claude mcp add --scope project --transport http secure-api https://api.example.com/mcp \
  --header "Authorization: Bearer ${MY_API_TOKEN}"
```

Remote servers that require OAuth: after adding, the user runs `/mcp` inside Claude Code to authenticate in the browser. Explain this — you can add the server, but only the user can complete the OAuth handshake. On the web, claude.ai connectors are provisioned by the host and routed through Anthropic's servers, so they work without adding hosts to the network allowlist; manage those from claude.ai org settings.

## Recommended servers by tool (map interview answers → servers)

Only add what the user actually uses. Vendor URLs change — confirm the current endpoint from the vendor's MCP docs before committing.

| Tool the user named | Server type | How to add |
| --- | --- | --- |
| Local files / a docs folder | Filesystem (stdio) | `@modelcontextprotocol/server-filesystem <dir>` (see above) |
| GitHub | Built-in in cloud sessions; remote/stdio locally | Cloud web already has GitHub tools. Locally, add the GitHub MCP server per its docs. |
| Notion | Remote HTTP | `claude mcp add --scope project --transport http notion https://mcp.notion.com/mcp` |
| Slack | Remote HTTP (claude.ai connector on web) | Add per vendor docs / enable the connector on claude.ai |
| Figma | Remote HTTP | Add per Figma's MCP docs |
| Sentry | Remote HTTP | Add per Sentry's MCP docs |
| A SQL database (Postgres/MySQL) | stdio server pointed at a connection string (via env var) | Use the relevant DB MCP server; pass the DSN as `${DATABASE_URL}` |
| Linear / Jira | Remote HTTP | Add per vendor docs |

For any tool without an off-the-shelf server, this is exactly what `mcp-builder` is for — offer to build one.

## Managing and verifying

```bash
claude mcp list          # all configured servers (⏸ Pending approval = needs interactive approval)
claude mcp get <name>    # details / status for one server
claude mcp remove <name> # remove
```

Inside a session, `/mcp` shows connection status, tool counts, and drives OAuth. Project-scoped servers from `.mcp.json` prompt for approval before first use (security). Show the user the final `.mcp.json`, explain the approval step, and commit it.

## Guardrails

- Trust before connecting: a server that fetches external content is a prompt-injection surface. Only add servers the user trusts.
- Scope filesystem access to the minimum directory needed.
- No secrets in committed files — env vars only, and name the ones the user must provide.
