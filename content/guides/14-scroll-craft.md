---
url: https://skillnest.dev/skills/scroll-craft/
title: "Scroll Craft: Scroll-Driven Website Skill for Claude Code"
description: "Build editorial, scroll-driven websites in Claude Code and Codex with Scroll Craft (nateherkai/scroll-craft). Design standards, refuse list, and install."
h1: "Scroll Craft — Scroll-Driven Web Design Skill for Claude Code & Codex"
repo: "nateherkai/scroll-craft"
---

# Scroll Craft — Scroll-Driven Web Design Skill for Claude Code & Codex

## What Scroll Craft Does
Scroll Craft (`nateherkai/scroll-craft`) is an agent skill and Claude Code plugin engineered to build editorial, scroll-driven websites that look deliberately art-directed rather than assembled from default AI landing-page templates. Instead of letting a coding agent immediately spit out generic hero sections and three-column icon cards, Scroll Craft enforces an opinionated design workflow—complete with emotional pacing, typography floors, color discipline, depth tools, and browser verification.

It works across Claude Code, Codex, and any coding agent capable of reading instructions, editing frontend files, running dev servers, and inspecting rendered pages in a browser.

## Core Design Standards Enforced
* **Feeling curve before layout:** Maps one emotion and one visual cause per scroll act; if two adjacent acts evoke the same feeling, one is cut as filler.
* **One engineered peak:** Applies the peak-end rule literally by concentrating the asset budget, whitespace, and scroll room on a single centerpiece moment rather than diluting impact across three competing peaks.
* **Strict typography and rhythm:** Caps fonts at two families maximum, tightens tracking at display sizes, enforces 45–75ch line measure, and uses a 4px spacing base with fluid section padding for mobile.
* **Explicit AI-slop refuse list:** Bans identical feature-card grids, `01 / 06` section counters, generic scroll cues, gradient headline text, invented statistics, fake dashboards, and default purple AI gradients.
* **Brand-kit priority:** When pointed at an existing brand guide, hard brand rules override default skill preferences.

## Install Command
```bash
/plugin marketplace add nateherkai/scroll-craft
/plugin install nateherk-design
```
Invoke directly inside Claude Code with `/nateherk-design:scroll-craft`, or clone the repository into your skills directory for Codex and other agents.

## Default Agent Frontend vs. Scroll Craft
| Aspect | Unprompted AI Landing Page | Scroll Craft Workflow |
| :--- | :--- | :--- |
| **Visual hierarchy** | Repeating 3-column icon grids | Single engineered peak + act-by-act pacing |
| **Color & typography** | Default purple gradients, pure black | Six color roles, one accent, 45–75ch measure |
| **Verification** | Ships uninspected JSX/CSS | Built-in engine & browser verification pass |

## When to Use vs. When to Skip
* **Use Scroll Craft** for product launch pages, creator portfolios, brand story sites, and interactive showcase pages where motion and narrative pacing drive conversion.
* **Skip** for dense internal admin tables, documentation portals, or pure utility calculators where instant scannability beats scroll choreography.

## Safety & Permissions Note
Scroll Craft includes a local workflow engine and browser verification commands. Configure a dedicated workspace path via `.scrollcraft.json` or `SCROLLCRAFT_HOME` and inspect bundled scripts before running inside production repositories.

## Related Skills & Guides
Pair Scroll Craft with [Impeccable](/skills/impeccable/) for 62-rule UI slop auditing, [Line-Art Animation](/skills/line-art-animation/) for custom interactive SVG scenes, and our [Claude Code UI design guide](/how-to/claude-code-ui-design/).

## FAQ
**Does Scroll Craft only work in Claude Code?**
No. While it ships as a native Claude Code plugin, the underlying skill instructions and verification workflow also work in Codex and other browser-capable coding agents.

**Can Scroll Craft follow my existing brand guidelines?**
Yes. Point it at your brand kit or design tokens, and Scroll Craft treats your hard brand rules as top-priority inputs.

**Why does Scroll Craft ban gradient text and `01 / 06` counters?**
Those patterns are the most recognizable clichés of generic AI-generated templates; banning them forces cleaner editorial hierarchy and higher visual trust.
