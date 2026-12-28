---
url: https://skillnest.dev/skills/hindsight/
title: "Hindsight: Long-Term Memory for Claude Code and Other Agents"
description: "Hindsight gives Claude Code, Codex and Cursor long-term project memory built from git history and past sessions. Install command, how it works, MCP server."
h1: "Hindsight: Agent Memory That Learns, for Claude Code and More"
repo: "hindsightai/hindsight"
---

# Hindsight: Agent Memory That Learns, for Claude Code and More

## What it does
Hindsight (hindsightai/hindsight, MIT, formerly Vectorize) is an open-source memory system for AI agents. Most agent memory recalls conversation history; Hindsight aims to make agents that learn over time. Its README reports state-of-the-art results on the LongMemEval long-term memory benchmark, with live per-model accuracy, latency and cost published at benchmarks.hindsight.ai.

## For coding agents
One package gives CLI coding agents long-term project memory. It builds a memory bank per repository from git history and past sessions, injects it when the agent starts working, and keeps curated pages on architecture, conventions and work in progress:
```bash
npx @vectorize-io/hindsight-coding-agents install claude-code   # one agent
npx @vectorize-io/hindsight-coding-agents install all           # every detected agent
```
It supports Claude Code, Codex CLI, Cursor CLI, GitHub Copilot CLI, opencode, Cline CLI, Antigravity CLI, Devin CLI and others. Ingestion is automatic, so there is no separate setup command.

## Other ways in
* **MCP server:** every Hindsight server has a built-in MCP endpoint, one per memory bank, on by default.
* **Integrations:** LangGraph, LlamaIndex, CrewAI, Pydantic AI, the OpenAI Agents SDK, Vercel AI SDK, n8n, Zapier and more.
* **Core operations:** retain, recall and reflect, with observations, mental models and decision models stored in banks.

## Before you install
* A project memory built from git history and sessions can contain secrets you once pasted. Check what lands in the bank, and keep it local if the repo is private.
* "install all" wires every agent it detects; install for one agent first to see what it changes.

Commands are copied from the project's README; check it for updates before you run them.
