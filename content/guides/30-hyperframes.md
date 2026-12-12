---
url: https://skillnest.dev/skills/hyperframes/
title: "HyperFrames: Make Videos with Claude Code (HTML to MP4)"
description: "HeyGen's HyperFrames lets Claude Code write videos in HTML, CSS and JS and render them to MP4. The 9 agent skills, install commands and requirements."
h1: "HyperFrames — HTML-to-video skills for Claude Code"
repo: "heygen-com/hyperframes"
---

# HyperFrames

## What HyperFrames does
HyperFrames (`heygen-com/hyperframes`, Apache-2.0) is HeyGen's open-source video framework. You describe the video, your coding agent writes it as HTML, CSS, JavaScript and seekable animations, and HyperFrames renders it to MP4. It also has a browser and desktop editor, HyperFrames Studio.

## The agent skills
The repo ships 9 skills that teach Claude Code, Codex, Cursor and Gemini CLI the production loop: plan, write HTML, add media, lint, preview, render.
* **Start here:** `/hyperframes`
* **Core:** `/hyperframes-cli`, `/hyperframes-registry`, `/media-use`, `/reverse-any-video`, `/style-sampling`
* **On demand:** `/figma`, `/slideshow`, `/remotion-to-hyperframes`

## Install command
As a Claude Code plugin:
```bash
claude plugin marketplace add heygen-com/hyperframes
claude plugin install hyperframes@hyperframes
```
Or install the skills directly and pick "Core Skills":
```bash
npx skills add heygen-com/hyperframes
```

## Requirements
Node.js 22.19 or later and FFmpeg. Rendering can also run in the cloud with `hyperframes cloud render` or on AWS Lambda.

## Make your first video
```bash
npx hyperframes init my-video
cd my-video
npx hyperframes preview
npx hyperframes render
```
Then ask Claude Code to edit the scenes, for example "make a 20-second product teaser with three feature cards and captions."

## When to use it, and when to skip it
* **Use HyperFrames** for product teasers, explainers and social clips that you want to edit as code.
* **Skip it** for editing filmed footage; a tool like [ffmpeg-skill](/skills/ffmpeg-skill/) fits that better.

## Related skills
For faceless animated explainers, see [Stickman Video Director](/skills/stickman-video-director/).

## FAQ
**Is HyperFrames free?**
The framework is open source under Apache-2.0. Cloud rendering options may have their own costs.

**Can I convert a Remotion project?**
Yes, the `/remotion-to-hyperframes` skill is built for that.
