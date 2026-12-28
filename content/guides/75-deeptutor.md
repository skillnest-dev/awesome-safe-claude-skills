---
url: https://skillnest.dev/skills/deeptutor/
title: "DeepTutor (HKUDS/DeepTutor): AI Tutoring Workspace with Skills"
description: "DeepTutor is an open-source learning workspace from HKUDS: chat, quizzes, research, mastery paths and inspectable memory. Install with pip, skills and agent partners."
h1: "DeepTutor: Open-Source Personalized AI Tutoring Workspace"
repo: "HKUDS/DeepTutor"
---

# DeepTutor: Open-Source Personalized AI Tutoring Workspace

## What it does
DeepTutor (HKUDS/DeepTutor) is an agent-native learning workspace that joins tutoring, research, creating and practice in one system. Version 1.7.7 shipped on December 12, 2026, with desktop builds for macOS, Windows and Linux alongside the web app. The design is described in a paper on arXiv.

## Features
* **Many learning modes in one session:** chat, quiz, research, visualize, solve, mastery path and reading share the same context.
* **A connected workspace:** books, reading, practice, a task board, calendar and a learning notebook share your materials and progress.
* **Grounded knowledge:** build versioned libraries with LlamaIndex, PageIndex, GraphRAG or LightRAG and learn beside documents, video and audio with source-linked citations.
* **Partners and subagents:** consult Claude Code, Codex or Grok CLI from inside DeepTutor, or run persistent partners with their own memory.
* **Memory you can inspect:** traces, facts and synthesis are shown in a memory graph you can edit.
* **Skills and MCP:** add personas, built-in or community skills (installed through a security gate), MCP services and generation models.

## Install
```bash
mkdir -p my-deeptutor && cd my-deeptutor
python -m pip install -U "deeptutor[full]"
deeptutor init     # ports, LLM provider, optional embeddings and search
deeptutor start    # starts backend and frontend
```
Plain `deeptutor` installs only the core; `[full]` adds the web app and CLI.

## Things to know
* DeepTutor needs an LLM provider you configure in `deeptutor init`, so usage costs depend on your provider.
* Community skills come from outside the project; check each one before installing, as you would any agent skill.

Commands are copied from the project's README; check it for updates before you run them.
