---
url: https://skillnest.dev/skills/obsidian-project-assistant/
title: "Obsidian Project Assistant: Auto-Document Claude Code Projects"
description: "A Claude Code skill and agent that writes your project progress and decisions into an Obsidian vault as you work, sorted by area, with optional git backup. Install."
h1: "Obsidian Project Assistant: Document Projects in Obsidian as You Work"
repo: "ali5ter/obsidian-project-assistant"
---

# Obsidian Project Assistant: Document Projects in Obsidian as You Work

## What it does
Obsidian Project Assistant (ali5ter/obsidian-project-assistant) is a Claude Code skill that triggers an agent to document your technical projects in an Obsidian vault while you work. You stop forgetting what you tried, why you made a decision, and what worked. It is aimed at makers, engineers and tinkerers who work across several kinds of projects.

## Features
* **Auto-documents projects** as you work with Claude Code.
* **Organized by area:** sorts projects into areas such as hardware, software, woodworking or music synthesis.
* **Links related projects** by scoring shared technologies and context.
* **Templates** you can customize, so notes stay consistent.
* **Context-aware:** infers project details from your working directory.
* **Git integration:** optionally commits and pushes the vault to a remote repository as a backup.
* **Cross-project:** works from any directory and updates one central vault.

## Install
Inside Claude Code:
```text
/plugin marketplace add ali5ter/claude-plugins
/plugin install obsidian-project-documentation@ali5ter
```
No cloning or bash scripts needed. A manual install by cloning the repo is also described.

## Things to know
* The agent writes to your vault, and with git integration on it pushes to a remote. Use a private repository for the vault and check what it records before turning auto-push on.
* For general vault work (notes, links, Bases), Obsidian's own [obsidian-skills](/skills/obsidian-skills/) are the official option; this skill is specifically for project logs.

Commands are copied from the project's README; check it for updates before you run them.
