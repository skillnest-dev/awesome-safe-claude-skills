---
url: https://skillnest.dev/skills/mingli-master/
title: "mingli-master: Zi Wei Dou Shu Chart Reading Skill for Claude"
description: "mingli-master builds a Zi Wei Dou Shu (Purple Star) birth chart with exact Python calculation, rule-based pattern checks and an HTML report. Install and caveats."
h1: "mingli-master: Zi Wei Dou Shu Birth Chart Reports in Claude Code"
repo: "learnwithu/mingli-master"
---

# mingli-master: Zi Wei Dou Shu Birth Chart Reports in Claude Code

## What it does
mingli-master ("命理解读师", learnwithu/mingli-master) is an agent skill for Zi Wei Dou Shu (Purple Star astrology), a traditional Chinese fortune-telling system. You enter birth details and it produces a styled HTML chart reading. The README is in Chinese.

## How it works
* **Exact chart calculation in Python** with the iztro-py library, so the chart itself is computed, not guessed by the model.
* **A deterministic rule engine** decides the chart's patterns; the AI writes the readable interpretation on top.
* It combines methods from the Sanhe and Zhongzhou schools, with an optional palm-reading cross-check.
* The report covers the overall pattern, temperament, career and money, relationships, the current ten-year period, a yearly pressure table and more, with a "classic" (gold and black) or "cyber" theme switch.

## Install
First install the calculation library:
```bash
python3 -m pip install iztro-py --user
```
Then tell your agent "install this skill: https://github.com/learnwithu/mingli-master", or use the skills CLI:
```bash
npx skills add learnwithu/mingli-master
```
Manual install: put the folder in `~/.claude/skills/mingli-master/` (Claude Code) or the equivalent folder for Codex or Cursor.

## Keep it in perspective
Fortune telling is a cultural practice and entertainment, not evidence-based advice. Do not use a chart reading to make health, money, career or relationship decisions. Birth details are personal data, so only enter your own, or someone else's with their permission.
