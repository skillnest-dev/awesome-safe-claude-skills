---
url: https://skillnest.dev/skills/rtk/
title: "RTK for Claude Code: Cut CLI Token Usage by 70–90%"
description: "Stop wasting Claude Code context on verbose terminal logs. RTK (rtk-ai/rtk) compresses git, pytest, cargo, and pnpm output to save up to 90% tokens."
h1: "RTK (Rust Token Killer) — Token-Saving CLI & Skill for Claude Code"
repo: "rtk-ai/rtk"
---

# RTK (Rust Token Killer) — Token-Saving CLI & Skill for Claude Code

## What RTK Does
RTK (`rtk-ai/rtk`), short for Rust Token Killer, is a fast, lightweight Rust CLI wrapper and Claude Code workflow tool built to stop noisy terminal output from flooding your context window. Every time Claude Code executes `git log`, `git diff`, `pytest`, `cargo test`, or `pnpm test`, hundreds of lines of passing-test chatter, ANSI escape codes, and duplicated stack traces get billed as input tokens and push earlier architectural instructions out of context.

RTK sits transparently in front of those high-verbosity commands. It strips redundant boilerplate, collapses repeated warnings, groups failing assertions, and returns a compact summary that preserves the exact file paths, line numbers, and error messages Claude Code needs to diagnose and patch the bug.

## Measured Token Savings & Key Features
* **70–90% output compression:** Typical reductions reach roughly 90% on verbose `git log`, `pytest`, and `cargo test` runs, and around 75% on `git status` and `find` outputs.
* **Built-in savings telemetry (`rtk gain`):** Run `rtk gain` at any point to inspect raw vs. compressed character counts and cumulative tokens saved across your project.
* **Native Rust binary speed:** Starts in milliseconds with negligible CPU or memory overhead, so wrapping frequent edit-test loops never slows you down.
* **Simple `CLAUDE.md` integration:** Add a two-line rule telling Claude Code to prefix supported inspection and test commands with `rtk`.

## Install Command
```bash
brew install rtk
rtk init -g
```
`rtk init -g` adds a Claude Code hook that rewrites shell commands through RTK; restart Claude Code afterwards. *Alternative installer:* `curl -fsSL https://raw.githubusercontent.com/rtk-ai/rtk/refs/heads/master/install.sh | sh`. Another, unrelated crate named `rtk` exists on crates.io, so avoid `cargo install rtk`.

## Example `CLAUDE.md` Setup
Add this snippet to your project's `CLAUDE.md` so Claude Code automatically uses RTK on verbose commands:

> "Prefix `git status`, `git log`, `git diff`, `pytest`, `cargo test`, and `pnpm test` with `rtk` to minimize context usage. If a test failure needs full raw output, rerun that single test without `rtk`."

## When to Use vs. When to Skip
* **Use RTK** in monorepos, test-heavy Python/Rust/Node codebases, or extended debugging sessions where hitting the context window forces frequent `/compact` resets.
* **Skip RTK** for tiny outputs (under 100 characters), interactive terminal prompts (`git add -p`, interactive rebases), or file lookups already handled better by Claude Code's native Read and Grep tools.

## Safety & Permissions Note
RTK executes locally as a compiled Rust binary with no cloud relay, telemetry server, or external API key requirement. Even so, keep your `CLAUDE.md` or hook rules scoped strictly to read-only inspection and test runners rather than wrapping destructive deployment or database migration scripts.

## Related Skills & Guides
Combine RTK with [Best Claude Code Skills for Git & GitHub](/best/git/), [T3 Code (t3code)](/skills/t3code/) for cleaner session management, and our [Claude Code write tests guide](/how-to/claude-code-write-tests/).

## FAQ
**Does RTK strip out important error details Claude Code needs to fix a bug?**
No. RTK is tuned to remove passing-test noise and repeated boilerplate while retaining failing assertions, file paths, and root stack frames. If you ever need the untouched stdout, rerun the specific command without the `rtk` prefix.

**How do I verify how many tokens RTK actually saved?**
Run `rtk gain` in your terminal to view a summary of raw output versus compressed output and estimated token savings across recent commands.

**Does RTK work with coding agents other than Claude Code?**
Yes. Because RTK is a standalone CLI wrapper, it works identically with Codex, Aider, Cursor terminal sessions, or any agent that reads standard output.
