---
url: https://skillnest.dev/skills/dsh-claude-agent/
title: "Claude Agent for DeepSeek Harness (clioo/dsh-claude-agent)"
description: "A DeepSeek Harness provider that runs your own signed-in Claude Code binary through the official Claude Agent SDK, without touching your credentials. How it works."
h1: "Claude Agent Provider for DeepSeek Harness"
repo: "clioo/dsh-claude-agent"
---

# Claude Agent Provider for DeepSeek Harness

## What it is
dsh-claude-agent (clioo/dsh-claude-agent) adds a `claude-agent` model provider to DeepSeek Harness, following the design opencode uses for its own claude-agent provider. It runs the `claude` program you already installed through Anthropic's official Claude Agent SDK. Claude Code keeps its own sign-in, client and requests; the plugin only wraps DeepSeek Harness's interface, tools and history around it.

## Why the design matters
The author's rule: do not become a third-party client for subscription credentials. So the plugin:
* never reads `~/.claude/.credentials.json`, runs no OAuth flow and has no login screen;
* lets every model request be made by your own `claude` binary, on your machine, under your own account;
* collects, stores, proxies and replays nothing; it only passes documented SDK options and environment variables;
* does not modify the binary.

It reports more than 90% prompt-cache hits in steady use (96 to 100% per tool round in the author's tests on Claude Code 2.1.317).

## Requirements and install
* DeepSeek Harness 0.2.1 or later.
* Claude Code 2.1.248 or later, installed and signed in (`claude --version`, `claude auth login`), with `claude` on your PATH or set as `executable` in the plugin config.

In DeepSeek Harness Desktop, open the Plugin Manager and install the bundle from the repository. It adds one row, `claude-agent`, and disables nothing else.

## Note
The project is not affiliated with Anthropic, opencode or DeepSeek. Usage still counts against your own Claude plan, under Anthropic's terms for that plan.
