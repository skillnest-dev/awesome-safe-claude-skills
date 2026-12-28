---
url: https://skillnest.dev/skills/skillcompass/
title: "SkillCompass: Score and Improve Your Claude Code Skills"
description: "SkillCompass evaluates agent skills on six dimensions (structure, trigger, security, function, value, uniqueness), finds the weakest link and verifies fixes. Install."
h1: "SkillCompass: A Quality Evaluator for Agent Skills"
repo: "Evol-ai/SkillCompass"
---

# SkillCompass: A Quality Evaluator for Agent Skills

## What it does
SkillCompass (Evol-ai/SkillCompass) is a local-first quality evaluator and manager for Claude Code and OpenClaw skills. Its loop: evaluate a skill, find the weakest link, fix it, prove the fix worked, then move to the next weakness. A "Skill Inbox" watches your usage and tells you which installed skills are unused, stale or risky.

## The six dimensions
| | Dimension | Weight | What it checks |
|---|---|---|---|
| D1 | Structure | 10% | Frontmatter, Markdown format, declarations |
| D2 | Trigger | 15% | Whether it activates when it should and not when it shouldn't |
| D3 | Security | 20% | Secrets, injection, permissions, data exfiltration, embedded shell |
| D4 | Functional | 30% | Core quality, edge cases, stable output, error handling |
| D5 | Comparative | 15% | Value over prompting without the skill |
| D6 | Uniqueness | 10% | Overlap with similar skills, risk of being made obsolete by the model |

## Commands
```text
/skillcompass                         see the health of all your skills
/eval-skill {path}                    quality report for one skill
/skillcompass evaluate my-skill       six-dimension report
"improve the nano-banana skill"       fix the weakest dimension, verify, repeat
"security scan this skill"            D3 security deep-dive
```

## Install
```bash
npx skills add Evol-ai/SkillCompass
```
Or clone the repo and run `npm install` (Node 18+).

## Who it is for
People who maintain skills and want measurable quality, teams that want a quality gate on skill edits, and anyone with many installed skills. It is not for general code review. For a quick safety look before installing someone else's skill, the [SkillNest safety checker](/tools/skill-safety-checker/) runs in the browser.
