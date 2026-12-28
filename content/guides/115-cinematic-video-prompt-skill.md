---
url: https://skillnest.dev/skills/cinematic-video-prompt-skill/
title: "Cinematic Video Prompt Skill: Camera Terms for AI Video"
description: "A Claude skill and cheat sheet of 700+ cinematography terms (angles, camera moves, lighting, grading) with a prompt formula for Veo 3, Kling, Sora and Runway."
h1: "Cinematic Video Prompt Skill: Precise Prompts for AI Video"
repo: "Rylaispirit/cinematic-video-prompt-skill"
---

# Cinematic Video Prompt Skill: Precise Prompts for AI Video

## What it does
cinematic-video-prompt-skill (Rylaispirit) is a Claude skill that teaches the model professional cinematography vocabulary, so text-to-video and text-to-image prompts stop being vague ("a nice cinematic scene") and become precise ("medium close-up, low angle, slow dolly in, rim lighting, teal and orange grading"). It works in Claude Code, Claude Cowork and Claude.ai. The README is in English and Vietnamese, and the dictionary explains each term in Vietnamese too.

## Works with any video model
The vocabulary is model-agnostic: Veo 3 and Google Flow, Kling, Sora, Runway Gen-4, Hailuo, Luma Dream Machine, Pika, Midjourney, Stable Diffusion, Flux, Nano Banana and future models that read English prompts.

## What's inside
* **SKILL.md:** the workflow, a prompt formula, condensed keyword tables and ready-made combinations.
* **A 700+ term dictionary:** camera angles, camera movement, lighting, composition, colour grading and mood.
* **Bonus skills:** a character sheet skill and an oriental scene skill.

## Install
```bash
git clone https://github.com/Rylaispirit/cinematic-video-prompt-skill.git ~/.claude/skills/cinematic-video-prompt
cp -r bonus-skills/character-sheet-lite ~/.claude/skills/    # optional, run inside the cloned folder
```
In Claude.ai you can upload the skill folder as a zip.

## How to use it
Describe the shot in plain words ("a chef plating a dish, warm and intimate") and ask for a cinematic prompt; the skill fills in shot size, angle, movement, lighting and grade. Ask for two or three variants with different camera moves and compare the renders, since each model reads the same terms a little differently.
