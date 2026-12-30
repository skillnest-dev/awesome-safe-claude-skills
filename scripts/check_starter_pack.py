#!/usr/bin/env python3
"""Automated checks for starter-pack/: links answer, repos exist, picked skills are still low risk,
templates stay short and well-formed. Exits 1 on any problem."""
from __future__ import annotations

import json
import re
import subprocess
import sys
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PACK = ROOT / "starter-pack"


def status(url: str) -> int:
    try:
        req = urllib.request.Request(url, method="GET", headers={"User-Agent": "SkillNest-pack-check/1.0"})
        with urllib.request.urlopen(req, timeout=30) as r:
            return r.status
    except urllib.error.HTTPError as e:
        return e.code
    except Exception:
        return 0


def main() -> int:
    problems = []
    files = sorted(PACK.rglob("*.md"))
    text = {f: f.read_text(encoding="utf-8") for f in files}
    for f, t in text.items():
        rel = f.relative_to(ROOT)
        if t.count("```") % 2:
            problems.append(f"{rel}: unbalanced code fence")
        n = t.count("\n")
        if f.parent.name == "claude-md" and n > 120:
            problems.append(f"{rel}: {n} lines, templates should stay short")
        for m in re.finditer(r"\]\(([^)#]+)(#[^)]*)?\)", t):
            target = m.group(1)
            if not target.startswith("http") and not (f.parent / target).exists():
                problems.append(f"{rel}: broken relative link {target}")
    urls = sorted({u.rstrip(".,)") for t in text.values() for u in re.findall(r"https://[^\s)`>\"]+", t)})
    with ThreadPoolExecutor(8) as ex:
        codes = dict(zip(urls, ex.map(status, urls)))
    for u, c in codes.items():
        if c != 200:
            problems.append(f"link {u} answered {c}")
    # install commands: repo exists (the --skill folder is not checked)
    safety = json.loads((ROOT / "data" / "safety.json").read_text(encoding="utf-8"))
    sk = text[PACK / "SKILLS.md"]
    for repo, sub in re.findall(r"`npx skills add ([\w.-]+/[\w.-]+)(?: --skill ([\w-]+))?`", sk):
        if repo == "owner/repo":
            continue
        r = subprocess.run(["git", "ls-remote", "--exit-code", f"https://github.com/{repo}", "HEAD"],
                           capture_output=True, timeout=60)
        if r.returncode:
            problems.append(f"repo {repo} not reachable")
    for slug in re.findall(r"skillnest\.dev/skills/([\w.-]+)/", sk):
        if (safety.get(slug) or {}).get("verdict") != "low":
            problems.append(f"{slug} is no longer low risk")
    n_listed = len(re.findall(r"^### ", sk, re.M))
    if f"{n_listed} Claude Code skills" not in sk or f"{n_listed} popular skills" not in text[PACK / "README.md"]:
        problems.append(f"skill count {n_listed} does not match the headings/README")
    print(f"checked {len(files)} files, {len(urls)} links, {n_listed} skills")
    for p in problems:
        print("PROBLEM:", p)
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
