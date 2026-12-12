---
url: https://skillnest.dev/skills/line-art-animation/
title: "Line-Art Animation: Interactive SVG Skill for Claude Code"
description: "Create live animated ink-on-paper SVG characters, day/night scenes, and 1080p videos in Claude Code with Line-Art Animation (JDhruv14/line-art-animation)."
h1: "Line-Art Animation — Animated SVG & Video Skill for Claude Code"
repo: "JDhruv14/line-art-animation"
---

# Line-Art Animation — Animated SVG & Video Skill for Claude Code

## What Line-Art Animation Does
Line-Art Animation (`JDhruv14/line-art-animation`) is a Claude Code plugin, local stdio MCP server, and dependency-free TypeScript library for creating live animated ink-on-paper SVG scenes—characters that walk, ride, and react to pointer movement inside environments with smooth day-to-night cycles. Because everything renders live as vector SVG, animations stay razor-sharp at any screen size, respond interactively to clicks and hover wind effects, and can also be captured frame-by-frame into crisp 1080p MP4 videos.

Inside the repository you get four zero-dependency TypeScript modules (`lib/`, including drawing primitives in `ink.ts` and a procedural walk/run gait solver), reference guides for style and motion, clip-matching analysis scripts, and interactive examples.

## Key Capabilities
* **Procedural ink figures & gait solver:** Generates natural walking and running line-art characters without hand-drawing hundreds of raster frames.
* **Interactive SVG scenes:** Supports pointer-driven wind, clickable elements (windows, lanterns, birds, water), and continuous day/night lighting controlled via URL parameters (`?start=0.9`, `?tau=0.5`).
* **Local zero-credential MCP server:** Exposes `list_kit_files` and `read_kit_file` over stdio with no network calls or API keys required.
* **Reference-clip matching & 1080p export:** Includes scripts (`scripts/clip.ts`, `scripts/capture.ts`) to measure motion loops from reference videos and render 30fps MP4s via Chromium and FFmpeg.

## Install Command
Clone the repo (requires Node 22.18+ on `PATH`), then run from the repository root inside Claude Code:

```bash
claude plugin marketplace add "$PWD"
claude plugin install line-art-animation@line-art-animation-kit
```
*One-session preview without permanent install:* `claude --plugin-dir "$PWD"` (or copy the checkout to `~/.claude/skills/line-art-animation`).

## Example Prompts
* *"Make a line-art animation of a bakery at dawn with a baker carrying trays."*
* *"Turn this reference clip into a looping line-art SVG component that matches its walk."*
* *"Add a day-night cycle and render a 30-second 1080p MP4 video."*

## When to Use vs. When to Skip
* **Use Line-Art Animation** for editorial hero illustrations, interactive portfolio headers, lightweight 2D web games, or stylized explainer videos.
* **Skip** if you need 3D WebGL shaders, photorealistic video, or fast template-based Shorts (consider [Stickman Video Director](/skills/stickman-video-director/) for rapid faceless Shorts).

## Safety & Permissions Note
The bundled MCP server (`mcp/server.mjs`) runs strictly over local stdio without external network access or credentials. Video capture (`scripts/capture.ts`) launches local Chromium and FFmpeg processes—run capture jobs in a dedicated writable folder and clean up temporary PNG frames after encoding.

## Related Skills & Guides
Pair with [Scroll Craft](/skills/scroll-craft/) for editorial landing pages, [Best Game Dev Skills](/best/game-dev/), and [Claude Code video editing guide](/how-to/claude-code-video/).

## FAQ
**What local tools do I need to render MP4 videos with Line-Art Animation?**
The skill and MCP server run with Node 22.18+ alone. Running the interactive preview requires `npm install`, frame capture requires Chrome/Chromium, and video encoding requires FFmpeg.

**Does Line-Art Animation work in Cursor or GitHub Copilot CLI?**
Yes. The repository includes native setup paths for Claude Code, Cursor, GitHub Copilot CLI, VS Code, and ChatGPT desktop plugins.

**Why use live SVG instead of GIF or WebM for website hero animations?**
Live SVG stays crisp on retina displays at tiny file sizes and lets visitors interact directly with the scene using their cursor.
