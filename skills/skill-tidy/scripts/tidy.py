#!/usr/bin/env python3
"""skill-tidy: report on the Claude Code skills you have installed. Read-only.

Finds skills in ~/.claude/skills, ./.claude/skills and installed plugins, then reports:
  - how much of every session's context their names and descriptions take
  - duplicates and near-duplicates (two skills that trigger on the same requests)
  - broken skills (bad or missing frontmatter, missing files the instructions mention)
  - descriptions too vague for Claude to know when to use them
  - unusually large skill folders
  - skills not changed on this machine for a long time

It never moves, edits or deletes anything.

  python tidy.py            # text report
  python tidy.py --json     # machine-readable
  python tidy.py --path DIR # also scan another skills folder
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import time
from pathlib import Path

NAME_RX = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
TRIGGER_RX = re.compile(r"\b(use (this |it )?(skill )?(any ?time|when|whenever|for|to|if)|when|whenever|triggers?|invoke|asks?)\b", re.I)
REF_RX = re.compile(r"(?<![\w/.-])((?:scripts|references|assets|templates|bin)/[\w./-]+\.\w{1,5})\b")
STOP = set("a an and are as at be by can claude code for from how in into is it its of on or that the this to use used user uses using when with you your skill skills".split())
BIG_BYTES = 5 * 1024 * 1024
BIG_FILES = 400
OLD_DAYS = 365


def frontmatter(text: str) -> dict | None:
    if not text.startswith("---"):
        return None
    end = text.find("\n---", 3)
    if end < 0:
        return None
    out, key = {}, None
    for line in text[3:end].split("\n"):
        m = re.match(r"^([A-Za-z0-9_-]+)\s*:\s*(.*)$", line)
        if m:
            key, val = m.group(1).lower(), m.group(2).strip()
            if val in ("|", ">", "|-", ">-"):
                val = ""
            out[key] = val.strip("'\"")
        elif key and line.startswith((" ", "\t")):
            out[key] = (out[key] + " " + line.strip()).strip()
    return out


def _skill_dirs_under(p: Path) -> list[Path]:
    if (p / "SKILL.md").is_file():
        return [p]
    return sorted(d for d in p.glob("*") if (d / "SKILL.md").is_file()) if p.is_dir() else []


def plugin_skill_dirs(home: Path) -> list[Path]:
    """Skills that installed, enabled plugins actually load (not every SKILL.md a plugin's repo contains)."""
    base = home / ".claude" / "plugins"
    try:
        reg = json.loads((base / "installed_plugins.json").read_text("utf-8"))
    except (OSError, ValueError):
        return []
    try:
        enabled = json.loads((home / ".claude" / "settings.json").read_text("utf-8")).get("enabledPlugins") or {}
    except (OSError, ValueError):
        enabled = {}
    plugins = reg.get("plugins", reg) if isinstance(reg, dict) else {}
    out: list[Path] = []
    for key, installs in plugins.items():
        if enabled.get(key) is False:
            continue  # installed but turned off
        for inst in installs if isinstance(installs, list) else [installs]:
            if not isinstance(inst, dict) or not inst.get("installPath"):
                continue
            root = Path(inst["installPath"]).expanduser()
            decl = (inst.get("entryDeclarations") or {}).get("skills")
            if not decl:
                try:
                    decl = json.loads((root / ".claude-plugin" / "plugin.json").read_text("utf-8")).get("skills")
                except (OSError, ValueError):
                    decl = None
            if isinstance(decl, str):
                decl = [decl]
            paths = [root / d for d in decl] if decl else [root / "skills"]
            for pth in paths:
                out += _skill_dirs_under(pth)
    return out


def find_skills(extra: list[str]) -> list[tuple[str, Path]]:
    home = Path.home()
    found: list[tuple[str, Path]] = []
    for where, root in [("personal", home / ".claude" / "skills"), ("project", Path.cwd() / ".claude" / "skills")] + \
            [("extra", Path(p).expanduser()) for p in extra]:
        if root.is_dir():
            for d in sorted(root.iterdir()):
                if d.is_dir() and (d / "SKILL.md").is_file():
                    found.append((where, d))
    for d in plugin_skill_dirs(home):
        found.append(("plugin", d))
    seen, uniq = set(), []
    for where, d in found:
        key = d.resolve()
        if key not in seen:
            seen.add(key)
            uniq.append((where, d))
    return uniq


def folder_stats(d: Path) -> tuple[int, int, float]:
    n = size = 0
    newest = 0.0
    for p in d.rglob("*"):
        if p.is_file() and ".git" not in p.parts:
            n += 1
            try:
                st = p.stat()
            except OSError:
                continue
            size += st.st_size
            newest = max(newest, st.st_mtime)
    return n, size, newest


def words(s: str) -> set[str]:
    return {w for w in re.findall(r"[a-z0-9]+", s.lower()) if w not in STOP and len(w) > 2}


def analyse(skills: list[tuple[str, Path]]) -> dict:
    items = []
    now = time.time()
    for where, d in skills:
        text = (d / "SKILL.md").read_text("utf-8", "replace")
        fm = frontmatter(text)
        name = (fm or {}).get("name", "")
        desc = (fm or {}).get("description", "")
        problems = []
        if fm is None:
            problems.append("SKILL.md has no frontmatter (--- name/description ---), so Claude may never load it")
        else:
            if not name:
                problems.append("frontmatter has no name")
            elif not NAME_RX.match(name) or len(name) > 64:
                problems.append(f"name '{name}' should be lowercase letters, digits and hyphens, at most 64 characters")
            if not desc:
                problems.append("frontmatter has no description, so Claude cannot tell when to use it")
            elif len(desc) > 1024:
                problems.append(f"description is {len(desc)} characters (limit 1024); it may be cut or rejected")
        if where != "plugin" and name and name != d.name:
            problems.append(f"folder is '{d.name}' but the name field says '{name}'")
        if fm is not None and len(fm.get("compatibility", "")) > 500:
            problems.append("compatibility field is over 500 characters (Agent Skills limit)")
        n_lines = text.count("\n") + 1
        if n_lines > 500:
            problems.append(f"SKILL.md is {n_lines} lines; the Agent Skills spec suggests under 500 and moving detail to references/")
        missing = sorted({r for r in REF_RX.findall(text) if not (d / r).exists()})
        if missing:
            problems.append("instructions mention files that are not there: " + ", ".join(missing[:5]))
        vague = bool(desc) and (len(desc) < 40 or (len(desc) < 120 and not TRIGGER_RX.search(desc)))
        n, size, newest = folder_stats(d)
        items.append({
            "name": name or d.name, "where": where, "path": str(d), "description": desc,
            "context_chars": len(name) + len(desc), "problems": problems, "vague": vague,
            "files": n, "bytes": size, "days_unchanged": int((now - newest) / 86400) if newest else None,
        })
    # duplicates
    by_name: dict[str, list[dict]] = {}
    for it in items:
        by_name.setdefault(it["name"], []).append(it)
    dup_names = [[i["path"] for i in v] for v in by_name.values() if len(v) > 1]
    overlaps = []
    ws = [(it, words(it["name"] + " " + it["description"])) for it in items]
    for i in range(len(ws)):
        for j in range(i + 1, len(ws)):
            a, wa = ws[i]
            b, wb = ws[j]
            if a["name"] == b["name"] or len(wa) < 4 or len(wb) < 4:
                continue
            jac = len(wa & wb) / len(wa | wb)
            if jac >= 0.45:
                overlaps.append({"a": a["name"], "b": b["name"], "similarity": round(jac, 2),
                                 "shared": sorted(wa & wb)[:8]})
    overlaps.sort(key=lambda o: -o["similarity"])
    total = sum(it["context_chars"] for it in items)
    return {
        "count": len(items),
        "by_location": {w: sum(1 for it in items if it["where"] == w) for w in ("personal", "project", "plugin", "extra")},
        "context_chars": total, "context_tokens_est": round(total / 4),
        "longest": sorted(items, key=lambda it: -it["context_chars"])[:5],
        "broken": [it for it in items if it["problems"]],
        "vague": [it for it in items if it["vague"] and not it["problems"]],
        "same_name": dup_names, "overlaps": overlaps[:15],
        "large": [it for it in items if it["bytes"] > BIG_BYTES or it["files"] > BIG_FILES],
        "old": sorted([it for it in items if (it["days_unchanged"] or 0) > OLD_DAYS], key=lambda it: -it["days_unchanged"]),
        "skills": items,
    }


def mb(b: int) -> str:
    return f"{b / 1048576:.1f} MB"


def report(r: dict) -> None:
    loc = ", ".join(f"{k} {v}" for k, v in r["by_location"].items() if v)
    print(f"Installed skills: {r['count']} ({loc})")
    print(f"Always in context: about {r['context_tokens_est']:,} tokens of names and descriptions, loaded in every session")
    if r["context_tokens_est"] > 2000:
        print("  That is more than Claude Code's skill listing usually has room for (about 1% of the context window), so some"
              " descriptions may be cut and those skills picked less often. For skills you only run by hand, add"
              " `disable-model-invocation: true` to their frontmatter to take them out of the always-on list.")
    if r["longest"]:
        print("  Longest descriptions:")
        for it in r["longest"]:
            print(f"    {it['name']} ({it['where']}): {it['context_chars']} characters")
    sections = [
        ("Broken or misconfigured", r["broken"], lambda it: f"{it['name']} ({it['path']})\n      - " + "\n      - ".join(it["problems"])),
        ("Same name installed twice", r["same_name"], lambda ps: " and ".join(ps)),
        ("Likely overlap (may trigger on the same requests)", r["overlaps"],
         lambda o: f"{o['a']} / {o['b']} ({int(o['similarity'] * 100)}% shared words: {', '.join(o['shared'])})"),
        ("Vague description (Claude may not know when to use it)", r["vague"], lambda it: f"{it['name']}: \"{it['description'][:100]}\""),
        ("Large folders", r["large"], lambda it: f"{it['name']}: {it['files']} files, {mb(it['bytes'])} ({it['path']})"),
        (f"Not changed on this machine for over {OLD_DAYS} days", r["old"], lambda it: f"{it['name']}: {it['days_unchanged']} days"),
    ]
    for title, rows, fmt in sections:
        print(f"\n{title}: {len(rows) if rows else 'none'}")
        for row in rows:
            print("  " + fmt(row))
    print("\nNothing was changed. To check installed skills for risky code, use vet-skill: https://skillnest.dev/skills/vet-skill/")
    print("Found this useful? A star helps others find it: https://github.com/skillnest-dev/awesome-safe-claude-skills")


def main() -> int:
    ap = argparse.ArgumentParser(description="Read-only report on installed Claude Code skills.")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--path", action="append", default=[], help="another skills folder to include")
    a = ap.parse_args()
    skills = find_skills(a.path)
    if not skills:
        print("No installed skills found in ~/.claude/skills, ./.claude/skills or installed plugins.")
        return 0
    r = analyse(skills)
    if a.json:
        print(json.dumps(r, indent=1))
    else:
        report(r)
    return 0


if __name__ == "__main__":
    sys.exit(main())
