---
url: https://skillnest.dev/skills/stickman-video-director/
title: "Stickman Video Director Skill (kaomei) on GitHub: Install Guide"
description: "Turn any script into animated stickman videos with voiceover, captions, and SFX. Open-source MIT skill for Claude Code & Codex with 1-line install."
h1: "Stickman Video Director — Automated Stickman Video Skill for Claude Code"
repo: "kaomei/stickman-video-director"
---

# Stickman Video Director — Automated Stickman Video Skill for Claude Code

## What Stickman Video Director Does
Stickman Video Director (`kaomei`, MIT license) is an open-source AI agent skill built for Claude Code, Codex, and compatible agents that transforms a plain text script into a finished animated stickman video ready for faceless YouTube channels, YouTube Shorts, and TikTok. Instead of manually drawing keyframes, timing subtitles, and hunting for transition sounds in a timeline editor, you feed in a script and let the skill handle the storyboard, voiceover, captions, music and sound effects.

## Key Capabilities
* **Script to finished video:** turns your script into a storyboard and shots, then produces the animated video.
* **20 styles:** the README lists 20 tested styles, including a whiteboard animation style.
* **Voiceover, captions and sound:** configurable voiceover, captions that follow the voice, background music and story-synced sound effects.
* **16:9 or 9:16:** choose landscape or portrait for the platform you publish on. Some optional generation services in the README are paid.

## Install Command
The README installs it by asking your agent directly. Paste this into Claude Code:

```text
Help me install this skill: https://github.com/doorlessai/stickman-video-director
```

Then ask Claude to read the skill's `SKILL.md` and confirm it is ready.

## Example Prompt & Workflow
> "Use `stickman-video-director` to turn `script.txt` into a 45-second 9:16 vertical Short in minimal whiteboard style. Add punchy 3-word captions, subtle pop SFX on scene changes, and export the final MP4 to `out/short-01.mp4`."

## Local Hardware & Dependency Notes
Automated video pipelines typically rely on local `ffmpeg` plus a Python or Node runtime to composite frames and mix audio. On 8GB RAM laptops (such as an M-series MacBook Air), render 30–60 second clips in individual segments rather than queuing 10-minute timelines in one pass, and keep intermediate PNG frames cleaned up after export so disk space does not fill up.

## When to Use vs. When to Skip
* **Use Stickman Video Director** for rapid faceless explainers, comedic skits, science/tech shorts, or product-story prototypes where speed and clear storytelling beat 3D realism.
* **Skip** if your channel requires photorealistic live-action footage or complex custom brand animation rigs.

## Safety & Permissions Note
Before running rendering pipelines, inspect the bundled Python/Node scripts and dependency manifests so you know which local binaries (`ffmpeg`, ImageMagick) or external TTS/audio APIs are invoked—and verify no API keys are hardcoded in output directories.

## Related Skills & Guides
Pair Stickman Video Director with our [Claude Code video editing guide](/how-to/claude-code-video/), [Marketing Skill](/skills/marketing-skill/) for hook and script generation, and [Humanize AI Text in Claude Code](/how-to/humanize-ai-text-claude/) to make voiceover scripts sound natural.

## FAQ
**Can Stickman Video Director export 9:16 vertical videos for YouTube Shorts and TikTok?**
Yes. You can specify vertical 9:16 dimensions for Shorts and TikTok or standard 16:9 widescreen for traditional YouTube videos.

**Does it work with both Claude Code and Codex?**
Yes. It is packaged as an open agent skill compatible with Claude Code, Codex, and other `SKILL.md`-based coding agents.

**Is Stickman Video Director free for monetized YouTube channels?**
The skill code is open-source under the MIT license. Make sure any third-party TTS voices, music tracks, or sound-effect packs you combine with it also permit commercial use.
