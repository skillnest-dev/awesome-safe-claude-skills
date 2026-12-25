#!/usr/bin/env python3
"""Daily: refresh the last-push date of the most-starred repos, so the safety scan re-checks a skill the
day its repo changes instead of waiting for the twice-weekly scrape (a clean skill can turn bad after an
update; ClawHub re-scans active skills daily for the same reason).

Only data/skill_meta.json "pushed_at" (and "archived") change. scripts/scan_safety.py then rescans every
skill whose pushed_at differs from the one it last scanned.

Usage: GH_TOKEN=... python scripts/refresh_pushed.py [--max 800]
"""
from __future__ import annotations

import argparse
import json
import os
import re
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILLS = ROOT / "data" / "skills.json"
META = ROOT / "data" / "skill_meta.json"


def repo_of(url: str) -> str | None:
    m = re.search(r"github\.com/([^/#?]+)/([^/#?]+)", url or "")
    return f"{m.group(1)}/{m.group(2)}".removesuffix(".git") if m else None


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--max", type=int, default=800, help="repos to check (most-starred first)")
    a = ap.parse_args()
    skills = json.loads(SKILLS.read_text(encoding="utf-8"))
    meta = json.loads(META.read_text(encoding="utf-8")) if META.exists() else {}
    by_repo: dict[str, list[str]] = {}
    stars: dict[str, int] = {}
    for s in skills:
        r = repo_of(s.get("repo_url"))
        if not r:
            continue
        by_repo.setdefault(r, []).append(s["slug"])
        stars[r] = max(stars.get(r, 0), int(s.get("stars") or 0))
    repos = sorted(by_repo, key=lambda r: -stars[r])[: a.max]
    tok = os.environ.get("GH_TOKEN", "").strip()
    hdr = {"User-Agent": "skillnest.dev daily rescan", "Accept": "application/vnd.github+json"}
    if tok:
        hdr["Authorization"] = f"Bearer {tok}"
    changed = checked = 0
    for r in repos:
        try:
            with urllib.request.urlopen(urllib.request.Request(f"https://api.github.com/repos/{r}", headers=hdr), timeout=15) as resp:
                info = json.loads(resp.read())
        except urllib.error.HTTPError as e:
            if e.code in (403, 429):
                print(f"[refresh] rate limited after {checked} repos, stopping")
                break
            continue
        except Exception:
            continue
        checked += 1
        pushed = (info.get("pushed_at") or "")[:10]
        if not pushed:
            continue
        for slug in by_repo[r]:
            m = meta.setdefault(slug, {})
            if m.get("pushed_at") != pushed or bool(m.get("archived")) != bool(info.get("archived")):
                m["pushed_at"] = pushed
                m["archived"] = bool(info.get("archived"))
                changed += 1
    META.write_text(json.dumps(meta, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"[refresh] checked {checked} repos, {changed} skills have a newer push")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
