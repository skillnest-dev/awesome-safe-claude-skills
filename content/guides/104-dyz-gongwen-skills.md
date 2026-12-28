---
url: https://skillnest.dev/skills/dyz-gongwen-skills/
title: "dyz-gongwen-skills: 26 Chinese Official Document Writing Skills"
description: "26 AI skills for Chinese official documents (gongwen): drafting, revising and formatting to GB/T 9704, facts only from your material. Install, use and license."
h1: "dyz-gongwen-skills: AI Skills for Chinese Official Documents"
repo: "duyunzhoudyz/dyz-gongwen-skills"
---

# dyz-gongwen-skills: AI Skills for Chinese Official Documents

## What it is
dyz-gongwen-skills (duyunzhoudyz) is a set of 26 AI skills (17 core skills, 5 industry packs and 4 special packs) for writing gongwen, the official documents produced by Chinese government offices, schools, companies and public institutions: notices, reports, annual summaries, speeches and similar. The README is in Chinese with an English version.

## How it differs from asking AI directly
* **Facts only from your material.** It uses what you provide and marks gaps instead of inventing numbers. The README's example turns "we did 612 PCI procedures in Jan to Nov, 538 last year" into "612 procedures, up 13.8% (74 more) year on year", and marks a missing figure as "to be supplied" with who to ask.
* **Formatting to the GB/T 9704 national standard** for official documents.
* **13 types of automatic checks** before a draft is final.
* **Stops on classified content:** it warns before handling anything that looks secret.
* For personal statements and self-reviews it only produces an outline when you give no real examples, instead of writing your experience for you.

## Install
It works in 7 agent tools including Claude Code, Codex and Cursor:
```bash
git clone https://github.com/duyunzhoudyz/dyz-gongwen-skills.git
```
Or in Claude Code: `/plugin marketplace add duyunzhoudyz/dyz-gongwen-skills`. There is also a prompt version to paste into web chat models, and an offline package for internal government networks.

## Important notes
* The author warns: never put classified information into any online AI tool. Use a model deployed on your organization's internal network; the prompt and offline versions work there.
* Remove personal data (patients, students) from source material before sending it.
* License: free for personal and non-commercial use; commercial use needs permission, and redistribution must keep the author credit.
