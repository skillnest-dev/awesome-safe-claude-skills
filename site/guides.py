"""Hand-written SEO guides (content/guides/*.md) merged into existing pages at build time.

Each file has front matter with `url`, `title`, `description` and `h1`. The guide replaces the
page's <title>, meta description and H1, and its body is added above the footer. Internal links
to pages the site does not build are turned into plain text at the end of the build.
"""
import html
import re
from pathlib import Path

try:
    import markdown  # optional: Cloudflare's build image may not have it
except ImportError:
    markdown = None

ROOT = Path(__file__).resolve().parent.parent
GUIDE_DIR = ROOT / "content" / "guides"

CSS = ("<style>.guide{max-width:860px;margin:40px auto 24px;line-height:1.65}"
       ".guide h2{margin-top:1.6em}.guide table{border-collapse:collapse;width:100%;margin:1em 0;font-size:14px}"
       "@media(max-width:700px){.guide table{display:block;overflow-x:auto;white-space:normal}.guide td,.guide th{min-width:120px}}"
       ".guide th,.guide td{border:1px solid rgba(127,127,127,.3);padding:6px 10px;text-align:left;vertical-align:top}"
       ".guide pre{overflow-x:auto;padding:12px;border-radius:8px;background:rgba(127,127,127,.12)}"
       ".guide code{font-size:.92em}</style>")


def _parse(text: str) -> tuple[dict, str]:
    m = re.match(r"^---\n(.*?)\n---\n(.*)$", text, re.S)
    if not m:
        return {}, text
    meta = {}
    for line in m.group(1).splitlines():
        k, _, v = line.partition(":")
        v = v.strip()
        if len(v) >= 2 and v[0] == v[-1] == '"':
            v = v[1:-1]
        meta[k.strip()] = v
    return meta, m.group(2)


def load() -> dict:
    """Map output path (e.g. 'skills/impeccable/index.html') to guide data."""
    out = {}
    if not GUIDE_DIR.exists():
        return out
    for f in sorted(GUIDE_DIR.glob("*.md")):
        meta, body = _parse(f.read_text(encoding="utf-8"))
        url = meta.get("url", "")
        path = re.sub(r"^https?://[^/]+", "", url).strip("/")
        rel = (path + "/index.html") if path else "index.html"
        body = re.sub(r"^\s*# .*\n", "", body, count=1)  # page keeps one H1
        cache = f.with_suffix(".html")
        if markdown is not None:
            body_html = markdown.markdown(body, extensions=["tables", "fenced_code"])
            cache.write_text(body_html, encoding="utf-8")  # commit this so builds without markdown work
        elif cache.exists():
            body_html = cache.read_text(encoding="utf-8")
        else:
            continue
        out[rel] = {"title": meta.get("title", ""), "description": meta.get("description", ""),
                    "h1": meta.get("h1", ""), "html": body_html, "src": f.name,
                    # index: bing  -> indexable for Bing, still noindex for Google (googlebot meta)
                    "index": meta.get("index", "all"), "repo": meta.get("repo", "")}
    return out


