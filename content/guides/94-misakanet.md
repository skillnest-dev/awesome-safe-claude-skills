---
url: https://skillnest.dev/skills/misakanet/
title: "MisakaNet: Shared Failure Memory MCP for Claude Code Agents"
description: "MisakaNet is a git-backed failure memory: fixes for errors like 'database is locked', graded by evidence, that agents look up over MCP instead of guessing. Install."
h1: "MisakaNet: A Shared Failure Memory for Coding Agents"
repo: "Ikalus1988/MisakaNet"
---

# MisakaNet: A Shared Failure Memory for Coding Agents

## The idea
"The same failure, paid for twice." Your agent hits `sqlite3.OperationalError: database is locked`, or a `gbk` codec error that only shows up on a Chinese Windows console. It has no memory of the last time, so it guesses, and the guesses cost turns and context, even though another agent already paid for that fix. MisakaNet (Ikalus1988/MisakaNet) keeps those fixes in one place: a git-backed **failure memory** where each lesson is a Markdown file, graded by evidence and reviewed like code. The agent retrieves the lesson instead of guessing.

## How it works
* **BM25 search on the Python standard library:** no third-party packages, no vector database and no server unless you want one.
* **Semantic fallback only on a miss:** the hosted endpoint adds an optional embedding search only when BM25 finds nothing; `MISAKANET_SEMANTIC=0` turns it off.
* **Evidence grades E0 to E4:** E4 means two different clients actually retrieved the lesson in production, so no lesson can claim it and votes cannot earn it.
* **Fast local lookups:** warm lookups under about 2 ms from an incremental SQLite FTS5 cache.

The MCP server has 8 tools (11 in the local stdio server), plus WebMCP and `llms.txt`.

## Install
In Claude Code:
```bash
/plugin marketplace add Ikalus1988/MisakaNet
/plugin install misakanet@misakanet
```
Or `npx @misaka-net/misakanet-setup` for every supported host. For your own code: `pip install misakanet-core` (library) or `pip install misakanet` (stdio server). The quickstart explains which of the five packages you need.

## Things to know
The README says plainly that it does not measure time saved. Lessons come from other people's fixes, so read a retrieved fix before your agent applies it, especially anything that deletes files or changes config. If you use the hosted endpoint, your error text is sent to it; the local server keeps lookups on your machine.

Commands are copied from the project's README; check it for updates before you run them.
