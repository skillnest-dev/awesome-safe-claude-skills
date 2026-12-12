---
url: https://skillnest.dev/skills/agency-agents/
title: "Agency Agents: 282 Open-Source Claude Code Subagents"
description: "Install 282 specialist AI agents across 18 teams (Engineering, Marketing, Sales, Game Dev) for Claude Code, Cursor & Codex (msitarzewski/agency-agents)."
h1: "Agency Agents — 282 Open-Source Specialist Subagents for Claude Code"
repo: "msitarzewski/agency-agents"
---

# Agency Agents — 282 Open-Source Specialist Subagents for Claude Code

## What Agency Agents Does
Agency Agents (`msitarzewski/agency-agents`, MIT license) is one of the largest open-source libraries of ready-made AI subagents for Claude Code, Cursor, Codex, Gemini CLI, Windsurf, Aider, and 10+ other coding tools. The repository organizes **282 Markdown-defined specialist agents across 18 functional teams**—including Engineering (65 agents), Specialized roles (59), Marketing (37), Game Development (21), and Sales (9)—so you can summon a focused persona like `Backend Architect`, `Reality Checker`, or `Deal Strategist` directly inside your coding session.

Each agent is a clean `.md` file with YAML frontmatter containing structured playbooks, evaluation rubrics, and output templates. Because Claude Code reads native `.md` agent files inside `~/.claude/agents/` or `.claude/agents/`, no proprietary runtime or conversion step is required.

## Key Capabilities & Team Breakdown
* **18 specialized divisions:** Covers Engineering, Design, Marketing, Sales, Product, Testing, Security, Game Development, and cross-agent coordination playbooks.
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

## The Crucial Token Catch: Do Not Install All 282 Agents
| Setup Choice | Approx. Startup Context Cost | Recommendation |
| :--- | :--- | :--- |
| **Install all 282 agents globally** | ~15,500 tokens (triggers Claude Code warning) | Avoid—wastes context every session |
| **Install 1–2 active divisions** | ~1,000–2,500 tokens | Best for daily engineering or growth work |
| **Copy 3–5 specific `.md` files** | < 600 tokens | Cleanest setup for lean, focused repos |

## Safety & Permissions Note
Each Agency Agent file is pure Markdown rules and templates—it does not bundle external CRM access or databases. However, when an agent file omits a restrictive `tools:` frontmatter line, it inherits every tool Claude Code grants subagents. Review the YAML frontmatter of any agent you copy into production repos, and audit `./scripts/install.sh` before running.

## Related Skills & Guides
Pair Agency Agents with [Best Game Dev Skills](/best/game-dev/), [ECC (Everything Claude Code)](/skills/ecc/), and [Open-Source Skills for Codex & Claude Code](/tag/codex/).

## FAQ
**Should I install all 282 Agency Agents into `~/.claude/agents/`?**
No. Claude Code loads installed agent descriptions into startup context so it knows when to delegate, and all 282 combined exceed 15,000 tokens. Install only the 1–2 teams or specific `.md` agents you actively use.

**Does Agency Agents work outside Claude Code?**
Yes. The installer supports Cursor, Codex, GitHub Copilot, Gemini CLI, Windsurf, Aider, OpenCode, and several other harnesses.

**Is Agency Agents free and open-source?**
Yes. Both the 282-agent repository and its companion desktop browser are released under the MIT license.
