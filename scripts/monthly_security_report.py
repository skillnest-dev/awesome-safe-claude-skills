#!/usr/bin/env python3
"""Freeze the numbers for one month's "Claude Skill Security Report" into data/reports/security-YYYY-MM.json.

The report page (site/monthly_report.py) renders every snapshot in data/reports/, so a published month never
changes when the weekly scan moves on, and the next month can show what changed since this one.

Usage: python scripts/monthly_security_report.py [YYYY-MM]   (default: the month that just ended)
Aggregates only: no names of unpublished packages, no private security findings.
"""
from __future__ import annotations

import json
import sys
from collections import Counter, defaultdict
from datetime import date, timedelta
from pathlib import Path

PROJECT = Path(__file__).resolve().parent.parent
OUT_DIR = PROJECT / "data" / "reports"
PI_RULES = ["prompt-override", "fake-system", "covert-action", "exfil-instruction", "hidden-comment", "hidden-unicode", "zero-width"]
RULE_ORDER = ["env-read", "shell-exec", "hooks", "remote-pipe", "mcp", "sudo", "unpinned-mcp", "ssh-access", "keychain",
              "chat-webhook", "secret-files", "telemetry", "attack-examples", "obfuscated-exec", "capture-exfil", "wipe-disk",
              "reverse-shell"] + PI_RULES


def pct(a: int, b: int) -> float:
    return round(100 * a / b, 1) if b else 0.0


def snapshot(month: str) -> dict:
    sf = json.loads((PROJECT / "data" / "safety.json").read_text(encoding="utf-8"))
    raw = json.loads((PROJECT / "data" / "skills.json").read_text(encoding="utf-8"))
    skills = raw if isinstance(raw, list) else raw["skills"]
    by = {s["slug"]: s for s in skills}
    sc = {k: v for k, v in sf.items() if v.get("verdict") in ("low", "review", "high") and k in by}
    n = len(sc)
    verdicts = Counter(v["verdict"] for v in sc.values())
    rules = Counter(r for v in sc.values() for r in {f["rule"] for f in v.get("findings") or []})

    stars = defaultdict(Counter)
    for k, v in sc.items():
        st = by[k].get("stars") or 0
        stars["1,000+ stars" if st >= 1000 else "100–999 stars" if st >= 100 else "under 100 stars"][v["verdict"]] += 1
    cats = defaultdict(Counter)
    for k, v in sc.items():
        cats[by[k].get("category") or "other"][v["verdict"]] += 1

    code = [v for v in sc.values() if v.get("has_code")]
    rule_sets = {k: {f["rule"] for f in v.get("findings") or []} for k, v in sc.items()}
    pi_skills = [k for k, r in rule_sets.items() if r & set(PI_RULES[:5])]
    hidden_skills = [k for k, r in rule_sets.items() if r & {"hidden-unicode", "zero-width"}]
    v7 = sum(1 for v in sc.values() if (v.get("v") or 0) >= 7)

    mcp_path = PROJECT / "data" / "mcp-packages.json"
    supply = json.loads(mcp_path.read_text(encoding="utf-8")) if mcp_path.exists() else {}
    supply = {k: supply[k] for k in ("checked_at", "skills_with_mcp", "skills_with_unpinned_mcp", "packages_checked",
                                      "packages_missing", "skills_with_missing_package") if k in supply}

    sub_path = PROJECT / "data" / "submitted.json"
    accepted = len(json.loads(sub_path.read_text(encoding="utf-8")).get("skills", {})) if sub_path.exists() else 0

    return {
        "month": month,
        "as_of": max((v.get("scanned_at") or "") for v in sc.values()),
        "skills_scanned": n,
        "files_scanned": sum(int(v.get("files_scanned") or 0) for v in sc.values()),
        "verdicts": {k: verdicts.get(k, 0) for k in ("low", "review", "high")},
        "review_or_high_pct": pct(verdicts["review"] + verdicts["high"], n),
        "ships_code_pct": pct(len(code), n),
        "hooks_pct": pct(sum(1 for v in sc.values() if v.get("hooks")), n),
        "mcp_pct": pct(sum(1 for v in sc.values() if v.get("mcp")), n),
        "rules": [{"rule": r, "skills": rules[r], "pct": pct(rules[r], n)} for r in RULE_ORDER if rules.get(r)],
        "by_stars": [{"bucket": b, "skills": sum(c.values()), "review_pct": pct(c["review"] + c["high"], sum(c.values()))}
                     for b, c in sorted(stars.items(), key=lambda x: ["under 100 stars", "100–999 stars", "1,000+ stars"].index(x[0]))],
        "by_category": sorted(({"category": c, "skills": sum(v.values()), "review_pct": pct(v["review"] + v["high"], sum(v.values()))}
                               for c, v in cats.items() if sum(v.values()) >= 100), key=lambda x: -x["review_pct"]),
        "prompt_injection": {"skills_scanned_with_rules": v7, "skills_flagged": len(pi_skills),
                             "hidden_text_skills": len(hidden_skills)},
        "supply_chain": supply,
        "submissions_listed_total": accepted,
        "notes": [],
    }


def main() -> int:
    if len(sys.argv) > 1:
        month = sys.argv[1]
    else:
        month = (date.today().replace(day=1) - timedelta(days=1)).strftime("%Y-%m")
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    out = OUT_DIR / f"security-{month}.json"
    snap = snapshot(month)
    if out.exists():  # keep hand-written notes when a snapshot is regenerated
        snap["notes"] = json.loads(out.read_text(encoding="utf-8")).get("notes", [])
    out.write_text(json.dumps(snap, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"[report] wrote {out.relative_to(PROJECT)}: {snap['skills_scanned']} skills, {snap['review_or_high_pct']}% review or high")
    return 0


if __name__ == "__main__":
    sys.exit(main())
