---
url: https://skillnest.dev/tag/codex/
title: "Best Open-Source Skills for Codex & Claude Code (2026)"
description: "Browse open-source SKILL.md workflows that work in both OpenAI Codex CLI and Claude Code. Compare design, writing, memory, and Git skills with installs."
h1: "Open-Source Agent Skills for Codex & Claude Code"
---

# Open-Source Agent Skills for Codex & Claude Code

## Why `SKILL.md` Skills Work Across Codex and Claude Code
OpenAI Codex CLI and Claude Code both read the open `SKILL.md` convention—a plain Markdown file with YAML frontmatter describing when an agent should trigger a workflow, what rules to follow, and which local scripts or references to load. That shared standard means developers no longer have to maintain separate prompt libraries for each CLI agent. A single curated skill installed in your project or home directory can drive consistent UI design, prose editing, Git automation, and persistent memory across both tools.

This tag collects the highest-utility cross-agent skills indexed on SkillNest.dev, verified for open licensing, active maintenance, and transparent local safety surfaces.

## Top Cross-Agent Skills Supporting Codex
| Skill | Primary Use Case | Cross-Agent Highlights |
| :--- | :--- | :--- |
| [Impeccable](/skills/impeccable/) | UI design & 62-rule slop audit | Supports `$impeccable init` on Codex and `/impeccable` on Claude Code |
| [Scroll Craft](/skills/scroll-craft/) | Scroll-driven landing pages | Full design workflow, typography scale, and browser verification |
| [Humanizer](/skills/humanizer/) | Remove AI writing patterns | One-command install via `npx skills add blader/humanizer --agent codex` |
| [Obsidian Second Brain](/skills/obsidian-second-brain/) | Persistent Markdown memory | Shared Crew logbook lets Codex and Claude Code read each other's logs |
| [Agency Agents](/skills/agency-agents/) | 230+ specialist agents | Selective team installer for Codex, Claude Code, Cursor, and Gemini CLI |
| [ECC (Everything Claude Code)](/skills/ecc/) | Cross-harness agent OS | Unified skills, memory, and security checks across Codex & Claude Code |

## How to Install a Skill for Codex CLI
Most cross-agent repositories support either the universal Skills CLI or direct folder cloning:

```bash
npx skills add <owner>/<repo> --global --agent codex
```
To scope a skill to a single repository instead of your entire machine, omit `--global` so the `SKILL.md` stays versioned with that codebase.

## Sharing Context Between Codex and Claude Code
If you alternate between Codex and Claude Code on the same project, avoid duplicating long instructions across separate config files:

1. Keep shared domain rules inside project-scoped `SKILL.md` folders rather than global user prompts.
2. Use [RTK (Rust Token Killer)](/skills/rtk/) to compress noisy `git`, `pytest`, and `cargo` output regardless of which CLI agent runs the command.
3. Use [Obsidian Second Brain](/skills/obsidian-second-brain/) or [T3 Code (t3code)](/skills/t3code/) to keep session handoffs visible when switching agents mid-feature.

## Safety & Permissions Note
Before installing any cross-agent skill into Codex or Claude Code, review its SkillNest.dev Safety Scan flags. Pay special attention to lifecycle hooks (such as Codex `/hooks` definitions), bundled shell scripts, and MCP server entries so background automation only runs with your explicit approval.

## Related Categories & Guides
Explore [Best Claude Code Skills for Git & GitHub](/best/git/), [Antigravity for Claude Code](/skills/antigravity/), [Best Game Dev Skills](/best/game-dev/), and the full [SkillNest.dev Directory](/).

## FAQ
**Do all Claude Code skills automatically work in Codex CLI?**
Plain `SKILL.md` instruction skills usually work in both tools out of the box. Skills that rely on Claude-specific slash-command plugins or custom hooks may require a Codex-compatible install command or minor trigger tweaks.

**How do I prevent too many installed skills from bloating Codex context?**
Install only the specific skills or teams you use this week, and keep project-specific skills inside the repository rather than installing dozens globally.

**Can Codex and Claude Code share the same project memory?**
Yes. Tools like [Obsidian Second Brain](/skills/obsidian-second-brain/) store session logs as plain Markdown files that both Codex and Claude Code can read and update.
