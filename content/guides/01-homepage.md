---
url: https://skillnest.dev/
title: "Claude Code Skills Directory: 5,000+ Safety-Scanned Skills"
description: "Search 5,000+ open-source Claude Code skills and plugins, each scanned for risky code. Filter by category, GitHub stars and safety result; one-line install."
h1: "Every Claude Code skill, one search away."
---

# Every Claude Code skill, one search away.

## What SkillNest.dev Indexes
SkillNest.dev is a weekly-updated directory of 5,000+ open-source Claude Code skills, plugins, and `SKILL.md` workflows indexed directly from public GitHub repositories. Instead of digging through scattered Reddit threads, outdated Awesome lists, or unmaintained gists, you can search and filter verified entries in seconds. Each listing surfaces what the skill does, what prompts or hooks trigger it, repository star count, software license, last commit date, and a clean one-line install command.

Most modern skills follow the open `SKILL.md` convention, which means a large share of the directory also works across Codex, Cursor, and other Markdown-driven coding agents with minimal or zero edits.

## Built-In Safety Scanning Before You Install
Installing community agent skills carries real local risk because skills can bundle shell scripts, MCP server declarations, or lifecycle hooks that execute automatically. Every entry on SkillNest.dev passes through an automated static safety scan that flags four high-risk surfaces before you run anything:

* **Bundled install scripts:** Alerts you when a repository includes `.sh`, `.py`, or `.js` scripts outside plain Markdown instructions.
* **Remote shell pipes:** Flags patterns such as `curl | bash` or unpinned package downloads so you can inspect source code first.
* **MCP server declarations:** Highlights external Model Context Protocol servers that request network, file, or API credentials.
* **Auto-running hooks:** Identifies `PreToolUse`, `PostToolUse`, or Git hooks that trigger without explicit manual confirmation.

You can also paste any public GitHub URL into the browser-based Skill Safety Checker to audit a custom skill before cloning it into `~/.claude/skills/`.

## Browse by Top Categories & Popular Workflows
* **Git & GitHub Automation:** Compare commit generators, PR reviewers, and worktree helpers in [Best Claude Code Skills for Git & GitHub](/best/git/), or inspect visual multi-agent session control with [T3 Code (t3code)](/skills/t3code/).
* **Token & Context Optimization:** Stop verbose test logs from eating your context window using [RTK (Rust Token Killer)](/skills/rtk/).
* **Codebase Understanding & Memory:** Actively re-derive AI-written architecture with [Rederive](/skills/rederive/) or persist cross-agent notes inside Obsidian with [Obsidian Second Brain](/skills/obsidian-second-brain/).
* **Docs & Official Packs:** Start with [Anthropic Official Skills](/skills/anthropics-skills/), enforce clear rules via [ASD-STE100 Skill](/skills/asd-ste100-skill/), or read [Claude Code PDF workflows](/how-to/claude-code-pdf/).
* **Business, Payments & Video:** Run campaigns with [Marketing Skill](/skills/marketing-skill/), check resumes with [Hiring Panel Skill](/skills/hiring-panel-skill/), add payments via [Xiaodou Open Platform](/skills/xiaodou-open-platform/), or automate Shorts with [Stickman Video Director](/skills/stickman-video-director/).

## How to Pick a Reliable Skill in 30 Seconds
1. **Check the last commit date and license:** Favor MIT or Apache-2.0 repositories updated within the past few months.
2. **Review Safety Scan flags:** Prefer plain `SKILL.md` instructions for simple tasks; audit `scripts/` whenever code execution is included.
3. **Scope installation to one repo first:** Test new skills inside `.claude/skills/` of a single project before adding them globally to `~/.claude/skills/`.

## FAQ
**What is a Claude Code skill?**
A Claude Code skill is a structured `SKILL.md` file—optionally paired with reference docs or helper scripts—that teaches Claude Code a repeatable workflow, coding standard, or CLI tool integration without retyping long prompts every session.

**Are skills listed on SkillNest.dev free to use?**
SkillNest.dev indexes public open-source repositories, primarily under MIT and Apache-2.0 licenses. Always check the license badge on each skill page before deploying a skill inside commercial client work.

**How do I check if a Claude Code skill is safe to install?**
Read the Safety Scan summary on the skill page, verify whether scripts or hooks are bundled, and inspect the exact repository files on GitHub before cloning into your local skills directory.
