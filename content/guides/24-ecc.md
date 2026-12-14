---
url: https://skillnest.dev/skills/ecc/
title: "ECC Skills (Everything Claude Code): What They Are & Install"
description: "ECC (affaan-m/ECC) for Claude Code: modular skills, memory and AgentShield security scanning, with limited adapters for Cursor, OpenCode and more."
h1: "ECC (Everything Claude Code) — Agent Harness Optimization & Security Layer"
repo: "affaan-m/ECC"
---

# ECC (Everything Claude Code) — Agent Harness Optimization & Security Layer

## What ECC (Everything Claude Code) Does
ECC (`affaan-m/ECC`, formerly everything-claude-code) is a comprehensive agent-harness optimization layer built to standardize skills, persistent memory, instincts, security scanning, and research-first development for Claude Code, with capability-limited adapters for Cursor, OpenCode, Gemini, Zed and GitHub Copilot. Rather than stitching together twenty incompatible dotfiles and ad-hoc prompts every time you switch editors, ECC provides a cohesive workflow toolkit—available as modular skills, npm packages (`ecc-universal`, `ecc-agentshield`), a GitHub App, and native plugins.

Its workflows emphasize engineering discipline before coding: research first, an architect agent for system design decisions, security checks on agent configuration, and verification before code ships.

## Key Capabilities
* **Works beyond Claude Code (`ecc-universal`):** the README says ECC works best with Claude Code today and provides capability-limited adapters for Cursor, OpenCode, Gemini, Zed and GitHub Copilot.
* **Security scanning (`ecc-agentshield`):** scans prompts, hooks, MCP config, permissions, secrets and agent files.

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
| **Multi-tool sync** | Manual copy-paste between tools | Full support for Claude Code, limited adapters for Cursor, OpenCode and others |
| **Security checks** | Rarely included | Dedicated `ecc-agentshield` scanner |

## When to Use vs. When to Skip
* **Use ECC** if Claude Code is your main harness and you want shared skills, memory and security checks in one toolkit.
* **Skip installing everything at once** on small projects: the README warns that stacking install methods can duplicate skills and hooks, so pick one install route and enable only what you need.

## Safety & Permissions Note
Because ECC is a broad multi-tool framework that includes CLI packages, scripts, and optional hooks, adopt it incrementally. Audit any scripts or `agentshield` configurations before enabling repository-wide automation.

## Related Skills & Guides
Compare with [Agency Agents](/skills/agency-agents/) for role-based subagents, [Antigravity for Claude Code](/skills/antigravity/) for Gemini delegation, [Anthropic Official Skills](/skills/anthropics-skills/), and [Best Claude Code Skills for Git & GitHub](/best/git/).

## FAQ
**Should I activate every skill inside ECC on day one?**
No. Treat ECC as a modular toolbox: start with security scanning and the skills you need, then add more only when you hit a real bottleneck.

**Does ECC lock me into Claude Code?**
Not entirely. ECC works best with Claude Code; Cursor, OpenCode, Gemini, Zed and GitHub Copilot get capability-limited adapters.

