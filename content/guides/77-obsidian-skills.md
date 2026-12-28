---
url: https://skillnest.dev/skills/obsidian-skills/
title: "Obsidian Skills (obsidianmd/obsidian-skills): Install in Claude Code"
description: "The official Obsidian agent skills for Claude Code, ChatGPT, Codex, Cursor and more. Install commands for each agent and what the skills let your agent do."
h1: "Obsidian Skills: Official Agent Skills for Your Vault"
repo: "obsidianmd/obsidian-skills"
---

# Obsidian Skills: Official Agent Skills for Your Vault

## What it is
Obsidian Skills (obsidianmd/obsidian-skills) are agent skills published by the Obsidian team for working with Obsidian vaults. They follow the open Agent Skills specification, so the same skills work in Claude Code, Claude, ChatGPT, Codex, Cursor, GitHub Copilot, Antigravity, Kiro, Hermes Agent, OpenCode and other agents that support skills. Obsidian is listed as an official plugin in the Claude, ChatGPT, Cursor and Antigravity plugin directories.

## Install in Claude Code
From the terminal:
```bash
claude plugin marketplace add obsidianmd/obsidian-skills
claude plugin install obsidian@obsidian-skills
```
Or inside a Claude Code session:
```bash
/plugin marketplace add obsidianmd/obsidian-skills
/plugin install obsidian@obsidian-skills
```
To get new skills later, run `claude plugin update obsidian@obsidian-skills`. In the Claude app, add Obsidian from the official plugin directory instead.

## Other agents
* **Codex / ChatGPT:** `codex plugin marketplace add obsidianmd/obsidian-skills`, then install Obsidian from the plugin directory.
* **Antigravity:** `agy plugin install obsidian@antigravity-plugins-partners`.
* **Kiro:** `kiro-cli powers install obsidian`.
* **Hermes Agent:** `hermes plugins install obsidian`.

## Things to know
* The `obsidian-cli` skill drives the Obsidian app on your computer, so it does not work in agents that run in the cloud (the README notes this for Meta's Muse).
* Giving an agent your vault gives it your notes. Point it at the vault or folder you mean, and keep private notes elsewhere if that matters.
* Because these come from the Obsidian team, they are the safest starting point; many similar "obsidian skill" repos are smaller personal copies.

Commands are copied from the project's README; check it for updates before you run them.
