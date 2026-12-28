---
url: https://skillnest.dev/skills/docx/
title: "Anthropic docx Skill: Make and Edit Word Documents in Claude Code"
description: "How Anthropic's official docx skill creates, edits and reads Word files with docx-js, XML edits and pandoc, plus the formatting gotchas it teaches Claude. Install."
h1: "Anthropic's docx Skill: Word Documents with Claude"
repo: "anthropics/skills"
---

# Anthropic's docx Skill: Word Documents with Claude

## What it does
The docx skill is one of Anthropic's official agent skills in the anthropics/skills repository. It tells Claude how to create, read and edit Word documents (.docx) and Word templates (.dotx): reports, memos, letters and templates with tables of contents, headings, page numbers, images, tracked changes and comments. It is not meant for PDFs, spreadsheets or Google Docs.

## How it works
A .docx file is a ZIP of XML files, so the skill picks a method by task:
* **Create:** write a script with the `docx` npm package (docx-js).
* **Edit an existing file:** unpack it, change `word/document.xml`, zip it again, because docx-js cannot open existing files.
* **Read:** convert with `pandoc -t markdown file.docx`.

## Gotchas it teaches Claude
* Page size defaults to A4; US Letter has to be set explicitly.
* For landscape, pass portrait sizes plus the landscape orientation.
* Tables need widths on the table and on every cell, in DXA units, or they break in Google Docs.
* Use clear shading, not solid (which renders black), and real numbering for bullet lists instead of typed bullet characters.
* Images need their type, and page breaks must sit inside a paragraph.

## Install
In Claude Code, add Anthropic's skills marketplace and install the document skills:
```bash
/plugin marketplace add anthropics/skills
/plugin install document-skills@anthropic-agent-skills
```
The document-skills plugin includes docx along with the pdf, pptx and xlsx skills. Once installed, just mention it, for example "use the docx skill to turn these notes into a memo".

## Related
For PowerPoint and Excel, the same repository has pptx and xlsx skills; see the [anthropics/skills overview](/skills/anthropics-skills/) and [how to make Word documents with Claude Code](/how-to/claude-code-word-docx/).

Commands follow the project's README; check it for updates before you run them.
