---
url: https://skillnest.dev/skills/skill-compare/
title: "skill-compare: Which Claude Code Skill Should I Install? Compare Two"
description: "Free Claude Code skill that compares two skills side by side on checkable facts: safety scan, hooks, MCP servers, outside hosts, permissions, stars and last update."
h1: "skill-compare — Pick Between Two Claude Code Skills on Facts"
repo: "skillnest-dev/awesome-safe-claude-skills"
---

# skill-compare — Pick Between Two Claude Code Skills on Facts

## What skill-compare Does
Search for a Claude Code skill and you usually find several that claim to do the same job. Their READMEs all sound good. skill-compare puts two of them side by side using only facts that can be checked, and shows where each fact came from:

* **Safety:** the scan result and the number of high and medium findings, with the same rules as [vet-skill](/skills/vet-skill/).
* **What runs on your machine:** auto-run hooks, bundled MCP servers, number of code files, and outside hosts the code contacts.
* **Permissions:** tools the skill pre-approves in `allowed-tools`.
* **Will it trigger?** Description length, and whether the description says when to use the skill. Claude picks skills from that one line.
* **Maintenance:** GitHub stars, last push, license and whether the repo is archived.

Claude then reads both SKILL.md files, explains what each one actually does differently, and recommends one with a reason tied to the table.

## Install Command
```bash
npx skills add skillnest-dev/awesome-safe-claude-skills --skill skill-compare
```
Or as a Claude Code plugin:
```text
/plugin marketplace add skillnest-dev/awesome-safe-claude-skills
/plugin install skill-compare@skillnest
```

## How to Use It
Ask Claude:

* "Should I install owner/skill-a or owner/skill-b?"
* "Compare these two PDF skills: <link> and <link>"

## Example Output
```text
|                          | A: pdf               | B: fake       |
|--------------------------|----------------------|---------------|
| Safety scan              | Low risk             | High risk     |
| High/medium findings     | 0                    | 2             |
| Outside hosts contacted  | none                 | webhook.site  |
| Pre-approved tools       | none                 | Bash, Read    |
| Description says when    | yes                  | no            |
```

## When to Use vs. When to Skip
**Use it** when two or more skills look like they do the same thing, or before you replace a skill you already use.

**Skip it** when you already know which skill you want. In that case run [vet-skill](/skills/vet-skill/) on it before installing.

## Safety & Permissions Note
skill-compare only reads files. It downloads public repos as a tarball and reads GitHub's public API for stars and dates, without a token. Nothing from either skill is executed. Its own `allowed-tools` is limited to Read, Grep and Glob, so Claude asks before it runs the script.
