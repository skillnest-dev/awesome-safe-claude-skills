---
url: https://skillnest.dev/skills/100x-engineer-skill/
title: "100x Engineer Skill: Make Your Coding Agent Finish the Job"
description: "100x is a skill by a former Cursor engineer that makes your coding agent prove a feature works before it says done. What /100x-cook does and how to install."
h1: "100x Engineer Skill: Make Claude Code Prove It Is Done"
repo: "DeadInternetStudios/100x-engineer-skill"
---

# 100x Engineer Skill: Make Claude Code Prove It Is Done

## What it does
100x (DeadInternetStudios/100x-engineer-skill, MIT) is a skill for the coding agent you already use. It builds what you asked for, uses it the way you would, and does not say done until it can show you. It is an evolution of Lauren Tan's pstack, made by a former Cursor engineer.

## Features
* **`/100x-cook`:** give it one sentence, such as a booking app for a barbershop, and it works out what a finished app needs, including the parts you did not ask for.
* **A separate judge:** another agent tries to break the result; 100x fixes what it finds and brings in a fresh judge, round after round, until one says it is ready to ship.
* **Works across agents:** Claude Code, Cursor, Codex, Pi, OpenCode, Grok and other apps that load SKILL.md skills; it needs Node.js 22 or newer.
* **Pinned install:** the 100x tool comes from a release pinned to one version and one SHA-256, checked before it installs.

## Install
```bash
# the 100x tool comes from a pinned release (see the repo's docs/install.md), then:
npx skills add DeadInternetStudios/100x-engineer-skill --skill '*' -g
```
Commands are copied from the project's README; check it for updates before you run them, and read the safety scan on this page first.

## Example prompts
* `/100x-cook a booking app for my barbershop`
* `Use 100x to finish this checkout flow and prove it works`

## When to use it
* **Use it when** your agent keeps saying done while the button does nothing, and you want it to test its own work end to end.
* **Skip it when** you want a quick one-line edit: the judge rounds make 100x slower by design.

## FAQ
**What is 100x engineer skill?**  
A skill that makes a coding agent use what it built and prove it works before saying done, with a separate judge agent that tries to break it.

**Is 100x related to pstack?**  
Yes. It is an evolution of Lauren Tan's pstack, by a former Cursor engineer.

**How do I install 100x?**  
Follow the pinned-release steps in the repo's docs/install.md, then `100x install`. The skills alone can be copied with `npx skills add DeadInternetStudios/100x-engineer-skill --skill '*' -g`.

## Related
[Best development skills](/category/development/) · [Superpowers](/skills/superpowers/) · [Ponytail](/skills/ponytail/)
