---
url: https://skillnest.dev/skills/ryugi/
title: "Ryugi (Now Artideck): Artifacts & Artboards for Claude Code"
description: "Ryugi, now Artideck (Innei/ryugi), lets Claude Code draw artboards, whiteboards, and live HTML benches you comment on before coding."
h1: "Ryugi — Visual Artboards, Whiteboards & Verification for Claude Code"
repo: "Innei/ryugi"
---

# Ryugi — Visual Artboards, Whiteboards & Verification for Claude Code

## What Ryugi Does
Ryugi was renamed **Artideck** (the repo `Innei/ryugi` now points to `Innei/artideck`), and the commands now use the `artideck` name. It changes how you collaborate with coding agents before a single line of production code is written. Normally, asking Claude Code for a new feature dumps a wall of terminal text—forcing you to approve an abstract plan and only discover layout or UX flaws after files are edited. With Ryugi installed, your agent draws its design options side by side on a local visual **Artboard**, asks structural questions inside an editable **Document**, sketches flows with you on a **Whiteboard**, and lets you tune components on an **HTML bench** with live sliders before building.

Your clicks, pixel comments, and selections stream straight back to the running agent session, and a final **Verify** screen puts the built page next to the design you approved so you can pass or reject it visually.

## Six artifact types
* **Artboard:** The agent renders multiple layout options side by side and marks its recommendation; pick one, comment on any pixel, and hit Submit.
* **Document:** Architecture and tradeoff specs where your inline edits and the agent's questions merge live.
* **Whiteboard:** Shared diagram canvas where you and the agent sketch boxes, arrows, and data flows together.
* **HTML Bench:** One-page interactive tuner whose sliders keep their values even when the agent rewrites the underlying markup.
* **Slides:** a deck the agent builds that you can comment on.
* **Verify & Local Library (`npx artideck`):** Compares the built UI against the approved mockup and archives every artifact on one local server (`⌘K` search, no subscription).

## Install Command
```bash
npx artideck install
```
Then disable Claude's hosted Artifacts in `~/.claude/settings.json` so Ryugi's local hub takes over cleanly:
```json
{ "disableArtifact": true }
```
*Other harnesses supported:* Google Antigravity (`agy plugin install https://github.com/Innei/ryugi`), Gemini CLI, Codex, Cursor, Devin CLI, and OpenCode.

## When to Use vs. When to Skip
* **Use Ryugi** whenever a UI feature has multiple valid layouts, complex UX states, or architecture tradeoffs that are tedious to debate in plain terminal text.
* **Skip** for one-line bug fixes, backend cron scripts, or headless `claude -p` CI jobs.

## Safety & Permissions Note
The Claude Code plugin's launcher downloads `artideck` on first use and caches each release under `~/.cache/ryugi/artifacts/`; the terminal installer also creates a persistent `adeck` command in `~/.local/bin/`. Artifacts live in your project and open from a local server. Keep projects local by default: run `publish` to Artideck Cloud only when you mean to share a link, and avoid auto-approve sessions on proprietary designs without container isolation.

## Related Skills & Guides
Pair Ryugi with [Impeccable](/skills/impeccable/) for 62-rule UI auditing, [T3 Code (t3code)](/skills/t3code/) for session management, and our [Claude Code UI design guide](/how-to/claude-code-ui-design/).

## FAQ
**Does Ryugi require a paid subscription or cloud account?**
No. The local artifact hub (`npx ryugi-artifacts`) runs locally with no subscription; optional cloud publishing is only used if you explicitly share a public link.

**How do I test whether Ryugi installed correctly?**
Run `ryugi doctor`. Then ask your agent "Show me three directions for a settings page": an artboard should open. Ryugi needs Node.js 20.12 or newer, and the README suggests adding `"disableArtifact": true` to `~/.claude/settings.json` so Claude Code uses Ryugi's pages instead of its hosted Artifacts.

**Does Ryugi work with Codex, Cursor, or Gemini CLI?**
Yes. The README has install steps for Claude Code, Antigravity, Codex, Cursor, Gemini CLI, Devin CLI, OpenCode, Factory Droid, Kimi Code and others.

**Is Ryugi open source?**
It is source-available under the Ryugi License 1.0, which allows use, modification and redistribution with some restrictions; older parts remain MIT. Read the license before building on it commercially.
