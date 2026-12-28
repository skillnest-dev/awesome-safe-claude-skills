---
url: https://skillnest.dev/skills/sepia/
title: "sepia (Nanako0129/sepia): De-AI Writing Skill for Fiction and Docs"
description: "sepia removes the tells of AI writing at the structure level: fiction narrative repairs and venue rules for release notes, PR replies and postmortems. Install and use."
h1: "sepia: Fix AI Writing Where It Actually Shows"
repo: "Nanako0129/sepia"
---

# sepia: Fix AI Writing Where It Actually Shows

## Why another humanizer
Most humanizer skills change word choice and sentence shape. sepia (Nanako0129/sepia) works one layer down. It cites the StoryScope study (61,608 stories from humans and five frontier models): a classifier using only narrative-structure features detected AI fiction at 93.2% macro-F1, and even after human editors rewrote the surface style, detection only dropped from 95.5% to 93.9%. The tells that survive are architectural: a narrator who explains the theme, one tidy causal plot, emotions shown only as body sensations, no real-world references, linear time, and endings resolved by the hero growing and accepting.

## What it does
* **Fiction:** a three-pass protocol that repairs narrative structure before anyone touches word choice.
* **Professional documents:** separate rules for release notes, PR replies, postmortems, tickets and technical articles, matched to each venue.
* **Four operations:** write, review (diagnose only), refactor (minimal edits) and recreate (full rewrite).
* Calibration for sentence rhythm, including Chinese text.

## Install
sepia is one SKILL.md that follows the Agent Skills standard, so the Skills CLI installs it in 77+ agents:
```bash
npx skills add Nanako0129/sepia -g     # -g = your user scope
npx skills update sepia -g
npx skills remove sepia -g
```
Claude Code, Codex, Grok Build, Antigravity and QwenPaw also get native plugin packages.

## When to use which operation
Use **review** first on text you care about, so you see the diagnosis before anything changes; use **refactor** for small fixes to a draft; save **recreate** for text you are happy to have rewritten. As with any humanizer, use it to make your own writing clearer, not to pass off generated text as personal work where that matters.

Commands are copied from the project's README; check it for updates before you run them.
