---
url: https://skillnest.dev/skills/kubai-icons/
title: "Kubai Icons: Animated Icon Skill and 5,400+ Free Icons"
description: "Kubai Icons is an agent skill that draws animated icons in one consistent style, plus 5,400+ open-source icons for React, Vue, Svelte, SwiftUI and more."
h1: "Kubai Icons: Animated Icon Skill for Claude Code and Codex"
repo: "kubai087/kubai-icons"
---

# Kubai Icons: Animated Icon Skill for Claude Code and Codex

## What it does
Kubai Icons (kubai087/kubai-icons) is an agent skill that draws animated icons in one consistent style, plus more than 5,400 open-source icons drawn with it for React, Vue, Svelte, Solid, SwiftUI, Go and plain JavaScript. Give Claude Code or Codex a product and it draws the icons that product needs, with the rules, engine and self-check that keep every icon in one hand.

## Features
* **One consistent hand:** the skill carries the drawing rules and a self-check that compares its own screenshots over several rounds.
* **5,400+ ready icons** in packages for the main frameworks, browsable on icons.kubai.design.
* **Style engine:** reshape the line set from round to sharp with `npx kubai-icons-style@latest sharp`.
* **Model advice:** the author recommends a capable model that can read images; it was developed and blind-tested with Claude Opus 5.5.

## Install
```bash
git clone https://github.com/kubai087/kubai-icons.git ~/.claude/skills/kubai-icons
```
Commands are copied from the project's README; check it for updates before you run them, and read the safety scan on this page first.

## Example prompts
* `Draw the icons my habit tracker app needs in Kubai style`
* `Add a loading animation to these five icons`

## When to use it
* **Use it when** you want animated icons that match each other, or a free icon set with framework packages.
* **Skip it when** you need icons drawn in your own brand style from your tokens: [generate-icons](/skills/generate-icons/) is built for that.

## FAQ
**Is Kubai Icons free?**  
The icons and icon packages are MIT. The style engine has its own licence: free in any product, but not in another icon library or icon tool.

**How do I install the Kubai Icons skill?**  
Clone it into your skills folder as kubai-icons (~/.claude/skills for Claude Code, ~/.agents/skills for Codex) and restart the agent.

**Which frameworks are supported?**  
React, Vue, Svelte, Solid, SwiftUI, Go and plain JavaScript.

## Related
[generate-icons](/skills/generate-icons/) · [Best UI design skills](/best/design/) · [animation-styles](/skills/animation-styles/)
