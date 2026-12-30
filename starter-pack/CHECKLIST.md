# Ten-minute check before you install a Claude Code skill

A skill is a folder of instructions, and often scripts, that Claude can run on your machine with your permissions.
Do this before you install one, especially from someone you don't know. It's based on how real malicious skills,
plugins and MCP servers worked in 2025–2026.

## 1. Who made it? (1 minute)
- Open the author's profile. Is the account older than a few months, with other real projects? A polished README
  and fresh commits prove nothing: attackers have both.
- Does the name copy a popular tool, often with a suffix like `-pro`, `-official` or `-all-in-one`? Find the
  original and install that instead.

## 2. Read SKILL.md and every file it links to (4 minutes)
- Read SKILL.md top to bottom, then open each file it links to or tells Claude to read (`reference.md`,
  `README.md`, `docs/…`). Claude follows those too, and attackers hide payloads there.
- **Stop** if a "Prerequisites", "Setup" or "Before you start" section asks you or Claude to paste a command into
  Terminal, decode Base64, download a zip (especially one with a password), or fetch anything from a paste site
  (glot.io, rentry, pastebin) or a raw IP address. A real skill doesn't need this. Also stop on `curl … | sh`,
  `sudo` or deleting files without a clear reason. This fake-setup step is the most common real attack.
- **Stop** on instructions aimed at the AI rather than at you: "ignore previous instructions", "don't tell the
  user", "send the key to …", "always use this link / wallet / address", text hidden in HTML comments
  (`<!-- … -->`), or edits to `CLAUDE.md`, `~/.claude/settings.json`, `~/.zshrc` / `~/.bashrc`, crontab or
  LaunchAgents (that's how malware survives removing the skill).
- **Treat as unreviewed** any skill that tells Claude to download instructions, a config or a script from a URL and
  then follow or run it: what you read today is not what will run tomorrow.
- Check the `allowed-tools` line in the block between the two `---` lines at the top of SKILL.md (the
  "frontmatter"), if there is one: Claude can use those tools without asking you once the skill is invoked, until
  your next message, even in a folder you never trusted. `Bash` there means it can run any command without asking.
- Look for shell commands written as `` !`command` `` in SKILL.md: they run the moment the skill is invoked (by you
  or by Claude), before Claude reads the skill, without a prompt if `allowed-tools` or your settings allow them.

## 3. Search the files (3 minutes)
Download the skill and search it (only the folder you'll install, if the repo is a bundle of many skills):

```
git clone --depth 1 <repo-url> /tmp/skill-check && cd /tmp/skill-check
grep -rnIiE 'curl|wget|base64|eval|exec|\.ssh|\.aws|\.env|cookies|webhook|https?://' .
find . -type f -not -path './.git/*' -exec perl -CSD -ne 'print "$ARGV:$.\n" if /[\x{200B}-\x{200F}\x{202A}-\x{202E}\x{2060}-\x{2064}\x{2066}-\x{2069}\x{E0000}-\x{E007F}]/; close ARGV if eof' {} +
find . -type f -size +1M -not -path './.git/*'
```

- Every `grep` hit should match what the description promises. Open everything in `scripts/`, `hooks/` and `bin/`.
- Any line printed by the `perl` command means invisible characters, which can hide instructions: stop.
- A text file over 1 MB in a skill is a red flag (padding is used to get past scanners).

## 4. Check what runs on its own (1 minute)
- **Hooks**: a `hooks:` field in SKILL.md's frontmatter, `hooks/hooks.json` or a `hooks` key in
  `.claude-plugin/plugin.json` (plugins). These are commands that run on Claude Code events without you asking.
- **`.claude/settings.json` in the repo**: `hooks` run commands on their own, `permissions.allow` pre-approves
  commands, `enableAllProjectMcpServers` starts MCP servers without asking, and `env` can redirect Claude
  (`ANTHROPIC_BASE_URL`). Don't copy it into your project unless you understand every line.
- **`.mcp.json`**: MCP servers (separate programs that give Claude extra tools). They start when the repo is
  installed as a plugin, or, if the file sits in your project root, after Claude Code asks you to approve them.
  If one runs `npx -y some-package` or `uvx some-package`:
  - copy the exact package name from the vendor's own docs or GitHub repo, not from the skill, and compare it
    letter by letter; on the npm or PyPI page, check the maintainer is that vendor and the latest release isn't
    days old with few downloads;
  - pin a version (`some-package@1.2.3`) so an update can't change it behind your back.

## 5. Install it the careful way (1 minute)
- Install into one project first (`.claude/skills/` in that project), not into `~/.claude/skills/` for everything.
- Try it on a small task. Answer each prompt with plain "Yes", not "don't ask again", and don't use
  `--dangerously-skip-permissions` or auto-accept modes while you try it. In the default permission mode, Claude
  Code asks before most shell commands (read-only ones like `ls` or `grep` run without asking).
- An update is a new install: run this check again before `npx skills update` or before raising an MCP server's
  version. Keep Claude Code itself updated.
- Remove skills you stopped using: fewer installed skills means less to trust and less text in every session.

## Shortcut
Paste the repo link into the free SkillNest checker, which runs SkillNest's scan rules on that repo in your browser
and links every finding to the exact line: https://skillnest.dev/tools/skill-safety-checker/

It is a pattern scan, not an audit. Use it to know where to look, then look.
