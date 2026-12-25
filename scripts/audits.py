#!/usr/bin/env python3
"""Other scanners' results and install counts for the skills SkillNest has pages for, read from skills.sh.

skills.sh's robots.txt disallows /api/, so everything comes from the public skill pages, which
robots.txt allows (checked on every run). One page read gives both the audits and the install count.

Each skills.sh skill page (https://skills.sh/OWNER/REPO/SKILL) has a "Security Audits" block with
one link per provider: /OWNER/REPO/SKILL/security/{agent-trust-hub,socket,snyk}, whose text is the
provider name followed by its verdict (Pass / Fail / Warn). For a verdict other than Pass the
provider page is read too, for its risk level ("Risk Level: CRITICAL") and audit date
("Audited by Snyk on Dec 21, 2026").

The parser is strict on purpose: a provider is stored only when its link text is exactly
"<provider name> <verdict>". Anything else is skipped and counted, so a layout change on skills.sh
shows up as "0 parsed" in the log instead of wrong data on the site. robots.txt is honoured.

Install counts: skills.sh shows them rounded ("476.8K"), so they are stored as approximate and
summed per repo into data/installs.json ("approx": true). A repo is marked "partial" when fewer of
its skills were read than it holds; a complete older count is kept rather than replaced by a smaller
partial one.

Writes data/audits.json:
  {"updated": "YYYY-MM-DD",
   "skills": {"owner/repo/skill": {"checked": date, "url": page, "installs": N, "installs_display": "476.8K",
                                   "providers": {"snyk": {"name", "verdict", "url", "risk", "date"}}}}}

Usage: python scripts/audits.py [--limit N]
"""
from __future__ import annotations

import html
import json
import re
import sys
import time
import urllib.error
import urllib.request
import urllib.robotparser
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
OUT = ROOT / "data" / "audits.json"
BASE = "https://skills.sh"
UA = "skillnest.dev audit sync (+https://skillnest.dev)"
PROVIDERS = {"agent-trust-hub": "Gen Agent Trust Hub", "socket": "Socket", "snyk": "Snyk"}
VERDICT_RX = re.compile(r"(Pass|Fail|Warn|Warning)")
TIME_BUDGET = 12 * 60
MAX_PAGES = 500
ID_RX = re.compile(r"[a-z0-9][a-z0-9._-]{0,63}")


def get(url: str) -> str | None:
    for i in range(3):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=20) as r:
                return r.read().decode("utf-8", "replace")
        except urllib.error.HTTPError as e:
            if e.code in (429, 500, 502, 503) and i < 2:
                time.sleep(min(int(e.headers.get("Retry-After") or 5), 20))
                continue
            return None
        except Exception:  # noqa: BLE001
            time.sleep(2)
    return None


def text_of(fragment: str) -> str:
    t = re.sub(r"<[^>]+>", " ", fragment)
    return re.sub(r"\s+", " ", html.unescape(t)).strip()


def parse_page(page: str, path: str) -> dict:
    """Provider verdicts from a skill page. path = 'owner/repo/skill' as it appears in the links."""
    out = {}
    for slug, name in PROVIDERS.items():
        rx = re.compile(r'<a\b[^>]*href="(?:https://(?:www\.)?skills\.sh)?/' + re.escape(path)
                        + r"/security/" + slug + r'"[^>]*>(.*?)</a>', re.I | re.S)
        m = rx.search(page)
        if not m:
            continue
        txt = text_of(m.group(1))
        vm = re.fullmatch(re.escape(name) + r"\s*" + VERDICT_RX.pattern, txt, re.I)
        if not vm:
            continue
        v = vm.group(1).capitalize()
        out[slug] = {"name": name, "verdict": "Warn" if v == "Warning" else v,
                     "url": f"{BASE}/{path}/security/{slug}"}
    return out


_MULT = {"": 1, "K": 1_000, "M": 1_000_000, "B": 1_000_000_000}


def parse_installs(page: str) -> tuple[int, str] | None:
    """The skill's install count as shown ("Installs 476.8K"). Only used when the page shows exactly one value."""
    t = text_of(re.sub(r"<script\b.*?</script>|<style\b.*?</style>", " ", page, flags=re.S | re.I))
    vals = {(m.group(1), (m.group(2) or "").upper())
            for m in re.finditer(r"\bInstalls\s*:?\s*(\d{1,3}(?:,\d{3})+|\d+(?:\.\d+)?)\s*([KMB])?(?![\w.])", t)}
    if len(vals) != 1:
        return None
    num, suf = vals.pop()
    return int(round(float(num.replace(",", "")) * _MULT[suf])), f"{num}{suf}"


def parse_provider(page: str) -> dict:
    t = text_of(page)
    r = {}
    m = re.search(r"Risk Level:?\s*(CRITICAL|HIGH|MEDIUM|LOW)\b", t)
    if m:
        r["risk"] = m.group(1)
    m = re.search(r"Audited by [A-Za-z ]{2,40}? on ([A-Z][a-z]{2} \d{1,2}, \d{4})", t)
    if m:
        r["date"] = m.group(1)
    return r


