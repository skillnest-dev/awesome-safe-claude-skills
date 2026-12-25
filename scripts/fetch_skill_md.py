#!/usr/bin/env python3
"""Download the full SKILL.md of every skill that has a page and pre-render it as safe HTML.

Writes data/skill_md/<slug>.txt (the file as published; .txt so skill directories do not index these copies as our own skills) and data/skill_md/<slug>.html (sanitized HTML for
the skill page). Rendering happens here, in the weekly GitHub Action where the `markdown` package is
installed, so the site build itself needs no extra dependency.

Which skills: those with a built page in site/dist/skills/ (run after a build), else the top skills by stars.
"""
from __future__ import annotations

import html
import json
import re
import subprocess
import tempfile
import sys
import time
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "data" / "skill_md"
MAX_BYTES = 60_000
UA = {"User-Agent": "skillnest-skillmd/1.0"}

ALLOWED = {"p", "br", "hr", "h3", "h4", "h5", "h6", "ul", "ol", "li", "strong", "em", "b", "i", "code", "pre",
           "blockquote", "table", "thead", "tbody", "tr", "th", "td", "a", "del", "sup", "sub", "dl", "dt", "dd"}
DROP_WITH_CONTENT = {"script", "style", "iframe", "object", "embed", "svg", "math", "form", "noscript", "template"}


KNOWN_HTML = {
    "html", "head", "body", "div", "span", "img", "picture", "source", "video", "audio", "details", "summary",
    "section", "article", "header", "footer", "nav", "main", "figure", "figcaption", "center", "font", "kbd",
    "samp", "var", "abbr", "small", "big", "u", "s", "strike", "mark", "ins", "q", "cite", "caption", "colgroup",
    "col", "tfoot", "label", "input", "button", "select", "option", "textarea", "form", "meta", "link", "title",
    "base", "noscript", "canvas", "map", "area", "wbr", "p", "br", "hr",
}


class Sanitizer(HTMLParser):
    """Allowlist sanitizer: keeps simple formatting tags, rewrites links, drops everything else."""

    def __init__(self, base_blob: str):
        super().__init__(convert_charrefs=False)
        self.out: list[str] = []
        self.open: list[str] = []
        self.skip = 0
        self.base = base_blob

    def _href(self, v: str) -> str | None:
        v = (v or "").strip()
        if v.startswith(("http://", "https://")):
            return v
        if v.startswith("#") or not v or v.startswith(("javascript:", "data:", "mailto:", "vbscript:")):
            return None
        return self.base + v.lstrip("./")

    def handle_starttag(self, tag, attrs):
        if tag in DROP_WITH_CONTENT:
            self.skip += 1
            return
        if self.skip:
            return
        if tag not in ALLOWED:
            # Placeholders like <topic> in prose: show them as text instead of eating them.
            if tag not in KNOWN_HTML:
                self.out.append(html.escape(self.get_starttag_text() or f"<{tag}>", quote=False))
            return
        if tag in ("br", "hr"):
            self.out.append(f"<{tag}>")
            return
        self.open.append(tag)
        if tag == "a":
            href = self._href(dict(attrs).get("href", ""))
            self.out.append(f'<a href="{html.escape(href, quote=True)}" rel="nofollow noopener">' if href else "<a>")
            return
        self.out.append(f"<{tag}>")

    def handle_startendtag(self, tag, attrs):
        if not self.skip and tag in ("br", "hr"):
            self.out.append(f"<{tag}>")

    def handle_endtag(self, tag):
        if tag in DROP_WITH_CONTENT:
            self.skip = max(0, self.skip - 1)
            return
        if self.skip or tag not in ALLOWED or tag in ("br", "hr"):
            if not self.skip and tag not in ALLOWED and tag not in KNOWN_HTML:
                self.out.append(html.escape(f"</{tag}>", quote=False))
            return
        if tag not in self.open:
            return  # stray close tag
        while self.open:
            t = self.open.pop()
            self.out.append(f"</{t}>")
            if t == tag:
                break

    def finish(self) -> str:
        self.close()
        while self.open:
            self.out.append(f"</{self.open.pop()}>")
        return "".join(self.out)

    def handle_data(self, data):
        if not self.skip:
            self.out.append(html.escape(data, quote=False))

    def handle_entityref(self, name):
        if not self.skip:
            self.out.append(f"&{name};")

    def handle_charref(self, name):
        if not self.skip:
            self.out.append(f"&#{name};")


def split_frontmatter(md: str) -> tuple[str, str]:
    m = re.match(r"^\ufeff?---\s*\n(.*?)\n---\s*\n", md, re.S)
    return (m.group(1), md[m.end():]) if m else ("", md)


LIST_RX = re.compile(r"^\s*(?:[-*+]|\d+[.)])\s+\S")


TAG_ONLY = re.compile(r"^\s*(?:</?(?:img|picture|source|div|p|a|br|hr|center|span|h[1-6]|sup|sub|details|summary)\b[^>]*>\s*)+$", re.I)


def drop_html_lines(body: str) -> str:
    """Drop lines that are only layout HTML (centred logos, badge rows), outside code fences."""
    out, fence = [], False
    for line in body.split("\n"):
        if line.lstrip().startswith(("```", "~~~")):
            fence = not fence
        if not fence and TAG_ONLY.match(line):
            continue
        out.append(line)
    return "\n".join(out)


