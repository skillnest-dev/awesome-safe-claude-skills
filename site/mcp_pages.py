"""MCP server pages (/mcp/ and /mcp/<slug>/) from data/mcp.json (official MCP Registry).

Only servers whose GitHub repo has MIN_STARS or more are indexable; the rest are noindex so the
section adds pages people search for without adding thin ones.
"""
from __future__ import annotations

import json
import re
from pathlib import Path

MIN_STARS = 200


def load(root: Path) -> list[dict]:
    p = root / "data" / "mcp.json"
    try:
        return json.loads(p.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return []


def display(s: dict) -> str:
    t = s.get("title") or ""
    if t and len(t) <= 60:
        return re.sub(r"\s*(mcp server|mcp)\s*$", "", t, flags=re.I).strip() or t
    last = s["name"].split("/")[-1]
    return re.sub(r"[-_]+", " ", re.sub(r"(?i)(^mcp[-_]|[-_]mcp$|[-_]?mcp[-_]server$|^mcp[-_]server[-_])", "", last)).strip().title() or last


def indexable(s: dict) -> bool:
    return (s.get("stars") or 0) >= MIN_STARS


def _code(esc, txt: str) -> str:
    return f"<pre><code>{esc(txt)}</code></pre>"


def render_server(s: dict, all_servers: list[dict], layout, esc, site_name: str) -> str:
    d = display(s)
    ins = s["install"]
    remote = ins["kind"] == "remote"
    runtime = {"npm": "Node.js (npx)", "pypi": "Python (uvx)", "oci": "Docker", "remote": "nothing local: it is a hosted server"}[ins["kind"]]
    facts = [f"{esc(d)} is listed in the official MCP Registry as <code>{esc(s['name'])}</code>"
             + (f" (version {esc(s['version'])}, updated {esc(s.get('updated') or '')})" if s.get("version") else "") + "."]
    facts.append("It is a hosted (remote) MCP server, so Claude Code connects to it over HTTPS." if remote
                 else f"It runs on your machine through {runtime}, started by Claude Code when a session opens.")
    if s.get("stars"):
        facts.append(f"Its GitHub repository has {s['stars']:,} stars.")
    req = [e for e in ins.get("env") or [] if e.get("required")]
    if req:
        facts.append(f"It needs {len(req)} setting{'s' if len(req) > 1 else ''} before it works: "
                     + ", ".join(f"<code>{esc(e['name'])}</code>" for e in req[:6]) + ".")

    env_rows = "".join(
        f"<tr><td><code>{esc(e['name'])}</code></td><td>{'Yes' if e['required'] else 'No'}</td>"
        f"<td>{'Yes' if e['secret'] else ''}</td><td>{esc(e.get('description') or '')}"
        + (f" Default: <code>{esc(str(e['default']))}</code>." if e.get('default') not in (None, '') else "") + "</td></tr>"
        for e in ins.get("env") or [])
    env_html = ("<h2>Settings (environment variables)</h2><table class=\"envt\"><thead><tr><th>Variable</th><th>Required</th>"
                f"<th>Secret</th><th>What it is</th></tr></thead><tbody>{env_rows}</tbody></table>") if env_rows else ""

    short = ins["command"].split(" -- ")[0].split()[-1] if not remote else ins["command"].split()[-2]
    cfg = json.dumps({"mcpServers": {short: ins["config"]}}, indent=2)
    scope = (f"<p>That adds it for you in the current project. Add <code>--scope user</code> to use it in every project, "
             f"or <code>--scope project</code> to write it to <code>.mcp.json</code> so your team gets it too. "
             f"Then start Claude Code and run <code>/mcp</code> to check that <strong>{esc(short)}</strong> shows as connected"
             + (" and to sign in if the server asks you to." if remote else ".") + "</p>")
    extra = "<p>The server also accepts command-line arguments; check its README for options.</p>" if ins.get("has_args") else ""

    safety = ["Only connect servers you trust: Claude Code can call every tool the server exposes, and anything the tools return enters the conversation."]
    if remote:
        safety.append("A remote server receives the data Claude sends to its tools. Check the provider's privacy terms before sending private code or data.")
    else:
        safety.append(f"<code>{esc(ins['command'].split(' -- ')[1].split()[0])}</code> downloads the package when it starts. "
                      + (f"To pin this version, use <code>{esc(ins['package'])}@{esc(s['version'])}</code>." if ins["kind"] == "npm" and s.get("version") else "Pin a version if you need repeatable setups."))
    if any(e.get("secret") for e in ins.get("env") or []):
        safety.append("It takes secret keys. Use <code>--scope user</code> or local scope for those, not a shared <code>.mcp.json</code> in your repo.")

    words = set(re.findall(r"[a-z]{4,}", (s.get("description") or "").lower())) - {"server", "servers", "with", "your", "from", "that", "this", "model", "context", "protocol"}
    rel = sorted((x for x in all_servers if x is not s and indexable(x)
                  and len(words & set(re.findall(r"[a-z]{4,}", (x.get("description") or "").lower()))) >= 2),
                 key=lambda x: -(x.get("stars") or 0))[:6]
    rel_html = ("<h2>Similar MCP servers</h2><ul>" + "".join(
        f'<li><a href="/mcp/{x["slug"]}/">{esc(display(x))}</a>: {esc((x.get("description") or "")[:110])}</li>' for x in rel)
        + "</ul>") if rel else ""

    links = []
    if s.get("repo_url"):
        links.append(f'<a href="{esc(s["repo_url"])}" rel="nofollow noopener">Source code on GitHub</a>')
    if s.get("website"):
        links.append(f'<a href="{esc(s["website"])}" rel="nofollow noopener">Website</a>')

    faq = [
        (f"How do I add {d} to Claude Code?", f"Run {ins['command']} in your terminal, then start Claude Code and run /mcp to check it is connected."),
        (f"Is {d} a local or remote MCP server?", "Remote: it is hosted and Claude Code connects over HTTPS." if remote else f"Local: it runs on your machine via {runtime}."),
    ]
    faq_html = "<h2>FAQ</h2>" + "".join(f"<p><strong>{esc(q)}</strong><br>{esc(a)}</p>" for q, a in faq)
    ld = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faq]}

    body = f"""<div class="wrap" style="max-width:860px">
<div class="breadcrumb" style="margin:24px 0 8px"><a href="/">Home</a> › <a href="/mcp/">MCP servers</a> › <span>{esc(d)}</span></div>
<h1>{esc(d)} MCP server for Claude Code</h1>
<p class="long">{esc(s.get('description') or '')}</p>
<p class="long">{' '.join(facts)}</p>
<h2>Install in Claude Code</h2>
<p>Run this in your terminal (not inside a Claude Code session):</p>
{_code(esc, ins['command'])}
{scope}{extra}
{env_html}
<h2>Use it in Claude Desktop, Cursor or .mcp.json</h2>
<p>Clients that read a JSON config take the same server like this:</p>
{_code(esc, cfg)}
<h2>Before you install</h2>
<ul>{''.join(f'<li>{x}</li>' for x in safety)}</ul>
<p>{' · '.join(links)}</p>
{rel_html}
{faq_html}
<p style="color:var(--muted);font-size:13px">Data from the official MCP Registry (registry.modelcontextprotocol.io) and GitHub. SkillNest is not affiliated with this server's authors.</p>
</div>"""
    title = f"{d} MCP Server for Claude Code: Install & Setup"
    if len(title) > 62:
        title = f"{d} MCP Server: Claude Code Install"
    desc = f"Add the {d} MCP server to Claude Code with one command. " + (s.get("description") or "")[:110]
    page = layout(title=title, description=desc, body=body, canonical=f"/mcp/{s['slug']}/",
                  extra_head=f'<script type="application/ld+json">{json.dumps(ld)}</script>')
    if not indexable(s):
        page = page.replace('content="index,follow,max-image-preview:large"', 'content="noindex,follow"')
    return page


