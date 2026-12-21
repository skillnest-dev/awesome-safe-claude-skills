# SkillNest Skill Scan (GitHub Action)

Scan every agent skill in your repo on each pull request. Any folder with a `SKILL.md` is checked for the patterns that matter before a skill runs on someone's machine:

- remote scripts piped into a shell (`curl … | bash`) and unpinned downloads
- reads of SSH keys, cloud credentials, browser cookies or wallets
- hooks that run commands automatically (`PreToolUse`, `PostToolUse`, `.claude/settings.json`)
- bundled MCP servers and the hosts the code talks to

It uses the same rules as the weekly scan behind [skillnest.dev](https://skillnest.dev/safety/), runs offline on the runner (standard-library Python, nothing uploaded), and writes a table to the job summary with inline annotations on the flagged lines.

## Use it

```yaml
# .github/workflows/skill-scan.yml
name: Skill scan
on: [pull_request, push]
jobs:
  scan:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: skillnest-dev/awesome-safe-claude-skills/action@main
        with:
          path: .          # where to look for SKILL.md folders
          fail-on: high    # high | review | never
```

## Inputs

| Input | Default | Meaning |
|---|---|---|
| `path` | `.` | Folder to search. Every folder containing a `SKILL.md` is scanned, plus repo-level `.mcp.json`, `.claude/settings.json` and plugin hook files. |
| `fail-on` | `high` | Fail the check at this verdict or worse. `review` is stricter; `never` only reports. |

## Outputs

`verdict` (worst of `low`, `review`, `high`) and `skills` (how many were scanned).

## Verdicts

- **Low risk**: no risky patterns found.
- **Review first**: nothing malicious, but it does things worth knowing (hooks, MCP servers, remote downloads).
- **High-risk patterns**: matches patterns often seen in malicious code. Read the flagged lines.

A static scan can't prove a skill is safe; it catches the common ways skills go wrong. Found a false positive or a miss? [Open an issue](https://github.com/skillnest-dev/awesome-safe-claude-skills/issues).
