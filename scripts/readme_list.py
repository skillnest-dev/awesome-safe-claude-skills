#!/usr/bin/env python3
"""Write the curated, safety-checked skill list into README.md.

Reads the API file the site build just produced (site/dist/api/v1/skills.json) and
replaces everything between the README markers with a fresh list: per category, the
most-starred skills that passed the safety scan (low risk first, then "review first"),
are not high risk or unscanned, and had a commit in the last 180 days.

Run after `python site/build.py`. Standard library only.
"""
from __future__ import annotations

import datetime as dt
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
API = ROOT / "site" / "dist" / "api" / "v1" / "skills.json"
README = ROOT / "README.md"
CURATION = ROOT / "data" / "readme_curation.json"
START, END = "<!-- LIST:START -->", "<!-- LIST:END -->"
PER_CATEGORY = 12
MIN_STARS = 20
MAX_AGE_DAYS = 180

CATEGORIES = [  # (slug, heading); categories with fewer than 3 picks are skipped
    ("development", "Development & Coding"),
    ("meta", "Skill Authoring & Claude Code Workflow"),
    ("content-creation", "Writing & Content"),
    ("design", "UI, UX & Design"),
    ("research", "Research"),
    ("document-processing", "Documents, PDF & Office"),
    ("automation", "Automation & Agents"),
    ("integrations", "Integrations & MCP"),
    ("business", "Business & Marketing"),
    ("security", "Security"),
    ("charts", "Data & Charts"),
    ("game-dev", "Game Development"),
]
BADGE = {"low": "🟢", "review": "🟡"}
DIST = ROOT / "site" / "dist"
CHECKER = "https://skillnest.dev/tools/skill-safety-checker/?repo="


def link(s: dict) -> str:
    """The skill's page if the build made one, else the safety checker run on its repo (never a 404)."""
    if (DIST / "skills" / s["slug"] / "index.html").exists():
        return s["url"]
    return CHECKER + s["repo_url"]


def one_line(text: str, limit: int = 110) -> str:
    t = " ".join((text or "").replace("|", "/").replace('\\"', '"').split())
    t = re.sub(r"<[^>]+>", "", t)
    if len(t) <= limit:
        return t
    cut = t[:limit].rsplit(" ", 1)[0].rstrip(",;:-—")
    return cut + "…"


def stars(n: int) -> str:
    return f"{n / 1000:.1f}k".replace(".0k", "k") if n >= 1000 else str(n)


def main() -> int:
    data = json.loads(API.read_text(encoding="utf-8"))
    skills = data["skills"]
    cutoff = (dt.date.today() - dt.timedelta(days=MAX_AGE_DAYS)).isoformat()
    cur = json.loads(CURATION.read_text(encoding="utf-8")) if CURATION.exists() else {}
    excluded = {u.lower().rstrip("/") for u in cur.get("exclude", {})}
    recat = {u.lower().rstrip("/"): c for u, c in cur.get("category", {}).items()}
    by_cat: dict[str, list[dict]] = {}
    for s in skills:
        url = (s.get("repo_url") or "").lower().rstrip("/")
        if url in excluded or "mirror of" in (s.get("description") or "").lower():
            continue
        if not (s.get("trigger_description") or "").strip():  # no SKILL.md description found: an app or library, not a skill
            continue
        verdict = (s.get("safety") or {}).get("verdict")
        if verdict not in BADGE or (s.get("stars") or 0) < MIN_STARS or (s.get("last_commit") or "") < cutoff:
            continue
        desc = s.get("description") or ""
        if "original description is in" in desc or len(desc) < 25:  # no usable English summary: not list-worthy
            continue
        by_cat.setdefault(recat.get(url) or s.get("category") or "other", []).append(s)

    total, sections, toc = 0, [], []
    for slug, heading in CATEGORIES:
        items = sorted(by_cat.get(slug, []), key=lambda s: (s["safety"]["verdict"] != "low", -(s.get("stars") or 0)))
        seen, picks = set(), []
        for s in items:  # one entry per repo, so monorepos don't fill a whole section
            if s["repo_url"] in seen:
                continue
            seen.add(s["repo_url"])
            picks.append(s)
            if len(picks) == PER_CATEGORY:
                break
        if len(picks) < 3:
            continue
        picks.sort(key=lambda s: -(s.get("stars") or 0))
        anchor = re.sub(r"[^a-z0-9 -]", "", heading.lower()).replace(" ", "-")
        toc.append(f"[{heading}](#{anchor})")
        rows = [f"- {BADGE[s['safety']['verdict']]} **[{s['name']}]({link(s)})** ({stars(s.get('stars') or 0)}★) — "
                f"{one_line(s.get('description'))} · [source]({s['repo_url']})" for s in picks]
        sections.append(f"### {heading}\n\n" + "\n".join(rows))
        total += len(picks)

    block = "\n".join([
        START,
        f"_{total} skills picked from {len(skills):,} indexed. Updated {dt.date.today():%B %-d, %Y} by the weekly scan._",
        "",
        "🟢 low risk: nothing risky found by the scan · 🟡 review first: runs shell commands, adds hooks or talks to "
        "remote hosts, so read it before installing. High-risk and unscanned skills are left out. "
        "[How the scan works](https://skillnest.dev/safety/)",
        "",
        "**Jump to:** " + " · ".join(toc),
        "",
        "\n\n".join(sections),
        END,
    ])
    text = README.read_text(encoding="utf-8")
    if START in text and END in text:
        text = text[: text.index(START)] + block + text[text.index(END) + len(END):]
    else:
        raise SystemExit("README markers not found")
    README.write_text(text, encoding="utf-8")
    print(f"README list: {total} skills in {len(sections)} sections")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
