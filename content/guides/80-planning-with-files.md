---
url: https://skillnest.dev/skills/planning-with-files/
title: "Planning with Files: Stop Claude Code Forgetting Requirements"
description: "Planning with Files keeps a Claude Code, Codex or Cursor task in task_plan.md, findings.md and progress.md so it survives /clear, crashes and handoffs. Install and use."
h1: "Planning with Files: A Planning Skill Against Context Drift"
repo: "OthmanAdi/planning-with-files"
---

# Planning with Files: A Planning Skill Against Context Drift

## The problem it solves
An agent can forget a requirement and still tell you it is done. Planning with Files (OthmanAdi/planning-with-files) is an open-source planning skill for Claude Code, Codex and Cursor that guards against three failures:
* **Context drift:** the conversation gets long and the agent forgets a constraint.
* **Plan drift:** a new request quietly replaces an earlier one.
* **Hallucinated completion:** the agent reports success with tests missing or out of date.

## How it works
The skill keeps the task in three Markdown files inside your project:
* `task_plan.md` holds the goal, the constraints and the next step.
* `findings.md` records decisions and the reasons for them.
* `progress.md` records what ran, what failed and which version was checked, so a missing or stale test shows up.

Because the plan lives on disk, the agent can pick up the same task after `/clear`, a crash or a handoff to another agent, and you can read exactly what it thinks it is doing. On hosts that support hooks, the selected plan is brought back into the conversation automatically. The README's advice: save each requirement with a check that would fail if the agent missed it.

## Optional verification guard
Before you ship, ask for proof of each fix. The optional verification guard flags checks that are missing, failed or out of date, so you can see which requirements still need testing.

## Install
```bash
npx skills add OthmanAdi/planning-with-files --skill planning-with-files -g
```
Translated versions exist, for example `planning-with-files-zh`, `-de`, `-es` and `-ar`.

## Tips
Commit the three files with your code if the work is shared, or add them to `.gitignore` if the plan is personal. Ask the agent "which earlier requirements still apply?" whenever you change direction.

Commands are copied from the project's README; check it for updates before you run them.
