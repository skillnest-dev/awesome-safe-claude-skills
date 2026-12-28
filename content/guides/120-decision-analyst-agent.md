---
url: https://skillnest.dev/skills/decision-analyst-agent/
title: "Decision Analyst Agent: Run Big Decisions Through 7 Checks"
description: "A Claude Code agent that runs a decision through reframing, expected value, base rates, sunk cost, Bayesian updating, survivorship and Kelly sizing. Install and limits."
h1: "Decision Analyst Agent: Structured Decisions Instead of Gut Feel"
repo: "Upties/decision-analyst-agent"
---

# Decision Analyst Agent: Structured Decisions Instead of Gut Feel

## What it does
decision-analyst-agent (Upties) is a Claude Code agent that runs a real decision through a fixed set of thinking tools and returns a structured recommendation. Its pitch: gut instinct is fine for what to eat, but for career moves, investments or other choices that shape your life, the brain's biases get in the way.

## The checks it runs, in order
1. **Reframe first:** strip out emotion and sunk costs; what are you actually deciding?
2. **Expected value:** weigh outcomes by how likely they are.
3. **Base rate check:** how often does this usually work out for people in your position?
4. **Sunk cost audit:** ignore money and time already spent.
5. **Bayesian update:** adjust for new evidence without ignoring it or overreacting.
6. **Survivorship check:** look for the failures you don't hear about.
7. **Kelly sizing:** how much to commit, instead of all or nothing.

The biases it targets: loss aversion, base rate neglect, the sunk cost fallacy, survivorship bias, poor updating and all-or-nothing bets.

## Install
```bash
git clone https://github.com/Upties/decision-analyst-agent.git
cp decision-analyst-agent/decision-analyst.md ~/.claude/agents/
```
Then ask Claude Code to use the decision-analyst agent and describe your options.

## Limits
The analysis is only as good as the numbers you give it; probabilities you guess stay guesses. Kelly sizing assumes you know your odds, which is rarely true outside games, so treat its suggestion as an upper bound. For money, health or legal decisions, use it to organize your thinking, then check with a qualified person.
