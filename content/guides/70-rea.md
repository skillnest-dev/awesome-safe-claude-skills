---
url: https://skillnest.dev/skills/rea/
title: "REA (morluto/rea): Reverse Engineer Anything with Claude Code"
description: "REA lets Claude Code and other agents look inside an app, game or website, explain how a feature works and show the evidence. Setup command, examples, cautions."
h1: "REA: Reverse Engineer Anything with Your Coding Agent"
repo: "morluto/rea"
---

# REA: Reverse Engineer Anything with Your Coding Agent

## What it does
REA (morluto/rea, short for "Reverse Engineer Anything") lets a coding agent inspect software on your own machine, either the built program or a recording of it, and explain how a feature works. The agent does not guess: it comes back with evidence such as the functions involved, how modules connect, or which network requests a feature makes, plus a note on the limits of what it examined. You can use REA through MCP or run one analysis from the terminal.

## What people use it for
Each example in the README starts from a single question to the agent:
* **Dinosaur game:** find the rule that makes the game speed up, then rebuild it with a speed slider.
* **Notion:** follow a copy action from the page to the clipboard.
* **Aegis:** rebuild how an Android app generates its login codes.
* **DX-Ball and TH04:** recover a game's sound panning, or a DOS game's bullet rings.
* **CTF:** solve a flag checker.

## Install
With Node.js installed, run setup from a trusted folder **outside** the project you plan to analyze:
```bash
npx rea-agents setup
```
Choose your agent, approve the setup plan and restart the agent. Setup backs up your existing configuration first. For native analysis REA can use Hopper, Ghidra, IDA or Kuna if you have one, and can install Hopper after asking you. To update later, run `npx rea-agents@latest setup` again.

The project asks you to get REA only from its GitHub repo, rea.tools or the `rea-agents` npm package, so ignore copies published anywhere else.

## Before you use it
* Reverse engineering software you do not own can break its license or the law where you live. Use REA on your own builds, open-source programs, or software you are allowed to inspect.
* REA registers an MCP server and may install a disassembler. Read the setup plan before approving it, and check the safety scan on this page.

Commands are copied from the project's README; check it for updates before you run them.
