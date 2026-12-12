---
url: https://skillnest.dev/skills/obsidian-second-brain/
title: "Obsidian Second Brain: Memory Skill for Claude Code"
description: "Give Claude Code, Codex and other agents persistent markdown memory inside your Obsidian vault. Open-source skill with shared Crew logbook and 1-line install."
h1: "Obsidian Second Brain — Persistent Markdown Memory for Claude Code"
repo: "eugeniughelbur/obsidian-second-brain"
---

# Obsidian Second Brain — Persistent Markdown Memory for Claude Code

## What Obsidian Second Brain Does
Obsidian Second Brain (`eugeniughelbur`) gives Claude Code, Codex and six other AI agents persistent, human-readable memory stored as plain Markdown files inside your local Obsidian vault. Normally, every time you clear a chat or switch tools, hard-won context—debugging root causes, deployment quirks, SEO audit decisions, and architectural trade-offs—evaporates. This skill turns your Obsidian vault into an editable, versionable memory layer that agents read before starting work and update when a session wraps up.

With its **Crew** shared logbook feature, multiple AI agents working across the same machine (for instance, Claude Code for backend refactors and Cursor for UI tweaks) can read each other's session entries so they stop duplicating work or undoing earlier fixes.

## Key Capabilities
* **Plain-Markdown persistence:** every stored memory is a normal `.md` file you can search, link and edit in Obsidian. An optional semantic index (with optional local Ollama search) sits on top; some research commands call outside services such as Perplexity or Gemini.
* **Crew:** a shared job log where each agent sees what the others finished and can leave a lesson for you to review before it is kept. It also works in a plain folder without Obsidian.
* **Selective context recall:** Pulls only topic-relevant notes into a new session instead of dumping massive transcripts that waste input tokens.

## Install Command
```bash
/plugin marketplace add eugeniughelbur/obsidian-second-brain
/plugin install obsidian-second-brain@obsidian-second-brain
```

## `CLAUDE.md` vs. Obsidian Second Brain
| Dimension | `CLAUDE.md` | Obsidian Second Brain |
| :--- | :--- | :--- |
| **Scope** | Single repository | Cross-project across your entire machine |
| **Best content** | Static coding rules, build & test commands | Evolving lessons, architecture logs, daily handoffs |
| **Multi-agent sharing** | Primarily read by Claude Code | Shared Crew logbook across Claude Code, Codex & Cursor |

## Example Workflow
1. Create a dedicated subfolder inside your vault (e.g., `ObsidianVault/AgentMemory/`).
2. Configure the skill to read and write exclusively inside that folder.
3. At the end of a debugging or deployment session, prompt: *"Log today's Cloudflare deployment fix and canonical-tag findings to Obsidian Second Brain under `projects/site-ops`."*

## Safety & Permissions Note
Point Obsidian Second Brain strictly to a dedicated project or agent subfolder inside your vault rather than granting unrestricted read/write access to personal journals, passwords, tax records, or client NDAs. Keep your vault backed up with Git or local snapshots so accidental edits are trivial to revert.

## Related Skills & Guides
Combine Obsidian Second Brain with [Rederive](/skills/rederive/) to record codebase insights, [T3 Code (t3code)](/skills/t3code/) for multi-agent session control, and [RTK (Rust Token Killer)](/skills/rtk/) to keep session context lean.

## FAQ
**Does Obsidian Second Brain require Obsidian Sync or a paid plugin?**
No. It operates directly on standard local `.md` files inside your vault directory—no paid Obsidian add-ons or cloud accounts are required.

**Can Claude Code and Cursor share the same memory vault?**
Yes. The shared Crew logbook allows Claude Code, Codex, Cursor, and other supported agents to read and append updates in the same Markdown workspace.

**Will storing hundreds of notes slow down Claude Code or waste tokens?**
No. Notes are organized by topic and metadata for selective retrieval, so only relevant entries are loaded into your active session context.
