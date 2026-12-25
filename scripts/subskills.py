#!/usr/bin/env python3
"""Skills inside the biggest collections, one entry per SKILL.md, each with its own scan.

A collection page (superpowers, caveman, ecc...) used to describe only the repository and the
one skill its scan was scoped to. People search for the skills inside it by name
("superpowers brainstorming skill") and competitors have one page per sub-skill, so this
script lists every SKILL.md in the top collections and scans each folder with the same rules
as scripts/scan_safety.py (plus the repo-level hooks/MCP/plugin config that installing the
collection also brings in).

Writes data/subskills.json:
  {"updated": "YYYY-MM-DD",
   "collections": {slug: {"repo": "owner/repo", "commit": sha, "total": N, "truncated": bool,
                          "plugin": {verdict, hooks, mcp, findings}  (repo-level hooks/MCP/plugin config),
                          "skills": [{"id", "path", "name", "description", "outline", "excerpt",
                                      "words", "scan": {verdict, has_code, hooks, mcp, hosts,
                                                        findings, files_scanned}}]}}}

Only collections whose page is built are picked (Search Console pages, indexed URLs, hand-written
guides, our own skills), ranked by skills.sh installs, then stars.

Usage: python scripts/subskills.py [--top 10] [--only slug1,slug2]
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "site"))

import scan_safety as S  # noqa: E402
from enrich import parse_skill_md  # noqa: E402

OUT = ROOT / "data" / "subskills.json"
MAX_SKILLS = 40          # sub-skills kept per collection
ID_RX = re.compile(r"[a-z0-9][a-z0-9._-]{0,63}")
# translations, docs copies, examples and templates are not separate skills
SKIP_RX = re.compile(r"/(docs?|i18n|locales?|translations?|examples?|templates?|fixtures|archive|deprecated)/"
                     r"|/[a-z]{2}(-[A-Za-z]{2,4})?/(skills|\.claude)/", re.I)
MIN_SKILLS = 3


def repo_key(url: str) -> str:
    m = re.match(r"https://github\.com/([^/]+/[^/#?]+)", url or "")
    return m.group(1).removesuffix(".git").lower() if m else ""


def built_pages(skills: list[dict]) -> set[str]:
    keep = json.loads((ROOT / "data" / "index-keep.json").read_text(encoding="utf-8"))
    known = json.loads((ROOT / "data" / "known-urls.json").read_text(encoding="utf-8"))["indexed"]
    pages = set(keep.get("gsc_90d", [])) | set(keep.get("own", []))
    pages |= {u.split("/")[2] for u in known if u.startswith("/skills/") and u.count("/") >= 3}
    try:
        import guides
        pages |= {k.split("/")[1] for k in guides.load() if k.startswith("skills/")}
    except Exception as e:  # noqa: BLE001
        print(f"[subskills] guides not loaded: {e}")
    return pages & {s["slug"] for s in skills}


def pick(skills, meta, safety, installs, top: int, only: set[str]) -> list[dict]:
    pages = built_pages(skills)
    rows = []
    for s in skills:
        if only and s["slug"] not in only:
            continue
        if not only and s["slug"] not in pages:
            continue
        r = repo_key(s.get("repo_url"))
        if not r or "/tree/" in (s.get("repo_url") or ""):  # a folder inside a repo is not a collection page
            continue
        if int((meta.get(s["slug"]) or {}).get("skill_count") or 0) < 3:
            continue
        if (safety.get(s["slug"]) or {}).get("verdict") == "high":
            continue
        rows.append(((installs.get(r) or {}).get("installs", 0), s.get("stars") or 0, s))
    rows.sort(key=lambda x: (-x[0], -x[1]))
    return [x[2] for x in rows[: (len(rows) if only else top)]]


def textlike(rel: str) -> bool:
    parts = rel.split("/")
    if any(p in S.SKIP_DIRS for p in parts[:-1]) or len(parts) > 9:
        return False
    if rel in S.SPECIAL or parts[-1] == "SKILL.md":
        return True
    return S.in_scope(rel, parts[0]) if len(parts) > 1 else S.in_scope(rel, "")


def collection(s: dict) -> dict | None:
    sp = S.split_repo(s.get("repo_url", ""))
    if not sp:
        return None
    owner, repo, _ = sp
    old_max = S.MAX_FILES
    S.MAX_FILES = 3000
    try:
        sha, files, truncated = S.read_repo(owner, repo, textlike)
    except Exception as e:  # noqa: BLE001
        print(f"[subskills] {s['slug']}: download failed ({type(e).__name__})")
        return None
    finally:
        S.MAX_FILES = old_max
    dirs = {rel.rsplit("/", 1)[0] for rel in files if rel.endswith("/SKILL.md")
            and not S.is_test(rel) and not SKIP_RX.search("/" + rel)}
    # shallowest copy first, so skills/x wins over a translated docs/ja-JP/skills/x
    dirs = sorted(dirs, key=lambda d: (d.count("/"), d))
    # nested SKILL.md under another skill's folder belongs to that skill (examples, references)
    dirs = [d for d in dirs if not any(d != o and d.startswith(o + "/") for o in dirs)]
    repo_wide = {rel: t for rel, t in files.items() if rel in S.SPECIAL}
    out = []
    seen = set()
    for d in dirs:
        info = parse_skill_md(files.get(f"{d}/SKILL.md", ""))
        sid = (info.get("name") or d.rsplit("/", 1)[-1]).strip().lower()
        if not ID_RX.fullmatch(sid) or sid in seen:
            sid = d.rsplit("/", 1)[-1].lower()
        if not ID_RX.fullmatch(sid) or sid in seen:
            continue
        seen.add(sid)
        own = {rel: t for rel, t in files.items()
               if rel.startswith(d + "/") and (S.in_scope(rel, d) or rel == f"{d}/SKILL.md")}
        r = S.scan_files(own)  # the skill's own folder; plugin-level files are scanned once below
        body = re.sub(r"^---\n.*?\n---\n?", "", files.get(f"{d}/SKILL.md", ""), flags=re.S)
        out.append({
            "id": sid, "path": d, "name": (info.get("name") or sid)[:80],
            "description": info.get("description") or "", "outline": info.get("outline") or [],
            "excerpt": info.get("excerpt") or "", "words": len(body.split()),
            "scan": {k: r.get(k) for k in ("verdict", "has_code", "hooks", "mcp", "hosts", "findings")}
                    | {"files_scanned": len(own)},
        })
    if len(out) < MIN_SKILLS:
        return None
    out.sort(key=lambda x: x["id"])
    plugin = S.scan_files(repo_wide) if repo_wide else {}
    return {"repo": f"{owner}/{repo}", "commit": sha, "total": len(out), "truncated": truncated,
            "plugin": {k: plugin.get(k) for k in ("verdict", "hooks", "mcp", "findings")} if plugin else {},
            "skills": out[:MAX_SKILLS]}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--top", type=int, default=10)
    ap.add_argument("--only", default="")
    a = ap.parse_args()
    load = lambda p: json.loads((ROOT / "data" / p).read_text(encoding="utf-8"))  # noqa: E731
    skills, meta, safety = load("skills.json"), load("skill_meta.json"), load("safety.json")
    installs = (load("installs.json") or {}).get("repos") or {}
    only = {x.strip() for x in a.only.split(",") if x.strip()}
    prev = json.loads(OUT.read_text(encoding="utf-8")) if OUT.exists() else {"collections": {}}
    cols = {} if not only else dict(prev.get("collections") or {})
    for s in pick(skills, meta, safety, installs, a.top, only):
        c = collection(s)
        if c is None:
            if (prev.get("collections") or {}).get(s["slug"], {}).get("total", 0) >= MIN_SKILLS:
                cols[s["slug"]] = prev["collections"][s["slug"]]  # keep last good data
            continue
        cols[s["slug"]] = c
        v = {}
        for x in c["skills"]:
            v[x["scan"]["verdict"]] = v.get(x["scan"]["verdict"], 0) + 1
        print(f"[subskills] {s['slug']}: {c['total']} skills {v}")
    OUT.write_text(json.dumps({"updated": date.today().isoformat(), "collections": cols},
                              indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"[subskills] wrote {len(cols)} collections")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
