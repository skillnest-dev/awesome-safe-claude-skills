# SkillNest.dev MCP server

Ask your coding agent to find Claude Code skills that passed a safety scan, see what a skill does on your machine, and get its install command. Data comes from [SkillNest.dev](https://skillnest.dev/), which scans every listed skill and rechecks it weekly.

## Tools

| Tool | What it does |
|---|---|
| `search_skills` | Find skills for a task. Returns only skills whose scan found no risky patterns (Low risk), unless you ask for flagged ones too. |
| `get_skill` | One skill's repo, license, last commit, safety scan result (scripts, hooks, MCP servers, outside hosts, flagged patterns) and install commands. |
| `check_repo` | Look up any GitHub repo (`owner/repo` or a github.com link) before installing a skill someone sent you. |

Try asking: *"Find a safe skill for making slides"*, *"Is github.com/obra/superpowers safe to install?"*

## Install

**Claude Code**

```bash
claude mcp add skillnest -- npx -y skillnest-mcp
```

**Cursor, Claude Desktop, Windsurf and other MCP clients**: add to the client's MCP config:

```json
{
  "mcpServers": {
    "skillnest": { "command": "npx", "args": ["-y", "skillnest-mcp"] }
  }
}
```

Needs Node.js 18 or newer.

## Privacy and safety

- Read-only. It downloads SkillNest.dev's public JSON files from `skillnest.dev/api/v1/` and nothing else.
- It never runs commands, installs anything or writes files. Install commands are shown to you, not executed.
- No accounts, no tracking. Your queries are not sent anywhere except as a download of the public index, which is searched on your machine.

The scan is automated pattern matching, not a security audit: it can miss things and can flag harmless code. Read a skill's scripts before installing it.

## License

MIT
