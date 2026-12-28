---
url: https://skillnest.dev/skills/nano-banana-pro-prompts-recommend-skill/
title: "Nano Banana Pro Prompts Skill: 10,000+ AI Image Prompts in Claude"
description: "An agent skill that searches 10,000+ curated Nano Banana Pro (Gemini image) prompts with sample images and returns the top 3 for your idea. Install and use."
h1: "Nano Banana Pro Prompt Recommender Skill"
repo: "YouMind-OpenLab/nano-banana-pro-prompts-recommend-skill"
---

# Nano Banana Pro Prompt Recommender Skill

## What it does
This skill (YouMind-OpenLab) lets Claude, Cursor, OpenClaw and other assistants search a curated library of more than 10,000 prompts for Nano Banana Pro, Google's Gemini image generation model. You describe what you need in one sentence; the skill finds the closest prompts and returns the top 3, each with sample images, ready to use.

## Features
* **Organized by use case:** prompts are categorized, not dumped in one list.
* **Sample images:** see what a prompt produces before you copy it.
* **Semantic search:** describe the image you want and the agent finds a match.
* **Content remix mode:** paste an article or video script and get a prompt written for your content.
* **Updated twice a day** with new prompts from the community.
* **Any language:** the agent replies in your language and always gives the English prompt for generation.

## Install
Claude Code:
```bash
npx skills i YouMind-OpenLab/nano-banana-pro-prompts-recommend-skill
```
OpenClaw:
```bash
clawhub install nano-banana-pro-prompts-recommend
```
Other agents can use `npx openskills install YouMind-OpenLab/nano-banana-pro-prompts-recommend-skill`.

## Example requests
* "Find me a prompt for a minimalist product photo of a coffee cup."
* "Here is my blog post, give me a cover image prompt that fits it."
* "Show three poster styles for a jazz night."

## Things to know
The skill recommends prompts; you still generate the image in Gemini or another tool with Nano Banana Pro. The library is updated from an online source, so the skill needs network access. Check the rights for any brand names or real people a prompt mentions before using the result commercially.

Commands are copied from the project's README; check it for updates before you run them.
