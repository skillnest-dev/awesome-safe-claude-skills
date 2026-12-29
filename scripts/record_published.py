#!/usr/bin/env python3
"""Remember every skill page the site has published, so a page that stops being built gets a 301
instead of a 404 (site/build.py reads data/published-pages.json).

Thin skill pages exist only while their repo is in data/badge-outreach.json (the invite links to
/skills/SLUG/#safety). When a proposal expires and leaves that file, the page would vanish and
Cloudflare edges would serve a mix of 404s and stale 200s for days (seen Dec 27-29 2026).
Run daily (daily-rescan workflow); it only ever adds slugs.
"""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "data" / "published-pages.json"


def repo_key(url: str) -> str:
    m = re.match(r"https://github\.com/([^/]+/[^/#?]+)", url or "")
    return m.group(1).removesuffix(".git").lower() if m else ""


def main() -> int:
    skills = json.loads((ROOT / "data" / "skills.json").read_text())
    skills = skills if isinstance(skills, list) else skills.get("skills", [])
    outreach = json.loads((ROOT / "data" / "badge-outreach.json").read_text())
    repos = {r.lower() for sec in ("contacted", "proposed", "skipped") for r in (outreach.get(sec) or {})}
    holders = json.loads((ROOT / "data" / "badge-holders.json").read_text()) if (ROOT / "data" / "badge-holders.json").exists() else {}
    now = {s["slug"] for s in skills if repo_key(s.get("repo_url", "")) in repos} | set(holders)
    old = json.loads(OUT.read_text()) if OUT.exists() else {"_note": "", "slugs": []}
    merged = sorted(set(old.get("slugs", [])) | now)
    old["_note"] = ("Skill pages the site has published (badge-outreach pages included). site/build.py 301s any "
                    "of these that is no longer built to its GitHub repo. Only ever grows; see scripts/record_published.py.")
    old["slugs"] = merged
    OUT.write_text(json.dumps(old, ensure_ascii=False, indent=1) + "\n")
    print(f"[published] {len(merged)} slugs ({len(now)} published by the outreach list now)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
