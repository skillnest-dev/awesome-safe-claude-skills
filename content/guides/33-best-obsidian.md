---
url: https://skillnest.dev/best/obsidian/
title: "Obsidian Second Brain with Claude Code: Setup Guide (2026)"
description: "Build an Obsidian second brain with Claude Code: the official Obsidian skills, claude-obsidian, Claudian and obsidian-second-brain compared, with install steps."
h1: "How to build an Obsidian second brain with Claude Code"
---

# Obsidian second brain with Claude Code

## Why Claude Code fits Obsidian
An Obsidian vault is a folder of Markdown files, and Claude Code works on folders of files. Point Claude Code at your vault and it can read notes, write new ones, add links and tidy folders, with no export or API in between. The skills below teach it Obsidian's own formats and a filing method, so the notes it writes look like yours instead of generic Markdown.

## The four tools worth knowing
| Tool | What it is | Best for |
| :--- | :--- | :--- |
| [Obsidian Skills](/skills/obsidian-skills/) (`obsidianmd/obsidian-skills`) | Official skills from the Obsidian team | Correct wikilinks, callouts, properties, Bases and Canvas files |
| [claude-obsidian](/skills/claude-obsidian/) (`AgriciDaniel/claude-obsidian`) | A Claude Code plugin that turns sources into a linked, cited wiki | Capturing articles and papers into a knowledge base |
| [Claudian](/skills/claudian/) (`YishenTu/claudian`) | An Obsidian plugin that puts Claude Code in a sidebar inside Obsidian | Working with the agent without leaving Obsidian |
| [Obsidian Second Brain](/skills/obsidian-second-brain/) (`eugeniughelbur/obsidian-second-brain`) | Persistent memory for Claude Code and other agents, stored in your vault | Letting the agent remember project context between sessions |

## Step 1: Teach Claude Obsidian's formats
The official skills cover Obsidian Flavored Markdown (wikilinks, embeds, callouts, properties), Bases (`.base`), JSON Canvas (`.canvas`), the Obsidian CLI, and `defuddle`, which turns web pages into clean Markdown.
```bash
claude plugin marketplace add obsidianmd/obsidian-skills
claude plugin install obsidian@obsidian-skills
```

## Step 2: Pick how notes get in
**From sources (articles, papers, transcripts):** claude-obsidian keeps originals in `inbox/`, writes linked pages with citations, answers questions from your notes, and runs a health check for dead links and orphan pages.
```bash
claude plugin marketplace add AgriciDaniel/claude-obsidian
claude plugin install claude-obsidian@agricidaniel-claude-obsidian
```
It needs Python 3.11 or newer; on Windows the author recommends WSL for anything that writes to the vault.

**From your coding sessions:** Obsidian Second Brain stores what the agent learns about your projects as plain Markdown in the vault:
```bash
/plugin marketplace add eugeniughelbur/obsidian-second-brain
/plugin install obsidian-second-brain@obsidian-second-brain
```
Then set `OBSIDIAN_VAULT_PATH` in the `env` section of `~/.claude/settings.json` and restart Claude Code.

## Step 3 (optional): Use Claude inside Obsidian
Claudian embeds Claude Code (or Codex, OpenCode and others) in an Obsidian sidebar, with inline edits shown as a word-level diff and `@` mentions for notes. Install it from Obsidian: Settings → Community plugins → Browse → "Claudian". It needs Obsidian 1.13 or later and works on desktop only.

## A simple daily workflow
1. Save links and PDFs to `inbox/` during the day.
2. In the evening, ask Claude to ingest the inbox into linked notes.
3. Ask questions of the vault instead of searching by hand: "what did I save about pricing pages?"
4. Once a week, run a health check for broken links and orphan notes.

## Keep your vault safe
These tools write to your vault. Put the vault under Git or keep a backup before the first run, and start with one test folder. Read each skill's safety scan on its SkillNest.dev page before installing.

## FAQ
**Do I need Claude Code, or does Claude.ai work?**
These tools are built for Claude Code (and other coding agents) because they read and write files in the vault. Claudian runs those agents from inside Obsidian.

**Is the Obsidian Skills repo official?**
Yes, it is published by the Obsidian team under `obsidianmd`.

**Will Claude rename or delete my notes?**
Only if you ask. claude-obsidian plans changes and applies them as one transaction, and it keeps source files in `inbox/` untouched.
