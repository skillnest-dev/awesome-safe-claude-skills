---
url: https://skillnest.dev/skills/marketingskills/
title: "Marketing Skills for Claude Code: 53 Skills (Corey Haines)"
description: "coreyhaines31/marketingskills gives Claude Code 53 marketing skills for SEO, CRO, copywriting, ads and launches. Full list, install commands and setup."
h1: "Marketing Skills — 53 marketing workflows for Claude Code"
repo: "coreyhaines31/marketingskills"
---

# Marketing Skills

## What Marketing Skills does
Marketing Skills (`coreyhaines31/marketingskills`, MIT license) is a free collection of 53 markdown skills that give Claude Code, Codex, Cursor and other agents marketing workflows: conversion optimization, copywriting, SEO, analytics and growth.

## The skills, by area
| Area | Skills |
| :--- | :--- |
| SEO & content | seo-audit, ai-seo, site-architecture, programmatic-seo, schema, content-strategy, aso, link-building |
| Conversion | cro, signup, onboarding, popups, paywalls |
| Copy | copywriting, copy-editing, cold-email, emails, social, video, image, sms |
| Paid & measurement | ads, ad-creative, ab-testing, analytics, conversion-tracking, attribution |
| Growth & retention | churn-prevention, referrals, free-tools, lead-magnets, community-marketing, co-marketing, influencer-marketing |
| Sales & go-to-market | revops, sales-enablement, launch, pricing, competitors, competitor-profiling, directory-submissions, prospecting, events, public-relations, offers |
| Strategy | marketing-ideas, marketing-psychology, marketing-plan, marketing-loops, marketing-council, customer-research, reverse-engineer-marketing, product-marketing |

## Install command
```bash
npx skills add coreyhaines31/marketingskills -a claude-code
```
Or as a plugin inside Claude Code:
```bash
/plugin marketplace add coreyhaines31/marketingskills
/plugin install marketing-skills
```
To add only a few skills: `npx skills add coreyhaines31/marketingskills --skill cro copywriting`.

## Set up the product context first
Run the `product-marketing` skill once. It writes `.agents/product-marketing.md` with your product, audience and positioning, and every other skill reads that file before it acts. Without it, the output stays generic.

## When to use it, and when to skip it
* **Use it** if you run marketing for your own product from the same repo as the code, so Claude can read your real pages.
* **Skip the full set** if you only need one job; install single skills with `--skill` to keep triggers focused.

## Related skills and guides
For a deeper SEO audit, see [claude-seo](/skills/claude-seo/). Read our [Claude Code SEO audit guide](/how-to/claude-code-seo-audit/).

## FAQ
**Is it free?**
Yes, MIT licensed.

**Where did product-marketing-context.md go?**
In version 2.0 it moved to `.agents/product-marketing.md`. The README says the skills still read the old location, so moving it is optional.
