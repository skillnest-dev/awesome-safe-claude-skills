#!/usr/bin/env python3
"""Other scanners' results for the skills SkillNest has pages for, read from skills.sh.

Each skills.sh skill page (https://skills.sh/OWNER/REPO/SKILL) has a "Security Audits" block with
one link per provider: /OWNER/REPO/SKILL/security/{agent-trust-hub,socket,snyk}, whose text is the
provider name followed by its verdict (Pass / Fail / Warn). For a verdict other than Pass the
provider page is read too, for its risk level ("Risk Level: CRITICAL") and audit date
("Audited by Snyk on Dec 21, 2026").

The parser is strict on purpose: a provider is stored only when its link text is exactly
"<provider name> <verdict>". Anything else is skipped and counted, so a layout change on skills.sh
shows up as "0 parsed" in the log instead of wrong data on the site. robots.txt is honoured.

Writes data/audits.json:
  {"updated": "YYYY-MM-DD",
   "skills": {"owner/repo/skill": {"checked": date, "url": page,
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
    t0, fetched, parsed, missing, blocked = time.time(), 0, 0, 0, 0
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
        if not prov:
            continue
        parsed += 1
        for slug, p in prov.items():
            if p["verdict"] != "Pass" and rp.can_fetch(UA, p["url"]):
                pp = get(p["url"])
                time.sleep(0.4)
                if pp:
                    p.update(parse_provider(pp))
        data[path] = {"checked": today, "url": url, "providers": prov}
    print(f"[audits] pages fetched {fetched}, with parsed audits {parsed}, not found {missing}, robots-blocked {blocked}")
    if fetched and not parsed:
        print("[audits] WARNING: no audit block parsed on any page; skills.sh layout may have changed")
    OUT.write_text(json.dumps({"updated": today, "skills": data}, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
