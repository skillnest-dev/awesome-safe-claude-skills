"""/plugins/: Claude Code plugin marketplaces, one row per repo, with install commands and the SkillNest safety verdict."""
from __future__ import annotations

import html
import json
import re

from is_safe_pages import CSS

RANK = {"low": 0, "review": 1, "high": 2}
LABEL = {"low": "🟢 Low risk", "review": "🟡 Review first", "high": "🔴 High-risk patterns"}
ROWS = 300


def esc(x) -> str:
    return html.escape(str(x or ""), quote=True)


def _repo(s: dict) -> str:
    m = re.match(r"https://github\.com/([^/]+/[^/#?]+)", s.get("repo_url") or "")
    return m.group(1).removesuffix(".git") if m else ""


def collect(skills: list[dict]) -> list[dict]:
    by: dict[str, dict] = {}
    for s in skills:
        m = s.get("meta") or {}
        if not m.get("has_marketplace"):
            continue
        r = _repo(s)
        if not r:
            continue
        sf = s.get("safety") or {}
        v = sf.get("verdict") if sf.get("verdict") in RANK else None
        e = by.setdefault(r.lower(), {"repo": r, "stars": 0, "verdict": None, "page": None, "name": None,
                                      "skills": 0, "hooks": False, "mcp": False, "code": False, "desc": ""})
        e["stars"] = max(e["stars"], m.get("repo_stars") or s.get("stars") or 0)
        e["skills"] = max(e["skills"], m.get("skill_count") or 0)
        e["hooks"] |= bool(sf.get("hooks"))
        e["mcp"] |= bool(sf.get("mcp"))
        e["code"] |= bool(sf.get("has_code"))
        if v and (e["verdict"] is None or RANK[v] > RANK[e["verdict"]]):
            e["verdict"] = v
        if s.get("_has_page") and not e["page"]:
            e["page"] = f"/skills/{s['slug']}/"
            e["name"] = s.get("name")
            e["desc"] = s.get("short_description") or ""
        if not e["name"]:
            e["name"] = s.get("name")
            e["desc"] = s.get("short_description") or ""
    return sorted(by.values(), key=lambda e: -e["stars"])


def _stars(n: int) -> str:
    return f"{n / 1000:.1f}k" if n >= 1000 else str(n)


