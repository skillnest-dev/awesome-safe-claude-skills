---
url: https://skillnest.dev/skills/academic-humanizer/
title: "AIScientists-Dev/academic-humanizer: Install with git clone"
description: "Strip AI tells from research papers without losing rigor. Academic Humanizer (AIScientists-Dev) enforces evidence-bound verbs and preserves all citations."
h1: "Academic Humanizer — Evidence-Bound Scholarly Editing Skill for Claude Code"
repo: "AIScientists-Dev/academic-humanizer"
---

# Academic Humanizer — Evidence-Bound Scholarly Editing Skill for Claude Code

## What Academic Humanizer Does
Academic Humanizer (`AIScientists-Dev/academic-humanizer`) is a specialized Claude Code skill built to clean up AI-assisted research papers, grant proposals, and technical manuscripts while keeping the rigorous, evidence-bound tone scholarship demands. General humanizer prompts often ruin academic papers by making prose chatty, dropping statistical caveats, or accidentally altering citations. Academic Humanizer takes the opposite approach: it strips academic AI tells without casualizing your voice and enforces one strict rule—every claim must earn its number, table, or citation, and no verb may be stronger than its evidence.

The README says it does not change a number or a reference, and the skill is explicitly designed for clarity and scholarly discipline rather than evading AI-use disclosure policies.

## What it cleans up
* **Claims stronger than the data:** no verb stronger than the evidence, for example "prove" becomes "show empirically".
* **Generic AI phrasing:** trims phrases such as "paves the way", "extensive experiments", "to the best of our knowledge" and openers like "In recent years...".
* **AI word habits:** words like delve, underscore and tapestry, rule-of-three lists, very long sentences and em-dashes.
* **Vague magnitudes:** turns them into attributed ranges, while keeping hedges that the evidence actually calls for.

## Install Command
```bash
git clone https://github.com/AIScientists-Dev/academic-humanizer.git ~/.claude/skills/academic-humanizer
```

## Before & After Example
* **Before:** *"We conduct extensive experiments on a wide range of datasets and prove that our novel method significantly outperforms all prior approaches."*
* **After:** *"We evaluate on ImageNet, CIFAR-100, and iNaturalist. Our method improves held-out accuracy by 4–7 points over the strongest baseline (Table 3; p < 0.01, paired test)."*

## When to Use vs. When to Skip
* **Use Academic Humanizer** on LaTeX (`.tex`) or Markdown research manuscripts, conference rebuttals, abstracts, and thesis chapters.
* **Skip** for blog posts or marketing landing pages (use [Humanizer](/skills/humanizer/) instead) or Indonesian-language papers (use [Humanizer Indonesia](/skills/humanizer-indonesia/)).

## Safety & Integrity Note
Because this skill edits manuscripts directly, run it on a Git-tracked branch and review every diff line by line to confirm no equations, `\cite{}` keys, or statistical claims were altered. Always follow your target journal or conference's AI-disclosure guidelines.

## Related Skills & Guides
Compare with [Humanizer](/skills/humanizer/) for general English, [ASD-STE100 Skill](/skills/asd-ste100-skill/) for technical SOPs, and our [Humanize AI Text in Claude Code guide](/how-to/humanize-ai-text-claude/).

## FAQ
**Does Academic Humanizer alter my numbers, tables, or LaTeX citations?**
No. Its core constraint is preserving every numerical result, figure reference, and citation key while tightening prose around them.

**Is Academic Humanizer meant to bypass AI detectors or journal disclosure rules?**
No. It is an academic editing and precision tool—authors remain responsible for truthful methodology and journal AI-use disclosures.

**Can I run it on a single section like the Introduction or Related Work?**
Yes. Editing one `.tex` or `.md` section at a time produces the cleanest diffs and makes claim-by-claim verification much faster.
