"""Install counts from skills.sh, and weekly installs worked out from week-over-week growth.

Writes data/installs.json:
  {"updated": "YYYY-MM-DD",
   "repos": {"owner/repo": {"installs": N, "skills": k, ...}},     # all-time, kept as is here
   "trending": [{"source": "owner/repo", "skill": id, "weekly": N}],  # growth since last week's snapshot
   "snapshot": {"date": "YYYY-MM-DD", "totals": {"owner/repo|skill": N}}}  # all-time counts at that date

All-time install counts are no longer read here: skills.sh's robots.txt disallows /api/, which this
script used to query. scripts/audits.py now reads them from the public skill pages (allowed), and
"repos" is left untouched by this script. robots.txt is checked before /trending is read.

Trending repos that SkillNest does not list yet are added to data/skills.json as new skills
(name, description, stars from the GitHub API), so a skill that starts trending gets a page within
a week instead of after competitors have it.

Usage: GH_TOKEN=... python scripts/installs.py
"""
from __future__ import annotations

import json
import os
import re
import time
import urllib.parse
import urllib.request
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILLS = ROOT / "data" / "skills.json"
OUT = ROOT / "data" / "installs.json"
UA = {"User-Agent": "skillnest.dev install-count sync (+https://skillnest.dev)"}
MAX_NEW = 40  # new trending skills added per run


LAST_URL = {"url": ""}


def get(url: str, headers: dict | None = None, tries: int = 3) -> bytes | None:
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers={**UA, **(headers or {})})
            with urllib.request.urlopen(req, timeout=15) as r:
                LAST_URL["url"] = r.geturl()
                return r.read()
        except urllib.error.HTTPError as e:
            if e.code in (429, 500, 502, 503) and i < tries - 1:
                time.sleep(min(int(e.headers.get("Retry-After") or 5), 20))
                continue
            return None
        except Exception:
            time.sleep(2)
    return None


def repo_of(url: str) -> str | None:
    m = re.search(r"github\.com/([^/#?]+)/([^/#?]+)", url or "")
    return f"{m.group(1)}/{m.group(2)}".lower().removesuffix(".git") if m else None


