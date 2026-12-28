---
url: https://skillnest.dev/skills/cc-thingz/
title: "cc-thingz (umputun): Brainstorm, Review and Planning Plugins"
description: "cc-thingz is umputun's opinionated marketplace of Claude Code plugins: brainstorm, PR review, planning, release tools, thinking tools, skill-eval and workflow."
h1: "cc-thingz: An Opinionated Set of Claude Code Plugins"
repo: "umputun/cc-thingz"
---

# cc-thingz: An Opinionated Set of Claude Code Plugins

## What it is
cc-thingz (umputun/cc-thingz) is a marketplace of independent Claude Code plugins: hooks, skills and commands the author actually uses, some several times a day. He calls it unapologetically opinionated; even if you don't want his toolbox, it is a good model for building your own.

## The plugins
* **brainstorm:** a collaborative design skill. Use `/brainstorm:do` or phrases like "let's brainstorm", "help me design" or "explore options for".
* **review:** PR review, interactive annotated review of a git diff, and writing-style tools. Install with writing style, because the PR skill uses it to draft comments.
* **planning:** structured implementation plans with interactive annotation review and autonomous execution of the plan.
* **release-tools:** versioned releases with generated release notes.
* **thinking-tools:** analytical tools for objective analysis.
* **skill-eval:** forces a skill check before every response, so relevant skills are not skipped.
* **workflow:** session helpers for capturing knowledge, handling confusion, course correction, clipboard operations and a backlog of deferred work.

## Install
```bash
/plugin marketplace add umputun/cc-thingz
/plugin install brainstorm@umputun-cc-thingz
/plugin install review@umputun-cc-thingz
/plugin install planning@umputun-cc-thingz
```
Install only what you want; the others (release-tools, thinking-tools, skill-eval, workflow) use the same pattern. Test one locally with `claude --plugin-dir plugins/brainstorm`, or copy files into your config by hand.

## Tip
skill-eval adds a step before every reply. Try it for a day to see whether the better skill use is worth the extra tokens for you.

Commands are copied from the project's README; check it for updates before you run them.
