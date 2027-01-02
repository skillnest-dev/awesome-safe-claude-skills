"""Static site generator — pure HTML, zero JS build step.

Reads `../data/skills.json`, writes a complete static site into `dist/`:
- index.html          — homepage with featured + browse
- skills/<slug>/      — detail page per skill
- category/<cat>/     — category index
- tag/<tag>/          — tag index
- compare/<a>-vs-<b>/ — pSEO compare pages (top N)
- sitemap.xml         — all URLs
- robots.txt          — crawl rules
- rss.xml             — feed
- data/skills.json    — mirrored for public API use

Run: `python build.py`
"""
from __future__ import annotations

import html
from collections import Counter
import itertools
import hashlib
import json
import urllib.parse
import os
import shutil
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).parent
PROJECT = ROOT.parent
DATA = PROJECT / "data" / "skills.json"
OUT = ROOT / "dist"
MIN_TAG_INDEX = 15
BADGE_HOLDERS: dict = {}  # filled in main() from data/badge-holders.json
OWN_SKILLS = {"skill-doctor", "humblebrag", "polymarket-brief", "skill-scout", "vet-skill", "skill-tidy", "skill-compare"}  # our own skills: always indexable, even with 0 stars
_ORPHAN_NOINDEX_TAGS = {'trae-work-skill', 'hermes-skills', 'qoder-skills', 'qwen-skill', 'qwen-skills', 'trae-skill', 'doubao-skill', 'doubao-skills', 'qoder-skill'}  # tags with fewer skills get noindex + stay out of sitemap (3 left ~280 thin tag pages)

SITE_NAME = os.environ.get("SITE_NAME", "SkillNest.dev")
SITE_URL = os.environ.get("SITE_URL", "https://skillnest.dev").rstrip("/")
SITE_TAGLINE = "The directory for Claude Code skills, plugins, and agents"

# Search engine verification tokens (safe to be public — they only prove ownership)
GOOGLE_VERIFY = os.environ.get("GOOGLE_VERIFY", "_tu33hAptmiDtcn1xUiAldSyNKXh0X5iY3rWDHwvHEc")
BING_VERIFY = os.environ.get("BING_VERIFY", "")
YANDEX_VERIFY = os.environ.get("YANDEX_VERIFY", "")

# Monetization — Gumroad pack (sponsored CTA across the site)
GUMROAD_URL = os.environ.get("GUMROAD_URL", "https://skillnestdev.gumroad.com/l/wapct")
GUMROAD_TITLE = "Claude Code Skills Pack"
GUMROAD_PRICE = "$19"
GUMROAD_PITCH = "6 ready-to-use Claude Code skills for tests, commits, PR write-ups, docstrings, .env files and Dockerfiles. One-time buy, free updates through Nov 2027."


def gumroad_url(placement: str) -> str:
    """Append UTM params for attribution."""
    sep = "&" if "?" in GUMROAD_URL else "?"
    return f"{GUMROAD_URL}{sep}utm_source=skillnest&utm_medium=directory&utm_campaign={placement}"
NEWSLETTER_URL = "https://zc.vg/SfJSh"  # Zoho Campaigns hosted signup form (list: SkillNest.dev Weekly)
SITE_DESC = (
    "Browse 5,000+ open-source Claude Code skills, plugins and agents by category, "
    "with GitHub stars and a one-line install command for each."
)
HOME_INTRO = (
    "SkillNest.dev indexes open-source Claude Code skills from GitHub every day. Each skill page shows what the skill does, "
    "what triggers it, how many stars its repository has and the exact command to install it. Repositories that look "
    "unsafe, such as fake installers or cookie stealers, are filtered out before they are listed."
)

CSS = """
:root{--bg:#0a0a0f;--fg:#e8eaed;--muted:#9aa0a6;--accent:#a78bfa;--card:#14141c;--border:#22222e;--chip:#1e1e2a}
*{box-sizing:border-box;margin:0;padding:0}
html{scroll-behavior:smooth}
body{font:16px/1.55 ui-sans-serif,system-ui,-apple-system,"Segoe UI",sans-serif;background:var(--bg);color:var(--fg)}
a{color:var(--accent);text-decoration:none}
a:hover{text-decoration:underline}
.wrap{max-width:1120px;margin:0 auto;padding:0 20px}
nav{background:#0a0a0f;border-bottom:1px solid var(--border);padding:16px 0;position:sticky;top:0;z-index:10;backdrop-filter:blur(8px)}
nav .wrap{display:flex;gap:22px;align-items:center}
nav .brand{font-weight:800;color:#fff;font-size:17px;display:inline-flex;align-items:center;flex:none}nav .brand img{display:block;height:30px;width:auto}
nav a{color:var(--muted);font-weight:500}
nav a:hover{color:#fff;text-decoration:none}
nav a.navhl{color:#34d399;font-weight:600;white-space:nowrap}nav a.navhl:hover{color:#6ee7b7}
nav .navl{display:flex;gap:22px;align-items:center}nav a,nav summary{white-space:nowrap}
nav .dd{position:relative}nav .dd summary{list-style:none;cursor:pointer;color:var(--muted);font-weight:500;user-select:none}
nav .dd summary::-webkit-details-marker{display:none}nav .dd>summary:after{content:" ▾";font-size:11px}nav .dd summary:hover{color:#fff}
nav .ddp{position:absolute;top:calc(100% + 14px);left:-12px;min-width:250px;background:#12121a;border:1px solid var(--border);border-radius:12px;padding:8px;box-shadow:0 12px 32px rgba(0,0,0,.55);z-index:60}
nav .ddp a{display:block;padding:8px 10px;border-radius:8px;color:#e5e7eb;font-weight:500}nav .ddp a:hover{background:rgba(127,127,127,.14);text-decoration:none}
nav .ddp .h{font-size:11px;text-transform:uppercase;letter-spacing:.06em;color:var(--muted);padding:10px 10px 4px}
nav .mcheck,nav .mm{display:none}
@media(max-width:1200px){nav .wrap,nav .navl{gap:15px}}
@media(max-width:360px){nav .brand img{height:19px!important}nav .mcheck{padding:0 9px!important;font-size:13px!important}}
@media(max-width:1060px){nav .navl,nav a.nsub,nav a.ghstar{display:none!important}
nav .mcheck{display:inline-flex;align-items:center;min-height:38px;padding:0 12px;border-radius:10px;border:1px solid #1f5f45;background:#0f2a1f;color:#34d399;font-weight:600;font-size:14px}
nav .mm{display:block}nav .mm>summary{display:flex;align-items:center;justify-content:center;width:40px;height:40px;border:1px solid var(--border);border-radius:10px;color:#fff;font-size:18px}
nav .mm>summary:after{content:none}nav .mm .ddp{left:auto;right:0;top:calc(100% + 10px);width:min(320px,calc(100vw - 24px));max-height:75vh;overflow:auto}
nav .mm .ddp a{padding:12px 12px;font-size:15px}}
.checkcta{display:flex;flex-wrap:wrap;gap:6px 14px;align-items:center;margin:14px 0 4px;padding:12px 16px;border:1px solid #1f5f45;border-radius:12px;background:#0f2a1f;font-size:15px}
.checkcta b{color:#86efac}.checkcta a{color:#34d399;font-weight:600;white-space:nowrap}
.extcta{margin:8px 2px 2px;font-size:14px;color:var(--muted);max-width:none}.extcta a{color:#34d399;font-weight:600;white-space:nowrap}
nav .spacer{flex:1}
.hero{padding:80px 0 50px}
.hero h1{font-size:clamp(32px,5vw,56px);line-height:1.08;letter-spacing:-.02em;font-weight:800;color:#fff;margin-bottom:18px}
.hero h1 span{background:linear-gradient(135deg,#7dd3fc,#a78bfa,#f472b6);-webkit-background-clip:text;background-clip:text;color:transparent}
.hero p{font-size:18px;color:var(--muted);max-width:640px;margin-bottom:28px}
.hero .stats{display:flex;gap:28px;color:var(--muted);font-size:14px;flex-wrap:wrap}
.hero .stats b{color:#fff;font-size:22px;display:block}
.search{margin:24px 0 0;display:flex;gap:10px}
.search input{flex:1;min-width:0;background:var(--card);border:1px solid var(--border);color:var(--fg);padding:14px 16px;border-radius:10px;font-size:16px}
.topics{display:flex;flex-wrap:wrap;gap:8px;margin:14px 0 22px}.topics a{background:var(--card);border:1px solid var(--border);border-radius:20px;padding:6px 12px;font-size:14px;color:var(--fg)}.topics a:hover{border-color:var(--accent);text-decoration:none}
.m-only{display:none}
.long h2{margin:30px 0 10px;line-height:1.3}.long h3{margin:20px 0 6px;color:#fff;font-size:17px}.long table th,.long table td{border:1px solid var(--border);padding:8px 10px;text-align:left;vertical-align:top}.long ul,.long ol{margin:8px 0 14px 20px}
.search input:focus{outline:none;border-color:var(--accent)}
section{padding:40px 0}
h2{font-size:28px;font-weight:700;color:#fff;margin-bottom:20px;letter-spacing:-.01em}
.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(280px,1fr));gap:16px}
.card{background:var(--card);border:1px solid var(--border);border-radius:12px;padding:20px;transition:border-color .15s,transform .15s}
.card:hover{border-color:var(--accent);transform:translateY(-2px)}
.card h3{font-size:17px;color:#fff;margin-bottom:6px;font-weight:600}
.card h3 a{color:inherit}
.card h3 a:hover{color:var(--accent);text-decoration:none}
.card p{color:var(--muted);font-size:14px;margin-bottom:12px;min-height:40px}
.card .meta{display:flex;gap:12px;font-size:12px;color:var(--muted);align-items:center;flex-wrap:wrap}
.chip{display:inline-block;padding:3px 10px;background:var(--chip);border-radius:20px;font-size:12px;color:var(--muted)}
.chip.featured{background:#3a2c56;color:#c8b3ff}
.breadcrumb{color:var(--muted);font-size:13px;margin-bottom:16px}
.breadcrumb a{color:var(--muted)}
.breadcrumb a:hover{color:var(--accent);text-decoration:none}
.detail{display:grid;grid-template-columns:1fr 280px;gap:40px;padding:40px 0}
@media(max-width:800px){.detail{grid-template-columns:1fr}}
@media(max-width:800px){.m-only{display:flex}}

@media(max-width:700px){.detail h1{font-size:30px;line-height:1.2}nav{padding:10px 0;position:relative}.card p{min-height:0}.topics{flex-wrap:nowrap;overflow-x:auto;scrollbar-width:none;margin-right:-20px;padding-right:20px}.topics::-webkit-scrollbar{display:none}.topics a{flex:none}nav .wrap{gap:10px}nav .brand{font-size:16px}nav .brand img{height:24px}.hero h1{font-size:30px}.search button{font-size:12px!important;padding:0 10px!important}.hero{padding:36px 0 28px}.hero p{font-size:16px}section{padding:28px 0}h2{font-size:23px}.card{padding:16px}.card h3 a,.tags a,footer a{display:inline-block;padding:3px 0}.detail>*,.grid>*{min-width:0}pre,code{max-width:100%}pre{overflow-x:auto}p,li,h1,h2,h3,.crumbs{overflow-wrap:anywhere}table{display:block;overflow-x:auto}}
.detail h1{font-size:40px;color:#fff;margin-bottom:10px;letter-spacing:-.02em}
.detail .short{font-size:18px;color:var(--muted);margin-bottom:28px}
.detail .long{font-size:16px;color:var(--fg);line-height:1.7;margin-bottom:28px}
.detail .section-h{font-size:14px;color:var(--muted);text-transform:uppercase;letter-spacing:.06em;margin:28px 0 10px;font-weight:600}
.detail code{background:var(--card);padding:2px 6px;border-radius:4px;font-size:14px;color:#f472b6}
.detail pre{background:var(--card);padding:16px;border-radius:8px;overflow-x:auto;border:1px solid var(--border);margin:8px 0}
.detail pre code{background:none;padding:0;color:var(--fg)}
.sidebar{background:var(--card);border:1px solid var(--border);border-radius:12px;padding:20px;height:fit-content;position:sticky;top:80px}
.sidebar .row{display:flex;justify-content:space-between;padding:8px 0;font-size:14px;border-bottom:1px solid var(--border)}
.sidebar .row:last-child{border-bottom:none}
.detail>*,.grid>*{min-width:0}.detail pre{max-width:100%}blockquote,.long,.short{overflow-wrap:anywhere}
.inst{margin:10px 0 18px}.inst-h{display:flex;gap:10px;align-items:center;justify-content:space-between;font-size:14px;color:#fff}
.sidebar .row span:first-child{color:var(--muted)}
.sidebar .row span:last-child{color:#fff;font-weight:500}
.sidebar .cta{display:block;background:#fff;color:#000;padding:12px 16px;border-radius:8px;font-weight:600;margin-top:16px;text-align:center;font-size:14px}
.sidebar .cta:hover{background:#eee;text-decoration:none}
.related{margin-top:48px}
.rel-list{columns:2;padding-left:18px;line-height:1.9}
.qa{margin:14px 0 6px;padding:14px 16px;border-left:4px solid #a78bfa;background:rgba(167,139,250,.08);border-radius:8px}
.qa h2{font-size:18px;margin:0 0 8px}.qa p{margin:6px 0}.qa pre{overflow-x:auto;padding:10px;border-radius:6px;background:rgba(127,127,127,.15);margin:8px 0}
.qa .qa-src{font-size:13px;color:var(--muted);margin-top:8px}
.qa .qa-scan{font-size:15px;line-height:1.55;margin:0 0 4px}
footer{border-top:1px solid var(--border);padding:40px 0;color:var(--muted);font-size:14px}
.starbar{margin-top:60px;border-top:1px solid var(--border);background:#14101f;padding:22px 0}.starbar .wrap{display:flex;gap:12px 24px;align-items:center;justify-content:space-between;flex-wrap:wrap}.starbar .nl{margin-top:14px;padding-top:14px;border-top:1px solid #2a2340}.starbar p{margin:0;color:#c3c7cd;max-width:70ch}.starbar b{color:#fff}.starbar a,nav a.ghstar{display:inline-flex;align-items:center;min-height:40px;padding:0 14px;border-radius:10px;font-weight:600;text-decoration:none}.starbar a{background:#a78bfa;color:#14101f}.starbar a:hover{background:#c4b5fd}nav a.ghstar{white-space:nowrap;border:1px solid #a78bfa;color:#e9e3ff}nav a.ghstar:hover{background:#a78bfa;color:#14101f}
footer .wrap{display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:16px}
.tag-cloud{display:flex;flex-wrap:wrap;gap:8px}
.tag-cloud a{display:inline-block;padding:6px 12px;background:var(--card);border:1px solid var(--border);border-radius:20px;font-size:13px;color:var(--muted)}
.tag-cloud a:hover{color:#fff;border-color:var(--accent);text-decoration:none;background:var(--chip)}
.promo{background:linear-gradient(135deg,#1e1033,#2a1a4a);border:1px solid #4a2e7a;border-radius:14px;padding:28px;margin:28px 0;display:flex;align-items:center;gap:24px;flex-wrap:wrap}
.promo .body{flex:1;min-width:260px}
.promo .tag{display:inline-block;padding:3px 10px;background:#4a2e7a;color:#d6c3ff;border-radius:20px;font-size:11px;font-weight:600;letter-spacing:.06em;text-transform:uppercase;margin-bottom:10px}
.promo h3{font-size:20px;color:#fff;margin-bottom:6px;font-weight:700}
.promo p{color:#b8a8d8;font-size:14px;margin:0}
.promo .btn{display:inline-block;background:#fff;color:#000;padding:12px 24px;border-radius:10px;font-weight:700;white-space:nowrap}
.promo .btn:hover{background:#eee;text-decoration:none}
.promo .btn b{color:#000;margin-left:6px}
.promo.compact{padding:18px;margin:16px 0;flex-direction:column;align-items:flex-start;text-align:left}
.promo.compact .btn{width:100%;text-align:center;margin-top:12px}


.bcmp{width:100%;border-collapse:collapse;font-size:14px}.bcmp th,.bcmp td{padding:7px 8px;border-bottom:1px solid #22222d;text-align:left}.bcmp th{color:var(--muted);font-weight:600;font-size:12px}.bcmp td:first-child{color:var(--muted)}
.cmp th,.cmp td{padding:7px 8px;border-bottom:1px solid #22222d;text-align:center;white-space:nowrap}.cmp td:first-child,.cmp th:first-child{text-align:left;white-space:normal}.cmp th{color:var(--muted);font-weight:600;font-size:12px}
/* badge-box: per-skill README snippet UI (added for author outreach) */
.badge-box{background:var(--card);border:1px solid #22222d;border-radius:8px;padding:16px 18px;margin:24px 0 8px}
.badge-box p{margin:0 0 10px}
.badge-box .muted{color:var(--muted);font-size:13px;margin-top:12px}
.badge-box .snippet{margin:14px 0 8px}
.badge-box .snippet label{display:block;font-weight:600;font-size:11px;text-transform:uppercase;letter-spacing:.06em;color:var(--muted);margin-bottom:6px}
.badge-box .snippet pre{background:#0a0a0f;border:1px solid #22222d;border-radius:6px;padding:10px 12px;margin:0 0 8px;overflow-x:auto;font-size:12.5px;line-height:1.5}
.badge-box .snippet code{display:block;white-space:pre;font-family:ui-monospace,SFMono-Regular,Menlo,Consolas,monospace;color:var(--fg);background:transparent;padding:0}
.badge-box .copy-btn{background:transparent;color:var(--accent);border:1px solid #333340;border-radius:5px;padding:5px 12px;font-size:12px;font-weight:600;cursor:pointer;transition:background .15s,border-color .15s}
.badge-box .copy-btn:hover{background:#1a1a24;border-color:var(--accent)}

.featured{color:var(--muted);font-size:14px;margin:4px 0 16px}.featured a{color:var(--accent);text-decoration:none}.featured a:hover{text-decoration:underline}

.cmp-scroll{overflow-x:auto}.cmp-table{width:100%;border-collapse:collapse;margin:8px 0 20px;font-size:14px}.cmp-table th,.cmp-table td{border:1px solid #22222d;padding:8px 10px;text-align:left;vertical-align:top}.cmp-table tr th:first-child{color:var(--muted);font-weight:500;width:22%}.cmp-verdict{margin:6px 0 18px;padding-left:20px}.cmp-verdict li{margin:4px 0}.cmp pre{background:#0a0a0f;border:1px solid #22222d;border-radius:6px;padding:10px 12px;overflow-x:auto}
"""


def esc(s: str | None) -> str:
    return html.escape(s or "", quote=True)


ISSUES_URL = "https://github.com/skillnest-dev/awesome-safe-claude-skills/issues/new"
FEEDBACK_URL = ISSUES_URL + "?" + urllib.parse.urlencode({
    "title": "Feedback: ",
    "body": "What happened, or what would you like to see on SkillNest.dev?\n\n\nPage (if any): \n"})


def report_url(s: dict) -> str:
    """Prefilled GitHub issue for a problem with one skill's listing or scan result."""
    r = s.get("safety") or {}
    body = (f"Skill: {s.get('name') or s['slug']}\nPage: {SITE_URL}/skills/{s['slug']}/\nRepository: {s.get('repo_url') or ''}\n"
            f"Scan result: {r.get('verdict') or 'not scanned'} ({r.get('scanned_at') or 'n/a'})\n\n"
            "What is wrong? (a finding that is a false positive, wrong description, wrong install command, the skill moved...)\n\n")
    return ISSUES_URL + "?" + urllib.parse.urlencode({"title": f"[{s['slug']}] Listing or scan problem", "body": body})


NAV_TOOLS = ('<div class="h">Skill tools</div>'
             '<a href="/tools/skill-md-validator/">SKILL.md validator</a>'
             '<a href="/safety/">Safety scan results</a>'
             '<a href="/packs/">Skill packs</a>'
             '<a href="/tools/skillnest-extension/">Chrome extension</a>'
             '<a href="/badge/">Safety badge for authors</a>'
             '<div class="h">Other tools</div>'
             '<a href="/tools/markdown-viewer/">Markdown viewer</a>'
             '<a href="/tools/llm-cost-calculator/">LLM cost calculator</a>'
             '<a href="/tools/pagesnap/">PageSnap</a>'
             '<div class="h">Help</div>'
             f'<a href="{FEEDBACK_URL}" rel="noopener">Send feedback or report a bug</a>')


def layout(title: str, description: str, body: str, canonical: str, extra_head: str = "", noindex: bool = False) -> str:
    _d = " ".join(description.split())
    if len(_d) > 155:  # end on a full sentence if possible, else a whole word, never half a word
        _cut = _d[:155]
        _end = _cut.rfind(". ")
        _d = _cut[:_end + 1] if _end >= 100 else _d[:154].rsplit(" ", 1)[0].rstrip(",;:-—") + "…"
    desc = esc(_d)
    canon = f"{SITE_URL}{canonical}"
    robots_val = "noindex,follow" if noindex else "index,follow,max-image-preview:large"
    year = datetime.now().year
    verify_tags = []
    if GOOGLE_VERIFY:
        verify_tags.append(f'<meta name="google-site-verification" content="{esc(GOOGLE_VERIFY)}">')
    if BING_VERIFY:
        verify_tags.append(f'<meta name="msvalidate.01" content="{esc(BING_VERIFY)}">')
    if YANDEX_VERIFY:
        verify_tags.append(f'<meta name="yandex-verification" content="{esc(YANDEX_VERIFY)}">')
    verify_html = "\n".join(verify_tags)
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{desc}">
<link rel="canonical" href="{canon}">
<meta name="robots" content="{robots_val}">
{verify_html}
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{desc}">
<meta property="og:url" content="{canon}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="{SITE_NAME}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{esc(title)}">
<meta name="twitter:description" content="{desc}">
<meta property="og:image" content="{SITE_URL}/og.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="SkillNest.dev, a directory of open-source Claude Code skills">
<meta name="twitter:image" content="{SITE_URL}/og.png">
<meta name="theme-color" content="#0a0a0f">
<link rel="icon" type="image/svg+xml" href="/favicon.svg">
<link rel="icon" type="image/png" sizes="48x48" href="/favicon-48.png">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<link rel="alternate" type="application/rss+xml" title="New Claude Code skills" href="/new/feed.xml">
<style>{CSS}</style>
{extra_head}
<script>(function(w,d,s,l,i){{w[l]=w[l]||[];w[l].push({{'gtm.start':new Date().getTime(),event:'gtm.js'}});var f=d.getElementsByTagName(s)[0],j=d.createElement(s),dl=l!='dataLayer'?'&l='+l:'';j.async=true;j.src='https://www.googletagmanager.com/gtm.js?id='+i+dl;f.parentNode.insertBefore(j,f);}})(window,document,'script','dataLayer','GTM-NV5B9DJX');</script>
</head>
<body>
<nav><div class="wrap">
<a class="brand" href="/"><img src="/logo-nav.svg" alt="{SITE_NAME}" width="145" height="30"></a>
<div class="navl">
<a href="/category/development/">Categories</a>
<a class="navhl" href="/tools/skill-safety-checker/">✓ Safety checker</a>
<a href="/best/">Best skills</a>
<a href="/new/">New</a>
<a href="/blog/">Blog</a>
<details class="dd"><summary>Tools</summary><div class="ddp">{NAV_TOOLS}</div></details>
</div>
<div class="spacer"></div>
<a class="nsub" href="/submit/">Submit a skill</a>
<a class="ghstar" href="https://github.com/skillnest-dev/awesome-safe-claude-skills" rel="noopener">★ Star on GitHub</a>
<a class="mcheck" href="/tools/skill-safety-checker/">✓ Check a skill</a>
<details class="dd mm"><summary aria-label="Menu">☰</summary><div class="ddp"><a href="/category/development/">Categories</a><a href="/best/">Best skills</a><a href="/new/">New skills</a><a href="/blog/">Blog</a><a href="/submit/">Submit a skill</a>{NAV_TOOLS}<a href="https://github.com/skillnest-dev/awesome-safe-claude-skills" rel="noopener">★ Star on GitHub</a></div></details>
</div></nav>
<script>document.addEventListener("click",function(e){{document.querySelectorAll("nav details[open]").forEach(function(d){{if(!d.contains(e.target))d.removeAttribute("open");}});}});document.addEventListener("keydown",function(e){{if(e.key==="Escape")document.querySelectorAll("nav details[open]").forEach(function(d){{d.removeAttribute("open");}});}});</script>
{body}
<aside class="starbar"><div class="wrap"><p><b>The safety-scanned skill list is open source.</b> Every week it keeps the best Claude Code skills and drops the risky ones.</p><a href="https://github.com/skillnest-dev/awesome-safe-claude-skills" rel="noopener">★ Star it on GitHub</a></div><div class="wrap nl"><p><b>SkillNest.dev Weekly:</b> one email a week with new Claude Code skills that passed our safety scan. Free, unsubscribe in one click.</p><a href="https://zc.vg/SfJSh" rel="noopener" target="_blank" data-nl="footer">✉ Get the weekly email</a></div></aside>
<footer><div class="wrap">
<div>© {year} {SITE_NAME} · Community directory, not affiliated with Anthropic</div>
<div><a href="/how-to/">How-to guides</a> · <a href="/rising/">Rising skills</a> · <a href="/about/">About</a> · <a href="/about/#contact">Contact</a> · <a href="/privacy/">Privacy</a> · <a href="/safety/">Safety scan</a> · <a href="/safety/changes/">Safety changes</a> · <a href="/alternatives/">Directories compared</a> · <a href="/is-it-safe/">Is it safe?</a> · <a href="/tools/skill-scan-action/">GitHub Action</a> · <a href="/teams/">For teams</a> · <a href="/plugins/">Plugin marketplaces</a> · <a href="/state-of-agent-skills-2027/">State of Agent Skills 2027</a> · <a href="/reports/">Monthly security reports</a> · <a href="/starter-pack/">Starter pack</a> · <a href="/tools/skill-safety-checker/">Check any skill</a> · <a href="/tools/skillnest-extension/">Chrome extension</a> · <a href="/tools/skillnest-mcp/">MCP server</a> · <a href="/tools/json-to-yaml/">JSON to YAML</a> · <a href="/tools/csv-to-json/">CSV to JSON</a> · <a href="/tools/token-counter/">Token counter</a> · <a href="/badge/">Badge for authors</a> · <a href="/tools/pagesnap/">PageSnap</a> · <a href="/api/">API</a> · <a href="/sitemap.xml">Sitemap</a> · <a href="/rss.xml">RSS</a> · <a href="{FEEDBACK_URL}" rel="noopener">Feedback</a></div>
</div></footer>
{COPY_JS}
{SLASH_JS}
</body>
</html>
"""


def shared_n(s: dict) -> int:
    """How many skills share this listing's GitHub stars (collection repo or several listings on one repo)."""
    return max(int((s.get("meta") or {}).get("skill_count") or 0), int(s.get("repo_listings") or 0))


def shared_note(s: dict) -> str:
    n = shared_n(s)
    if n <= 1:
        return ""
    return (f'<p style="font-size:13px;color:var(--muted);margin:6px 0 0">The {fmt_stars(s.get("stars"))} stars belong to the whole '
            f'repository, which holds {n} skills, not to this skill alone. Compare skills by what triggers them below.</p>')


def skill_card(s: dict) -> str:
    featured = '<span class="chip featured">★ Featured</span>' if s.get("featured") else ""
    has_scripts = bool((s.get("meta") or {}).get("has_scripts"))
    scripts_chip = '<span class="chip" title="Includes scripts — inspect source before installing">has scripts</span>' if has_scripts else ""
    if (s.get("meta") or {}).get("has_marketplace"):
        scripts_chip += '<span class="chip" title="Installs with /plugin install in Claude Code" style="color:#c4b5fd">&#9670; plugin</span>'

    repo_url = s.get("repo_url") or ""
    gh_link = f'<a href="{esc(repo_url)}" rel="noopener" aria-label="{esc(s["name"])} on GitHub" style="margin-left:8px;font-size:12px;opacity:.85">GitHub &rarr;</a>' if repo_url else ""
    return f"""<article class="card">
<h3><a href="/skills/{esc(s['slug'])}/">{esc(s['name'])}</a></h3>
<p>{esc(s.get('short_description', ''))}</p>
<div class="meta">
  <span class="chip">{esc(s.get('category', 'other'))}</span>
  <span{' title="Stars for the whole repository, shared by every skill in it"' if shared_n(s) > 1 else ''}>{fmt_stars(s.get('stars'))} ★{' repo' if shared_n(s) > 1 else ''}</span>
  <span>by {esc(s['author'])}</span>
  {featured}
  {scripts_chip}
  {SV.chip(s)}
</div>
<div style="margin-top:10px;display:flex;align-items:center;flex-wrap:wrap;gap:4px">
<button type="button" data-cmd="{esc(install_cmd(s))}" style="font-size:12px;padding:4px 10px;border-radius:6px;border:1px solid rgba(127,127,127,.45);background:transparent;color:inherit;cursor:pointer">Copy install command</button>
{gh_link}
</div>
</article>"""


def jsonld_software_app(s: dict) -> str:
    data = {
        "@context": "https://schema.org",
        "@type": "SoftwareApplication",
        "name": s["name"],
        "url": f"{SITE_URL}/skills/{s['slug']}/",
        "description": (QUICK_ANSWERS.get(s["slug"]) or {}).get("desc") or s.get("long_description") or s.get("short_description", ""),
        "applicationCategory": "DeveloperApplication",
        "operatingSystem": "Cross-platform",
        "author": {"@type": "Person", "name": s["author"], "url": s.get("author_url")},
        "offers": {"@type": "Offer", "price": "0", "priceCurrency": "USD"},
    }
    if s.get("repo_url"):
        data["downloadUrl"] = s["repo_url"]
    m = s.get("meta") or {}
    if m.get("license") and m["license"] != "Other":
        data["license"] = f"https://spdx.org/licenses/{m['license']}.html"
    if m.get("pushed_at"):
        data["dateModified"] = m["pushed_at"]
    return f'<script type="application/ld+json">{json.dumps(data, ensure_ascii=False)}</script>'

def promo_block_full() -> str:
    return ""  # Dec 2026: self-promo boxes removed from every page (quality signal)
    return f"""<a class="promo" href="{esc(gumroad_url('home'))}" target="_blank" rel="noopener sponsored" style="text-decoration:none">
<div class="body">
<span class="tag">Sponsored</span>
<h3>{esc(GUMROAD_TITLE)} — {esc(GUMROAD_PRICE)}</h3>
<p>{esc(GUMROAD_PITCH)}</p>
</div>
<span class="btn">Get the pack<b>→</b></span>
</a>"""


def promo_block_compact() -> str:
    return ""  # Dec 2026: self-promo boxes removed from every page (quality signal)
    return f"""<a class="promo compact" href="{esc(gumroad_url('skill-sidebar'))}" target="_blank" rel="noopener sponsored" style="text-decoration:none">
<span class="tag">Sponsored</span>
<h3 style="font-size:16px">Need the full pack?</h3>
<p>6 dev skills that auto-trigger in Claude Code. {esc(GUMROAD_PRICE)}.</p>
<span class="btn">View on Gumroad →</span>
</a>"""


HOME_TOPICS = [("seo", "SEO"), ("design", "Design"), ("video", "Video"), ("writing", "Writing"), ("marketing", "Marketing"),
               ("python", "Python"), ("react", "React"), ("research", "Research"), ("security", "Security"), ("testing", "Testing"),
               ("documents", "Docs & PDFs"), ("presentations", "Slides"), ("token-usage", "Save tokens"),
               ("finance", "Finance"), ("mcp", "MCP")]


def skill_of_day_html(skills: list[dict]) -> str:
    """A different safe pick each day, chosen in the browser so it changes without a rebuild."""
    pool = [s for s in skills if not s.get("thin") and (s.get("safety") or {}).get("verdict") == "low"
            and (s.get("stars") or 0) >= 100 and len(s.get("short_description") or "") >= 40
            and _re.search(r"[A-Za-z]{4}", s.get("short_description") or "")
            and not _re.search(r"[\u3040-\u30ff\u4e00-\u9fff\uac00-\ud7af]", s.get("short_description") or "")]
    pool.sort(key=lambda s: s["slug"])
    if len(pool) < 7:
        return ""
    data = json.dumps([[s["slug"], s.get("name") or s["slug"], (s.get("short_description") or "")[:160], s.get("stars") or 0,
                        bool((s.get("safety") or {}).get("has_code"))] for s in pool], ensure_ascii=False).replace("</", "<\\/")
    return ('<section style="padding-top:0"><h2>Skill of the day <span style="font-size:15px;color:var(--muted);font-weight:400">'
            'a different Low-risk skill every day</span></h2><div id="sotd" class="card" style="max-width:720px"></div>'
            '<script>(function(){var d=' + data + ';var day=Math.floor(Date.now()/864e5);var i=(day*2654435761>>>0)%d.length,s=d[i];'
            'function e(x){return String(x).replace(/[&<>"\']/g,function(c){return {"&":"&amp;","<":"&lt;",">":"&gt;",\'"\':"&quot;","\'":"&#39;"}[c];});}'
            'var st=s[3]>=1000?(Math.round(s[3]/100)/10)+"k":s[3];'
            'document.getElementById("sotd").innerHTML="<h3><a href=\\"/skills/"+e(s[0])+"/\\">"+e(s[1])+"</a></h3><p>"+e(s[2])+"</p><div class=\\"meta\\"><span class=\\"chip\\">Low risk</span><span>"+st+" \\u2605</span><span>"+(s[4]?"runs scripts":"instructions only")+"</span><a href=\\"/skills/"+e(s[0])+"/#install\\">Install \\u2192</a></div>";})();</script>'
            '<noscript><p><a href="/best/">Browse the best skills by topic</a></p></noscript></section>')


def home_packs_html(skills: list[dict]) -> str:
    ps = packs_for(skills)
    if not ps:
        return ""
    links = "".join(f'<a href="/packs/{p["slug"]}/">{esc(p["title"].replace(" Pack", ""))} <span style="opacity:.6">· {len(p["rows"])}</span></a>' for p in ps)
    return ('<section style="padding-top:0"><h2>Skill packs <span style="font-size:15px;color:var(--muted);font-weight:400">'
            'hand-picked, all Low risk, one install script</span></h2>'
            f'<div class="topics">{links}<a href="/packs/">All packs →</a></div></section>')


