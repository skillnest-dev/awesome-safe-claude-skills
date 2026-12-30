# 24 Claude Code skills rated low risk by the SkillNest scan

Picked from the 7,131 skills SkillNest.dev scans every week: popular on skills.sh, useful for one clear job,
and rated **low risk** by the scan: no dangerous patterns (hidden instructions, secret uploads, `curl | sh` and similar).
All scanned on 2026-12-30.

Each skill is free on its author's GitHub and is their work, under their own license. SkillNest doesn't make, host or
sell any of them, and listing one doesn't mean its author endorses SkillNest.

The notes in parentheses are not warnings. They describe what the skill can do, so you know what to look at:
"ships scripts" means it includes code Claude may run; "reads environment variables" usually means an API key;
"its code mentions X" means that web address appears in its files, not that it sends data there.

"Low risk" is an automated pattern scan, not an audit. Before installing, still run the ten-minute check in
[CHECKLIST.md](CHECKLIST.md), and open the skill's SkillNest page for its current result: skills change after this
list was made.

## How to install

- **With the skills CLI** (needs Node.js 22.20 or later): run the `npx skills add …` command shown for each skill.
  It asks which agents to install to (choose Claude Code) and whether to install for this project or globally (it
  preselects your last choice): pick Project first. Some entries are bundles of many skills; the installer lets you
  pick single ones.
- **By hand:** find the folder that contains the skill's `SKILL.md` (in a repo with several skills it is usually
  `skills/<name>/`) and copy that folder, not the whole repo, so you end up with `.claude/skills/<name>/SKILL.md`
  in your project (or `~/.claude/skills/<name>/SKILL.md` to use it everywhere).
- Start a new Claude Code session and type `/skills` to check that it loaded.

## Coding habits

### Matt Pocock's skills
Matt Pocock's personal set of engineering skills, for example grill-me (a relentless interview to sharpen a plan), tdd and diagnosing-bugs. Its git-guardrails skill asks before editing your global settings.

- Install: `npx skills add mattpocock/skills`
- Scan: low risk (ships scripts that run on your machine; reads environment variables, usually API keys; its code mentions dashboard.stripe.com).
- Bundle of many skills: when the installer asks, select only the one or two you need.
- Details, files and scan history: https://skillnest.dev/skills/mattpocock-skills/#safety

### Waza
Engineering habits as skills: think (turn a rough idea into an approved plan before coding), hunt (find the root cause before fixing a bug), check (review a diff or PR before shipping), plus write, read, learn and ui.

- Install: `npx skills add tw93/Waza`
- Scan: low risk (ships scripts that run on your machine).
- Bundle of many skills: when the installer asks, select only the one or two you need.
- Details, files and scan history: https://skillnest.dev/skills/waza/#safety

### Elephant Goldfish Model
A design-and-review method for working with agents (brainstorm, draft, review loops, drift reports), published under Google's GitHub org but not an official Google product. Its egm-bootstrap skill writes README.md files across your repo.

- Install: `npx skills add google/elephant-goldfish-model`
- Scan: low risk (instructions only, no scripts).
- Bundle of many skills: when the installer asks, select only the one or two you need.
- Details, files and scan history: https://skillnest.dev/skills/elephant-goldfish-model/#safety

### Rederive
Quizzes you with Socratic questions so you re-derive why AI-written code is designed the way it is, and can defend it in a review or interview.

- Install: `npx skills add EricJujianZou/rederive`
- Scan: low risk (ships scripts that run on your machine).
- Details, files and scan history: https://skillnest.dev/skills/rederive/#safety


## UI and frontend design

### Taste Skill
Gives Claude design taste for web pages: art direction, reference images and a browser check of the result instead of generic AI layouts. Needs Node.js 22 or later (the skills CLI itself needs 22.20 or later) and a local Chrome or Edge.

- Install: `npx skills add Leonxlnx/taste-skill`
- Scan: low risk (ships scripts that run on your machine; adds a Stop hook (in its SKILL.md) that runs its Node checker at the end of a turn, for up to 10 minutes; reads environment variables, usually API keys).
- Bundle of many skills: when the installer asks, select only the one or two you need.
- Details, files and scan history: https://skillnest.dev/skills/taste-skill/#safety

