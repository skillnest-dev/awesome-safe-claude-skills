---
url: https://skillnest.dev/skills/paywall-expert/
title: "Paywall Expert: Claude Code Skill for Pricing Tests"
description: "Adapty's Paywall Expert tells you to ship, hold or roll back a paywall or price test, judged on net revenue per user. Install, commands and an example."
h1: "Paywall Expert: Paywall and Pricing Decisions in Claude Code"
repo: "adaptyteam/paywall-expert"
---

# Paywall Expert: Paywall and Pricing Decisions in Claude Code

## What it does
Adapty's Paywall Expert reads a paywall screenshot or the numbers from a price test and gives a verdict: ship it, hold it, or roll it back. A bundled Python calculator (no packages) removes the store fee and compares net revenue per user, not just conversion, and says how many more users a test needs before it can be called. Commands cover paywall audits, A/B test verdicts and price-rise estimates. MIT licensed.

## Features
* **A worked example from the README:** a weekly price raised from $6.99 to $8.99 dropped conversion from 8.0% to 7.1% but raised net revenue per user from $0.48 to $0.54. Verdict: hold, and keep both prices running until each group has about 12,000 users.
* **Commands:** `/paywall-expert audit` scores a paywall screenshot and rewrites its copy; `/paywall-expert test` judges a test or says how many users you still need; `/paywall-expert price` estimates what a price rise does to buyers.
* **Calculator:** figures come from a bundled Python 3.8+ calculator with the store fee removed; no packages needed.

## Install
```bash
/plugin marketplace add adaptyteam/paywall-expert
/plugin install paywall-expert@paywall-expert
```
Commands are copied from the project's README (adaptyteam/paywall-expert); check it before you run them, and read the safety scan on this page first.

## Example prompts
* `/paywall-expert test old: 4,000 users, 320 buyers at $6.99 new: 4,100 users, 290 buyers at $8.99`
* `/paywall-expert audit (with a screenshot of your paywall)`

## FAQ
**Is Paywall Expert free?**  
Yes, MIT licensed. Adapty's benchmark data keeps its own MIT notice.

**Does it work outside Claude Code?**  
Yes: `npx skills add adaptyteam/paywall-expert` installs it for Codex, Cursor and other agents.

## Related
[Best marketing skills](/best/marketing/) · [Marketingskills](/skills/marketingskills/)