def leaderboard_html(skills: list[dict]) -> str:
    import quality as _Q
    """Homepage leaderboard right under the hero, like skills.sh and Skills Directory: ranked lists in tabs
    (CSS only, no JS), each row with the safety verdict and a copy-install button. Only skills with a page."""
    live = [s for s in skills if not s.get("thin")]

    def one_per_repo(rows):
        out, seen = [], set()
        for s in rows:
            k = _repo_key(s)
            if k in seen:
                continue
            seen.add(k)
            out.append(s)
        return out

    tabs = [
        ("lb-inst", "Most installed", one_per_repo(sorted([s for s in live if total_installs(s)], key=lambda s: -total_installs(s)))[:15],
         lambda s: _short_n(total_installs(s)) + " installs"),
        ("lb-stars", "Top starred", one_per_repo(sorted(live, key=lambda s: -(s.get("stars") or 0)))[:15],
         lambda s: fmt_stars(s.get("stars")) + " \u2605"),
        ("lb-safe", "Top Low risk", one_per_repo(sorted([s for s in live if (s.get("safety") or {}).get("verdict") == "low"], key=lambda s: -(s.get("stars") or 0)))[:15],
         lambda s: fmt_stars(s.get("stars")) + " \u2605"),
        ("lb-light", "Lightest", one_per_repo(sorted([s for s in live if (s.get("safety") or {}).get("verdict") == "low" and 0 < _Q.tokens(s) <= 70 and (s.get("stars") or 0) >= 50],
                                                       key=lambda s: -(s.get("stars") or 0)))[:15],
         lambda s: f"~{_Q.tokens(s)} tokens"),
    ]
    tabs = [x for x in tabs if len(x[2]) >= 5]
    if not tabs:
        return ""
    radios = "".join(f'<input type="radio" name="lb" id="{tid}"{" checked" if i == 0 else ""}>' for i, (tid, *_r) in enumerate(tabs))
    labels = "".join(f'<label for="{tid}">{esc(lbl)}</label>' for tid, lbl, *_r in tabs)
    panels = []
    for tid, _lbl, rows, metric in tabs:
        lis = []
        for i, s in enumerate(rows, 1):
            cmd = install_cmd(s)
            lis.append(
                f'<li><span class="lb-n">{i}</span><span class="lb-main"><a href="/skills/{esc(s["slug"])}/">{esc(s.get("name") or s["slug"])}</a>'
                f'<span class="lb-sub">{esc(s.get("author") or "")}</span></span>'
                f'<span class="lb-risk">{SV.chip(s)}</span><span class="lb-m">{esc(metric(s))}</span>'
                f'<button type="button" class="lb-copy" data-cmd="{esc(cmd)}" aria-label="Copy install command for {esc(s.get("name") or s["slug"])}">Copy install</button></li>')
        panels.append(f'<ol class="lb-p" data-for="{tid}">{"".join(lis)}</ol>')
    css_show = ",".join(f'#{tid}:checked~.lb-panels [data-for="{tid}"]' for tid, *_r in tabs)
    css_on = ",".join(f'#{tid}:checked~.lb-tabs label[for="{tid}"]' for tid, *_r in tabs)
    return f"""<style>
.lb{{margin:8px 0 0}}.lb>input{{position:absolute;opacity:0;pointer-events:none}}
.lb-tabs{{display:flex;gap:6px;flex-wrap:wrap;margin:0 0 10px}}.lb-tabs label{{padding:7px 14px;border-radius:999px;border:1px solid var(--border);font-size:14px;cursor:pointer;color:var(--muted)}}
{css_on}{{background:#fff;color:#000;border-color:#fff}}
.lb-p{{display:none;list-style:none;margin:0;padding:0;border:1px solid var(--border);border-radius:14px;overflow:hidden}}{css_show}{{display:block}}
.lb-p li{{display:flex;align-items:center;gap:12px;padding:11px 14px;border-top:1px solid var(--border);font-size:15px}}.lb-p li:first-child{{border-top:0}}
.lb-n{{width:22px;color:var(--muted);font-variant-numeric:tabular-nums;text-align:right;flex:none}}
.lb-main{{flex:1;min-width:0;display:flex;flex-direction:column}}.lb-main a{{font-weight:600;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}}
.lb-sub{{font-size:12.5px;color:var(--muted)}}.lb-m{{color:var(--muted);font-size:13.5px;white-space:nowrap;font-variant-numeric:tabular-nums}}
.lb-copy{{font-size:12px;padding:5px 10px;border-radius:6px;border:1px solid rgba(127,127,127,.45);background:transparent;color:inherit;cursor:pointer;white-space:nowrap}}
@media(max-width:640px){{.lb-risk,.lb-copy{{display:none}}.lb-p li{{padding:10px 12px;gap:10px}}}}
</style>
<section style="padding-top:8px"><h2>Skills leaderboard <span style="font-size:15px;color:var(--muted);font-weight:400">one skill per repo · safety-scanned · <a href="/rising/">rising skills</a></span></h2>
<div class="lb">{radios}<div class="lb-tabs" role="tablist">{labels}</div><div class="lb-panels">{"".join(panels)}</div></div>
<p style="font-size:13px;color:var(--muted);margin-top:8px">Installs are counts from skills.sh, rounded; stars are for the whole repository.</p>
</section>"""


HOME_GUIDE_ORDER = ["design", "seo", "marketing", "video", "python", "writing"]  # most-read /best/ guides (Cloudflare, Dec 2026)


def home_guides_html(skills: list[dict]) -> str:
    """Most-read topic guides with their top picks, so a first visit has an obvious next click."""
    by = {b: (lb, its) for b, lb, its in best_pages(skills)}
    cards = []
    for b in HOME_GUIDE_ORDER:
        if b not in by:
            continue
        lb, its = by[b]
        picks = "".join(f'<li><a href="/skills/{esc(x["slug"])}/">{esc(x["name"])}</a> <span style="color:var(--muted);font-size:12px">{fmt_stars(x.get("stars"))} ★</span></li>' for x in its[:3])
        cards.append(f'<article class="card"><h3><a href="/best/{b}/">Best {esc(lb)} skills</a></h3>'
                     f'<ol style="margin:6px 0 8px 18px;padding:0;font-size:14px">{picks}</ol>'
                     f'<a href="/best/{b}/" style="font-size:13px">See all {len(its)} compared &rarr;</a></article>')
    if not cards:
        return ""
    return f'<section><h2>Most-read guides</h2><div class="grid">{"".join(cards)}</div></section>'


def render_home(skills: list[dict]) -> str:
    featured = [s for s in skills if s.get("featured")][:6]
    featured_slugs = {s["slug"] for s in featured}
    all_skills = [s for s in sorted(skills, key=lambda x: -(x.get("stars") or 0)) if s["slug"] not in featured_slugs][:30]
    categories = sorted({s.get("category", "other") for s in skills})
    tags = sorted({t for s in skills for t in (s.get("tags") or [])})

    featured_html = "\n".join(skill_card(s) for s in featured)
    all_html = "\n".join(skill_card(s) for s in all_skills)
    cats_html = " ".join(
        f'<a href="/category/{esc(c)}/">{esc(c.replace("-", " ").title())}</a>'
        for c in categories
    )
    tags_html = " ".join(f'<a href="/tag/{esc(t)}/">{esc(t)}</a>' for t in [t for t, _n in Counter(t for s in skills for t in (s.get("tags") or [])).most_common(400) if t in PILLAR_TAGS][:40])

    _repo = esc("Listed repositories")
    _cmd_txt = ""
    _one_liner_risk = ("curl " in _cmd_txt or "wget " in _cmd_txt) and ("| sh" in _cmd_txt or "| bash" in _cmd_txt)
    _install_note = "Flags one-line remote shell pipe in install command — inspect before running." if _one_liner_risk else "Standard repository/folder install flow; inspect scripts before running."
    safety_html = (
        '<div class="section-h">Safety &amp; trust check</div>'
        '<ul>'
        f'<li><strong>Source:</strong> {_repo}</li>'
        '<li><strong>Automated guard:</strong> Passed blocklist check (no known cookie-stealer or blocked repo patterns).</li>'
        f'<li><strong>Install flow:</strong> {esc(_install_note)}</li>'
        '</ul>'
    )
    body = f"""<div class="wrap">
<section class="hero">
<h1>Every Claude Code skill,<br><span>one search away.</span></h1>
{search_html()}
<div class="checkcta"><b>Found a skill on GitHub or skills.sh?</b><span>Paste its link and see what it runs on your machine before you install it.</span><a href="/tools/skill-safety-checker/">Check if it's safe →</a></div>
<div class="extcta">Browse skills on GitHub? The free Chrome extension shows the safety result right on the repo page. <a href="https://chromewebstore.google.com/detail/fbkoglodbbajpplofjdllhemakagndpk?utm_source=skillnest&amp;utm_medium=home&amp;utm_campaign=extension" rel="noopener">Add to Chrome →</a></div>
<div class="topics" aria-label="Best skills by topic">{"".join(f'<a href="/best/{t}/">{lbl}</a>' for t, lbl in HOME_TOPICS)}<a href="/best/">All topics →</a></div>
<p>{esc(HOME_INTRO)}</p>
<div class="stats">
<div><b>{len(skills)}</b>skills indexed</div>
<div><b>{len(categories)}</b>categories</div>
<div><b>{len(tags)}</b>tags</div>
</div>
<p style="margin-top:18px;font-size:15px">The weekly safety-checked list is open source: <a href="https://github.com/skillnest-dev/awesome-safe-claude-skills" rel="noopener">star it on GitHub</a>. Skill author? Get the free <a href="/badge/">safety badge</a>.</p>
</section>

{home_guides_html(skills)}

{leaderboard_html(skills)}

<section>
<h2>Free skills from SkillNest.dev <span style="font-size:15px;color:var(--muted);font-weight:400">read-only, MIT licensed, no tracking</span></h2>
<div class="grid">
<article class="card"><h3><a href="/skills/vet-skill/">vet-skill</a></h3><p>Ask Claude "is this skill safe?" before you install it. Every finding comes with its file and line.</p></article>
<article class="card"><h3><a href="/skills/skill-tidy/">skill-tidy</a></h3><p>Finds overlapping, broken or vague skills you already have, and what they cost in context.</p></article>
<article class="card"><h3><a href="/skills/skill-compare/">skill-compare</a></h3><p>Two skills that do the same job? Compare them on safety, permissions, hooks and maintenance.</p></article>
</div>
<p style="font-size:14px;color:var(--muted);margin-top:10px">Install all three in Claude Code: <code>/plugin marketplace add skillnest-dev/awesome-safe-claude-skills</code></p>
</section>

{home_packs_html(skills)}

{skill_of_day_html(skills)}

<section>
<h2>Featured</h2>
<div class="grid">{featured_html}</div>
</section>

{promo_block_full()}

{new_home(skills)}

<section>
<h2>From the blog</h2>
<div class="tag-cloud">{blog_cloud()}</div>
</section>

<section>
<h2>Guides</h2>
<div class="tag-cloud">{guides_cloud(skills)}</div>
</section>

<section id="categories">
<h2>Categories</h2>
<div class="tag-cloud">{cats_html}</div>
</section>

<section>
<h2>More popular skills <span style="font-size:15px;color:var(--muted);font-weight:400">30 more of {len(skills)} · <a href="#categories">browse all by category</a></span></h2>
<div class="grid">{all_html}</div>
</section>

<section>
<h2>Popular tags</h2>
<div class="tag-cloud">{tags_html}</div>
</section>
</div>"""
    return layout(
        title=_trim_title(f"Claude Code Skills Directory: {(len(skills) // 100) * 100:,}+ Skills & Plugins", f" | {SITE_NAME}", 65),
        description=SITE_DESC,
        body=body,
        canonical="/",
        extra_head=website_jsonld(),
    )


_BEST_MEMBERSHIP: dict[str, list[tuple[str, str]]] | None = None


def best_membership(all_skills: list[dict]) -> dict[str, list[tuple[str, str]]]:
    """skill slug -> [(best topic slug, label)] for every /best/ guide that lists it. Built once."""
    global _BEST_MEMBERSHIP
    if _BEST_MEMBERSHIP is None:
        _BEST_MEMBERSHIP = {}
        for topic, label, items in best_pages(all_skills):
            for it in items:
                _BEST_MEMBERSHIP.setdefault(it["slug"], []).append((topic, label))
    return _BEST_MEMBERSHIP


def quick_facts_html(s: dict, all_skills: list[dict]) -> str:
    """A short, data-driven summary unique to SkillNest.dev: activity, what ships, safety scan result."""
    m = s.get("meta") or {}
    r = s.get("safety") or {}
    name, author = esc(s.get("name") or s["slug"]), esc(s.get("author") or "")
    stars = s.get("stars") or 0
    n = max(int(m.get("skill_count") or 0), 1)
    parts = [f"{name} is {'a collection of ' + str(n) + ' Claude Code skills' if n > 1 else 'a Claude Code skill'} by {author}"
             + (f", in a repository with {stars:,} GitHub stars" if stars else "")
             + (f" under the {esc(m['license'])} license" if m.get("license") else "") + "."]
    if m.get("pushed_at"):
        try:
            days = (datetime.now().date() - datetime.fromisoformat(str(m["pushed_at"])[:10]).date()).days
            # Recent activity is already in the chips at the top; only call out stale repos here.
            if days > 31:
                parts.append(f"The last commit was {days // 30} month{'s' if days >= 60 else ''} ago." if days < 365
                         else "It has not been updated for over a year, so check that it still works with current Claude Code.")
        except ValueError:
            pass
    v = r.get("verdict")
    if v in ("low", "review", "high"):
        ships = "ships scripts that run on your machine" if r.get("has_code") else "is instructions only, with no scripts"
        extra = []
        if r.get("hooks"):
            extra.append("installs hooks that run automatically")
        if r.get("mcp"):
            extra.append("bundles an MCP server")
        if r.get("hosts"):
            extra.append("contacts " + ", ".join(esc(h) for h in r["hosts"][:3]))
        sv = {"low": "found no risky patterns", "review": "flagged things worth reviewing before you install",
              "high": "matched high-risk patterns, so read the flagged lines first"}[v]
        clauses = [ships] + extra
        joined = clauses[0] if len(clauses) == 1 else ", ".join(clauses[:-1]) + " and " + clauses[-1]
        if extra or v != "low":  # the plain low-risk, no-scripts case is already in the chips and safety section
            parts.append(f"It {joined}. Our automated <a href=\"#safety\">safety scan</a> {sv}.")
    _tot, _wk = total_installs(s), weekly_installs(s)
    _trend_txt = "which puts it among this week's <a href=\"/trending/\">trending skills</a>"
    if _tot:
        _part = installs_partial(s)
        parts.append((f"On skills.sh, the {_part} of its skills we checked have {installs_text(s)} installs in total" if _part
                      else f"On skills.sh its skills have {installs_text(s)} installs in total")
                     + (f", and {_wk:,} this week, {_trend_txt}" if _wk else "") + ".")
    elif _wk:
        parts.append(f"On skills.sh it has {_wk:,} installs this week, {_trend_txt}.")
    topics = best_membership(all_skills).get(s["slug"]) or []
    if topics:
        parts.append("It ranks among the top picks for " + ", ".join(esc(l) for _t, l in topics[:3]) + ".")
    return '<p class="long" style="margin-bottom:8px">' + " ".join(parts) + "</p>"


def alternatives(s: dict, all_skills: list[dict]) -> list[dict]:
    """Up to 4 close alternatives: same category, shared topics and description terms."""
    mine = {t.lower() for t in (s.get("tags") or [])} - GENERIC_TAGS
    stop = {"skill", "skills", "claude", "code", "agent", "agents", "with", "your", "that", "this", "from", "into",
            "using", "based", "codex", "cursor", "other", "plugin", "plugins", "tool", "tools", "open", "source",
            "make", "makes", "help", "helps", "more", "than", "like", "when", "what", "which", "their", "them"}
    words = lambda x: {w for w in _re.findall(r"[a-z]{4,}", ((x.get("name") or "") + " " + (x.get("short_description") or "")).lower())} - stop
    mw = words(s)
    pool = []
    for x in all_skills:
        if x["slug"] == s["slug"] or x.get("thin") or x.get("category") != s.get("category"):
            continue
        ov = len(mine & ({t.lower() for t in (x.get("tags") or [])} - GENERIC_TAGS))
        score = 2 * ov + len(mw & words(x))
        if ov and score >= 4:
            pool.append((score, x.get("stars") or 0, x))
    pool.sort(key=lambda t: (-t[0], -t[1]))
    alts = [x for _o, _s, x in pool[:4]]
    return alts


def compare_html(s: dict, all_skills: list[dict]) -> str:
    """Side-by-side table against the closest alternatives, built from GitHub + safety-scan data."""
    alts = alternatives(s, all_skills)
    if len(alts) < 2:
        return ""
    rows_src = [s] + alts
    vlabel = {"low": "Low risk", "review": "Review first", "high": "High risk"}
    def info(x):
        m, r = x.get("meta") or {}, x.get("safety") or {}
        code = r.get("has_code") if r.get("verdict") in vlabel else m.get("has_scripts")
        return {"stars": x.get("stars") or 0, "pushed": str(m.get("pushed_at") or "")[:10],
                "verdict": r.get("verdict"), "code": bool(code), "lic": m.get("license") or ""}
    I = {x["slug"]: info(x) for x in rows_src}
    rows = []
    for x in rows_src:
        d = I[x["slug"]]
        name = esc(x.get("name") or x["slug"])
        cell = f"<strong>{name}</strong> (this skill)" if x is s else f'<a href="/skills/{esc(x["slug"])}/">{name}</a>'
        rows.append(f"<tr><td>{cell}</td><td>{fmt_stars(d['stars'])}</td><td>{esc(d['pushed'] or '—')}</td>"
                    f"<td>{vlabel.get(d['verdict'], 'Not scanned')}</td><td>{'Yes' if d['code'] else 'No'}</td>"
                    f"<td>{esc(d['lic'] or '—')}</td></tr>")
    me, nm = I[s["slug"]], esc(s.get("name") or s["slug"])
    notes = []
    top = max(rows_src, key=lambda x: I[x["slug"]]["stars"])
    notes.append(f"{nm} is the most-starred option here." if top is s else
                 f'<a href="/skills/{esc(top["slug"])}/">{esc(top.get("name") or top["slug"])}</a> has the most GitHub stars of this group.')
    dated = [x for x in rows_src if I[x["slug"]]["pushed"]]
    if dated:
        fresh = max(dated, key=lambda x: I[x["slug"]]["pushed"])
        if fresh is not top:
            notes.append(f"{nm} has the most recent commit." if fresh is s else
                         f'<a href="/skills/{esc(fresh["slug"])}/">{esc(fresh.get("name") or fresh["slug"])}</a> was updated most recently ({I[fresh["slug"]]["pushed"]}).')
    plain = [x for x in alts if I[x["slug"]]["verdict"] == "low" and not I[x["slug"]]["code"]]
    if me["code"] and plain:
        p0 = plain[0]
        notes.append(f'{nm} runs scripts on your machine; if you would rather not, <a href="/skills/{esc(p0["slug"])}/">{esc(p0.get("name") or p0["slug"])}</a> is instructions only and passed the scan cleanly.')
    elif not me["code"] and me["verdict"] == "low":
        notes.append(f"{nm} is instructions only and passed the safety scan cleanly, the lowest-risk kind of skill to try.")
    if me["verdict"] in ("review", "high"):
        safer = [x for x in alts if I[x["slug"]]["verdict"] == "low"]
        if safer:
            notes.append(f'The scan flagged things to review in {nm}; <a href="/skills/{esc(safer[0]["slug"])}/">{esc(safer[0].get("name") or safer[0]["slug"])}</a> found no risky patterns.')
    return (f'<div class="section-h">How {nm} compares</div>'
            '<div style="overflow-x:auto"><table class="bcmp">'
            '<tr><th style="text-align:left">Skill</th><th>Stars</th><th>Last commit</th><th>Safety scan</th><th>Runs code</th><th>License</th></tr>'
            + "".join(rows) + "</table></div>"
            f'<p class="long" style="margin-top:10px">{" ".join(notes)} Alternatives are skills in the same category that share topics with {nm}; figures come from GitHub and our weekly scan.</p>')


_ENV_RX = None


def before_install_html(s: dict) -> str:
    """Plain-language 'what this skill does on your machine' list from SKILL.md metadata and the safety scan."""
    global _ENV_RX
    import re as _r
    if _ENV_RX is None:
        _ENV_RX = _r.compile(r"process\.env\.([A-Z][A-Z0-9_]{2,})|environ(?:\.get)?\(\s*[\"']([A-Z][A-Z0-9_]{2,})|environ\[[\"']([A-Z][A-Z0-9_]{2,})|\$\{?([A-Z][A-Z0-9_]{3,})")
    m, r = s.get("meta") or {}, s.get("safety") or {}
    md = m.get("skill_md") or {}
    nm = esc(s.get("name") or s["slug"])
    items = []
    outline = [o.strip() for o in (md.get("outline") or []) if o and o.strip()]
    if len(outline) >= 3:
        shown = ", ".join(f"&ldquo;{esc(o[:60])}&rdquo;" for o in outline[1:7])
        items.append(f"<strong>What is inside:</strong> its SKILL.md has {len(outline)} sections, including {shown}.")
    v = r.get("verdict")
    rules = {f.get("rule") for f in (r.get("findings") or [])}
    if v in ("low", "review", "high"):
        if not r.get("has_code"):
            items.append(f"<strong>Code:</strong> instructions only. Nothing in its {int(r.get('files_scanned') or 0)} files runs on your machine by itself.")
        else:
            acts = []
            if "shell-exec" in rules: acts.append("runs shell commands")
            if "remote-pipe" in rules: acts.append("downloads a remote script and pipes it into a shell (read that script first)")
            if "hooks" in rules or r.get("hooks"): acts.append("installs hooks that run automatically on Claude Code events")
            if "mcp" in rules or r.get("mcp"): acts.append("bundles an MCP server, which gives Claude extra tools")
            if "sudo" in rules: acts.append("uses sudo for some commands")
            if "ssh-access" in rules: acts.append("touches SSH keys or authorized_keys")
            if "keychain" in rules: acts.append("reads saved credentials from the macOS Keychain")
            if "secret-files" in rules: acts.append("reads credential or wallet files")
            what = (": it " + ", ".join(acts)) if acts else ", but the scan found no shell, network or credential patterns in it"
            items.append(f"<strong>Code:</strong> ships scripts ({int(r.get('files_scanned') or 0)} files scanned){what}.")
        hosts = r.get("hosts") or []
        items.append("<strong>Network:</strong> " + ("talks to " + ", ".join(f"<code>{esc(h)}</code>" for h in hosts[:6]) + "." if hosts
                                                     else "no external hosts found in its files."))
        envs = []
        for f in r.get("findings") or []:
            if f.get("rule") == "env-read":
                for g in _ENV_RX.findall(f.get("snippet") or ""):
                    n = next((x for x in g if x), "")
                    if n and n not in envs and n not in ("HOME", "PATH", "LANG", "LC_ALL", "USER", "PWD", "SHELL"):
                        envs.append(n)
        keys = [e for e in envs if _r.search(r"KEY|TOKEN|SECRET|PASSWORD", e)]
        if keys:
            items.append("<strong>Needs credentials:</strong> reads " + ", ".join(f"<code>{esc(k)}</code>" for k in keys[:4])
                         + " from your environment, so expect to set up an API key.")
    fm = set(md.get("keys") or [])
    if "disable-model-invocation" in fm:
        items.append("<strong>Activation:</strong> Claude will not start it on its own; you call it by name.")
    if "allowed-tools" in fm:
        items.append("<strong>Tool limits:</strong> its SKILL.md declares <code>allowed-tools</code>, so it asks for a fixed set of tools.")
    if "argument-hint" in fm:
        items.append("<strong>Arguments:</strong> it accepts arguments when you run it as a slash command.")
    n = int(m.get("skill_count") or 0)
    if n > 1 or m.get("has_marketplace"):
        bits = []
        if n > 1: bits.append(f"the repository holds {n} skills, so install only the ones you need")
        if m.get("has_marketplace"): bits.append("it can be added as a Claude Code plugin marketplace")
        items.append("<strong>Packaging:</strong> " + " and ".join(bits) + ".")
    if len(items) < 2:
        return ""
    return (f'<div class="section-h">Before you install {nm}</div><ul class="long" style="margin:0 0 6px 18px">'
            + "".join(f'<li style="margin:6px 0">{i}</li>' for i in items) + "</ul>")


def best_links_html(s: dict, all_skills: list[dict]) -> str:
    """Internal links from a skill page up to the /best/ guides it appears in."""
    topics = best_membership(all_skills).get(s["slug"]) or []
    if not topics:
        return ""
    links = " · ".join(
        f'<a href="/best/{t}/">Best Claude Code skills for {esc(label)}</a>' for t, label in topics[:4]
    )
    return f'<p class="featured">Featured in: {links}</p>'

_QA_PATH = Path(__file__).resolve().parent.parent / "content" / "quick-answers.json"
try:
    QUICK_ANSWERS = {k: v for k, v in json.loads(_QA_PATH.read_text(encoding="utf-8")).items() if not k.startswith("_")}
except (OSError, ValueError):
    QUICK_ANSWERS = {}


def scan_answer_html(s: dict) -> str:
    """One plain sentence that answers 'Is <skill> safe to install?' from the scan result, with the date
    and commit, so an AI answer engine (ChatGPT search reads Bing's index) can quote it as it stands."""
    from safety_page import RULE_TEXT
    r = s.get("safety") or {}
    v = r.get("verdict")
    if v not in ("low", "review", "high"):
        return ""
    name = esc(s.get("name") or s["slug"])
    n = int(r.get("files_scanned") or 0)
    when = []
    if r.get("scanned_at"):
        when.append(f"scanned {esc(r['scanned_at'])}")
    if r.get("commit"):
        when.append(f"commit <code>{esc(str(r['commit'])[:7])}</code>")
    stamp = f" ({', '.join(when)})" if when else ""
    rank = {"high": 0, "medium": 1}
    rules = []
    for f in sorted(r.get("findings") or [], key=lambda f: rank.get(f.get("severity"), 9)):
        if f.get("severity") in rank and f.get("rule") not in rules:
            rules.append(f.get("rule"))
    texts = [RULE_TEXT.get(x, x.replace("-", " ")) for x in rules]
    shown = texts[:3]
    said = (", ".join(shown[:-1]) + " and " + shown[-1]) if len(shown) > 1 else (shown[0] if shown else "")
    if len(texts) > 3:
        said = ", ".join(shown) + f" and {len(texts) - 3} more"
    files = f"{n:,} file{'s' if n != 1 else ''}"
    if v == "low":
        body = (f"SkillNest's automated scan found no risky patterns in its {files}"
                + (", which are instructions only" if not r.get("has_code") else "; it does ship scripts that run on your machine")
                + f"{stamp}.")
    elif v == "review":
        body = (f"SkillNest's automated scan of its {files} found nothing that looks malicious, but it {said}, "
                f"so check that before you install{stamp}.")
    else:
        body = (f"SkillNest's automated scan of its {files} matched high-risk patterns: it {said}. "
                f"Read the <a href=\"#safety\">flagged lines</a> before installing; a match inside a test file or a blocklist can be harmless{stamp}.")
    return (f'<p class="qa-scan"><strong>Is {name} safe to install?</strong> {body} '
            f'An automated scan is a first check, not a guarantee.</p>')


def answer_box_html(s: dict) -> str:
    """Answer-first block under the H1: the question people search for this page (hand-written,
    from Search Console queries) plus where the code lives. Searchers mostly want 'what is it,
    how do I install it, where is the repo', so that goes above the fold instead of at the end."""
    m = s.get("meta") or {}
    repo = (s.get("repo_url") or "").rstrip("/")
    mm = _re.search(r"github\.com/([^/]+/[^/#?]+)", repo)
    bits = [f'GitHub: <a href="{esc(repo)}" rel="noopener">{esc(mm.group(1) if mm else repo)}</a>']
    if s.get("stars"):
        bits.append(f"{format(s['stars'], ',')} ★")
    if m.get("license") and m["license"] != "Other":
        bits.append(f"{esc(m['license'])} license")
    if m.get("pushed_at"):
        bits.append(f"last commit {esc(str(m['pushed_at'])[:10])}")
    src = '<p class="qa-src">' + " · ".join(bits) + ' · <a href="#install">install</a> · <a href="#safety">safety scan</a></p>'
    scan = scan_answer_html(s)
    qa = QUICK_ANSWERS.get(s["slug"])
    if not qa:
        return f'<div class="qa">{scan}{src}</div>'
    return f'<section class="qa" id="answer"><h2>{esc(qa["q"])}</h2>{qa["a"]}{scan}{src}</section>'


_REL_CACHE: dict = {}
_PACK_CACHE: dict = {}


def packs_for(all_skills: list[dict]) -> list[dict]:
    import packs_page as _pk
    key = id(all_skills)
    if key not in _PACK_CACHE:
        _PACK_CACHE[key] = _pk.resolve(_pk.load(), {x["slug"]: x for x in all_skills})
    return _PACK_CACHE[key]


def pack_note_html(s: dict, all_skills: list[dict]) -> str:
    import packs_page as _pk
    ps = _pk.membership(packs_for(all_skills)).get(s["slug"]) or []
    if not ps:
        return ""
    links = " and ".join(f'<a href="/packs/{p["slug"]}/">{esc(p["title"])}</a>' for p in ps)
    return f'<p class="featured">Also in the {links}: install it with {len(ps[0]["rows"]) - 1} related safety-scanned skills in one go.</p>'


def related_plan(all_skills: list[dict]) -> dict[str, list[dict]]:
    """Pick 'Related skills' for every page at once. Four slots go to the closest matches; two go to
    relevant pages that few other pages link to yet, so weakly linked pages get crawled too."""
    key = id(all_skills)
    if key in _REL_CACHE:
        return _REL_CACHE[key]
    bm = best_membership(all_skills)
    tags = {x["slug"]: {t.lower() for t in (x.get("tags") or [])} - GENERIC_TAGS for x in all_skills}
    topics = {x["slug"]: {t for t, _ in (bm.get(x["slug"]) or [])} for x in all_skills}
    live = [x for x in all_skills if not x.get("thin")]
    pools = {}
    for s in all_skills:
        me, mt = tags[s["slug"]], topics[s["slug"]]
        def _k(x):
            ov = len(me & tags[x["slug"]])
            spread = int(hashlib.md5((s["slug"] + "|" + x["slug"]).encode()).hexdigest()[:6], 16)
            return (x.get("category") != s.get("category"), -ov, spread)
        pool = [x for x in live if x["slug"] != s["slug"] and ((me & tags[x["slug"]]) or (mt & topics[x["slug"]]))]
        pool.sort(key=_k)
        pools[s["slug"]] = pool
    inbound: dict[str, int] = {}
    plan = {}
    for s in sorted(all_skills, key=lambda x: x["slug"]):
        pool = pools[s["slug"]]
        pick = pool[:4]
        rest = sorted(pool[4:20], key=lambda x: (inbound.get(x["slug"], 0), pool.index(x)))
        pick += rest[:2]
        if len(pick) < 6:
            pick += [x for x in pool if x not in pick][:6 - len(pick)]
        for x in pick:
            inbound[x["slug"]] = inbound.get(x["slug"], 0) + 1
        plan[s["slug"]] = pick
    _REL_CACHE[key] = plan
    return plan