### Dashboard Design Skill
Guides dashboard UI work: KPI tiles, charts, date pickers, ranked lists, empty and error states, layouts, and a final screenshot check.

- Install: `npx skills add abdiraimov-otabek/dashboard-design-skill`
- Scan: low risk (instructions only, no scripts).
- Details, files and scan history: https://skillnest.dev/skills/dashboard-design-skill/#safety

### Apple Design Skill
Reviews your app's UI against Apple's Human Interface Guidelines; works for Flutter, Tauri, Electron and React Native as well as native apps.

- Install: `npx skills add dickwu/apple-design-skill`
- Scan: low risk (instructions only, no scripts).
- Details, files and scan history: https://skillnest.dev/skills/apple-design-skill/#safety


## Documents, data and diagrams

The four document skills and Skill Creator come from Anthropic's public anthropics/skills repo (Apache 2.0), which Anthropic describes as examples for demonstration and education; they are not a supported product.

### DOCX (Anthropic)
Create, read and edit Word documents (.docx/.dotx). Its scripts need Python, and converting to PDF or from old .doc files needs LibreOffice.

- Install: `npx skills add anthropics/skills --skill docx`
- Scan: low risk (ships scripts that run on your machine; reads environment variables, usually API keys).
- Details, files and scan history: https://skillnest.dev/skills/docx/#safety

### PPTX (Anthropic)
Create and edit PowerPoint decks. Its scripts use Node.js (pptxgenjs) and Python, and previews or .ppt conversion need LibreOffice.

- Install: `npx skills add anthropics/skills --skill pptx`
- Scan: low risk (ships scripts that run on your machine; reads environment variables, usually API keys).
- Details, files and scan history: https://skillnest.dev/skills/pptx/#safety

### XLSX (Anthropic)
Open, edit, create and clean spreadsheets (.xlsx, .csv, .tsv) with formulas and formatting. Its scripts need Python.

- Install: `npx skills add anthropics/skills --skill xlsx`
- Scan: low risk (ships scripts that run on your machine; reads environment variables, usually API keys).
- Details, files and scan history: https://skillnest.dev/skills/xlsx/#safety

### PDF (Anthropic)
Read, write, merge, split, OCR and fill PDF forms. Its scripts need Python.

- Install: `npx skills add anthropics/skills --skill pdf`
- Scan: low risk (ships scripts that run on your machine).
- Details, files and scan history: https://skillnest.dev/skills/pdf/#safety

### Frontend Slides
Builds presentation slides as a web page using Claude's frontend skills. It can offer to publish a deck to a public Vercel URL; it asks first.

- Install: `npx skills add zarazhangrui/frontend-slides`
- Scan: low risk (ships scripts that run on your machine; runs shell commands from its scripts; its code mentions vercel.com).
- Details, files and scan history: https://skillnest.dev/skills/frontend-slides/#safety

### Archify
Turns an idea, plan or codebase into an interactive diagram or one-page explainer, with 10 diagram types, architecture reviews and PR walkthroughs.

- Install: `npx skills add tt-a1i/archify`
- Scan: low risk (ships scripts that run on your machine; reads environment variables, usually API keys; runs shell commands from its scripts; its code mentions archify.si, get.jenkins.io, www.rust-lang.org).
- Bundle of many skills: when the installer asks, select only the one or two you need.
- Details, files and scan history: https://skillnest.dev/skills/archify/#safety

### Diagram Design
Draws clean, editorial-style diagrams (54 types) as self-contained HTML and SVG files, without Mermaid.

- Install: `npx skills add cathrynlavery/diagram-design`
- Scan: low risk (ships scripts that run on your machine).
- Details, files and scan history: https://skillnest.dev/skills/diagram-design/#safety


## Writing

Humanizer and Avoid AI Writing do the same job; install one. Humanizer is instructions only; Avoid AI Writing also ships scripts.

### Humanizer
Removes common signs of AI-generated writing from text.

