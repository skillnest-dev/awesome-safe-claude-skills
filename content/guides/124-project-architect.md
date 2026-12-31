---
url: https://skillnest.dev/skills/project-architect/
title: "Project Architect (Claude Code): What It Changes in Settings"
description: "Project Architect plans work in phases and runs each task in a fresh context. Its installer also turns auto-compact off and adds 12 hooks. What changes and how to undo it."
h1: "Project Architect: A Planning Workflow for Claude Code, and the Settings It Changes"
repo: "Druthulu/ProjectArchitect"
---

# Project Architect: A Planning Workflow for Claude Code, and the Settings It Changes

## What it does
Project Architect (Druthulu/ProjectArchitect, version 3.39) turns Claude Code into a planner plus an orchestrator. You talk in a plain `claude` session; it drafts a roadmap of phases with you, then a plan for each phase, and once you approve a plan its own Claude Code plugin (the "mod") runs the tasks one by one, each in a fresh context, stopping at the decisions that are yours. It also keeps a local usage ledger that prices every request and shows your pace in the status line. It runs in a terminal only and needs Claude Code 2.1.354 or newer, Python 3.12+ and git. The license is the author's own ("all rights reserved"), not an open-source license.

## Why it turns auto-compact off
This is by design, not a hidden trick: the project's rule is that "nothing is compacted", because each task is meant to start in a fresh context instead. The catch is that the change reaches beyond Project Architect. A user on r/ClaudeCode found one of their orchestrator sessions at about 850K tokens of context after installing it, and auto-compact would not come back on, because the project's settings file kept overriding it.

## What the installer changes
According to its INSTALL.md, the per-machine installer backs up `~/.claude/settings.json` to `settings.json.bak-<date>` and then merges in:

* its plugin registration (`extraKnownMarketplaces.pa3`, `pa@pa3` and `pa-watch@pa3`);
* twelve hooks and its status line;
* the Task tools turned off;
* only where you haven't set them yourself: longer bash timeouts, **auto-compact off**, commit and PR attribution off, notifications and Remote Control on.

The per-repository step writes the project's `.claude/settings.json` too, including permissions `defaultMode: auto` and **auto-compact off**, and links Claude Code's memory folder for that project into the repo. Project settings override your user settings, so turning auto-compact back on in one place may not be enough.

## Before you install
* Run the installer with `--dry-run` first to preview it (the install script passes the flag through to its Python installer).
* Note your current settings: `cat ~/.claude/settings.json`, and `/config` inside Claude Code.
* `defaultMode: auto` lets Claude act without asking for each tool call in that project. Decide if that's what you want.

## How to undo it
The project's uninstall steps: restore the newest `~/.claude/settings.json.bak-<date>` (or remove its entries by hand), delete `~/.claude/pa3/` and `~/.claude/pa3-src/`, and in each repository `git revert` the install commit or delete the installed files, then remove the memory link under `~/.claude/projects/<project>/`. Afterwards check `.claude/settings.json` in each project for `autoCompactEnabled: false`.

## Safety scan
Our scan flags it for review: it installs hooks that run automatically and it changes Claude Code's settings, including auto-compact. Neither is hidden; both are documented. Check the details below before installing.