def render_skill(s: dict, all_skills: list[dict]) -> str:
    # Related: 4 closest matches plus 2 relevant but weakly linked pages (see related_plan).
    related = related_plan(all_skills).get(s["slug"]) or []
    related_html = "".join(
        f'<li><a href="/skills/{esc(r["slug"])}/">{esc(r.get("name") or r["slug"])}</a> <span class="muted">· {fmt_stars(r.get("stars"))} ★</span></li>'
        for r in related)

    triggers = s.get("triggers") or []
    triggers_html = (
        "<ul>" + "".join(f"<li><code>{esc(t)}</code></li>" for t in triggers) + "</ul>"
        if triggers else "<p>No specific triggers listed.</p>"
    )

    cmd = install_cmd(s)
    install_block = (
        X.install_html(s, cmd)
        + "<p class='muted'><a href='/blog/how-to-install-claude-skills/'>All install methods</a> · <a href='/blog/install-claude-code-skills-windows/'>Windows</a> · <a href='/blog/claude-code-skill-not-loading/'>Skill not loading?</a></p>"
    )
    if (QUICK_ANSWERS.get(s["slug"]) or {}).get("no_generic_cmd"):
        install_block = ("<p>This project does not install by copying one folder. Use the author's steps in the "
                         "<a href='#answer'>answer at the top of this page</a>, taken from its README, or follow the README on "
                         f"<a href='{esc(s.get('repo_url') or '#')}' rel='noopener'>GitHub</a>.</p>"
                         "<p>General help: <a href='/blog/how-to-install-claude-skills/'>every install method</a> · "
                         "<a href='/blog/claude-code-skill-not-loading/'>skill not loading?</a></p>")
        _cli = X.skills_cli_cmd(s)
        if _cli:
            install_block += X._inst("Other agents (Cursor, Codex, Gemini CLI…) — skills CLI", _cli,
                                     "<p>Installs only the repository's SKILL.md skills into the agents you pick. "
                                     "The author's steps above may set up more, such as scripts or an MCP server.</p>")
    if X.marketplace_cmd(s):
        install_block = X.plugin_ships_html(s) + install_block
    faq, faq_jsonld = faq_block(s, cmd, all_skills)

    safety_html = SV.section(s) + (
        f'<p class="muted" style="font-size:14px;margin-top:8px">Something wrong with this listing or its scan result? '
        f'<a href="{esc(report_url(s))}" rel="noopener nofollow">Report a problem</a> (opens a GitHub issue).</p>')
    jsonld = jsonld_software_app(s) + faq_jsonld + breadcrumb_jsonld(s)
    body = f"""<div class="wrap">
<div class="detail">
<main>
<div class="breadcrumb">
<a href="/">Home</a> › <a href="/category/{esc(s.get('category', 'other'))}/">{esc(s.get('category', 'other').replace('-', ' ').title())}</a> › {esc(s['name'])}
</div>
<h1>{esc(s['name'])} <span style="font-weight:400;opacity:.6">· Claude Code skill</span></h1>
<p class="short">{esc(s.get('short_description', ''))}</p>
{X.summary_card(s, cmd, bool((QUICK_ANSWERS.get(s["slug"]) or {}).get("no_generic_cmd")), all_skills)}
{answer_box_html(s)}
{best_links_html(s, all_skills)}
{pack_note_html(s, all_skills)}
{X.glance_html(s)}
{SV.trust_line(s)}
{shared_note(s)}

<div class="section-h">When it triggers</div>
{X.triggers_html(s, triggers_html)}
{SUB.section(s, SUBS.get(s["slug"]))}

<div class="section-h">Quick facts</div>
{quick_facts_html(s, all_skills)}
{_take_html(s, {x["slug"]: x for x in all_skills}, esc)}
{compare_html(s, all_skills)}
{before_install_html(s)}

{long_html(s)}

<div class="section-h" id="install">Install</div>
{install_block}

{X.skillmd_html(s)}

{safety_html}

{X.quality_section(s)}

<div class="section-h">Tags</div>
<div class="tag-cloud">
{''.join(tag_link(t, all_skills) for t in (s.get('tags') or []))}
</div>

{faq}

{X.badge_box(s, SITE_URL)}

{f'<div class="related"><h2>Related skills</h2><ul class="rel-list">{related_html}</ul></div>' if related_html else ''}
</main>

<aside class="sidebar">
<div class="row"><span>Author</span><span><a href="{esc(s.get('author_url', '#'))}">{esc(s['author'])}</a></span></div>
<div class="row"><span>Category</span><span>{esc(s.get('category', 'other'))}</span></div>
<div class="row"><span>Difficulty</span><span>{esc(s.get('difficulty', 'beginner'))}</span></div>
<div class="row"><span>Price</span><span>{esc(s.get('price', 'free'))}</span></div>
<div class="row"><span>Stars</span><span>{format(s.get('stars') or 0, ',')}</span></div>
<div class="row"><span>Checked by SkillNest.dev</span><span>{esc(s.get('updated_at', ''))}</span></div>
{X.sidebar_rows(s)}
<a class="cta" href="{esc(s.get('repo_url', '#'))}" rel="noopener">View on GitHub →</a>
<p style="margin-top:8px;font-size:12px;color:var(--muted)"><a href="{esc(s.get('repo_url', '#'))}" rel="noopener">Inspect directory &amp; files</a> before installing.</p>
{"<p style=\"margin-top:6px;font-size:12px;color:var(--muted)\">Contains scripts &mdash; review code on GitHub before running the install command.</p>" if (s.get("meta") or {}).get("has_scripts") else ""}
{sidebar_promo(s)}
</aside>
</div>
</div>"""
    return layout(
        title=(QUICK_ANSWERS.get(s["slug"]) or {}).get("title") or skill_title(s),
        description=(QUICK_ANSWERS.get(s["slug"]) or {}).get("desc") or skill_desc(s),
        body=body,
        canonical=f"/skills/{s['slug']}/",
        extra_head=jsonld,
    )


LISTING_CAP = 120
LISTING_INTROS = {k: v for k, v in json.loads((Path(__file__).resolve().parent.parent / "content" / "listing-intros.json").read_text()).items() if not k.startswith("_")}
KNOWN_URLS = set(json.loads((Path(__file__).resolve().parent.parent / "data" / "known-urls.json").read_text())["indexed"])


def render_listing(title: str, description: str, skills: list[dict], canonical: str) -> str:
    ranked = sorted(skills, key=lambda x: -(x.get("stars") or 0))
    shown = ranked
    if len(ranked) > LISTING_CAP:
        # Big listings were 1-4 MB of HTML (thousands of cards, most linking out to GitHub): slow to crawl
        # and thin. Keep every skill that has its own page, fill up with the most-starred, link to search.
        own = [x for x in ranked if not x.get("thin")]
        rest = [x for x in ranked if x.get("thin")][: max(0, LISTING_CAP - len(own))]
        keep = {id(x) for x in own + rest}
        shown = [x for x in ranked if id(x) in keep]
    cards = "\n".join(skill_card(s) for s in shown) or "<p>No skills in this group yet.</p>"
    if len(shown) < len(ranked):
        _q = canonical.strip("/").split("/")[-1]
        cards += (f'\n<p class="listing-more" style="grid-column:1/-1;margin:18px 0;color:var(--muted)">Showing the {len(shown)} most-starred of '
                  f'{len(ranked):,} skills. <a href="/?q={esc(_q)}" rel="nofollow">Search all {len(ranked):,} →</a></p>')
    cat_nav = ""
    cat_sort_bar = ""
    cat_sort_js = ""
    cur_cat = ""
    if canonical.startswith("/category/"):
        cur_cat = canonical.strip("/").split("/", 1)[-1]
        cat_nav = f'<div class="breadcrumb" style="margin-bottom:14px"><a href="/">Home</a> › <a href="/#categories">Categories</a> › <span>{esc(cur_cat.replace("-", " ").title())}</span></div>'
        cat_sort_bar = (
            '<div id="catSortBar" style="display:flex;gap:8px;align-items:center;flex-wrap:wrap;margin-top:12px;font-size:13px;color:var(--muted)">'
            '<span>Sort:</span>'
            '<button type="button" data-catsort="stars" style="padding:3px 9px;border-radius:6px;border:1px solid rgba(127,127,127,.45);background:rgba(167,139,250,.2);color:inherit;cursor:pointer">Stars</button>'
            '<button type="button" data-catsort="commit" style="padding:3px 9px;border-radius:6px;border:1px solid rgba(127,127,127,.45);background:transparent;color:inherit;cursor:pointer">Last commit</button>'
            '<button type="button" id="catScriptsToggle" aria-pressed="false" style="margin-left:6px;padding:3px 9px;border-radius:6px;border:1px solid rgba(127,127,127,.45);background:transparent;color:inherit;cursor:pointer">Has scripts only</button>'
            '<button type="button" id="catLowToggle" aria-pressed="false" style="padding:3px 9px;border-radius:6px;border:1px solid rgba(127,127,127,.45);background:transparent;color:inherit;cursor:pointer">&#10003; Low risk only</button>'
            '</div>'
        )
        rows_data = [
            {
                "slug": x["slug"],
                "name": x.get("name") or x["slug"],
                "short_description": x.get("short_description") or "",
                "category": x.get("category") or "other",
                "stars": x.get("stars") or 0,
                "author": x.get("author") or "",
                "featured": bool(x.get("featured")),
                "install": install_cmd(x),
                "repo_url": x.get("repo_url") or "",
                "has_scripts": bool((x.get("meta") or {}).get("has_scripts")),
                "low": (x.get("safety") or {}).get("verdict") == "low",
                "commit_date": str((x.get("meta") or {}).get("pushed_at") or x.get("updated_at") or ""),
                # Same rule as the server-rendered cards: own page if built, otherwise the GitHub repo.
                "href": f"/skills/{x['slug']}/" if not x.get("thin") else (x.get("repo_url") or ""),
            }
            for x in shown
        ]
        safe_json = json.dumps(rows_data, ensure_ascii=False).replace("<", "\u003c")
        cat_sort_js = (
            '<script id="catSortData" type="application/json">' + safe_json + '</script>'
            '<script>(function(){'
            'var bar=document.getElementById("catSortBar"),grid=document.querySelector("section .grid"),el=document.getElementById("catSortData");'
            'if(!bar||!grid||!el)return;'
            'var items=JSON.parse(el.textContent||"[]");'
            'var q=String.fromCharCode(34);'
            'var curMode="stars",onlyScripts=false,onlyLow=false;'
            'var tgl=document.getElementById("catScriptsToggle"),tlow=document.getElementById("catLowToggle");'
            'var btnSt="font-size:12px;padding:4px 10px;border-radius:6px;border:1px solid rgba(127,127,127,.45);background:transparent;color:inherit;cursor:pointer";'
            'function e(v){return String(v||"").split("&").join("&amp;").split("<").join("&lt;").split(">").join("&gt;").split(q).join("&quot;");}'
            'function f(n){n=n||0;return n>=1000?(Math.round(n/100)/10)+"k":String(n);}'
            'function render(){'
            'if(arguments.length&&typeof arguments[0]==="string")curMode=arguments[0];'
            'var arr=items.filter(function(s){return (!onlyScripts||!!s.has_scripts)&&(!onlyLow||!!s.low);});'
            'if(curMode==="commit"){arr.sort(function(a,b){var da=a.commit_date||"",db=b.commit_date||"";if(da===db)return (b.stars||0)-(a.stars||0);if(!da)return 1;if(!db)return -1;return db.localeCompare(da);});}'
            'else{arr.sort(function(a,b){return (b.stars||0)-(a.stars||0);});}'
            'grid.innerHTML=arr.map(function(s){'
            'var feat=s.featured?"<span class="+q+"chip featured"+q+">&#9733; Featured</span>":"";'
            'var scr=s.has_scripts?"<span class="+q+"chip"+q+">has scripts</span>":"";'
            'var d=(curMode==="commit"&&s.commit_date)?"<span>"+e(s.commit_date.slice(0,10))+"</span>":"";'
            'var gh=s.repo_url?"<a href="+q+e(s.repo_url)+q+" rel="+q+"noopener"+q+" aria-label="+q+e(s.name+" on GitHub")+q+" style="+q+"margin-left:8px;font-size:12px;opacity:.85"+q+">GitHub &rarr;</a>":"";'
            'return "<article class="+q+"card"+q+"><h3>"+(s.href?"<a href="+q+e(s.href)+q+(s.href.charAt(0)==="/"?"":" rel="+q+"nofollow noopener"+q)+">"+e(s.name)+"</a>":e(s.name))+"</h3><p>"+e(s.short_description)+"</p><div class="+q+"meta"+q+"><span class="+q+"chip"+q+">"+e(s.category)+"</span><span>"+f(s.stars)+" &#9733;</span><span>by "+e(s.author)+"</span>"+feat+scr+d+"</div><div style="+q+"margin-top:10px;display:flex;align-items:center;flex-wrap:wrap;gap:4px"+q+"><button type="+q+"button"+q+" data-cmd="+q+e(s.install)+q+" style="+q+btnSt+q+">Copy install command</button>"+gh+"</div></article>";'
            '}).join("");'
            'if(!arr.length)grid.innerHTML="<p style="+q+"color:var(--muted)"+q+">No skills here match these filters.</p>";'
            'bar.querySelectorAll("button[data-catsort]").forEach(function(b){b.style.background=b.getAttribute("data-catsort")===curMode?"rgba(167,139,250,.2)":"transparent";});'
            'if(tgl){tgl.setAttribute("aria-pressed",onlyScripts?"true":"false");tgl.style.background=onlyScripts?"rgba(167,139,250,.2)":"transparent";}'
            'if(tlow){tlow.setAttribute("aria-pressed",onlyLow?"true":"false");tlow.style.background=onlyLow?"rgba(52,211,153,.2)":"transparent";}'
            '}'
            'bar.addEventListener("click",function(ev){var b=ev.target.closest&&ev.target.closest("button[data-catsort]");if(b){render(b.getAttribute("data-catsort"));return;}var t=ev.target.closest&&ev.target.closest("#catScriptsToggle");if(t){onlyScripts=!onlyScripts;render();return;}var lw=ev.target.closest&&ev.target.closest("#catLowToggle");if(lw){onlyLow=!onlyLow;render();}});'
            '})();</script>'
        )
    body = f"""<div class="wrap">
<section class="hero" style="padding:50px 0 30px">
{cat_nav}
<h1>{esc(title)}</h1>
<p>{esc(description)}</p>
{('<div class="listing-intro" style="max-width:760px;margin-top:14px;line-height:1.65">' + LISTING_INTROS[canonical]["intro"] + '</div>') if canonical in LISTING_INTROS else ""}
{cat_sort_bar}
</section>
{list_insights(skills, cur_cat.replace("-", " ").title()) if cur_cat else ""}
<section>
<div class="grid">{cards}</div>
{make_affiliate_box("category") if cur_cat in ("automation", "integrations") else ""}
</section>
{cat_sort_js}
</div>"""
    ranked = sorted(skills, key=lambda x: -(x.get("stars") or 0))[:50]
    item_list = {
        "@context": "https://schema.org", "@type": "ItemList", "name": title,
        "numberOfItems": len(skills),
        "itemListElement": [
            {"@type": "ListItem", "position": i + 1, "url": f"{SITE_URL}/skills/{x['slug']}/", "name": x.get("name") or x["slug"]}
            for i, x in enumerate(ranked)
        ],
    }
    extra = '<script type="application/ld+json">' + json.dumps(item_list, ensure_ascii=False).replace("</", "<\\/") + "</script>"
    return layout(title=f"{title} — {SITE_NAME}", description=description, body=body, canonical=canonical, extra_head=extra)


def render_compare(a: dict, b: dict) -> str:
    """Side-by-side comparison built only from real data: shared and unique tags, stars,
    last update, license, trigger count and install commands. No invented claims, so each
    page carries content specific to the pair."""
    na, nb = a["name"], b["name"]
    ta = {t.lower() for t in (a.get("tags") or [])} - GENERIC_TAGS
    tb = {t.lower() for t in (b.get("tags") or [])} - GENERIC_TAGS
    shared = sorted(ta & tb)
    only_a = sorted(ta - tb)[:6]
    only_b = sorted(tb - ta)[:6]
    sa, sb = a.get("stars") or 0, b.get("stars") or 0
    ma, mb = a.get("meta") or {}, b.get("meta") or {}
    ua = (ma.get("pushed_at") or a.get("updated_at") or "")[:10]
    ub = (mb.get("pushed_at") or b.get("updated_at") or "")[:10]
    tra, trb = a.get("triggers") or [], b.get("triggers") or []
    ca, cb = install_cmd(a), install_cmd(b)

    def chips(tags):
        return " ".join("<code>" + esc(t) + "</code>" for t in tags) or "—"

    def link(s):
        return '<a href="/skills/' + esc(s["slug"]) + '/">' + esc(s["name"]) + "</a>"

    def author(s):
        return ('<a href="' + esc(s.get("author_url") or "#") + '" rel="noopener">'
                + esc(s.get("author") or "") + "</a>")

    rows = [
        ("Category", esc(a.get("category", "other")), esc(b.get("category", "other"))),
        ("Author", author(a), author(b)),
        ("GitHub stars", fmt_stars(sa), fmt_stars(sb)),
        ("Last updated", esc(ua) or "—", esc(ub) or "—"),
        ("License", esc(ma.get("license") or "—"), esc(mb.get("license") or "—")),
        ("Difficulty", esc(a.get("difficulty", "beginner")), esc(b.get("difficulty", "beginner"))),
        ("Price", esc(a.get("price", "free")), esc(b.get("price", "free"))),
        ("Trigger phrases", str(len(tra)), str(len(trb))),
        ("Unique focus", chips(only_a), chips(only_b)),
    ]
    table = "".join("<tr><th>" + r[0] + "</th><td>" + r[1] + "</td><td>" + r[2] + "</td></tr>" for r in rows)

    verdict = []
    if shared:
        verdict.append("Both skills cover " + ", ".join(esc(t) for t in shared[:5]) + ".")
    if only_a:
        verdict.append("Pick " + link(a) + " if you need " + ", ".join(esc(t) for t in only_a[:3]) + ".")
    if only_b:
        verdict.append("Pick " + link(b) + " if you need " + ", ".join(esc(t) for t in only_b[:3]) + ".")
    if sa and sb and max(sa, sb) >= 1.5 * min(sa, sb):
        top = a if sa > sb else b
        verdict.append(link(top) + " is the more widely used repo (" + fmt_stars(max(sa, sb))
                       + " vs " + fmt_stars(min(sa, sb)) + " GitHub stars).")
    if ua and ub and ua != ub:
        newer = a if ua > ub else b
        verdict.append(link(newer) + " was updated more recently (" + esc(max(ua, ub)) + ").")
    verdict_html = "".join("<li>" + v + "</li>" for v in verdict)

    mem = _BEST_MEMBERSHIP or {}
    in_a = {t for t, _ in mem.get(a["slug"], [])}
    shared_guides = ['<a href="/best/' + t + '/">Best Claude Code skills for ' + esc(label) + "</a>"
                     for t, label in mem.get(b["slug"], []) if t in in_a]
    guides_html = ("<p>Both appear in: " + " · ".join(shared_guides) + "</p>") if shared_guides else ""

    diff = (na + " focuses on " + (", ".join(only_a[:3]) or "its own feature set") + "; "
            + nb + " focuses on " + (", ".join(only_b[:3]) or "its own feature set") + ".")
    if shared:
        diff += " Both cover " + ", ".join(shared[:3]) + "."
    qa = [
        ("What is the difference between " + na + " and " + nb + "?", diff),
        ("Can I install both " + na + " and " + nb + "?",
         "Yes. Each skill lives in its own folder under ~/.claude/skills/ (or .claude/skills/ inside a "
         "project), and Claude Code loads whichever one matches your request based on its description."),
        ("Which is more popular, " + na + " or " + nb + "?",
         (na if sa >= sb else nb) + " has more GitHub stars (" + fmt_stars(max(sa, sb))
         + " vs " + fmt_stars(min(sa, sb)) + ")."),
    ]
    faq_html = "".join("<h3>" + esc(q) + "</h3><p>" + esc(ans) + "</p>" for q, ans in qa)
    faq_ld = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": ans}}
        for q, ans in qa]}
    crumb_ld = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "Home", "item": SITE_URL + "/"},
        {"@type": "ListItem", "position": 2, "name": na, "item": SITE_URL + "/skills/" + a["slug"] + "/"},
        {"@type": "ListItem", "position": 3, "name": na + " vs " + nb},
    ]}
    extra_head = ('<script type="application/ld+json">' + json.dumps(faq_ld, ensure_ascii=False) + "</script>"
                  + '<script type="application/ld+json">' + json.dumps(crumb_ld, ensure_ascii=False) + "</script>")

    overlap = esc(", ".join(shared[:3])) or "similar tasks"
    body = (
        '<div class="wrap cmp">'
        + '<div class="breadcrumb"><a href="/">Home</a> › ' + link(a) + " › vs " + esc(nb) + "</div>"
        + "<h1>" + esc(na) + " vs " + esc(nb) + "</h1>"
        + '<p class="short">Two Claude Code skills that overlap on ' + overlap
        + ". Here is how they differ, using data from their GitHub repos.</p>"
        + '<div class="section-h">Quick verdict</div><ul class="cmp-verdict">' + verdict_html + "</ul>"
        + '<div class="section-h">Side by side</div><div class="cmp-scroll"><table class="cmp-table">'
        + "<tr><th></th><th>" + link(a) + "</th><th>" + link(b) + "</th></tr>" + table + "</table></div>"
        + '<div class="section-h">What each one does</div>'
        + "<h2>" + esc(na) + "</h2><p>" + esc(a.get("short_description", "")) + "</p>"
        + "<h2>" + esc(nb) + "</h2><p>" + esc(b.get("short_description", "")) + "</p>"
        + '<div class="section-h">Install</div>'
        + "<p>" + link(a) + ":</p><pre><code>" + esc(ca) + "</code></pre>"
        + "<p>" + link(b) + ":</p><pre><code>" + esc(cb) + "</code></pre>"
        + guides_html
        + '<div class="section-h">FAQ</div>' + faq_html
        + "</div>",
    )
    return layout(
        title=na + " vs " + nb + ": Claude Code Skills Compared — " + SITE_NAME,
        description=(na + " vs " + nb + " for Claude Code: what they share, key differences, "
                     "GitHub stars, last update and install commands for both."),
        body=body,
        canonical="/compare/" + a["slug"] + "-vs-" + b["slug"] + "/",
        
                    noindex=True,
    )

def render_submit() -> str:
    body = """<div class="wrap">
<section class="hero">
<h1>Submit a skill</h1>
<p>Built a Claude Code skill? Open a PR or an issue on our GitHub repo. Include: name, GitHub URL, short description, category, tags.</p>
</section>
<section class="detail" style="display:block;padding-top:0">
<h2>Before and after you submit</h2>
<p><strong>Check it first.</strong> <a href="/skills/skill-doctor/">skill-doctor</a> finds the silent problems that stop a skill from loading or triggering (file name, YAML, description), or paste your SKILL.md into the <a href="/tools/skill-md-validator/">SKILL.md Validator</a>.</p>
<p><strong>Then tell people.</strong> <a href="/skills/humblebrag/">humblebrag</a> turns your skill into launch posts for Reddit, Show HN, Product Hunt and X that follow each community's rules, plus a posting schedule and replies to comments.</p>
</section>
</div>"""
    return layout(
        title=f"Submit a skill — {SITE_NAME}",
        description="Submit your Claude Code skill, plugin, or agent to the directory.",
        body=body,
        canonical="/submit/",
    )



# --- 2026-12-08 SEO pass (skillnest-seo-upgrade-v3, minus pages already reworked on Dec 6-7) ---
# Pillar tags stay indexable; every other tag page is noindex,follow and leaves the sitemap.
PILLAR_TAGS = {"gemini-cli", "multi-agent", "cli-tool", "ai-design", "ai-security", "claude-code", "ai-coding",
               "cursor-rules", "codex", "web-scraper", "video-generation", "ai-memory", "knowledge-management",
               "academic-writing", "game-development", "mcp-server", "code-review", "prompt-optimization"}
PAGE_OVERRIDES = {
    "blog/claude-code-skills-vs-mcp-servers/index.html": (
        "Claude Code Skills vs MCP Servers: Differences & When to Use",
        "Skills teach Claude Code how to do a task; MCP servers give it access to outside tools and data. A plain-English comparison and when to use both.",
        None),
    "skills/open-design/index.html": (
        "What Is OpenDesign? Open-Source AI Design Agent Workspace",
        "OpenDesign (nexu-io/open-design) is an open-source AI design workspace: your coding agent turns a brief into a prototype that follows your design system.",
        None),
    "blog/install-global-skills-t3-code/index.html": (
        "How to Install Skills in T3 Code (Global & Project)",
        "Install skills in T3 Code for every project: put them in ~/.claude/skills (Claude threads) or ~/.agents/skills (Codex threads), then pick them with $.",
        "T3 Code has no skill folder of its own: it uses the skills of the agent behind each thread. For global skills, put each skill folder in <code>~/.claude/skills/</code> (Claude Code threads) or <code>~/.agents/skills/</code> (Codex threads), restart T3 Code, and pick the skill with <code>$</code>."),
    "best/obsidian/index.html": (
        "Obsidian Second Brain with Claude Code: Best Skills (2026)",
        "Build an AI second brain in Obsidian with Claude Code: the best open-source Obsidian skills and plugins, compared with safety scan results and install commands.",
        None),
    "best/marketing/index.html": (
        "Best Claude Skills for Marketing (2026): SEO, Ads & Copy",
        "The best Claude skills for marketing: SEO audits, paid ads, copywriting, CRO and social, ranked by GitHub stars with safety scans and one-line installs.",
        None),
    "blog/claude-code-skill-not-loading/index.html": (
        "Claude Code Skill Not Loading? Fix Path, YAML & Scope Fast",
        "Step-by-step fix for Claude Code skills missing from your session: folder nesting, SKILL.md YAML errors, project vs. global scope, and broken symlinks.",
        "Claude Code skips a skill silently when <code>SKILL.md</code> sits inside an extra nested folder, has invalid YAML frontmatter (tabs, unquoted colons), or lives in a <code>.claude/skills/</code> folder outside the project you started Claude in. Check the flat path, validate the YAML, then start a new session."),
    "blog/claude-code-skill-not-triggering/index.html": (
        "Claude Code Skill Not Triggering? Fix Description Match",
        "Skill loads fine but never runs automatically? Fix vague SKILL.md descriptions, overlapping triggers, and missing file or action keywords.",
        "When an installed skill never fires on its own, its <code>description</code> is usually too generic, overlaps with another installed skill, or leaves out the file types and verbs people actually type. Rewrite it with concrete trigger conditions (\"Use when…\") and say what it is not for."),
    "blog/how-to-install-claude-skills/index.html": (
        "How to Install Claude Code Skills: Global vs. Project Setup",
        "Install Claude Code skills globally (~/.claude/skills/) or per repository (.claude/skills/) and verify loading before running workflows.",
        "Put the skill folder (the one containing <code>SKILL.md</code>) in <code>~/.claude/skills/</code> to use it in every project, or in <code>.claude/skills/</code> inside a repository to share it with your team. Read any bundled scripts and check the YAML frontmatter before you start a session."),
    "blog/install-claude-code-skills-windows/index.html": (
        "Install Claude Code Skills on Windows (PowerShell & WSL2)",
        "Set up Claude Code skills on Windows using PowerShell or WSL2 while avoiding nested zip folders, CRLF script issues, and path mistakes.",
        "On native Windows, global skills go in <code>%USERPROFILE%\\.claude\\skills\\&lt;name&gt;\\SKILL.md</code>; watch for zip files that extract into a doubled folder. On WSL2, keep skills in the Linux <code>~/.claude/skills/</code> rather than under <code>/mnt/c/</code>, and convert bundled shell scripts from CRLF to LF."),
    "blog/8-seo-bugs-programmatic-seo-site/index.html": (
        "8 Programmatic SEO Bugs Causing \"Crawled – Not Indexed\"",
        "Fix thin comparison pages, unpruned tags, feed/form URLs in sitemaps, and boilerplate bloat that keep programmatic directories unindexed.",
        "Programmatic directories stall in \"Crawled – currently not indexed\" when sitemaps list feeds or form pages, auto-generated tag and comparison pages thin out the site, or every page shares most of its text. Noindex the weak routes, enrich the core pages and resubmit a clean sitemap."),
    "blog/index.html": (
        "SkillNest.dev Blog: Claude Code Skills, Fixes & Guides",
        "Practical guides on installing, debugging, securing and choosing Claude Code and AI agent skills, written from the SkillNest.dev directory data.",
        None),
    "tools/skill-md-validator/index.html": (
        "SKILL.md Validator: Check Frontmatter & Trigger Quality",
        "Check SKILL.md YAML frontmatter, required fields, description clarity, and script references before publishing or installing third-party skills.",
        None),
    "tools/pagesnap/index.html": (
        "PageSnap: Annotate Full-Page Screenshots for Claude Code",
        "Capture full-page browser screenshots, mark UI issues directly in Chrome, and hand clear visual feedback to Claude Code.",
        None),
}


def _apply_overrides(rel: str, content: str) -> str:
    import re as _re
    key = rel.lstrip("/")
    if key.startswith("submit/"):
        content = content.replace('content="index,follow,max-image-preview:large"', 'content="noindex,follow"')
    ov = PAGE_OVERRIDES.get(key)
    if not ov:
        return content
    title, desc, answer = ov
    t, d = esc(title), esc(desc)
    content = _re.sub(r"<title>.*?</title>", f"<title>{t}</title>", content, count=1, flags=_re.S)
    content = _re.sub(r'(<meta name="description" content=")[^"]*(")', lambda m: m.group(1) + d + m.group(2), content, count=1)
    content = _re.sub(r'(<meta property="og:title" content=")[^"]*(")', lambda m: m.group(1) + t + m.group(2), content, count=1)
    content = _re.sub(r'(<meta property="og:description" content=")[^"]*(")', lambda m: m.group(1) + d + m.group(2), content, count=1)
    content = _re.sub(r'(<meta name="twitter:title" content=")[^"]*(")', lambda m: m.group(1) + t + m.group(2), content, count=1)
    content = _re.sub(r'(<meta name="twitter:description" content=")[^"]*(")', lambda m: m.group(1) + d + m.group(2), content, count=1)
    if answer and "answer-box" not in content:
        box = ('<p class="answer-box" style="border-left:4px solid var(--accent,#2563eb);background:rgba(37,99,235,.06);'
               'padding:.8em 1em;border-radius:8px;margin:1em 0">' + f'<strong>Short answer:</strong> {answer}</p>')
        content = _re.sub(r"(</h1>)", r"\1" + box.replace("\\", "\\\\"), content, count=1)
    return content

OLD_URL_REDIRECTS = {
    "/skills/anthropics-skills-main/": "/skills/anthropics-skills/",
    "/skills/mirror-anthropic-cybersecurity-skills/": "/skills/anthropic-cybersecurity-skills/",
    "/skills/anthropicskilljar/": "/skills/anthropic-skilljar/",
    "/skills/awesome-claude-code-plugins/": "/best/",
    "/skills/awesome-claude-plugins/": "/best/",
    "//skills/open-design/": "/skills/open-design/",
    "/skills/https-github-com-anthropics-skills/": "/skills/anthropics-skills/",
    # Dec 22 2026: URLs Search Console reports as 404 (old compare pages, removed tags, skills without a page)
    "/skills/hermes-agent/": "https://github.com/NousResearch/hermes-agent",
    "/skills/humanizer-zh/": "https://github.com/op7418/Humanizer-zh",
    "/compare/browser-use-vs-awesome-claude-skills/": "/skills/browser-use/",
    "/compare/claude-code-game-studios-vs-awesome-agent-skills/": "/best/game-dev/",
    "/compare/graphify-vs-oh-my-openagent/": "/skills/graphify/",
    "/compare/ppt-master-vs-ai-agent-book/": "/best/presentations/",
    "/compare/deeptutor-vs-reverse-skill/": "/skills/deeptutor/",
    "/compare/pixelfx-vs-godogen/": "/skills/pixelfx/",
    "/compare/ui-ux-pro-max-skill-vs-hallmark/": "/skills/ui-ux-pro-max-skill/",
    "/compare/ui-ux-pro-max-skill-vs-open-design/": "/skills/ui-ux-pro-max-skill/",
    "/tag/maynorai/": "/?q=maynorai",
    "/tag/awesome/": "/best/",
    "/tag/code-generation/": "/best/",
    "/skills/https-github-com-anthropics-skills-tree-main-skills-frontend-design/": "/skills/anthropics-skills/",
    "/skills/everything-claude-code/": "/skills/ecc/",
    "/skills/https-github-com-mukul975-anthropic-cybersecurity-skills/": "/skills/anthropic-cybersecurity-skills/",
}

def _load_installs() -> dict:
    p = Path(__file__).resolve().parent.parent / "data" / "installs.json"
    try:
        return json.loads(p.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {"repos": {}, "trending": []}


INSTALLS = _load_installs()


def _repo_key(s: dict) -> str:
    m = _re.search(r"github\.com/([^/#?]+)/([^/#?]+)", s.get("repo_url") or "")
    return f"{m.group(1)}/{m.group(2)}".lower().removesuffix(".git") if m else ""


def weekly_installs(s: dict) -> int:
    k = _repo_key(s)
    return sum(t["weekly"] for t in INSTALLS.get("trending") or [] if t["source"] == k)


def total_installs(s: dict) -> int:
    return int(((INSTALLS.get("repos") or {}).get(_repo_key(s)) or {}).get("installs") or 0)


def _short_n(n: int) -> str:
    """476800 -> '476.8K', the way skills.sh shows counts (one decimal, no false precision)."""
    for div, suf in ((1_000_000_000, "B"), (1_000_000, "M"), (1_000, "K")):
        if n >= div:
            return f"{n / div:.1f}".rstrip("0").rstrip(".") + suf
    return str(n)


def installs_text(s: dict) -> str:
    """Total installs as text: exact for old API counts, 'about 476.8K' for counts read from skills.sh pages."""
    r = (INSTALLS.get("repos") or {}).get(_repo_key(s)) or {}
    n = int(r.get("installs") or 0)
    if not n:
        return ""
    return f"about {_short_n(n)}" if r.get("approx") else f"{n:,}"


def installs_partial(s: dict) -> int:
    """Number of skills the count covers when only some of the repo's skills were read, else 0."""
    r = (INSTALLS.get("repos") or {}).get(_repo_key(s)) or {}
    return int(r.get("skills") or 0) if r.get("partial") else 0


import guides as _guides
_GUIDES = _guides.load()


import re as _re_cf
_SCRIPT_SPLIT = _re_cf.compile(r"(<script\b[^>]*>.*?</script>)", _re_cf.S | _re_cf.I)
_AT_VERSION = _re_cf.compile(r"(?<=[\w.\-/])@(?=\d)")


def _no_cf_email(html_text: str) -> str:
    """Cloudflare's email obfuscation mistakes "package@1.2.3" for an email address and replaces it with
    "[email protected]" plus a /cdn-cgi/l/email-protection link (broke install commands on skill pages,
    site check issue #45). Writing that @ as &#64; keeps it out of the matcher; script blocks (JSON-LD,
    inline JS) are left untouched because entities are not decoded there."""
    parts = _SCRIPT_SPLIT.split(html_text)
    return "".join(x if i % 2 else _AT_VERSION.sub("&#64;", x) for i, x in enumerate(parts))


def write_file(rel: str, content: str) -> None:
    if rel.endswith(".html"):
        content = _apply_overrides(rel, content)
        content = _guides.apply(rel, content, _GUIDES)
        content = _no_cf_email(content)
    p = OUT / rel.lstrip("/")
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(content, encoding="utf-8")


def write_sitemap(urls: list[str], lastmods: dict | None = None) -> None:
    """Write grouped sitemap-<type>.xml files plus a sitemap.xml index.

    Only entries with a real lastmod get a <lastmod> tag; omitting it is better
    SEO than stamping every URL with today's date, which Google ignores or distrusts.
    """
    lastmods = lastmods or {}
    now = datetime.now(timezone.utc).strftime("%Y-%m-%d")

    buckets = {
        "skills":     [u for u in urls if u.startswith("/skills/")],
        "categories": [u for u in urls if u.startswith("/category/")],
        "tags":       [u for u in urls if u.startswith("/tag/")],
        "compare":    [u for u in urls if u.startswith("/compare/")],
        "best":       [u for u in urls if u.startswith("/best/")],
        "blog":       [u for u in urls if u.startswith("/blog/")],
        "tools":      [u for u in urls if u.startswith("/tools/")],
        "mcp":        [u for u in urls if u.startswith("/mcp/")],
    }
    taken = {u for group in buckets.values() for u in group}
    buckets["pages"] = [u for u in urls if u not in taken]

    def _entry(u: str) -> str:
        lm = lastmods.get(u)
        if lm:
            return f"<url><loc>{SITE_URL}{u}</loc><lastmod>{lm}</lastmod></url>"
        return f"<url><loc>{SITE_URL}{u}</loc></url>"

    written: list[tuple[str, str]] = []
    for name, group in buckets.items():
        if not group:
            continue
        items = "\n".join(_entry(u) for u in group)
        xml = (
            '<?xml version="1.0" encoding="UTF-8"?>\n'
            '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
            f"{items}\n</urlset>"
        )
        fname = f"sitemap-{name}.xml"
        write_file(fname, xml)
        group_lms = [lastmods.get(u) for u in group if lastmods.get(u)]
        written.append((fname, max(group_lms) if group_lms else now))

    idx_items = "\n".join(
        f"<sitemap><loc>{SITE_URL}/{f}</loc><lastmod>{lm}</lastmod></sitemap>"
        for f, lm in written
    )
    idx_xml = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<sitemapindex xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        f"{idx_items}\n</sitemapindex>"
    )
    write_file("sitemap.xml", idx_xml)

