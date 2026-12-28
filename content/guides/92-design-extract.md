---
url: https://skillnest.dev/skills/design-extract/
title: "designlang: Extract a Website's Design System for Claude Code"
description: "designlang extracts any website's colours, type, spacing and components into tokens, a Tailwind theme and an MCP server so Claude Code builds on-brand UI. Commands."
h1: "designlang: Extract a Website's Design System for Your AI Editor"
repo: "Manavarya09/design-extract"
---

# designlang: Extract a Website's Design System for Your AI Editor

## What it does
designlang (Manavarya09/design-extract, MIT) reads the design system of any live website: colours, type, spacing, radii, shadows, motion and components. It hands the result to your code and your AI editor so Claude Code, Cursor and other agents build UI that matches a brand instead of a generic default. It needs Node 20+ and no account.

## One command
```bash
npx designlang stripe.com
```
This writes `./design-extract-output/` with:
* W3C DTCG design tokens and `variables.css`;
* a `tailwind.config.js` and a shadcn/ui `globals.css` theme;
* Figma variables;
* a DESIGN.md-style design language file and a paste-ready prompt pack.

Run `designlang mcp` to serve the result to your AI editor over MCP.

## Other commands
```bash
npx designlang slop https://yoursite.com                 # how generic does it look? a score out of 100
npx designlang verify-ui localhost:3000 --brand DESIGN.md # check your UI against the brand at 390, 768 and 1280px
```

## Good uses
* Pull your own company's live site into tokens when the design files are out of date.
* Check a new page against your brand before release with `verify-ui`.
* Score a landing page with `slop` to see which parts look like every other AI-built site.

## Be careful with other people's brands
Extracting a competitor's design to study it is one thing; shipping a copy of their look, logo or trade dress is another. Use extracted tokens from sites you own or have permission to imitate.

Commands are copied from the project's README; check it for updates before you run them.
