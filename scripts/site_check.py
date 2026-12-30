#!/usr/bin/env python3
"""Daily health check of the live site and the README.

Checks:
  1. Every URL in the live sitemap answers 200.
  2. Every internal link on the key pages (home, tools, report) answers 200.
  3. Every skillnest.dev link in README.md answers 200.
  4. Each tool page still contains the text that proves it rendered.
  5. Every accepted author submission (data/submitted.json) has a live page and badge.
  6. LLM prices were checked against the official pages in the last 30 days.

Prints a Markdown report. Exits 1 if anything failed, so the workflow can open an issue.
Standard library only.
"""
from __future__ import annotations

import concurrent.futures as cf
import datetime as dt
import json
import re
import sys
import urllib.error
import urllib.request
from pathlib import Path

SITE = "https://skillnest.dev"
ROOT = Path(__file__).resolve().parent.parent
UA = {"User-Agent": "SkillNest-site-check/1.0 (+https://github.com/skillnest-dev/awesome-safe-claude-skills)"}
KEY_PAGES = {  # page: text that must be on it
    "/": "Every Claude Code skill",
    "/tools/markdown-viewer/": "Markdown viewer",
    "/tools/llm-cost-calculator/": "LLM API cost calculator",
    "/tools/skill-safety-checker/": "Safety Checker",
    "/tools/skill-md-validator/": "SKILL.md",
    "/state-of-agent-skills-2027/": "Agent Skills",
}
PRICE_MAX_AGE_DAYS = 30


def get(url: str) -> tuple[int, str]:
    for attempt in range(2):  # one retry: a single blip should not open an issue
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30) as r:
                return r.status, r.read().decode("utf-8", "ignore")
        except urllib.error.HTTPError as e:
            if attempt or e.code < 500:
                return e.code, ""
        except Exception:
            if attempt:
                return 0, ""
    return 0, ""


def status_all(urls: set[str]) -> dict[str, int]:
    with cf.ThreadPoolExecutor(8) as ex:
        return dict(zip(urls, ex.map(lambda u: get(u)[0], urls)))


def main() -> int:
    problems: list[str] = []

    code, sm = get(SITE + "/sitemap.xml")
    if code != 200:
        problems.append(f"Sitemap answered {code}.")
    locs = set(re.findall(r"<loc>([^<]+)</loc>", sm))
    for child in [u for u in locs if u.endswith(".xml")]:
        locs.discard(child)
        locs |= set(re.findall(r"<loc>([^<]+)</loc>", get(child)[1]))

    internal: set[str] = set()
    for page, must in KEY_PAGES.items():
        c, html = get(SITE + page)
        if c != 200:
            problems.append(f"`{page}` answered {c}.")
            continue
        if must.lower() not in html.lower():
            problems.append(f"`{page}` loaded but is missing “{must}”, so it may be broken.")
        # Links built inside <script> code (e.g. the search page's "Best picks") are not real links.
        page = re.sub(r"<script\b[^>]*>.*?</script>", "", html, flags=re.S | re.I)
        internal |= {SITE + h for h in re.findall(r'href="(/[^"#?]*)"', page)}

    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    readme_links = {u.rstrip(".,") for u in re.findall(r"\((https://skillnest\.dev/[^)\s]*)\)", readme)}

    # Every accepted author submission must keep a live page and badge: the reply on their issue links to both.
    sub_path = ROOT / "data" / "submitted.json"
    submitted = set(json.loads(sub_path.read_text(encoding="utf-8")).get("skills", {})) if sub_path.exists() else set()
    sub_urls = {f"{SITE}/skills/{sl}/" for sl in submitted} | {f"{SITE}/badge/{sl}.svg" for sl in submitted}

    checked = status_all(locs | internal | readme_links | sub_urls)
    for label, group in (("Sitemap", locs), ("Internal link", internal), ("README link", readme_links),
                         ("Accepted submission URL", sub_urls)):
        bad = sorted(u for u in group if checked.get(u) != 200)
        if bad:
            problems.append(f"{label}s not answering 200 ({len(bad)} of {len(group)}):\n" +
                            "\n".join(f"  - {u} → {checked.get(u)}" for u in bad[:25]) +
                            ("\n  - …" if len(bad) > 25 else ""))

    prices = ROOT / "data" / "llm_prices.json"
    if prices.exists():
        age = (dt.date.today() - dt.date.fromisoformat(json.loads(prices.read_text())["checked"])).days
        if age > PRICE_MAX_AGE_DAYS:
            problems.append(f"LLM prices were last checked {age} days ago. Compare `data/llm_prices.json` with the "
                            "official pricing pages and update `checked`.")

    total = len(locs | internal | readme_links | sub_urls)
    if problems:
        print(f"Checked {total} URLs on {dt.date.today()}. Found {len(problems)} problem(s):\n")
        print("\n".join(f"- {p}" for p in problems))
        return 1
    print(f"All good: {total} URLs checked on {dt.date.today()}.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