def write_robots() -> None:
    txt = f"User-agent: *\nAllow: /\nSitemap: {SITE_URL}/sitemap.xml\n"
    write_file("robots.txt", txt)


def write_rss(skills: list[dict]) -> None:
    now = datetime.now(timezone.utc).strftime("%a, %d %b %Y %H:%M:%S GMT")
    items = []
    for s in skills[:50]:
        items.append(f"""<item>
<title>{esc(s['name'])}</title>
<link>{SITE_URL}/skills/{esc(s['slug'])}/</link>
<guid>{SITE_URL}/skills/{esc(s['slug'])}/</guid>
<description>{esc(s.get('short_description', ''))}</description>
</item>""")
    rss = f"""<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0">
<channel>
<title>{SITE_NAME}</title>
<link>{SITE_URL}</link>
<description>{SITE_TAGLINE}</description>
<lastBuildDate>{now}</lastBuildDate>
{''.join(items)}
</channel>
</rss>"""
    write_file("rss.xml", rss)


CF_HEADERS = """# Cloudflare Pages custom headers
/*
X-Frame-Options: DENY
X-Content-Type-Options: nosniff
Referrer-Policy: strict-origin-when-cross-origin
Permissions-Policy: geolocation=(), microphone=(), camera=()
Strict-Transport-Security: max-age=31536000; includeSubDomains; preload
Cache-Control: public, max-age=0, s-maxage=86400, stale-while-revalidate=604800
CDN-Cache-Control: public, max-age=86400, stale-while-revalidate=604800

/*.xml
Cache-Control: public, max-age=3600, s-maxage=86400
CDN-Cache-Control: public, max-age=86400

/data/*
Cache-Control: public, max-age=3600
CDN-Cache-Control: public, max-age=3600
Access-Control-Allow-Origin: *

/rss.xml
X-Robots-Tag: noindex

/new/feed.xml
X-Robots-Tag: noindex

/safety/changes.xml
X-Robots-Tag: noindex

/skills/*/changes.xml
X-Robots-Tag: noindex

/api/v1/*
Cache-Control: public, max-age=3600
CDN-Cache-Control: public, max-age=3600
Access-Control-Allow-Origin: *
"""


PRIVACY_HTML = """<div class="wrap"><div class="detail" style="display:block;max-width:760px">
<h1>Privacy policy</h1>
<p class="short">Last updated: December 22, 2026</p>
<article class="long">
<p>SkillNest.dev (skillnest.dev) is a free directory of open-source Claude Code skills. This page explains what data is collected when you visit the site and how it is used.</p>
<h2>What we collect</h2>
<ul>
<li><strong>No accounts.</strong> SkillNest.dev has no sign-up or login, and we don't ask for your name, email or other personal details to browse the site.</li>
<li><strong>Weekly email (optional).</strong> If you sign up for SkillNest.dev Weekly, your email address (and name, if you give it) is stored by our email provider, Zoho Campaigns, and used only to send that newsletter. Every email has a one-click unsubscribe link, and we never sell or share the list.</li>
<li><strong>Analytics.</strong> We use Google Analytics (via Google Tag Manager) and Cloudflare Web Analytics to count visits and see which pages are useful. These tools record things like the pages you view, your approximate location (country/city), browser and device type, and how you arrived at the site. Cloudflare Web Analytics does not use cookies.</li>
<li><strong>Server logs.</strong> Our host, Cloudflare, processes IP addresses and request data to serve the site and protect it from abuse.</li>
<li><strong>What you send us.</strong> If you submit a skill or report an issue, that happens on GitHub and is public there, under GitHub's own privacy policy. If you contact us, we use your details only to reply.</li>
</ul>
<h2>Advertising and cookies</h2>
<p>SkillNest.dev does not currently show display ads, and no advertising cookies are set. If that changes, this page will be updated first and will say which ad network is used and how to opt out.</p>
<h2>How we use the data</h2>
<p>To run and improve the site, understand which content helps people, keep the site secure. We don't sell personal data.</p>
<h2>Your choices</h2>
<ul>
<li>Block or delete cookies in your browser settings. The site works without them.</li>
<li>Use a browser extension or setting that blocks analytics.</li>
</ul>
<h2>Children</h2>
<p>SkillNest.dev is a site for software developers and is not directed at children under 13.</p>
<h2>Changes</h2>
<p>If this policy changes, we'll update this page and the date at the top.</p>
<h2>Contact</h2>
<p>Questions about privacy: open an issue on <a href="https://github.com/skillnest-dev/awesome-safe-claude-skills/issues" rel="noopener">GitHub</a>.</p>
</article></div></div>"""

ABOUT_HTML = """<div class="wrap"><div class="detail" style="display:block;max-width:760px">
<h1>About SkillNest.dev</h1>
<p class="short">A free, independent directory of open-source skills for Claude Code and other AI coding agents.</p>
<article class="long">
<h2>What SkillNest.dev does</h2>
<p>Claude skills are scattered across thousands of GitHub repositories. SkillNest.dev collects them in one place, sorts them into categories and use-case guides, and shows for each skill what it does, when Claude uses it, how to install it, and whether its files contain anything you should check first.</p>
<ul>
<li><strong>Every skill page</strong> has copy-paste install commands for Claude Code, Codex and the skills CLI, plus a link to the source.</li>
<li><strong>An automated <a href="/safety/">safety scan</a></strong> reads each skill's files every week and flags things like remote scripts piped into a shell, auto-running hooks and credential access.</li>
<li><strong><a href="/best/">Best-of guides</a></strong> pick the strongest skills for a task, from SEO to slide decks.</li>
<li><strong>Free tools</strong> such as the <a href="/tools/skill-md-validator/">SKILL.md validator</a> help authors ship skills that load and trigger.</li>
<li><strong>Our own skills:</strong> <a href="/skills/skill-doctor/">skill-doctor</a>, <a href="/skills/skill-scout/">skill-scout</a>, <a href="/skills/humblebrag/">humblebrag</a> and <a href="/skills/polymarket-brief/">polymarket-brief</a>.</li>
</ul>
<h2>How skills get listed</h2>
<p>Skills are found by scanning public GitHub repositories, and authors can <a href="/submit/">submit their own</a>. Listings are free. Rankings use relevance and GitHub stars; nobody can pay to change a skill's safety result.</p>
<h2>Independence</h2>
<p>SkillNest.dev is a community project. It is not affiliated with, endorsed by or sponsored by Anthropic. "Claude" and "Claude Code" are trademarks of Anthropic. Skills listed here are made by their own authors and licensed under their own terms.</p>
<h2>How the site is funded</h2>
<p>SkillNest.dev is free to use. It shows no display ads and has no affiliate links; it is run as an independent project, and a paid plan for teams is planned (see <a href="/teams/">SkillNest for teams</a>). Details on data and cookies are in the <a href="/privacy/">privacy policy</a>.</p>
<h2 id="contact">Contact</h2>
<p>Email: <a href="mailto:hi@skillnest.dev">hi@skillnest.dev</a>. We read every message.</p>
<p>Found a wrong listing, a broken link or a bad safety result? You can also open an issue on <a href="https://github.com/skillnest-dev/awesome-safe-claude-skills/issues" rel="noopener">GitHub</a>. Skill authors can ask to update or remove their listing the same way.</p>
</article></div></div>"""

CF_REDIRECTS = """# Cloudflare Pages redirects
/*    /404.html    404
"""

NOT_FOUND = """<!doctype html>
<html lang="en"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>404 — """ + SITE_NAME + """</title><meta name="robots" content="noindex">
<style>body{font:16px/1.5 ui-sans-serif,system-ui,sans-serif;background:#0a0a0f;color:#e8eaed;min-height:100vh;display:flex;align-items:center;justify-content:center;margin:0;text-align:center;padding:20px}.b{max-width:420px}h1{font-size:56px;color:#a78bfa;margin:0 0 10px}h2{color:#fff;font-weight:600;margin:0 0 16px;font-size:20px}p{color:#9aa0a6;margin:0 0 24px}a{color:#a78bfa;text-decoration:none;font-weight:600;border:1px solid #a78bfa;padding:10px 20px;border-radius:8px;display:inline-block}a:hover{background:#a78bfa;color:#000}</style>
<script>(function(w,d,s,l,i){w[l]=w[l]||[];w[l].push({'gtm.start':new Date().getTime(),event:'gtm.js'});var f=d.getElementsByTagName(s)[0],j=d.createElement(s),dl=l!='dataLayer'?'&l='+l:'';j.async=true;j.src='https://www.googletagmanager.com/gtm.js?id='+i+dl;f.parentNode.insertBefore(j,f);})(window,document,'script','dataLayer','GTM-NV5B9DJX');</script>
</head><body><div class="b"><h1>404</h1><h2>Skill not found</h2>
<p id="nf-msg">This skill may have been removed, renamed, or never existed.</p>
<div id="nf-skill" style="text-align:left"></div>
<a href="/">← Browse all skills</a></div>
<script>(function(){var m=location.pathname.match(/^\\/skills\\/([a-z0-9._-]+)\\/?$/i);if(!m)return;
fetch('/api/v1/skills/'+m[1].toLowerCase()+'.json').then(function(r){return r.ok?r.json():null}).then(function(s){if(!s)return;
var e=function(x){return String(x==null?'':x).replace(/[&<>"']/g,function(c){return{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]})};
var v={low:'Low risk',review:'Review first',high:'High risk'}[(s.safety||{}).verdict]||'Not scanned';
var repo=(s.repo_url||'').replace('https://github.com/','');
document.querySelector('h2').textContent=s.name;
document.getElementById('nf-msg').textContent='SkillNest.dev lists this skill but has no full page for it yet.';
document.getElementById('nf-skill').innerHTML='<p style="color:#e8eaed">'+e(s.description)+'</p><p style="color:#9aa0a6;margin:0 0 8px">Safety scan: <b style="color:#fff">'+e(v)+'</b> · '+e(s.stars)+' GitHub stars</p>'+
'<pre style="background:#14141c;border:1px solid #2a2a38;border-radius:8px;padding:10px;overflow-x:auto;font-size:13px;color:#e8eaed;margin:0 0 16px">'+e((s.install||{}).claude_code||'')+'</pre>'+
'<p style="margin:0 0 16px"><a style="margin:0 8px 8px 0" href="'+e(s.repo_url)+'" rel="nofollow noopener">GitHub →</a><a style="margin:0 0 8px" href="/tools/skill-safety-checker/?repo='+encodeURIComponent(repo)+'">Full scan →</a></p>';
}).catch(function(){})})();</script>
</body></html>"""


# --- Data cleanup at build time (scraper output stays untouched) ---------------
import re as _re
import extras as X
import safety_page as SV
import subskills_view as SUB
SUBS = SUB.load()
from editorial import take_html as _take_html
CSS += SV.CSS.replace('<style>', '').replace('</style>', '')
try:
    from troubleshoot_posts import TROUBLESHOOT_POSTS
except ImportError:
    TROUBLESHOOT_POSTS = []

FAKE_SEEDS = {"claude-api", "code-review", "dataviz", "deep-research", "docs",
              "google-workspace", "loop", "plugin-authoring", "schedule"}
LEAKED = {"claude-code", "free-claude-code", "system-prompts-leaks"}
# Fake "installer"/crack repos that bait searches for popular skills
SCAM_RX = _re.compile(r"activation key|pre-?activated|\\bcrack(ed)?\\b|keygen|serial key|setup installer|full version", _re.I)
# Curated lists, tutorials and templates: useful repos, but not installable skills.
NON_SKILL_RX = _re.compile(
    r"github\.com/[^/]+/awesome[-_]|github\.com/f/prompts\.chat|github\.com/shareAI-lab/learn-claude-code"
    r"|github\.com/anthropics/skills/tree/main/(spec|template)/?$"
    r"|github\.com/[^/]+/https?-github|github\.com/[^/]+/gh-repo-clone-",  # copies named after another repo URL
    _re.I,
)
SEED_URLS = {s: f"https://github.com/anthropics/skills/tree/main/skills/{s}"
             for s in ("docx", "pdf", "pptx", "xlsx", "skill-creator")}
SEED_URLS["security-review"] = "https://github.com/anthropics/claude-code-security-review"
SKILL_RX = _re.compile(r"claude|skill|\bmcp\b|anthropic|codex|agent", _re.I)
CATEGORY_OVERRIDES = {slug: cat for cat, slugs in {
    "game-dev": ["godogen", "godotmaker"],
    "security": ["vet-skill"],
    "design": ["oil-ui", "motion-dev-animations-skill"],
    "content-creation": ["narrator-ai-cli-skill", "nano-banana-pro-prompts-recommend-skill", "banana-claude",
                         "video-fetcher-to-markdown", "claude-shorts", "humanizer-skill", "html-explainer",
                         "claude-repurpose", "khan-explainer"],
    "business": ["court-skill", "hiring-panel-skill", "hormozi-skills", "on-page-seo",
                 "product-manager-skills", "orangeo-ai-visibility-skill"],
    "meta": ["one-skill-to-rule-them-all", "soul-md", "skillcompass", "attention-control"],
    "development": ["pinme", "chisle", "antivibe", "claude-skill-web-clone", "abide", "ai-agent-team",
                    "claude-code-rails-upgrade-skill", "building-with-typesafe-jev", "dex"],
    "research": ["answer-me-with-html", "llm-council-skill", "grazer-skill"],
    "document-processing": ["ai-doc-gen"],
    "reference": ["claude-code-for-beginners"],
    "integrations": ["application-skills", "vast-cli", "aelf-skills"],
    "automation": ["job-application-agent"],
    "lifestyle": ["qingsheng-skill"],
}.items() for slug in slugs}
# Hand-checked fixes for high-star skills the automatic guess got wrong
CATEGORY_OVERRIDES.update({
    "skill-tidy": "meta", "skill-compare": "meta", "ecc": "meta", "hermes-agent": "meta", "agency-agents": "meta", "gstack": "meta", "paperclip": "meta",
    "firecrawl": "automation", "scrapling": "automation", "agent-reach": "automation",
    "graphify": "development", "automater-recall": "development", "impeccable": "design", "kami": "document-processing", "book-to-skill": "document-processing", "hyperframes": "content-creation", "ruview": "other",
})
CATEGORY_RULES = [(c, _re.compile(p, _re.I)) for c, p in [
    ("game-dev", r"\bgodot|\bgames?\b|game.?dev|\bunity\b|\bbevy\b|\bunreal\b|minecraft|redstone"),
    ("security", r"security|pentest|vulnerab|\bctf\b|exploit|malware|\bcve\b"),
    ("business", r"\bseo\b|\baso\b|app store optim|marketing|\bsales\b|\bads\b|resume|\bjobs?\b|career|product.?manag|startup|e-?commerce|\becom\b|finance|trading|\bstocks?\b|investor|consult"),
    ("research", r"research|\bpapers?\b|arxiv|literature|scholar|scientific|science|patent|academic|thesis"),
    ("automation", r"automat|workflow|\bcron\b|browser|scrap|crawl|n8n|zapier"),
    ("design", r"\bui\b|ui-ux|\bux\b|design|figma|tailwind|frontend|\bcss\b|\bfonts?\b|branding"),
    ("document-processing", r"\bpdf\b|docx|\bword\b|pptx|powerpoint|\bppt\b|\bslides?\b|presentation|excel|xlsx|spreadsheet|\bhwp\b|document"),
    ("content-creation", r"video|\bimages?\b|\btts\b|youtube|tiktok|douyin|kuaishou|podcast|writing|copywrit|humaniz|social media|linkedin|\bfilm\b|broll|talking head|explainer|animation|motion"),
    ("charts", r"\bcharts?\b|visuali[sz]|dashboard|diagram|mermaid|\bplots?\b|infographic|drawio|\bfigures?\b"),
    ("integrations", r"\bmcp\b|integration|slack|notion|\bapis?\b|telegram|discord|wordpress|google maps|spotify"),
    ("meta", r"skill.?(manag|creator|builder|validat|lint|doctor)|prompt|\bmemory\b|context engineer|meta.?skill|skills? (hub|collection|library|pack|marketplace)|awesome|plugins?,? (and )?agents|subagents?|agent (team|framework|toolkit|rules)|second brain|knowledge|\bwiki\b|\bnotes?\b|obsidian"),
    ("development", r"\bcode\b|coding|\bdevs?\b|developer|refactor|\btests?\b|testing|\bgit\b|github|programming|framework|react|python|\brust\b|typescript|\bsql\b|database|\bios\b|android|swift|backend|devops|deploy|leetcode"),
]]


def guess_category(s: dict) -> str | None:
    """Name first, then description, then tags: the first rule that matches the most specific text wins."""
    texts = [
        " ".join([s.get("name") or "", (s.get("slug") or "").replace("-", " ")]),
        s.get("short_description") or "",
        " ".join(s.get("tags") or []).replace("-", " "),
    ]
    for t in texts:
        for cat, rx in CATEGORY_RULES:
            if rx.search(t):
                return cat
    return None


DUP_SLUGS: dict[str, str] = {}  # dropped duplicate slug -> kept slug


# Accepted author submissions (data/submitted.json) are checked by hand, so the keyword filter below
# never drops them, and the build fails if one ends up without a page (see check_submitted_pages).
try:
    _SUBMITTED_SLUGS = set(json.loads((Path(__file__).resolve().parent.parent / "data" / "submitted.json")
                                      .read_text(encoding="utf-8")).get("skills", {}))
except (OSError, ValueError):
    _SUBMITTED_SLUGS = set()


def check_submitted_pages(out_dir) -> list[str]:
    """Accepted submissions whose skill page or badge was not written."""
    return sorted(sl for sl in _SUBMITTED_SLUGS
                  if not (out_dir / "skills" / sl / "index.html").exists() or not (out_dir / "badge" / f"{sl}.svg").exists())


def clean_skills(raw: list[dict]) -> list[dict]:
    out: list[dict] = []
    seen: set[str] = set()
    seen_repo: dict[tuple, str] = {}
    for s in raw:
        slug = s.get("slug", "")
        for _k in ("short_description", "long_description"):  # some repos put raw README HTML in their description
            if s.get(_k) and "<" in s[_k]:
                s[_k] = _re.sub(r"\s+", " ", _re.sub(r"<[^>]+>", " ", s[_k])).strip()
        if slug in FAKE_SEEDS or slug in LEAKED:
            continue
        if NON_SKILL_RX.search(s.get("repo_url") or "") and slug not in OWN_SKILLS:
            continue  # curated list / tutorial / template, not a skill
        if SCAM_RX.search(" ".join([s.get("name") or "", s.get("short_description") or "", s.get("long_description") or ""])):
            continue  # fake installer / cracked-software bait
        text = " ".join([s.get("name") or "", slug, s.get("short_description") or "",
                         " ".join(s.get("tags") or [])]).lower()
        if slug in SEED_URLS:
            s["repo_url"] = s["author_url"] = SEED_URLS[slug]
        elif not SKILL_RX.search(text) and slug not in _SUBMITTED_SLUGS:
            continue  # not a Claude skill (generic awesome-lists etc.)
        tidy_skill(s)
        if slug in CATEGORY_OVERRIDES:
            s["category"] = CATEGORY_OVERRIDES[slug]
        else:
            s["category"] = guess_category(s) or s.get("category") or "other"
        if not s.get("short_description"):
            s["short_description"] = f"{s.get('name', slug)} — a Claude Code skill by {s.get('author', 'unknown')}."
        if slug in ("skills", "claude-skills"):
            m = _re.search(r"github\.com/([^/]+)/([^/#?]+)", s.get("repo_url") or "")
            if m:
                s["slug"] = f"{m.group(1)}-{m.group(2)}".lower()
        if s["slug"] in seen:
            continue
        # The same skill can arrive twice under two slugs (e.g. a repo whose owner was renamed,
        # shadcn/ui -> shadcn-ui/ui). Keep the first one, send the other slug to it.
        dup_key = ((s.get("repo_url") or "").rstrip("/").lower(), (s.get("name") or "").lower(),
                   (s.get("short_description") or "").strip())
        if dup_key[0] and dup_key in seen_repo:
            DUP_SLUGS[s["slug"]] = seen_repo[dup_key]
            continue
        seen_repo[dup_key] = s["slug"]
        seen.add(s["slug"])
        s["featured"] = False
        out.append(s)
    claude_tagged = [x for x in out if any("claude" in t for t in (x.get("tags") or []))]
    for s in sorted(claude_tagged, key=lambda x: -(x.get("stars") or 0))[:6]:
        s["featured"] = True
    return out


# --- SEO helpers ---------------------------------------------------------------


# Tools that install with their own script, not by copying a folder into ~/.claude/skills/.
INSTALL_OVERRIDES = {
    "project-architect": ("git clone https://github.com/Druthulu/ProjectArchitect.git /tmp/pa3\n"
                          "/tmp/pa3/project-architect-3.0/install.sh --dry-run   # shows what it would change; run again without --dry-run"),
}


def install_cmd(s: dict) -> str:
    slug = s["slug"]
    if slug in INSTALL_OVERRIDES:
        return INSTALL_OVERRIDES[slug]
    repo = (s.get("repo_url") or "").rstrip("/")
    base, _, sub = repo.partition("/tree/")
    if sub and "/" in sub:
        path = sub.split("/", 1)[1]
        return (f"git clone --depth 1 {base}.git /tmp/{slug}-src\n"
                f"cp -r /tmp/{slug}-src/{path} ~/.claude/skills/{slug}")
    coll = (s.get("meta") or {}).get("skill_md_path", "")
    if coll and "/" in coll:
        parent = coll.rsplit("/", 1)[0]
        return (f"git clone --depth 1 {repo}.git /tmp/{slug}-src\n"
                f"cp -r /tmp/{slug}-src/{parent}/* ~/.claude/skills/")
    return f"git clone --depth 1 {repo}.git ~/.claude/skills/{slug}"


def faq_block(s: dict, cmd: str, all_skills: list[dict] | None = None) -> tuple[str, str]:
    name, author = s["name"], s.get("author", "its author")
    cat = s.get("category", "other")
    desc = s.get("long_description") or s.get("short_description") or ""
    stars = s.get("stars") or 0
    qa = [
        (f"What is {name}?", desc or f"{name} is a Claude Code skill by {author}."),
        (f"How do I install {name} in Claude Code?",
         f"Clone it into your personal skills folder: {cmd.replace(chr(10), ' && ')} — Claude Code picks it up automatically."),
    ]
    r = s.get("safety") or {}
    v = r.get("verdict")
    if v in ("low", "review", "high"):
        flags = sorted({f.get("label") for f in (r.get("findings") or []) if f.get("severity") in ("medium", "high") and f.get("label")})
        base = {"low": f"Our automated scan of {int(r.get('files_scanned') or 0)} files in {name} found no risky patterns",
                "review": f"Our automated scan of {int(r.get('files_scanned') or 0)} files in {name} found nothing malicious but flagged things worth reviewing",
                "high": f"Our automated scan of {name} matched high-risk patterns"}[v]
        detail = (": " + "; ".join(flags[:4]).lower()) if flags else ""
        code = "" if not r.get("has_code") else " It ships scripts, so read them before installing."
        qa.append((f"Is {name} safe to install?",
                   f"{base}{detail} (scan of {r.get('scanned_at') or 'this week'}).{code}"))
    # A hand-written answer (content/quick-answers.json) is the most accurate thing on the page: put its question
    # first, and when the project does not install by cloning one folder, drop the generic git clone answer.
    hand = QUICK_ANSWERS.get(s["slug"])
    if hand:
        plain = " ".join(html.unescape(_re.sub(r"<[^>]+>", " ", hand["a"])).split())
        if hand.get("no_generic_cmd") or "install" in hand["q"].lower():
            qa = [x for x in qa if not x[0].startswith("How do I install")]
        qa.insert(0, (hand["q"], plain))
    alts = alternatives(s, all_skills) if all_skills else []
    if alts:
        names = ", ".join(a.get("name") or a["slug"] for a in alts)
        qa.append((f"What are alternatives to {name}?", f"Closest alternatives: {names}."))
    else:
        qa.append((f"What are alternatives to {name}?",
                   f"Browse other {cat.replace('-', ' ')} skills in the {cat.replace('-', ' ').title()} category of this directory."))
    items = "".join(f"<h3 style=\"font-size:16px;color:#fff;margin:18px 0 6px\">{esc(q)}</h3><p>{esc(a)}</p>" for q, a in qa)
    html_block = f'<div class="section-h">FAQ</div>\n<div class="faq">{items}</div>'
    data = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in qa]}
    return html_block, f'<script type="application/ld+json">{json.dumps(data, ensure_ascii=False)}</script>'


GENERIC_TAGS = {
    "claude-code", "claude-skills", "agent-skills", "claude", "codex", "ai", "skills", "skill",
    "claude-skill", "agent-skill", "ai-agents", "agents", "llm", "anthropic", "cursor", "gemini-cli",
    "mcp", "claude-ai", "ai-tools", "automation", "productivity", "developer-tools", "agentic-ai",
    "openai", "claude-code-skills", "claude-code-skill", "gemini", "copilot", "opencode", "windsurf",
    "vibe-coding", "ai-agent", "agent", "prompt-engineering",
    "chatgpt", "gpt", "deepseek", "vibecoding", "claude-code-plugin", "claude-plugin", "ai-skill", "code",
    "artificial-intelligence", "generative-ai", "cli", "devtools", "plugin", "agentic", "coding-agent",
}


def compare_pairs(skills: list[dict], per_skill: int = 3, limit: int = 60,
                  min_shared: int = 2, min_stars: int = 50) -> list[tuple[dict, dict]]:
    """Pair skills that are real alternatives to each other.

    Two skills are paired only when they share at least `min_shared` specific tags
    (generic tags such as "claude-code" do not count). More overlap and more combined
    stars rank first, and each skill appears in at most `per_skill` pairs so a few
    popular skills do not dominate. Unrelated top-of-category pairs (the old
    behaviour) produced thin pages nobody searches for, so they are no longer built.
    """
    def spec(s: dict) -> set[str]:
        return {t.lower() for t in (s.get("tags") or [])} - GENERIC_TAGS

    pool = [s for s in skills
            if s.get("category", "other") != "other" and (s.get("stars") or 0) >= min_stars]
    tagsets = [spec(s) for s in pool]
    cands = []
    for i in range(len(pool)):
        for j in range(i + 1, len(pool)):
            shared = len(tagsets[i] & tagsets[j])
            if shared >= min_shared:
                stars = (pool[i].get("stars") or 0) + (pool[j].get("stars") or 0)
                cands.append((shared, stars, i, j))
    cands.sort(key=lambda c: (-c[0], -c[1]))

    used: dict[str, int] = {}
    pairs: list[tuple[dict, dict]] = []
    for _, _, i, j in cands:
        a, b = pool[i], pool[j]
        if used.get(a["slug"], 0) >= per_skill or used.get(b["slug"], 0) >= per_skill:
            continue
        pairs.append((a, b))
        used[a["slug"]] = used.get(a["slug"], 0) + 1
        used[b["slug"]] = used.get(b["slug"], 0) + 1
        if len(pairs) >= limit:
            break
    return pairs


# --- SEO round 2 ---------------------------------------------------------------
CAT_TOPIC = {
    "automation": "automating workflows, browsers and recurring tasks",
    "business": "marketing, SEO, sales, hiring and product work",
    "charts": "data analysis, SQL, dashboards and visualization",
    "content-creation": "video, images, writing and social content",
    "design": "UI/UX, frontend design and animation",
    "development": "coding, refactoring, testing and shipping software",
    "document-processing": "PDF, Word, Excel, Markdown and notes",
    "game-dev": "building games with Godot, Unity, Bevy and the web",
    "integrations": "MCP servers, APIs and third-party apps",
    "lifestyle": "everyday life and personal use",
    "meta": "managing prompts, memory, context and other skills",
    "reference": "learning Claude Code and reference material",
    "research": "research, papers and multi-source synthesis",
    "security": "security audits, pentesting and code review",
}


def by_stars(items: list[dict]) -> list[dict]:
    return sorted(items, key=lambda x: -(x.get("stars") or 0))


def category_desc(cat: str, items: list[dict]) -> str:
    top = ", ".join(s["name"] for s in by_stars(items)[:3])
    topic = CAT_TOPIC.get(cat, cat.replace("-", " "))
    return (f"{len(items)} open-source Claude Code skills for {topic}, ranked by GitHub stars "
            f"with one-line install commands. Top picks: {top}.")


def list_insights(items: list[dict], label: str) -> str:
    """Data summary unique to each category/best page: activity, safety scan, what ships."""
    n = len(items)
    if n < 3:
        return ""
    from datetime import date, timedelta
    sf = lambda s: s.get("safety") or {}
    mt = lambda s: s.get("meta") or {}
    authors = len({s.get("author") for s in items if s.get("author")})
    stars = sorted((s.get("stars") or 0) for s in items)
    med = stars[n // 2]
    ver = [sf(s).get("verdict") for s in items]
    low, rev, high = ver.count("low"), ver.count("review"), ver.count("high")
    unscanned = n - low - rev - high
    code = sum(1 for s in items if sf(s).get("has_code") or mt(s).get("has_scripts"))
    hooks = sum(1 for s in items if sf(s).get("hooks"))
    mkt = sum(1 for s in items if mt(s).get("has_marketplace"))
    cutoff = (date.today() - timedelta(days=90)).isoformat()
    pushed = lambda s: str(mt(s).get("pushed_at") or s.get("updated_at") or "")[:10]
    active = sum(1 for s in items if pushed(s) and pushed(s) >= cutoff)
    ranked = by_stars(items)
    top = ranked[0]
    fresh = max(items, key=pushed)
    plain = [s for s in ranked if sf(s).get("verdict") == "low" and not (sf(s).get("has_code") or mt(s).get("has_scripts"))]
    link = lambda s: f'<a href="/skills/{esc(s["slug"])}/">{esc(s["name"])}</a>'
    scan = f"{low} found no risky patterns, {rev} flagged something worth reviewing"
    scan += f", {high} matched high-risk patterns" if high else ", none matched high-risk patterns"
    if unscanned:
        scan += f", {unscanned} not scanned yet"
    li = [
        f"<li><strong>{n} skills</strong> from {authors} different authors; the median skill has {fmt_stars(med)} GitHub stars.</li>",
        f"<li><strong>{active} of {n}</strong> had a commit in the last 90 days.</li>",
        f'<li>Our <a href="/safety/">safety scan</a>: {scan}.</li>',
        f"<li>{code} ship scripts or code that can run on your machine{f' ({hooks} with auto-running hooks)' if hooks else ''}; {n - code} are instructions only.</li>",
    ]
    if mkt:
        li.append(f"<li>{mkt} can be added as a Claude Code plugin marketplace.</li>")
    picks = [f"Most starred: {link(top)} ({fmt_stars(top.get('stars'))} ★) &mdash; {esc((top.get('short_description') or '').rstrip('. ') + '.')}"]
    if pushed(fresh) and fresh is not top:
        picks.append(f"Most recently updated: {link(fresh)} (last commit {pushed(fresh)}).")
    if plain and plain[0] is not top:
        picks.append(f"Lowest-risk place to start: {link(plain[0])}, which is instructions only and passed the safety scan cleanly.")
    elif plain:
        picks.append("It is also instructions only and passed the safety scan cleanly, so it is a low-risk place to start.")
    return (f'<section class="detail" style="display:block;padding-top:0"><h2>{esc(label)} skills at a glance</h2>'
            f'<ul>{"".join(li)}</ul><p>{" ".join(picks)}</p>'
            f'<p style="color:var(--muted);font-size:14px">Figures come from GitHub and our weekly scan of each skill\'s files, updated {date.today().isoformat()}.</p></section>')


def breadcrumb_jsonld(s: dict) -> str:
    cat = s.get("category", "other")
    data = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "Home", "item": f"{SITE_URL}/"},
        {"@type": "ListItem", "position": 2, "name": cat.replace("-", " ").title(), "item": f"{SITE_URL}/category/{cat}/"},
        {"@type": "ListItem", "position": 3, "name": s["name"], "item": f"{SITE_URL}/skills/{s['slug']}/"},
    ]}
    return f'<script type="application/ld+json">{json.dumps(data, ensure_ascii=False)}</script>'


def website_jsonld() -> str:
    org = {"@type": "Organization", "@id": f"{SITE_URL}/#org", "name": SITE_NAME, "alternateName": ["SkillNest", "skillnest.dev"],
           "url": f"{SITE_URL}/", "logo": f"{SITE_URL}/logo-512.png",
           "description": "Directory of Claude Code skills, safety-scanned every week.",
           "email": "hi@skillnest.dev",
           "sameAs": ["https://github.com/skillnest-dev",
                      "https://github.com/skillnest-dev/awesome-safe-claude-skills",
                      "https://www.npmjs.com/package/skillnest-mcp",
                      "https://chromewebstore.google.com/detail/fbkoglodbbajpplofjdllhemakagndpk",
                      "https://dev.to/donaltay99"]}
    site = {"@type": "WebSite", "@id": f"{SITE_URL}/#website", "name": SITE_NAME, "alternateName": ["SkillNest", "skillnest.dev"],
            "url": f"{SITE_URL}/", "publisher": {"@id": f"{SITE_URL}/#org"},
            "potentialAction": {"@type": "SearchAction", "target": f"{SITE_URL}/?q={{search_term_string}}",
                                "query-input": "required name=search_term_string"}}
    data = {"@context": "https://schema.org", "@graph": [org, site]}
    return f'<script type="application/ld+json">{json.dumps(data, ensure_ascii=False)}</script>'


