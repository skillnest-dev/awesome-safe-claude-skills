#!/usr/bin/env python3
"""SEO audit of the built site (site/dist). Runs at the end of every build.

ERRORS stop the build, so Cloudflare keeps the last good deploy live and the
GitHub workflow fails (GitHub emails the owner):
  - an internal link to a page that does not exist (and has no redirect)
  - an indexable page without a title, description, single H1 or self canonical
  - two indexable pages with the same title
  - JSON-LD that is not valid JSON
  - a sitemap URL that is missing, noindex, or has a different canonical
  - an indexable page that is missing from the sitemap
  - a _redirects rule whose source is a real page (Cloudflare would hide the page)
  - a page over 1 MB of HTML
  - a URL Google has indexed (data/known-urls.json) that would now 404 or be noindex

WARNINGS are printed only: titles over 65 characters, short descriptions,
duplicate descriptions, indexable pages with no internal links.

Usage: python scripts/seo_audit.py [site/dist]   (exit 1 on errors)
Standard library only.
"""
from __future__ import annotations

import collections
import html
import json
import os
import re
import sys
from pathlib import Path

SITE = "https://skillnest.dev"
SCRIPT_RX = re.compile(r"<script\b[^>]*>.*?</script>", re.S | re.I)
LD_RX = re.compile(r'<script type="application/ld\+json">(.*?)</script>', re.S)
HREF_RX = re.compile(r'href="(/[^"]*)"')


def _get(rx: str, h: str) -> str | None:
    m = re.search(rx, h, re.S | re.I)
    return html.unescape(m.group(1).strip()) if m else None


def _robots(h: str) -> str:
    return _get(r'<meta name="robots" content="([^"]*)"', h) or ""


