---
url: https://skillnest.dev/skills/claude-procurement-skill/
title: "Claude Procurement Skill: Research Any Purchase Like a Buyer"
description: "A Claude Code skill that runs any purchase through a procurement workflow: requirements, compatibility, fair-price discovery, total cost and vendor risk. How to use."
h1: "Claude Procurement Skill: Professional Buying Research for Any Purchase"
repo: "emircbngl/claude-procurement-skill"
---

# Claude Procurement Skill: Professional Buying Research for Any Purchase

## What it does
claude-procurement-skill (emircbngl, MIT) turns any buying decision, from a USB cable to an enterprise SaaS contract, into a procurement workflow: written requirements, fair-price discovery, total cost of ownership, vendor risk, a documented decision and a plan for after the purchase. It works for bikes, PC builds, cameras, appliances, furniture, smart-home devices, SaaS tools and more.

## How it works
* **A procurement pipeline** modelled on the CIPS 13-stage procurement cycle, condensed to 11 steps an LLM can run.
* **Kraljic matrix classification** (routine, leverage, bottleneck, strategic) so the depth fits the purchase: no over-engineering a cable, no under-engineering a medical device.
* **Compliance and compatibility first:** certification marks (CE, FCC, UL, RoHS), authorized dealers, return policies, IoT privacy checks and fit with what you already own.
* **Fair prices, not just list price:** eight price tiers (list, street, net, refurbished, used, gray market, bundle, trade-in), a three-quote rule, 6 to 12 months of price history and regional price sites.
* **A decision memo** with all sources, saved to `tasks/research/<slug>.md` in your working folder.

## Install and use
Clone the repository into your Claude Code skills folder:
```bash
cd ~/.claude/skills/
git clone https://github.com/emircbngl/claude-procurement-skill.git
```
Then ask in plain language, for example: "Research a gravel bike upgrade. I have a Giant Revolt with a BSA bottom bracket, 142x12 thru-axle, flat-mount brakes and 11-speed 105."

## Tips
The more of your existing setup you describe, the better the compatibility check. Prices and stock change daily, so confirm the final price with the seller before you buy.
