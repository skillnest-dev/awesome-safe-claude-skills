---
url: https://skillnest.dev/skills/firecrawl/
title: "Firecrawl for Claude Code: Scrape and Search the Web (MCP, CLI)"
description: "How Firecrawl connects Claude Code and other agents to the web: search, scrape pages to clean Markdown, Local vs Cloud vs self-hosted, and the no-key quick start."
h1: "Firecrawl: Give Claude Code Clean Web Data"
repo: "firecrawl/firecrawl"
---

# Firecrawl: Give Claude Code Clean Web Data

## What it does
Firecrawl (firecrawl/firecrawl) connects AI agents to the web. An agent can search, read any page as clean Markdown or structured JSON, take screenshots and act on pages, including JavaScript-heavy sites. The project also runs Alexandria, a library of data providers (company filings, court records, research papers) that an agent can query for answers from the source.

## Three ways to run it
* **Firecrawl Local:** one binary on your own machine, with clean Markdown, an MCP server for your agent and the Firecrawl API on localhost.
* **Firecrawl Cloud:** everything Local does, at scale, with nothing to run. It adds search, Alexandria, Interact and Agent behind one API.
* **Self-hosting:** deploy the full server from `apps/api` on your own infrastructure.

## Try it without an account
Firecrawl Keyless works with no API key or signup across MCP, the CLI and the API, with a daily cap per IP address:
```bash
npx -y firecrawl-cli@latest scrape https://firecrawl.dev
```
A free account adds 1,000 credits a month. With an API key you can call search and scrape from Python, Node.js, cURL or the CLI, for example `firecrawl search "firecrawl" --limit 5`.

## When to use it in Claude Code
* Research tasks where the agent needs the full text of search results, not just snippets.
* Turning documentation sites or blog posts into Markdown the agent can read with fewer tokens.
* Pages that only render with JavaScript, where a plain fetch returns an empty shell.

## Before you use it
* Scraped pages are untrusted input: a page can contain text written to steer your agent. Keep the agent from running commands found in scraped content.
* Respect each site's terms and robots rules, and the rate caps on the keyless tier.
* With Cloud, your queries and the pages you fetch go to Firecrawl's servers; Local keeps them on your machine.

Commands are copied from the project's README; check it for updates before you run them.
