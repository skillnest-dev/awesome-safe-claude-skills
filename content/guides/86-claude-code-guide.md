---
url: https://skillnest.dev/skills/claude-code-guide/
title: "Claude Code Guide (zebbern/claude-code-guide): Commands, Config, MCP"
description: "A community reference for Claude Code: install, slash commands, flags, environment variables, MCP, agents, skills, hooks and troubleshooting, all in one README."
h1: "Claude Code Guide: The Community Reference for Every Command"
repo: "zebbern/claude-code-guide"
---

# Claude Code Guide: The Community Reference for Every Command

## What it is
Claude Code Guide (zebbern/claude-code-guide) is a large community reference for Claude Code, kept in one README. It is not a skill you install but a manual you keep open: getting started, configuration and environment variables, slash commands and command-line flags, keyboard shortcuts and Vim mode, plan mode and auto mode, MCP, sub-agents, skills, hooks, security and permissions, automation and troubleshooting. The author notes that commands and model mappings change quickly and that the official Claude Code docs stay authoritative.

## Fast paths in the guide
* **Install:** the official installers, for example `curl -fsSL https://claude.ai/install.sh | bash` on macOS and Linux, `brew install --cask claude-code`, or `npm install -g @anthropic-ai/claude-code`.
* **Commands:** slash commands, CLI flags and a CLI quick reference.
* **Config:** environment variables and the configuration files Claude Code reads.
* **MCP and agents:** connecting MCP servers, writing sub-agents and skills, and setting up hooks.
* **Troubleshoot:** common errors and how to fix them.

## Useful details it covers
* Native installs update themselves; Homebrew, WinGet and Linux package repositories follow their own update flow.
* For an npm install, upgrade with `npm install -g @anthropic-ai/claude-code@latest`, and never with `sudo npm install -g`.
* The security section explains permission modes and what "dangerous mode" skips, so you can decide when it is acceptable.

## How to use it with Claude
Point Claude Code at the README when you need a flag or setting you do not remember, or read the section yourself before changing permissions. For skills specifically, the [SkillNest how-to guides](/how-to/) cover installing, removing and debugging skills step by step.
