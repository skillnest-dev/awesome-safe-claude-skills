---
url: https://skillnest.dev/skills/ecc/
title: "ECC (Everything Claude Code): Cross-Agent Harness OS"
description: "Optimize Claude Code, Codex, Cursor, and OpenCode with ECC (affaan-m/everything-claude-code): modular skills, codemaps, memory, and AgentShield security."
h1: "ECC (Everything Claude Code) — Agent Harness Optimization & Security Layer"
repo: "affaan-m/ECC"
---

# ECC (Everything Claude Code) — Agent Harness Optimization & Security Layer

## What ECC (Everything Claude Code) Does
ECC (`affaan-m/everything-claude-code`, also referenced as `affaan-m/ECC`) is a comprehensive agent-harness optimization layer built to standardize skills, persistent memory, instincts, security scanning, and research-first development across **Claude Code, Codex, OpenCode, Cursor**, and similar AI coding tools. Rather than stitching together twenty incompatible dotfiles and ad-hoc prompts every time you switch editors, ECC provides a cohesive workflow toolkit—available as modular skills, npm packages (`ecc-universal`, `ecc-agentshield`), a GitHub App, and native plugins.

Its workflows emphasize engineering discipline before coding: generating token-lean architecture codemaps (`codemap` skills), consulting structured decision councils, auditing security surfaces, and enforcing verification gates before code ships.

## Key Capabilities
* **Cross-harness portability (`ecc-universal`):** Keeps your skills, coding standards, and memory structures consistent whether you run Claude Code in the terminal, Codex CLI, or Cursor.
* **Security hardening (`ecc-agentshield`):** Scans agent configurations, hooks, and repository boundaries for risky permissions or prompt-injection vectors before execution.
* **Token-lean codemaps:** Automates scanning imports, exports, and dependencies into compact `codemaps/` architecture files (backend, frontend, data models) with freshness timestamps and diff thresholds so agents orient fast without burning tokens.
* **Research-first & multi-perspective workflows:** Includes structured skills such as `council` for evaluating architectural tradeoffs before refactoring.

## Install Command
```bash
/plugin marketplace add https://github.com/affaan-m/ECC
/plugin install ecc@ecc
```
Or install specific modular packages (`ecc-universal` / `ecc-agentshield`) via npm and selectively copy only the skill folders you need into `.claude/skills/`.

## Single Skills vs. ECC Harness Layer
| Dimension | Individual Ad-Hoc Skills | ECC (Everything Claude Code) |
| :--- | :--- | :--- |
| **Setup effort** | Fast for 1–2 isolated tasks | Unified conventions across all repos & agents |
| **Multi-tool sync** | Manual copy-paste between tools | Built for Claude Code, Codex, Cursor & OpenCode |
| **Security & codemaps** | Rarely included | Dedicated `ecc-agentshield` + codemap generators |

## When to Use vs. When to Skip
* **Use ECC** if you work across multiple AI coding harnesses (for example, Claude Code + Codex + Cursor) and want shared codemaps, security checks, and research-first guardrails.
* **Skip installing everything at once** on tiny single-file scripts—enable only the exact sub-skills (like codemaps or security audits) that match your active project.

## Safety & Permissions Note
Because ECC is a broad multi-tool framework that includes CLI packages, scripts, and optional hooks, adopt it incrementally. Audit any scripts or `agentshield` configurations before enabling repository-wide automation, and verify diff approval thresholds (such as requesting confirmation when codemap changes exceed 30%).

## Related Skills & Guides
Compare with [Agency Agents](/skills/agency-agents/) for role-based subagents, [Antigravity for Claude Code](/skills/antigravity/) for Gemini delegation, [Anthropic Official Skills](/skills/anthropics-skills/), and [Best Claude Code Skills for Git & GitHub](/best/git/).

## FAQ
**Should I activate every skill inside ECC on day one?**
No. Treat ECC as a modular toolbox—start with architecture codemaps and security scanning, then add specialized workflows only when you hit a real bottleneck.

**Does ECC lock me into Claude Code?**
No. ECC is explicitly designed to run across Claude Code, Codex, OpenCode, Cursor, and other `SKILL.md`-compatible harnesses.

**How do ECC codemaps help save tokens?**
Instead of forcing an agent to grep dozens of directories on every task, compact `codemaps/` files summarize imports, routes, and schemas up front—pair with [RTK](/skills/rtk/) for even leaner sessions.