def fix_lists(body: str) -> str:
    """Python-Markdown needs a blank line before a list; GitHub does not. Add it, outside code fences."""
    out, fence, prev = [], False, ""
    for line in body.split("\n"):
        if line.lstrip().startswith(("```", "~~~")):
            fence = not fence
        elif not fence and LIST_RX.match(line) and prev.strip() and not LIST_RX.match(prev) and not prev.startswith((" ", "\t")):
            out.append("")
        out.append(line)
        prev = line
    return "\n".join(out)


def render(md: str, base_blob: str) -> str:
    import markdown  # installed in the workflow: pip install markdown

    _, body = split_frontmatter(md)
    body = fix_lists(drop_html_lines(body))
    # Demote headings so the page keeps one H1: # -> h3, ## -> h4, deeper -> h5/h6.
    body = re.sub(r"^(#{1,6})(\s)", lambda m: "#" * min(6, len(m.group(1)) + 2) + m.group(2), body, flags=re.M)
    # Raw HTML inside SKILL.md is shown as text (like a code sample), never rendered: safer, and prose such as
    # 'make a video of <idea> in <style>' keeps its words.
    md_conv = markdown.Markdown(extensions=["fenced_code", "tables", "sane_lists"], output_format="html")
    md_conv.preprocessors.deregister("html_block")
    md_conv.inlinePatterns.deregister("html")
    raw_html = md_conv.convert(body)
    s = Sanitizer(base_blob)
    s.feed(raw_html)
    return s.finish().strip()


def page_slugs(skills: list[dict]) -> list[str]:
    dist = ROOT / "site" / "dist" / "skills"
    if dist.exists():
        return sorted(p.name for p in dist.iterdir() if (p / "index.html").exists())
    return [s["slug"] for s in sorted(skills, key=lambda s: -(s.get("stars") or 0))[:400]]


def raw_url(repo_url: str, md_path: str) -> tuple[str, str] | None:
    m = re.match(r"https://github\.com/([^/]+)/([^/#?]+)(?:/tree/([^/]+)/(.+))?", repo_url or "")
    if not m:
        return None
    owner, repo = m.group(1), m.group(2).removesuffix(".git")
    ref = m.group(3) or "HEAD"
    folder = (md_path or m.group(4) or "").strip("/")
    path = f"{folder}/SKILL.md" if folder else "SKILL.md"
    base_dir = f"https://github.com/{owner}/{repo}/blob/{ref}/" + (folder + "/" if folder else "")
    return f"https://raw.githubusercontent.com/{owner}/{repo}/{ref}/{path}", base_dir


def find_skill_md(repo_url: str, slug: str) -> str | None:
    """Folder of the repo's SKILL.md when the metadata has no path: list the tree without downloading files."""
    m = re.match(r"https://github\.com/([^/]+)/([^/#?]+)", repo_url or "")
    if not m:
        return None
    with tempfile.TemporaryDirectory() as d:
        url = f"https://github.com/{m.group(1)}/{m.group(2).removesuffix('.git')}.git"
        r = subprocess.run(["git", "clone", "-q", "--depth", "1", "--filter=blob:none", "--no-checkout", url, d],
                           capture_output=True, timeout=120)
        if r.returncode:
            return None
        files = subprocess.run(["git", "-C", d, "ls-tree", "-r", "--name-only", "HEAD"], capture_output=True, text=True).stdout.split("\n")
    paths = [f[: -len("SKILL.md")].rstrip("/") for f in files if f.endswith("SKILL.md") and "/test" not in f.lower() and "example" not in f.lower()]
    if not paths:
        return None
    key = re.sub(r"[^a-z0-9]", "", slug.lower())
    paths.sort(key=lambda p: (key not in re.sub(r"[^a-z0-9]", "", p.rsplit("/", 1)[-1].lower()), p.count("/"), len(p)))
    return paths[0]


def fetch(url: str) -> bytes | None:
    for attempt in range(3):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30) as r:
                return r.read(MAX_BYTES + 1)
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return None
            time.sleep(2 * (attempt + 1))
        except Exception:  # noqa: BLE001
            time.sleep(2 * (attempt + 1))
    return None


def main() -> int:
    skills = {s["slug"]: s for s in json.loads((ROOT / "data" / "skills.json").read_text(encoding="utf-8"))}
    meta = json.loads((ROOT / "data" / "skill_meta.json").read_text(encoding="utf-8"))
    OUT.mkdir(parents=True, exist_ok=True)
    todo = [s for s in page_slugs(list(skills.values())) if s in skills]

    def one(slug: str) -> tuple[str, str]:
        ru = raw_url(skills[slug].get("repo_url", ""), (meta.get(slug) or {}).get("skill_md_path") or "")
        if not ru:
            return slug, "no-repo"
        data = fetch(ru[0])
        if data is None:
            folder = find_skill_md(skills[slug].get("repo_url", ""), slug)
            if folder is None:
                return slug, "missing"
            ru = raw_url(skills[slug].get("repo_url", "").split("/tree/")[0], folder)
            data = fetch(ru[0]) if ru else None
            if data is None:
                return slug, "missing"
        truncated = len(data) > MAX_BYTES
        md = data[:MAX_BYTES].decode("utf-8", "replace")
        if truncated:
            md = md.rsplit("\n", 1)[0] + "\n\n*(SKILL.md is longer; the rest is on GitHub.)*\n"
        (OUT / f"{slug}.txt").write_text(md, encoding="utf-8")
        (OUT / f"{slug}.html").write_text(render(md, ru[1]), encoding="utf-8")
        return slug, "ok"

    with ThreadPoolExecutor(8) as ex:
        res = list(ex.map(one, todo))
    stats: dict[str, int] = {}
    for _, st in res:
        stats[st] = stats.get(st, 0) + 1
    print(f"[skill_md] {len(todo)} skills: {stats}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
