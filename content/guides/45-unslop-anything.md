---
url: https://skillnest.dev/skills/unslop-anything/
title: "unslop-anything: Fix an App That Looks AI-Generated"
description: "unslop-anything is a skill and CLI that finds what makes an app look AI-generated and fixes it. Install with npx, run /unslop-anything review my app."
h1: "unslop-anything: Make Your App Stop Looking AI-Generated"
repo: "erkamyaman/unslop-anything"
---

# unslop-anything: Make Your App Stop Looking AI-Generated

## What it does
unslop-anything (erkamyaman/unslop-anything, MIT) is a skill for your coding agent that finds what makes an app look generated and fixes it, starting with what users actually complain about. It works in Claude Code, Codex, Cursor, OpenCode, Gemini CLI and GitHub Copilot, on mobile apps, web apps and websites, and ships as an npm CLI with a detector you can run in CI.

## Features
* **Review and fix:** tell your agent `/unslop-anything review my app` and it scores the screens and changes what looks generated.
* **A detector for CI:** `npx unslop-anything detect src/` lists findings, with `--json` for agents and `--sarif` for GitHub code scanning.
* **Real example:** on the open-source QuizHub app it raised the score from 10 to 18 out of 24 and cut detector findings on one screen from 39 to 0, and it found a silent failure when topics failed to load.
* **Platform aware:** on a phone it checks you did not build a website; on the web it checks you did not break one.

## Install
```bash
npx unslop-anything
```
Commands are copied from the project's README; check it for updates before you run them, and read the safety scan on this page first.

## Example prompts
* `/unslop-anything review my app`
* `Run unslop-anything detect on src/ and fix the top findings`
* `Why does my landing page look AI-generated?`

## When to use it
* **Use it when** your app or site has the gradient-and-emoji look of a generated UI and you want it to look designed.
* **Skip it when** you only need an accessibility audit: unslop-anything also catches broken states, but it is a design-quality tool first.

## FAQ
**How do I install unslop-anything?**  
Run `npx unslop-anything`, then tell your agent `/unslop-anything review my app`. The README lists install options for each agent.

**Does unslop-anything have a crypto token?**  
No. The author states the project has no coin or token and any token using its name is not theirs.

**Can I run it in CI?**  
Yes. `npx unslop-anything detect --sarif out.sarif src/` writes results for GitHub code scanning.

## Related
[Best UI design skills](/best/design/) · [Impeccable](/skills/impeccable/) · [generate-icons](/skills/generate-icons/)
