"""Skills inside a collection: a section on the collection page and one page per substantial sub-skill.

Data comes from data/subskills.json (scripts/subskills.py). Every fact shown is read from the
sub-skill's own SKILL.md or from the scan of its own folder; repo-wide findings (plugin hooks,
MCP config) are shown once and labelled as coming from the plugin, not from the skill.
"""
from __future__ import annotations

import html
import json
import re
from pathlib import Path
from urllib.parse import quote

from safety_page import VERDICTS, others_html

ROOT = Path(__file__).resolve().parent.parent
PAGES_PER_COLLECTION = 12   # own pages only for the most substantial sub-skills
MIN_WORDS = 300             # SKILL.md body length for a sub-skill to get its own page
MAX_COLLECTIONS = 10

_e = lambda s: html.escape(str(s or ""), quote=True)  # noqa: E731

CSS = ("<style>.subs{list-style:none;margin:10px 0 0;padding:0}.subs li{border-top:1px solid var(--line,rgba(127,127,127,.25));"
       "padding:12px 0}.subs h3{font-size:16px;margin:0 0 4px}.subs p{margin:4px 0;font-size:14px}"
       ".subs code{font-size:13px}.subs .sv{font-size:12px;padding:2px 8px;margin-left:6px;vertical-align:1px}"
       ".subs .fl{font-size:13px;color:var(--muted)}</style>")


def load() -> dict:
    p = ROOT / "data" / "subskills.json"
    if not p.exists():
        return {}
    cols = json.loads(p.read_text(encoding="utf-8")).get("collections") or {}
    return dict(list(cols.items())[:MAX_COLLECTIONS])


def page_ids(col: dict) -> set[str]:
    """Sub-skills that get their own page: the longest SKILL.md bodies, at least MIN_WORDS."""
    big = sorted((x for x in col.get("skills") or [] if x.get("words", 0) >= MIN_WORDS), key=lambda x: -x["words"])
    return {x["id"] for x in big[:PAGES_PER_COLLECTION]}


def _is_repo_wide(f: dict, path: str) -> bool:
    return not f.get("file") or not f["file"].startswith(path + "/")


def _chip(v: str) -> str:
    label, bg, fg, _ = VERDICTS.get(v or "unscanned", VERDICTS["unscanned"])
    return f'<span class="sv" style="background:{bg};color:{fg}"><i></i>{_e(label)}</span>'


def _finding_li(f: dict, repo: str, commit: str) -> str:
    where = ""
    if f.get("file"):
        href = f"https://github.com/{repo}/blob/{commit or 'HEAD'}/{quote(f['file'])}" + (f"#L{f['line']}" if f.get("line") else "")
        where = f' — <a href="{_e(href)}" rel="nofollow noopener">{_e(f["file"])}{":" + str(f["line"]) if f.get("line") else ""}</a>'
    return f'<li><span class="sev {_e(f.get("severity"))}">{_e(f.get("severity"))}</span>{_e(f.get("label"))}{where}</li>'


def _cli(repo: str, sid: str) -> str:
    return f"npx skills add {repo} --skill {sid}"


def _repo_wide(col: dict) -> list[dict]:
    seen, out = set(), []
    for f in (col.get("plugin") or {}).get("findings") or []:
        if f.get("label") not in seen:
            seen.add(f["label"])
            out.append(f)
    for x in col.get("skills") or []:
        for f in (x.get("scan") or {}).get("findings") or []:
            if _is_repo_wide(f, x["path"]) and f.get("label") not in seen:
                seen.add(f["label"])
                out.append(f)
    return out


