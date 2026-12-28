---
url: https://skillnest.dev/skills/claude-trading-skills/
title: "Claude Trading Skills: Investing, Risk and Backtest Skills"
description: "Claude Trading Skills is an open-source toolkit for market review, risk checks, trade planning, journaling and backtesting with Claude. Setup paths, costs, cautions."
h1: "Claude Trading Skills: A Decision Process Toolkit for Traders"
repo: "tradermonty/claude-trading-skills"
---

# Claude Trading Skills: A Decision Process Toolkit for Traders

## What it is
Claude Trading Skills (tradermonty/claude-trading-skills) is a set of Claude skills for individual investors and traders, built first for the author's own trading. It has two pillars:
* **Investing and discretionary trading:** long-term investing, ETFs and dividend stocks at the core, with disciplined swing trading on the side when conditions suit it.
* **Quant and strategy research:** turn an idea into a hypothesis, check the data, run backtests with realistic costs and audit the results before risking money.

The author is explicit that this is **not a signal service and not a promise of profit**. The goal is to structure market review, risk management, research, trade planning, journaling and review, not to hand buy and sell decisions to AI.

## Skill areas
Market regime, core portfolio, dividend income, swing opportunities, trade planning, trade memory (a journal), strategy research and backtesting, plus daily monitoring and weekly review workflows.

## Ways to start
* **In the browser:** the TraderMonty Research plugin in Claude for US stocks, news and research methods, with no scripts or API keys.
* **No market-data key:** practice a risk review with the fictional offline demo; the starter path uses public CSVs, chart screenshots and local files.
* **Claude Code:**
```bash
claude plugin marketplace add tradermonty/claude-trading-skills
claude plugin install trading-skills-analysis@claude-trading-skills
```

## What it costs
The skills are free. FMP, FINVIZ Elite and Alpaca are optional paid data or broker integrations for specific workflows.

## Before you use it
Treat every output as research notes, not advice. Check numbers against the source, keep broker credentials out of chat, and do not let an agent place trades for you without reviewing them. SkillNest is not a financial adviser, and neither is this toolkit.
