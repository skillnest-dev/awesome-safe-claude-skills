---
url: https://skillnest.dev/skills/caveman/
title: "Caveman Skill for Claude Code: Cut Tokens, Install Guide"
description: "Caveman makes Claude Code answer tersely and shrinks tool output before the model reads it. Measured savings, /caveman modes and install commands."
h1: "Caveman — fewer tokens per Claude Code session"
repo: "juliusbrussee/caveman"
---

# Caveman

## What Caveman does
Caveman (`JuliusBrussee/caveman`) is a skill plus a local proxy for coding agents. It makes the agent answer in a terse "caveman" style and shrinks large tool output before the model reads it, while keeping the originals recoverable. Code, commands and error messages stay exact, so nothing you copy from a reply is shortened.

## What the project measured
These are the README's own numbers, not SkillNest.dev tests:
* **33.2% fewer input tokens** per session across six tasks with large tool output (HTML pages saved less, 9.9%).
* **Shorter answers:** on 10 developer questions, output fell from 6,983 tokens with no instruction to 4,119 with `/caveman` and 2,693 with `/ultracave`. A plain "Answer concisely." gave 4,334.
* **Web pages:** one 200-row table read as 121 tokens instead of 15,704.

## Modes
| Command | Effect |
| :--- | :--- |
| `/caveman` | Default terse mode |
| `/ultracave` | Most compressed |
| `/megacave` | Answers in Classical Chinese |
| `/caveman status` / `/caveman off` | Check or turn it off |

## Install command
Inside a Claude Code session:
```bash
/plugin marketplace add JuliusBrussee/caveman
/plugin install caveman@caveman
```
For every agent on your machine at once: `npx @caveman-ai/cli@latest`. For the skill alone without the proxy: `npx skills add JuliusBrussee/caveman -g`.

## When to use it, and when to skip it
* **Use Caveman** when long sessions hit context limits or your usage bill is driven by tool output (logs, web pages, big files).
* **Skip it** when you want detailed explanations, for example while learning a new codebase. Terse answers leave out the reasoning.

## Safety note
The full install runs a local proxy that sits between your agent and the model, and the "Auto" routing part needs a free account. If you only want shorter answers, the skill-only install (`npx skills add ... -g`) avoids the proxy.

## Related skills and guides
For quieter test and git output, see [RTK](/skills/rtk/). For writing less code rather than fewer words, see [Ponytail](/skills/ponytail/).

## FAQ
**Does Caveman change my code?**
No. The README says code, commands and error messages are kept exact. Only prose and tool output are compressed.

**How do I turn Caveman off?**
Run `/caveman off`. To remove it completely, run `npx -y github:JuliusBrussee/caveman -- --uninstall`.

**What license is Caveman under?**
Apache-2.0, with an MIT license file also included. "Caveman" and its logo are trademarks of Julius Brussee.
