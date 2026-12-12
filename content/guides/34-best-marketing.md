---
url: https://skillnest.dev/best/marketing/
title: "Best Claude Skills for Marketing (2026): SEO, Ads & Copy"
description: "The best Claude Code marketing skills compared: Corey Haines' 53-skill pack, Marketing Skill, SEO and ads skills. What each does and how to set them up."
h1: "Best Claude marketing skills (2026)"
---

# Best Claude marketing skills

## The short answer
For most people, start with **[Marketing Skills by Corey Haines](/skills/marketingskills/)**: 53 free skills covering SEO, conversion, copy, ads, analytics and launches. Add a specialist skill only for the one job you do most, such as an SEO audit or ad creative.

## How the main options compare
| Skill | Skills inside | Strongest at | Install |
| :--- | :--- | :--- | :--- |
| [Marketing Skills](/skills/marketingskills/) (`coreyhaines31/marketingskills`) | 53 | Breadth: SEO, CRO, copy, ads, pricing, launches | `npx skills add coreyhaines31/marketingskills -a claude-code` |
| [Marketing Skill](/skills/marketing-skill/) (`marcosmodly/marketing-skill`) | A smaller composable set | Content pipeline: competitor research, SEO briefs, content calendar, ad copy, short video | `claude plugin marketplace add marcosmodly/marketing-skill` |
| [claude-seo](/skills/claude-seo/) | SEO only | Technical SEO and schema audits | See the skill page |
| [claude-ads](/skills/claude-ads/) | Paid ads | Ad account audits and ad copy | See the skill page |

## Set up product context first
Marketing output is only as good as what Claude knows about your product. In Corey Haines' pack, run the `product-marketing` skill once: it writes `.agents/product-marketing.md` with your product, audience and positioning, and every other skill reads it first. Without that file, the copy stays generic.

## Why run marketing in Claude Code instead of a chat window
Claude Code works inside your project, so it can read your real landing pages, pricing, docs and sitemap rather than a summary you paste in. It can also write the changes back: new page copy, schema markup, meta descriptions.

## Example prompts
* "Run an SEO audit of this site and list the ten fixes with the biggest impact."
* "Rewrite the pricing page for conversion, keep the plan names and prices."
* "Draft five ad variations for the launch, one per audience in product-marketing.md."
* "Build a competitor comparison page against the two products in our docs."

## Which to install
* **Solo founder or small team:** Marketing Skills, then the `product-marketing` setup.
* **Content-heavy site:** add Marketing Skill for its research-to-calendar pipeline.
* **Agency running audits:** add a dedicated SEO or ads skill.

## FAQ
**Are Claude marketing skills free?**
The skills on this page are open source. You still pay for your Claude plan or API usage.

**Do they work in Claude.ai or only Claude Code?**
They are built as Agent Skills, so they work in Claude Code and other agents that support SKILL.md, such as Codex and Cursor.

**How many skills should I install?**
Fewer than you think. Every installed skill adds a trigger Claude has to choose between. Install single skills with `--skill` when you only need a few.
