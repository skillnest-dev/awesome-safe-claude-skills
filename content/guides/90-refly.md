---
url: https://skillnest.dev/skills/refly/
title: "Refly (refly-ai/refly): Build Versioned Agent Skills, Export to Claude"
description: "Refly is an open-source platform for building stable, versioned agent skills from workflows and exporting them to Claude Code or as APIs. Deploy options and CLI."
h1: "Refly: Build Agent Skills from Workflows and Ship Them to Claude Code"
repo: "refly-ai/refly"
---

# Refly: Build Agent Skills from Workflows and Ship Them to Claude Code

## What it is
Refly (refly-ai/refly) is an open-source platform for building agent skills that are stable, atomic and versioned, instead of one-off prompts. Its pitch: "skills are not prompts, they are durable infrastructure". You build a skill as a visual "vibe workflow", and Refly turns your team's standard operating procedures into executable skills you can run, reuse and ship elsewhere.

## Refly Skills
Refly Skills is the official registry of executable skills for the platform:
* run a skill in Refly with one click;
* keep versioned skills that can be reused across workflows, teams and runtimes;
* export skills to Claude Code, or deploy them as APIs;
* import, fork and publish community skills.

## What you can build
| Goal | Time the README gives |
|---|---|
| Your first workflow | about 5 minutes |
| Call workflows through the API | about 10 minutes |
| Connect to Lark/Feishu with webhooks | about 15 minutes |
| Export skills for Claude Code | about 15 minutes |
| Build a Clawdbot | about 20 minutes |

## Getting started
* **Hosted:** open the Refly workspace in the browser to try it without installing anything.
* **Self-hosted:** the self-deployment guide sets Refly up on your own server with Docker, with a full API reference for integrations.
* **CLI and skills:** the CLI installs with `npm install -g @powerformer/refly-cli`, and published skills can be added with `npx skills add refly-ai/<skill>`.

## Who it suits
Teams that want the same skill to behave the same way every time and to be shared across people and tools. If you only need a personal skill, a plain SKILL.md folder is simpler; Refly adds versioning, a visual builder and deployment.

Commands are copied from the project's README; check it for updates before you run them.
