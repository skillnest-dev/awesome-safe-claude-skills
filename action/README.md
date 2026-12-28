# SkillNest Skill Scan (GitHub Action)

> Published on GitHub Marketplace as [SkillNest Skill Scan](https://github.com/marketplace/actions/skillnest-skill-scan) (repo [skillnest-dev/skill-scan-action](https://github.com/skillnest-dev/skill-scan-action)). This folder is the source; `scripts/export_action.sh` copies it there for each release.

Scan every agent skill in your repo on each pull request. Any folder with a `SKILL.md` is checked for the patterns that matter before a skill runs on someone's machine:

- remote scripts piped into a shell (`curl … | bash`) and unpinned downloads
- reads of SSH keys, cloud credentials, browser cookies or wallets
- hooks that run commands automatically (`PreToolUse`, `PostToolUse`, `.claude/settings.json`)
- bundled MCP servers and the hosts the code talks to
- plugins and marketplaces your repo installs from (`.claude/settings.json`, `.claude-plugin/marketplace.json`), looked up in the SkillNest.dev scan of 6,500+ public skills

It uses the same rules as the weekly scan behind [skillnest.dev](https://skillnest.dev/safety/), runs on your runner (standard-library Python; nothing about your repo is uploaded), and writes a table to the job summary with inline annotations on the flagged lines.

## Use it

```yaml
# .github/workflows/skill-scan.yml
name: Skill scan
on: [pull_request, push]
jobs:
  scan:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v5
      - uses: skillnest-dev/skill-scan-action@v1
        with:
          path: .          # where to look for SKILL.md folders
          fail-on: high    # high | review | never
          lookup: true     # check installed plugins against SkillNest.dev
```

## Inputs

| Input | Default | Meaning |
|---|---|---|
| `path` | `.` | Folder to search. Every folder containing a `SKILL.md` is scanned, plus repo-level `.mcp.json`, `.claude/settings.json` and plugin hook files. |
| `fail-on` | `high` | Fail the check at this verdict or worse. `review` is stricter; `never` only reports. |
| `lookup` | `true` | Look up plugins and marketplaces named in `.claude/settings.json` and `.claude-plugin/marketplace.json` in the SkillNest.dev scan results. It downloads one public file (`/api/v1/repos.json`) and sends nothing. Set `false` to stay fully offline. |

## Run it locally

```bash
git clone https://github.com/skillnest-dev/awesome-safe-claude-skills
python3 awesome-safe-claude-skills/action/skill_scan.py --path /path/to/your/project
```

Python 3.9 or newer, no packages needed.

## Outputs

`verdict` (worst of `low`, `review`, `high`) and `skills` (how many were scanned).

## Verdicts

- **Low risk**: no risky patterns found.
- **Review first**: nothing malicious, but it does things worth knowing (hooks, MCP servers, remote downloads).
- **High-risk patterns**: matches patterns often seen in malicious code. Read the flagged lines.

A static scan can't prove a skill is safe; it catches the common ways skills go wrong. Found a false positive or a miss? [Open an issue](https://github.com/skillnest-dev/awesome-safe-claude-skills/issues).


For teams: [Guard for Teams](https://skillnest.dev/teams/) adds change alerts and an approved-skills list (waitlist).