def trending() -> list[dict]:
    """Skills on skills.sh with their install counts as the page shows them.

    Since Dec 2026 skills.sh/trending redirects to the home page, whose leaderboard is ALL-TIME installs.
    So the counts read here are treated as all-time totals, and "weekly" is worked out in main() as the
    change since the snapshot taken about a week earlier, never taken from the page as is."""
    html = (get("https://skills.sh/trending") or b"").decode("utf-8", "replace")
    rx = re.compile(r'\\"source\\":\\"([^"\\]+)\\",\\"skillId\\":\\"([^"\\]+)\\",\\"name\\":\\"[^"\\]*\\",\\"installs\\":(\d+)')
    seen, out = set(), []
    for src, sid, n in rx.findall(html):
        # Keep GitHub sources (owner/repo) only. In Dec 2026 the skills.sh trending list was flooded
        # with malicious skills hosted on surge.sh (JFrog report), and those sources have no "/".
        if not re.fullmatch(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+", src):
            continue
        if (src, sid) not in seen:
            seen.add((src, sid))
            out.append({"source": src.lower(), "skill": sid, "total": int(n)})
    return out


def gh_repo(repo: str) -> dict | None:
    tok = os.environ.get("GH_TOKEN", "").strip()
    raw = get(f"https://api.github.com/repos/{repo}", {"Authorization": f"Bearer {tok}"} if tok else None)
    return json.loads(raw) if raw else None


def main() -> int:
    skills = json.loads(SKILLS.read_text(encoding="utf-8"))
    prev = json.loads(OUT.read_text(encoding="utf-8")) if OUT.exists() else {"repos": {}}
    # robots.txt is honoured: skip the run (keeping last data) if /trending is not allowed
    import urllib.robotparser
    rp = urllib.robotparser.RobotFileParser()
    robots = get("https://skills.sh/robots.txt")
    if robots is None:
        print("[trending] robots.txt not reachable, keeping last data")
        return 0
    rp.parse(robots.decode("utf-8", "replace").splitlines())
    if not rp.can_fetch(UA["User-Agent"], "https://skills.sh/trending"):
        print("[trending] robots.txt disallows /trending, keeping last data")
        return 0
    counts = dict(prev.get("repos") or {})  # all-time counts: filled by scripts/audits.py
    listed = trending()
    print(f"[trending] read {len(listed)} skills (all-time counts) from {LAST_URL['url'] or 'skills.sh'}")
    # Weekly installs = growth of the all-time count since the last snapshot at least 6 days old.
    today = date.today()
    snap = prev.get("snapshot") or {}
    snap_date = snap.get("date") or ""
    snap_totals = snap.get("totals") or {}
    cur_totals = {f'{x["source"]}|{x["skill"]}': x["total"] for x in listed}
    age = (today - date.fromisoformat(snap_date)).days if snap_date else -1
    if snap_totals and age >= 6:
        trend = sorted(({"source": k.split("|")[0], "skill": k.split("|")[1], "weekly": v - snap_totals[k]}
                        for k, v in cur_totals.items() if k in snap_totals and v - snap_totals[k] > 0),
                       key=lambda x: -x["weekly"])
        new_snap = {"date": today.isoformat(), "totals": cur_totals}
        print(f"[trending] {len(trend)} skills grew in the {age} days since {snap_date}")
    else:
        trend = prev.get("trending") if snap_totals else []  # keep last week's result until a week has passed
        trend = [x for x in (trend or []) if "weekly" in x and x.get("from_delta")] or []
        new_snap = snap if snap_totals else {"date": today.isoformat(), "totals": cur_totals}
        print(f"[trending] no 6-day-old snapshot yet (age {age}); weekly installs kept from last run: {len(trend)}")
    for x in trend:
        x["from_delta"] = True
    weekly_source = listed  # new-skill discovery below ranks repos by all-time installs

    # Add trending repos SkillNest does not list yet
    have_repos = {repo_of(s.get("repo_url")) for s in skills}
    have_slugs = {s["slug"] for s in skills}
    weekly_by_repo: dict[str, int] = {}
    for t in weekly_source:
        weekly_by_repo[t["source"]] = weekly_by_repo.get(t["source"], 0) + t["total"]
    added = 0
    for repo, _w in sorted(weekly_by_repo.items(), key=lambda kv: -kv[1]):
        if added >= MAX_NEW or repo in have_repos:
            continue
        info = gh_repo(repo)
        # skip forks, archived repos and brand-new repos with almost no stars (install counts can be gamed)
        if not info or info.get("archived") or info.get("fork") or (info.get("stargazers_count") or 0) < 20:
            continue
        # skills.sh can list a repo under an old owner name (shadcn/ui is now shadcn-ui/ui)
        if repo_of(info.get("html_url")) in have_repos:
            continue
        slug = re.sub(r"[^a-z0-9-]+", "-", info["name"].lower()).strip("-")
        if slug in have_slugs:
            slug = f"{info['owner']['login'].lower()}-{slug}"
        if slug in have_slugs:
            continue
        desc = (info.get("description") or "").strip()
        skills.append({
            "slug": slug, "name": info["name"], "author": info["owner"]["login"],
            "author_url": info["owner"]["html_url"], "repo_url": info["html_url"],
            "category": "other", "tags": (info.get("topics") or [])[:8] + ["claude-skill"],
            "short_description": desc[:200], "long_description": desc,
            "triggers": [], "price": "free", "stars": info.get("stargazers_count") or 0,
            "updated_at": (info.get("pushed_at") or "")[:10], "difficulty": "intermediate",
            "featured": False, "added_at": date.today().isoformat(), "source": "skills.sh-trending",
        })
        have_repos.add(repo)
        have_slugs.add(slug)
        added += 1
    print(f"[trending] added {added} new skills")

    SKILLS.write_text(json.dumps(skills, indent=2, ensure_ascii=False), encoding="utf-8")
    OUT.write_text(json.dumps({"updated": date.today().isoformat(), "repos": counts, "trending": trend,
                               "snapshot": new_snap},
                              indent=1, ensure_ascii=False), encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