_SEARCH_STOP = set("""a an and are as at be by can for from has have how i in into is it its of on or that the this to use used uses using when with you your will what which who why also any all more most other than then them they these those via about after before over under only just like such each every some many much very not no yes do does did get gets make makes made help helps let lets need needs want wants skill skills claude code agent agents tool tools based new own one two way ways work works file files""".split())


def _stem(w: str) -> str:
    for suf in ("ing", "ies", "es", "ed", "s"):
        if len(w) > len(suf) + 3 and w.endswith(suf):
            return w[: -len(suf)] + ("y" if suf == "ies" else "")
    return w


def _search_keywords(s: dict, limit: int = 10) -> str:
    """Words from the long description and triggers that the short fields do not already cover."""
    base = " ".join([s.get("name") or "", s.get("slug") or "", s.get("short_description") or "",
                     " ".join(s.get("tags") or []), s.get("category") or ""]).lower()
    have = {_stem(w) for w in _re.findall(r"[a-z0-9]+", base)}
    src = " ".join([" ".join(s.get("triggers") or []), s.get("long_description") or ""]).lower()
    out: list[str] = []
    for w in _re.findall(r"[a-z][a-z0-9]{3,}", src):
        st = _stem(w)
        if w in _SEARCH_STOP or st in have or len(w) > 18:
            continue
        have.add(st)
        out.append(st)
        if len(out) >= limit:
            break
    return " ".join(out)


def _derived_install(s: dict) -> str:
    """Same rule the search script uses in the browser (cases 1 and 3 of install_cmd)."""
    slug = s["slug"]
    repo = (s.get("repo_url") or "").rstrip("/")
    base, _, sub = repo.partition("/tree/")
    if sub and "/" in sub:
        path = sub.split("/", 1)[1]
        return f"git clone --depth 1 {base}.git /tmp/{slug}-src\ncp -r /tmp/{slug}-src/{path} ~/.claude/skills/{slug}"
    return f"git clone --depth 1 {repo}.git ~/.claude/skills/{slug}"


_GENERIC_TAGS = {"claude-code", "agent-skills", "claude-skills", "ai-agents", "claude-code-plugin", "claude-code-skills",
                 "claude", "skills", "skill", "agent-skill", "claude-skill", "claude-code-skill", "anthropic", "ai",
                 "claude-ai", "agent", "agents", "ai-agent", "claude-plugin", "claude-code-plugins"}


def _collection_parent(s: dict):
    """For a collection repo whose install copies parent/* : return parent if that is the exact install line."""
    slug, repo = s["slug"], (s.get("repo_url") or "").rstrip("/")
    m = _re.fullmatch(rf"git clone --depth 1 {_re.escape(repo)}\.git /tmp/{_re.escape(slug)}-src\ncp -r /tmp/{_re.escape(slug)}-src/(.+)/\* ~/\.claude/skills/", s.get("install") or "")
    return m.group(1) if m else None


def search_html() -> str:
    topics = [[slug, label, rx] for slug, label, rx in BEST_TOPICS]
    return SEARCH_HTML.replace("__TOPICS__", json.dumps(topics).replace("</", "<\\/"))


SEARCH_HTML = """<div class="search"><input id="q" type="search" placeholder="Search skills…" aria-label="Search skills" autocomplete="off"><button type="button" id="qScripts" aria-pressed="false" style="padding:0 14px;border-radius:10px;border:1px solid var(--border);background:var(--card);color:var(--fg);font-size:13px;cursor:pointer;white-space:nowrap">Has scripts</button><button type="button" id="qLow" aria-pressed="false" style="padding:0 14px;border-radius:10px;border:1px solid #1f5f45;background:var(--card);color:#34d399;font-size:13px;cursor:pointer;white-space:nowrap">&#10003; Low risk</button></div>
<div id="results" class="grid" style="margin-top:16px"></div>
<script>
(function(){
  var q=document.getElementById('q'),qs=document.getElementById('qScripts'),ql=document.getElementById('qLow'),out=document.getElementById('results'),data=null,onlyScripts=false,onlyLow=false;
  function hasScr(s){return !!s.has_scripts;}
  if(window.innerWidth>700)q.placeholder='Search skills by name, tag or use case… (press /)';
  function esc(s){return String(s==null?'':s).replace(/[&<>"']/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c];});}
  function fmtStars(n){n=n||0;return n>=1000?(Math.round(n/100)/10)+'k':String(n);}
  function card(s){var scr=(s.low?'<span class="chip" style="color:#34d399">&#10003; Low risk</span>':'')+(hasScr(s)?'<span class="chip">has scripts</span>':'');var gh=s.repo_url?'<a href="'+esc(s.repo_url)+'" rel="noopener" aria-label="'+esc(s.name+' on GitHub')+'" style="margin-left:8px;font-size:12px;opacity:.85">GitHub &rarr;</a>':'';return '<article class="card"><h3><a href="'+(s.page===false?esc(s.repo_url):'/skills/'+esc(s.slug)+'/')+'">'+esc(s.name)+'</a></h3><p>'+esc(s.short_description)+'</p><div class="meta"><span class="chip">'+esc(s.category)+'</span><span>'+fmtStars(s.stars)+' \u2605</span><span>by '+esc(s.author||String(s.repo_url||'').split('/')[3]||'')+'</span>'+scr+'</div><div style="margin-top:10px;display:flex;align-items:center;flex-wrap:wrap;gap:4px"><button type="button" data-cmd="'+esc(inst(s))+'" style="font-size:12px;padding:4px 10px;border-radius:6px;border:1px solid rgba(127,127,127,.45);background:transparent;color:inherit;cursor:pointer">Copy install command</button>'+gh+'</div></article>';}
  var sortMode='best';
  var TOPICS=__TOPICS__.map(function(t){try{return [t[0],t[1],new RegExp(t[2],'i')];}catch(e){return null;}}).filter(Boolean);
  var STOP={};'a an and are as at be by can for from how i in into is it of on or that the this to use with my me want need help skill skills claude code tool'.split(' ').forEach(function(w){STOP[w]=1;});
  var SOFT={};'remove delete find create build generate make add get manage convert run check do turn set show list update'.split(' ').forEach(function(w){SOFT[w]=1;});
  var SYN={dedupe:'duplicat',dedup:'duplicat',duplicate:'duplicat',duplicates:'duplicat',spreadsheet:'excel csv',excel:'spreadsheet xlsx',csv:'spreadsheet',clean:'cleanup',cleaning:'clean',row:'spreadsheet csv excel table',rows:'spreadsheet csv excel table',table:'spreadsheet csv',tables:'spreadsheet csv',pdf:'document',doc:'document docx',docs:'documentation document',slides:'presentation pptx',ppt:'presentation pptx',deck:'presentation slides',js:'javascript',ts:'typescript',py:'python',k8s:'kubernetes',db:'database sql',test:'testing',tests:'testing',bug:'debug',bugs:'debug',ui:'design frontend',ux:'design',seo:'search',email:'mail',mail:'email',scrape:'scraping crawl',image:'images',video:'videos',chart:'charts visualization',graph:'chart'};
  function stem(w){var x=[['ing',3],['ies',3],['es',2],['ed',2],['s',1]];for(var i=0;i<x.length;i++){if(w.length>x[i][1]+3&&w.slice(-x[i][1])===x[i][0])return w.slice(0,-x[i][1])+(x[i][0]==='ies'?'y':'');}return w;}
  function inst(s){if(s.install)return s.install;var r=String(s.repo_url||'').replace(/\\/+$/,'');if(s.ip!=null)return 'git clone --depth 1 '+r+'.git /tmp/'+s.slug+'-src\\ncp -r /tmp/'+s.slug+'-src/'+s.ip+'/* ~/.claude/skills/';var i=r.indexOf('/tree/');if(i>-1){var sub=r.slice(i+6),j=sub.indexOf('/');if(j>-1)return 'git clone --depth 1 '+r.slice(0,i)+'.git /tmp/'+s.slug+'-src\\ncp -r /tmp/'+s.slug+'-src/'+sub.slice(j+1)+' ~/.claude/skills/'+s.slug;}return 'git clone --depth 1 '+r+'.git ~/.claude/skills/'+s.slug;}
  function fields(s){if(!s._f){s._f=[String(s.name+' '+s.slug).toLowerCase().replace(/[-_]/g,' '),(s.tags||[]).join(' ').toLowerCase().replace(/[-_]/g,' '),String(s.short_description||'').toLowerCase(),String((s.kw||'')+' '+(s.category||'')).toLowerCase()];}return s._f;}
  var W=[8,5,3,1.5];
  function rx(w){return new RegExp('(^|[^a-z0-9])'+w.replace(/[.*+?^${}()|[\\]\\\\]/g,'\\\\$&'));}
  function termScore(s,alts){var f=fields(s),best=0;for(var k=0;k<4;k++){for(var a=0;a<alts.length;a++){if(alts[a].test(f[k])){var w=W[k]*(a===0?1:.7);if(w>best)best=w;}}}return best;}
  function commitDate(s){return String(s.pushed_at||s.updated_at||'');}
  function run(){
    var v=q.value.trim().toLowerCase();
    if(qs){qs.setAttribute('aria-pressed',onlyScripts?'true':'false');qs.style.background=onlyScripts?'rgba(167,139,250,.2)':'var(--card)';}
    if(ql){ql.setAttribute('aria-pressed',onlyLow?'true':'false');ql.style.background=onlyLow?'rgba(52,211,153,.18)':'var(--card)';}
    if(!v){out.innerHTML='';return;}
    var raw=v.split(/[^a-z0-9.+#]+/).filter(Boolean),words=raw.filter(function(w){return !STOP[w];});if(!words.length)words=raw;
    var terms=words.map(function(w){var alts=[w.length>4?stem(w):w];(SYN[w]||'').split(' ').forEach(function(x){if(x)alts.push(x);});var r=alts.map(rx);r.soft=!!SOFT[w];return r;});var hard=terms.filter(function(t){return !t.soft;}).length||terms.length;
    var need=hard<=2?hard:Math.ceil(hard*0.6);
    var phrase=words.join(' ');
    var hits=[];
    function collect(min){var h=[];data.forEach(function(s){if((onlyScripts&&!s.has_scripts)||(onlyLow&&!s.low))return;var sc=0,n=0;for(var i=0;i<terms.length;i++){var t=termScore(s,terms[i]);if(t){if(terms[i].soft&&hard<terms.length){sc+=t*0.3;}else{sc+=t;n++;}}}if(n<min)return;if(words.length>1&&(fields(s)[0]+' '+fields(s)[2]).indexOf(phrase)>-1)sc+=6;sc+=n*6+Math.log(1+(s.stars||0))*0.35+(s.low?0.5:0);s._sc=sc;h.push(s);});return h;}
    hits=collect(need);if(hits.length<6&&need>1)hits=collect(1);
    if(sortMode==='commit'){
      hits.sort(function(a,b){var da=commitDate(a),db=commitDate(b);if(da===db)return (b.stars||0)-(a.stars||0);if(!da)return 1;if(!db)return -1;return db.localeCompare(da);});
    }else if(sortMode==='stars'){
      hits.sort(function(a,b){return (b.stars||0)-(a.stars||0);});
    }else{
      hits.sort(function(a,b){return b._sc-a._sc;});
    }
    var tp=TOPICS.filter(function(t){return t[2].test(v);}).slice(0,3);
    var guide=tp.length?'<p style="grid-column:1/-1;margin:0;font-size:14px">Best picks: '+tp.map(function(t){return '<a href="/best/'+esc(t[0])+'/" style="font-weight:600">Best '+esc(t[1])+' skills &rarr;</a>';}).join(' &middot; ')+'</p>':'';
    if(!hits.length){out.innerHTML=guide+'<p style="grid-column:1/-1;color:var(--muted)">No skills match \u201c'+esc(v)+'\u201d. Try a broader word, browse the <a href="/best/">best skills by topic</a>, or <a href="/submit/">suggest a skill</a>.</p>';return;}
    function sb(m,l){return '<button type="button" data-sort="'+m+'" style="padding:3px 9px;border-radius:6px;border:1px solid rgba(127,127,127,.45);background:'+(sortMode===m?'rgba(167,139,250,.2)':'transparent')+';color:inherit;cursor:pointer">'+l+'</button>';}
    var bar='<div style="grid-column:1/-1;display:flex;gap:8px;align-items:center;margin-bottom:10px;font-size:13px;color:var(--muted)"><span>Sort:</span>'+sb('best','Best match')+sb('stars','Stars')+sb('commit','Last commit')+'</div>';
    var note=hits.length>24?'<p style="grid-column:1/-1;margin:0;color:var(--muted)">Showing the top 24 of '+hits.length+' matches. Add another word to narrow it down.</p>':'';
    var items=hits.slice(0,24).map(function(s){var h=card(s);var d=commitDate(s).slice(0,10);return sortMode==='commit'&&d?h.replace('</div><button','<span>'+esc(d)+'</span></div><button'):h;}).join('');
    out.innerHTML=guide+bar+note+items;
    out.querySelectorAll('button[data-sort]').forEach(function(btn){btn.addEventListener('click',function(){sortMode=btn.getAttribute('data-sort');run();});});
  }
  var pending=[],loading=false;
  function load(cb){if(data)return cb&&cb();if(cb)pending.push(cb);if(loading)return;loading=true;fetch('/data/search.json').then(function(r){return r.json();}).then(function(d){data=d;var p=pending;pending=[];p.forEach(function(f){f();});}).catch(function(){loading=false;});}
  q.addEventListener('focus',function(){load();});
  q.addEventListener('pointerdown',function(){load();});
  q.addEventListener('input',function(){load(run);});
  if(qs){qs.addEventListener('click',function(){onlyScripts=!onlyScripts;load(run);});}
  if(ql){ql.addEventListener('click',function(){onlyLow=!onlyLow;load(run);});}
  var p=new URLSearchParams(location.search).get('q');
  if(p){q.value=p;load(run);}
})();
</script>"""


# --- Round 3: best-of guides, llms.txt, IndexNow --------------------------------
INDEXNOW_KEY = "e33b9eaee844da66f9e785d5f65d9cbe"
BEST_TOPICS = [
    ("seo", "SEO", r"\bseo\b|search engine|serp|backlink|ai-visibility"),
    ("marketing", "Marketing", r"marketing|\bads\b|copywrit|growth|social media"),
    ("writing", "Writing", r"writing|blog|humaniz|copy|essay"),
    ("video", "Video", r"video|youtube|tiktok|remotion|shorts"),
    ("design", "UI Design", r"\bui\b|ui-ux|design|figma|tailwind|frontend"),
    ("python", "Python", r"python|pytest|django|fastapi"),
    ("react", "React & Next.js", r"\breact\b|nextjs|next\.js"),
    ("testing", "Testing", r"\btests?\b|testing|playwright|e2e|\bqa\b"),
    ("git", "Git & GitHub", r"\bgit\b|\bgit-|commit message|pull request|code review|changelog"),
    ("docker", "Docker & DevOps", r"docker|kubernetes|k8s|devops|ci/cd|deploy|terraform|container|pipeline|sandbox|workspace|cloud|gpu"),
    ("security", "Security", r"security|pentest|vulnerab|cybersecur|\bctf\b|exploit|malware|\bcve\b|threat model|red team|blue team|owasp"),
    ("data", "Data Analysis", r"\bdata\b|analytics|\bsql\b|dashboard|chart"),
    ("research", "Research", r"research|paper|arxiv|literature"),
    ("documents", "PDF & Documents", r"\bpdf\b|docx|document|markdown"),
    ("obsidian", "Obsidian & Notes", r"obsidian|note-taking|\bnotes\b"),
    ("automation", "Automation", r"automat|workflow|browser|scrap|crawl"),
    ("mcp", "MCP", r"\bmcp\b"),
    ("game-dev", "Game Development", r"\bgodot|\bgames?\b(?!-chang)|game.?dev|\bunity\b|\bbevy\b|\bunreal\b|\bphaser\b|\broblox\b|\bsprites?\b"),
    ("humanizer", "Humanizing AI Text", r"humaniz|undetect|sound human|avoid.ai.writing"),
    # --- New discovery pages (added for SEO: high-intent "best X" queries) ---
    ("typescript", "TypeScript", r"typescript|\btsx?\b|\bts-"),
    ("rust", "Rust", r"\brust\b|\bcargo\b|\bcrate\b"),
    ("golang", "Go", r"\bgolang\b|\bgo-lang\b"),
    ("debugging", "Debugging", r"debug|troubleshoot|stack trace|error handling|fix.{1,10}bug"),
    ("refactoring", "Refactoring", r"refactor|clean.?up|rewrite|modernize|migrat"),
    ("api", "APIs & Backend", r"\bapi\b|\brest\b|graphql|endpoint|openapi|swagger"),
    ("database", "Databases", r"database|\bdb\b|\bsql\b|postgres|mysql|mongodb|redis|supabase|prisma"),
    ("beginners", "Beginners", r"beginner|getting.started|from.scratch|newbie|first.steps|for.beginners"),
    ("mobile", "Mobile (iOS & Android)", r"\bios\b|\bandroid\b|react.native|flutter|swift|kotlin|\bmobile\b"),
    ("ai-ml", "AI & Machine Learning", r"machine.learning|\bllm\b|\bembedding\b|\bvector\b|\brag\b|\bprompt\b"),
    # --- Added 2026-12-02 from Google autocomplete research ("claude skills for ...") ---
    ("web-design", "Web Design", r"web.?design|website (design|builder|clone|redesign)|landing.?page|scroll.?(craft|animation)|webpage"),
    ("presentations", "Presentations & Slides", r"slides?\b|presentation|pptx|\bdeck\b|powerpoint|keynote"),
    # Added 2026-12-29: claudeskills.info ranks #2 for "best excel / spreadsheet skills"; we had no page
    ("spreadsheets", "Excel & Spreadsheets", r"\bexcel\b|spreadsheet|\bxlsx\b|\bxlsm\b|google.?sheets|pivot.?table|openpyxl"),
    ("image-generation", "Image Generation", r"image (gen|generation|editing)|generate images?|nano.?banana|midjourney|stable.?diffusion|\bdall|text.to.image|gpt.?image"),
    ("finance", "Finance & Trading", r"financ|stock (market|analysis|screen|research|trading)|\bstocks? and|\betfs?\b|\btrading (desk|system|bot|strateg)|algo.?trad|\binvest(ing|ment|or)|accounting|crypto(currency| wallet| trading|-dev| dev| self)|bitcoin|\bdefi\b|\btax\b|bookkeep|portfolio (track|analys|management)"),
    ("resume", "Resumes & Job Search", r"resume|\bcv\b|job (search|hunt|application)|cover letter|career|hiring|recruit"),
    ("students", "Students & Studying", r"student|\bstudy|homework|flashcard|\bexams?\b|\btutor\b|lecture|course notes|thesis"),
    # --- Added 2026-12-23: pages by job role, as competitors (skillsmp.com) organise by occupation ---
    ("product-management", "Product Managers", r"product manag|\bprds?\b|product (spec|requirement|discovery|strateg)|user stor(y|ies)|\bpm skill"),
    ("legal", "Legal Work", r"\bai-legal|\blegal (assistant|skills?|research|writing|review|translation|work|ai)|lawyer|attorney|contract (review|draft|analys|redlin|audit)|\bndas?\b|paralegal|law firm|\bgdpr\b|commercial legal"),
    ("token-usage", "Reducing Token Usage", r"token (usage|cost|budget|saving|efficien)|save tokens|fewer tokens|reduce tokens|tokens? (usage|waste)|context window|context (rot|bloat)|caveman|usage limit|token.?hunter|context.?mode"),
]


# Topics where the keyword also matches skills that only mention it in passing (an SEO suite that exports
# to Excel, a translator that handles .xlsx): the page lists only these hand-checked slugs (Dec 29 2026,
# read from each skill's description).
BEST_CURATED = {
    # Dec 31 2026: the regex alone ranked a sales playbook ("Forward Deployed Selling") first because it says
    # "deploy". Hand-picked: skills that actually work on containers, Kubernetes, CI pipelines or deploys.
    "docker": {
        "mirrord", "zeabur", "coi", "drawio-skill", "platform-skills", "all-deploy", "zanadir",
        "r03-anthropics-skills-devops", "docker-doctor", "agentic-devops", "runpod-vllm-deployer",
        "kubernetes-visual", "vibe-preflight", "coop", "container", "cnspec", "claude-in-docker",
    },
    "spreadsheets": {
        "xlsx", "boardroom-xlsx", "xlsx-trip-planner", "csv-handoff-kit", "sheetmorph", "officecli", "genoffice",
        "brand-docs", "doclens", "anthropic-document-skills", "fskill", "planners-quanti-box", "spreadsheet-grid",
        "anthropicenterpriserolesexportskill", "office-doc-health-auditor", "invoice-tax-anomaly-auditor",
        "cross-border-profit-auditor", "spanpaw", "document-svg", "clichat",
    },
}


def skill_text(s: dict) -> str:
    return " ".join([s.get("name") or "", s.get("slug") or "", s.get("short_description") or "",
                     " ".join(s.get("tags") or [])]).lower()


def _topic_tier(rx, s: dict) -> int:
    """2 = topic in the name, 1 = in the short description, 0 = only in tags, -1 = no match."""
    if rx.search(f"{s.get('name') or ''} {s.get('slug') or ''}".lower()):
        return 2
    if rx.search((s.get("short_description") or "").lower()):
        return 1
    if rx.search(" ".join(s.get("tags") or []).lower()):
        return 0
    return -1


# Dec 31 2026, hand review of the lists: off-topic picks the topic regex let in (a "data" word in an icon set,
# "react to your agent" in a pixel-pet toy, a medical chart for "chart"...).
BEST_EXCLUDE = {
    "data": {"dashboard-icons", "remove-your-data", "claude-skill-registry-data", "qiuxiaoce-football-data",
             "douyin-public-data-fetcher-guaikei", "avto-onec-data-sync-engineer", "medical-chart-review-skill",
             "flowchart-workflow", "mail-data-cleaner", "shared-artifact-dashboard"},
    "legal": {"corvinos", "us-warn-layoffs-api"},
    "automation": {"ai-prd-workflow"},
    "react": {"trip-fotos-react", "linkedin-content-creator", "token-tv", "nextcrm-app", "ai-company",
              "aiconnect", "tradecanvas"},
    "product-management": {"claude-code-ios-dev-guide", "document-specialist-skill", "lslabs-mcp-product-manager"},
}


# One author publishing 100+ near-identical repos, and copies of a popular repo, crowd every list they match.
BEST_NOISE_AUTHORS = {"engheng-art"}


def _best_noise(s: dict) -> bool:
    if (s.get("author") or "") in BEST_NOISE_AUTHORS:
        return True
    # forks, mirrors and backups of Anthropic-Cybersecurity-Skills: keep only the original author's repos
    return "anthropic-cybersecurity" in s["slug"] and (s.get("author") or "") != "mukul975"


def best_pages(skills: list[dict], min_items: int = 5, top: int = 20) -> list[tuple[str, str, list[dict]]]:
    out = []
    for slug, label, pattern in BEST_TOPICS:
        rx = _re.compile(pattern)
        scored = [(_topic_tier(rx, s), s) for s in skills if (s.get("safety") or {}).get("verdict") != "high"
                  and (slug not in BEST_CURATED or s["slug"] in BEST_CURATED[slug])
                  and s["slug"] not in BEST_EXCLUDE.get(slug, ()) and not _best_noise(s)]
        if slug in BEST_CURATED and slug == "docker":
            # hand-picked list: every pick belongs, so rank by stars alone
            scored = [(0, s) for _, s in scored]
        strong = [(tier, s) for tier, s in scored if tier >= 1]
        pool = strong if len(strong) >= min_items else [(tier, s) for tier, s in scored if tier >= 0]
        if len(pool) >= min_items:
            pool.sort(key=lambda ts: (-ts[0], -(ts[1].get("stars") or 0)))
            out.append((slug, label, [s for _, s in pool][:top]))
    return out


def best_desc(label: str, items: list[dict]) -> str:
    """Unique per page: names the leading skills and the safety-scan count, which also differ per topic."""
    names = [s.get("name") or s["slug"] for s in items[:3]]
    low = sum(1 for s in items if ((s.get("safety") or {}).get("verdict") == "low"))
    lead = ", ".join(names[:-1]) + f" and {names[-1]}" if len(names) > 1 else (names[0] if names else "")
    d = (f"{len(items)} Claude Code skills for {label} compared: {lead} lead. "
         f"{low} of {len(items)} pass our safety scan with no flags. Install command for each.")
    if len(d) > 165:  # long skill names: keep the first two
        lead = " and ".join(names[:2])
        d = (f"{len(items)} Claude Code skills for {label} compared: {lead} lead. "
             f"{low} of {len(items)} pass our safety scan with no flags.")
    if len(d) > 165:
        d = f"{len(items)} Claude Code skills for {label}, ranked. {low} of {len(items)} pass our safety scan with no flags. Install command for each."
    return d



def _related_bests(slug: str, items: list[dict], n: int = 4) -> list[tuple[str, str, list[dict]]]:
    """Other /best/ guides that share the most skills with this one (then the most-viewed topics)."""
    mine = {x["slug"] for x in items}
    popular = [t for t, _ in HOME_TOPICS]
    scored = []
    for b, lb, its in best_pages_cache:
        if b == slug:
            continue
        overlap = len(mine & {x["slug"] for x in its})
        scored.append((-overlap, popular.index(b) if b in popular else 99, b, lb, its))
    scored.sort()
    return [(b, lb, its) for _, _, b, lb, its in scored[:n]]


def _safety_cell(s: dict) -> str:
    v = (s.get("safety") or {}).get("verdict")
    label, color = {"low": ("No risky patterns", "#22c55e"), "review": ("Review first", "#eab308")}.get(v, ("Not scanned yet", "var(--muted)"))
    return f'<a href="/safety/" style="color:{color};font-weight:600;white-space:nowrap">{label}</a>'


def best_compare_html(label: str, items: list[dict]) -> str:
    """At-a-glance table so readers can pick without scrolling the whole list."""
    if len(items) < 3:
        return ""
    rows = []
    for i, s in enumerate(items[:10], 1):
        pushed = str((s.get("meta") or {}).get("pushed_at") or s.get("updated_at") or "")[:7]
        sf = s.get("safety") or {}
        if sf.get("has_code") or (s.get("meta") or {}).get("has_scripts"):
            kind = "Scripts / code"
        elif sf.get("verdict") in ("low", "review", "high"):
            kind = "Instructions only"
        else:
            kind = "Unknown"  # not scanned: we don't know what it ships
        rows.append(f'<tr><td>{i}</td><td><a href="#pick-{i}" style="font-weight:600">{esc(s["name"])}</a></td>'
                    f'<td style="white-space:nowrap">{fmt_stars(s.get("stars"))} ★</td><td>{_safety_cell(s)}</td>'
                    f'<td style="white-space:nowrap">{esc(kind)}</td><td style="white-space:nowrap">{esc(pushed) or "—"}</td></tr>')
    return (f'<section class="detail" style="display:block;padding-top:0"><h2>Compare the top {min(10, len(items))} at a glance</h2>'
            f'<div style="overflow-x:auto;-webkit-overflow-scrolling:touch"><table class="bcmp">'
            f'<thead><tr><th>#</th><th>Skill</th><th>Stars</th><th>Safety scan</th><th>Ships</th><th>Last commit</th></tr></thead>'
            f'<tbody>{"".join(rows)}</tbody></table></div>'
            f'<p style="color:var(--muted);font-size:13px">Tap a name to jump to its install command. "Ships" says whether the skill runs code on your machine or is plain instructions.</p></section>')


def best_rising_html(label: str, items: list[dict]) -> str:
    rows, base_day = rising_skills(items, min_gain=5, limit=3)
    if not rows:
        return ""
    li = "".join(f'<li><a href="/skills/{esc(s["slug"])}/">{esc(s["name"])}</a> gained <strong>{gain:,}</strong> stars since {esc(base_day)} '
                 f'({fmt_stars(s.get("stars"))} ★ now)</li>' for s, gain, _ in rows)
    return (f'<section class="detail" style="display:block;padding-top:0"><h2>Rising this week</h2><ul>{li}</ul>'
            f'<p style="color:var(--muted);font-size:13px">See every fast-growing skill on the <a href="/rising/">rising skills</a> page.</p></section>')


def best_related_html(slug: str, items: list[dict]) -> str:
    rel = _related_bests(slug, items)
    if not rel:
        return ""
    cards = "".join(f'<article class="card"><h3><a href="/best/{b}/">Best {esc(lb)} skills</a></h3>'
                    f'<p>Top pick: {esc(its[0]["name"])}. {len(its)} skills compared.</p></article>' for b, lb, its in rel)
    return f'<section><h2>Related guides</h2><div class="grid">{cards}</div></section>'


def render_best(slug: str, label: str, items: list[dict]) -> str:
    year = datetime.now().year
    title = f"Best Claude Code Skills for {label} ({year})"
    if len(html.unescape(title)) > 65:
        title = f"Best Claude Skills for {label} ({year})"
    if len(html.unescape(title)) > 65:
        title = f"Best Claude Code Skills: {label}"
    desc = best_desc(label, items)
    rows = []
    for i, s in enumerate(items, 1):
        rows.append(
            f'<li id="pick-{i}" style="margin:0 0 22px;scroll-margin-top:70px"><h3 style="font-size:19px;color:#fff;margin-bottom:4px">{i}. '
            f'<a href="/skills/{esc(s["slug"])}/">{esc(s["name"])}</a></h3>'
            f'<p style="color:var(--muted);margin-bottom:6px">{esc(s.get("short_description", ""))}</p>'
            f'<p style="font-size:13px;color:var(--muted)">{fmt_stars(s.get("stars"))} ★ · by {esc(s.get("author", ""))} · '
            f'<a href="/category/{esc(s.get("category", "other"))}/">{esc(s.get("category", "other"))}</a></p>'
            f'<pre style="margin-top:8px"><code>{esc(install_cmd(s))}</code></pre></li>')
    others = " ".join(f'<a href="/best/{b}/">{esc(lb)}</a>' for b, lb, _ in best_pages_cache if b != slug)
    body = f"""<div class="wrap">
<div class="breadcrumb" style="margin-top:24px"><a href="/">Home</a> › <a href="/best/">Best skills</a> › {esc(label)}</div>
<section class="hero" style="padding:30px 0 20px">
<h1>{esc(title)}</h1>
<p>{esc(desc)} Skills use the open SKILL.md format, so most also work in Codex CLI and other agents that support it.</p>
</section>
{best_compare_html(label, items)}
{best_rising_html(label, items)}
{best_guide_html(slug, label, items)}
{list_insights(items, label)}
{seo_promo_full('best-' + slug) if slug in SEO_PROMO_TOPICS else ''}
<section class="detail" style="display:block;padding-top:0">
<ol style="list-style:none;padding:0">{''.join(rows)}</ol>
<p style="color:var(--muted);font-size:14px">Skills that name the topic come first, then skills that describe it; ties are ranked by GitHub stars at the last update. Always review a skill's code before installing it.</p>
</section>
{best_related_html(slug, items)}
<section><h2>More guides</h2><div class="tag-cloud">{others}</div></section>
</div>"""
    ld = {"@context": "https://schema.org", "@type": "ItemList", "name": title, "itemListElement": [
        {"@type": "ListItem", "position": i, "url": f"{SITE_URL}/skills/{s['slug']}/", "name": s["name"]}
        for i, s in enumerate(items, 1)]}
    return layout(title=_trim_title(title, f" — {SITE_NAME}", 65), description=desc, body=body, canonical=f"/best/{slug}/",
                  extra_head=f'<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>')


def render_best_index(bests: list[tuple[str, str, list[dict]]]) -> str:
    cards = "\n".join(
        f'<article class="card"><h3><a href="/best/{b}/">Best {esc(lb)} skills</a></h3>'
        f'<p>{esc(items[0]["name"])}, {esc(items[1]["name"] if len(items) > 1 else "")} and more.</p></article>' for b, lb, items in bests)
    body = f"""<div class="wrap">
<section class="hero" style="padding:50px 0 30px">
<h1>Best Claude Code skills by topic</h1>
<p>Topic guides: the most-starred open-source skills for each use case, ranked by GitHub stars, with install commands.</p>
</section>
<section><div class="grid">{cards}</div></section>
</div>"""
    return layout(title=f"Best Claude Code skills by topic — {SITE_NAME}",
                  description="Topic guides to the best open-source Claude Code skills: SEO, Python, testing, design, video and more.",
                  body=body, canonical="/best/")


def guides_cloud(skills: list[dict]) -> str:
    return " ".join(f'<a href="/best/{b}/">Best {esc(lb)} skills</a>' for b, lb, _ in best_pages(skills))


def write_llms(skills: list[dict], bests: list[tuple[str, str, list[dict]]]) -> None:
    cats = sorted({s.get("category", "other") for s in skills})
    lines = [f"# {SITE_NAME}", "",
             f"> {SITE_NAME} is an independent directory of {len(skills)} open-source Claude Code skills "
             "(SKILL.md format), with categories, topic guides, install commands and a public JSON feed. "
             "Not affiliated with Anthropic.", "",
             "## Key pages", f"- [Home]({SITE_URL}/): top skills and search",
             f"- [Best skills by topic]({SITE_URL}/best/): topic guides ranked by GitHub stars",
             f"- [All skills as JSON]({SITE_URL}/data/skills.json): name, description, category, tags, stars, repo",
             f"- [Sitemap]({SITE_URL}/sitemap.xml)", "", "## Topic guides"]
    lines += [f"- [Best {lb} skills]({SITE_URL}/best/{b}/)" for b, lb, _ in bests]
    lines += X.llms_extra(SITE_URL)
    lines += ["", "## Blog"] + [f"- [{p['title']}]({SITE_URL}/blog/{p['slug']}/)" for p in BLOG_POSTS]
    lines += ["", "## Categories"]
    lines += [f"- [{c.replace('-', ' ').title()}]({SITE_URL}/category/{c}/)" for c in cats]
    lines += ["", "## Top skills"]
    lines += [f"- [{s['name']}]({SITE_URL}/skills/{s['slug']}/): {s.get('short_description', '')}" for s in by_stars(skills)[:50]]
    write_file("llms.txt", "\n".join(lines) + "\n")


