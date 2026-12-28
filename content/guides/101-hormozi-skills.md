---
url: https://skillnest.dev/skills/hormozi-skills/
title: "hormozi-skills: Build a Sellable Offer with Claude Code"
description: "hormozi-skills turns a business idea into a full offer with Alex Hormozi's frameworks: market research, offer, pricing, pitch, hooks and landing page copy. Install."
h1: "hormozi-skills: Turn a Business Idea into a Complete Offer"
repo: "alexsmedile/hormozi-skills"
---

# hormozi-skills: Turn a Business Idea into a Complete Offer

## What it does
hormozi-skills (alexsmedile/hormozi-skills, MIT) is a skill library for coding agents built on Alex Hormozi's offer frameworks. Describe your business, and in one session it writes a complete offer system to files: market research, the offer structure, pricing, the pitch, hooks and landing page copy. It is made of one orchestrator, five specialized subagents and 17 skills, producing 11 output files.

## The problem it targets
Most founders, coaches and consultants write vague offers ("I help people grow their business"), price too low to be taken seriously or too high without justification, or skip the sales layer entirely: no hooks, no pitch, no landing page. The library walks through each layer in order so the pieces fit together.

## Install
Claude Code:
```bash
/plugin marketplace add alexsmedile/hormozi-skills
/plugin install hormozi-skills@hormozi-skills
```
Then invoke the `hormozi-orchestrator` agent, or one skill on its own. Codex: `codex plugin install https://github.com/alexsmedile/hormozi-skills`. You can also clone the repo and copy the skills and agents into your Claude config.

## Tips
* Give it real inputs: who buys, what they pay today, what result they want. Generic inputs produce generic offers.
* Treat the market research as a starting list to verify, not as facts; check competitor prices yourself.
* The project uses Hormozi's published frameworks but is not made or endorsed by him.

Commands are copied from the project's README; check it for updates before you run them.