def targets() -> list[str]:
    """owner/repo/skill for every built skill page and every sub-skill page."""
    from subskills import built_pages, repo_key  # same page set the sub-skill script uses
    skills = json.loads((ROOT / "data" / "skills.json").read_text(encoding="utf-8"))
    meta = json.loads((ROOT / "data" / "skill_meta.json").read_text(encoding="utf-8"))
    pages = built_pages(skills)
    out: list[str] = []
    sub_p = ROOT / "data" / "subskills.json"
    for col in (json.loads(sub_p.read_text(encoding="utf-8")).get("collections") or {}).values() if sub_p.exists() else []:
        out += [f"{col['repo'].lower()}/{x['id']}" for x in col.get("skills") or []]
    for s in skills:
        if s["slug"] not in pages:
            continue
        r = repo_key(s.get("repo_url"))
        sid = (((meta.get(s["slug"]) or {}).get("skill_md") or {}).get("name") or "").strip().lower()
        if r and ID_RX.fullmatch(sid or ""):
            out.append(f"{r}/{sid}")
    seen, uniq = set(), []
    for t in out:
        if t not in seen:
            seen.add(t)
            uniq.append(t)
    return uniq


def main() -> int:
    limit = int(sys.argv[sys.argv.index("--limit") + 1]) if "--limit" in sys.argv else MAX_PAGES
    rp = urllib.robotparser.RobotFileParser()
    rp.set_url(f"{BASE}/robots.txt")
    robots = get(f"{BASE}/robots.txt")
    if robots is None:
        print("[audits] robots.txt not reachable, skipping (keeping last data)")
        return 0
    rp.parse(robots.splitlines())
    prev = json.loads(OUT.read_text(encoding="utf-8")) if OUT.exists() else {"skills": {}}
    data = dict(prev.get("skills") or {})
    t0, fetched, parsed, missing, blocked, got_installs = time.time(), 0, 0, 0, 0, 0
    today = date.today().isoformat()
    for path in targets()[:limit]:
        if time.time() - t0 > TIME_BUDGET:
            break
        url = f"{BASE}/{path}"
        if not rp.can_fetch(UA, url):
            blocked += 1
            continue
        page = get(url)
        time.sleep(0.4)
        if page is None:
            missing += 1  # not on skills.sh (404) or unreachable: keep any earlier result
            continue
        fetched += 1
        prov = parse_page(page, path)
        ins = parse_installs(page)
        if ins:
            got_installs += 1
        if not prov and not ins:
            continue
        if prov:
            parsed += 1
        for slug, p in prov.items():
            if p["verdict"] != "Pass" and rp.can_fetch(UA, p["url"]):
                pp = get(p["url"])
                time.sleep(0.4)
                if pp:
                    p.update(parse_provider(pp))
        entry = {"checked": today, "url": url, "providers": prov or (data.get(path) or {}).get("providers") or {}}
        if ins:
            entry["installs"], entry["installs_display"] = ins
        data[path] = entry
    print(f"[audits] pages fetched {fetched}, with parsed audits {parsed}, with install count {got_installs}, "
          f"not found {missing}, robots-blocked {blocked}")
    if fetched and not parsed:
        print("[audits] WARNING: no audit block parsed on any page; skills.sh layout may have changed")
    if fetched and not got_installs:
        print("[audits] WARNING: no install count parsed on any page; skills.sh layout may have changed")
    OUT.write_text(json.dumps({"updated": today, "skills": data}, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    update_installs(data, today)
    return 0


def update_installs(data: dict, today: str) -> None:
    """Sum this run's per-skill counts into data/installs.json repos (approximate, from rounded page values)."""
    p = ROOT / "data" / "installs.json"
    try:
        inst = json.loads(p.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        inst = {"repos": {}, "trending": []}
    meta = json.loads((ROOT / "data" / "skill_meta.json").read_text(encoding="utf-8"))
    skills = json.loads((ROOT / "data" / "skills.json").read_text(encoding="utf-8"))
    from subskills import repo_key
    held: dict[str, int] = {}
    for s in skills:  # how many skills each repo holds, to tell a complete count from a partial one
        r = repo_key(s.get("repo_url"))
        if r and "/tree/" not in (s.get("repo_url") or ""):
            held[r] = max(held.get(r, 0), int((meta.get(s["slug"]) or {}).get("skill_count") or 1))
    sums: dict[str, list[int]] = {}
    for path, e in data.items():
        if e.get("checked") == today and e.get("installs") is not None:
            r = path.rsplit("/", 1)[0]
            sums.setdefault(r, [0, 0])
            sums[r][0] += int(e["installs"])
            sums[r][1] += 1
    repos = inst.setdefault("repos", {})
    changed = 0
    for r, (n, k) in sums.items():
        partial = k < held.get(r, 1)
        old = repos.get(r) or {}
        if partial and old and not old.get("partial") and int(old.get("installs") or 0) > n:
            continue  # keep the older complete count rather than a smaller partial one
        repos[r] = {"installs": n, "skills": k, "approx": True, "partial": partial, "checked": today}
        changed += 1
    p.write_text(json.dumps(inst, indent=1, ensure_ascii=False), encoding="utf-8")
    print(f"[audits] install counts updated for {changed} repos (approximate, from skills.sh pages)")


if __name__ == "__main__":
    raise SystemExit(main())
