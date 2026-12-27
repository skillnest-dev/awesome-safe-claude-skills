---
url: https://skillnest.dev/skills/codixel/
title: "Codixel (mankidev/codixel): Pixel Art Skill for Claude Code"
description: "Codixel teaches Claude Code to make pixel art sprites, animations and effects from reference images, step by step. Install command, workflow and tips."
h1: "Codixel: Pixel Art and Sprite Animation Skill for Claude Code"
repo: "mankidev/codixel"
---

# Codixel: Pixel Art and Sprite Animation Skill for Claude Code

## What it does
Codixel (mankidev/codixel, MIT) is a Claude Code skill for making pixel art with AI: game sprites, characters, animations and effects such as fire, smoke and beams. Its main lesson is that Claude Code is not a painter: it writes code. So instead of asking it to draw from scratch, Codixel has it start from a real reference image, turn it into pixels in code, add bones so the parts move, and check every frame.

## Features
* **Reference first.** Start from your own image or one whose license allows it; the dragon example shows the difference between drawing from scratch and drawing from a reference.
* **Bones and spines.** Codixel is good at animal spines: it builds the body, legs and tail on the spine and moves them the way the real animal walks.
* **Pixel rules.** Build characters from only a few pixels and use dither only where two colours meet.
* **Check every step.** Look at animation frames one by one and test the sprite in the scene next to everything else. Find sound effects online instead of letting the AI make them.

## Install
```bash
git clone https://github.com/mankidev/codixel ~/.claude/skills/codixel
```
Commands are copied from the project's README; check it for updates before you run them, and read the safety scan on this page first.

## Example prompts
* `Use Codixel to turn this dragon photo into an animated pixel sprite`
* `Add a walk cycle to this pixel leopard using its spine`
* `Make a pixel fire effect that fits my 32x32 tiles`

## When to use it
* **Use it when** you are making sprites, characters or effects for a pixel-art game and want Claude to work from references instead of guessing.
* **Skip it when** you need hand-painted illustration: Codixel builds pixel art with code, so it shines on sprites and effects, not painterly art.

## FAQ
**Can Claude Code draw pixel art?**  
Not from scratch like a painter. It writes code, so Codixel has it convert a reference image into pixels and animate it in code, which gives far better results.

**Is Codixel free?**  
Yes. It is open source under the MIT license.

**What does Codixel make?**  
Game sprites, characters, animated sprites with bones, and effects such as fire, smoke and beams.

## Related
[Best game development skills](/best/game-dev/) · [Dotta Experiments](/skills/dotta-experiments/) for 3D hi-bit pixel art · [NB3 Pixel Scene Craft](/skills/nb3-pixel-scene-craft/) for isometric pixel scenes
