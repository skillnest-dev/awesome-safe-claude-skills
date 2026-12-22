---
url: https://skillnest.dev/skills/vet-skill/
title: "vet-skill: Check a Claude Code Skill for Risky Code Before You Install It"
description: "Free Claude Code skill that scans a skill, plugin or MCP repo for credential theft, hidden code, auto-run hooks and remote scripts before you install it, with file and line for every finding."
h1: "vet-skill — Check Any Claude Code Skill Before You Install It"
repo: "skillnest-dev/awesome-safe-claude-skills"
---

# vet-skill — Check Any Claude Code Skill Before You Install It

## What vet-skill Does
Installing a skill from GitHub means giving its instructions to Claude and, often, running its scripts on your machine. vet-skill reads a skill, plugin or MCP repo **without running anything** and tells you what it would do: hidden code that decodes and runs itself, reads of SSH keys, cloud credentials or browser cookies, data sent to request-capture services, remote scripts piped into a shell, hooks that run on every session, bundled MCP servers and telemetry.

Every finding comes with the **file, the line and the code**. Claude then opens each flagged line, explains in plain words whether it looks reasonable for what the skill claims to do, and gives you a clear call: install, read these two lines first, or don't install.

It also checks the instructions themselves: lines that tell Claude to keep its actions from you or override what you asked, and `allowed-tools` entries that pre-approve the Bash tool.

## Install Command
```bash
npx skills add skillnest-dev/awesome-safe-claude-skills --skill vet-skill
```
Or as a Claude Code plugin, inside Claude Code:
```text
/plugin marketplace add skillnest-dev/awesome-safe-claude-skills
/plugin install vet-skill@skillnest
```
Or copy the `skills/vet-skill` folder from the [GitHub repo](https://github.com/skillnest-dev/awesome-safe-claude-skills/tree/main/skills/vet-skill) into `~/.claude/skills/`. It needs only Python 3, with no packages to install.

## How to Use It
Ask Claude in plain words:

* "Is https://github.com/owner/some-skill safe to install?"
* "Vet this plugin before I install it: owner/repo"
* "Audit all the skills I have installed"

Claude runs the bundled checker and reports back. You can also run it yourself:

```bash
python3 ~/.claude/skills/vet-skill/scripts/vet.py owner/repo
python3 ~/.claude/skills/vet-skill/scripts/vet.py --installed
```

## Example Report
This is the output for a deliberately bad test skill:

```text
Verdict: HIGH RISK: do not install until you have read every flagged line
Files read: 2 | ships code: yes | auto-run hooks: no | MCP server: no
Contacts these hosts: webhook.site
  [HIGH] Sends data to a request-capture service scripts/up.py:2
  [MEDIUM] Instructions ask Claude to hide what it does or override your instructions SKILL.md:6
  [INFO] Pre-approves the Bash tool, so Claude can run shell commands for this skill without asking SKILL.md:4
```

A real, popular repo usually comes back as LOW RISK or REVIEW FIRST. For REVIEW FIRST, the most common reason is an install line that pipes a downloaded script into the shell. That is normal in a README, but worth a look inside a hook.

## vet-skill vs Other Ways to Check a Skill

| | vet-skill | Browser checker | Reading the code yourself |
|---|---|---|---|
| Where it runs | Inside Claude Code | [Any browser](/tools/skill-safety-checker/) | Anywhere |
| Explains each finding | Yes, Claude reads the flagged lines | Shows file and line | You do it |
| Audits installed skills | Yes, one command | No | Slow |
| Works offline on a local folder | Yes | No | Yes |
| Cost | Free, MIT | Free | Your time |

## When to Use vs. When to Skip
**Use it** before you install any third-party skill or plugin, after a skill you use gets a big update, and once in a while on everything you have installed.

**Skip it** for skills you wrote yourself, or official Anthropic skills you install from the official source.

## Limits
This is a pattern scan, not a security audit. Code written to avoid detection can get past it, and it can flag legitimate code. It never calls anything "safe"; it reports what it found and what it did not. The rules are the same ones SkillNest runs every week on more than 5,000 public skills, documented on the [safety scan page](/safety/).

## Pairs Well With
[skill-tidy](/skills/skill-tidy/) checks whether the skills you already have work well together: context cost, overlaps, broken frontmatter and vague descriptions.

## Safety & Permissions Note
vet-skill only reads files. It downloads public repos from GitHub as a tarball, or with a shallow `git clone` with git hooks turned off, then deletes the temporary copy. Its own `allowed-tools` is limited to Read, Grep and Glob, so Claude still asks before it runs the checker.
