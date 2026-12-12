---
url: https://skillnest.dev/skills/marketing-skill/
title: "Marketing Skill for Claude Code: SEO, Content & Ad Copy Skills"
description: "Install a set of composable Claude Code marketing skills for competitor research, SEO briefs, content calendars, ad copy, and cold outreach. Free MIT plugin."
h1: "Marketing Skill — Composable Marketing & SEO Skills for Claude Code"
repo: "marcosmodly/marketing-skill"
---

# Marketing Skill — Composable Marketing & SEO Skills for Claude Code

## What Marketing Skill Does
Marketing Skill (`marcosmodly`) packages a dozen-plus composable Claude Code skills (competitor-research, seo-brief, content-calendar, ad-copy-generator, email-sequence, email-outreach, short-form-video, community-post-generator and more) into a single open-source plugin built for indie founders, solo developers, and lean growth teams. Instead of stuffing every marketing task into one bloated generic prompt, it separates the funnel into dedicated, reusable sub-skills—covering competitor positioning, SEO content briefs, editorial calendars, ad copy variations, cold outreach, short-form video scripts, and community-rules-aware posting.

Running these workflows inside Claude Code gives them a major advantage over web chat: Claude can read your actual landing pages, pricing tables, Astro or Next.js routes, and `sitemap.xml` directly from your local repository so every brief and ad angle stays grounded in real product features.

## What the skills cover
* **Research:** competitor research with an overview, recent moves, messaging analysis, SWOT and recommendations.
* **SEO & content:** SEO content briefs (including meta title and description), a content calendar and a content repurposer.
* **Ads & email:** ad copy variations, email sequences (drip, nurture, welcome) and personalized one-to-one outreach emails.
* **Community & Short-Form Video:** Rules-aware launch drafts for Reddit and Hacker News, plus short-form video packages for YouTube Shorts and TikTok.

## Install Command
```bash
claude plugin marketplace add marcosmodly/marketing-skill
claude plugin install marketing-skill@marketing-skill
```

## Example Prompt Inside Your Website Repo
> "Use the SEO brief sub-skill from `marketing-skill` to audit `src/pages/index.astro` and our top 5 product pages. Flag missing search intent, propose titles under 60 characters, and output a Markdown brief."

## Single Chat Prompt vs. Composable Marketing Skill
| Factor | One-Off ChatGPT/Claude Prompt | Marketing Skill |
| :--- | :--- | :--- |
| **Product context** | Requires manually pasting copy each time | Reads live repo pages, docs, and routes |
| **Consistency** | Tone and structure drift every session | Repeatable templates per channel & stage |
| **Modularity** | All-or-nothing output | Invoke only the exact sub-skill you need |

## When to Use vs. When to Skip
* **Use Marketing Skill** when you want structured SEO briefs, landing-page audits, and campaign drafts versioned right beside your codebase.
* **Skip** automated social publishing pipelines until you manually edit for authentic voice and verify platform rules—especially on Reddit and Hacker News, where promotional templates get flagged quickly.

## Safety & Permissions Note
Because this plugin supports optional publishing pipelines, audit any bundled scripts, webhook endpoints, or environment variables before supplying API tokens or granting write access to live CMS or social accounts.

## Related Skills & Guides
Pair Marketing Skill with [Claude Code SEO audit](/how-to/claude-code-seo-audit/), [Stickman Video Director](/skills/stickman-video-director/) for Shorts, and [Xiaodou Open Platform](/skills/xiaodou-open-platform/) when adding China checkout flows.

## FAQ
**Do I need to run all the skills together?**
No. Each sub-skill is composable, so you can invoke just the SEO brief generator or competitor teardown on demand without triggering the rest of the pipeline.

**Can Marketing Skill read my local Astro or Next.js pages directly?**
Yes. Because it runs inside Claude Code, it can inspect your local templates, metadata, and Markdown collections without manual copy-pasting.

**Does it work with other `SKILL.md`-compatible agents?**
The Markdown-based prompt skills work across most `SKILL.md` agents, while any optional publishing scripts depend on your local CLI and API credentials.