def apply(rel: str, content: str, guides: dict) -> str:
    g = guides.get(rel.lstrip("/"))
    if not g:
        return content
    title = g["title"]
    # Searchers type the exact owner/repo (Bing + GSC, Dec 2026): add it when the hand title lacks it and it fits.
    repo = re.sub(r"^https?://github\.com/", "", (g.get("repo") or "").strip()).strip("/")
    if repo and repo.lower() not in title.lower() and len(title) + 3 + len(repo) <= 80:
        title = f"{title} | {repo}"
    t, d = html.escape(title), html.escape(g["description"])
    if t:
        content = re.sub(r"<title>.*?</title>", f"<title>{t}</title>", content, count=1, flags=re.S)
        for attr in ('property="og:title"', 'name="twitter:title"'):
            content = re.sub(rf'(<meta {attr} content=")[^"]*(")', lambda m: m.group(1) + t + m.group(2), content, count=1)
    if d:
        for attr in ('name="description"', 'property="og:description"', 'name="twitter:description"'):
            content = re.sub(rf'(<meta {attr} content=")[^"]*(")', lambda m: m.group(1) + d + m.group(2), content, count=1)
    if g["h1"]:
        content = re.sub(r"(<h1[^>]*>).*?(</h1>)", lambda m: m.group(1) + html.escape(g["h1"]) + m.group(2),
                         content, count=1, flags=re.S)
    # a page with a full guide is worth indexing (by Bing only, while a guide is marked `index: bing`)
    content = content.replace('content="noindex,follow"', 'content="index,follow,max-image-preview:large"')
    if g.get("index") == "bing" and '<meta name="googlebot"' not in content:
        content = content.replace('<meta name="robots" content="index,follow,max-image-preview:large">',
                                  '<meta name="robots" content="index,follow,max-image-preview:large">'
                                  '<meta name="googlebot" content="noindex,follow">', 1)
    section = f'{CSS}<section class="guide" id="guide">{g["html"]}</section>\n'
    inst = '<div class="section-h">Install</div>'
    if inst in content:
        # Skill page: the guide replaces the template's install block and FAQ, so the page
        # has one set of install commands and one FAQ instead of two that disagree.
        content = _cut_section(content, "FAQ")
        content = re.sub(r'<script type="application/ld\+json">\{"@context": "https://schema.org", "@type": "FAQPage".*?</script>', "", content, count=1, flags=re.S)
        i = content.index(inst)
        j = content.find('<div class="section-h">', i + len(inst))
        content = content[:i] + section + (content[j:] if j > 0 else content[i + len(inst):])
    elif '<aside class="starbar"' in content:
        content = content.replace('<aside class="starbar"', section.replace('class="guide"', 'class="wrap guide"') + '<aside class="starbar"', 1)
    elif "<footer" in content:
        content = content.replace("<footer", section.replace('class="guide"', 'class="wrap guide"') + "<footer", 1)
    faq = _faq_ld(g["html"])
    if faq and "</head>" in content:
        content = content.replace("</head>", faq + "</head>", 1)
    return content


def _cut_section(content: str, name: str) -> str:
    h = f'<div class="section-h">{name}</div>'
    i = content.find(h)
    if i < 0:
        return content
    j = content.find('<div class="section-h">', i + len(h))
    return content[:i] + content[j:] if j > 0 else content


def _faq_ld(body_html: str) -> str:
    """FAQPage JSON-LD from a guide's FAQ section (bold question, answer on the next line)."""
    k = body_html.find(">FAQ<")
    if k < 0:
        return ""
    qa = re.findall(r"<p><strong>([^<]{5,200}\?)</strong>\s*(?:<br\s*/?>)?\s*(.*?)</p>", body_html[k:], flags=re.S)
    items = [{"@type": "Question", "name": q.strip(),
              "acceptedAnswer": {"@type": "Answer", "text": re.sub(r"<[^>]+>", "", a).strip()}} for q, a in qa if a.strip()]
    if not items:
        return ""
    import json as _json
    return '<script type="application/ld+json">' + _json.dumps(
        {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": items}) + "</script>"


def unlink_missing(out_dir: Path, guides: dict) -> list[str]:
    """Turn guide links to pages that were not built into plain text. Returns the dropped links."""
    dropped = []
    for rel in guides:
        p = out_dir / rel
        if not p.exists():
            continue
        text = p.read_text(encoding="utf-8")
        head, sep, rest = text.partition('<section class="wrap guide" id="guide">')
        if not sep:
            continue
        body, sep2, tail = rest.partition("</section>")

        def fix(m):
            href = m.group(1).split("#")[0]
            target = out_dir / href.lstrip("/") / "index.html" if href.endswith("/") else out_dir / href.lstrip("/")
            if href == "/" or target.exists():
                return m.group(0)
            dropped.append(f"{rel}: {href}")
            return m.group(2)

        body = re.sub(r'<a href="(/[^"]*)">(.*?)</a>', fix, body, flags=re.S)
        p.write_text(head + sep + body + sep2 + tail, encoding="utf-8")
    return dropped


def create_missing(out_dir: Path, guides: dict, layout, esc) -> list[str]:
    """Build standalone pages for /how-to/ guides whose target page does not exist. Returns their URLs."""
    made = []
    for rel, g in guides.items():
        if not rel.startswith("how-to/") or (out_dir / rel).exists():
            continue
        url = "/" + rel[: -len("index.html")]
        body = (f'<div class="wrap" style="max-width:860px">'
                f'<div class="breadcrumb" style="margin:24px 0 8px"><a href="/">Home</a> › <a href="/how-to/">How-to guides</a></div>'
                f'<h1>{esc(g["h1"] or g["title"])}</h1></div>\n<footer-anchor></footer-anchor>')
        page = layout(title=g["title"], description=g["description"], body=body, canonical=url)
        page = page.replace("<footer-anchor></footer-anchor>", "")
        p = out_dir / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(apply(rel, page, guides), encoding="utf-8")
        made.append(url)
    return made
