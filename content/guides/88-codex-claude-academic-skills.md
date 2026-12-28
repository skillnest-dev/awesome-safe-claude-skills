---
url: https://skillnest.dev/skills/codex-claude-academic-skills/
title: "Academic Skills for Claude Code and Codex: Papers, PPT, MATLAB"
description: "Three academic skills for researchers (Chinese-first): paper writing and rebuttals, academic Word and PowerPoint files, and MATLAB/Python research computing."
h1: "Academic Skills for Claude Code and Codex"
repo: "zLanqing/codex-claude-academic-skills"
---

# Academic Skills for Claude Code and Codex

## What it is
codex-claude-academic-skills (zLanqing) is a pack of three skills for researchers, written mainly for Chinese-speaking academics. All three work in both Claude Code and Codex, and they are meant to be used together.

## The three skills
* **research-writing-skill:** writes and revises paper sections (abstract, introduction, related work, method, experiments, discussion, conclusion), polishes logic and terminology, plans an argument from a rough idea to an outline, and drafts replies to reviewers. Its rules: never invent data, DOIs, journal details or results; keep "original data", "user-confirmed", "inferred" and "suggested" content apart; replace vague words like "significant" or "advanced" with measurable comparisons.
* **office-academic-skill:** produces editable .docx and .pptx files: literature reading reports from a PDF, group-meeting slides, and proposal, mid-term and defense decks, with one key point per slide and action titles that state the conclusion.
* **scientific-toolkit-skill:** research computing and data analysis in MATLAB or Python: simulations, signal processing, statistics, machine learning and paper figures.

## Typical chains
* Paper: scientific-toolkit (analysis and figures), then research-writing (the text), then office-academic (the defense deck).
* Reading: office-academic turns a PDF into a reading report, then a group-meeting deck.

## Install
Clone the repository and copy the skill folders into your skills directory, for example:
```bash
git clone https://github.com/zLanqing/codex-claude-academic-skills.git
cp -r codex-claude-academic-skills/research-writing-skill ~/.claude/skills/
```
The README's own commands use a placeholder user name, so use the zLanqing path above. Default writing language is Chinese, keeping English titles, formulas and references.
