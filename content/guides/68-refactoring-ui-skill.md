---
url: https://skillnest.dev/skills/refactoring-ui-skill/
title: "Refactoring UI Skill for Claude Code: 151 Design Rules"
description: "An unofficial Claude skill built from the book Refactoring UI: 151 rules and a 7-step design review that ranks fixes P0 to P2. Install with /plugin."
h1: "Refactoring UI skill for Claude Code: a design rulebook and reviewer"
repo: "edisonmbli/refactoring-ui-skill"
index: bing
---

# Refactoring UI skill for Claude Code

## What it does
Refactoring UI (edisonmbli/refactoring-ui-skill) turns the book *Refactoring UI* by Adam Wathan and Steve Schoger into **151 rules** an AI coding assistant can actually apply, plus a review layer. AI writes working HTML and CSS, but the result often feels slightly off: everything centered, one spacing value everywhere, indigo or purple accents, every action a solid button, no empty states. This skill is the constraint and the reviewer for that, not a generator.

## How a review works
Ask it to look at a page that "feels off". It works out your stack, renders the page at desktop and mobile widths, then checks seven areas in a fixed order: **hierarchy → spacing → typography → color → depth → images → finish**. The order matters: once hierarchy is fixed, some spacing problems disappear. Every finding is ranked by severity and tied to a rule number, for example:

| Severity | Rule | Now | Fix |
| :--- | :--- | :--- | :--- |
| P0 | §3.6 | A label is as far from its input as from the next group | `mb-1` inside a group, `mb-6` between groups |
| P1 | §2.8 | Three buttons all use the primary style | One primary, the rest secondary or tertiary |

Because the book's author also wrote Tailwind CSS, the book's type, spacing and color scales are Tailwind's defaults, so rules map straight to code.

## Install
```bash
/plugin marketplace add edisonmbli/refactoring-ui-skill
/plugin install refactoring-ui
```
Update later with `/plugin marketplace update refactoring-ui`. You can also `git clone` the repo into your skills folder. Commands are from the project's README; read the safety scan on this page first.

## Example prompts
* "Look at this settings page. Something feels off but I can't say what."
* "Before you build the pricing page, load the Refactoring UI rules for spacing and hierarchy."
* "Review the dashboard at mobile width and fix every P0."

## When to use it
* **Use it when** Claude's UI works but looks generic, or you want a second pass after a generator skill.
* **Skip it when** you need a full design system from nothing: pair it with a generator such as [UI UX Pro Max](/skills/ui-ux-pro-max-skill/).

## FAQ
**Is it an official Refactoring UI product?**
No. It is an independent project, not reviewed or endorsed by the book's authors. The README recommends reading the original book and lists attribution in ATTRIBUTION.md.

**Does it upload my code anywhere?**
The README notes there is no central package registry: `/plugin marketplace add` clones the repo and reads its marketplace file.

**Is the README in English?**
The main README is in Chinese, with an English version (README.en.md) in the repo.

## Related
[Best UI design skills](/best/design/) · [Apple Design](/skills/apple-design-skill/) · [unslop-anything](/skills/unslop-anything/)
