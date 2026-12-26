---
url: https://skillnest.dev/skills/asd-ste100-skill/
title: "ASD-STE100 Claude Skill (danyuchn/asd-ste100-skill): Install"
description: "Rewrite ambiguous prompts, CLAUDE.md rules, and technical docs using ASD-STE100 Simplified Technical English in Claude Code (danyuchn/asd-ste100-skill)."
h1: "ASD-STE100 Skill — Simplified Technical English for Claude Code"
repo: "danyuchn/asd-ste100-skill"
---

# ASD-STE100 Skill — Simplified Technical English for Claude Code

## What ASD-STE100 Skill Does
`danyuchn/asd-ste100-skill` adapts the aerospace and engineering **ASD-STE100 Simplified Technical English** specification into a reusable Claude Code skill (`SKILL.md` bundled with reference rules and linting helpers). The README says it is built for agent-to-agent messages, tool and function descriptions, error messages, system prompts and inter-agent instructions. It applies the standard's principles rather than reproducing ASD's official ~900-word approved dictionary, and ships `scripts/ste-lint.py` to flag structural problems.

Everyday English is packed with words that carry multiple meanings, passive voice, and stacked clauses. Human readers usually infer the intended meaning from context, but LLM agents frequently misread fuzzy verbs—skipping steps, calling the wrong tool, or misinterpreting conditional rules. Applying ASD-STE100 rules rewrites every instruction into short, direct, single-meaning sentences that both humans and AI agents parse reliably.

## Core Rules Enforced
* **One meaning per word:** Replaces overloaded verbs (*check*, *handle*, *process*, *manage*) with exact verbs tied to one unambiguous action (*verify*, *parse*, *delete*, *run*).
* **Active voice and simple tenses:** States clearly who performs each action so agents do not confuse preconditions with required commands.
* **One instruction per sentence:** Breaks dense compound instructions into sequential, atomic steps.
* **No dropped words:** flags telegraphic shorthand that agents can misread.

## Install Command
```bash
npx skills add danyuchn/asd-ste100-skill
```
Manual option: `git clone https://github.com/danyuchn/asd-ste100-skill ~/.claude/skills/asd-ste100`. The repo also ships `scripts/ste-lint.py`, which flags semicolons, passive voice and long sentences.

## Before & After Example
* **Ambiguous original:** *"Before deploying, the build output should be checked and any broken links or schema issues handled properly."*
* **ASD-STE100 rewrite:** *"Run `npm run build`. Run `python3 scripts/qa_gate.py`. Fix every broken link and invalid schema before you run `wrangler deploy`."*

## When to Use vs. When to Skip
* **Use ASD-STE100 Skill** for `CLAUDE.md` files, MCP tool schemas, CLI documentation, incident runbooks, and engineering SOPs.
* **Skip ASD-STE100 Skill** for marketing copy, blog essays, or conversational UX writing where brand personality and stylistic variety matter more than strict control.

## Safety & Permissions Note
This skill operates primarily as a text-rewriting rule set (`SKILL.md` plus reference files). Before enabling any bundled helper scripts inside a repository, inspect the `scripts/` folder to confirm they only perform local Markdown or text linting and make no external network calls.

## Related Skills & Guides
Compare technical precision against conversational editing in [Humanize AI Text in Claude Code](/how-to/humanize-ai-text-claude/), or explore document workflows in [Claude Code Word DOCX](/how-to/claude-code-word-docx/) and the full [SkillNest.dev directory](/).

## FAQ
**What is ASD-STE100 and why use it with Claude Code?**
ASD-STE100 (Simplified Technical English) is an international controlled-language standard originally created for aerospace maintenance manuals. Applying it to `CLAUDE.md` and tool prompts reduces ambiguity so coding agents follow multi-step workflows consistently.

**Will ASD-STE100 Skill make my documentation sound robotic?**
It intentionally removes filler adjectives and stylistic flourishes in favor of exact clarity. That makes it ideal for runbooks, API references, and agent instructions, though you should not apply it to brand marketing pages.

**Can I run ASD-STE100 Skill only on specific documentation folders?**
Yes. Invoke it explicitly on `docs/`, `README.md`, or `CLAUDE.md` so your application source code stays untouched.
