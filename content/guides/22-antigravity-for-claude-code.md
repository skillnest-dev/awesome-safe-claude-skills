---
url: https://skillnest.dev/skills/antigravity-for-claude-code/
title: "Antigravity for Claude Code (yuting0624): Install & Setup"
description: "Run Gemini via Antigravity CLI as a collaborating sub-agent inside Claude Code (yuting0624/antigravity-for-claude-code). Cross-model review & cost savings."
h1: "Antigravity for Claude Code — Gemini Sub-Agent & Cross-Model Routing Plugin"
repo: "yuting0624/antigravity-for-claude-code"
---

# Antigravity for Claude Code — Gemini Sub-Agent & Cross-Model Routing Plugin

## What Antigravity for Claude Code Does
Antigravity for Claude Code (`yuting0624/antigravity-for-claude-code`) is a community Claude Code plugin that lets you run the Antigravity CLI (`agy`, powered by Gemini models by default) as a collaborating executor sub-agent right inside Claude Code. Its core architecture splits judgment from bulk execution: **Claude Code conducts architecture, verification, and final review**, while **Gemini handles repetitive multi-file implementation, test runs, and grounded web research** at lower token cost.

In benchmarked multi-agent builds and replayed real-world pull requests, delegating large tasks in full handoff mode with test-gated verification cut overall cost substantially on big changes while giving you an independent second model family to review diffs.

## Core Commands & Workflows
* `/antigravity:delegate [--tier flash|pro]`: Hands a well-scoped bulk or repetitive subtask to `agy` under digest-only output rules, then lets Claude verify the diff.
* `/antigravity:review [--adversarial]`: Runs an independent cross-model code review of your current Git diff so Gemini catches blind spots Claude missed, and Claude reconciles findings.
* `/antigravity:research [--tier flash|pro]`: Orchestrates grounded web research where `agy` gathers sources and Claude verifies citations across at least two references.
* `/antigravity:status` / `:result` / `:cancel`: Manages asynchronous background delegation jobs during interactive sessions.

## Prerequisites & Setup
You need both **Claude Code** and an authenticated **Antigravity CLI (`agy`)** (via Google OAuth, Vertex AI ADC, Gemini API key, or Enterprise LLM Gateway) on macOS, Linux, or WSL:

```bash
/plugin marketplace add yuting0624/antigravity-for-claude-code
/plugin install antigravity@antigravity-for-claude-code
/antigravity:setup
```
Run the plugin's `doctor` check to verify `agy models` and authentication before delegating your first task.

## When Delegation Actually Saves Money
| Task Profile | Recommended Mode | Why |
| :--- | :--- | :--- |
| **Tiny one-off edits (< 50 lines)** | Run solo in Claude Code | Delegation overhead exceeds savings |
| **Large multi-file features / refactors** | Batch handoff + `--digest` | Collapses Claude `cache_read` and cuts cost |
| **Pre-merge security & logic audit** | `/antigravity:review --adversarial` | Independent second-model perspective |

## Safety & Permissions Note
Always verify `agy` output by re-running test gates yourself in a clean state—never trust a sub-agent's self-reported pass status blindly. Use `agy-trace --audit --last` to inspect non-zero command exits in the JSONL transcript, and never pass `--yolo` outside an isolated sandbox or throwaway directory. Native Windows Git Bash is not recommended for headless delegation; use macOS, Linux, or WSL.

## Related Skills & Guides
Pair with [RTK (Rust Token Killer)](/skills/rtk/) to keep test logs lean, [ECC (Everything Claude Code)](/skills/ecc/), and our [Claude Code code review guide](/how-to/claude-code-code-review/).

## FAQ
**Is Antigravity for Claude Code an official Google or Anthropic plugin?**
No. It is an independent open-source community project not affiliated with Google or Anthropic.

**Why does the plugin enforce `--digest` summaries from Gemini?**
Returning compact digests instead of raw multi-thousand-line logs prevents Claude's prompt cache and context window from ballooning, which is the biggest lever for cost savings.

**Can I run headless delegation on Windows?**
Native Windows Git Bash/MSYS can hang without a real ConPTY console; run from WSL, macOS, or Linux for reliable headless execution.
