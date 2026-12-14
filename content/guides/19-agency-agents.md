---
url: https://skillnest.dev/skills/agency-agents/
title: "Agency Agents (GitHub): Claude Code Subagents & Install"
description: "Install 230+ specialist AI agents by division (Engineering, Marketing, Sales, Game Dev) for Claude Code, Cursor & Codex (msitarzewski/agency-agents)."
h1: "Agency Agents — 230+ Open-Source Specialist Subagents for Claude Code"
repo: "msitarzewski/agency-agents"
---

# Agency Agents — 230+ Open-Source Specialist Subagents for Claude Code

## What Agency Agents Does
Agency Agents (`msitarzewski/agency-agents`, MIT license) is one of the largest open-source libraries of ready-made AI subagents for Claude Code, Cursor, Codex, Gemini CLI, Windsurf, Aider, and 10+ other coding tools. The repository organizes **230+ Markdown-defined specialist agents by division**—including Engineering, Design, Marketing, Sales, Product, Testing, Security, Specialized roles and 21 Game Development agents—so you can summon a focused persona like `Backend Architect`, `Reality Checker`, or `Deal Strategist` directly inside your coding session.

Each agent is a clean `.md` file with YAML frontmatter containing structured playbooks, evaluation rubrics, and output templates. Because Claude Code reads native `.md` agent files inside `~/.claude/agents/` or `.claude/agents/`, no proprietary runtime or conversion step is required.

## Key Capabilities & Team Breakdown
* **Organized by division:** Covers Engineering, Design, Marketing, Sales, Product, Testing, Security, Game Development, and cross-agent coordination playbooks.
* **Native `@` invocation:** Type `@` inside Claude Code and select a subagent—or ask *"Use the Reality Checker agent to verify this feature is production-ready."*
* **Selective team installer:** Install one division at a time (`--division engineering` or `--division sales`) or browse visually with the free MIT-licensed desktop app (`agencyagents.app`, zero telemetry).
* **Project-level overrides:** Install into `.claude/agents/` inside a single repo to override global agents without cluttering unrelated projects.

## Install Command
```bash
git clone https://github.com/msitarzewski/agency-agents.git && cd agency-agents
./scripts/install.sh --list teams
./scripts/install.sh --tool claude-code --division engineering
```
*(Add `--path .claude/agents` to install only for the current repository.)*

## The catch: do not install every agent
| Setup Choice | Approx. Startup Context Cost | Recommendation |
| :--- | :--- | :--- |
| **Install every agent globally** | Every agent description loads at startup | Avoid—wastes context every session |
| **Install 1–2 active divisions** | Far less context used | Best for daily engineering or growth work |
| **Copy 3–5 specific `.md` files** | < 600 tokens | Cleanest setup for lean, focused repos |

## Safety & Permissions Note
Each Agency Agent file is pure Markdown rules and templates—it does not bundle external CRM access or databases. However, when an agent file omits a restrictive `tools:` frontmatter line, it inherits every tool Claude Code grants subagents. Review the YAML frontmatter of any agent you copy into production repos, and audit `./scripts/install.sh` before running.

## Related Skills & Guides
Pair Agency Agents with [Best Game Dev Skills](/best/game-dev/), [ECC (Everything Claude Code)](/skills/ecc/), and [Open-Source Skills for Codex & Claude Code](/tag/codex/).

## FAQ
**Should I install every Agency Agent into `~/.claude/agents/`?**
No. Claude Code loads installed agent descriptions into context so it knows when to delegate, and with 230+ agents that adds up fast. Install only the 1–2 teams or specific `.md` agents you actively use.

**Does Agency Agents work outside Claude Code?**
Yes. The installer supports Cursor, Codex, GitHub Copilot, Gemini CLI, Windsurf, Aider, OpenCode, and several other harnesses.

**Is Agency Agents free and open-source?**
Yes. The repository is released under the MIT license and can be used commercially or personally.