- Install: `npx skills add blader/humanizer`
- Scan: low risk (instructions only, no scripts).
- Details, files and scan history: https://skillnest.dev/skills/humanizer/#safety

### Avoid AI Writing
Audits and rewrites text to remove common AI writing patterns.

- Install: `npx skills add conorbronsdon/avoid-ai-writing`
- Scan: low risk (ships scripts that run on your machine; reads environment variables, usually API keys; runs shell commands from its scripts; its code mentions huggingface.co, opencode.ai, spec.commonmark.org).
- Bundle of many skills: when the installer asks, select only the one or two you need.
- Details, files and scan history: https://skillnest.dev/skills/avoid-ai-writing/#safety

### ASD-STE100 Simplified Technical English
Rewrites technical text in ASD-STE100 Simplified Technical English (short sentences, approved words), useful for manuals and docs read by non-native speakers.

- Install: `npx skills add danyuchn/asd-ste100-skill`
- Scan: low risk (ships one script that runs on your machine: `scripts/ste-lint.py`).
- Details, files and scan history: https://skillnest.dev/skills/asd-ste100-skill/#safety


## Product and marketing

### Marketing Skills
A set of marketing skills: conversion optimization, copywriting, SEO, analytics and growth engineering.

- Install: `npx skills add coreyhaines31/marketingskills`
- Scan: low risk (ships scripts that run on your machine; the ad-platform skills need your ad-account credentials).
- Bundle of many skills: when the installer asks, select only the one or two you need.
- Details, files and scan history: https://skillnest.dev/skills/marketingskills/#safety

### PM Skills
72 product-management skills, from discovery and strategy to launch and growth. Its 42 workflow commands need the plugin install described in its README.

- Install: `npx skills add phuryn/pm-skills`
- Scan: low risk (ships scripts that run on your machine; its code mentions www.productcompass.pm).
- Bundle of many skills: when the installer asks, select only the one or two you need.
- Details, files and scan history: https://skillnest.dev/skills/pm-skills/#safety


## Mobile

Pick the one that matches your stack: Expo for React Native, SwiftUI for native iOS, Compose for native Android.

### Expo skills (official)
Expo's official skills for React Native apps: Expo Router, dev builds, EAS Build, EAS Update, hosting and more.

- Install: `npx skills add expo/skills`
- Scan: low risk (ships scripts that run on your machine; reads environment variables, usually API keys; runs shell commands from its scripts; its code mentions firegoat.ai, semver.org).
- Bundle of many skills: when the installer asks, select only the one or two you need.
- Details, files and scan history: https://skillnest.dev/skills/expo-skills/#safety

### SwiftUI Pro
Paul Hudson's SwiftUI Pro skill: reviews and helps Claude write modern, idiomatic SwiftUI and avoid outdated APIs.

- Install: `npx skills add twostraws/SwiftUI-Agent-Skill`
- Scan: low risk (instructions only, no scripts).
- Details, files and scan history: https://skillnest.dev/skills/swiftui-agent-skill/#safety

### Compose Skill
Jetpack Compose guidance for native Android apps, backed by links to the real androidx source code.

- Install: `npx skills add aldefy/compose-skill`
- Scan: low risk (instructions only, no scripts).
- Details, files and scan history: https://skillnest.dev/skills/compose-skill/#safety


## Notes and knowledge

### Obsidian Skills
Teaches Claude to work with Obsidian vaults and their formats: Markdown, Bases and JSON Canvas.

- Install: `npx skills add obsidianmd/obsidian-skills`
- Scan: low risk (ships scripts that run on your machine).
- Bundle of many skills: when the installer asks, select only the one or two you need.
- Details, files and scan history: https://skillnest.dev/skills/obsidian-skills/#safety


## Make your own skills

### Skill Creator (Anthropic)
Anthropic's skill for writing, testing and improving your own Claude Code skills.

- Install: `npx skills add anthropics/skills --skill skill-creator`
- Scan: low risk (ships scripts that run on your machine; reads environment variables, usually API keys).
- Details, files and scan history: https://skillnest.dev/skills/skill-creator/#safety

