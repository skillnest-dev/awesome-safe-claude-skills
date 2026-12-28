---
url: https://skillnest.dev/skills/anima/
title: "Anima: Interactive, Sourced Biology Figures from Claude Code"
description: "Anima is a Claude Code skill that turns a biology question into a live isometric figure with real structures, a toggleable mechanism and a citation for every number."
h1: "Anima: Interactive Biology Figures with Sources"
repo: "Garinmckayl/anima"
---

# Anima: Interactive Biology Figures with Sources

## What it does
Anima (Garinmckayl/anima) is a Claude Code skill for science graphics. Ask for a biology figure, such as how two substances act differently at a synapse, and it builds a live, standalone page: real structures drawn in isometric view, a mechanism you can switch on and off, a readout driven by one small model, and a citation for every number on screen.

## The standard it holds itself to
Most science graphics are either static diagrams or confident animations with no sources. Anima's rules:
* **Show the real structure.** Receptors, transporters, vesicles, brain regions and skeletal formulas are drawn as what they are. A mechanical metaphor is allowed only when it is labelled as one.
* **Every number is cited.** Half-lives, homology figures and trial sizes carry their source and conditions on the page. Numbers that could not be verified are left out, not rounded into something plausible.
* **Say how sure it is.** Each figure separates what is established from what is one leading model, and animal work from human work.

## Install
```bash
npx skills add Garinmckayl/anima -g -a claude-code
```
Then ask Claude Code for a figure in plain language. Live examples and documentation are on the project's Anilogy site.

## Good uses and limits
Useful for teaching, explainers and study notes where you want readers to check the sources. It is a visual explanation tool, not medical advice; check the cited sources before relying on any number, and have figures for publication reviewed by someone in the field.
