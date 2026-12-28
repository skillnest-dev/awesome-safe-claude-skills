---
url: https://skillnest.dev/skills/hyperframes-motion-reel-skill/
title: "HyperFrames Motion Reel Skill: Beat-Synced Motion Graphics Videos"
description: "A Claude Code skill that turns a one-line theme into a beat-synced motion graphics showreel rendered with HyperFrames, GSAP and code-generated sound. Requirements."
h1: "HyperFrames Motion Reel Skill: Showreel Motion Graphics as Code"
repo: "Sunwood-ai-labs/hyperframes-motion-reel-skill"
---

# HyperFrames Motion Reel Skill: Showreel Motion Graphics as Code

## What it does
hyperframes-motion-reel (Sunwood-ai-labs) has Claude Code act as a senior motion designer and creative coder. From a short theme, plus optional images or voice, it builds a world, copy, a design system, a beat-by-beat timeline and a generated soundtrack, then implements, checks, snapshots and renders an MP4 with HyperFrames.

It is the HyperFrames port of `remotion-motion-reel`, with the same creative bar but built only from Apache-2.0 and free tooling, so no Remotion company license is needed for commercial work.

## Features
* **Showreel direction:** bold type, fast transitions, depth, parallax, particles and camera moves; plain fade-in chains are banned.
* **Beat-locked timing:** every cut is placed on a 120 BPM, 60 FPS grid (one beat is 0.5 s, 30 frames).
* **Two-layer animation:** one paused GSAP timeline for choreography and a pure `render(t)` function for generative Canvas and SVG layers, so seeking stays correct.
* **Code-generated sound:** kick, hi-hat, impacts, rises and sub bass written as WAV with Node.js built-ins, driven by the same beat table as the picture.

## Requirements and install
Node.js (current LTS) with `npx`, Google Chrome (used by the HyperFrames renderer) and `ffmpeg`/`ffprobe` on your PATH.
```bash
git clone https://github.com/Sunwood-ai-labs/hyperframes-motion-reel-skill ~/.claude/skills/hyperframes-motion-reel
```
Render settings such as `npx hyperframes render --fps 60` are listed in the README.

## Related
For a launch video of your own project with less setup, see [/brag](/skills/brag/), which is also built on HyperFrames.
