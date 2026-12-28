---
url: https://skillnest.dev/skills/claude-code-showcase/
title: "Claude Code Showcase: Project Config with Skills and Hooks"
description: "A real-world example of a Claude Code project setup: skills for your conventions, hooks as quality gates, a review agent, MCP ticket links and scheduled GitHub agents."
h1: "Claude Code Project Configuration Showcase"
repo: "ChrisWiles/claude-code-showcase"
---

# Claude Code Project Configuration Showcase

## What it is
claude-code-showcase (ChrisWiles) is an example repository that shows how a team set Claude Code up to work like a teammate who already knows their codebase. Its argument: the real gain comes from a solid set of reusable skills plus a few agents for the jobs you do all the time. You copy the parts you want from its `.claude/` folder.

## What the setup includes
* **Skills for your conventions:** a skill that explains the team's custom UI library, how tests are written and how GraphQL is structured, so generated code matches house style from the start.
* **Hooks as quality gates:** auto-format code, run tests when test files change, type-check TypeScript and block edits on the main branch.
* **A code review agent:** Claude runs it after changes, with a checklist covering TypeScript strict mode, error handling, loading states and mutation patterns. A GitHub Action reviews every PR too.
* **Scheduled maintenance agents on GitHub:** a monthly docs sync against last month's commits, weekly code quality fixes on random directories, and a biweekly dependency audit.
* **Ticket integration:** MCP servers connect Claude to JIRA or Linear so it can read a ticket before working on it.
* **Language servers:** LSP plugins such as `typescript-lsp` and `pyright-lsp` for code intelligence.

## How to use it
Browse `.claude/` in the repository: `settings.json` for hooks, `agents/` for the review agent, `skills/` for convention documents and `.mcp.json` for the ticket servers. Start with one skill that documents your most repeated convention and one formatting hook, then add more once they prove useful.

## Caution
Hooks run commands automatically on every matching event. Read each hook script before copying it, and adjust paths and commands to your project.
