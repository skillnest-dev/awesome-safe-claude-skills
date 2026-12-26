---
url: https://skillnest.dev/skills/claude-shorts/
title: "claude-shorts: Turn Long Videos into Shorts with Claude Code"
description: "claude-shorts finds the best clips in a long video, reframes them to 9:16 and adds animated captions for YouTube Shorts, TikTok and Reels. Install and steps."
h1: "claude-shorts: Longform to Shortform Video Skill for Claude Code"
repo: "AgriciDaniel/claude-shorts"
---

# claude-shorts: Longform to Shortform Video Skill for Claude Code

## What it does
claude-shorts (AgriciDaniel/claude-shorts, MIT) turns long videos into vertical clips with Claude Code as the editor. It transcribes the video with word-level timestamps, has Claude score 8 to 12 candidate segments, lets you approve them, cuts on word and sentence boundaries, reframes to 1080x1920 and renders premium animated captions with Remotion, then exports for YouTube Shorts, TikTok or Instagram Reels.

## Features
* **10-step pipeline:** preflight, transcribe (faster-whisper), detect content type, analyze, present, approve, snap boundaries, prepare, render, export.
* **Claude scores segments** on hook strength, coherence, emotion, value density and payoff, and shows the hook and rationale for each.
* **You stay in control:** pick segments, adjust timecodes, and choose caption style and platform before anything renders.
* **Local tools:** FFmpeg, Python and Node; on Windows it runs inside WSL 2.

## Install
```bash
git clone https://github.com/AgriciDaniel/claude-shorts.git
cd claude-shorts
bash setup.sh
bash install.sh
```
Commands are copied from the project's README; check it for updates before you run them, and read the safety scan on this page first.

## Example prompts
* `/shorts`
* `Find the three best 45-second clips in this podcast for TikTok`

## When to use it
* **Use it when** you have podcasts, talks or screen recordings and want vertical clips with captions without a paid clipping tool.
* **Skip it when** you are on Windows without WSL 2: it needs Unix tools such as bash and FFmpeg.

## FAQ
**Does claude-shorts work on Windows?**  
Through WSL 2. It needs bash and FFmpeg.

**Which platforms can it export for?**  
YouTube Shorts, TikTok and Instagram Reels, in 1080x1920.

**Is it free?**  
Yes, MIT licensed. Caption fonts are bundled under the SIL Open Font License.

## Related
[Best video skills](/best/video/) · [Hyperframes](/skills/hyperframes/) · [animation-styles](/skills/animation-styles/)
