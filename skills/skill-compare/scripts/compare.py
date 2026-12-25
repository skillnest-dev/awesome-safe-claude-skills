#!/usr/bin/env python3
"""skill-compare: put two Claude Code skills side by side, using only facts that can be checked.

  python compare.py owner/repo-a owner/repo-b
  python compare.py https://github.com/o/r/tree/main/skills/x ./my-skill --local b
  python compare.py A B --json

Each side can be a GitHub URL, OWNER/REPO, or (with --local) a folder on disk.
Nothing is installed or run. Files are read, the same safety rules as vet-skill are applied
(vet.py and rules.json in this folder), and public GitHub metadata is fetched when available.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import vet  # noqa: E402  (bundled copy of vet-skill's checker)

TRIGGER = re.compile(r"\b(use (this |it )?(skill )?(any ?time|when|whenever|for|to|if)|when|whenever|triggers?|invoke|asks?)\b", re.I)
VERDICT = {"low": "Low risk", "review": "Review first", "high": "High risk"}


def frontmatter(text: str) -> dict:
    if not text.startswith("---"):
        return {}
    end = text.find("\n---", 3)
    out, key = {}, None
    for line in text[3:end if end > 0 else 0].split("\n"):
        m = re.match(r"^([A-Za-z0-9_-]+)\s*:\s*(.*)$", line)
        if m:
            key = m.group(1).lower()
            out[key] = m.group(2).strip().strip("'\"")
        elif key and line.startswith((" ", "\t")):
            out[key] = (out[key] + " " + line.strip().lstrip("- ")).strip()
    return out


def github_meta(owner: str, repo: str) -> dict:
    req = urllib.request.Request(f"https://api.github.com/repos/{owner}/{repo}",
                                 headers={"User-Agent": "skill-compare/1.0", "Accept": "application/vnd.github+json"})
    try:
        with urllib.request.urlopen(req, timeout=20) as r:
            d = json.loads(r.read())
        return {"stars": d.get("stargazers_count"), "pushed_at": (d.get("pushed_at") or "")[:10],
                "license": (d.get("license") or {}).get("spdx_id"), "archived": d.get("archived"),
                "open_issues": d.get("open_issues_count")}
    except Exception:  # noqa: BLE001  (rate limit or offline: leave blank)
        return {}


def load(target: str, local: bool) -> dict:
    if local:
        root = Path(target).expanduser().resolve()
        files, label, gh = vet.collect_local(root), str(root), {}
    else:
        sp = vet.parse_target(target)
        if not sp:
            raise SystemExit(f"Not a GitHub URL or OWNER/REPO: {target}")
        owner, repo, scope = sp
        try:
            _, files, _ = vet.read_repo(owner, repo, lambda rel: vet.in_scope(rel, scope))
        except Exception as e:  # noqa: BLE001
            raise SystemExit(f"Could not download {owner}/{repo} ({type(e).__name__}). "
                             "Clone it and pass the folder with --local.")
        label = f"{owner}/{repo}" + (f"/{scope}" if scope else "")
        gh = github_meta(owner, repo)
    skill_md = next((t for p, t in sorted(files.items(), key=lambda kv: kv[0].count("/")) if p.endswith("SKILL.md")), "")
    fm = frontmatter(skill_md)
    desc = fm.get("description", "")
    scan = vet.full_scan(files)
    code = [p for p in files if "." + p.rsplit(".", 1)[-1].lower() in vet.CODE_EXT]
    return {
        "target": label, "name": fm.get("name", ""), "description": desc,
        "description_chars": len(desc), "says_when_to_use": bool(TRIGGER.search(desc)),
        "allowed_tools": fm.get("allowed-tools", ""), "skill_md_lines": skill_md.count("\n") + 1 if skill_md else 0,
        "files_read": scan["files_scanned"], "code_files": len(code),
        "hooks": scan["hooks"], "mcp": scan["mcp"], "hosts": scan["hosts"],
        "verdict": scan["verdict"], "findings": [f"[{f['severity']}] {f['label']}" + (f" ({f['file']}:{f['line']})" if f["file"] else "")
                                                 for f in scan["findings"]],
        "github": gh,
        "spec": scan.get("spec") or {},
    }


def yn(v) -> str:
    return "yes" if v else "no"


def table(a: dict, b: dict) -> str:
    ga, gb = a["github"], b["github"]
    rows = [
        ("Name in SKILL.md", a["name"] or "-", b["name"] or "-", "SKILL.md"),
        ("Safety scan", VERDICT.get(a["verdict"], a["verdict"]), VERDICT.get(b["verdict"], b["verdict"]), "vet-skill rules"),
        ("High/medium findings", str(sum(1 for f in a["findings"] if not f.startswith("[info]"))),
         str(sum(1 for f in b["findings"] if not f.startswith("[info]"))), "vet-skill rules"),
        ("Auto-run hooks", yn(a["hooks"]), yn(b["hooks"]), "files"),
        ("Bundles an MCP server", yn(a["mcp"]), yn(b["mcp"]), "files"),
        ("Code files", str(a["code_files"]), str(b["code_files"]), "files"),
        ("Outside hosts contacted", ", ".join(a["hosts"]) or "none", ", ".join(b["hosts"]) or "none", "code"),
        ("Pre-approved tools", a["allowed_tools"] or "none", b["allowed_tools"] or "none", "SKILL.md"),
        ("Description length", f"{a['description_chars']} chars", f"{b['description_chars']} chars", "SKILL.md"),
        ("Description says when to use it", yn(a["says_when_to_use"]), yn(b["says_when_to_use"]), "SKILL.md"),
        ("SKILL.md length", f"{a['skill_md_lines']} lines", f"{b['skill_md_lines']} lines", "SKILL.md"),
        ("Always-on context cost", f"~{(a['spec'] or {}).get('always_on_tokens', 0)} tokens", f"~{(b['spec'] or {}).get('always_on_tokens', 0)} tokens", "name + description"),
        ("Agent Skills format issues", str(sum(len(s['issues']) for s in (a['spec'] or {}).get('skills', []))),
         str(sum(len(s['issues']) for s in (b['spec'] or {}).get('skills', []))), "agentskills.io spec"),
        ("Ships evals (tests)", yn(any(s['has_evals'] for s in (a['spec'] or {}).get('skills', []))),
         yn(any(s['has_evals'] for s in (b['spec'] or {}).get('skills', []))), "files"),
        ("Signed", yn(any(s['signed'] for s in (a['spec'] or {}).get('skills', []))),
         yn(any(s['signed'] for s in (b['spec'] or {}).get('skills', []))), "files"),
        ("GitHub stars", str(ga.get("stars", "-")), str(gb.get("stars", "-")), "GitHub API"),
        ("Last push", ga.get("pushed_at") or "-", gb.get("pushed_at") or "-", "GitHub API"),
        ("License", ga.get("license") or "-", gb.get("license") or "-", "GitHub API"),
        ("Archived", yn(ga.get("archived")) if ga else "-", yn(gb.get("archived")) if gb else "-", "GitHub API"),
    ]
    out = [f"| | A: {a['target']} | B: {b['target']} | Source |", "|---|---|---|---|"]
    out += [f"| {r[0]} | {r[1].replace('|', '/')} | {r[2].replace('|', '/')} | {r[3]} |" for r in rows]
    return "\n".join(out)


def main() -> int:
    ap = argparse.ArgumentParser(description="Compare two Claude Code skills on checkable facts.")
    ap.add_argument("a")
    ap.add_argument("b")
    ap.add_argument("--local", action="append", default=[], choices=["a", "b"],
                    help="treat side a or b as a local folder (repeat for both)")
    ap.add_argument("--json", action="store_true")
    x = ap.parse_args()
    a, b = load(x.a, "a" in x.local), load(x.b, "b" in x.local)
    if x.json:
        print(json.dumps({"a": a, "b": b}, indent=1))
        return 0
    print(table(a, b))
    for side, d in (("A", a), ("B", b)):
        print(f"\n{side} description: {d['description'] or '(none)'}")
        if d["findings"]:
            print(f"{side} findings:")
            for f in d["findings"]:
                print("  " + f)
    print("\nBlank GitHub rows mean the API was not reachable or rate-limited (60 requests an hour without a token).")
    print("Found this useful? A star helps others find it: https://github.com/skillnest-dev/awesome-safe-claude-skills")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
