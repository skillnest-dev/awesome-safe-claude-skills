---
url: https://skillnest.dev/skills/mattpocock-skills/
title: "Matt Pocock Skills for Claude Code: grill-me, tdd & more"
description: "Matt Pocock's skills for Claude Code: grill-me, to-spec, tdd, code-review and 25+ more. What each one does, install commands and setup."
h1: "Matt Pocock's skills — grill-me, specs and TDD for Claude Code"
repo: "mattpocock/skills"
---

# Matt Pocock's skills

## What this collection does
`mattpocock/skills` (MIT license) is Matt Pocock's set of engineering and productivity skills for coding agents. The idea running through it is to get decisions out of your head before code is written: the agent interviews you, turns the conversation into a spec, breaks the spec into tickets and then builds with tests and a code review.

## The best-known skill: grill-me
`grill-me` interviews you about a plan or design until every open branch is resolved. The README positions it for non-code planning; `grill-with-docs` does the same for a codebase and also builds the project's glossary and architecture decision records.

## Skills you will use most
| Skill | What it does |
| :--- | :--- |
| `grill-me` | Interviews you until a plan has no open questions |
| `to-spec` | Turns the conversation into a spec in your issue tracker |
| `to-tickets` | Splits a spec into tickets with blocking edges |
| `implement` | Builds from a spec or tickets with TDD and a review |
| `tdd` | Red, green, refactor, one vertical slice at a time |
| `diagnosing-bugs` | A phased loop for hard bugs and performance regressions |
| `code-review` | Checks the diff against your standards and the spec |
| `handoff` | Condenses a session so another agent can continue |

The full list also covers `prototype`, `research`, `domain-modeling`, `wayfinder`, `retro`, `teach` and `writing-for-agents`.

## Install command
In Claude Code, from the official marketplace (updates itself):
```bash
claude plugin install mattpocock-skills@claude-plugins-official
```
For Cursor, OpenCode, Windsurf and other agents: `npx skills@latest add mattpocock/skills`. Install one way per agent, or skills load twice. Then run `/setup-matt-pocock-skills` once in each repo.

## When to use it, and when to skip it
* **Use it** when features go wrong because the requirements were fuzzy, not because the code was hard.
* **Skip it** for quick scripts; the interview and spec steps are overhead there.

## Related skills
[Superpowers](/skills/superpowers/) takes a similar plan-first approach with its own brainstorming and planning skills.

## FAQ
**Where is grill-me after installing?**
Type `/grill-me` in Claude Code. If it does not appear, check that you ran `/setup-matt-pocock-skills` in the repo.

**Is it free?**
Yes, MIT licensed.
