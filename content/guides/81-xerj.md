---
url: https://skillnest.dev/skills/xerj/
title: "XERJ: Local AI Search Engine and MCP Server for Claude Code"
description: "XERJ is a single Rust binary that indexes code, docs and PDFs for Claude Code and Cursor over MCP, with reference coding to cut tokens. Install and how it works."
h1: "XERJ: Local Search Engine for Coding Agents"
repo: "xerj-org/xerj"
---

# XERJ: Local Search Engine for Coding Agents

## What it does
XERJ (xerj-org/xerj) is a local-first search engine and MCP server for AI agents in one Rust binary. It indexes code, docs, logs, JSONL/CSV and PDFs for full-text (BM25), vector and hybrid search, code search and agent memory, behind an Elasticsearch-compatible API. It works with Claude Code, Cursor and any MCP client, and runs offline on CPU with no GPU.

## Reference coding
The main use case is "reference coding": point the agent at a task, and XERJ downloads the open-source repositories closest to it, indexes them, and lets the agent search how they solved the problem before it writes its own code, instead of reading files one by one. The project's case study reports 2.7x fewer output tokens at the same 16/16 solve rate; users report around 5x in daily work.

## Facts model
XERJ also answers questions over facts you store: a small model turns your question into a short program (look up, compare, count) that the engine runs. Answers point to the stored fact and its quoted span, and the engine returns `UNKNOWN` when the data cannot support an answer and `CONFLICT` when two facts disagree. The README lists measured results and limits for Query-1 and Query-1.5.

## Install
One-prompt install for a coding agent:
```text
Install XERJ (docs: https://xerj.org/llms.txt), index this project's sources, and set up reference coding: clone and index the open-source repos closest to what we're building, and search how they solved a problem before writing code.
```
Or run the installer yourself:
```bash
curl -fsSL https://xerj.org/get | sh
```
Add `-s -- --with-model` to include the facts model.

## Before you install
The installer pipes a remote script into your shell; download and read it first if you prefer. Reference coding clones third-party repositories onto your machine, so check their licenses before reusing code.
