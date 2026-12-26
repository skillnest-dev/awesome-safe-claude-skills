"""Format, cost and best-practice signals for skill pages, from data SkillNest.dev already has.

- always-on cost: name + description load in every session once a skill is installed (~4 chars/token)
- Agent Skills format checks: agentskills.io/specification (name rules, description, SKILL.md length)
- best-practice checks: transparent pass/fail list, not a quality "grade"
- lookalike names: a much more popular skill by another author with (almost) the same name, the
  typosquatting pattern used in the ClawHavoc campaign
"""
from __future__ import annotations

import re
from datetime import date

NAME_OK = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
WHEN_RX = re.compile(r"\b(use (this |it )?(skill )?(when|whenever|for|to|if|after|before)|when (the )?(user|you)|whenever|trigger)", re.I)


def _fm_from_raw(raw: str) -> dict:
    m = re.match(r"^---\r?\n(.*?)\r?\n---", raw or "", re.S)
    if not m:
        return {}
    fm, key = {}, None
    for line in m.group(1).split("\n"):
        km = re.match(r"^([A-Za-z_][\w-]*):\s*(.*)$", line)
        if km:
            key, val = km.group(1), km.group(2).strip()
            fm[key] = "" if val in ("|", ">", "|-", ">-") else val.strip("\"'")
        elif key and line.startswith((" ", "\t")):
            fm[key] = (fm[key] + " " + line.strip()).strip()
    return fm


def facts(s: dict) -> dict:
    """Name, description and line count, preferring the full SKILL.md copy when we have one."""
    m = s.get("meta") or {}
    smd = m.get("skill_md") or {}
    raw = s.get("_smd_raw") or ""
    fm = _fm_from_raw(raw) if raw else {}
    name = fm.get("name") or smd.get("name") or ""
    desc = fm.get("description") or smd.get("description") or ""
    lines = (raw.count("\n") + 1) if raw else int(smd.get("lines") or 0)
    path = (m.get("skill_md_path") or "").strip("/")
    return {"has_md": bool(smd or raw), "name": name, "description": desc, "lines": lines,
            "folder": path.rsplit("/", 1)[-1] if path else "", "compat": fm.get("compatibility", "")}


def tokens(s: dict) -> int:
    f = facts(s)
    return round((len(f["name"]) + len(f["description"])) / 4) + 8 if f["has_md"] else 0


def spec_issues(s: dict) -> list[str]:
    f = facts(s)
    if not f["has_md"]:
        return []
    out = []
    n, d = f["name"], f["description"]
    if not n:
        out.append("no <code>name</code> in the frontmatter")
    elif len(n) > 64 or not NAME_OK.match(n):
        out.append("<code>name</code> should be 1–64 lowercase letters, digits and single hyphens")
    elif f["folder"] and n != f["folder"]:
        out.append(f"<code>name</code> does not match its folder (<code>{f['folder']}</code>)")
    if not d:
        out.append("no <code>description</code>, so agents cannot tell when to use it")
    elif len(d) > 1024:
        out.append(f"description is {len(d):,} characters (limit 1,024)")
    if len(f["compat"]) > 500:
        out.append("<code>compatibility</code> is over 500 characters")
    return out


def checks(s: dict) -> list[tuple[str, bool | None, str]]:
    """(label, passed, detail). passed None = not known yet."""
    f = facts(s)
    m = s.get("meta") or {}
    r = s.get("safety") or {}
    d = f["description"]
    out = [
        ("Follows the Agent Skills format", not spec_issues(s), "; ".join(spec_issues(s))),
        ("Description says when to use it", bool(d) and bool(WHEN_RX.search(d)),
         "" if WHEN_RX.search(d or "") else "add a sentence such as <em>Use when …</em> so the agent knows when to load it"),
        ("Description is specific (50–1,024 characters)", 50 <= len(d) <= 1024, f"{len(d):,} characters"),
        ("SKILL.md under 500 lines", 0 < f["lines"] <= 500, f"{f['lines']:,} lines" if f["lines"] else ""),
        ("Has a license", bool(m.get("license")), m.get("license") or ""),
    ]
    pushed = str(m.get("pushed_at") or "")
    if pushed:
        try:
            age = (date.today() - date.fromisoformat(pushed[:10])).days
            out.append(("Updated in the last 12 months", age <= 365, f"last push {pushed[:10]}"))
        except ValueError:
            pass
    if "has_evals" in r:
        out.append(("Ships evals (tests for the skill)", bool(r.get("has_evals")), "evals/*.json found" if r.get("has_evals") else ""))
    return out


_POP: list | None = None


def _norm(x: str) -> str:
    words = [w for w in re.split(r"[^a-z0-9]+", (x or "").lower()) if w and w not in ("skill", "skills", "claude", "code", "the", "for")]
    return "".join(words)


def _dist1(a: str, b: str) -> bool:
    """True if a and b are equal or one edit apart (insert, delete, substitute, swap)."""
    if a == b:
        return True
    la, lb = len(a), len(b)
    if abs(la - lb) > 1:
        return False
    if la == lb:
        diff = [i for i in range(la) if a[i] != b[i]]
        return len(diff) == 1 or (len(diff) == 2 and diff[1] == diff[0] + 1 and a[diff[0]] == b[diff[1]] and a[diff[1]] == b[diff[0]])
    if la > lb:
        a, b = b, a
    i = 0
    while i < len(a) and a[i] == b[i]:
        i += 1
    return a[i:] == b[i + 1:]


def lookalike(s: dict, all_skills: list[dict]) -> dict | None:
    global _POP
    if _POP is None:
        _POP = [x for x in sorted(all_skills, key=lambda x: -(x.get("stars") or 0)) if (x.get("stars") or 0) >= 1000][:400]
    mine = _norm(s.get("name") or s["slug"])
    if len(mine) < 5:
        return None
    owner = (s.get("author") or "").lower()
    stars = s.get("stars") or 0
    for p in _POP:
        if (p.get("author") or "").lower() == owner or p["slug"] == s["slug"]:
            continue
        if (p.get("stars") or 0) < max(1000, stars * 10):
            continue
        theirs = _norm(p.get("name") or p["slug"])
        if len(theirs) >= 5 and _dist1(mine, theirs):
            return p
    return None
