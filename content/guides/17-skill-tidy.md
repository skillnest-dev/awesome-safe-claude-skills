---
url: https://skillnest.dev/skills/skill-tidy/
title: "skill-tidy: Find Duplicate, Broken and Overlapping Claude Code Skills"
description: "Free, read-only Claude Code skill that reports what your installed skills cost in context, which ones overlap or are broken, and which descriptions are too vague to trigger."
h1: "skill-tidy — Tidy Up Your Installed Claude Code Skills"
repo: "skillnest-dev/awesome-safe-claude-skills"
---

# skill-tidy — Tidy Up Your Installed Claude Code Skills

## What skill-tidy Does
Every installed skill adds its name and description to every Claude Code session, so Claude can decide when to use it. After a few months of trying skills, that adds up: two PDF skills fighting over the same request, a skill that never loads because its frontmatter is broken, and descriptions so vague that Claude never picks them.

skill-tidy reads your installed skills and reports:

* **Context cost:** roughly how many tokens of names and descriptions load in every session, and which skills take the most.
* **Broken skills:** missing or invalid frontmatter, names that break the naming rules, descriptions over 1,024 characters, and scripts the instructions mention but that are not there.
* **Overlaps:** pairs of skills that describe the same job, which Claude then reads side by side and tells you which one to keep.
* **Vague descriptions** that do not say when to use the skill.
* **Large folders** and skills not updated on your machine for over a year.

It is **read-only**. It never moves, edits or deletes a skill. If you decide to turn one off, Claude moves it to a folder you can restore from, only after you say yes for that skill, and never touches plugin files.

## Install Command
```bash
npx skills add skillnest-dev/awesome-safe-claude-skills --skill skill-tidy
```
Or as a Claude Code plugin, inside Claude Code:
```text
/plugin marketplace add skillnest-dev/awesome-safe-claude-skills
/plugin install skill-tidy@skillnest
```
Or copy the `skills/skill-tidy` folder from the [GitHub repo](https://github.com/skillnest-dev/awesome-safe-claude-skills/tree/main/skills/skill-tidy) into `~/.claude/skills/`. It needs only Python 3.

## How to Use It
Ask Claude:

* "Tidy up my skills"
* "Which of my skills overlap?"
* "Claude keeps picking the wrong skill. Check my installed skills"

## Example Report
```text
Installed skills: 6 (personal 6)
Always in context: about 156 tokens of names and descriptions, loaded in every session

Broken or misconfigured: 3
  Bad_Name - name should be lowercase letters, digits and hyphens
  nofm - SKILL.md has no frontmatter, so Claude may never load it
  pdf-helper - instructions mention files that are not there: scripts/extract.py

Likely overlap (may trigger on the same requests): 1
  pdf-helper / pdf-tools (60% shared words: documents, extract, files, fill, forms, merge, pdf, tables)
```

## Where It Looks
Personal skills in `~/.claude/skills`, project skills in `./.claude/skills`, and the skills of plugins you have installed. Add any other folder with `--path`.

## When to Use vs. When to Skip
**Use it** when you have more than a handful of skills, when Claude picks the wrong skill or ignores one, or before a clean-up.

**Skip it** if you have two or three skills you wrote yourself and know well.

## Pairs Well With
[vet-skill](/skills/vet-skill/) checks a skill for risky code before you install it, and can scan everything you already have. skill-tidy checks whether those skills are working well together.

## Safety & Permissions Note
skill-tidy only reads files on your machine and sends nothing anywhere. Its own `allowed-tools` is limited to Read, Grep and Glob, so Claude asks before it runs the script.
