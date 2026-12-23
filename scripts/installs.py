"""Install counts from skills.sh, plus this week's trending skills.

Writes data/installs.json:
  {"updated": "YYYY-MM-DD",
   "repos": {"owner/repo": {"installs": N, "skills": k}},        # all-time, summed per repo
   "trending": [{"source": "owner/repo", "skill": id, "weekly": N}]}  # skills.sh /trending, this week

Trending repos that SkillNest does not list yet are added to data/skills.json as new skills
(name, description, stars from the GitHub API), so a skill that starts trending gets a page within
a week instead of after competitors have it.

Usage: GH_TOKEN=... python scripts/installs.py [--limit N]
"""
from __future__ import annotations

import json
import os
import re
import sys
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
MAX_LOOKUPS = 600
TIME_BUDGET = 15 * 60  # seconds for the install-count lookups


def get(url: str, headers: dict | None = None, tries: int = 3) -> bytes | None:
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers={**UA, **(headers or {})})
            with urllib.request.urlopen(req, timeout=15) as r:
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
            out.append({"source": src.lower(), "skill": sid, "weekly": int(n)})
    return out


def search_installs(repo: str) -> tuple[int, int] | None:
    name = repo.split("/")[1]
    q = urllib.parse.quote(name[:60])
    raw = get(f"https://skills.sh/api/search?q={q}&limit=200")
    if raw is None:
        return None
    try:
        hits = json.loads(raw).get("skills") or []
    except ValueError:
        return None
    mine = [h for h in hits if (h.get("source") or "").lower() == repo]
    return (sum(int(h.get("installs") or 0) for h in mine), len(mine)) if mine else (0, 0)


def gh_repo(repo: str) -> dict | None:
    tok = os.environ.get("GH_TOKEN", "").strip()
    raw = get(f"https://api.github.com/repos/{repo}", {"Authorization": f"Bearer {tok}"} if tok else None)
    return json.loads(raw) if raw else None


def main() -> int:
    limit = int(sys.argv[sys.argv.index("--limit") + 1]) if "--limit" in sys.argv else 0
    skills = json.loads(SKILLS.read_text(encoding="utf-8"))
    prev = json.loads(OUT.read_text(encoding="utf-8")) if OUT.exists() else {"repos": {}}
    # Look up the repos that matter first: skills with a page on the site, then repos never looked
    # up, then the rest by staleness. At most MAX_LOOKUPS per run, inside a time budget.
    keep_cfg = json.loads((ROOT / "data" / "index-keep.json").read_text(encoding="utf-8"))
    keep = set(keep_cfg.get("gsc", [])) | set(keep_cfg.get("top", [])) | set(keep_cfg.get("own", []))
    by_repo = {}
    for s in skills:
        r = repo_of(s.get("repo_url"))
        if r:
            by_repo[r] = by_repo.get(r, False) or s["slug"] in keep
    old = prev.get("repos") or {}
    trend = trending()  # fetched first so this week's trending repos are looked up first
    hot = {t["source"] for t in trend}
    repos = sorted(by_repo, key=lambda r: (r not in hot, not by_repo[r], r in old, r))
    repos = repos[: (limit or MAX_LOOKUPS)]

    counts = dict(prev.get("repos") or {})
    ok = 0
    from concurrent.futures import ThreadPoolExecutor
    t0 = time.time()

    def lookup(repo):
        if time.time() - t0 > TIME_BUDGET:
            return None
        return search_installs(repo)

    with ThreadPoolExecutor(max_workers=4) as ex:
        for i, (repo, res) in enumerate(zip(repos, ex.map(lookup, repos))):
            if res is not None:
                counts[repo] = {"installs": res[0], "skills": res[1]}
                ok += 1
            if i and i % 200 == 0:
                print(f"[installs] {i}/{len(repos)} ({int(time.time() - t0)}s)")
    print(f"[installs] {ok}/{len(repos)} repos looked up")

    print(f"[trending] {len(trend)} skills this week")

    # Add trending repos SkillNest does not list yet
    have_repos = {repo_of(s.get("repo_url")) for s in skills}
    have_slugs = {s["slug"] for s in skills}
    weekly_by_repo: dict[str, int] = {}
    for t in trend:
        weekly_by_repo[t["source"]] = weekly_by_repo.get(t["source"], 0) + t["weekly"]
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
        if repo not in counts:
            res = search_installs(repo)
            if res:
                counts[repo] = {"installs": res[0], "skills": res[1]}
    print(f"[trending] added {added} new skills")

    SKILLS.write_text(json.dumps(skills, indent=2, ensure_ascii=False), encoding="utf-8")
    OUT.write_text(json.dumps({"updated": date.today().isoformat(), "repos": counts, "trending": trend},
                              indent=1, ensure_ascii=False), encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
