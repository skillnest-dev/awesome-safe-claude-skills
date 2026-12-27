#!/usr/bin/env python3
"""SkillNest Skill Scan for GitHub Actions.

Finds every agent skill (a folder with a SKILL.md) under --path, runs the same static scan SkillNest
uses for its public directory, prints annotations and a job summary, and fails at --fail-on.
Standard library only.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import scan_safety as S  # noqa: E402

RANK = {"low": 0, "review": 1, "high": 2}
LABEL = {"low": "🟢 Low risk", "review": "🟡 Review first", "high": "🔴 High-risk patterns"}
CONFIG_FILES = (".mcp.json", ".claude/settings.json", ".claude/settings.local.json",
                ".claude-plugin/plugin.json", "hooks/hooks.json")


def read_text(p: Path) -> str | None:
    try:
        if p.stat().st_size > S.MAX_FILE:
            return None
        data = p.read_bytes()
    except OSError:
        return None
    if b"\0" in data[:4096]:
        return None
    return data.decode("utf-8", errors="ignore")


def wanted(rel: str) -> bool:
    parts = rel.split("/")
    if any(x in S.SKIP_DIRS for x in parts[:-1]) or rel.endswith((".min.js", ".map", ".lock")) or len(parts) > 6:
        return False
    name = parts[-1]
    ext = "." + name.rsplit(".", 1)[-1].lower() if "." in name else ""
    return ext in S.TEXT_EXT or (not ext and len(parts) > 1 and parts[-2] in ("bin", "scripts", "hooks")) \
        or any(rel.endswith(c) for c in CONFIG_FILES)


def collect(root: Path) -> dict[str, str]:
    files: dict[str, str] = {}
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in S.SKIP_DIRS]
        for f in sorted(filenames):
            p = Path(dirpath) / f
            rel = p.relative_to(root).as_posix()
            if wanted(rel):
                t = read_text(p)
                if t is not None:
                    files[rel] = t
            if len(files) >= S.MAX_FILES:
                return files
    return files


def find_skills(base: Path) -> list[Path]:
    roots = []
    for dirpath, dirnames, filenames in os.walk(base):
        dirnames[:] = [d for d in dirnames if d not in S.SKIP_DIRS]
        if any(f.lower() == "skill.md" for f in filenames):
            roots.append(Path(dirpath))
    return sorted(roots)


def repo_config(base: Path) -> dict[str, str]:
    out = {}
    for c in CONFIG_FILES:
        p = base / c
        if p.is_file():
            t = read_text(p)
            if t is not None:
                out[c] = t
    return out


REPOS_URL = "https://skillnest.dev/api/v1/repos.json"
GH_RX = re.compile(r"(?:github\.com[/:])?([A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+?)(?:\.git)?/?$")


def _gh_repo(v) -> str | None:
    """owner/repo from a plugin or marketplace source (dict, 'owner/repo' or a GitHub URL)."""
    if isinstance(v, dict):
        if v.get("source") == "github" and v.get("repo"):
            return str(v["repo"]).lower()
        v = v.get("url") or v.get("repo") or ""
    if not isinstance(v, str) or v.startswith((".", "/")):
        return None
    if "github.com" not in v and v.count("/") != 1:
        return None
    m = GH_RX.search(v.strip())
    return m.group(1).lower() if m else None


def referenced_repos(base: Path) -> dict[str, str]:
    """GitHub repos that the repo's Claude Code config installs from: {owner/repo: where it was found}."""
    out: dict[str, str] = {}
    for rel in (".claude/settings.json", ".claude/settings.local.json", ".claude-plugin/marketplace.json"):
        p = base / rel
        try:
            data = json.loads(p.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        for mk in (data.get("extraKnownMarketplaces") or {}).values():
            r = _gh_repo((mk or {}).get("source"))
            if r:
                out.setdefault(r, rel)
        for pl in data.get("plugins") or []:
            r = _gh_repo((pl or {}).get("source"))
            if r:
                out.setdefault(r, rel)
    return out


def lookup(repos: dict[str, str]) -> tuple[list[tuple], str | None]:
    """Check referenced repos against SkillNest's weekly scan of public skills. Downloads one public file; sends nothing."""
    if not repos:
        return [], None
    try:
        req = urllib.request.Request(REPOS_URL, headers={"User-Agent": "skillnest-skill-scan-action"})
        with urllib.request.urlopen(req, timeout=15) as r:
            db = json.loads(r.read().decode("utf-8")).get("repos", {})
    except Exception as e:  # noqa: BLE001
        return [], f"SkillNest lookup skipped ({e.__class__.__name__})"
    rows = []
    for repo, where in sorted(repos.items()):
        entries = db.get(repo)
        if not entries:
            rows.append((repo, where, None, None, []))
            continue
        worst = max((e[1] for e in entries if e[1] in RANK), key=RANK.get, default=None)
        slug = next((e[0] for e in entries if e[1] == worst), entries[0][0])
        reasons = sorted({x for e in entries for x in (e[5] or [])})
        rows.append((repo, where, worst, slug, reasons))
    return rows, None


def gh_escape(s: str) -> str:
    return s.replace("%", "%25").replace("\r", "%0D").replace("\n", "%0A")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--path", default=".")
    ap.add_argument("--fail-on", default="high", choices=["high", "review", "never"])
    ap.add_argument("--lookup", default="true", choices=["true", "false"])
    a = ap.parse_args()
    base = Path(a.path).resolve()
    ws = Path(os.environ.get("GITHUB_WORKSPACE", os.getcwd())).resolve()

    units = [(r, collect(r), "") for r in find_skills(base)]
    cfg = repo_config(base)
    if cfg:
        units.append((base, cfg, " (repo config)"))  # repo-level hooks / MCP config affect every skill

    rows, worst = [], "low"
    for root, files, tag in units:
        res = S.scan_files(files)
        v = res["verdict"]
        worst = max(worst, v, key=RANK.get)
        try:
            shown = root.relative_to(ws).as_posix() or "."
        except ValueError:
            try:  # run outside a checkout (e.g. on ~/.claude/skills): show names relative to --path
                shown = root.relative_to(base).as_posix() or root.name
            except ValueError:
                shown = root.as_posix()
        name = shown + tag
        rows.append((name, v, res))
        for f in res["findings"]:
            if f["severity"] == "info":
                continue
            level = "error" if f["severity"] == "high" else "warning"
            loc = ""
            if f["file"]:
                fp = (root / f["file"])
                try:
                    fp = fp.relative_to(ws)
                except ValueError:
                    pass
                loc = f"file={fp.as_posix()},line={f['line']},"
            print(f"::{level} {loc}title=SkillNest: {gh_escape(f['label'])}::{gh_escape(f['snippet'] or f['label'])}")

    known, lookup_note = lookup(referenced_repos(base)) if a.lookup == "true" else ([], None)
    for repo, where, v, slug, _r in known:
        if v:
            worst = max(worst, v, key=RANK.get)
            if v != "low":
                level = "error" if v == "high" else "warning"
                print(f"::{level} file={where},title=SkillNest: {repo} is {LABEL[v]}::{gh_escape('See https://skillnest.dev/skills/' + slug + '/#safety')}")

    lines = ["## SkillNest skill scan", ""]
    if not rows:
        lines.append(f"No SKILL.md found under `{a.path}`.")
    else:
        lines += ["| Skill | Verdict | Code | Hooks | MCP | Hosts |", "|---|---|---|---|---|---|"]
        for name, v, r in rows:
            hosts = ", ".join(r["hosts"][:4]) + (" …" if len(r["hosts"]) > 4 else "")
            yes = lambda b: "yes" if b else "no"  # noqa: E731
            lines.append(f"| `{name}` | {LABEL[v]} | {yes(r['has_code'])} | {yes(r['hooks'])} | {yes(r['mcp'])} | {hosts or '-'} |")
        flagged = [(n, f) for n, v, r in rows for f in r["findings"] if f["severity"] != "info"]
        if flagged:
            lines += ["", "### Findings", ""]
            for n, f in flagged[:40]:
                where = f" `{f['file']}:{f['line']}`" if f["file"] else ""
                lines.append(f"- **{f['severity']}** {f['label']} in `{n}`{where}")
        lines += ["", f"Worst verdict: **{LABEL[worst]}** across {sum(1 for n, _v, _r in rows if not n.endswith(' (repo config)'))} skill(s). Fail threshold: `{a.fail_on}`."]
    if known:
        lines += ["", "### Plugins and marketplaces this repo installs from", "",
                  "Checked against the weekly SkillNest.dev scan of public skills.", "",
                  "| Repo | Found in | SkillNest verdict |", "|---|---|---|"]
        for repo, where, v, slug, _r in known:
            cell = f"[{LABEL[v]}](https://skillnest.dev/skills/{slug}/#safety)" if v else "Not in the SkillNest index"
            lines.append(f"| `{repo}` | `{where}` | {cell} |")
    if lookup_note:
        lines += ["", lookup_note]
    lines += ["", "Rules and what each flag means: https://skillnest.dev/safety/"]
    summary = "\n".join(lines) + "\n"
    print(summary)
    if os.environ.get("GITHUB_STEP_SUMMARY"):
        with open(os.environ["GITHUB_STEP_SUMMARY"], "a", encoding="utf-8") as fh:
            fh.write(summary)
    if os.environ.get("GITHUB_OUTPUT"):
        with open(os.environ["GITHUB_OUTPUT"], "a", encoding="utf-8") as fh:
            fh.write(f"verdict={worst}\nskills={sum(1 for n, _v, _r in rows if not n.endswith(' (repo config)'))}\nplugins={len(known)}\n")

    if a.fail_on != "never" and (rows or known) and RANK[worst] >= RANK[a.fail_on]:
        print(f"::error title=SkillNest::Skill scan verdict '{worst}' meets fail-on '{a.fail_on}'")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