def indexnow_ping(urls: list[str]) -> None:
    if os.environ.get("CF_PAGES_BRANCH") != "main":
        print("[indexnow] skipped (not a production build)")
        return
    import urllib.request
    host = SITE_URL.split("://", 1)[1]
    payload = json.dumps({"host": host, "key": INDEXNOW_KEY, "keyLocation": f"{SITE_URL}/{INDEXNOW_KEY}.txt",
                          "urlList": [f"{SITE_URL}{u}" for u in urls][:10000]}).encode()
    req = urllib.request.Request("https://api.indexnow.org/indexnow", data=payload,
                                 headers={"Content-Type": "application/json; charset=utf-8"})
    try:
        with urllib.request.urlopen(req, timeout=15) as r:
            print(f"[indexnow] submitted {len(urls)} URLs, HTTP {r.status}")
    except Exception as e:  # never fail the build because of a ping
        print(f"[indexnow] ping failed: {e}")


best_pages_cache: list[tuple[str, str, list[dict]]] = []


# --- SEO pack promo ---------------------------------------------------------------
SEO_PACK_URL = "https://skillnestdev.gumroad.com/l/rxwob"
SEO_PROMO_TOPICS = {"seo", "marketing", "writing"}
SEO_SKILL_RX = _re.compile(r"\bseo\b|marketing|backlink|\bserp\b|ai-visibility|\bgeo\b|\baeo\b")


def seo_url(placement: str) -> str:
    return f"{SEO_PACK_URL}?utm_source=skillnest&utm_medium=directory&utm_campaign={placement}"


def seo_promo_full(placement: str) -> str:
    return ""  # Dec 2026: self-promo boxes removed from every page (quality signal)
    return f"""<a class="promo" href="{esc(seo_url(placement))}" target="_blank" rel="noopener sponsored" style="text-decoration:none">
<div class="body">
<span class="tag">Sponsored</span>
<h3>SEO &amp; Programmatic-SEO Skills Pack — $9</h3>
<p>6 Claude Code skills to audit, fix and scale SEO, plus the real case study of fixing this directory. One-time buy.</p>
</div>
<span class="btn">Get the pack<b>→</b></span>
</a>"""


def seo_promo_compact() -> str:
    return ""  # Dec 2026: self-promo boxes removed from every page (quality signal)
    return f"""<a class="promo compact" href="{esc(seo_url('skill-sidebar-seo'))}" target="_blank" rel="noopener sponsored" style="text-decoration:none">
<span class="tag">Sponsored</span>
<h3 style="font-size:16px">Doing SEO with Claude?</h3>
<p>SEO &amp; pSEO Skills Pack — 6 skills + a real case study. $9.</p>
<span class="btn">View on Gumroad →</span>
</a>"""


def sidebar_promo(s: dict) -> str:
    return ""  # Dec 2026: self-promo boxes removed from every page (quality signal)
    if SEO_SKILL_RX.search(skill_text(s)):
        return seo_promo_compact()
    return promo_block_compact()


# --- Blog -----------------------------------------------------------------------------
BLOG_POSTS = [
    {
        "slug": "8-seo-bugs-programmatic-seo-site",
        "title": "8 SEO bugs Claude Code found in my programmatic-SEO site before launch",
        "description": "A redirect rule that could 404 a whole site, 529 thin tag pages, self-comparison pages and more: what an AI audit of a static pSEO directory found, and the rule for each.",
        "date": "2026-11-21",
        "html": """
<p>SkillNest.dev is a programmatic-SEO directory: a Python script turns a JSON file of ~600 GitHub repositories into ~1,100 static pages on Cloudflare Pages. Programmatic SEO is great until it isn't &mdash; one wrong template rule is multiplied across every page.</p>
<p>Before submitting the sitemap, I asked Claude Code to audit the generated build folder the way a technical SEO would. Here is what it found, and the rule each fix turned into.</p>

<h2>1. A redirect rule that could 404 the whole site</h2>
<p>The generator wrote <code>/* /404.html 404</code> into <code>_redirects</code>. On Cloudflare Pages, redirects are evaluated before static assets, so a catch-all rule can shadow real pages.</p>
<p><strong>Rule:</strong> never use a catch-all rule for 404s on a host that already serves <code>404.html</code> automatically.</p>

<h2>2. Hundreds of one-item tag pages</h2>
<p>529 of 665 tag pages listed exactly one item &mdash; textbook thin content.</p>
<p><strong>Rule:</strong> group pages need at least 3 items to be indexable. Below that they get <code>noindex,follow</code> and stay out of the sitemap.</p>

<h2>3. Self-comparison pages</h2>
<p>The &ldquo;A vs B&rdquo; generator paired featured items with themselves, producing pages like <em>docs vs docs</em>.</p>
<p><strong>Rule:</strong> only compare items within the same category, never an item with itself, and cap the total.</p>

<h2>4. The same broken install command on every page</h2>
<p>Every skill page showed <code>/plugin install &lt;slug&gt;</code>, which does not work for most skills.</p>
<p><strong>Rule:</strong> generate per-item content from the data &mdash; here a real <code>git clone</code> command, with a different command when the skill lives in a sub-folder of a larger repository.</p>

<h2>5. lastmod was the build date</h2>
<p>Every URL in the sitemap had the same <code>&lt;lastmod&gt;</code>: the time of the build. Search engines learn to ignore that.</p>
<p><strong>Rule:</strong> use each record's real update date.</p>

<h2>6. Junk in the dataset</h2>
<p>The weekly scraper had pulled in generic &ldquo;awesome&rdquo; lists and even a repository of leaked proprietary source code.</p>
<p><strong>Rule:</strong> filter at build time, not by hand, so the next scrape cannot bring the junk back.</p>

<h2>7. Thin structured data</h2>
<p><strong>Rule:</strong> SoftwareApplication + FAQPage + BreadcrumbList on item pages and ItemList on &ldquo;best of&rdquo; pages &mdash; using only facts that are visible on the page.</p>

<h2>8. The domain move</h2>
<p>The site moved from a free <code>pages.dev</code> subdomain to <code>skillnest.dev</code>.</p>
<p><strong>Rule:</strong> 301 redirects that preserve path and query string, the new canonical host everywhere (sitemap, robots.txt, og:image), and Change of Address in Google Search Console.</p>

<h2>The takeaway</h2>
<p>Point the audit at the <strong>generator</strong>, not the generated HTML. Fix the HTML by hand and the next build quietly undoes your work.</p>
<p>The checks above are packaged as Claude Code skills in the <a href="https://skillnestdev.gumroad.com/l/rxwob?utm_source=skillnest&amp;utm_medium=blog&amp;utm_campaign=8-seo-bugs" rel="noopener sponsored">SEO &amp; Programmatic-SEO Skills Pack</a> ($9) &mdash; but everything in this post works without it. If you are building something similar, the <a href="/best/seo/">best SEO skills</a> guide is a good place to start.</p>
""",
    },
]



def make_affiliate_box(source: str) -> str:
    return ""  # Dec 2026: affiliate box removed
    url = f"https://www.make.com/en/register?pc=skillnest&affiliateSource={esc(source)}"
    if source == "blog":
        body_txt = (
            "Connecting Claude Code skills with external webhooks, Slack, Notion, or scheduled triggers? "
            f'Wire up multi-app workflows visually with <a href="{url}" target="_blank" rel="sponsored noopener">Make (free plan available) &rarr;</a>.'
        )
    else:
        body_txt = (
            "Need visual API &amp; webhook orchestration beyond local scripts? "
            f'Pair these skills with <a href="{url}" target="_blank" rel="sponsored noopener">Make &rarr;</a> to automate multi-app workflows without boilerplate servers.'
        )
    return (
        '<aside style="margin-top:24px;padding:14px 16px;border:1px solid #22222d;border-radius:10px;background:#111118;font-size:14px;color:var(--muted)">'
        '<div style="font-size:12px;margin-bottom:6px"><strong style="color:#fff">Workflow tip</strong> &middot; <span>Affiliate link</span></div>'
        f'<p style="margin:0;color:var(--fg)">{body_txt}</p>'
        '</aside>'
    )


def render_post(p: dict) -> str:
    url = f"/blog/{p['slug']}/"
    body = f"""<div class="wrap">
<div class="detail" style="display:block;max-width:760px">
<div class="breadcrumb"><a href="/">Home</a> › <a href="/blog/">Blog</a> › {esc(p['title'])}</div>
<h1>{esc(p['title'])}</h1>
<p class="short">{esc(p['description'])}</p>
<p style="color:var(--muted);font-size:14px;margin-bottom:28px">{SITE_NAME} · <time datetime="{p['date']}">{p['date']}</time></p>
<article class="long">{p['html']}{_post_faq_html(p)}</article>
{_cluster_box(p)}
{make_affiliate_box("blog")}
</div>
</div>"""
    ld = {"@context": "https://schema.org", "@type": "BlogPosting", "headline": p["title"],
          "description": p["description"], "datePublished": p["date"], "dateModified": p.get("updated") or p["date"],
          "mainEntityOfPage": f"{SITE_URL}{url}", "image": f"{SITE_URL}/og.png",
          "author": {"@type": "Organization", "name": SITE_NAME, "url": f"{SITE_URL}/"},
          "publisher": {"@type": "Organization", "name": SITE_NAME, "url": f"{SITE_URL}/"}}
    head = f'<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>'
    if p.get("faq"):
        faq_ld = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in p["faq"]]}
        head += f'<script type="application/ld+json">{json.dumps(faq_ld, ensure_ascii=False)}</script>'
    return layout(title=p.get("seo_title") or _trim_title(p["title"], f" — {SITE_NAME}", 65), description=p["description"], body=body,
                  canonical=url, extra_head=head)


def _post_faq_html(p: dict) -> str:
    if not p.get("faq"):
        return ""
    items = "".join(f"<h3>{esc(q)}</h3><p>{esc(a)}</p>" for q, a in p["faq"])
    return f'<h2>FAQ</h2><div class="post-faq">{items}</div>'


def _cluster_box(p: dict) -> str:
    """Links between the install guides, so the hub and each tool page reinforce each other."""
    if p.get("cluster") != "install":
        return ""
    others = [x for x in BLOG_POSTS if x.get("cluster") == "install" and x["slug"] != p["slug"]]
    extra = [("install-claude-code-skills-windows", "Install Claude Code skills on Windows"),
             ("install-global-skills-t3-code", "Global skills in T3 Code"),
             ("install-agent-skills-cursor-codex-claude-code", "One skill in Claude Code, Codex and Cursor")]
    links = "".join(f'<li><a href="/blog/{x["slug"]}/">{esc(x["title"])}</a></li>' for x in others)
    links += "".join(f'<li><a href="/blog/{s}/">{esc(t)}</a></li>' for s, t in extra)
    return (f'<div class="card" style="margin-top:28px"><h3 style="margin-top:0">More install guides</h3>'
            f'<ul style="margin:8px 0 0 18px">{links}</ul></div>')


def render_blog_index() -> str:
    cards = "\n".join(
        f'<article class="card"><h3><a href="/blog/{p["slug"]}/">{esc(p["title"])}</a></h3>'
        f'<p>{esc(p["description"])}</p><div class="meta"><span>{p["date"]}</span></div></article>'
        for p in sorted(BLOG_POSTS, key=lambda x: x["date"], reverse=True))
    body = f"""<div class="wrap">
<section class="hero" style="padding:50px 0 30px">
<h1>Blog</h1>
<p>Notes on building with Claude Code skills, programmatic SEO and running this directory.</p>
</section>
<section><div class="grid">{cards}</div></section>
</div>"""
    return layout(title=f"Blog — {SITE_NAME}", description="Notes on Claude Code skills, programmatic SEO and building SkillNest.dev.",
                  body=body, canonical="/blog/")


BLOG_POSTS += [
    {
        "slug": "install-claude-code-skills-windows",
        "title": "How to install Claude Code skills on Windows (and macOS/Linux)",
        "description": "Where Claude Code looks for skills on Windows, the exact PowerShell commands to install one from GitHub or a zip, and fixes for the most common reasons a skill does not show up.",
        "date": "2026-11-21",
        "html": """
<p>A Claude Code skill is just a folder with a <code>SKILL.md</code> file inside. Installing one means putting that folder where Claude Code looks for skills. Here is exactly where that is on Windows, and how to do it in a minute.</p>

<h2>Where Claude Code looks for skills</h2>
<ul>
<li><strong>Personal skills</strong> (available in every project): <code>~/.claude/skills/&lt;skill-name&gt;/SKILL.md</code>. On Windows <code>~</code> is your user folder, so the path is <code>C:\\Users\\&lt;you&gt;\\.claude\\skills\\&lt;skill-name&gt;\\SKILL.md</code>.</li>
<li><strong>Project skills</strong> (shared with your team through git): <code>.claude/skills/&lt;skill-name&gt;/SKILL.md</code> inside the project.</li>
</ul>
<p>The folder name matters: if the skill's <code>SKILL.md</code> has no <code>name</code> field, the folder name becomes the skill name.</p>

<h2>Install a skill from GitHub (PowerShell)</h2>
<p>Open PowerShell and run:</p>
<pre><code>New-Item -ItemType Directory -Force "$HOME\\.claude\\skills" | Out-Null
git clone --depth 1 https://github.com/OWNER/REPO.git "$HOME\\.claude\\skills\\my-skill"</code></pre>
<p>Replace <code>OWNER/REPO</code> and <code>my-skill</code>. Every skill page on SkillNest.dev shows the exact command for that skill.</p>

<h3>When the skill is inside a bigger repository</h3>
<p>Many repositories hold several skills in sub-folders. Clone the repository somewhere temporary and copy only the folder you need:</p>
<pre><code>git clone --depth 1 https://github.com/anthropics/skills.git "$env:TEMP\\anthropic-skills"
Copy-Item -Recurse "$env:TEMP\\anthropic-skills\\skills\\pdf" "$HOME\\.claude\\skills\\pdf"</code></pre>

<h2>Install a skill from a zip file</h2>
<pre><code>Expand-Archive .\\my-skill.zip -DestinationPath "$env:TEMP\\my-skill"
Copy-Item -Recurse "$env:TEMP\\my-skill\\*" "$HOME\\.claude\\skills\\"</code></pre>
<p>Then check the result: the file must end up at <code>.claude\\skills\\&lt;name&gt;\\SKILL.md</code> &mdash; not one folder deeper.</p>

<h2>macOS and Linux</h2>
<pre><code>mkdir -p ~/.claude/skills
git clone --depth 1 https://github.com/OWNER/REPO.git ~/.claude/skills/my-skill</code></pre>

<h2>Check that it works</h2>
<p>You do not need to restart. Claude Code watches the skills folders and picks up added or edited skills during the session. The one exception: if the <code>skills</code> folder itself did not exist when the session started, run <code>/reload-skills</code>.</p>
<p>Then either describe the task the skill is for &mdash; Claude loads skills automatically when they are relevant &mdash; or call it directly with <code>/skill-name</code>.</p>

<h2>Troubleshooting</h2>
<ul>
<li><strong>The skill never triggers.</strong> Open <code>SKILL.md</code>: the opening <code>---</code> must be the very first line, otherwise the frontmatter (and its <code>description</code>) is not read.</li>
<li><strong>&ldquo;requires bash &hellip; Git Bash was not found&rdquo;.</strong> Some skills run shell commands with <code>shell: bash</code>. On Windows these need Git Bash, which comes with Git for Windows.</li>
<li><strong>Wrong folder depth.</strong> <code>skills\\my-skill\\my-skill\\SKILL.md</code> will not load &mdash; move the inner folder up one level.</li>
<li><strong>Two skills with the same name.</strong> Personal skills take precedence over project skills.</li>
</ul>
<p>Always read a skill's files before installing it &mdash; it is code and instructions you are giving your agent. Browse options by topic in the <a href="/best/">best skills guides</a>.</p>
""",
    },
    {
        "slug": "claude-code-skills-vs-mcp-servers",
        "title": "Claude Code skills vs MCP servers: what's the difference and when to use each",
        "description": "Skills teach Claude Code how to do a task; MCP servers give it access to outside tools and data. A plain-English comparison with examples and when to combine them.",
        "date": "2026-11-21",
        "html": """
<p>Skills and MCP servers both extend Claude Code, so they are easy to mix up. The short version: <strong>a skill is know-how, an MCP server is access.</strong></p>

<h2>What a skill is</h2>
<p>A skill is a folder with a <code>SKILL.md</code> file: instructions, conventions and examples, optionally with supporting files and scripts. Claude Code keeps every skill's short description in context and loads the full instructions only when a task matches &mdash; or when you call it with <code>/skill-name</code>. Custom slash commands have been merged into skills, so a skill is also how you build your own <code>/command</code>.</p>

<h2>What an MCP server is</h2>
<p>MCP (Model Context Protocol) is an open standard for connecting AI tools to external systems. An MCP server gives Claude Code new tools &mdash; access to a database, an issue tracker, a design tool, an API. You add one with <code>claude mcp add</code>, for example:</p>
<pre><code>claude mcp add --transport http notion https://mcp.notion.com/mcp</code></pre>
<p>Servers can be scoped to one project, to all your projects, or shared with a team through a <code>.mcp.json</code> file in the repository.</p>

<h2>Side by side</h2>
<table style="width:100%;border-collapse:collapse" cellpadding="8">
<thead><tr style="border-bottom:1px solid var(--border)"><th align="left"></th><th align="left">Skill</th><th align="left">MCP server</th></tr></thead>
<tbody>
<tr><td>Gives Claude</td><td>Instructions: how to do a task</td><td>Tools and data: what it can reach</td></tr>
<tr><td>Made of</td><td>Markdown (plus optional scripts)</td><td>A running server process or remote endpoint</td></tr>
<tr><td>Install</td><td>Copy a folder into <code>.claude/skills/</code></td><td><code>claude mcp add</code> or <code>.mcp.json</code></td></tr>
<tr><td>Typical examples</td><td>Commit-message rules, SEO audit checklist, test-writing conventions</td><td>Notion, GitHub, Postgres, browser automation</td></tr>
<tr><td>Best when</td><td>You keep repeating the same prompt or process</td><td>Claude needs to read or change something outside your files</td></tr>
</tbody></table>

<h2>When to use which</h2>
<ul>
<li>&ldquo;Every time I ask for a PR description I paste the same template&rdquo; &rarr; <strong>skill</strong>.</li>
<li>&ldquo;I want Claude to read tickets from our tracker&rdquo; &rarr; <strong>MCP server</strong>.</li>
<li>&ldquo;I want Claude to triage tickets our way&rdquo; &rarr; <strong>both</strong>: the MCP server provides access, the skill describes the triage process and which tools to use.</li>
</ul>

<h2>Combining them</h2>
<p>The most useful setups pair the two. A skill can tell Claude which MCP tools to call, in what order and with what checks &mdash; turning raw access into a repeatable workflow. Skills can also pre-approve the specific tools they need with the <code>allowed-tools</code> field.</p>
<p>Looking for skills that work well alongside MCP? See the <a href="/best/mcp/">best MCP-related skills</a>, or browse all <a href="/best/">topic guides</a>.</p>
""",
    },
    {
        "slug": "claude-code-skills-beginners-guide",
        "seo_title": "Claude Code Skills for Beginners: Install & Write Your Own",
        "updated": "2026-12-06",
        "title": "Claude Code skills for beginners: what they are, how to install one and how to write your own",
        "description": "A beginner-friendly guide to Claude Code skills: what a SKILL.md is, how Claude decides to use it, how to install a skill and how to write your first one in five minutes.",
        "date": "2026-11-21",
        "html": """
<p>If you keep typing the same instructions into Claude Code &mdash; &ldquo;write tests like this&rdquo;, &ldquo;format commits like that&rdquo; &mdash; a skill lets you write them down once.</p>

<h2>What is a skill?</h2>
<p>A skill is a folder containing a <code>SKILL.md</code> file. The file starts with a short frontmatter block and then plain instructions in Markdown. Claude Code always knows each skill's description, and loads the full instructions only when your request matches it &mdash; so you can install many skills without filling up the context.</p>

<h2>Install your first skill</h2>
<ol>
<li>Pick one from the <a href="/best/">topic guides</a> &mdash; each skill page shows its install command.</li>
<li>Run the command; it places the skill in <code>~/.claude/skills/&lt;name&gt;/</code>.</li>
<li>Back in Claude Code, just ask for the task. If the skills folder is brand new, run <code>/reload-skills</code> first.</li>
</ol>
<p>On Windows? Follow the <a href="/blog/install-claude-code-skills-windows/">Windows install guide</a>.</p>

<h2>Personal skills, project skills and plugins</h2>
<p>A skill can live in three places:</p>
<ul>
<li><strong>Personal:</strong> <code>~/.claude/skills/&lt;name&gt;/SKILL.md</code> &mdash; available in every project on your machine.</li>
<li><strong>Project:</strong> <code>.claude/skills/&lt;name&gt;/SKILL.md</code> inside a repo &mdash; only for that project, and shared with anyone who clones it.</li>
<li><strong>Plugin:</strong> a packaged bundle of skills (sometimes with commands or agents) installed from a GitHub repo that acts as a &ldquo;marketplace&rdquo;:
<pre><code>/plugin marketplace add owner/repo
/plugin install plugin-name@marketplace-name</code></pre>
Typing <code>/plugin</code> on its own opens a menu to browse, enable and disable what is installed.</li>
</ul>
<p>Claude Code reads the list of skills when a session starts, so after installing, enabling or disabling a plugin, start a new session to see the change.</p>

<h2>Write your own in five minutes</h2>
<p>Create <code>~/.claude/skills/changelog-entry/SKILL.md</code>:</p>
<pre><code>---
name: changelog-entry
description: Write a CHANGELOG entry for the current changes. Use when the user asks for a changelog or release notes entry.
---

1. Read the staged diff (git diff --cached).
2. Group changes under Added / Changed / Fixed.
3. One line per change, user-facing language, no file names.
4. Show the entry; do not edit CHANGELOG.md unless asked.</code></pre>
<p>That is a complete skill. Only the <code>description</code> really matters for triggering: it tells Claude <em>what</em> the skill does and <em>when</em> to use it. If you leave out <code>name</code>, the folder name is used.</p>

<h2>Tips that make skills work better</h2>
<ul>
<li><strong>Be specific in the description.</strong> &ldquo;Use when the user asks for X&rdquo; triggers far more reliably than a vague summary.</li>
<li><strong>Say when not to use it.</strong> It prevents the skill from hijacking unrelated tasks.</li>
<li><strong>Give one short example</strong> of the output you want.</li>
<li><strong>Share with your team</strong> by putting the folder in the project's <code>.claude/skills/</code> and committing it.</li>
<li><strong>Review before installing</strong> anyone else's skill &mdash; you are giving instructions (and sometimes scripts) to your agent.</li>
</ul>

<h2>Where to find good skills</h2>
<p>SkillNest.dev lists hundreds of open-source skills with install commands, organised by category and in topic guides such as <a href="/best/python/">Python</a>, <a href="/best/testing/">testing</a> and <a href="/best/seo/">SEO</a>. Curious how skills relate to MCP servers? Read <a href="/blog/claude-code-skills-vs-mcp-servers/">skills vs MCP servers</a>.</p>
""",
    },
]


BLOG_POSTS += TROUBLESHOOT_POSTS
try:
    from install_guides import INSTALL_POSTS
except ImportError:
    INSTALL_POSTS = []
BLOG_POSTS += INSTALL_POSTS


def blog_cloud() -> str:
    return "".join(f'<a href="/blog/{p["slug"]}/">{esc(p["title"])}</a>' for p in BLOG_POSTS)

# --- Retention: /new/ page + subscribe box ----------------------------------
ADDED_BASELINE = "2026-11-22"  # everything indexed before this date counts as "launch" stock
SUBSCRIBE_URL = "https://skillnestdev.gumroad.com/"


def new_skills(skills: list[dict], limit: int = 60) -> list[dict]:
    items = [s for s in skills if (s.get("added_at") or ADDED_BASELINE) > ADDED_BASELINE]
    return sorted(items, key=lambda s: (s.get("added_at") or "", s.get("stars") or 0), reverse=True)[:limit]


def subscribe_box() -> str:
    return (
        '<div style="margin:28px 0;padding:18px 20px;border:1px solid rgba(127,127,127,.35);border-radius:12px">'
        "<strong>Get new Claude Code skills by email</strong>"
        '<p style="margin:6px 0 12px">The index is rescanned from GitHub every week. Subscribe to hear about '
        "notable new skills and new SkillNest.dev packs. Free, unsubscribe anytime.</p>"
        f'<a href="{SUBSCRIBE_URL}" rel="noopener" style="font-weight:600">Subscribe &rarr;</a>'
        ' &nbsp;·&nbsp; <a href="/new/feed.xml">RSS feed of new skills</a> &nbsp;·&nbsp; <a href="/new/">New this week</a></div>'
    )


def new_home(skills: list[dict]) -> str:
    fresh = new_skills(skills, limit=6)
    if not fresh:
        return subscribe_box()
    cards = "\n".join(skill_card(s) for s in fresh)
    return (
        f'<section>\n<h2>New this week</h2>\n<div class="grid">{cards}</div>\n'
        f'<p><a href="/new/">See all new skills &rarr;</a></p>\n</section>\n{subscribe_box()}'
    )


def render_new(items: list[dict]) -> str:
    if items:
        intro = (f"{len(items)} Claude Code skills added to the index recently, newest first. "
                 "The list updates every week from a fresh GitHub scan.")
        grid = '<div class="grid">' + "\n".join(skill_card(s) for s in items) + "</div>"
    else:
        intro = "The index is rescanned from GitHub every week; skills it discovers will appear here."
        grid = '<p>No new skills since the last scan. Browse the <a href="/best/">best skills by topic</a> meanwhile.</p>'
    body = f"""<div class="wrap">
<section class="hero" style="padding:50px 0 30px">
<h1>New Claude Code skills this week</h1>
<p>{esc(intro)}</p>
</section>
{subscribe_box()}
<section>
{grid}
</section>
</div>"""
    page = layout(title=f"New Claude Code skills this week — {SITE_NAME}",
                  description="The newest Claude Code skills found on GitHub, updated weekly, with one-line install commands.",
                  body=body, canonical="/new/")
    if len(items) < 3:
        page = page.replace('content="index,follow,max-image-preview:large"', 'content="noindex,follow"')
    return page


def render_trending(items: list[dict]) -> str:
    upd = INSTALLS.get("updated") or ""
    rows = "\n".join(
        f'<tr><td>{i}</td><td><a href="/skills/{s["slug"]}/">{esc(s.get("name") or s["slug"])}</a>'
        f'<div style="color:var(--muted);font-size:13px">{esc((s.get("short_description") or "")[:110])}</div></td>'
        f'<td style="text-align:right">{weekly_installs(s):,}</td><td style="text-align:right">{(installs_text(s).replace("about ", "~") if total_installs(s) else "—")}</td></tr>'
        for i, s in enumerate(items, 1))
    body = f"""<div class="wrap">
<section class="hero" style="padding:50px 0 24px">
<h1>Trending Claude Code skills this week</h1>
<p>The Claude Code skills gaining the most installs this week, from skills.sh install data (updated {esc(upd)}).
Every skill links to its SkillNest.dev page with the install command and our safety scan result.</p>
</section>
<section><table style="width:100%;border-collapse:collapse;font-size:15px">
<thead><tr><th style="text-align:left">#</th><th style="text-align:left">Skill</th><th style="text-align:right">Installs this week</th><th style="text-align:right">All-time installs</th></tr></thead>
<tbody>{rows}</tbody></table>
<p style="color:var(--muted);font-size:13px;margin-top:12px">Install counts come from skills.sh and count installs made with the skills CLI; installs by git clone or plugin marketplaces are not included. New skills that start trending are added to SkillNest.dev every week.</p>
</section>
{subscribe_box()}
</div>"""
    return layout(title=f"Trending Claude Code Skills This Week | {SITE_NAME}",
                  description="The Claude Code skills gaining the most installs this week, with install counts, install commands and a safety scan for each.",
                  body=body, canonical="/trending/")


def rising_skills(skills: list[dict], min_gain: int = 10, limit: int = 40) -> tuple[list[tuple[dict, int, int]], str]:
    """Skills with the biggest star gain since the snapshot taken 6+ days ago."""
    path = PROJECT / "data" / "stars-history.json"
    try:
        hist = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return [], ""
    today = datetime.now().date()
    older = [d for d in sorted(hist) if (today - datetime.fromisoformat(d).date()).days >= 6]
    if not older:
        return [], ""
    base_day = older[-1]
    base = hist[base_day]
    rows = []
    for s in skills:
        if s.get("thin") or s["slug"] not in base:
            continue
        before = base[s["slug"]] or 0
        gain = (s.get("stars") or 0) - before
        # A 0 in the snapshot means "not looked up", and a jump of more than 3x in a week is almost
        # always a changed repo behind the slug, not real growth: leave both out.
        if before <= 0 or gain > before * 3:
            continue
        if gain >= min_gain:
            rows.append((s, gain, base[s["slug"]] or 0))
    rows.sort(key=lambda r: -r[1])
    return rows[:limit], base_day


def render_rising(rows: list[tuple[dict, int, int]], base_day: str) -> str:
    items = []
    for i, (s, gain, before) in enumerate(rows, 1):
        pct = f" (+{gain / before * 100:.0f}%)" if before and gain / before >= 0.01 else ""
        items.append(f'<tr><td>{i}</td><td><a href="/skills/{esc(s["slug"])}/">{esc(s["name"])}</a>'
                     f'<div style="color:var(--muted);font-size:13px">{esc(s.get("short_description", ""))[:110]}</div></td>'
                     f'<td style="white-space:nowrap">+{gain:,}{pct}</td><td>{fmt_stars(s.get("stars"))}</td>'
                     f'<td>{esc({"low": "Low risk", "review": "Review first", "high": "High risk"}.get((s.get("safety") or {}).get("verdict"), "Not scanned"))}</td></tr>')
    body = f"""<div class="wrap">
<section class="hero" style="padding:50px 0 24px">
<h1>Rising Claude Code skills this week</h1>
<p>The {len(rows)} Claude Code skills that gained the most GitHub stars since {esc(base_day)}, with each skill's safety scan result. Updated every week from a fresh GitHub scan.</p>
</section>
<section><div style="overflow-x:auto"><table class="bcmp">
<tr><th>#</th><th style="text-align:left">Skill</th><th>Stars gained</th><th>Total</th><th>Safety scan</th></tr>
{''.join(items)}</table></div>
<p style="color:var(--muted);font-size:14px;margin-top:12px">Star counts come from GitHub at each weekly scan. Rising fast is not the same as safe: check the scan result and read a skill's scripts before installing. See also <a href="/new/">new skills</a> and the <a href="/best/">best skills by topic</a>.</p>
</section>
</div>"""
    return layout(title=f"Rising Claude Code Skills This Week — {SITE_NAME}",
                  description="Claude Code skills gaining the most GitHub stars this week, with stars gained, totals and safety scan results. Updated weekly.",
                  body=body, canonical="/rising/")


TAG_UPPER = {"ai", "ui", "ux", "mcp", "seo", "pdf", "sql", "api", "cli", "llm", "aws", "gcp", "css", "html", "json", "yaml", "rag", "qa", "tdd", "e2e", "n8n"}


def tag_label(tag: str) -> str:
    return " ".join(w.upper() if w in TAG_UPPER else w.capitalize() for w in tag.replace("-", " ").replace("_", " ").split())


def tag_title(tag: str, n: int) -> str:
    if "claude" in tag or "skill" in tag or "agent" in tag:
        return f"{tag_label(tag)} Skills ({n})"
    return f"{tag_label(tag)} Claude Code Skills ({n})"


def fmt_stars(n) -> str:
    n = int(n or 0)
    if n < 1000:
        return str(n)
    return f"{n / 1000:.1f}".rstrip("0").rstrip(".") + "k"


_CJK_RX = _re.compile(r"[\u3040-\u30ff\u3400-\u9fff\uac00-\ud7af]")
TAG_SYNONYMS = {"claude-skill": "claude-skills", "claude-code-skill": "claude-code-skills", "agent-skill": "agent-skills", "skill": "skills", "claudecode": "claude-code"}
GENERIC_NAMES = {"skills", "skill", "agent skills", "claude skills", "claude code skills", "ai skills", "my skills"}


SLASH_JS = """<script>document.addEventListener('keydown',function(e){if(e.key!=='/'||e.ctrlKey||e.metaKey||e.altKey)return;var a=document.activeElement,tg=a&&a.tagName;if(tg==='INPUT'||tg==='TEXTAREA'||tg==='SELECT'||(a&&a.isContentEditable))return;var q=document.getElementById('q');e.preventDefault();if(q){q.focus();q.select();}else{location.href='/#search';}});if(location.hash==='#search'){var q0=document.getElementById('q');if(q0){q0.focus();}}</script>"""
COPY_JS = """<script>document.addEventListener('click',function(e){var b=e.target.closest&&e.target.closest('[data-cmd]');if(!b)return;var c=b.getAttribute('data-cmd'),t=b.textContent;function done(){b.textContent='Copied \u2713';setTimeout(function(){b.textContent=t;},1500);}if(navigator.clipboard){navigator.clipboard.writeText(c).then(done,function(){window.prompt('Copy this command:',c);});}else{window.prompt('Copy this command:',c);}});</script>"""


_TAG_COUNTS: Counter = Counter()


def tag_link(tag: str, all_skills: list[dict]) -> str:
    """Link a tag only if its page is indexable; thin tags stay plain text so crawlers skip noindex pages."""
    if not _TAG_COUNTS:
        _TAG_COUNTS.update(x for s in all_skills for x in (s.get("tags") or []))
    if (_TAG_COUNTS[tag] >= MIN_TAG_INDEX and tag in PILLAR_TAGS) or f"/tag/{tag}/" in KNOWN_URLS:
        return f'<a href="/tag/{esc(tag)}/">{esc(tag)}</a>'
    return f'<span style="opacity:.6">{esc(tag)}</span>'