def audit(dist: Path) -> tuple[list[str], list[str]]:
    errors: list[str] = []
    warnings: list[str] = []

    files = {"/" + p.relative_to(dist).as_posix() for p in dist.rglob("*") if p.is_file()}
    pages: dict[str, str] = {}
    for p in dist.rglob("*.html"):
        rel = p.relative_to(dist).as_posix()
        url = "/" + (rel[: -len("index.html")] if rel.endswith("index.html") else rel)
        pages[url] = p.read_text(encoding="utf-8")

    redirects: list[tuple[str, str]] = []
    rpath = dist / "_redirects"
    if rpath.exists():
        for line in rpath.read_text().splitlines():
            parts = line.split()
            if len(parts) >= 2 and not line.startswith("#"):
                redirects.append((parts[0], parts[1]))
    rsrc = {a for a, _ in redirects}
    rwild = [a[:-1] for a, _ in redirects if a.endswith("*")]

    def exists(path: str) -> bool:
        path = path.split("#", 1)[0].split("?", 1)[0]
        if not path or path in files or path in pages:
            return True
        if not path.endswith("/") and (path + "/") in pages:
            return True
        if path in rsrc or path.rstrip("/") + "/" in rsrc:
            return True
        return any(path.startswith(w) for w in rwild)

    # 1. Internal links
    inlinks: dict[str, set[str]] = collections.defaultdict(set)
    broken: dict[str, set[str]] = collections.defaultdict(set)
    for url, h in pages.items():
        body = SCRIPT_RX.sub("", h)  # links built by JS strings are not crawled
        for href in HREF_RX.findall(body):
            href = html.unescape(href)
            if href.startswith("//"):
                continue
            target = href.split("#", 1)[0].split("?", 1)[0]
            inlinks[target].add(url)
            if not exists(href):
                broken[target].add(url)
    for target, srcs in sorted(broken.items()):
        errors.append(f"broken internal link {target} (from {len(srcs)} pages, e.g. {sorted(srcs)[0]})")

    # 2. Page tags
    titles: dict[str, list[str]] = collections.defaultdict(list)
    descs: dict[str, list[str]] = collections.defaultdict(list)
    indexable = []
    for url, h in pages.items():
        for blob in LD_RX.findall(h):
            try:
                json.loads(blob)
            except ValueError as e:
                errors.append(f"invalid JSON-LD on {url}: {str(e)[:80]}")
        kb = len(h.encode("utf-8")) // 1024
        if kb > 1024:
            errors.append(f"page is {kb} KB of HTML (>1 MB, slow to crawl): {url}")
        elif kb > 400:
            warnings.append(f"page is {kb} KB of HTML (>400 KB): {url}")
        if url in ("/404.html",) or "noindex" in _robots(h):
            continue
        indexable.append(url)
        t = _get(r"<title>(.*?)</title>", h)
        d = _get(r'<meta name="description" content="([^"]*)"', h)
        c = _get(r'<link rel="canonical" href="([^"]*)"', h)
        h1 = len(re.findall(r"<h1[\s>]", h, re.I))
        if not t:
            errors.append(f"no <title>: {url}")
        else:
            titles[t].append(url)
            # Skill pages may run to 80 when the extra part is the exact owner/repo searchers type.
            lim = 80 if url.startswith("/skills/") and re.search(r"[\w.-]+/[\w.-]+", t) else 65
            if len(t) > lim:
                warnings.append(f"title {len(t)} chars (>{lim}): {url}")
        if not d:
            errors.append(f"no meta description: {url}")
        else:
            descs[d].append(url)
            if len(d) < 70:
                warnings.append(f"description {len(d)} chars (<70): {url}")
        if h1 != 1:
            errors.append(f"{h1} <h1> tags (need 1): {url}")
        if not c:
            errors.append(f"no canonical: {url}")
        elif c.rstrip("/") != (SITE + url).rstrip("/"):
            errors.append(f"canonical {c} differs from {url} (page is indexable: noindex it or fix the canonical)")
    for t, us in titles.items():
        if len(us) > 1:
            errors.append(f"duplicate title on {len(us)} pages ({', '.join(us[:3])}): {t[:70]}")
    for d, us in descs.items():
        if len(us) > 1:
            warnings.append(f"duplicate description on {len(us)} pages ({', '.join(us[:3])})")
    for url in indexable:
        if url != "/" and not (inlinks.get(url, set()) - {url}):
            warnings.append(f"no internal links point to {url}")

    # 3. Sitemaps
    in_sitemap: set[str] = set()
    for sm in dist.glob("sitemap*.xml"):
        for loc in re.findall(r"<loc>([^<]+)</loc>", sm.read_text(encoding="utf-8")):
            path = loc.replace(SITE, "") or "/"
            if path.endswith(".xml"):
                continue  # sitemap index entry
            in_sitemap.add(path)
            h = pages.get(path)
            if h is None:
                errors.append(f"sitemap lists a missing page: {path}")
            elif "noindex" in _robots(h):
                errors.append(f"sitemap lists a noindex page: {path}")
    for url in indexable:
        if url not in in_sitemap and url.endswith("/"):
            errors.append(f"indexable page missing from sitemap: {url}")

    # 4. Redirects that would hide a real page (Cloudflare applies _redirects before files)
    for src, _ in redirects:
        if "*" in src or ":" in src:
            continue
        if src in pages or (src.rstrip("/") + "/") in pages:
            errors.append(f"_redirects source is a real page, which Cloudflare would hide: {src}")
    # 5. URLs Google has indexed must stay alive: an indexable page, or a 301 (data/known-urls.json)
    kpath = dist.parent.parent / "data" / "known-urls.json"
    if kpath.exists():
        for u in json.loads(kpath.read_text())["indexed"]:
            h = pages.get(u)
            if h is not None:
                if "noindex" in _robots(h):
                    errors.append(f"indexed URL is now noindex (Google would drop it): {u}")
            elif (dist.parent.parent / "functions" / u.strip("/").split("/")[0]).is_dir():
                continue  # answered by a Pages Function (e.g. /compare/*: 410 Gone on purpose, 301 where moved)
            elif not (u in rsrc or any(u.startswith(w) for w in rwild)):
                errors.append(f"indexed URL would 404 (no page, no redirect): {u}")
    return errors, warnings


def main() -> int:
    dist = Path(sys.argv[1] if len(sys.argv) > 1 else Path(__file__).resolve().parent.parent / "site" / "dist")
    errors, warnings = audit(dist)
    for w in warnings:
        print(f"[seo-audit] warning: {w}")
    for e in errors:
        print(f"[seo-audit] ERROR: {e}")
    print(f"[seo-audit] {len(errors)} errors, {len(warnings)} warnings")
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
