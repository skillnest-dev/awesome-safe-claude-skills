---
url: https://skillnest.dev/skills/khazix-skills/
title: "Khazix Skills: 7 Everyday Agent Skills (agent-cast, neat-freak)"
description: "Khazix Skills are seven open-source agent skills the author uses daily: multi-model collaboration, goal setting, disk cleanup, AI news, doc tidying and research."
h1: "Khazix Skills: Seven Practical Agent Skills for Claude Code"
repo: "KKKKhazix/khazix-skills"
---

# Khazix Skills: Seven Practical Agent Skills for Claude Code

## What it is
Khazix Skills (KKKKhazix/khazix-skills) is a set of agent skills the author uses every day and open-sourced after running them in real projects. They follow the open Agent Skills standard, so they install in Claude Code, Codex, Cursor and 40+ other agents. The README is in Chinese, with an English version.

## The seven skills
* **agent-cast:** lets the assistant you are using call the other AI tools installed on your computer to plan, review, do work and check changes together.
* **leader:** turns a vague idea into a clear goal the agent can work on for hours until it is done.
* **storage-analyzer:** scans the whole disk on Mac, Windows or Linux, sorts what it finds into three colour levels and lets you move junk to the trash from a web page.
* **aihot:** gets the daily AI HOT digest and all AI news from aihot.news with no API key.
* **neat-freak:** run `/neat` after a task to bring project docs, CLAUDE.md and agent memory back in line, and check whether your rules were followed.
* **hv-analysis:** give it a product, company or concept and it writes a long PDF research report using a "horizontal and vertical" analysis method.
* **khazix-writer:** has the agent write long articles in the author's voice and rhythm.

## Install
Ask your agent: "install this skill: https://github.com/KKKKhazix/khazix-skills/tree/main/agent-cast" (replace the last part with the skill you want). Copy the whole skill folder, not just SKILL.md, because scripts and references come with it. Or install all seven as a Claude Code plugin:
```bash
/plugin marketplace add KKKKhazix/khazix-skills
/plugin install khazix-skills@khazix-skills
```

## Before you use them
storage-analyzer reads your whole disk and hv-analysis browses the web, so these need file and network access. Review what storage-analyzer marks for deletion before moving anything to the trash.

Commands are copied from the project's README; check it for updates before you run them.
