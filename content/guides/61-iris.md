---
url: https://skillnest.dev/skills/iris/
title: "Iris: 17 Scientific Visualization Skills for Claude Code"
description: "Iris is 17 open-source skills for scientific figures, anatomy drawings and graphical abstracts in Claude Code, Codex and OpenCode, with repeatable checks."
h1: "Iris: Scientific Figure and Visualization Skills for Coding Agents"
repo: "JLSteenwyk/iris"
---

# Iris: Scientific Figure and Visualization Skills for Coding Agents

## What it does
Iris is a collection of 17 scientific visualization skills by Jacob L. Steenwyk. They turn a data table into a scientific figure, draw the anatomy behind a measurement or build a graphical abstract, and each worked example comes with a prompt, source files and a repeatable check. It includes redraws of published Cell, Nature and Science panels with numerical checks, and a colorblind-friendly skill.

## Features
* **From table to figure:** turn a data table into a publication figure, draw the anatomy behind a measurement or build a graphical abstract.
* **Checked examples:** each worked example has a prompt, source files and a check you can repeat.
* **Paper redraws:** original panels from Cell, Nature and Science beside Iris redraws, with sources and numerical checks.
* **Specialist skills:** 16 extra skills such as colorblind-friendly; install only the ones you need with `--skill`.

## Install
```bash
npx skills@latest add JLSteenwyk/iris
```
Commands are copied from the project's README (JLSteenwyk/iris); check it before you run them, and read the safety scan on this page first.

## Example prompts
* `Use the iris skill to plot paired measurements from measurements.csv and export an editable SVG`
* `Make this figure colorblind-friendly`

## FAQ
**How do I install only the main skill?**  
`npx skills@latest add JLSteenwyk/iris --skill iris`.

**Does it work with OpenCode?**  
Yes: `npx skills@latest add JLSteenwyk/iris -a opencode --skill '*' -y`.

## Related
[Paper Search Pro](/skills/paper-search-pro/) · [Best research skills](/best/research/) · [Best data analysis skills](/best/data/)
