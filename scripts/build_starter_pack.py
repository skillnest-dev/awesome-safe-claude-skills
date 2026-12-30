#!/usr/bin/env python3
"""Write starter-pack/SKILLS.md from the scan data, so every listed skill shows its current verdict.

The picks below are hand-chosen: popular on skills.sh, low-risk in the SkillNest scan, useful for one clear job.
Rerun after a rescan; a pick that is no longer low risk makes this script fail instead of listing it.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

PROJECT = Path(__file__).resolve().parent.parent
PICKS = [  # (section, slug, skills.sh --skill name or "")
    ("Coding habits", "mattpocock-skills", ""),
    ("Coding habits", "waza", ""),
    ("Coding habits", "elephant-goldfish-model", ""),
    ("Coding habits", "rederive", ""),
    ("UI and frontend design", "taste-skill", ""),
    ("UI and frontend design", "dashboard-design-skill", ""),
    ("UI and frontend design", "apple-design-skill", ""),
    ("Documents, data and diagrams", "docx", "docx"),
    ("Documents, data and diagrams", "pptx", "pptx"),
    ("Documents, data and diagrams", "xlsx", "xlsx"),
    ("Documents, data and diagrams", "pdf", "pdf"),
    ("Documents, data and diagrams", "frontend-slides", ""),
    ("Documents, data and diagrams", "archify", ""),
    ("Documents, data and diagrams", "diagram-design", ""),
    ("Writing", "humanizer", ""),
    ("Writing", "avoid-ai-writing", ""),
    ("Writing", "asd-ste100-skill", ""),
    ("Product and marketing", "marketingskills", ""),
    ("Product and marketing", "pm-skills", ""),
    ("Mobile", "expo-skills", ""),
    ("Mobile", "swiftui-agent-skill", ""),
    ("Mobile", "compose-skill", ""),
    ("Notes and knowledge", "obsidian-skills", ""),
    ("Make your own skills", "skill-creator", "skill-creator"),
]
NAMES = {"mattpocock-skills": "Matt Pocock's skills", "docx": "DOCX (Anthropic)", "pptx": "PPTX (Anthropic)",
         "skill-creator": "Skill Creator (Anthropic)", "pm-skills": "PM Skills",
         "asd-ste100-skill": "ASD-STE100 Simplified Technical English", 
         "avoid-ai-writing": "Avoid AI Writing", "expo-skills": "Expo skills (official)",
         "swiftui-agent-skill": "SwiftUI Pro", "xlsx": "XLSX (Anthropic)", "pdf": "PDF (Anthropic)",
         "marketingskills": "Marketing Skills", "archify": "Archify", "frontend-slides": "Frontend Slides"}
DESC = {
    "mattpocock-skills": "Matt Pocock's personal set of engineering skills, for example grill-me (a relentless interview to sharpen a plan), tdd and diagnosing-bugs. Its git-guardrails skill asks before editing your global settings.",
    "waza": "Engineering habits as skills: think (turn a rough idea into an approved plan before coding), hunt (find the root cause before fixing a bug), check (review a diff or PR before shipping), plus write, read, learn and ui.",
    "elephant-goldfish-model": "A design-and-review method for working with agents (brainstorm, draft, review loops, drift reports), published under Google's GitHub org but not an official Google product. Its egm-bootstrap skill writes README.md files across your repo.",
    "rederive": "Quizzes you with Socratic questions so you re-derive why AI-written code is designed the way it is, and can defend it in a review or interview.",
    "taste-skill": "Gives Claude design taste for web pages: art direction, reference images and a browser check of the result instead of generic AI layouts. Needs Node.js 22 or later (the skills CLI itself needs 22.20 or later) and a local Chrome or Edge.",
    "diagram-design": "Draws clean, editorial-style diagrams (54 types) as self-contained HTML and SVG files, without Mermaid.",
    "compose-skill": "Jetpack Compose guidance for native Android apps, backed by links to the real androidx source code.",
    "dashboard-design-skill": "Guides dashboard UI work: KPI tiles, charts, date pickers, ranked lists, empty and error states, layouts, and a final screenshot check.",
    "humanizer": "Removes common signs of AI-generated writing from text.",
    "marketingskills": "A set of marketing skills: conversion optimization, copywriting, SEO, analytics and growth engineering.",
    "obsidian-skills": "Teaches Claude to work with Obsidian vaults and their formats: Markdown, Bases and JSON Canvas.",
    "archify": "Turns an idea, plan or codebase into an interactive diagram or one-page explainer, with 10 diagram types, architecture reviews and PR walkthroughs.",
    "apple-design-skill": "Reviews your app's UI against Apple's Human Interface Guidelines; works for Flutter, Tauri, Electron and React Native as well as native apps.",
    "frontend-slides": "Builds presentation slides as a web page using Claude's frontend skills. It can offer to publish a deck to a public Vercel URL; it asks first.",
    "avoid-ai-writing": "Audits and rewrites text to remove common AI writing patterns.",
    "asd-ste100-skill": "Rewrites technical text in ASD-STE100 Simplified Technical English (short sentences, approved words), useful for manuals and docs read by non-native speakers.",
    "pm-skills": "72 product-management skills, from discovery and strategy to launch and growth. Its 42 workflow commands need the plugin install described in its README.",
    "expo-skills": "Expo's official skills for React Native apps: Expo Router, dev builds, EAS Build, EAS Update, hosting and more.",
    "swiftui-agent-skill": "Paul Hudson's SwiftUI Pro skill: reviews and helps Claude write modern, idiomatic SwiftUI and avoid outdated APIs.",
    "skill-creator": "Anthropic's skill for writing, testing and improving your own Claude Code skills.",
    "docx": "Create, read and edit Word documents (.docx/.dotx). Its scripts need Python, and converting to PDF or from old .doc files needs LibreOffice.",
    "pptx": "Create and edit PowerPoint decks. Its scripts use Node.js (pptxgenjs) and Python, and previews or .ppt conversion need LibreOffice.",
    "xlsx": "Open, edit, create and clean spreadsheets (.xlsx, .csv, .tsv) with formulas and formatting. Its scripts need Python.",
    "pdf": "Read, write, merge, split, OCR and fill PDF forms. Its scripts need Python.",
}
BUNDLES = {"mattpocock-skills", "waza", "elephant-goldfish-model", "marketingskills", "pm-skills", "obsidian-skills",
           "taste-skill", "archify", "avoid-ai-writing", "expo-skills"}
# Facts the pattern scan does not capture, checked by hand in the repos (Dec 2026)
EXTRA = {
    "taste-skill": ["adds a Stop hook (in its SKILL.md) that runs its Node checker at the end of a turn, for up to 10 minutes"],
    "marketingskills": ["the ad-platform skills need your ad-account credentials"],
}
FORCE_CODE = {"asd-ste100-skill", "marketingskills"}
SECTION_NOTE = {"Writing": "Humanizer and Avoid AI Writing do the same job; install one. Humanizer is instructions only; Avoid AI Writing also ships scripts.\n\n",
                "Documents, data and diagrams": "The four document skills and Skill Creator come from Anthropic's public anthropics/skills repo (Apache 2.0), which Anthropic describes as examples for demonstration and education; they are not a supported product.\n\n",
                "Mobile": "Pick the one that matches your stack: Expo for React Native, SwiftUI for native iOS, Compose for native Android.\n\n"}
NOTE = {
    "env-read": "reads environment variables, usually API keys",
    "shell-exec": "runs shell commands from its scripts",
    "sudo": "runs some commands with sudo",
}


def main() -> int:
    raw = json.loads((PROJECT / "data" / "skills.json").read_text(encoding="utf-8"))
    skills = {s["slug"]: s for s in (raw if isinstance(raw, list) else raw["skills"])}
    safety = json.loads((PROJECT / "data" / "safety.json").read_text(encoding="utf-8"))
    out, section, bad = [], None, []
    dates = set()
    for sec, slug, sub in PICKS:
        s, r = skills.get(slug), safety.get(slug) or {}
        if not s or r.get("verdict") != "low":
            bad.append(f"{slug}: {r.get('verdict') if s else 'not in index'}")
            continue
        m = re.match(r"https://github\.com/([^/]+/[^/#?]+)", s["repo_url"])
        repo = m.group(1).removesuffix(".git")
        cmd = f"npx skills add {repo}" + (f" --skill {sub}" if sub else "")
        code = r.get("has_code") or slug in FORCE_CODE
        notes = ["ships one script that runs on your machine: `scripts/ste-lint.py`" if slug == "asd-ste100-skill"
                 else "ships scripts that run on your machine" if code else "instructions only, no scripts"]
        notes += EXTRA.get(slug, [])
        notes += [NOTE[f["rule"]] for f in r.get("findings") or [] if f.get("rule") in NOTE]
        hosts = [h for h in r.get("hosts") or [] if not re.search(
            r"\.invalid$|(^|\.)example\b|\.example$|schemas\.|openoffice\.org|spec\.whatwg|w3\.org|jsdelivr|gstatic|\.dev$|docs\.", h)][:3]
        if hosts:
            notes.append("its code mentions " + ", ".join(hosts))
        dates.add(r.get("scanned_at") or "")
        if sec != section:
            out.append(f"\n## {sec}\n\n" + SECTION_NOTE.get(sec, ""))
            section = sec
        desc = (s.get("short_description") or "").strip()
        desc = DESC.get(slug) or re.sub(r"^[^\w(]+", "", desc)
        out.append(f"### {NAMES.get(slug, s['name'])}\n{desc}\n\n- Install: `{cmd}`\n"
                   f"- Scan: low risk ({'; '.join(dict.fromkeys(notes))}).\n"
                   + ("- Bundle of many skills: when the installer asks, select only the one or two you need.\n" if slug in BUNDLES else "")
                   + f"- Details, files and scan history: https://skillnest.dev/skills/{slug}/#safety\n\n")
    if bad:
        print("Not low risk any more, update PICKS:", *bad, sep="\n  ")
        return 1
    n = len(PICKS)
    when = f"All scanned on {min(dates)}." if min(dates) == max(dates) else f"Scanned between {min(dates)} and {max(dates)}."
    head = f"""# {n} Claude Code skills rated low risk by the SkillNest scan

