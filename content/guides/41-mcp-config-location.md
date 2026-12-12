---
url: https://skillnest.dev/how-to/claude-code-mcp-config-location/
title: "Claude Code MCP Config File Location (.mcp.json, ~/.claude.json)"
description: "Where Claude Code stores MCP servers: local and user scope in ~/.claude.json, project scope in .mcp.json. How scopes work, which wins, and how to move a server."
h1: "Where Claude Code stores MCP server config"
---

# Claude Code MCP config file location

## The short answer
| Scope | File | Who gets it |
| :--- | :--- | :--- |
| **local** (default) | `~/.claude.json`, under the current project's path | You, in this project only |
| **project** | `.mcp.json` in the project root | Everyone who clones the repo (after they approve it) |
| **user** | `~/.claude.json` | You, in every project |

## Choose the scope when you add a server
```bash
claude mcp add --scope local   <name> -- npx -y <package>
claude mcp add --scope project <name> -- npx -y <package>
claude mcp add --scope user    --transport http <name> <url>
```
Without `--scope`, the server is added at **local** scope.

## Which one wins when names clash
Claude Code matches servers by name and uses this order: local, then project, then user, then servers from plugins, then claude.ai connectors. A local entry named `github` hides a project entry with the same name.

## Sharing servers with a team
Commit `.mcp.json`. When a teammate opens the project, Claude Code asks them to approve each project server before it connects; until then it shows as `⏸ Pending approval`. To be asked again after declining, run `claude mcp reset-project-choices`.

Keep secrets out of `.mcp.json`. Reference environment variables instead, for example `"Authorization": "Bearer ${API_TOKEN}"`, and give a default with `${API_TOKEN:-}` if it may be unset.

## Example .mcp.json
```json
{
  "mcpServers": {
    "playwright": {
      "command": "npx",
      "args": ["-y", "@playwright/mcp@latest"]
    },
    "docs": {
      "type": "http",
      "url": "https://code.claude.com/docs/mcp"
    }
  }
}
```
A remote entry needs `"type"`; without it Claude Code skips the server.

## See what is configured
```bash
claude mcp list
claude mcp get <name>
```
Inside a session, `/mcp` shows every server, its status, and lets you disable, reconnect or sign in.

## Related
If a server shows `✘ Failed to connect`, see [MCP server failed to connect](/how-to/claude-code-mcp-failed-to-connect/). Find servers to add on [MCP servers for Claude Code](/mcp/).
