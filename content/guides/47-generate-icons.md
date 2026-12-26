---
url: https://skillnest.dev/skills/generate-icons/
title: "generate-icons: Icon Library Skill Matching Your Design System"
description: "generate-icons reads your design tokens and draws an original SVG icon set for React, Vue, Svelte or plain SVG, sampled in your UI first. Install and use."
h1: "generate-icons: Original Icon Sets That Match Your Design System"
repo: "sergiobanhos/generate-icons"
---

# generate-icons: Original Icon Sets That Match Your Design System

## What it does
generate-icons (sergiobanhos/generate-icons, MIT) is an agent skill that draws an original icon library matching your project's design system. It reads your tokens, theme, fonts and the icons you already use, writes the style down as a sheet, proves it on a small sample shown next to your real UI, and only then draws the whole set by hand as SVG.

## Features
* **Style from your code:** grid, stroke or fill, corner radius, states and palette per theme, each decision traced to the file and line it came from.
* **A sample first:** 6 to 8 icons rendered in a mock of your sidebar, buttons and empty state, in light and dark, next to your current icons.
* **Output for your stack:** React, Vue, Svelte, React Native or plain SVG components, plus a sprite, CSS for states and dark mode, a manifest and a review catalog.
* **Starter styles:** 8 looks for projects with no design system yet. The icons it makes belong to you.

## Install
```bash
git clone https://github.com/sergiobanhos/generate-icons ~/.claude/skills/generate-icons
```
Commands are copied from the project's README; check it for updates before you run them, and read the safety scan on this page first.

## Example prompts
* `Generate an icon set that matches my Tailwind theme`
* `Draw 40 outline icons for my React dashboard in our style`

## When to use it
* **Use it when** you need custom icons that look like they belong to your product instead of a generic icon pack.
* **Skip it when** an existing library such as Lucide already fits: generate-icons is for when you want your own set.

## FAQ
**Who owns the icons generate-icons makes?**  
You do. The skill is MIT licensed and the generated icons belong to you.

**Which frameworks does it output?**  
React, Vue, Svelte, React Native or plain SVG, plus a sprite and CSS.

**Does it work without a design system?**  
Yes. It offers 8 starter styles such as outline, solid and duotone.

## Related
[Kubai Icons](/skills/kubai-icons/) for animated icons · [Best UI design skills](/best/design/) · [unslop-anything](/skills/unslop-anything/)
