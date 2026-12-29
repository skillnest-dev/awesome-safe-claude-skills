#!/usr/bin/env python3
"""Supply-chain check for the State of Agent Skills report: which npm/PyPI packages that skills
start as MCP servers (npx/uvx with no pinned version) actually exist on the registry.

Writes data/mcp-packages.json with AGGREGATE numbers only. Package and repo names are never
saved: an unpublished name is one anyone can register, so the list goes to the repo owners
privately, not into a public dataset. Run weekly (daily-rescan workflow).
"""
import json
import re
import urllib.error
import urllib.request
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "data" / "mcp-packages.json"


def registry_status(tool: str, name: str) -> int:
    url = ("https://registry.npmjs.org/" + name.replace("/", "%2F")) if tool != "uvx" else f"https://pypi.org/pypi/{name}/json"
    req = urllib.request.Request(url, method="GET", headers={"User-Agent": "skillnest-dev-report"})
    try:
        with urllib.request.urlopen(req, timeout=20) as r:
            return r.status
    except urllib.error.HTTPError as e:
        return e.code
    except Exception:
        return 0  # network problem: not counted either way


def package_of(snippet: str) -> tuple[str, str] | None:
    m = re.match(r"(npx|bunx|pnpx|uvx)\s+(\S+)", snippet or "")
    if not m:
        return None
    tool, name = m.group(1), m.group(2)
    if name.startswith(("http", "git+", "github:", "-", ".", "/", "~", "$")):
        return None  # not a registry name
    if name.startswith("@"):
        name = "@" + name[1:].split("@", 1)[0]
    else:
        name = name.split("@", 1)[0]
    name = re.split(r"[<>=!~\[]", name)[0]
    return (tool, name) if name else None


def main() -> int:
    safety = json.loads((ROOT / "data" / "safety.json").read_text())
    scanned = {k: v for k, v in safety.items() if v.get("verdict") in ("low", "review", "high")}
    mcp_skills = [k for k, v in scanned.items() if v.get("mcp")]
    by_skill: dict[str, set] = {}
    for k, v in scanned.items():
        for f in v.get("findings") or []:
            if f.get("rule") == "unpinned-mcp":
                p = package_of(f.get("snippet", ""))
                if p:
                    by_skill.setdefault(k, set()).add(p)
    pkgs = sorted({p for s in by_skill.values() for p in s})
    status = {p: registry_status(*p) for p in pkgs}
    missing = {p for p, c in status.items() if c == 404}
    unknown = sum(1 for c in status.values() if c not in (200, 404))
    out = {
        "_note": "Aggregates only. Names of unpublished packages are not stored (anyone could register them). "
                 "Written by scripts/check_mcp_packages.py.",
        "checked_at": date.today().isoformat(),
        "skills_scanned": len(scanned),
        "skills_with_mcp": len(mcp_skills),
        "skills_with_unpinned_mcp": len(by_skill),
        "packages_checked": len(pkgs) - unknown,
        "packages_missing": len(missing),
        "skills_with_missing_package": sum(1 for s in by_skill.values() if s & missing),
    }
    OUT.write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps(out))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
