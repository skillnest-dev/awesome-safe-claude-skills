---
url: https://skillnest.dev/skills/paper-search-pro/
title: "Paper Search Pro: Literature Search Skill for Claude Code"
description: "Paper Search Pro searches OpenAlex, Semantic Scholar, CrossRef, PubMed and arXiv from Claude Code and writes one HTML report. Install, sources and use."
h1: "Paper Search Pro: Academic Literature Search Skill for Claude Code and Codex"
repo: "O0000-code/paper-search-pro"
---

# Paper Search Pro: Academic Literature Search Skill for Claude Code and Codex

## What it does
Paper Search Pro (O0000-code/paper-search-pro, Apache-2.0) runs a real multi-source literature search from your coding agent. It queries OpenAlex, Semantic Scholar, CrossRef, PubMed and arXiv, adds Chinese sources (NSSD and yiigle) for Chinese queries and OpenReview acceptances for AI topics, sorts papers into relevance tiers with parallel sub-agents, and writes a self-contained HTML report. It needs no extra LLM keys: your agent is the LLM.

## Features
* **Five open sources plus extras:** OpenAlex, Semantic Scholar, CrossRef, PubMed and arXiv; NSSD and yiigle for Chinese; OpenReview for ICLR, NeurIPS and ICML.
* **Four relevance tiers** and journal partitions, so the strongest papers come first.
* **Search strings for closed databases:** for Web of Science, Scopus, Embase and CNKI it writes paste-ready search strategies you run yourself.
* **One HTML report** you can open in any browser; there is a live demo report on the project page.

## Install
```bash
git clone https://github.com/O0000-code/paper-search-pro.git ~/.claude/skills/paper-search-pro
export PSP_HOME="$HOME/.claude/skills/paper-search-pro"
python3 -m pip install -r "$PSP_HOME/scripts/requirements.txt"
```
Commands are copied from the project's README; check it for updates before you run them, and read the safety scan on this page first.

## Example prompts
* `Find recent papers on CRISPR off-target detection and rank them`
* `Give me a Web of Science search string for long COVID cognitive outcomes`
* `Search arXiv and OpenReview for diffusion model distillation`

## When to use it
* **Use it when** you are starting a literature review or need a quick, sourced overview of a research topic.
* **Skip it when** you need a systematic review that must follow PRISMA by hand: use its search strings as a starting point, not as the review itself.

## FAQ
**Does Paper Search Pro need API keys?**  
No LLM keys: the coding agent does the reading. CrossRef only asks for an email address.

**Can it search Web of Science or Scopus?**  
Not directly. It writes paste-ready search strategies for those databases so you can run them yourself.

**What license is it under?**  
Apache License 2.0.

## Related
[Best research skills](/best/research/) · [Academic Humanizer](/skills/academic-humanizer/) · [Iris](/skills/iris/) for scientific figures
