---
url: https://skillnest.dev/skills/gamedev-craft/
title: "GameDev Craft: 20 Game Dev Skills for Claude Code and Codex"
description: "GameDev Craft is 20 agent skills that find why a game feels off: demo planning, build audits, movement, combat readability and stutters, with tests."
h1: "GameDev Craft: Game Feel and Playtest Skills for Coding Agents"
repo: "ndragun92/gamedev-craft"
---

# GameDev Craft: Game Feel and Playtest Skills for Coding Agents

## What it does
GameDev Craft is a set of 20 standalone agent skills, plus 60 playtest questions, drawn from building the games Lullwood and Kringle. They help plan a playable demo, audit a build with blockers first, tighten movement, make combat readable, track down stutters and coordinate a team of agents, each with a test for the proposed fix. Skills are copied per folder into a game project; an optional Python installer is included. MIT licensed.

## Features
* **Plan a playable demo:** pick the one interaction players should try first and cut what can wait.
* **Audit a build:** blockers first, with a test for each proposed fix.
* **Tighten movement and combat:** trace a missed jump from button press to take-off frame; check that attacks can be seen and heard in time to dodge.
* **Track down stutters** and coordinate a team of agents on a milestone. Includes 60 playtest questions from building Lullwood and Kringle.

## Install
```bash
# copy one skill folder from skills/ into your game project, e.g.
.claude/skills/gamedev-craft-audit/SKILL.md
```
Commands are copied from the project's README (ndragun92/gamedev-craft); check it before you run them, and read the safety scan on this page first.

## Example prompts
* `/gamedev-craft-audit my build before the playtest`
* `Why does my jump feel floaty?`

## FAQ
**How do I install GameDev Craft?**  
Copy the skill folders you want from skills/ into .claude/skills in your game project, or use the optional tools/install.py with Python 3.12+.

**Is it free?**  
Yes. Skills, code and docs are MIT; the game screenshots have separate terms.

## Related
[Best game development skills](/best/game-dev/) · [rea-games](/skills/rea-games/) · [Codixel](/skills/codixel/)
