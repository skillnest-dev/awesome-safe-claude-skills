---
url: https://skillnest.dev/skills/humanizer/
title: "Humanizer Skill: Remove AI Writing Patterns in Claude"
description: "Strip AI slop and robotic phrasing from docs, posts, and emails in Claude Code, Codex and other agents with Humanizer (blader/humanizer). 1-line install & FAQ."
h1: "Humanizer — AI-Slop Removal & Natural Writing Skill for Claude Code"
repo: "blader/humanizer"
---

# Humanizer — AI-Slop Removal & Natural Writing Skill for Claude Code

## What Humanizer Does
Humanizer (`blader/humanizer`) is an open-source agent skill for Claude Code, Codex, Gemini CLI, GitHub Copilot, Windsurf and other agents that support skills that strips recognizable AI writing tells out of drafts so your prose reads like a sharp human wrote it. Whether you are editing a launch announcement, technical blog post, README, or client email, Humanizer reads the full file before editing, removes formulaic AI clichés, tightens bloated transitions, and reports exactly how many sections it reviewed.

Unlike web-based "paraphraser" tools that mangled meaning with clunky synonyms, Humanizer runs directly inside your local repo—preserving technical accuracy, Markdown links, code blocks, and your own voice sample.

## Key Capabilities
* **Full-file context reading:** Reads the entire target file before rewriting (including files drafted earlier in the same session) so edits stay coherent from headline to closing paragraph.
* **Voice-sample matching:** Paste a short paragraph of your own writing alongside the prompt so Humanizer mirrors your natural sentence length, rhythm, and tone.
* **Section-level audit summary:** States explicitly how many sections were reviewed and flags any section it could not safely rewrite.
* **Universal agent support:** Installs natively as a Claude Code plugin or across Codex, Gemini CLI, GitHub Copilot, Windsurf and other agents via `npx skills`.

## Install Command
Inside Claude Code (v2.1.142+):
```bash
/plugin marketplace add blader/humanizer
/plugin install humanizer@humanizer
```
*For older Claude Code versions, Codex, or multi-agent installs:*
```bash
npx skills add blader/humanizer --global --agent claude-code
```
*(Replace `claude-code` with `codex` or `'*'` to install across all supported agents; omit `--global` for project-only installation.)*

## Example Prompts
* `/humanizer [paste your draft here]`
* *"Humanize the prose in `docs/launch-post.md` without changing any CLI commands, numbers, or Markdown links."*
* *"Rewrite `about.md` using Humanizer to match the voice of `samples/founder-note.md`."*

## Choosing the Right Humanizer Skill
| Skill | Best Language & Domain | Core Strength |
| :--- | :--- | :--- |
| **Humanizer** *(this skill)* | General English docs, blogs, emails | Fast AI-slop removal + custom voice matching |
| [Academic Humanizer](/skills/academic-humanizer/) | English research papers & LaTeX | Evidence-bound verbs, strict citation safety |
| [Humanizer Indonesia](/skills/humanizer-indonesia/) | Bahasa Indonesia papers & reports | Indonesian register calibration + local metrics |

## Safety & Permissions Note
Humanizer is a text-editing skill (`SKILL.md`) that modifies local Markdown or text files you point it at. Always run it on a Git-tracked working tree so you can `git diff` every rewrite and confirm no numbers, URLs, or legal disclaimers were unintentionally softened.

## Related Skills & Guides
Read our full comparison in [Humanize AI Text in Claude Code](/how-to/humanize-ai-text-claude/), or contrast conversational prose with strict precision in [ASD-STE100 Skill](/skills/asd-ste100-skill/).

## FAQ
**Does Humanizer change code blocks or technical terms in my Markdown files?**
No—when editing local documentation, it focuses on prose while leaving code blocks, commands, and URLs intact. Reviewing `git diff` afterward is still good practice.

**How do I make Humanizer sound like my own writing instead of generic casual prose?**
Include a 150–300 word sample of something you wrote yourself and ask Humanizer to match that cadence and vocabulary.

**Can I use Humanizer in Claude Desktop or Claude.ai without the CLI?**
Yes. Download the `blader/humanizer` repository as a ZIP from GitHub and upload it directly in Claude Settings under Skills.
