---
url: https://skillnest.dev/skills/rtk/
title: "RTK Skill for Claude Code (rtk-ai/rtk): Cut CLI Tokens up to 90%"
description: "Stop wasting Claude Code context on verbose terminal logs. RTK (rtk-ai/rtk) compresses git, pytest, cargo, and pnpm output to save up to 90% tokens."
h1: "RTK (Rust Token Killer) — Token-Saving CLI & Skill for Claude Code"
repo: "rtk-ai/rtk"
---

# RTK (Rust Token Killer) — Token-Saving CLI & Skill for Claude Code

## What RTK Does
RTK (`rtk-ai/rtk`), short for Rust Token Killer, is a fast, lightweight Rust CLI wrapper and Claude Code workflow tool built to stop noisy terminal output from flooding your context window. Every time Claude Code executes `git log`, `git diff`, `pytest`, `cargo test`, or `pnpm test`, hundreds of lines of passing-test chatter, ANSI escape codes, and duplicated stack traces get billed as input tokens and push earlier architectural instructions out of context.

RTK sits transparently in front of those high-verbosity commands. It strips redundant boilerplate, collapses repeated warnings, groups failing assertions, and returns a compact summary that preserves the exact file paths, line numbers, and error messages Claude Code needs to diagnose and patch the bug.

## Measured Token Savings & Key Features
* **60–90% less command output:** the project's own figures; its demo shows `rtk cargo test` cutting output by 94.2% and `rtk ls` by 82.3%.
* **Savings report (`rtk gain`):** shows how much output RTK saved, with `--graph`, `--history` and `--daily` views.
* **Hook-based Claude Code setup:** `rtk init -g` installs a hook, so when Claude runs `git status` it actually runs `rtk git status`. Claude's built-in Read, Grep and Glob tools pass through unchanged.
* **Telemetry off by default:** the README says telemetry is anonymous and off unless you turn it on.

## Install Command
```bash
brew install rtk
rtk init -g
```
`rtk init -g` adds a Claude Code hook that rewrites shell commands through RTK; restart Claude Code afterwards. *Alternative installer:* `curl -fsSL https://raw.githubusercontent.com/rtk-ai/rtk/refs/heads/master/install.sh | sh`. Another, unrelated crate named `rtk` exists on crates.io, so avoid `cargo install rtk`.

## What changes after setup
You do not need to edit `CLAUDE.md`. After `rtk init -g` and a restart, shell commands Claude Code runs go through RTK automatically. When a failure needs the full raw output, rerun that one command without `rtk`.

## When to Use vs. When to Skip
* **Use RTK** in monorepos, test-heavy Python/Rust/Node codebases, or extended debugging sessions where hitting the context window forces frequent `/compact` resets.
* **Skip RTK** for tiny outputs (under 100 characters), interactive terminal prompts (`git add -p`, interactive rebases), or file lookups already handled better by Claude Code's native Read and Grep tools.

## Safety & Permissions Note
The `rtk` CLI is Apache-2.0 and runs locally; telemetry is off by default. The optional engine and proxy are source-available (BUSL-1.1), and one optional feature sends big file reads to a cheaper model with your own API key. Because the hook rewrites shell commands, check `rtk gain` after setup to confirm what is being wrapped.

## Related Skills & Guides
Combine RTK with [Best Claude Code Skills for Git & GitHub](/best/git/), [T3 Code (t3code)](/skills/t3code/) for cleaner session management, and our [Claude Code write tests guide](/how-to/claude-code-write-tests/).

## FAQ
**Does RTK strip out important error details Claude Code needs to fix a bug?**
No. RTK is tuned to remove passing-test noise and repeated boilerplate while keeping the failing test's panic, assertion and location. If you ever need the untouched stdout, rerun the specific command without the `rtk` prefix.

**How do I verify how many tokens RTK actually saved?**
Run `rtk gain` in your terminal to view a summary of raw output versus compressed output and estimated token savings across recent commands.

**Does RTK work with coding agents other than Claude Code?**
Yes. `rtk init -g` has modes for other agents; Windsurf, for example, gets a rules file instead of a hook (`rtk init -g --agent windsurf`).
