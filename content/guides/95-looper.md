---
url: https://skillnest.dev/skills/looper/
title: "Looper (ksimback/looper): Design Agent Loops in Claude Code"
description: "Looper is a Claude Code skill that coaches you to design an agent loop before running it: goal, plan, review gates, a cross-model judge and stop guards. Install."
h1: "Looper: Design Agent Loops Before You Run Them"
repo: "ksimback/looper"
---

# Looper: Design Agent Loops Before You Run Them

## What it does
Looper (ksimback/looper) is a loop design coach for Claude Code. Long autonomous agent loops fail when the goal is fuzzy, nothing checks the work, or nothing stops a loop that has stopped making progress. Looper turns an automation idea into a reviewable loop shape before any runner starts changing files: **Goal, Plan, Review, Deliver, Judge, Stop clean.**

## How a session goes
Run `/looper`. It:
1. interviews you about the goal, context and definition of done;
2. critiques your design against built-in best-practice rubrics;
3. lets you add a cross-model reviewer or judge, including non-Claude models, so the model doing the work is not grading itself;
4. shows the loop as a terminal-friendly ASCII flow preview;
5. writes the spec: `RUN_IN_SESSION.md`, `loop.yaml`, a compiled `loop.resolved.json` and a readable `LOOP.md`.

You can then run the loop in the same session or keep the spec as a portable file.

## What a good loop has
The README's example maps an AI workflow: a draft plan goes through a plan gate judged by a reviewer; each delivery passes a programmatic check plus a judge; state and a run log record every step; and stop guards end the loop after 12 iterations, after two rounds with no progress, or when the budget cap is hit.

## Install
```bash
git clone https://github.com/ksimback/looper "$HOME/.claude/skills/looper"
```
On Windows PowerShell use `"$env:USERPROFILE\.claude\skills\looper"` as the target. There is also a `curl ... install.sh | bash` one-liner in the README.

## Tip
Spend the time on the "definition of done" question. A loop with a checkable finish line and a budget cap is the difference between a useful overnight run and a big bill.

Commands are copied from the project's README; check it for updates before you run them.