def render(layout, skills: list[dict]) -> tuple[str, dict]:
    rows = collect(skills)
    total = len(rows)
    counts = {k: sum(1 for e in rows if e["verdict"] == k) for k in RANK}
    hooks = sum(1 for e in rows if e["hooks"])
    shown = rows[:ROWS]
    trs = []
    for e in shown:
        v = e["verdict"]
        name = esc(e["name"] or e["repo"])
        link = (f'<a href="{e["page"]}">{name}</a>' if e["page"]
                else f'<a href="https://github.com/{esc(e["repo"])}" rel="noopener nofollow">{name}</a>')
        ships = [f'{e["skills"]} skill{"s" if e["skills"] != 1 else ""}'] if e["skills"] else []
        if e["hooks"]:
            ships.append("hooks")
        if e["mcp"]:
            ships.append("MCP")
        cmd = f"/plugin marketplace add {e['repo']}"
        verdict = (f'<a href="{e["page"]}#safety">{LABEL[v]}</a>' if (v and e["page"]) else
                   (LABEL[v] if v else f'<a href="/tools/skill-safety-checker/?repo={esc(e["repo"])}">Not scanned yet</a>'))
        trs.append(
            f'<tr data-v="{v or "none"}" data-h="{int(e["hooks"])}"><td class="pn">{link}<span class="rp">{esc(e["repo"])}</span>'
            f'<span class="ds">{esc(e["desc"][:140])}</span></td><td>{_stars(e["stars"])} ★</td><td>{verdict}</td>'
            f'<td>{esc(" · ".join(ships)) or "-"}</td>'
            f'<td><button type="button" class="cp" data-cmd="{esc(cmd)}">Copy</button><code>{esc(cmd)}</code></td></tr>')
    faq = [
        ("What is a Claude Code plugin marketplace?",
         "A GitHub repo with a .claude-plugin/marketplace.json file. You add it once with /plugin marketplace add owner/repo, then install the plugins it lists with /plugin install name@marketplace. A plugin can bundle skills, slash commands, subagents, hooks and MCP servers."),
        ("Are Claude Code plugins safe to install?",
         f"Not automatically. Plugins can ship hooks that run commands on your machine without asking, and MCP servers that talk to outside services. Of the {total:,} marketplaces we track, {hooks:,} ship hooks. Each row links to our scan of the repo's files, and the Low risk filter hides anything with patterns worth reading first."),
        ("How do I install a plugin from this list?",
         "In Claude Code, run the copied /plugin marketplace add command, then run /plugin and pick what to install, or /plugin install plugin-name@marketplace-name if you know the name. Restart Claude Code if a new skill does not show up."),
        ("How do I remove a plugin or marketplace?",
         "Run /plugin to open the plugin manager, where you can disable or uninstall plugins, or /plugin marketplace remove marketplace-name to drop the marketplace."),
        ("How often is this list updated?",
         "SkillNest.dev rescans skill repos every week and rescans recently updated ones every day. Verdicts can change when a repo changes; see recent safety changes."),
    ]
    faq_html = "".join(f"<details><summary>{esc(q)}</summary><p>{esc(a)}</p></details>" for q, a in faq)
    body = f"""{CSS}<style>
.isafe .ptools{{display:flex;gap:10px;flex-wrap:wrap;align-items:center;margin:14px 0}}
.isafe .ptools label{{font-size:14px;display:flex;gap:6px;align-items:center}}
.isafe .ptools input[type=search]{{flex:1;min-width:200px;padding:8px 10px;border-radius:8px;border:1px solid var(--border);background:var(--card);color:var(--fg)}}
.isafe table.pl{{width:100%;border-collapse:collapse;font-size:14px}}
.isafe table.pl th,.isafe table.pl td{{border-bottom:1px solid var(--border);padding:9px 6px;text-align:left;vertical-align:top}}
.isafe table.pl .rp{{display:block;color:var(--muted);font-size:12.5px}}.isafe table.pl .ds{{display:block;color:var(--muted);font-size:13px;margin-top:2px}}
.isafe table.pl code{{font-size:12px;word-break:break-all;display:block;margin-top:4px}}
.isafe table.pl .cp{{font-size:12px;padding:3px 9px;border-radius:6px;border:1px solid var(--border);background:transparent;color:inherit;cursor:pointer}}
.isafe .plwrap{{overflow-x:auto}}
@media(max-width:700px){{.isafe table.pl thead{{display:none}}.isafe table.pl tr{{display:block;border-bottom:1px solid var(--border);padding:8px 0}}
.isafe table.pl td{{display:block;border:0;padding:3px 0}}}}
</style>
<main class="isafe">
<p class="crumb"><a href="/">SkillNest.dev</a> › Plugin marketplaces</p>
<h1>Claude Code plugin marketplaces, safety-scanned</h1>
<p class="lede">{total:,} GitHub repos you can add with <code>/plugin marketplace add</code>, sorted by stars, each with its install command and our scan of what it ships: skills, hooks that run on their own, and MCP servers.</p>
<div class="verdict ok"><b class="v">{counts['low']:,} Low risk · {counts['review']:,} Review first · {counts['high']:,} High-risk patterns</b><p>{hooks:,} of these marketplaces ship hooks, which run commands automatically once the plugin is installed. Read the scan before you add one.</p></div>
<div class="ptools"><input type="search" id="pq" placeholder="Filter by name or repo" aria-label="Filter plugins">
<label><input type="checkbox" id="plow"> Low risk only</label><label><input type="checkbox" id="pnh"> No hooks</label></div>
<p class="src" id="pcount">Showing the top {len(shown)} by stars.</p>
<div class="plwrap"><table class="pl"><thead><tr><th>Marketplace</th><th>Stars</th><th>Safety scan</th><th>Ships</th><th>Add it</th></tr></thead>
<tbody id="pbody">{''.join(trs)}</tbody></table></div>
<h2>How to add a plugin marketplace</h2>
<ol><li>Copy the command from the table and paste it into Claude Code: <code>/plugin marketplace add owner/repo</code></li>
<li>Run <code>/plugin</code> and choose the plugins you want from that marketplace.</li>
<li>Restart Claude Code if the new skills or commands don't appear.</li></ol>
<p>Checking a whole team's repos? The free <a href="/tools/skill-scan-action/">Skill Scan GitHub Action</a> looks up every marketplace in your <code>.claude/settings.json</code> against this scan on each pull request.</p>
<h2>Questions</h2>
{faq_html}
<p class="src">Related: <a href="/safety/">how the safety scan works</a> · <a href="/safety/changes/">recent safety changes</a> · <a href="/blog/claude-code-skills-vs-mcp-servers/">skills vs MCP servers</a> · <a href="/blog/how-to-install-claude-skills/">every way to install a skill</a> · <a href="/teams/">Guard for Teams</a></p>
</main>
<script>
(function(){{var q=document.getElementById('pq'),lo=document.getElementById('plow'),nh=document.getElementById('pnh'),c=document.getElementById('pcount');
var rows=[].slice.call(document.querySelectorAll('#pbody tr'));
function f(){{var t=q.value.toLowerCase().trim(),n=0;rows.forEach(function(r){{var ok=(!t||r.textContent.toLowerCase().indexOf(t)>=0)&&(!lo.checked||r.dataset.v==='low')&&(!nh.checked||r.dataset.h==='0');r.style.display=ok?'':'none';if(ok)n++;}});
c.textContent='Showing '+n+' of the top {len(shown)} by stars.';}}
q.addEventListener('input',f);lo.addEventListener('change',f);nh.addEventListener('change',f);
document.getElementById('pbody').addEventListener('click',function(e){{var b=e.target.closest('.cp');if(!b)return;try{{navigator.clipboard.writeText(b.dataset.cmd);b.textContent='Copied ✓';}}catch(x){{}}}});}})();
</script>"""
    ld = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faq]}
    page = layout(title=f"Claude Code Plugin Marketplaces: {total:,} Safety-Scanned",
                  description=f"Every Claude Code plugin marketplace we track, with the /plugin marketplace add command, stars and a safety scan of hooks, MCP servers and scripts. Filter to Low risk.",
                  body=body, canonical="/plugins/",
                  extra_head=f'<script type="application/ld+json">{json.dumps(ld)}</script>')
    return page, {"total": total, **counts, "hooks": hooks}