def _trim_title(base: str, suffix: str = "", limit: int = 65) -> str:
    full = f"{base}{suffix}"
    plain = html.unescape(full)
    if len(plain) <= limit:
        return full
    if suffix and len(html.unescape(base)) <= limit:
        return base  # drop the brand suffix before cutting words off the title
    max_len = max(20, limit - 1)
    cut = plain[:max_len].rsplit(" ", 1)[0].strip() or plain[:max_len].strip()
    cut = cut.rstrip(" —–-:,|·")
    return f"{cut}…"


def _gh_repo(s: dict) -> str:
    m = _re.search(r"github\.com/([^/]+)/([^/#?]+)", s.get("repo_url") or "")
    return f"{m.group(1)}/{m.group(2).removesuffix('.git')}" if m else ""


def skill_title(s: dict) -> str:
    """Searchers type '<owner>/<repo>', '<skill> github' or '<skill> claude skill' (Search Console, Dec 2026),
    so the title carries the exact owner/repo, install intent and the safety result when they fit in 65 chars."""
    name = s.get("name") or s.get("slug") or ""
    repo = _gh_repo(s)
    tag = {"low": "Low Risk", "review": "Review First", "high": "High Risk"}.get((s.get("safety") or {}).get("verdict") or "")
    fits = lambda x: len(html.unescape(x)) <= 65  # noqa: E731
    norm = lambda x: _re.sub(r"[^a-z0-9]", "", x.lower())  # noqa: E731
    cands = []
    if repo:
        rn = repo.split("/", 1)[1]
        if norm(name) == norm(rn):
            cands += [f"{repo}: Claude Code Skill, Install & Safety" + (f" ({tag})" if tag else ""),
                      f"{repo}: Claude Skill Install & Safety" + (f" ({tag})" if tag else ""),
                      f"{repo} — Claude Code Skill" + (f" ({tag})" if tag else ": Install & Usage"),
                      f"{repo} — Claude Skill" + (f" ({tag})" if tag else "")]
        else:
            cands += [f"{name} ({repo}): Install & Safety" + (f" ({tag})" if tag else ""),
                      f"{name} ({repo}) — Claude Skill" + (f" ({tag})" if tag else ""),
                      f"{name} ({repo}): Claude Skill Install"]
    for c in cands:
        if fits(c):
            return c
    # Long repo names: still lead with the exact owner/repo people type (Bing/GSC queries, Dec 2026);
    # the end may be cut in the snippet, the matching part is at the front.
    if repo:
        for c in ([f"{name} ({repo})" + (f" — {tag}" if tag else "")] if norm(name) != norm(repo.split("/", 1)[1]) else []) + \
                 [f"{repo} — Claude Skill" + (f" ({tag})" if tag else ""), f"{repo} — Claude Skill", repo]:
            if len(html.unescape(c)) <= 80:
                return c
    author = s.get("author") or ""
    if author and author.lower() not in name.lower():
        name = f"{name} ({author})"
    if tag:
        for tail in (f" — Claude Code Skill ({tag})", f" — Claude Skill ({tag})"):
            if fits(name + tail):
                return name + tail
    if fits(name + " — Claude Code Skill: Install & Usage"):
        return name + " — Claude Code Skill: Install & Usage"
    if fits(name + " — Claude Skill: Install & Usage"):
        return name + " — Claude Skill: Install & Usage"
    return _trim_title(name, " — Claude Code Skill", 65)


def skill_desc(s: dict) -> str:
    """Meta description: what it does, the exact repo, then the two things searchers come for (install, safety)."""
    repo = _gh_repo(s)
    v = {"low": "Low risk", "review": "Review first", "high": "High risk"}.get((s.get("safety") or {}).get("verdict") or "")
    tail = (f" {repo} on GitHub, {fmt_stars(s.get('stars'))} stars." if repo else "") + \
           " Install command" + (f" and safety scan ({v})." if v else ", FAQ and alternatives.")
    short = (s.get("short_description") or "").strip().rstrip(".")
    room = 155 - len(tail) - 1
    if len(short) > room:
        short = short[:max(0, room - 1)].rsplit(" ", 1)[0].rstrip(",;:—-") + "…"
    return (short + "." if short and not short.endswith("…") else short) + tail


_NAV_SENT_RX = _re.compile(r"^(follow me|follow @|check out|star |⭐|if you (like|find)|give (it|us) a star|join (our|the) discord|already installed)", _re.I)


def clean_readme(t: str) -> str:
    """Turn a raw README excerpt into plain prose; '' if nothing readable is left."""
    t = t or ""
    t = _re.sub(r"\x60\x60\x60[\s\S]*?\x60\x60\x60", " ", t)
    t = _re.sub(r"<!--[\s\S]*?-->", " ", t)
    t = _re.sub(r"<[a-zA-Z/][^>]*$", " ", t)
    t = _re.sub(r"\[!\[[^\]]*\]\([^)]*\)\]\([^)]*\)", " ", t)
    t = _re.sub(r"!\[[^\]]*\]\([^)]*\)", " ", t)
    t = _re.sub(r"\[!?\[[^\]]*\]\]?\[[^\]]*\]\]?", " ", t)
    t = _re.sub(r"\[([^\]]*)\]\[[^\]]*\]", r"\1", t)
    t = _re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", t)
    t = _re.sub(r"<[^>]+>", " ", t)
    t = _re.sub(r"https?://\S+", " ", t)
    t = _re.sub(r"(\*\*|__|\x60|~~|\*)", "", t)
    t = _re.sub(r"(^|\s)[#>]+(?=\s)", " ", t)
    t = _re.sub(r"[|\[\]{}<>]", " ", t)
    t = _re.sub(r"&[a-z]+;", " ", t)
    t = _re.sub(r"\s+", " ", t)
    t = _re.sub(r"(?:[^·.!?:]{1,25}?\s?·\s?)+\S+", " ", t)
    t = _re.sub(r"(?:\s-\s[^.\-]{1,30}){3,}(?:\s-)?", " ", t)
    t = _re.sub(r"(?:\s-\s[A-Z][\w' ]{1,25}){2,}", " ", t)
    t = _re.sub(r"[-=]{3,}", " ", t)
    t = _re.sub(r"(?i)\b(sponsored|supported|brought to you) by\s+[\w.-]+\s*", " ", t)
    sents = [x for x in _re.split(r"(?<=[.!?。])\s+", t) if not _NAV_SENT_RX.match(x.strip())]
    if len(sents) > 1 and not _re.search(r"[.!?。…)]$", sents[-1].strip()) and len(sents[-1]) < 80:
        sents = sents[:-1]  # drop a cut-off fragment at the end
    t = _re.sub(r"\s+", " ", " ".join(sents)).strip()
    t = _re.sub(r"\s+([.,;:!?])", r"\1", t).replace("..", ".")
    if len(t) > 600:
        cut = t[:600]
        k = max(cut.rfind(". "), cut.rfind("。"))
        t = cut[:k + 1] if k > 200 else _re.sub(r"\s+\S*$", "", cut) + "…"
    latin = len(_re.findall(r"[A-Za-z]", t))
    if len(t) < 60 or latin < len(t) * 0.5:
        return ""
    return t


def long_html(s: dict) -> str:
    ld = s.get("long_description") or ""
    return f'<p class="long">{esc(ld)}</p>' if ld else ""


def tidy_skill(s: dict) -> None:
    """Keep the repo's own casing for short names (ECC, ELI5) and give non-English descriptions an English line."""
    seg = (s.get("repo_url") or "").rstrip("/").split("/")[-1]
    if (s.get("name") or "").lower() in GENERIC_NAMES and s.get("author"):
        s["name"] = f"{s['author']}/{seg}"
    if seg and len(seg) <= 5 and seg.lower() == (s.get("name") or "").replace(" ", "-").lower():
        s["name"] = seg
    s["tags"] = list(dict.fromkeys(TAG_SYNONYMS.get(t, t) for t in (s.get("tags") or [])))
    s["long_description"] = clean_readme(s.get("long_description", ""))
    desc = s.get("short_description") or ""
    clean = _re.sub(r"\s*(?:\b[A-Za-z]{1,12}:\s+)?\(?https?://\S+\)?", "", desc).strip(" -–—:|·")
    if clean != desc:
        s["short_description"] = clean or f"{s.get('name') or s.get('slug')}: a Claude Code skill by {s.get('author') or 'its author'}."
        desc = s["short_description"]
    if _CJK_RX.search(desc):
        lang = ("Korean" if _re.search(r"[\uac00-\ud7af]", desc)
                else "Japanese" if _re.search(r"[\u3040-\u30ff]", desc) else "Chinese")
        s["short_description_orig"] = desc
        s["short_description"] = (f"{s.get('name') or s.get('slug')}: a Claude Code skill by {s.get('author') or 'its author'}. "
                                  f"The original description is in {lang}; see the GitHub README for details.")


try:
    from validator_page import render_validator
except ImportError:  # page module missing: site still builds without the tool
    render_validator = None

try:
    from pagesnap_page import render_pagesnap
except ImportError:  # page module missing: site still builds without it
    render_pagesnap = None

try:
    from best_guides import BEST_GUIDES
except ImportError:  # guides file missing: pages still build without intros
    BEST_GUIDES = {}


def best_guide_html(slug: str, label: str, items: list[dict]) -> str:
    guide = BEST_GUIDES.get(slug)
    if not guide:
        return ""
    intro, prompts = guide
    quick = ""
    if items:
        top = items[0]
        cmd = install_cmd(top)
        asks = "".join(f"<li>&ldquo;{esc(p)}&rdquo;</li>" for p in prompts)
        quick = (
            f'<h2 style="margin-top:22px">Quick start</h2>'
            f'<p>Install the top pick, <a href="/skills/{esc(top["slug"])}/">{esc(top["name"])}</a>, with one command:</p>'
            f'<pre><code>{esc(cmd)}</code></pre>'
            f'<button type="button" data-cmd="{esc(cmd)}" style="font-size:12px;padding:4px 10px;border-radius:6px;'
            f'border:1px solid rgba(127,127,127,.45);background:transparent;color:inherit;cursor:pointer">Copy install command</button>'
            f'<p style="margin-top:14px">Claude Code picks new skills up automatically. Pick the skill from the list below that matches your task, then describe the task in plain words. Typical requests in this area:</p>'
            f'<ul>{asks}</ul>'
            f'<p style="color:var(--muted);font-size:14px">On Windows? See the '
            f'<a href="/blog/install-claude-code-skills-windows/">Windows install guide</a>.</p>'
        )
    return (f'<section class="detail" style="display:block;padding-top:0">'
            f'<h2>How to use {esc(label)} skills in Claude Code</h2><p>{intro}</p>{quick}</section>')


