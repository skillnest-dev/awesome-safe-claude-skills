"""Write data/page-lastmod.json: for every hand-written guide, the date its text last changed (git).

The sitemap's <lastmod> must mean "this page's own content changed significantly", not "the GitHub repo
behind it was pushed". Run this after editing anything in content/guides/ (build.py also refreshes it
when it runs in a full git clone)."""
import json, re, subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "data" / "page-lastmod.json"


def guide_dates() -> dict[str, str]:
    shallow = subprocess.run(["git", "rev-parse", "--is-shallow-repository"], cwd=ROOT,
                             capture_output=True, text=True).stdout.strip()
    if shallow != "false":
        return {}
    log = subprocess.run(["git", "log", "--format=@%cs", "--name-only", "--", "content/guides"], cwd=ROOT,
                         capture_output=True, text=True).stdout
    newest: dict[str, str] = {}
    day = ""
    for line in log.splitlines():
        if line.startswith("@"):
            day = line[1:]
        elif line.strip() and line not in newest:
            newest[line] = day  # git log is newest first
    out = {}
    for f in sorted((ROOT / "content" / "guides").glob("*.md")):
        m = re.search(r"^url:\s*(\S+)", f.read_text(encoding="utf-8", errors="ignore"), re.M)
        d = newest.get(f"content/guides/{f.name}")
        if m and d:
            path = m.group(1).replace("https://skillnest.dev", "") or "/"
            out[path] = max(out.get(path, ""), d)
    return out


def refresh() -> dict[str, str]:
    dates = guide_dates()
    if dates:
        OUT.write_text(json.dumps(dict(sorted(dates.items())), indent=1) + "\n", encoding="utf-8")
        return dates
    return json.loads(OUT.read_text(encoding="utf-8")) if OUT.exists() else {}


if __name__ == "__main__":
    print(f"{len(refresh())} guide pages dated")
