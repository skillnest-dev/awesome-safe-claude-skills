---
url: https://skillnest.dev/skills/anthropics-skills/
title: "Anthropic Official Skills (anthropics/skills) for Claude"
description: "Install Anthropic's official open-source Claude Code skills (anthropics/skills) for DOCX, PDF, PPTX, XLSX, MCP building, and web testing. Setup & FAQ."
h1: "Anthropic Official Skills (anthropics/skills) — Document & Agent Skills"
repo: "anthropics/skills"
---

# Anthropic Official Skills (anthropics/skills) — Document & Agent Skills

## What Anthropic's Official Skills Repository Provides
`anthropics/skills` is Anthropic's official public repository of Agent Skills for Claude Code, Claude.ai, and the Claude API. It serves two essential roles for developers: first, it packages production-grade **document skills** (`docx`, `pdf`, `pptx`, `xlsx`) that mirror the real document-creation workflows inside Claude products; second, it provides canonical **example skills** covering creative design, enterprise workflows, MCP server scaffolding, and automated web-app testing.

Every skill inside the repository is structured as a self-contained folder with a `SKILL.md` file (YAML frontmatter + step-by-step instructions) plus supporting scripts or templates that Claude loads dynamically only when a task matches.

## Key Skill Packs Included
* **Document skills (`document-skills`):** Structured workflows for creating, editing, and inspecting Word (`.docx`), PDF (`.pdf`), PowerPoint (`.pptx`), and Excel (`.xlsx`) files with formatting discipline.
* **Technical & engineering examples (`example-skills`):** Reference skills for building Model Context Protocol (MCP) servers, running browser-based web testing, and automating developer workflows.
* **Creative and enterprise examples:** skills for creative work and for workflows like communications and branding, showing how to package your own guidelines as `SKILL.md` folders.
* **Canonical authoring blueprint:** The safest reference for learning how to write, structure, and package your own custom Claude Code skills.

## Install Command
Register the official repository directly inside Claude Code as a plugin marketplace:

```bash
/plugin marketplace add anthropics/skills
```
Then open **Browse and install plugins** → select **`anthropic-agent-skills`** → choose **`document-skills`** or **`example-skills`** → click **Install now**.

## Official Anthropic Skills vs. Community Skills
| Dimension | `anthropics/skills` (Official) | Community Skill Repositories |
| :--- | :--- | :--- |
| **Maintenance & trust** | Maintained directly by Anthropic | Varies by author (check Safety Scan) |
| **Scope** | Foundational docs (DOCX/PDF/PPTX/XLSX) & blueprints | Deep niche workflows (VFX, SEO, Obsidian, Git) |
| **Best role in your stack** | Baseline foundation installed first | Selective add-ons for specific projects |

## When to Use vs. When to Skip
* **Use `anthropics/skills`** as your baseline install for reliable Office/PDF document generation and as the gold-standard reference when authoring custom team skills.
* **Pair with community skills** when you need specialized vertical workflows like [Impeccable](/skills/impeccable/) for UI auditing or [RTK](/skills/rtk/) for CLI token compression.

## Safety & Permissions Note
Although `anthropics/skills` is maintained by Anthropic, document and testing skills execute local scripts (Python/Node) to build or inspect files. Always review which dependencies are installed in your environment and run untrusted third-party documents through read-only inspection before batch processing.

## Related Skills & Guides
Explore our hands-on tutorials built around these workflows: [Claude Code PDF guide](/how-to/claude-code-pdf/), [Claude Code Excel guide](/how-to/claude-code-excel/), [Claude Code Word DOCX guide](/how-to/claude-code-word-docx/), and [Claude Code PowerPoint guide](/how-to/claude-code-powerpoint/).

## FAQ
**Should I install both `document-skills` and `example-skills`?**
Install `document-skills` immediately if you generate reports, spreadsheets, or slide decks in Claude Code. Add `example-skills` when you want reference patterns for MCP servers, web testing, or authoring your own `SKILL.md`.

**Are `anthropics/skills` free to use?**
Yes. Many skills in the repo, including the document skills (docx, pdf, pptx, xlsx), are open source under Apache 2.0. Anthropic notes the skills are provided for demonstration and educational purposes, so check each folder's license before reusing one commercially.

**Can I copy a folder from `anthropics/skills` as a template for my company's internal skill?**
Yes. That is one of the repository's primary purposes—clone a matching example folder, update the YAML frontmatter and instructions, and place it in your project's `.claude/skills/` directory.
