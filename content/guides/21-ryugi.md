---
url: https://skillnest.dev/skills/ryugi/
title: "Ryugi Skill: Visual Artboards & Design Docs for Claude"
description: "Stop approving walls of terminal text. Ryugi (Innei/ryugi) lets Claude Code draw artboards, whiteboards, and live HTML benches you comment on before coding."
h1: "Ryugi — Visual Artboards, Whiteboards & Verification for Claude Code"
repo: "Innei/ryugi"
---

# Ryugi — Visual Artboards, Whiteboards & Verification for Claude Code

## What Ryugi Does
Ryugi (`Innei/ryugi`) changes how you collaborate with coding agents before a single line of production code is written. Normally, asking Claude Code for a new feature dumps a wall of terminal text—forcing you to approve an abstract plan and only discover layout or UX flaws after files are edited. With Ryugi installed, your agent draws its design options side by side on a local visual **Artboard**, asks structural questions inside an editable **Document**, sketches flows with you on a **Whiteboard**, and lets you tune components on an **HTML bench** with live sliders before building.

Your clicks, pixel comments, and selections stream straight back to the running agent session, and a final **Verify** screen puts the built page next to the design you approved so you can pass or reject it visually.

## Five Visual Surfaces Included
* **Artboard:** The agent renders multiple layout options side by side and marks its recommendation; pick one, comment on any pixel, and hit Submit.
* **Document:** Architecture and tradeoff specs where your inline edits and the agent's questions merge live.
* **Whiteboard:** Shared diagram canvas where you and the agent sketch boxes, arrows, and data flows together.
* **HTML Bench:** One-page interactive tuner whose sliders keep their values even when the agent rewrites the underlying markup.
* **Verify & Local Library (`npx ryugi-artifacts`):** Compares the built UI against the approved mockup and archives every artifact on one local server (`⌘K` search, no subscription).

## Install Command
```bash
npx ryugi-artifacts install
```
Then disable Claude's hosted Artifacts in `~/.claude/settings.json` so Ryugi's local hub takes over cleanly:
```json
{ "disableArtifact": true }
```
*Other harnesses supported:* Google Antigravity (`agy plugin install https://github.com/Innei/ryugi`), Gemini CLI, Codex, Cursor, Devin CLI, and OpenCode.

## When to Use vs. When to Skip
* **Use Ryugi** whenever a UI feature has multiple valid layouts, complex UX states, or architecture tradeoffs that are tedious to debate in plain terminal text.
* **Skip** for one-line bug fixes, backend cron scripts, or headless `claude -p` CI jobs (live plugin monitors require interactive sessions).

## Safety & Permissions Note
Ryugi's launcher downloads the local `ryugi-artifacts` CLI and Rust `ryugi-daemon` into `~/.cache/ryugi/` and `~/.ryugi/bin/` to serve artifacts locally. Keep projects local by default—avoid running `publish` to Ryugi Cloud or auto-approve (`--yolo`) sessions on proprietary designs without container isolation.

## Related Skills & Guides
Pair Ryugi with [Impeccable](/skills/impeccable/) for 62-rule UI auditing, [T3 Code (t3code)](/skills/t3code/) for session management, and our [Claude Code UI design guide](/how-to/claude-code-ui-design/).

## FAQ
**Does Ryugi require a paid subscription or cloud account?**
No. The local artifact hub (`npx ryugi-artifacts`) runs locally with no subscription; optional cloud publishing is only used if you explicitly share a public link.

**How do I test whether Ryugi installed correctly?**
Open a clean Claude Code session and type *"Let's make a react todo list."* A working bootstrap automatically opens visual brainstorming before writing code.

**Does Ryugi work with Codex, Cursor, or Gemini CLI?**
Yes. The repository includes dedicated install instructions for Claude Code, Antigravity, Codex, Cursor, Gemini CLI, Devin CLI, and OpenCode.
