---
url: https://skillnest.dev/best/video/
title: "Best Claude Code Skills for Video (2026): Editing, Promos, Shorts"
description: "The best Claude Code video skills compared: video-use for editing footage, Video Shotcraft for product promos, Remotion's official skills and claude-shorts."
h1: "Best Claude Code skills for video (2026)"
index: bing
---

# Best Claude Code skills for video

## The short answer
Pick by the job. To **edit real footage** (cut filler words, add subtitles, color grade), use **video-use** by Browser Use. To **make a product promo from your own site**, use **[Video Shotcraft](/skills/video-shotcraft/)**. To **cut long videos into Shorts**, use **[claude-shorts](/skills/claude-shorts/)**. If you build videos in code with Remotion, add **Remotion's official skills** so Claude follows Remotion's best practices. All of these passed our safety scan as Low risk.

## How the main options compare
| Skill | Job | How it works | Install |
| :--- | :--- | :--- | :--- |
| [video-use](https://github.com/browser-use/video-use) | Edit raw footage | Drop footage in a folder and chat; it cuts "umm" and dead air, color grades, adds 30 ms audio fades at cuts, burns subtitles and checks every cut before showing you `final.mp4` | `git clone https://github.com/browser-use/video-use` then `uv sync` |
| [Video Shotcraft](/skills/video-shotcraft/) | Product promo | Captures your real pages, picks from a library of tuned motion recipes, storyboards and animates in Remotion, cuts to the beat and checks every frame | `npx skills add Vincentwei1021/video-shotcraft` |
| [Remotion skills](https://github.com/remotion-dev/skills) | Video as code | The official Remotion Agent Skills: best practices for Remotion projects | `npx remotion skills add` (or `npx skills add remotion-dev/skills`) |
| [claude-shorts](/skills/claude-shorts/) | Long video to Shorts | Transcribes, scores 8 to 12 candidate clips, lets you approve, reframes to 1080x1920 and adds animated captions | See the skill page |
| [Claude Remotion Skill](/skills/claude-remotion-skill/) | Motion graphics | Motion-design rules (springs, staggered motion, captions) plus a render, inspect, fix loop | `git clone https://github.com/haidrrrry/claude-remotion-skill.git` |

## Generated video or drawn video?
None of the skills above use an AI video model. Video Shotcraft says it plainly: every frame is drawn by code from your own screenshots and copy, so the result is sharp, on brand and editable. That is the main reason to make video in Claude Code: you can open the code and change one word, one color or one timing without regenerating the whole clip. If you want photoreal generated footage, these are the wrong tools.

## What you need on your machine
Most video skills need **FFmpeg**, and the Remotion-based ones need **Node.js**. video-use is a Python project (`uv sync`). Rendering is the slow part: a short promo can take minutes on a laptop.

## Example prompts
* "Edit the footage in ./raw into a 60-second tutorial, cut filler words and add subtitles."
* "Make a 30-second promo for my product from the pages in this repo."
* "Find the three best 45-second clips in this podcast for TikTok."
* "Animate this chart with springy staggered bars and word-synced captions."

## FAQ
**Can Claude Code edit videos?**
Yes, with a skill and FFmpeg. Claude runs the editing commands; video-use is built for exactly this.

**Is Remotion free?**
Remotion is free for individuals and small companies; larger companies need a Remotion company license. Check Remotion's license before using it at work.

**Which is best for YouTube Shorts?**
claude-shorts for cutting existing long videos. For a video made from scratch, combine Video Shotcraft or animation-styles with a 9:16 render.

## Related
[animation-styles](/skills/animation-styles/) · [reanimate](/skills/reanimate/) · [Hyperframes](/skills/hyperframes/) · [Astra Animation](/skills/astra-animation/)
