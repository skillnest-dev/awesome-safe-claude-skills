---
url: https://skillnest.dev/skills/rea-games/
title: "rea-games: Rebuild Any Game in Godot, Rust or Unity with AI"
description: "rea-games records a game's behavior, writes a spec and has your agent rebuild it in another engine, verified step by step. How it works and how to install."
h1: "rea-games: Reverse-Engineer a Game and Rebuild It in Any Engine"
repo: "erkamyaman/rea-games"
---

# rea-games: Reverse-Engineer a Game and Rebuild It in Any Engine

## What it does
rea-games (erkamyaman/rea-games, MIT) reverse-engineers a game's behavior and rebuilds it in any engine: web, Rust (Bevy), Godot or Unity. It records the original with a fake clock and seeded random numbers, writes the rules into a GAME.md spec, has your agent build a port, then verifies that every recorded state matches exactly. It is part of the rea family with rea, rea-video and rust-anything.

## Features
* **Record:** the original runs unmodified while its clock and random numbers are controlled from outside, so every run can be repeated.
* **Spec:** GAME.md lists the rules, the order of operations in a frame, the constants and even the original's bugs.
* **Verify:** the port must reproduce every recorded state and use exactly the recorded random numbers; the first difference is printed.
* **Proof in the repo:** rebuilds of 2048, Chrome's Dino, Canvas Bird, falling blocks, brick breaking and paddles, playable in the browser.

## Install
```bash
claude plugin marketplace add erkamyaman/rea-games
claude plugin install rea-games@rea-games
```
Commands are copied from the project's README; check it for updates before you run them, and read the safety scan on this page first.

## Example prompts
* `rea this game: <link to an open-source game>, rebuild it in Godot`
* `Port my web game to Rust with Bevy and verify it with rea-games`

## When to use it
* **Use it when** you want to move an open-source game to another engine and be sure it still plays the same.
* **Skip it when** you want to copy a commercial game: the README describes clean-room behavior rebuilds and says to check a game's licence and avoid trademarked names.

## FAQ
**What engines does rea-games support?**  
Web (JavaScript), Rust with Bevy, Godot 4.4 and Unity (C#). Any program that reads a case and prints the trace can be a port.

**Does it copy the original art?**  
No. Rebuilds match behavior and draw their own art; they use no art, sound, names or code from the originals.

**What does it need?**  
Node 22; browser games also need Playwright with Chromium, and each engine needs its own toolchain.

## Related
[Best game development skills](/best/game-dev/) · [rea](/skills/rea/) · [GameDev Craft](/skills/gamedev-craft/)
