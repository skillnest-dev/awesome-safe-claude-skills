---
url: https://skillnest.dev/how-to/claude-code-mcp-failed-to-connect/
title: "Claude Code MCP Server Failed to Connect: How to Fix It"
description: "Fix '✘ Failed to connect', 'Needs authentication' and timeout errors for MCP servers in Claude Code: read the error, retry, raise MCP_TIMEOUT and fix config."
h1: "Claude Code MCP server failed to connect: how to fix it"
---

# MCP server failed to connect

## Start here: read the actual error
Run this in your terminal:
```bash
claude mcp list
```
Each server shows a status. For `✘ Failed to connect`, Claude Code appends the reason to the line. For one server in detail:
```bash
claude mcp get <name>
```
The reason appears on the `Issue:` line (credential-like text is redacted). Match it to a fix below.

## What each status means
| Status | Meaning | Fix |
| :--- | :--- | :--- |
| `✔ Connected` | Working | Nothing to do |
| `! Needs authentication` | The server answered 401 or 403 | Sign in (see below) |
| `✘ Failed to connect` | Startup or request failed; detail shown | Read the `Issue:` line |
| `✘ Connection error` | Failed with no detail | Check the command or URL by hand |
| `⏸ Pending approval` | A project server in `.mcp.json` you have not approved | Start `claude` and approve it |

## Fix 1: sign in to remote servers
Remote servers that use OAuth show `! Needs authentication`. Inside Claude Code run `/mcp`, pick the server and sign in, or from the shell:
```bash
claude mcp login <name>
```
On a machine without a browser, add `--no-browser` to get a URL you can open elsewhere. If you set an `Authorization` header yourself and the server rejects it, Claude Code reports a failed connection instead of falling back to OAuth: fix the token or remove the header.

## Fix 2: retry after a transient error
Remote (HTTP and SSE) servers already retry their first connection up to three times on 5xx errors, refused connections and timeouts. Local (stdio) servers are not retried. Inside a session, open `/mcp`, pick the server and choose **Reconnect**, or retry everything that failed with:
```text
/mcp reconnect all
```
(`/mcp reconnect all` needs Claude Code v2.1.284 or later.)

## Fix 3: give slow servers more time
Servers that download a package on first start (`npx`, `uvx`, `docker`) can time out. Raise the startup timeout, in milliseconds:
```bash
MCP_TIMEOUT=30000 claude
```
For HTTP and SSE servers this also sets how long Claude Code waits for each response (60,000 ms by default). If tool calls take long, set a per-server `timeout` (at least 1000 ms) in the server's `.mcp.json` entry.

## Fix 4: config mistakes Claude Code reports
* **"has a "url" but no "type""**: a remote entry in `.mcp.json` needs `"type": "http"` (or `"sse"` / `"ws"`). Claude Code skips the server until you add it.
* **Missing environment variable**: a `${VAR}` without a `:-default` produces a warning in `claude mcp list`, and the server starts with the text `${VAR}` unexpanded. Export the variable or add a default like `${API_KEY:-}`.
* **Local server never starts**: run its command yourself (for example `npx -y <package>`). If it fails in your terminal, it fails in Claude Code too: install Node.js or Python, or fix the package name.

## Fix 5: you approved the wrong thing in a project
If you declined a project server from `.mcp.json` and want to be asked again:
```bash
claude mcp reset-project-choices
```

## Still failing? Remove and add it again
```bash
claude mcp remove <name>
claude mcp add --transport http <name> <url>
```
`claude mcp remove` deletes stored OAuth tokens on your machine but does not revoke them; run `claude mcp logout <name>` first if you want them revoked.

## Related
Where these settings are stored: [Claude Code MCP config file locations](/how-to/claude-code-mcp-config-location/). Browse [MCP servers for Claude Code](/mcp/) with ready-to-paste install commands.
