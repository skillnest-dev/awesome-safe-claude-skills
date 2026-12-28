---
url: https://skillnest.dev/skills/maestro-orchestrate/
title: "Maestro: Multi-Agent Orchestration for Claude Code and Codex"
description: "Maestro orchestrates 39 specialist agents with an Express path and a 4-phase workflow, plus review, debug, security and SEO entry points, in Claude Code, Codex and more."
h1: "Maestro: Multi-Agent Development Orchestration"
repo: "josstei/maestro-orchestrate"
---

# Maestro: Multi-Agent Development Orchestration

## What it is
Maestro (josstei/maestro-orchestrate) is a multi-agent development orchestration platform with 39 specialist agents. Simple work takes an Express path; medium and complex work follows a 4-phase standard workflow with persistent session state. It also has standalone entry points for code review, debugging, security, performance, SEO, accessibility and compliance. One source tree runs on Antigravity, Claude Code, Codex and Qwen Code.

## How it appears in each tool
| Runtime | Commands |
|---|---|
| Claude Code | `/orchestrate`, `/review-code` and more, with `maestro:` subagent names |
| Codex | `$maestro:*` plugin skills, using `spawn_agent`, no runtime hooks |
| Antigravity | `/maestro:*` plugin skills with SessionStart and command policy hooks |
| Qwen Code | `/maestro:*` with TOML commands and subagent hooks |

## Install in Claude Code
You need Node.js 20+ for the MCP server and helper scripts:
```bash
claude plugin marketplace add josstei/maestro-orchestrate
claude plugin install maestro@maestro-orchestrator --scope user
``` Antigravity users run `agy plugin install https://github.com/josstei/maestro-orchestrate/tree/main/antigravity`.

## When to use it
Use the Express path for small fixes; switch to the full workflow for features that touch many files, where separate planning, implementation and review agents catch more. Many parallel specialists cost many tokens, so set a budget and start with one entry point, such as `/review-code`, before running full orchestration.

Commands are copied from the project's README; check it for updates before you run them.