Picked from the {sum(1 for v in safety.values() if v.get("verdict") in ("low", "review", "high")):,} skills SkillNest.dev scans every week: popular on skills.sh, useful for one clear job,
and rated **low risk** by the scan: no dangerous patterns (hidden instructions, secret uploads, `curl | sh` and similar).
{when}

Each skill is free on its author's GitHub and is their work, under their own license. SkillNest doesn't make, host or
sell any of them, and listing one doesn't mean its author endorses SkillNest.

The notes in parentheses are not warnings. They describe what the skill can do, so you know what to look at:
"ships scripts" means it includes code Claude may run; "reads environment variables" usually means an API key;
"its code mentions X" means that web address appears in its files, not that it sends data there.

"Low risk" is an automated pattern scan, not an audit. Before installing, still run the ten-minute check in
[CHECKLIST.md](CHECKLIST.md), and open the skill's SkillNest page for its current result: skills change after this
list was made.

## How to install

- **With the skills CLI** (needs Node.js 22.20 or later): run the `npx skills add …` command shown for each skill.
  It asks which agents to install to (choose Claude Code) and whether to install for this project or globally (it
  preselects your last choice): pick Project first. Some entries are bundles of many skills; the installer lets you
  pick single ones.
- **By hand:** find the folder that contains the skill's `SKILL.md` (in a repo with several skills it is usually
  `skills/<name>/`) and copy that folder, not the whole repo, so you end up with `.claude/skills/<name>/SKILL.md`
  in your project (or `~/.claude/skills/<name>/SKILL.md` to use it everywhere).
- Start a new Claude Code session and type `/skills` to check that it loaded.
"""
    (PROJECT / "starter-pack" / "SKILLS.md").write_text(head + "".join(out), encoding="utf-8")
    print(f"[starter-pack] wrote SKILLS.md with {n} skills")
    return 0


if __name__ == "__main__":
    sys.exit(main())
