---
url: https://skillnest.dev/skills/okf-skills/
title: "okf-skills: Write and Validate Open Knowledge Format Bundles"
description: "okf-skills is a community toolkit for Open Knowledge Format: skills, subagents and an MCP server to author, validate and visualize OKF Markdown knowledge bundles."
h1: "okf-skills: Community Toolkit for Open Knowledge Format"
repo: "ekar-is/okf-skills"
---

# okf-skills: Community Toolkit for Open Knowledge Format

## What OKF is
OKF, the Open Knowledge Format, describes itself as an open format for knowledge: the metadata, context and curated insight about data and systems. A bundle is a folder of Markdown files with YAML frontmatter, readable by people and agents alike. There is no schema registry, no central authority and no required tool. The frontmatter can carry provenance, trust, freshness, lifecycle and attestation, so a reader can tell a confirmed fact from a stale guess. Google Cloud's Data Cloud team first published the spec (announced June 2026); it is now developed by the open-knowledge-format organization.

## What okf-skills does
okf-skills (ekar-is/okf-skills) is an independent community toolkit, not part of the spec. Its skills and scripts help an agent author, maintain, consume, validate and visualize OKF bundles. The live demo shows a fictional storefront bundle as an interactive graph: click a concept to see its trust tier, staleness, sources and backlinks, with nothing leaving the page.

## Install
Full toolchain as a Claude Code plugin (skills, subagents, a Stop hook and an MCP server):
```bash
/plugin marketplace add ekar-is/okf-skills
/plugin install okf-skills@ekar-is
```
Skills only, through skills.sh:
```bash
npx skills add ekar-is/okf-skills
```
Validation and visualization need Python 3.11+ with `uv` (or `pip install pyyaml`).

## When it is useful
Teams documenting data sets and systems who want that knowledge in plain files that agents can trust, with freshness and sources attached, instead of a wiki nobody updates. The plugin adds a Stop hook, so check what it runs at the end of each turn.

Commands are copied from the project's README; check it for updates before you run them.