def section(s: dict, col: dict | None) -> str:
    """'Skills in this collection' block for the collection page, one anchor per sub-skill."""
    if not col:
        return ""
    repo, commit = col["repo"], col.get("commit") or "HEAD"
    pages = page_ids(col)
    items = []
    for x in col.get("skills") or []:
        sc = x.get("scan") or {}
        own = [f for f in sc.get("findings") or [] if not _is_repo_wide(f, x["path"])]
        flags = ", ".join(sorted({f["label"] for f in own if f.get("severity") in ("high", "medium")}))
        name = _e(x["id"])
        title = (f'<a href="/skills/{_e(s["slug"])}/{_e(x["id"])}/">{name}</a>' if x["id"] in pages else name)
        desc = x.get("description") or ""
        items.append(
            f'<li id="skill-{_e(x["id"])}"><h3>{title}{_chip(sc.get("verdict"))}</h3>'
            + (f'<p>{_e(desc[:300])}{"…" if len(desc) > 300 else ""}</p>' if desc else "")
            + f'<p class="fl"><code>{_e(_cli(repo, x["id"]))}</code> · {int(sc.get("files_scanned") or 0)} files in '
            f'<a href="https://github.com/{_e(repo)}/tree/{_e(commit)}/{_e(x["path"])}" rel="nofollow noopener">{_e(x["path"])}</a>'
            + (f' · flagged in its own files: {_e(flags)}' if flags else "") + "</p></li>")
    wide = _repo_wide(col)
    wide_html = ""
    if wide:
        wide_html = ("<p style=\"font-size:14px\">Installing the whole plugin also brings in repository-level files that apply to every skill in it:</p><ul>"
                     + "".join(_finding_li(f, repo, commit) for f in wide) + "</ul>"
                     "<p class=\"fl\" style=\"font-size:13px\">Installing one skill with <code>npx skills add … --skill</code> copies only that skill's folder.</p>")
    total = int(col.get("total") or len(items))
    shown = f"{len(items)} of {total}" if total > len(items) else str(total)
    partial = (" The repository is too large to read in full, so the list may be incomplete." if col.get("truncated") else "")
    return (CSS + f'<div class="section-h" id="skills-inside">Skills in this collection ({shown})</div>'
            f'<p style="font-size:14px">Each skill below was read from its own <code>SKILL.md</code> and scanned on its own folder '
            f'at commit <code>{_e(str(commit)[:7])}</code>. The text under each name is its trigger description: Claude loads the skill '
            f'when your request matches it.{partial}</p>{wide_html}<ul class="subs">{"".join(items)}</ul>')


