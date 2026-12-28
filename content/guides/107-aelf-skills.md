---
url: https://skillnest.dev/skills/aelf-skills/
title: "aelf Skills: Discovery Hub for aelf Blockchain Agent Skills"
description: "aelf-skills is the discovery and bootstrap entry for the aelf blockchain skill ecosystem: a skills catalog, routing matrix and one-command bootstrap for agents."
h1: "aelf Skills: One Entry Point for the aelf Skill Ecosystem"
repo: "AElfProject/aelf-skills"
---

# aelf Skills: One Entry Point for the aelf Skill Ecosystem

## What it is
aelf-skills (AElfProject/aelf-skills) is the single discovery and bootstrap entry for agent skills around the aelf blockchain. Rather than being one skill, it is a hub that helps an agent find, download, install and index the right aelf skill (for example the aelf node skill or the Awaken agent skills). Docs are in English and Chinese.

## What the hub provides
* bilingual entry docs for people and for AI agents;
* `skills-catalog.json`, a machine-readable catalog of the skills;
* `bootstrap.sh`, a one-click bootstrap that downloads them;
* a routing matrix (`docs/SKILL_ROUTING_MATRIX.md`) that tells the agent which skill fits which request, and end-to-end scenarios with a recovery template for failures.

It does not replace each skill's own setup for OpenClaw, Cursor, Claude Desktop, Codex or Claude Code; that stays in each skill's repository.

## Quick prompt for an agent
The README gives a prompt for Claude Code, Codex, Cursor and OpenClaw that reads the catalog and routing matrix, then runs:
```bash
./bootstrap.sh --source github --dest ./downloaded-skills
bun run health:check -- --skills-root ./downloaded-skills
```
It is also published on npm: `npm install @blockchain-forever/aelf-skills`.

## Before you use it
Blockchain skills can sign transactions and move funds. Keep private keys and wallet seeds out of the agent's reach, test on a test network first, and review every transaction the agent prepares before it is sent.