def render_index(servers: list[dict], layout, esc, site_name: str) -> str:
    top = sorted((s for s in servers if s.get("stars")), key=lambda x: -x["stars"])[:400]
    rows = "\n".join(
        f'<tr data-q="{esc((display(s) + " " + (s.get("description") or "")).lower())}"><td><a href="/mcp/{s["slug"]}/">{esc(display(s))}</a>'
        f'<div style="color:var(--muted);font-size:13px">{esc((s.get("description") or "")[:120])}</div></td>'
        f'<td>{"Remote" if s["install"]["kind"] == "remote" else "Local"}</td><td style="text-align:right">{s["stars"]:,}</td></tr>'
        for s in top)
    body = f"""<div class="wrap">
<section class="hero" style="padding:50px 0 20px">
<h1>MCP servers for Claude Code</h1>
<p>{len(servers):,} MCP servers from the official MCP Registry, each with the exact <code>claude mcp add</code> command,
the settings it needs and safety notes. Sorted by GitHub stars.</p>
<input id="mq" type="search" placeholder="Filter servers (e.g. github, postgres, browser)" style="width:100%;max-width:520px;padding:10px 12px;border-radius:8px;border:1px solid rgba(127,127,127,.4);background:transparent;color:inherit;margin-top:12px">
</section>
<section><table id="mt" style="width:100%;border-collapse:collapse;font-size:15px">
<thead><tr><th style="text-align:left">Server</th><th style="text-align:left">Type</th><th style="text-align:right">GitHub stars</th></tr></thead>
<tbody>{rows}</tbody></table></section>
<section style="max-width:860px"><h2>How to add an MCP server to Claude Code</h2>
<p>Hosted servers: <code>claude mcp add --transport http &lt;name&gt; &lt;url&gt;</code>. Local servers: <code>claude mcp add &lt;name&gt; -- npx -y &lt;package&gt;</code>.
Add <code>--scope user</code> to use a server in every project, or <code>--scope project</code> to share it through <code>.mcp.json</code>. Inside Claude Code, <code>/mcp</code> shows status and handles sign-in.</p>
<h2>MCP servers vs skills</h2>
<p>An MCP server gives Claude new tools to reach a system (GitHub, a database, a browser). A <a href="/">skill</a> teaches Claude how to do a job well. Many setups use both.</p></section>
</div>
<script>(function(){{var q=document.getElementById('mq');if(!q)return;q.addEventListener('input',function(){{var v=q.value.toLowerCase().trim();document.querySelectorAll('#mt tbody tr').forEach(function(r){{r.style.display=!v||r.getAttribute('data-q').indexOf(v)>-1?'':'none'}})}})}})();</script>"""
    return layout(title=f"MCP Servers for Claude Code: {len(servers):,} with Install Commands",
                  description="Find MCP servers for Claude Code: the exact claude mcp add command, required settings and safety notes for every server in the official MCP Registry.",
                  body=body, canonical="/mcp/")
