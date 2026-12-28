---
url: https://skillnest.dev/skills/aigc-weekly/
title: "AIGC Weekly (miantiao-me/aigc-weekly): AI-Curated Newsletter Stack"
description: "An AIGC newsletter curated by an AI agent: OpenCode skills and MCP update a Payload CMS on Next.js, all on Cloudflare Workers, D1, R2 and Containers. How it works."
h1: "AIGC Weekly: A Newsletter Run by an AI Agent on Cloudflare"
repo: "miantiao-me/aigc-weekly"
---

# AIGC Weekly: A Newsletter Run by an AI Agent on Cloudflare

## What it is
AIGC Weekly (miantiao-me/aigc-weekly, "Agili's AIGC Weekly") is a Chinese weekly digest of AI-generated content news, tools and resources, curated by an agentic AI. The repository is the whole working system, so it is a useful blueprint if you want an agent that collects content and publishes it for you.

## How it is built
* **Next.js app (`app/`):** the reader-facing site plus the Payload CMS admin, on Next.js with OpenNext.
* **OpenCode agent (`agent/`):** a separate agent service on Cloudflare Containers that gathers information and updates the CMS through MCP. Its skills, sub-agents and commands live in `agent/.opencode/`, and its MCP servers and model in `agent/opencode.json`.
* **Cloudflare Worker (`worker/`):** forwards requests to the container and controls its lifecycle.
* **Data:** Cloudflare D1 (SQLite) for the database and R2 for storage. Firecrawl handles crawling and extraction.

## Running your own
You need Node.js 22+, pnpm 10+ and a Cloudflare account:
```bash
git clone https://github.com/miantiao-me/aigc-weekly.git
cd aigc-weekly
pnpm install
pnpm generate:types
```
Copy `.env.example` to `.env.local` and `worker/.env.example` to `worker/.env.local`, set the D1, R2 and `PAYLOAD_SECRET` bindings in `wrangler.jsonc`, and add a Firecrawl API key.

## Costs and cautions
Cloudflare Containers need a paid Workers plan, or you run the agent locally. Firecrawl and the model provider bill separately. An agent that publishes on its own can publish mistakes, so keep a review step before an issue goes out.
