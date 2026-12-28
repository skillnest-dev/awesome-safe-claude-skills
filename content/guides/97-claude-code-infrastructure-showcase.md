---
url: https://skillnest.dev/skills/claude-code-infrastructure-showcase/
title: "Claude Code Infrastructure Showcase: Auto-Activating Skills"
description: "A reference library of production-tested Claude Code infrastructure: skills that activate on their own through hooks and skill-rules.json, agents and dev docs."
h1: "Claude Code Infrastructure Showcase: Make Skills Activate Automatically"
repo: "diet103/claude-code-infrastructure-showcase"
---

# Claude Code Infrastructure Showcase: Make Skills Activate Automatically

## What it is
claude-code-infrastructure-showcase (diet103) is a curated reference library built from six months of using Claude Code on a complex TypeScript microservices project. It solves a common complaint: **skills don't activate automatically.** It is not a working app; you copy what you need into your own projects, which the README says takes 15 to 30 minutes.

## Three terms that cover most of it
* **Skill:** a Markdown guide with patterns, conventions and examples that Claude loads when relevant.
* **Hook:** a script Claude Code runs at key moments, such as every prompt or before and after edits.
* **skill-rules.json:** the config that tells the hooks which prompts and files should trigger which skills.

## What's inside
* auto-activating skills through hooks;
* a modular skill pattern with a 500-line rule and progressive disclosure, so skills stay small;
* specialized agents for complex tasks;
* a dev docs system that survives context resets;
* examples built on a generic blog domain.

## Requirements and setup
Node.js 18+ (20+ recommended), macOS, Linux or WSL2 (the hooks are bash scripts), and `jq` only for the optional Stop hooks. The setup wizard is the recommended path:
```bash
git clone https://github.com/diet103/claude-code-infrastructure-showcase.git
cd claude-code-infrastructure-showcase
npx tsx setup.ts ~/my-project
```
Add `--yes` to skip prompts. The first `npx tsx` run may ask to install tsx.

## Caution
Hooks that run on every prompt add work to every turn and can see what you type. Read the hook scripts, keep skill-rules.json narrow, and start with one or two skills before wiring in the whole library.

Commands are copied from the project's README; check it for updates before you run them.
