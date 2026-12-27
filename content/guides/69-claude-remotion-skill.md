---
url: https://skillnest.dev/skills/claude-remotion-skill/
title: "Claude Remotion Skill: Motion Graphics Videos with Claude Code"
description: "Claude Remotion Skill teaches Claude Code to make motion-graphics videos in Remotion with real motion-design rules and a render, inspect, fix loop. Install and use."
h1: "Claude Remotion Skill: motion graphics with Claude Code"
repo: "haidrrrry/claude-remotion-skill"
index: bing
---

# Claude Remotion Skill

## What it does
Claude Remotion Skill (haidrrrry/claude-remotion-skill) is an open-source skill that turns Claude Code, Claude Desktop and claude.ai into a motion-graphics editor working in [Remotion](https://remotion.dev). Its premise: when you ask an AI to "make a video" you get flat fades and linear motion, and Remotion is never the bottleneck; motion-design craft is. The skill encodes that craft as hard rules: springs, staggered choreography, color grades, film grain, Ken Burns moves, word-synced captions and sound design.

## How it works
The key part is a required loop: **render → inspect frames → fix → re-render**. Claude checks its own output frame by frame instead of handing you an untested video. The repo includes a demo clip made by Claude Code with the skill.

## Install
```bash
git clone https://github.com/haidrrrry/claude-remotion-skill.git
```
Then copy the skill folder into `~/.claude/skills/` (see the README for the exact path and the Claude Desktop route). You need Node.js for Remotion and enough disk space to render. Read the safety scan on this page before installing.

## Example prompts
* "Make a 15-second motion-graphics intro for my app with springy staggered text and a warm color grade."
* "Animate these three stats with word-synced captions, then render and check the frames."
* "Add a Ken Burns move and film grain to these product photos."

## When to use it
* **Use it when** you want short motion graphics, intros or explainer clips that look designed, and you are fine working in Remotion.
* **Skip it when** you want to edit filmed footage: use [video-use](https://github.com/browser-use/video-use) or [claude-shorts](/skills/claude-shorts/) instead.

## FAQ
**Do I need to know Remotion?**
No. The skill writes the Remotion code; you describe the video and review the render.

**Is Remotion free?**
Remotion is free for individuals and small companies; larger companies need a company license. Check Remotion's terms for commercial work.

**How is it different from Remotion's own skills?**
Remotion's official skills teach best practices for Remotion projects. This skill focuses on motion-design taste and on checking every rendered frame.

## Related
[Best video skills](/best/video/) · [animation-styles](/skills/animation-styles/) · [Video Shotcraft](/skills/video-shotcraft/) · [reanimate](/skills/reanimate/)
