---
url: https://skillnest.dev/skills/impeccable/
title: "Impeccable Claude Skill (pbakaus/impeccable): Install & Commands"
description: "Eliminate AI UI slop in Claude Code, Cursor, and Codex with Impeccable (pbakaus/impeccable). 24 design commands, 62 deterministic rules, and live mode."
h1: "Impeccable — Design Vocabulary & 62-Rule UI Auditor for Claude Code"
repo: "pbakaus/impeccable"
---

# Impeccable — Design Vocabulary & 62-Rule UI Auditor for Claude Code

## What Impeccable Does
Impeccable (`pbakaus/impeccable`, Apache-2.0 license) gives Claude Code and 15+ other coding agents a precise design vocabulary so you stop writing vague prompts like *"make it pop"* and stop shipping recognizable AI-slop interfaces (cards nested inside cards, gray text on colored panels, rounded-square icon tiles above every heading). It combines **24 targeted design commands** (`shape`, `critique`, `audit`, `polish`, `bolder`, `harden`, `adapt`, `live`) with a **local 62-rule deterministic slop detector** that runs with zero LLM calls and zero API keys.

Impeccable works across Claude Code, Codex CLI, Cursor, GitHub Copilot, Gemini CLI, and Google Antigravity, making it ideal for teams that build web interfaces across multiple frameworks (Astro, Next.js, Vite, SvelteKit, Nuxt, and plain HTML).

## Key Capabilities
* **24 structured `/impeccable` commands:** Steer specific moves—`critique` scores usability heuristics, `audit` ranks accessibility and responsive issues from `P0` (blocking) to `P3` (polish), and `polish` or `bolder` refines a named component.
* **62-rule zero-LLM detector:** Scans source code and rendered pages locally for cramped padding, skipped headings, contrast failures, and AI UI clichés, returning exit code `2` so it plugs straight into CI or pull requests.
* **Two-file project memory (`PRODUCT.md` & `DESIGN.md`):** Run `/impeccable init` and `/impeccable document` once so every future edit stays faithful to your existing colors, typography, and user constraints.
* **Automatic design hook & Live Mode:** Optional agent hook checks every UI file edit before completion, while `/impeccable live` overlays your local dev server so you can click elements and hot-swap variants directly into source.

## Install Command
```bash
npx impeccable install
```
Reload Claude Code, then run `/impeccable init` in your project root (or `$impeccable init` in Codex CLI).

## Example Commands
* `/impeccable critique the pricing cards`
* `/impeccable audit the home page`
* `/impeccable bolder the hero section`
* `/impeccable live`

## When to Use vs. When to Skip
* **Use Impeccable** when iterating on existing web UI, enforcing a real design system across multiple developers, or adding automated UI quality gates to CI.
* **Skip** for pure backend APIs, CLI-only tools, or data pipelines—the author explicitly scopes Impeccable to frontend interfaces.

## Safety & Permissions Note
Accept the optional design hook only after reviewing what the installer writes to your local config. Keep `/impeccable live` strictly on your local development server—never inject live-mode overlays into production deployments or weaken a production Content Security Policy (CSP).

## Related Skills & Guides
Compare with [Scroll Craft](/skills/scroll-craft/) for scroll-driven launch pages, [Ryugi](/skills/ryugi/) for visual artboard collaboration, and our [Claude Code UI design guide](/how-to/claude-code-ui-design/).

## FAQ
**Does Impeccable send my code or designs to an external server?**
No. The 62-rule detector runs 100% locally without an LLM or external API key; normal design commands execute through whichever coding agent you already run.

**How is Impeccable different from Anthropic's `frontend-design` skill?**
`frontend-design` is a lightweight prompt baseline, whereas Impeccable is a full 24-command design system with `PRODUCT.md`/`DESIGN.md` persistence, browser Live Mode, and a deterministic 62-rule linter.

**Is Impeccable free for commercial projects?**
Yes. The skill, CLI, and 62-rule detector are open-source under the Apache-2.0 license.
