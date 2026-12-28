---
url: https://skillnest.dev/skills/claude-ai-music-skills/
title: "Claude AI Music Skills: Album Production Pipeline with Suno"
description: "A Claude Code plugin that turns a conversation into an album pipeline: concept, lyrics, Suno prompts, audio mastering and release prep, with quality gates. Install."
h1: "Claude AI Music Skills: From Idea to Album in Claude Code"
repo: "bitwize-music-studio/claude-ai-music-skills"
---

# Claude AI Music Skills: From Idea to Album in Claude Code

## What it does
Claude AI Music Skills (bitwize-music-studio) is a Claude Code plugin that turns a conversation into a full album production pipeline. You describe what you want to make, and it handles concept development, lyrics, prompts for Suno (an AI music generation platform), audio mastering and release preparation, with quality gates and source checks at every stage. The author built it to learn plugin architecture, agent workflows, multi-model orchestration and MCP, and chose music because it was personal.

## Highlights
* Builds the Suno style prompt and generation settings for each track (model, variety, max mode).
* `/bitwize-music:listen <album> <track> --iterm2` opens both takes of a track as Suno players beside the session, with the lyrics underneath, so you can compare them without leaving the terminal (iTerm2 panes need macOS).
* Tested on macOS daily and on Linux and Windows in CI.

## Install
Claude Code:
```bash
/plugin marketplace add bitwize-music-studio/claude-ai-music-skills
/plugin install bitwize-music@bitwize-music
```
Codex: `codex plugin marketplace add bitwize-music-studio/claude-ai-music-skills`. Active development is on the `develop` branch; `main` gets tested releases only.

## Things to know
You need your own Suno account to generate the audio, and Suno's terms decide what you may do with the tracks commercially. Check lyrics for lines that echo existing songs before releasing anything.
