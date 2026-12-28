---
url: https://skillnest.dev/skills/pm-skills/
title: "PM Skills Marketplace (phuryn/pm-skills): 72 Product Manager Skills"
description: "PM Skills Marketplace gives Claude Code 72 product management skills and 42 workflows: discovery, PRDs, strategy, launches, metrics. Install commands and how it works."
h1: "PM Skills Marketplace: Product Management Skills for Claude Code"
repo: "phuryn/pm-skills"
---

# PM Skills Marketplace: Product Management Skills for Claude Code

## What it is
PM Skills Marketplace (phuryn/pm-skills) packs 72 product management skills and 42 chained workflows into 9 plugins for Claude Code and Cowork. Each skill encodes a known PM framework (discovery, assumption mapping, prioritization, strategy) and walks you through it step by step, drawing on the methods of Teresa Torres, Marty Cagan and Alberto Savoia. The skills also work in other AI assistants.

## Where to start
* New idea: `/discover`
* Strategy: `/strategy`
* A PRD: `/write-prd`
* A launch plan: `/plan-launch`
* Metrics: `/north-star`

## How it works
* **Skills** load automatically when relevant. To force one, call it as `/plugin-name:skill-name`.
* **Commands** chain skills into a full workflow. For example `/discover` runs brainstorm-ideas, identify-assumptions, prioritize-assumptions and brainstorm-experiments in order, then suggests the next command.
* **Plugins** group skills and commands by domain; installing the marketplace gives you all nine.

## Install in Claude Code
```bash
claude plugin marketplace add phuryn/pm-skills
claude plugin install pm-toolkit@pm-skills
claude plugin install pm-product-discovery@pm-skills
claude plugin install pm-product-strategy@pm-skills
```
Other plugins follow the same pattern: pm-market-research, pm-data-analytics, pm-marketing-growth, pm-go-to-market and pm-execution. In Cowork, add the marketplace from GitHub under Customize, Browse plugins.

## Tips
Install only the plugins you need; nine plugins of auto-loading skills add a lot to Claude's context. The output is a structured draft, so check market facts and numbers before sharing a PRD or strategy.

Commands are copied from the project's README; check it for updates before you run them.
