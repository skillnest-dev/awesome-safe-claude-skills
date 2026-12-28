---
url: https://skillnest.dev/skills/deer-flow/
title: "DeerFlow 2.0 (bytedance/deer-flow): Super Agent Harness with Skills"
description: "DeerFlow 2.0 is ByteDance's open-source agent harness with sub-agents, memory, sandboxes and skills. Quick start, Docker vs local setup, and the one-line agent install."
h1: "DeerFlow 2.0: ByteDance's Open-Source Super Agent Harness"
repo: "bytedance/deer-flow"
---

# DeerFlow 2.0: ByteDance's Open-Source Super Agent Harness

## What it does
DeerFlow (bytedance/deer-flow, "Deep Exploration and Efficient Research Flow") is an open-source super agent harness. It coordinates sub-agents, memory and sandboxes to carry out long tasks, and its abilities are extended with skills. Version 2.0 is a complete rewrite that shares no code with version 1; the original Deep Research framework lives on the `1.x` branch. After the v2 launch it reached number one on GitHub Trending on February 28, 2026.

## Setup with a coding agent
If you use Claude Code, Codex, Cursor or Windsurf, the README gives one sentence to paste:
```text
Help me clone DeerFlow if needed, then bootstrap it for local development by following https://raw.githubusercontent.com/bytedance/deer-flow/main/Install.md
```
The agent clones the repo, picks Docker when it is available, and stops with the next command and any missing config you still need to supply.

## Manual quick start
```bash
git clone https://github.com/bytedance/deer-flow.git
cd deer-flow
make setup          # wizard that writes config.yaml and .env
make docker-init    # pull the sandbox image
make docker-start   # start services
```
For local development instead of Docker: `make check` (needs Node.js 22+, pnpm, uv and nginx), `make install`, `make dev`. Run `make doctor` after adding model credentials; it flags placeholder API keys. Then open http://localhost:2026.

## Things to know
* DeerFlow runs agents with sandboxes and your model API keys, so keep keys in `.env` and out of version control.
* Docker is the recommended path because the sandbox image isolates what agents run.
* The README promotes BytePlus model plans and the InfoQuest search toolset; neither is required to run DeerFlow with your own provider.

Commands are copied from the project's README; check it for updates before you run them.
