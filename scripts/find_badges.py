#!/usr/bin/env python3
"""Find listed skills whose README shows a SkillNest badge or link.

Skills that show the badge always get an indexable page on SkillNest and are listed on /badge/.
Reads each repo's README from raw.githubusercontent.com (no API quota). Writes
data/badge-holders.json: {slug: {"repo": "owner/repo", "since": "YYYY-MM-DD", "seen": "YYYY-MM-DD"}}.
A skill that removes the badge drops out on the next run.

Usage: python scripts/find_badges.py [--limit N]
"""
from __future__ import annotations

import argparse
import json
import re
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import date
from pathlib import Path

PROJECT = Path(__file__).resolve().parent.parent
SKILLS = PROJECT / "data" / "skills.json"
OUT = PROJECT / "data" / "badge-holders.json"
MARK = re.compile(r"skillnest\.dev/(badge|skills/|tools/skill-safety-checker)", re.I)
NAMES = ("README.md", "readme.md", "Readme.md", "README.MD", "README")


def repo_of(url: str) -> str:
    m = re.match(r"https://github\.com/([^/]+/[^/#?]+)", url or "")
    return m.group(1).removesuffix(".git") if m else ""


def readme(repo: str) -> str:
    for name in NAMES:
        req = urllib.request.Request(f"https://raw.githubusercontent.com/{repo}/HEAD/{name}",
                                     headers={"User-Agent": "skillnest-badges/1.0"})
        try:
            with urllib.request.urlopen(req, timeout=20) as r:
                return r.read(400_000).decode("utf-8", "replace")
        except urllib.error.HTTPError as e:
            if e.code != 404:
                return ""
        except Exception:  # noqa: BLE001
            return ""
    return ""


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--limit", type=int, default=0)
    a = ap.parse_args()
    raw = json.loads(SKILLS.read_text(encoding="utf-8"))
    skills = raw if isinstance(raw, list) else raw.get("skills", [])
    by_repo: dict[str, list[str]] = {}
    for s in skills:
        r = repo_of(s.get("repo_url", ""))
        if r and not r.lower().startswith(("skillnest-dev/", "daillyteen3056-rgb/")):  # skip our own repos
            by_repo.setdefault(r, []).append(s["slug"])
    repos = sorted(by_repo)[: a.limit or None]
    print(f"[badges] checking {len(repos)} READMEs")
    with ThreadPoolExecutor(16) as ex:
        texts = dict(zip(repos, ex.map(readme, repos)))
    prev = json.loads(OUT.read_text(encoding="utf-8")) if OUT.exists() else {}
    today = date.today().isoformat()
    out = {}
    for repo, text in texts.items():
        if text and MARK.search(text):
            for slug in by_repo[repo]:
                out[slug] = {"repo": repo, "since": (prev.get(slug) or {}).get("since", today), "seen": today}
    if a.limit:  # partial run: keep earlier holders we did not check this time
        for slug, v in prev.items():
            if v.get("repo") not in texts:
                out.setdefault(slug, v)
    OUT.write_text(json.dumps(dict(sorted(out.items())), ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"[badges] {len(out)} skills from {len({v['repo'] for v in out.values()})} repos show a SkillNest badge or link")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
