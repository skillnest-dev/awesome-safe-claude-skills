---
url: https://skillnest.dev/skills/superpowers/
title: "Superpowers for Claude Code: Install, Skills & Workflow"
description: "Superpowers (obra/superpowers) adds a brainstorm, plan, TDD and code-review workflow to Claude Code. Install commands, full skill list and when to skip it."
h1: "Superpowers — the plan-first development workflow for Claude Code"
repo: "obra/superpowers"
---

# Superpowers

## What Superpowers does
Superpowers (`obra/superpowers`, MIT license) is a skills framework and a way of working for coding agents. Its skills trigger on their own when Claude Code sees you start building something. Instead of jumping straight into code, the agent brainstorms a design with you, writes an implementation plan, and then carries the plan out with subagents, using test-driven development and a code review before the branch is finished.

## The workflow, step by step
| Step | Skill | What happens |
| :--- | :--- | :--- |
| 1 | `brainstorming` | Claude asks questions until the design is clear |
| 2 | `using-git-worktrees` | Work moves to an isolated worktree |
| 3 | `writing-plans` | The design becomes a step-by-step plan |
| 4 | `subagent-driven-development` / `executing-plans` | Subagents carry out the plan |
| 5 | `test-driven-development` | Red, green, refactor for each step |
| 6 | `requesting-code-review` | A review pass before merging |
| 7 | `finishing-a-development-branch` | Merge or open a PR, then clean up |

Other skills cover `systematic-debugging`, `verification-before-completion`, `dispatching-parallel-agents`, `receiving-code-review` and `writing-skills`.

## Install command
From Anthropic's official plugin marketplace:
```bash
/plugin install superpowers@claude-plugins-official
```
Or from the project's own marketplace:
```bash
/plugin marketplace add obra/superpowers-marketplace
/plugin install superpowers@superpowers-marketplace
```
Install it one way only, or the skills load twice. Superpowers also installs in Codex, Cursor (`/add-plugin superpowers`), Gemini CLI (`gemini extensions install https://github.com/obra/superpowers`) and other agents.

## Watch out for copies
Several repositories on skills.sh use the name "superpowers" (for example beltsh, 101-skills, whytryharder and qu-skills). The original is `obra/superpowers`. Check the owner before you install, because a skill runs with the same permissions as Claude Code.

## When to use it, and when to skip it
* **Use Superpowers** for features that take more than one sitting, where a written plan and tests save rework.
* **Skip it** for one-line fixes or quick scripts. The brainstorm and plan steps add time that a small task does not need.

## Related skills and guides
Compare it with [Matt Pocock's skills](/skills/mattpocock-skills/), which take a similar spec-first approach, and [Ponytail](/skills/ponytail/), which pushes the agent to write less code.

## FAQ
**Is Superpowers free?**
Yes. It is open source under the MIT license.

**Does Superpowers work outside Claude Code?**
Yes. The README lists install steps for Codex, Cursor, Gemini CLI, GitHub Copilot CLI, OpenCode and several other agents.

**Why does Claude ask so many questions after I install it?**
That is the `brainstorming` skill. It asks until the design is clear, then writes a plan. For a small task, say so and it will move faster.
