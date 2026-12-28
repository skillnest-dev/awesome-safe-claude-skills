---
url: https://skillnest.dev/skills/open-steps/
title: "Open Steps: Plain-Language Agent Skills for Non-Engineers"
description: "Open Steps makes Claude Code, Codex and Cursor report in plain words: done or not, step-by-step instructions, simple questions, premortems and checked work."
h1: "Open Steps: Agent Skills That Talk to Non-Engineers"
repo: "kharmanskyi/open-steps"
---

# Open Steps: Agent Skills That Talk to Non-Engineers

## Why it exists
Pavlo Kharmanskyi, a product-side builder with twenty years of building web products but no engineering background, started vibecoding a product of his own and hit a wall: the agent did excellent work, then reported it in commit hashes and jargon, and he could not tell whether the work was done. Open Steps (kharmanskyi/open-steps) is the skill pack he built so that agents in Claude Code, Codex, Cursor and Gemini CLI keep the work readable for the person running it.

## The skills
* **os-done-or-not:** a one-screen verdict: done or not, anything needed from you, any new debt, safe to close.
* **os-step-by-step:** numbered steps a non-technical person can follow; the agent must try everything itself first and ask only for what it cannot do.
* **os-ask-simple:** a question in plain words, what each choice costs later, and one marked recommendation.
* **os-what-could-go-wrong:** a premortem: it assumes the decision already failed and works backwards, in a fresh agent.
* **os-whats-next:** merges what is verified and ready, then recommends the next task and says why.
* **os-check-work:** does not trust another session's report; checks every claim against what actually happened.
* **os-say-simple:** rewrites any text in plain words without losing facts or bad news.
* **os-big-picture:** keeps a `BIG-PICTURE.md` overview of the project.

## Install in Claude Code
```bash
git clone https://github.com/kharmanskyi/open-steps.git
claude plugin marketplace add ./open-steps && claude plugin install open-steps@open-steps
```
Run `/open-steps:os-install-check` afterwards. Several skills read pull requests with the GitHub CLI (`gh pr view`, `gh pr checks`), and os-whats-next can merge with `gh pr merge`, so install and sign in to `gh` and decide whether you want the agent to merge on its own.