def render_page(s: dict, x: dict, col: dict, layout, mp_cmd: str) -> tuple[str, str]:
    """Own page for one sub-skill. Returns (url, html)."""
    repo, commit = col["repo"], col.get("commit") or "HEAD"
    sc = x.get("scan") or {}
    coll = s.get("name") or s["slug"]
    url = f"/skills/{s['slug']}/{x['id']}/"
    _, _, _, summary = VERDICTS.get(sc.get("verdict") or "unscanned", VERDICTS["unscanned"])
    own = [f for f in sc.get("findings") or [] if not _is_repo_wide(f, x["path"])]
    wide = _repo_wide(col)
    desc = x.get("description") or ""
    outline = "".join(f"<li>{_e(h)}</li>" for h in (x.get("outline") or [])[:12])
    siblings = [y for y in col.get("skills") or [] if y["id"] != x["id"]]
    sib_pages = page_ids(col)
    sib_html = ", ".join(
        (f'<a href="/skills/{_e(s["slug"])}/{_e(y["id"])}/">{_e(y["id"])}</a>' if y["id"] in sib_pages
         else f'<a href="/skills/{_e(s["slug"])}/#skill-{_e(y["id"])}">{_e(y["id"])}</a>') for y in siblings[:30])
    tree = f"https://github.com/{repo}/tree/{commit}/{x['path']}"
    installs = f"<pre><code>{_e(_cli(repo, x['id']))}</code></pre>"
    if mp_cmd:
        installs += (f"<p>Or add the repository as a Claude Code plugin marketplace and install the {_e(coll)} plugin from it "
                     f"(see the <a href='/skills/{_e(s['slug'])}/#install'>collection page</a>; this also installs its hooks and other skills):</p><pre><code>{_e(mp_cmd)}</code></pre>")
    findings = "".join(_finding_li(f, repo, commit) for f in own)
    wide_html = "".join(_finding_li(f, repo, commit) for f in wide)
    body = f"""<div class="wrap">
<div class="detail" style="display:block;max-width:820px">
<div class="breadcrumb"><a href="/">Home</a> › <a href="/skills/{_e(s['slug'])}/">{_e(coll)}</a> › {_e(x['id'])}</div>
<h1>{_e(x['id'])} <span style="font-weight:400;opacity:.6">· skill in {_e(coll)}</span></h1>
<p class="short"><b>{_e(x['id'])}</b> is one of the {int(col.get('total') or len(siblings) + 1)} skills in <a href="/skills/{_e(s['slug'])}/">{_e(coll)}</a> (<a href="https://github.com/{_e(repo)}" rel="noopener">{_e(repo)}</a>). Its <code>SKILL.md</code> is {int(x.get('words') or 0):,} words long.</p>
<div class="section-h">When it triggers</div>
<p>Claude loads this skill when your request matches its description:</p>
<blockquote style="margin:8px 0;padding:8px 14px;border-left:3px solid var(--line,#444)">{_e(desc) or 'No description in the SKILL.md front matter.'}</blockquote>
<div class="section-h" id="install">Install only this skill</div>
{installs}
<p class="muted" style="font-size:14px"><a href="/blog/how-to-install-claude-skills/">All install methods</a> · <a href="/blog/claude-code-skill-not-triggering/">Skill not triggering?</a></p>
{'<div class="section-h">What the SKILL.md covers</div><ul>' + outline + '</ul>' if outline else ''}
<div class="section-h" id="safety">Safety scan of this skill's folder</div>
<div class="safety-box">
<div class="head">{_chip(sc.get('verdict'))}<span style="font-size:14px">{_e(summary)}</span></div>
<p style="font-size:14px">{int(sc.get('files_scanned') or 0)} files scanned in <a href="{_e(tree)}" rel="nofollow noopener">{_e(x['path'])}</a> at commit <code>{_e(str(commit)[:7])}</code>.{' Ships code that runs on your machine.' if sc.get('has_code') else ' Instructions only, no scripts in its folder.'}{(' Its code contacts: ' + ', '.join('<code>' + _e(h) + '</code>' for h in (sc.get('hosts') or [])[:8]) + '.') if sc.get('hosts') else ''}</p>
{'<ul>' + findings + '</ul>' if findings else '<p style="font-size:14px">No flagged lines in its own files.</p>'}
{'<p style="font-size:14px;margin-top:8px">From the plugin as a whole (applies when you install the full collection):</p><ul>' + wide_html + '</ul>' if wide_html else ''}
{others_html(f"{repo}/{x['id']}", sc)}
<p class="foot">Automated pattern scan, not a security audit: it can miss things and can flag legitimate code. <a href="/safety/">How the scan works</a> · <a href="/skills/{_e(s['slug'])}/#safety">Scan of the whole collection</a></p>
</div>
<div class="section-h">Other skills in {_e(coll)}</div>
<p style="font-size:14px">{sib_html}{' …' if len(siblings) > 30 else ''}</p>
</div>
</div>"""
    title = f"{x['id']} skill ({coll}): install & safety scan"
    if len(title) > 65:
        title = f"{x['id']} skill ({coll})"
    d = re.sub(r"\s+", " ", desc).strip()
    meta = f"{x['id']}, a skill in {coll}: when it triggers, the one-line install, and a safety scan of its own files."
    if d:
        meta = f"{x['id']} ({coll}): {d}"
        meta = meta[:150].rsplit(" ", 1)[0] + "…" if len(meta) > 155 else meta
    crumbs = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "Home", "item": "https://skillnest.dev/"},
        {"@type": "ListItem", "position": 2, "name": coll, "item": f"https://skillnest.dev/skills/{s['slug']}/"},
        {"@type": "ListItem", "position": 3, "name": x["id"], "item": f"https://skillnest.dev{url}"}]}
    head = f'<script type="application/ld+json">{json.dumps(crumbs, ensure_ascii=False)}</script>'
    return url, layout(title=title, description=meta, body=body, canonical=url, extra_head=head)
