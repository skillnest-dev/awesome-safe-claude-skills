---
url: https://skillnest.dev/skills/animation-styles/
title: "animation-styles: 39 Animation Styles Claude Draws in Code"
description: "animation-styles lets Claude Code retell your story in 39 styles, from whiteboard to ukiyo-e and pixel art, drawn in code with Remotion. Install and prompts."
h1: "animation-styles: 39 Code-Drawn Animation Styles for Claude Code"
repo: "deenukhan/animation-styles"
---

# animation-styles: 39 Code-Drawn Animation Styles for Claude Code

## What it does
animation-styles (deenukhan/animation-styles, MIT) is a free Claude Code skill with 39 animation styles that Claude can draw in code. The same 5-second film, a kettle pouring chai into a clay cup, is redrawn 39 times: whiteboard, chalkboard, watercolour, ukiyo-e, stained glass, papercut, pixel art, silent film, hologram and more. Give Claude your own story and it retells it in the style you pick.

## Features
* **No image or video AI:** every frame is drawn by code (SVG and canvas) with Remotion, so you can open the code and change it.
* **Two-prompt start:** ask Claude to install the skill from its GitHub link, then ask for a 5-second video in a style.
* **Restyle in one line:** say `now make it pixel art` and Claude redraws the same story in the new look.
* **Beginner setup guide:** SETUP.md goes step by step from an empty computer to the first video; Node.js 18 or newer is needed.

## Install
```bash
git clone https://github.com/deenukhan/animation-styles.git ~/.claude/skills/animation-styles
```
Commands are copied from the project's README; check it for updates before you run them, and read the safety scan on this page first.

## Example prompts
* `Use animation-styles to make a 5-second video of rain filling a small pond in ukiyo-e style`
* `Now make it pixel art`
* `Retell my product demo as a chalkboard animation`

## When to use it
* **Use it when** you want short stylised animations you can edit as code, for explainers, social posts or intros.
* **Skip it when** you need photoreal video: these styles are drawn, not generated.

## FAQ
**Can I use the videos commercially?**  
The code is MIT. Remotion is free for individuals, non-profits and companies of up to 3 people; bigger companies need a Remotion company licence.

**Does it use an AI video model?**  
No. Every frame is drawn by code with Remotion.

**What do I need to run it?**  
Claude Code and Node.js 18 or newer.

## Related
[Best video skills](/best/video/) · [Reanimate](/skills/reanimate/) · [Hyperframes](/skills/hyperframes/)