def main() -> int:
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir(parents=True, exist_ok=True)

    raw_skills = clean_skills(json.loads(DATA.read_text(encoding="utf-8")))
    skills = [s for s in raw_skills if _is_safe_skill_item(s)]
    _MERGED = json.loads((PROJECT / "data" / "merged-skills.json").read_text(encoding="utf-8"))["merge"]
    skills = [s for s in skills if s["slug"] not in _MERGED]  # copies of a bigger skill: 301 instead (see _redirects)
    if len(skills) != len(raw_skills):
        print(f"[safety] filtered {len(raw_skills) - len(skills)} blocked skill(s)")
    _meta = X.load_meta(PROJECT / "data" / "skill_meta.json")
    _safety = SV.load(PROJECT / "data" / "safety.json")
    _safety_hist = SV.load(PROJECT / "data" / "safety_history.json")
    _repo_key = lambda s: _re.sub(r"(https?://github\.com/[^/]+/[^/#?]+).*", r"\1", (s.get("repo_url") or "").lower()).removesuffix(".git")  # noqa: E731
    _repo_n = Counter(_repo_key(s) for s in skills if s.get("repo_url"))
    for s in skills:
        s["repo_listings"] = _repo_n.get(_repo_key(s), 0)
    for s in skills:
        s["safety"] = _safety.get(s["slug"]) or {}
        s["safety_history"] = _safety_hist.get(s["slug"]) or []
        # Full SKILL.md, downloaded and rendered weekly by scripts/fetch_skill_md.py
        _smd = PROJECT / "data" / "skill_md" / f"{s['slug']}.html"
        if _smd.exists():
            s["_smd_html"] = _smd.read_text(encoding="utf-8")
            _raw = PROJECT / "data" / "skill_md" / f"{s['slug']}.txt"
            s["_smd_raw"] = _raw.read_text(encoding="utf-8") if _raw.exists() else ""
        s["meta"] = _meta.get(s["slug"]) or {}
        m = s["meta"]
        # Other scanners' results on skills.sh (scripts/audits.py) for the skill this page's scan covers
        _am = _re.match(r"https://github\.com/([^/]+/[^/#?]+)", s.get("repo_url") or "")
        _aid = (((s.get("meta") or {}).get("skill_md") or {}).get("name") or "").strip().lower()
        if _am and _aid:
            s["audit_key"] = f"{_am.group(1).removesuffix('.git').lower()}/{_aid}"
            if int((s.get("meta") or {}).get("skill_count") or 0) > 1:
                s["audit_label"] = _aid
        if not s.get("stars") and m.get("repo_stars"):
            s["stars"] = m["repo_stars"]
        trig = ((m.get("skill_md") or {}).get("description") or "").strip()
        weak = "a Claude Code skill by" in (s.get("short_description") or "") or "original description is in" in (s.get("short_description") or "")
        if weak and trig and len(_re.findall(r"[A-Za-z]", trig)) > len(trig) * 0.6:
            first = _re.split(r"(?<=[.!?])\s", trig)[0]
            s["short_description"] = first if len(first) <= 220 else first[:217].rsplit(" ", 1)[0] + "…"
        # thin page: no stars, no SKILL.md found, generic description -> keep page, drop from index
        s["thin"] = (s.get("stars") or 0) < 3 and not m.get("skill_md") and (weak or len(s.get("long_description") or "") < 80)
    print(f"[gen] meta for {sum(1 for s in skills if s['meta'])} skills")
    print(f"[gen] {len(skills)} skills")

    # Index only pages with enough unique content for Google to value (Dec 2026: GSC showed
    # ~650 skill pages "crawled - currently not indexed", so the bar is higher now).
    # A page is indexable when it is featured, or it has a real SKILL.md trigger description
    # and some demand signal (in a /best/ guide, 20+ stars, or 5+ stars and active), or it has
    # a long README description and is in a /best/ guide or has 50+ stars of its own.
    # Everything else stays live for visitors but gets noindex,follow and leaves the sitemap,
    # so crawl budget goes to the pages that can rank. Dead or archived repos are always noindex.
    _best_members = {x["slug"] for _t, _l, items in best_pages(skills) for x in items}
    _today = datetime.now().date()
    for s in skills:
        m = s.get("meta") or {}
        try:
            _age = (_today - datetime.fromisoformat(str(m.get("pushed_at") or s.get("updated_at") or "")[:10]).date()).days
        except ValueError:
            _age = 9999
        _st = s.get("stars") or 0
        _trig = bool((m.get("skill_md") or {}).get("description"))
        _dead = m.get("archived") or ((s.get("safety") or {}).get("verdict") in (None, "unscanned") and s["slug"] not in OWN_SKILLS)
        _trig = len(((m.get("skill_md") or {}).get("description") or "").strip()) > 40
        _own = _st if shared_n(s) <= 1 else 0
        _longd = len(s.get("long_description") or "") >= 200
        _best = s["slug"] in _best_members
        _keep = (
            s["slug"] in OWN_SKILLS
            or bool(s.get("featured"))
            or (_trig and (_best or _st >= 20 or (_st >= 5 and _age <= 120)))
            or (_longd and (_best or _own >= 50))
        )
        if _dead or not _keep:
            s["thin"] = True
    # Dec 2026 prune: Google indexed only a handful of ~300 skill pages, so only a short allowlist
    # stays indexable: pages already showing in Search Console plus the top starred /best/ picks.
    _keep_cfg = json.loads((PROJECT / "data" / "index-keep.json").read_text())
    _allow = set(_keep_cfg["gsc"]) | set(_keep_cfg["top"]) | set(_keep_cfg["own"])
    _allow |= {s["slug"] for s in skills if weekly_installs(s) >= 200}  # real demand this week
    _allow |= {r.split("/")[1] for r in _GUIDES if r.startswith("skills/")}  # hand-written guide pages
    # Dec 17 2026: also drop near-duplicates Google treats as copies (mirrors/forks of the official
    # anthropics/skills repo) and tiny repos (<10 stars), unless the page already earns clicks.
    _click_keep = {"stickman-video-director", "line-art-animation", "t3code", "xiaodou-open-platform",
                   "humanizer-indonesia", "cleanyourtv", "scroll-craft"}
    _guide_slugs = {r.split("/")[1] for r in _GUIDES if r.startswith("skills/")}
    for s in skills:
        _st = s.get("stars") or 0
        _protected = s["slug"] in OWN_SKILLS or s["slug"] in _click_keep or s["slug"] in _guide_slugs
        if not _protected and (_st < 10 or ("anthropic" in s["slug"] and _st < 200)):
            _allow.discard(s["slug"])
    # Dec 17 2026 rebuild: GSC showed skill pages acting as doorway pages for repo-name queries
    # (the real destination is GitHub) and dragging the whole site into "crawled - not indexed".
    # Only our own skills and skills with a hand-written guide keep a page; every other skill
    # links straight to GitHub, and the old URLs that had search impressions 301 to the repo.
    _old_allow = set(_allow)
    _allow = set(OWN_SKILLS) | _guide_slugs
    # Dec 22 2026: Search Console showed the Dec 17 redirects handed ~40% of impressions to GitHub.
    # Every skill page Google actually showed in the last 90 days is built and indexable again.
    _allow |= set(_keep_cfg.get("gsc_90d", [])) & {s["slug"] for s in skills}
    # Badge program: skills whose README shows a SkillNest.dev badge or link always get a page
    # (scripts/find_badges.py, weekly). The badge links to that page, so it must exist.
    _bh_path = PROJECT / "data" / "badge-holders.json"
    BADGE_HOLDERS.update(json.loads(_bh_path.read_text()) if _bh_path.exists() else {})
    _allow |= set(BADGE_HOLDERS) & {s["slug"] for s in skills}
    # Author submissions (data/submitted.json): the author came to us and gets a page to link to.
    _sub_path = PROJECT / "data" / "submitted.json"
    if _sub_path.exists():
        _allow |= set(json.loads(_sub_path.read_text()).get("skills", {})) & {s["slug"] for s in skills}
    # Skills listed in the free starter pack (starter-pack/SKILLS.md) link to their page, so it must exist.
    _sp_file = PROJECT / "starter-pack" / "SKILLS.md"
    if _sp_file.exists():
        _allow |= set(_re.findall(r"skillnest\.dev/skills/([\w.-]+)/", _sp_file.read_text(encoding="utf-8"))) & {s["slug"] for s in skills}
    # URLs Google has indexed (data/known-urls.json) are never dropped: the skill page is rebuilt,
    # or, for URL-shaped duplicate slugs, 301s to the repo. scripts/seo_audit.py enforces this.
    _known_slugs = {u.split("/")[2] for u in KNOWN_URLS if u.startswith("/skills/")}
    _all_slugs = {s["slug"] for s in skills}
    _known_junk = {sl for sl in _known_slugs if sl.startswith("https-github-com")}
    _allow |= (_known_slugs & _all_slugs) - _known_junk
    _REDIRECT_TO_REPO = {s["slug"]: s.get("repo_url") for s in skills
                         if (s["slug"] in _old_allow or s["slug"] in _known_junk) and s["slug"] not in _allow
                         and (s.get("repo_url") or "").startswith("https://github.com/")}
    for s in skills:
        s["thin"] = s["slug"] not in _allow
    print(f"[gen] indexable skill pages: {sum(1 for s in skills if not s.get('thin'))} of {len(skills)}")

    urls: list[str] = ["/"]

    # Home
    from report_post import build_post as _report
    BLOG_POSTS.insert(0, _report(PROJECT, skills))
    from pipe_post import build_post as _pipe
    BLOG_POSTS.insert(0, _pipe(PROJECT, skills))
    from disagree_post import build_post as _disagree
    _dp = _disagree(PROJECT, skills)
    if _dp:  # only once audits.json has enough overlap with our scan
        BLOG_POSTS.insert(0, _dp)

    # Annual data report (standalone page + downloadable JSON)
    import state_report as _state
    _sr = _state.build(PROJECT, skills)
    _sr_body = f"""<div class="wrap">
<div class="detail" style="display:block;max-width:760px">
<div class="breadcrumb"><a href="/">Home</a> › Reports › {esc(_sr['title'])}</div>
<h1>{esc(_sr['title'])}</h1>
<p class="short">{esc(_sr['lede'])}</p>
<p style="color:var(--muted);font-size:14px;margin-bottom:28px">{SITE_NAME} · Published <time datetime="{_sr['published']}">{_sr['published']}</time> · Data updated weekly</p>
<article class="long">{_sr['body']}{_post_faq_html({'faq': _sr['faq']})}</article>
</div>
</div>"""
    _sr_ld = [
        {"@context": "https://schema.org", "@type": "Article", "headline": _sr["title"], "description": _sr["description"],
         "datePublished": _sr["published"], "dateModified": _sr["data"]["activity"]["as_of"] or _sr["published"],
         "mainEntityOfPage": f"{SITE_URL}{_sr['url']}", "image": f"{SITE_URL}/og.png",
         "author": {"@type": "Organization", "name": SITE_NAME, "url": f"{SITE_URL}/"},
         "publisher": {"@type": "Organization", "name": SITE_NAME, "url": f"{SITE_URL}/"}},
        {"@context": "https://schema.org", "@type": "Dataset", "name": "State of Agent Skills 2027 dataset",
         "description": _sr["description"], "url": f"{SITE_URL}{_sr['url']}", "license": "https://creativecommons.org/licenses/by/4.0/",
         "creator": {"@type": "Organization", "name": SITE_NAME, "url": f"{SITE_URL}/"},
         "dateModified": _sr["data"]["activity"]["as_of"] or _sr["published"],
         "distribution": [{"@type": "DataDownload", "encodingFormat": "application/json", "contentUrl": f"{SITE_URL}/data/{_sr['slug']}.json"}]},
        {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in _sr["faq"]]},
    ]
    _sr_head = "".join(f'<script type="application/ld+json">{json.dumps(x, ensure_ascii=False)}</script>' for x in _sr_ld)
    write_file(f"{_sr['slug']}/index.html", layout(title=_sr["seo_title"], description=_sr["description"], body=_sr_body,
                                                   canonical=_sr["url"], extra_head=_sr_head))
    write_file(f"data/{_sr['slug']}.json", json.dumps({"report": _sr["title"], "url": f"{SITE_URL}{_sr['url']}",
                                                       "license": "CC BY 4.0", **_sr["data"]}, indent=1, ensure_ascii=False))
    urls.append(_sr["url"])

    # Monthly security reports (frozen snapshots in data/reports/, see scripts/monthly_security_report.py)
    import monthly_report as _mr
    _mr_pages, _mr_index = _mr.build_all(PROJECT)
    for _p in _mr_pages:
        _p_body = f"""<div class="wrap">
<div class="detail" style="display:block;max-width:760px">
<div class="breadcrumb"><a href="/">Home</a> › <a href="/reports/">Reports</a> › {esc(_p['title'])}</div>
<h1>{esc(_p['title'])}</h1>
<p class="short">{esc(_p['lede'])}</p>
<p style="color:var(--muted);font-size:14px;margin-bottom:28px">{SITE_NAME} · Data as of <time datetime="{_p['published']}">{_p['published']}</time> · Published monthly</p>
<article class="long">{_p['body']}</article>
</div>
</div>"""
        _p_ld = [
            {"@context": "https://schema.org", "@type": "Article", "headline": _p["title"], "description": _p["description"],
             "datePublished": _p["published"], "dateModified": _p["published"], "mainEntityOfPage": f"{SITE_URL}{_p['url']}",
             "image": f"{SITE_URL}/og.png", "author": {"@type": "Organization", "name": SITE_NAME, "url": f"{SITE_URL}/"},
             "publisher": {"@type": "Organization", "name": SITE_NAME, "url": f"{SITE_URL}/"}},
            {"@context": "https://schema.org", "@type": "Dataset", "name": _p["title"] + " dataset", "description": _p["description"],
             "url": f"{SITE_URL}{_p['url']}", "license": "https://creativecommons.org/licenses/by/4.0/",
             "creator": {"@type": "Organization", "name": SITE_NAME, "url": f"{SITE_URL}/"},
             "distribution": [{"@type": "DataDownload", "encodingFormat": "application/json",
                               "contentUrl": f"{SITE_URL}/data/reports/security-{_p['month']}.json"}]},
            {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
                {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in _p["faq"]]},
        ]
        write_file(f"{_p['slug']}/index.html", layout(title=_p["seo_title"], description=_p["description"], body=_p_body,
                   canonical=_p["url"], extra_head="".join(f'<script type="application/ld+json">{json.dumps(x, ensure_ascii=False)}</script>' for x in _p_ld)))
        write_file(f"data/reports/security-{_p['month']}.json",
                   (PROJECT / "data" / "reports" / f"security-{_p['month']}.json").read_text(encoding="utf-8"))
        urls.append(_p["url"])
    if _mr_pages:
        write_file("reports/index.html", layout(title="Claude Skill Security Reports (Monthly)",
                   description="Monthly data on what public Claude Code skills do on your machine: risky patterns, prompt injection and MCP supply chain. Free to cite.",
                   body=f"""<div class="wrap"><div class="detail" style="display:block;max-width:760px">
<div class="breadcrumb"><a href="/">Home</a> › Reports</div><h1>Claude Skill Security Reports</h1>
<article class="long">{_mr_index}</article></div></div>""", canonical="/reports/"))
        urls.append("/reports/")
    # Claude Code Starter Pack (starter-pack/ in the repo): download page + zip built from the folder
    _sp_dir = PROJECT / "starter-pack"
    if _sp_dir.exists():
        import io as _io, zipfile as _zf
        _buf = _io.BytesIO()
        with _zf.ZipFile(_buf, "w", _zf.ZIP_DEFLATED) as _z:
            for _f in sorted(_sp_dir.rglob("*")):
                if _f.is_file():
                    _z.write(_f, "claude-code-starter-pack/" + _f.relative_to(_sp_dir).as_posix())
        (OUT / "starter-pack").mkdir(parents=True, exist_ok=True)
        (OUT / "starter-pack" / "claude-code-starter-pack.zip").write_bytes(_buf.getvalue())
        _sp_n = len(_re.findall(r"^### ", (_sp_dir / "SKILLS.md").read_text(encoding="utf-8"), _re.M))
        _sp_order = ["general", "web-app", "api", "mobile", "data", "cli-library"]
        _sp_tpl = sorted((x.stem for x in (_sp_dir / "claude-md").glob("*.md")), key=lambda t: _sp_order.index(t) if t in _sp_order else 99)
        _sp_names = {"general": "any project", "web-app": "web app (React / Next.js)", "api": "backend API (Python / FastAPI)",
                     "mobile": "mobile (React Native / Expo)", "data": "data and ML (Python)", "cli-library": "CLI tool or library"}
        _sp_gh = "https://github.com/skillnest-dev/awesome-safe-claude-skills/tree/main/starter-pack"
        _sp_body = f"""<div class="wrap"><div class="detail" style="display:block;max-width:760px">
<div class="breadcrumb"><a href="/">Home</a> › Starter pack</div>
<h1>SkillNest Starter Pack for Claude Code (free)</h1>
<p class="short">Set up Claude Code without installing a risky skill: {len(_sp_tpl)} CLAUDE.md templates, {_sp_n} popular skills rated low risk by SkillNest's weekly safety scan, and a 10-minute check for any other skill.</p>
<p style="margin:22px 0;display:flex;flex-wrap:wrap;gap:12px 16px;align-items:center"><a class="btn" href="/starter-pack/claude-code-starter-pack.zip" style="display:inline-block;padding:12px 18px;border-radius:8px;background:#a78bfa;color:#111;font-weight:600;text-decoration:none">Download the pack (.zip, {max(1, round(len(_buf.getvalue()) / 1024))} KB)</a>
<a href="{_sp_gh}" rel="noopener" style="white-space:nowrap">or browse it on GitHub</a></p>
<article class="long">
<h2>What's inside</h2>
<ul>
<li><strong>{len(_sp_tpl)} CLAUDE.md templates:</strong> {", ".join(esc(_sp_names.get(t, t)) for t in _sp_tpl)}. Short, with concrete commands and rules, following Anthropic's guidance (under 200 lines, instructions you can check). Run <code>/init</code> first, then copy in what it missed.</li>
<li><strong>{_sp_n} safety-scanned skills</strong> sorted by job (coding habits, UI design, documents and diagrams, writing, product and marketing, mobile, notes, making your own skills), each with its install command, what it can touch, and a link to its live scan result.</li>
<li><strong>A ten-minute checklist</strong> to run before installing any skill, built from how real malicious skills worked in 2025–2026: fake setup steps, payloads in linked files, invisible characters, hooks, look-alike MCP packages and updates that change a skill after you installed it.</li>
</ul>
<div style="margin:24px 0;padding:16px 18px;border:1px solid #22c55e;border-radius:10px;background:rgba(34,197,94,.07)">
<p style="margin:0 0 6px;font-weight:700">Want Claude Code to stop dangerous commands on its own?</p>
<p style="margin:0 0 10px"><strong>SkillNest Pro ($19)</strong> adds a guard hook that blocks <code>rm -rf ~</code>, reading <code>.env</code> or SSH keys, and asks before <code>curl | sh</code> or <code>git push --force</code>. It also has ready setups for Next.js, Python APIs and Expo with <code>/check</code>, <code>/review</code> and <code>/ship</code> commands. One-command install, tested with real Claude Code.</p>
<a href="https://skillnestdev.gumroad.com/l/nkqxpa" rel="noopener" style="font-weight:600">See SkillNest Pro on Gumroad →</a>
</div>
<h2>Why a safety-scanned list</h2>
<p>A skill is a folder of instructions, and often scripts, that Claude can run with your permissions. In the <a href="/reports/">monthly security report</a>, about 1 in 4 public skills does something worth reading first. Every skill in this pack scanned as low risk, and its SkillNest page shows the result again every week, because skills change after they're listed.</p>
<h2>Before you rely on it</h2>
<p>The scan is an automated pattern check, not a security audit or a guarantee. A skill rated low risk can still have bugs or change after it was scanned, and installing one is your decision. The pack is provided as is, without warranty.</p>
<h2>License</h2>
<p>Everything in the pack (templates, checklist, skill list) is MIT licensed. The skills it lists are not included: each stays on its author's GitHub under its own license. This page always has the newest version; the source is in the <a href="{_sp_gh}" rel="noopener">GitHub folder</a>.</p>
<p style="color:var(--muted);font-size:14px">SkillNest is an independent project, not affiliated with or endorsed by Anthropic. Claude and Claude Code are trademarks of Anthropic, PBC.</p>
</article></div></div>"""
        shutil.copy(PROJECT / "site" / "brand" / "starter-pack-og.png", OUT / "starter-pack" / "og.png")
        write_file("starter-pack/index.html", layout(title="SkillNest Starter Pack for Claude Code (Free): CLAUDE.md + Skills",
                   description=f"Free starter pack for Claude Code: {len(_sp_tpl)} CLAUDE.md templates, {_sp_n} skills rated low risk by the SkillNest scan, and a 10-minute checklist before installing any skill.",
                   body=_sp_body, canonical="/starter-pack/").replace(f"{SITE_URL}/og.png", f"{SITE_URL}/starter-pack/og.png")
                   .replace('content="SkillNest.dev, a directory of open-source Claude Code skills"',
                            'content="SkillNest Starter Pack for Claude Code: 6 CLAUDE.md templates, 24 skills rated low risk, 10-minute check"'))
        urls.append("/starter-pack/")
    write_file("index.html", render_home(skills))

    # Skill detail
    # Dec 2026: pages Google would not index are not built at all; links to them go to GitHub instead
    # Exception: skills whose authors were invited to add the safety badge (data/badge-outreach.json)
    # always get a page, because the invitation links to /skills/SLUG/#safety. They stay noindex,
    # out of the sitemap, and other pages still link to GitHub for them.
    _outreach = json.loads((PROJECT / "data" / "badge-outreach.json").read_text())
    _outreach_repos = {r.lower() for sec in ("contacted", "proposed") for r in _outreach.get(sec, {})}
    def _repo_key(x: dict) -> str:
        _m = _re.match(r"https://github\.com/([^/]+/[^/#?]+)", x.get("repo_url") or "")
        return _m.group(1).removesuffix(".git").lower() if _m else ""
    _outreach_pages = 0
    for s in skills:
        if s.get("thin"):
            if _repo_key(s) in _outreach_repos:
                write_file(
                    f"skills/{s['slug']}/index.html",
                    render_skill(s, skills).replace('content="index,follow,max-image-preview:large"', 'content="noindex,follow"'),
                )
                _outreach_pages += 1
            continue
        write_file(f"skills/{s['slug']}/index.html", render_skill(s, skills))
        urls.append(f"/skills/{s['slug']}/")
        _col = SUBS.get(s["slug"])
        if _col:  # own pages for the most substantial skills inside the biggest collections
            for _x in _col.get("skills") or []:
                if _x["id"] in SUB.page_ids(_col):
                    _u, _h = SUB.render_page(s, _x, _col, layout, X.marketplace_cmd(s))
                    write_file(_u.lstrip("/") + "index.html", _h)
                    urls.append(_u)
    print(f"[gen] noindex pages kept for badge outreach: {_outreach_pages}")

    # Category pages
    cats: dict[str, list[dict]] = {}
    for s in skills:
        cats.setdefault(s.get("category", "other"), []).append(s)
    for cat, items in cats.items():
        _cpage = render_listing(
            title=f"{cat.replace('-', ' ').title()} Skills ({len(items)})",
            description=category_desc(cat, items),
            skills=items,
            canonical=f"/category/{cat}/",
        )
        if f"/category/{cat}/" in KNOWN_URLS:  # Google indexed it: keep it indexable
            urls.append(f"/category/{cat}/")
        else:
            _cpage = _cpage.replace('content="index,follow,max-image-preview:large"', 'content="noindex,follow"')
        write_file(f"category/{cat}/index.html", _cpage)

    # Tag pages
    tags: dict[str, list[dict]] = {}
    for s in skills:
        for t in (s.get("tags") or []):
            tags.setdefault(t, []).append(s)
    for tag, items in tags.items():
        # Dec 2026: thousands of thin tag pages made the site look mass-generated; build only pillar tags
        _known_tag = f"/tag/{tag}/" in KNOWN_URLS
        if tag not in PILLAR_TAGS and not _known_tag:
            continue
        page = render_listing(
            title=tag_title(tag, len(items)),
            description=f"{len(items)} open-source Claude Code skill{'s' if len(items) > 1 else ''} tagged {tag}, ranked by GitHub stars, each with a one-line install command.",
            skills=items,
            canonical=f"/tag/{tag}/",
        )
        if len(items) < MIN_TAG_INDEX or tag not in PILLAR_TAGS:
            page = page.replace('content="index,follow,max-image-preview:large"', 'content="noindex,follow"')
        _is_orphan_tag = tag in _ORPHAN_NOINDEX_TAGS or tag not in PILLAR_TAGS
        if _is_orphan_tag:
            page = page.replace('content="index,follow,max-image-preview:large"', 'content="noindex,follow"').replace('content="index,follow"', 'content="noindex,follow"')
        if _known_tag:  # Google indexed it: keep it indexable (data/known-urls.json)
            page = page.replace('content="noindex,follow"', 'content="index,follow,max-image-preview:large"')
            urls.append(f"/tag/{tag}/")
        else:
            page = page.replace('content="index,follow,max-image-preview:large"', 'content="noindex,follow"')  # Dec 2026: other tag pages noindex
        write_file(f"tag/{tag}/index.html", page)

    # Compare pages — top 12 featured × 12 other = ~50 cross pairs
    top = [s for s in skills if s.get("featured")] + skills
    seen_pairs = set()
    compare_count = 0
    for a, b in ([] if True else compare_pairs(skills)):  # Dec 2026: thin compare pages removed
        key = tuple(sorted([a["slug"], b["slug"]]))
        if key in seen_pairs or a["slug"] == b["slug"]:
            continue
        seen_pairs.add(key)
        write_file(f"compare/{a['slug']}-vs-{b['slug']}/index.html", render_compare(a, b))
        compare_count += 1

    # Tools
    if render_validator:
        write_file("tools/skill-md-validator/index.html", render_validator(layout))
        urls.append("/tools/skill-md-validator/")
    from markdown_viewer_page import VENDOR as _mdv, render_markdown_viewer
    shutil.copytree(_mdv, OUT / "tools" / "markdown-viewer", dirs_exist_ok=True)
    write_file("tools/markdown-viewer/index.html", render_markdown_viewer(layout))
    urls.append("/tools/markdown-viewer/")
    from dev_tools_pages import PAGES as _dev_pages, VENDOR as _dev_vendor
    for _route, _folder, _render in _dev_pages:
        shutil.copytree(_dev_vendor / _folder, OUT / _route, dirs_exist_ok=True)
        write_file(f"{_route}/index.html", _render(layout))
        urls.append(f"/{_route}/")
    from is_safe_pages import write_all as _is_safe_write
    urls += _is_safe_write(layout, write_file)
    from guard_page import render as _guard_render
    write_file("tools/skill-scan-action/index.html", _guard_render(layout))
    urls.append("/tools/skill-scan-action/")
    from teams_page import render as _teams_render
    write_file("teams/index.html", _teams_render(layout))
    urls.append("/teams/")
    from llm_cost_page import render_llm_cost
    write_file("tools/llm-cost-calculator/index.html", render_llm_cost(layout))
    urls.append("/tools/llm-cost-calculator/")
    from checker_page import render_checker
    _sc = Counter((s.get("safety") or {}).get("verdict") for s in skills)
    write_file("tools/skill-safety-checker/index.html", render_checker(layout, {"total": sum(_sc[v] for v in ("low", "review", "high")), "review": _sc["review"], "high": _sc["high"]}))
    urls.append("/tools/skill-safety-checker/")
    if render_pagesnap:
        write_file("tools/pagesnap/index.html", render_pagesnap(layout))
        urls.append("/tools/pagesnap/")
    write_file("privacy/index.html", layout(title=f"Privacy Policy — {SITE_NAME}", description="How SkillNest.dev handles analytics, cookies and server logs, and how to opt out.", body=PRIVACY_HTML, canonical="/privacy/"))
    write_file("about/index.html", layout(title=f"About {SITE_NAME}: Claude Code Skills Directory", description="SkillNest.dev is a free, independent directory of open-source Claude Code skills, with install commands, use-case guides and a weekly safety scan.", body=ABOUT_HTML, canonical="/about/"))
    urls += ["/about/", "/privacy/"]
    write_file("safety/index.html", SV.render_index(layout, skills, SITE_NAME))
    # Safety changes: site-wide page + feed, and one feed per skill page
    _changes = SV.all_changes(skills)
    write_file("safety/changes/index.html", SV.render_changes_page(layout, _changes, SITE_NAME))
    write_file("safety/changes.xml", SV.changes_feed(f"Claude Code skill safety changes — {SITE_NAME}", f"{SITE_URL}/safety/changes/",
                                                     "Weekly rescan: Claude Code skills whose safety scan result changed.", _changes, SITE_URL))
    if len(_changes) >= 10:
        urls.append("/safety/changes/")
    _by_slug_changes: dict[str, list] = {}
    for _c in _changes:
        _by_slug_changes.setdefault(_c["skill"]["slug"], []).append(_c)
    for s in skills:
        if (OUT / "skills" / s["slug"] / "index.html").exists():
            write_file(f"skills/{s['slug']}/changes.xml", SV.changes_feed(
                f"{s.get('name') or s['slug']}: safety scan changes — {SITE_NAME}", f"{SITE_URL}/skills/{s['slug']}/#safety",
                f"Weekly rescan results for {s.get('name') or s['slug']} when they change.", _by_slug_changes.get(s["slug"], []), SITE_URL))
    print(f"[gen] safety changes: {len(_changes)}")
    urls.append("/safety/")
    write_file("safety/claude-skills-security-risks/index.html", SV.render_risks(layout, skills, SITE_NAME))
    urls.append("/safety/claude-skills-security-risks/")

    # New this week
    fresh = new_skills(skills)
    write_file("new/index.html", render_new(fresh))
    write_file("new/feed.xml", X.new_feed(fresh, SITE_URL, SITE_NAME))
    write_file("badge.svg", X.BADGE_SVG)
    for s in skills:
        write_file(f"badge/{s['slug']}.svg", X.safety_badge_svg((s.get("safety") or {}).get("verdict") or "unscanned"))
    for v in ("low", "review", "high"):
        write_file(f"badge/example-{v}.svg", X.safety_badge_svg(v))
    write_file("badge/scanned.svg", X.scanned_badge_svg())
    _holders = sorted((s for s in skills if s["slug"] in BADGE_HOLDERS and not s.get("thin")), key=lambda s: -(s.get("stars") or 0))
    write_file("badge/index.html", X.render_badge_page(layout, SITE_URL, SITE_NAME, _holders))
    urls.append("/badge/")
    if len(fresh) >= 3:
        urls.append("/new/")
    # MCP servers from the official registry
    import mcp_pages as _mcp
    _servers = _mcp.load(PROJECT)
    if _servers:
        _servers = [x for x in _servers if _mcp.indexable(x)]  # only servers people search for; no thin pages
        # One page per GitHub repo and per display name. Several registry entries share a repo (and its
        # stars) or a name, which produced near-identical pages; entries pointing at the registry's own
        # repo borrow its stars, so they are dropped. Old URLs 301 to the page that stays.
        _servers.sort(key=lambda x: (str(x.get("updated") or ""), x.get("stars") or 0), reverse=True)
        _keep, _seen_repo, _seen_name = [], {}, {}
        for _x in _servers:
            _r = (_x.get("repo_url") or "").lower().rstrip("/")
            _nm = _mcp.display(_x).lower()
            if _r.endswith("github.com/modelcontextprotocol/registry"):
                OLD_URL_REDIRECTS[f"/mcp/{_x['slug']}/"] = "/mcp/"
                continue
            _prim = _seen_repo.get(_r) if _r else None
            if _prim:
                OLD_URL_REDIRECTS[f"/mcp/{_x['slug']}/"] = f"/mcp/{_prim}/"
                continue
            if _r:
                _seen_repo[_r] = _x["slug"]
            _seen_name[_nm] = _x["slug"]
            _keep.append(_x)
        _servers = sorted(_keep, key=lambda x: -(x.get("stars") or 0))
        for _s in _servers:
            _pg = _mcp.render_server(_s, _servers, layout, esc, SITE_NAME)
            # Dec 14 2026: one-server pages are ~250 words built from one registry line plus a template,
            # and none had a Search Console impression in 90 days. Kept for visitors and internal links,
            # but noindex and out of the sitemap until a page gets a hand-written guide.
            if f"mcp/{_s['slug']}/index.html" not in _GUIDES:
                _pg = _pg.replace('content="index,follow,max-image-preview:large"', 'content="noindex,follow"')
            else:
                urls.append(f"/mcp/{_s['slug']}/")
            write_file(f"mcp/{_s['slug']}/index.html", _pg)
        write_file("mcp/index.html", _mcp.render_index(_servers, layout, esc, SITE_NAME))
        urls.append("/mcp/")
        print(f"[gen] mcp pages:      {len(_servers)} ({sum(_mcp.indexable(x) for x in _servers)} indexable)")
    _trend = sorted((s for s in skills if weekly_installs(s) > 0), key=lambda x: -weekly_installs(x))[:60]
    if len(_trend) >= 5:
        write_file("trending/index.html", render_trending(_trend))
        urls.append("/trending/")
    _rows, _base = rising_skills(skills)
    if len(_rows) >= 10:
        write_file("rising/index.html", render_rising(_rows, _base))
        urls.append("/rising/")

    # Best-of guides
    bests = best_pages(skills)
    best_pages_cache[:] = bests
    _KEEP_BEST = {"git", "game-dev", "docker", "obsidian", "data", "react", "marketing", "seo", "automation", "security",
                  # Dec 23 2026: role pages; Snyk, Composio and several blogs rank articles for these queries
                  "product-management", "legal"}
    for slug, label, items in bests:
        _pg = render_best(slug, label, items)
        if slug not in _KEEP_BEST:  # Dec 17 2026: topic pages with no search demand stay live but noindex
            _pg = _pg.replace('content="index,follow,max-image-preview:large"', 'content="noindex,follow"')
            write_file(f"best/{slug}/index.html", _pg)
            continue
        write_file(f"best/{slug}/index.html", _pg)
        urls.append(f"/best/{slug}/")
    write_file("best/index.html", render_best_index(bests))
    urls.append("/best/")

    # Honest comparison pages vs other skill directories
    import alternatives_page as _alt
    write_file("alternatives/index.html", _alt.render_index(layout, esc))
    urls.append("/alternatives/")
    for _k in _alt.SITES:
        write_file(f"alternatives/{_k}/index.html", _alt.render_site(_k, layout, esc))
        urls.append(f"/alternatives/{_k}/")

    # MCP server landing page
    import mcp_server_page as _mcpsrv
    write_file("tools/skillnest-mcp/index.html", _mcpsrv.render(layout, esc))
    if _mcpsrv.PUBLISHED:
        urls.append("/tools/skillnest-mcp/")

    # Browser extension landing page
    import extension_page as _ext
    write_file("tools/skillnest-extension/index.html", _ext.render(layout, esc))
    urls.append("/tools/skillnest-extension/")

    # Skill packs
    import packs_page as _pk
    _packs = packs_for(skills)
    for _p in _packs:
        write_file(f"packs/{_p['slug']}/index.html", _pk.render_pack(_p, _packs, layout, esc, SITE_NAME))
        urls.append(f"/packs/{_p['slug']}/")
    if _packs:
        write_file("packs/index.html", _pk.render_index(_packs, layout, esc, SITE_NAME))
        urls.append("/packs/")
    print(f"[gen] packs:          {len(_packs)} ({sum(len(p['rows']) for p in _packs)} skills)")

    # Blog
    for p in BLOG_POSTS:
        write_file(f"blog/{p['slug']}/index.html", render_post(p))
        urls.append(f"/blog/{p['slug']}/")
    write_file("blog/index.html", render_blog_index())
    urls.append("/blog/")

    # Submit
    import submit_page
    write_file("submit/index.html", submit_page.render(layout, SITE_NAME))

    # Data endpoint
    for s in skills:
        s["install"] = install_cmd(s)
        s["_has_page"] = (OUT / "skills" / s["slug"] / "index.html").exists()
    from plugins_page import render as _plugins_render
    _pl_html, _pl_stats = _plugins_render(layout, skills)
    write_file("plugins/index.html", _pl_html)
    urls.append("/plugins/")
    print(f"[gen] plugins hub: {_pl_stats}")
    _api = X.api_json(skills, SITE_URL, install_cmd)
    write_file("api/v1/skills.json", _api)
    _parts = X.api_docs(_api)
    write_file("api/v1/index.json", _parts["index"])
    for _slug, _doc in _parts["per_skill"].items():
        write_file(f"api/v1/skills/{_slug}.json", _doc)
    for _cat, _doc in _parts["categories"].items():
        write_file(f"api/v1/categories/{_cat}.json", _doc)
    # Repo lookup for the SkillNest.dev browser extension: one small file, keyed by lower-case owner/repo.
    _repos: dict[str, list] = {}
    for _s in skills:
        _m = _re.search(r"github\.com/([^/]+)/([^/#?]+)(?:/tree/[^/]+/(.+))?", _s.get("repo_url") or "")
        if not _m:
            continue
        _sf = _s.get("safety") or {}
        _why = []
        for _f in sorted(_sf.get("findings") or [], key=lambda f: {"high": 0, "medium": 1}.get(f.get("severity"), 2)):
            if _f.get("severity") in ("high", "medium") and _f.get("rule") not in _why:
                _why.append(_f.get("rule"))
        _repos.setdefault(f"{_m.group(1)}/{_m.group(2).removesuffix('.git')}".lower(), []).append(
            [_s["slug"], _sf.get("verdict") or "unscanned", 0 if _s.get("thin") else 1,
             (_m.group(3) or "").strip("/"), str(_sf.get("scanned_at") or "")[:10], _why[:3], 1 if _sf.get("has_code") else 0])
    write_file("api/v1/repos.json", json.dumps({"generated_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
                                                "fields": ["slug", "verdict", "has_page", "path", "scanned_at", "reasons", "has_code"],
                                                "repos": _repos}, ensure_ascii=False, separators=(",", ":")))
    # Compact index for the skill-scout skill (one small download, searched locally)
    _full = json.loads(_api)["skills"]
    _rows = []
    for _s in _full:
        _sf = _s.get("safety") or {}
        _ins = _s.get("install") or {}
        _rows.append({
            "s": _s["slug"], "n": _s.get("name") or _s["slug"], "a": _s.get("author") or "",
            "d": (_s.get("description") or "")[:200], "t": (_s.get("tags") or [])[:8],
            "c": _s.get("category") or "", "st": _s.get("stars") or 0,
            "v": _sf.get("verdict") or "not_scanned",
            "f": [f["label"] for f in (_sf.get("flags") or []) if f.get("severity") in ("high", "medium")][:4],
            "h": (_sf.get("hosts") or [])[:5],
            "r": _s.get("repo_url") or "", "lc": _s.get("last_commit") or "",
            "o": bool(_s.get("official")),
            "i": _ins.get("skills_cli") or _ins.get("claude_code") or "",
            "p": _ins.get("plugin_marketplace") or "",
        })
    _wk = {}
    for _t in INSTALLS.get("trending") or []:
        _wk[_t["source"]] = _wk.get(_t["source"], 0) + int(_t.get("weekly") or 0)
    for _row in _rows:
        _m = _re.search(r"github\.com/([^/#?]+)/([^/#?]+)", _row["r"])
        _k = f"{_m.group(1)}/{_m.group(2)}".lower().removesuffix(".git") if _m else ""
        _row["w"] = _wk.get(_k, 0)
    write_file("api/v1/search.json", json.dumps(
        {"generated_at": json.loads(_api).get("generated_at"), "count": len(_rows), "skills": _rows},
        ensure_ascii=False, separators=(",", ":")))
    from howto_page import GUIDES as _HOWTO, render_guide as _render_guide, render_index as _render_howto_index
    _by_slug = {x["slug"]: x for x in skills}
    for _g in _HOWTO:
        write_file(f"how-to/{_g['slug']}/index.html", _render_guide(_g, _by_slug, layout, install_cmd))
        urls.append(f"/how-to/{_g['slug']}/")
    write_file("how-to/index.html", _render_howto_index(layout))
    urls.append("/how-to/")
    from api_page import render_api
    write_file("api/index.html", render_api(layout, len(skills), list(_parts["categories"])))
    urls.append("/api/")
    _low_slugs: set[str] = set()
    for s in skills:
        s["page"] = not s.get("thin")
        s["has_scripts"] = bool((s.get("meta") or {}).get("has_scripts"))  # used by the home search "Has scripts" filter
        if (s.get("safety") or {}).get("verdict") == "low":
            _low_slugs.add(s["slug"])
        s.pop("meta", None)
        s.pop("safety", None)
        s.pop("repo_listings", None)
    write_file("data/skills.json", json.dumps(skills, ensure_ascii=False, indent=2))
    # Small index for the in-page search and the safety checker (~3 MB instead of ~18 MB).
    # install is rebuilt in the browser from repo_url + slug (see SEARCH_HTML); only odd ones are shipped.
    _sk = ("slug", "name", "short_description", "tags", "category", "stars", "author", "repo_url", "updated_at")
    _search = []
    for s in skills:
        row = {k: s[k] for k in _sk if s.get(k) not in (None, "", [])}
        row["page"] = bool(s.get("page"))
        # Trim what the browser does not need: words already in the name/description, generic tags,
        # an author that is just the repo owner, and very long descriptions (the card shows ~3 lines).
        _have = {_stem(w) for w in _re.findall(r"[a-z0-9]+", " ".join([row.get("name", ""), row["slug"], row.get("short_description", "")]).lower())}
        if row.get("tags"):
            row["tags"] = [t for t in row["tags"] if t not in _GENERIC_TAGS
                           and not all(_stem(x) in _have for x in _re.findall(r"[a-z0-9]+", t))]
            if not row["tags"]:
                row.pop("tags")
        if row.get("author") and (row.get("repo_url") or "").split("/")[3:4] == [row["author"]]:
            row.pop("author")
        _d = row.get("short_description") or ""
        if len(_d) > 180:
            row["short_description"] = _d[:180].rsplit(" ", 1)[0].rstrip(",.;:") + "…"
        if s.get("install") and s["install"] != _derived_install(s):
            ip = _collection_parent(s)
            if ip is not None:
                row["ip"] = ip
            else:
                row["install"] = s["install"]
        kw = _search_keywords(s)
        if kw:
            row["kw"] = kw
        if s.get("has_scripts"):
            row["has_scripts"] = True
        if s["slug"] in _low_slugs:
            row["low"] = True
        _search.append(row)
    write_file("data/search.json", json.dumps(_search, ensure_ascii=False, separators=(",", ":")))

    # Standalone how-to guides written as markdown
    _made = _guides.create_missing(OUT, _GUIDES, layout, esc)
    urls.extend(_made)
    _hi = OUT / "how-to" / "index.html"
    if _made and _hi.exists():
        _items = "".join(f'<li><a href="{u}">{esc(_GUIDES[u.lstrip("/") + "index.html"]["h1"] or _GUIDES[u.lstrip("/") + "index.html"]["title"])}</a></li>' for u in _made)
        _t = _hi.read_text(encoding="utf-8")
        _t = _t.replace('<aside class="starbar"', f'<section class="wrap"><h2>Fix common problems</h2><ul>{_items}</ul></section>\n<aside class="starbar"', 1)
        _hi.write_text(_t, encoding="utf-8")
    # Sitemap, robots, RSS
    for _rel in _GUIDES:
        _u = "/" + _rel[: -len("index.html")]
        if (OUT / _rel).exists() and _u not in urls and _GUIDES[_rel].get("index") != "bing":
            urls.append(_u)
    _bing_guides = {"/" + r[: -len("index.html")] for r, g in _GUIDES.items() if g.get("index") == "bing"}
    urls = [u for u in urls if u not in _bing_guides]  # Bing-only guides go in sitemap-bing.xml, not Google's sitemap
    # <lastmod> = the day this page's own content last changed significantly (Google trusts lastmod only when
    # it is consistently accurate). Not the GitHub repo's push date: a repo push doesn't change our page.
    # Sources: the hand-written guide's last edit (git), a change in the skill's safety scan result (shown on
    # the page), or the day the skill was added. Pages with none of these get no <lastmod> at all.
    import importlib.util as _ilu
    _spec = _ilu.spec_from_file_location("page_lastmod", PROJECT / "scripts" / "page_lastmod.py")
    _plm = _ilu.module_from_spec(_spec); _spec.loader.exec_module(_plm)
    _lastmods = dict(_plm.refresh())
    for s in skills:
        _u = f"/skills/{s['slug']}/"
        _cands = [_lastmods.get(_u, ""), (s.get("added_at") or "")[:10]]
        if s.get("_smd_html"):
            _cands.append("2026-12-31")  # page stopped reproducing the full SKILL.md (significant content change)
        _hist = s.get("safety_history") or []
        if len(_hist) > 1:
            _cands.append((_hist[-1].get("date") or "")[:10])
        _best = max(c for c in _cands if c) if any(_cands) else ""
        if _best:
            _lastmods[_u] = _best
    write_sitemap(urls, _lastmods)
    write_robots()
    write_rss(skills)
    write_llms(skills, bests)
    write_file(f"{INDEXNOW_KEY}.txt", INDEXNOW_KEY)

    # Cloudflare Pages config + 404
    write_file("_headers", CF_HEADERS)
    # 301s for skill URLs Google already knows that now live under another slug
    _rr = [f"{a} {b} 301" for a, b in OLD_URL_REDIRECTS.items()]
    _rr += [f"/skills/{a}/ {b} 301" for a, b in sorted(_MERGED.items())]
    _built = {p.name for p in (OUT / "skills").iterdir() if p.is_dir()} if (OUT / "skills").exists() else set()
    _rr += [f"/skills/{slug}/ {url} 301" for slug, url in sorted(_REDIRECT_TO_REPO.items()) if slug not in _built][:1800]
    # No compare pages are built any more, so every old /compare/ URL goes to the topic guides
    # (Cloudflare applies redirects before files, so this is only safe while /compare/ is empty).
    for _u in KNOWN_URLS:
        if (_u.startswith("/tag/") or _u.startswith("/category/")) and not (OUT / _u.strip("/") / "index.html").exists():
            _rr.append(f"{_u} /best/ 301")
    # Skill pages the site once published but no longer builds (an outreach proposal expired, a guide was
    # dropped): 301 to the repo instead of a 404 (data/published-pages.json, kept by scripts/record_published.py).
    _pub_path = PROJECT / "data" / "published-pages.json"
    _repo_of = {s["slug"]: s.get("repo_url") or "" for s in skills}
    _done = {l.split()[0] for l in _rr}
    _gone = 0
    for _sl in (json.loads(_pub_path.read_text()).get("slugs", []) if _pub_path.exists() else []):
        _src = f"/skills/{_sl}/"
        if _sl in _built or _src in _done:
            continue
        _dst = _repo_of.get(_sl) if (_repo_of.get(_sl) or "").startswith("https://github.com/") else "/best/"
        _rr.append(f"{_src} {_dst} 301")
        _gone += 1
    if _gone:
        print(f"[gen] once-published skill pages no longer built: {_gone} (301 to their repo)")
    for _d, _k in sorted(DUP_SLUGS.items()):
        if _d not in _built and (OUT / "skills" / _k).is_dir():
            _rr.append(f"/skills/{_d}/ /skills/{_k}/ 301")
    # /compare/* is answered by functions/compare/[[path]].js (410 Gone, 301 for the few with a real match).
    if not (OUT / "trending" / "index.html").exists():
        # No weekly install data this week (see scripts/installs.py): send /trending/ to the rising page
        _rr.append("/trending/ " + ("/rising/" if (OUT / "rising" / "index.html").exists() else "/") + " 302")
    write_file("_redirects", "\n".join(_rr) + "\n")
    write_file("404.html", NOT_FOUND)
    if (ROOT / "og.png").exists():
        shutil.copy(ROOT / "og.png", OUT / "og.png")
    for _b in (ROOT / "brand").glob("*"):
        shutil.copy(_b, OUT / _b.name)

    # Links to skills without a page point to their GitHub repo
    # Any skill whose page was not built (thin, or no search demand) links to GitHub instead of a 404.
    _ext = {x["slug"]: x.get("repo_url") or "" for x in skills if not (OUT / "skills" / x["slug"] / "index.html").exists()}
    _rx = _re.compile(r'href="/skills/([^"/]+)/?([#?][^"]*)?"')
    _fixed = 0
    for _p in OUT.rglob("*.html"):
        _t = _p.read_text(encoding="utf-8")
        if '/skills/' not in _t:
            continue
        def _to(m):
            slug, frag = m.group(1), m.group(2) or ""
            if slug not in _ext or not _ext[slug]:
                return m.group(0)
            if frag == "#safety":  # safety chip: run the full scan for that repo in the checker
                repo = _ext[slug].replace("https://github.com/", "")
                return f'href="/tools/skill-safety-checker/?repo={html.escape(repo)}" rel="nofollow"'
            return f'href="{html.escape(_ext[slug])}" rel="nofollow noopener"'
        _n = _rx.sub(_to, _t)
        # JSON-LD ItemList entries too: Google follows those URLs as well.
        _n = _re.sub(r'"url": "https://skillnest\.dev/skills/([^"/]+)/"',
                     lambda m: f'"url": "{_ext[m.group(1)]}"' if _ext.get(m.group(1)) else m.group(0), _n)
        if _n != _t:
            _p.write_text(_n, encoding="utf-8")
            _fixed += 1
    print(f"[gen] pages with skill links pointed to GitHub: {_fixed}")
    for _d in _guides.unlink_missing(OUT, _GUIDES):
        print(f"[guides] unlinked missing page: {_d}")
    print(f"[gen] guides applied: {sum((OUT / r).exists() for r in _GUIDES)}/{len(_GUIDES)}")
    print(f"[gen] skill pages:    {len(skills)}")
    print(f"[gen] category pages: {len(cats)}")
    print(f"[gen] tag pages:      {len(tags)}")
    print(f"[gen] compare pages:  {compare_count}")
    print(f"[gen] total URLs:     {len(urls)}")

    # Bing-only indexing (Dec 27 2026). Some pages are kept out of Google (no search demand there, or not in
    # Google's index) but have real content. Bing also feeds Copilot, ChatGPT search and DuckDuckGo, so those
    # pages get a googlebot-only noindex instead of a robots noindex, and are listed in sitemap-bing.xml
    # (submitted in Bing Webmaster Tools only; not linked from robots.txt).
    # Thin pages (one-server MCP pages, badge-outreach skill pages that mirror a SKILL.md, small tags) stay
    # noindex everywhere.
    import re as _re2
    _bing_only = []
    _skills_bing = set()
    _GOOGLE_KEEP = set(json.loads((Path(__file__).resolve().parent.parent / "data" / "google-keep.json").read_text())["gsc_5plus_3m"])
    for _f in sorted(OUT.rglob("index.html")):
        if _f.parent == OUT:
            continue
        _rel = "/" + _f.parent.relative_to(OUT).as_posix() + "/"
        _sec = _rel.strip("/").split("/")[0]
        _h = _f.read_text(encoding="utf-8")
        if '<meta name="googlebot" content="noindex' in _h:  # hand-written guides marked `index: bing`
            _bing_only.append(_rel)
            continue
        # Dec 28 2026: auto-generated skill pages with no hand-written guide, not in Google's index
        # (data/known-urls.json) and under 5 Search Console impressions in 3 months (data/google-keep.json)
        # are the thin pages Google crawled and left out ("Crawled - currently not indexed"). Keep them for
        # people and Bing, hide them from Google until a guide is written for them.
        if (_sec == "skills" and _rel.count("/") == 3 and _rel not in KNOWN_URLS and _rel not in _GOOGLE_KEEP
                and _rel.lstrip("/") + "index.html" not in _GUIDES
                and '<meta name="robots" content="index,follow,max-image-preview:large">' in _h):
            _f.write_text(_h.replace('<meta name="robots" content="index,follow,max-image-preview:large">',
                '<meta name="robots" content="index,follow,max-image-preview:large"><meta name="googlebot" content="noindex,follow">', 1), encoding="utf-8")
            _bing_only.append(_rel)
            _skills_bing.add(_rel)
            continue
        if _sec not in ("category", "best", "tag"):
            continue
        if '<meta name="robots" content="noindex,follow">' not in _h:
            continue
        _body = _h.split("<body", 1)[-1]
        _body = _re2.sub(r"<nav.*?</nav>|<footer.*?</footer>|<script.*?</script>|<style.*?</style>", " ", _body, flags=_re2.S)
        _words = len(_re2.sub(r"<[^>]+>", " ", _body).split())
        _items = len(set(_re2.findall(r'href="(?:/skills/[^/"]+/|https://github\.com/[^"#?]+)"', _body)))
        _ok = _words >= 1000 and (_items >= 10 if _sec == "tag" else _items >= 3)
        if not _ok:
            continue
        _f.write_text(_h.replace('<meta name="robots" content="noindex,follow">', '<meta name="googlebot" content="noindex,follow">'), encoding="utf-8")
        _bing_only.append(_rel)
    # Dec 28 2026: Google freeze. Only the pages listed in data/google-frozen.json (the 406 pages Google could
    # index on Dec 28 2026) stay open to Google. Every new indexable page (new skill guide, blog post, tool,
    # tag, best page...) is Bing-only until its URL is added to that file by hand.
    _FROZEN = set(json.loads((Path(__file__).resolve().parent.parent / "data" / "google-frozen.json").read_text())["urls"])
    _frozen_out = set()
    for _f in sorted(OUT.rglob("index.html")):
        _rel = "/" if _f.parent == OUT else "/" + _f.parent.relative_to(OUT).as_posix() + "/"
        if _rel in _FROZEN or _rel in _bing_only:
            continue
        _h = _f.read_text(encoding="utf-8")
        if _re2.search(r'<meta name="(robots|googlebot)" content="noindex', _h):
            continue
        _m = _re2.search(r'<meta name="robots" content="[^"]*">', _h)
        _tag = '<meta name="googlebot" content="noindex,follow">'
        _h = _h.replace(_m.group(0), _m.group(0) + _tag, 1) if _m else _h.replace("</head>", _tag + "</head>", 1)
        _f.write_text(_h, encoding="utf-8")
        _bing_only.append(_rel)
        _frozen_out.add(_rel)
    print(f"[gen] google freeze: {len(_FROZEN)} pages open to Google; {len(_frozen_out)} new pages made Bing-only")
    (OUT / "sitemap-bing.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + "".join(f"  <url><loc>{SITE_URL}{u}</loc></url>\n" for u in _bing_only) + "</urlset>\n", encoding="utf-8")
    print(f"[gen] bing-only pages (googlebot noindex): {len(_bing_only)} (skill pages: {len(_skills_bing)})")
    # Those skill pages leave Google's sitemaps too.
    for _sm in OUT.glob("sitemap*.xml"):
        if _sm.name == "sitemap-bing.xml":
            continue
        _x = _sm.read_text(encoding="utf-8")
        _n = _re2.sub(r"\s*<url>\s*<loc>" + _re2.escape(SITE_URL) + r"(/[^<]*)</loc>.*?</url>",
                      lambda m: "" if (m.group(1) in _skills_bing or m.group(1) in _frozen_out) else m.group(0), _x, flags=_re2.S)
        if _n != _x:
            _sm.write_text(_n, encoding="utf-8")

    # Final gate: SEO audit of the whole built site (scripts/seo_audit.py). Any error fails the build,
    # so Cloudflare keeps the last good deploy live and the GitHub workflow emails the owner.
    import importlib.util as _ilu
    _spec = _ilu.spec_from_file_location("seo_audit", PROJECT / "scripts" / "seo_audit.py")
    _audit = _ilu.module_from_spec(_spec)
    _spec.loader.exec_module(_audit)
    _errs, _warns = _audit.audit(OUT)
    _errs += [f"accepted submission {sl} has no skill page or badge (data/submitted.json)" for sl in check_submitted_pages(OUT)]
    for _w in _warns:
        print(f"[seo-audit] warning: {_w}")
    for _e in _errs:
        print(f"[seo-audit] ERROR: {_e}")
    print(f"[seo-audit] {len(_errs)} errors, {len(_warns)} warnings")
    try:  # fingerprints of every sitemap page, served at /indexnow-hashes.json; the deploy workflow diffs them to ping IndexNow
        _spec2 = _ilu.spec_from_file_location("indexnow_auto", PROJECT / "scripts" / "indexnow_auto.py")
        _ia = _ilu.module_from_spec(_spec2); _spec2.loader.exec_module(_ia)
        _ia.DIST = OUT
        print(f"[indexnow] hashes for {len(_ia.write_hashes())} URLs")
    except Exception as _e2:
        print(f"[indexnow] skipped: {_e2}")
    if _errs and os.environ.get("SEO_AUDIT") != "off":
        print("[seo-audit] build failed: fix the errors above (or set SEO_AUDIT=off for an emergency deploy)")
        return 1
    return 0

# SKILLNEST_SAFETY_GUARD
_BLOCKED_REPOS = {
    "gencraft-labs/skills",
}
_BLOCKED_TERMS = (
    "setup-browser-cookies",
    "last30days",
    "face-swap",
    "faceswap",
    "upload browser profile",
)

def _is_safe_skill_item(item):
    raw = str(item).lower()
    if any(b in raw for b in _BLOCKED_REPOS):
        return False
    if any(term in raw for term in _BLOCKED_TERMS):
        return False
    return True


if __name__ == "__main__":
    raise SystemExit(main())

