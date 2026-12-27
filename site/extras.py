"""Skill-page enrichment, author badge, public API, new-skills feed and troubleshooting guides.

Imported by build.py; every function takes what it needs as arguments so this module
has no import-time dependency on build.py.
"""
from __future__ import annotations

import html
import json
import re
from datetime import datetime, timezone
from pathlib import Path

OFFICIAL_OWNERS = {
    "anthropics", "vercel-labs", "vercel", "microsoft", "openai", "google", "google-gemini", "firebase",
    "supabase", "stripe", "cloudflare", "huggingface", "getsentry", "expo", "remotion-dev", "github",
    "aws", "awslabs", "hashicorp", "heygen-com", "figma", "get-convex", "netlify", "prisma", "neondatabase",
}


def esc(s) -> str:
    return html.escape(str(s or ""), quote=True)


def load_meta(path: Path) -> dict:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception:  # noqa: BLE001
        return {}


def repo_parts(s: dict) -> tuple[str, str, str]:
    m = re.match(r"https?://github\.com/([^/]+)/([^/#?]+)(?:/tree/[^/]+/(.+))?", (s.get("repo_url") or "").rstrip("/"))
    if not m:
        return "", "", ""
    return m.group(1), m.group(2).removesuffix(".git"), (m.group(3) or "").strip("/")


def is_official(s: dict) -> bool:
    return repo_parts(s)[0].lower() in OFFICIAL_OWNERS


def skill_md_url(s: dict) -> str:
    owner, repo, sub = repo_parts(s)
    m = s.get("meta") or {}
    path = m.get("skill_md_path") or sub
    return f"https://github.com/{owner}/{repo}/blob/HEAD/{path + '/' if path else ''}SKILL.md"


def skills_cli_cmd(s: dict) -> str:
    m = s.get("meta") or {}
    if not m.get("skill_md"):
        return ""
    owner, repo, sub = repo_parts(s)
    path = sub
    name = (m["skill_md"].get("name") or (path.rsplit("/", 1)[-1] if path else "")).strip()
    if path and re.fullmatch(r"[a-z0-9][a-z0-9-]{0,63}", name or ""):
        return f"npx skills add {owner}/{repo} --skill {name}"
    return f"npx skills add {owner}/{repo}"


def marketplace_cmd(s: dict) -> str:
    owner, repo, _ = repo_parts(s)
    return f"/plugin marketplace add {owner}/{repo}" if (s.get("meta") or {}).get("has_marketplace") else ""


COPY_BTN = ('<button type="button" data-cmd="{cmd}" style="font-size:12px;padding:4px 10px;border-radius:6px;'
            'border:1px solid rgba(127,127,127,.45);background:transparent;color:inherit;cursor:pointer">Copy</button>')


def _inst(title: str, cmd: str, note: str = "") -> str:
    return (f'<div class="inst"><div class="inst-h"><strong>{title}</strong> {COPY_BTN.format(cmd=esc(cmd))}</div>'
            f"<pre><code>{esc(cmd)}</code></pre>{note}</div>")


def install_html(s: dict, git_cmd: str) -> str:
    out = [_inst("Claude Code — copy the folder", git_cmd,
                 f"<p>Codex reads the same folder from <code>~/.agents/skills/{esc(s['slug'])}</code>.</p>")]
    cli = skills_cli_cmd(s)
    if cli:
        out.append(_inst("Any agent — skills CLI", cli,
                         "<p>Asks which agents to install for, then links the skill into each.</p>"))
    mk = marketplace_cmd(s)
    if mk:
        out.append(_inst("Claude Code plugin marketplace", mk,
                         "<p>Then run <code>/plugin</code> to pick what to install.</p>"))
    return "\n".join(out)


def plugin_ships(s: dict) -> list[tuple[str, bool | None]]:
    """What a marketplace plugin brings with it, from repo metadata and the safety scan."""
    m = s.get("meta") or {}
    sf = s.get("safety") or {}
    n = m.get("skill_count") or 0
    items: list[tuple[str, bool | None]] = []
    if n:
        items.append((f"{n} skill{'s' if n != 1 else ''}", None))
    if sf.get("verdict") in ("low", "review", "high"):
        items.append(("Auto-running hooks", bool(sf.get("hooks"))))
        items.append(("MCP servers", bool(sf.get("mcp"))))
        items.append(("Scripts or code", bool(sf.get("has_code"))))
        hosts = sf.get("hosts") or []
        items.append((f"Talks to {len(hosts)} outside host{'s' if len(hosts) != 1 else ''}" if hosts else "No outside hosts in code", bool(hosts)))
    return items


def plugin_ships_html(s: dict) -> str:
    items = plugin_ships(s)
    if not items:
        return ""
    parts = []
    for label, flag in items:
        if flag is None:
            parts.append(f"<strong>{esc(label)}</strong>")
        elif label.startswith(("Talks to", "No outside")):
            parts.append(esc(label))
        else:
            parts.append(f"{esc(label)}: <strong>{'yes' if flag else 'no'}</strong>")
    scope = (s.get("safety") or {}).get("scope")
    note = f" (scan covered <code>{esc(scope)}</code>)" if scope else ""
    return (f'<p class="ships" style="font-size:14px;margin:0 0 10px;padding:8px 12px;border:1px solid var(--border);border-radius:10px"><span style="color:var(--muted)">What this plugin ships:</span> '
            f'{" · ".join(parts)}. <a href="#safety">Scan details</a>{note}</p>')


def glance_html(s: dict) -> str:
    m = s.get("meta") or {}
    chips = []
    if is_official(s):
        chips.append('<span class="chip" style="background:#16351f;color:#86efac">✓ Official publisher</span>')
    if m.get("archived"):
        chips.append('<span class="chip" style="background:#3b1d1d;color:#fca5a5">Archived repo</span>')
    if m.get("license"):
        chips.append(f'<span class="chip">License: {esc(m["license"])}</span>')
    if m.get("pushed_at"):
        chips.append(f'<span class="chip">Last commit {esc(m["pushed_at"])}</span>')
    if "has_scripts" in m:
        chips.append('<span class="chip">Includes scripts</span>' if m["has_scripts"]
                     else '<span class="chip">Instructions only</span>')
    if m.get("skill_count", 0) > 1:
        chips.append(f'<span class="chip">Collection of {m["skill_count"]} skills</span>')
    if m.get("has_marketplace"):
        chips.append('<span class="chip">Plugin marketplace</span>')
    return f'<div class="meta" style="display:flex;flex-wrap:wrap;gap:6px;margin:10px 0 4px">{"".join(chips)}</div>' if chips else ""


def trigger_desc(s: dict) -> str:
    return ((s.get("meta") or {}).get("skill_md") or {}).get("description", "")


SMD_CSS = """<style>.smd{border:1px solid var(--border);border-radius:12px;margin:8px 0 6px;overflow:hidden}
.smd>input{position:absolute;opacity:0;pointer-events:none}.smd .tabs{display:flex;gap:2px;background:var(--card);border-bottom:1px solid var(--border);padding:6px 8px 0}
.smd .tabs label{padding:7px 14px;border-radius:8px 8px 0 0;cursor:pointer;font-size:13px;color:var(--muted)}
.smd .pv,.smd .rw{display:none;padding:14px 18px;max-height:560px;overflow:hidden;position:relative}
.smd .pv{font-size:15px;line-height:1.65}.smd .pv h3{font-size:18px;margin:18px 0 8px}.smd .pv h4{font-size:16px;margin:16px 0 6px}.smd .pv h5,.smd .pv h6{font-size:15px;margin:14px 0 6px}
.smd .pv pre,.smd .rw pre{white-space:pre-wrap;overflow-wrap:anywhere;font-size:13px}.smd .pv table{border-collapse:collapse;font-size:13px;display:block;overflow-x:auto}.smd .pv td,.smd .pv th{border:1px solid var(--border);padding:4px 8px}
.smd .pv ul,.smd .pv ol{margin:6px 0 10px 20px}
.smd>input.t1:checked~.pv,.smd>input.t2:checked~.rw{display:block}
.smd>input.t1:checked~.tabs .l1,.smd>input.t2:checked~.tabs .l2{color:var(--fg);background:var(--bg,#0a0a0f);font-weight:600}
.smd .more{display:block;text-align:center;padding:10px;border-top:1px solid var(--border);cursor:pointer;font-size:13px;color:var(--accent,#a78bfa);background:var(--card)}
.smd>input.t3:checked~.pv,.smd>input.t3:checked~.rw{max-height:none}.smd>input.t3:checked~.more{display:none}
.smd .fade{position:absolute;left:0;right:0;bottom:0;height:60px;background:linear-gradient(transparent,var(--bg,#0a0a0f))}.smd>input.t3:checked~.pv .fade,.smd>input.t3:checked~.rw .fade{display:none}
.smd-flags{margin:6px 0 10px;padding:10px 14px;border-left:3px solid #fcd34d;background:rgba(252,211,77,.06);border-radius:6px;font-size:14px}.smd-flags li{margin:4px 0}</style>"""


def _raw_marked(raw: str, flag_lines: dict) -> str:
    """Raw SKILL.md with the lines our scan flagged highlighted (line numbers match the file on GitHub)."""
    if not flag_lines:
        return esc(raw)
    out = []
    for i, line in enumerate(raw.split("\n"), 1):
        if i in flag_lines:
            out.append(f'<mark title="Line {i}: {esc(flag_lines[i])}" style="background:rgba(252,211,77,.22);color:inherit">{esc(line)}</mark>')
        else:
            out.append(esc(line))
    return "\n".join(out)


def skillmd_html(s: dict) -> str:
    md = (s.get("meta") or {}).get("skill_md") or {}
    full, raw = s.get("_smd_html"), s.get("_smd_raw")
    if not md and not full:
        return ""
    m = s.get("meta") or {}
    url = skill_md_url(s)
    facts = []
    if md.get("name"):
        facts.append(f"<code>name: {esc(md['name'])}</code>")
    extra = [k for k in md.get("keys", []) if k not in ("name", "description")]
    if extra:
        facts.append("other frontmatter: " + ", ".join(f"<code>{esc(k)}</code>" for k in extra))
    if md.get("lines"):
        facts.append(f"about {int(md['lines']):,} lines" + (" (over the 500-line guideline)" if md["lines"] > 500 else ""))
    if m.get("skill_count", 0) > 1:
        facts.append(f"repo holds {m['skill_count']} skills; this is <code>{esc(m.get('skill_md_path', ''))}</code>")
    head = f'<p style="font-size:14px;color:var(--muted);margin:0 0 6px">{" · ".join(facts)}</p>' if facts else ""
    # Lines in SKILL.md that the safety scan flagged, linked to the exact line on GitHub.
    flags, flag_lines = [], {}
    owner, repo, _ = repo_parts(s)
    shown = ((m.get("skill_md_path") or "").strip("/") + "/SKILL.md").lstrip("/")
    for f in (s.get("safety") or {}).get("findings") or []:
        if (f.get("file") or "").endswith("SKILL.md") and f.get("line"):
            fpath = f["file"].lstrip("/")
            same = fpath == shown or (not m.get("skill_md_path") and fpath.count("/") == 0) or fpath.endswith("/" + shown)
            if same:
                flag_lines[int(f["line"])] = f.get("label") or f.get("rule") or ""
            furl = f"https://github.com/{owner}/{repo}/blob/HEAD/{fpath}#L{int(f['line'])}"
            where = "Line" if same else f"<code>{esc(fpath)}</code> line"
            flags.append(f'<li>{where} <a href="{esc(furl)}" rel="nofollow noopener">{int(f["line"])}</a>: '
                         f'{esc(f.get("label") or f.get("rule"))}{" — <code>" + esc((f.get("snippet") or "")[:120]) + "</code>" if f.get("snippet") else ""}</li>')
    flag_box = (f'<div class="smd-flags"><strong>Lines our safety scan flagged</strong> (highlighted in the Raw tab):<ul>{"".join(flags[:6])}</ul></div>'
                if flags else "")
    if full:
        sid = re.sub(r"[^a-z0-9]", "", s["slug"].lower())[:40] or "x"
        long_doc = len(full) > 2500
        body = (f'<div class="smd"><input type="radio" class="t1" name="smd{sid}" id="smdp{sid}" checked>'
                f'<input type="radio" class="t2" name="smd{sid}" id="smdr{sid}">'
                + (f'<input type="checkbox" class="t3" id="smdm{sid}">' if long_doc else "")
                + f'<div class="tabs"><label class="l1" for="smdp{sid}">Preview</label><label class="l2" for="smdr{sid}">Raw</label></div>'
                f'<div class="pv">{full}{"<span class=fade></span>" if long_doc else ""}</div>'
                f'<div class="rw"><pre><code>{_raw_marked(raw or "", flag_lines)}</code></pre>{"<span class=fade></span>" if long_doc else ""}</div>'
                + (f'<label class="more" for="smdm{sid}">Show the whole SKILL.md</label>' if long_doc else "")
                + "</div>")
        title = f"{esc(s.get('name') or s['slug'])} SKILL.md"
    else:
        outline = ("<p style='margin-top:12px'><strong>Sections:</strong> " + " · ".join(esc(h) for h in md["outline"]) + "</p>") if md.get("outline") else ""
        excerpt = (f"<details style='margin-top:10px'><summary style='cursor:pointer'>Preview the start of SKILL.md</summary>"
                   f"<pre style='white-space:pre-wrap'><code>{esc(md['excerpt'])}</code></pre></details>") if md.get("excerpt") else ""
        body = outline + excerpt
        title = "Inside SKILL.md"
    return (SMD_CSS + f'<div class="section-h" id="skill-md">{title}</div>\n{head}{flag_box}{body}'
            f'<p style="margin-top:10px;font-size:14px"><a href="{esc(url)}" rel="noopener">View SKILL.md on GitHub →</a></p>')


def triggers_html(s: dict, fallback: str) -> str:
    d = trigger_desc(s)
    if not d:
        return fallback
    m = s.get("meta") or {}
    if m.get("skill_count", 0) > 1 and m.get("skill_md_path"):
        lead = (f"<p>This repository holds {int(m['skill_count'])} skills, and Claude loads each one by its own "
                f"<code>description</code>. Example from <code>{esc(m['skill_md_path'])}</code>:</p>")
    else:
        lead = "<p>Claude decides when to load a skill from its <code>description</code>. This one says:</p>"
    return (lead
            + f"<blockquote style='border-left:3px solid var(--accent);padding:6px 14px;margin:10px 0;color:var(--fg)'>{esc(d)}</blockquote>"
            + (fallback if "<ul>" in fallback else ""))


def sidebar_rows(s: dict) -> str:
    m = s.get("meta") or {}
    out = ""
    if m.get("license"):
        out += f'<div class="row"><span>License</span><span>{esc(m["license"])}</span></div>'
    if m.get("pushed_at"):
        out += f'<div class="row"><span>Last commit</span><span>{esc(m["pushed_at"])}</span></div>'
    return out


# ---------- badge ----------

BADGE_SVG = """<svg xmlns="http://www.w3.org/2000/svg" width="142" height="20" role="img" aria-label="SkillNest.dev: listed">
<title>SkillNest.dev: listed</title>
<linearGradient id="s" x2="0" y2="100%"><stop offset="0" stop-color="#bbb" stop-opacity=".1"/><stop offset="1" stop-opacity=".1"/></linearGradient>
<clipPath id="r"><rect width="142" height="20" rx="3" fill="#fff"/></clipPath>
<g clip-path="url(#r)"><rect width="83" height="20" fill="#1e1e2a"/><rect x="83" width="59" height="20" fill="#7c5cff"/><rect width="142" height="20" fill="url(#s)"/></g>
<g fill="#fff" text-anchor="middle" font-family="Verdana,Geneva,DejaVu Sans,sans-serif" font-size="11">
<text x="42.5" y="14">⬢ SkillNest.dev</text><text x="111.5" y="14">listed</text></g>
</svg>
"""


SAFETY_BADGE = {
    "low": ("low risk", "#2ea043"),
    "review": ("review first", "#b08800"),
    "high": ("high risk", "#cf222e"),
    "unscanned": ("not scanned", "#6e7781"),
}


def _tw(text: str) -> int:
    """Approximate Verdana 11px text width (same idea as shields.io)."""
    narrow = set("ijlt.,:;'|!I ")
    return int(sum(4 if c in narrow else 7 for c in text))


def safety_badge_svg(verdict: str, right: str = "", color: str = "") -> str:
    """Shields-style per-skill badge: 'SkillNest.dev scan | low risk'."""
    if not right:
        right, color = SAFETY_BADGE.get(verdict or "unscanned", SAFETY_BADGE["unscanned"])
    left = "SkillNest.dev scan"
    lw, rw = _tw(left) + 12, _tw(right) + 12
    w = lw + rw
    label = f"SkillNest.dev safety scan: {right}"
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="20" role="img" aria-label="{label}">'
            f'<title>{label}</title>'
            '<linearGradient id="s" x2="0" y2="100%"><stop offset="0" stop-color="#bbb" stop-opacity=".1"/><stop offset="1" stop-opacity=".1"/></linearGradient>'
            f'<clipPath id="r"><rect width="{w}" height="20" rx="3" fill="#fff"/></clipPath>'
            f'<g clip-path="url(#r)"><rect width="{lw}" height="20" fill="#1e1e2a"/><rect x="{lw}" width="{rw}" height="20" fill="{color}"/>'
            f'<rect width="{w}" height="20" fill="url(#s)"/></g>'
            '<g fill="#fff" text-anchor="middle" font-family="Verdana,Geneva,DejaVu Sans,sans-serif" font-size="11">'
            f'<text x="{lw / 2}" y="14">{left}</text><text x="{lw + rw / 2}" y="14">{right}</text></g></svg>\n')


def safety_badge_md(site_url: str, slug: str) -> str:
    return f"[![SkillNest.dev safety scan]({site_url}/badge/{slug}.svg)]({site_url}/skills/{slug}/#safety)"


def badge_md(site_url: str, slug: str) -> str:
    return f"[![Listed on SkillNest.dev]({site_url}/badge.svg)]({site_url}/skills/{slug}/)"


def badge_box(s: dict, site_url: str) -> str:
    """Ready-to-copy README badge snippet with the skill's slug pre-filled.

    Shown on every skill page so the author can grab their own embed code in one
    click, instead of hand-editing a placeholder slug on a separate page.
    """
    slug = s["slug"]
    if (s.get("safety") or {}).get("verdict") == "low":
        return safety_badge_box(s, site_url)
    skill_url = f"{site_url}/skills/{slug}/"
    badge_src = f"{site_url}/badge.svg"
    md = f"[![Listed on SkillNest.dev]({badge_src})]({skill_url})"
    html_snip = (
        f'<a href="{skill_url}">'
        f'<img src="{badge_src}" alt="Listed on SkillNest.dev" width="142" height="20">'
        '</a>'
    )
    md_disp = md.replace("<", "&lt;").replace(">", "&gt;")
    html_disp = html_snip.replace("<", "&lt;").replace(">", "&gt;")
    return (
        '<div class="section-h">Maintain this skill?</div>\n'
        '<div class="badge-box">\n'
        f'  <p>README badge for {esc(s["name"])}:</p>\n'
        '  <div class="snippet"><label>Markdown</label>\n'
        f'    <pre><code>{md_disp}</code></pre>\n'
        '    <button type="button" class="copy-btn">Copy</button>\n'
        '  </div>\n'
        '  <p class="muted"><a href="/badge/">HTML version and other badges</a></p>\n'
        '</div>\n'
        '<script>document.querySelectorAll(".badge-box .copy-btn").forEach(function(b){b.addEventListener("click",function(){var c=b.closest(".snippet").querySelector("code");navigator.clipboard.writeText(c.textContent).then(function(){var o=b.textContent;b.textContent="Copied!";setTimeout(function(){b.textContent=o;},1500);});});});</script>'
    )

def safety_badge_box(s: dict, site_url: str) -> str:
    """For skills whose weekly scan found no risky patterns: offer the live safety badge."""
    slug = s["slug"]
    src = f"{site_url}/badge/{slug}.svg"
    target = f"{site_url}/skills/{slug}/#safety"
    md = safety_badge_md(site_url, slug)
    htm = f'<a href="{target}"><img src="{src}" alt="SkillNest.dev safety scan: low risk" height="20"></a>'
    d = lambda x: x.replace("<", "&lt;").replace(">", "&gt;")
    return (
        '<div class="section-h">Maintain this skill?</div>\n'
        '<div class="badge-box">\n'
        f'  <p>{esc(s["name"])} passed the weekly scan with a low-risk result. This README badge updates after every scan and links to <a href="{target}">the scan</a>:</p>\n'
        f'  <p><img src="/badge/{esc(slug)}.svg" alt="SkillNest.dev safety scan: low risk" height="20" style="vertical-align:middle"></p>\n'
        '  <div class="snippet"><label>Markdown</label>\n'
        f'    <pre><code>{d(md)}</code></pre>\n'
        '    <button type="button" class="copy-btn">Copy</button>\n'
        '  </div>\n'
        '  <p class="muted"><a href="/badge/">HTML version and other badges</a></p>\n'
        '</div>\n'
        '<script>document.querySelectorAll(".badge-box .copy-btn").forEach(function(b){b.addEventListener("click",function(){var c=b.closest(".snippet").querySelector("code");navigator.clipboard.writeText(c.textContent).then(function(){var o=b.textContent;b.textContent="Copied!";setTimeout(function(){b.textContent=o;},1500);});});});</script>'
    )


def scanned_badge_svg() -> str:
    """Generic badge for repos not (yet) on SkillNest.dev: links to a live re-scan."""
    return safety_badge_svg("", "checked", "#7c5cff")


BADGE_FORM_JS = """<script>(function(){var f=document.getElementById('bf');if(!f)return;f.addEventListener('submit',function(e){e.preventDefault();var v=document.getElementById('bf-url').value.trim();if(!v)return;location.href='/tools/skill-safety-checker/?repo='+encodeURIComponent(v)+'#badge';});})();</script>"""


def render_badge_page(layout, site_url: str, site_name: str, holders: list | None = None) -> str:
    holders = holders or []
    md_low = safety_badge_md(site_url, "YOUR-SKILL-SLUG")
    if holders:
        items = "".join(f'<li><a href="/skills/{esc(h["slug"])}/">{esc(h["name"])}</a> <span style="color:var(--muted)">by {esc(h["author"])}</span></li>' for h in holders)
        wall = f"<h2 style=\"margin-top:34px\">Skills that show the badge ({len(holders)})</h2>\n<p>Found in their READMEs during the weekly check. Each one has a page with its install command and full scan.</p>\n<ul>{items}</ul>"
    else:
        wall = ""
    body = f"""<div class="wrap" style="max-width:820px">
<section class="hero" style="padding:50px 0 20px">
<h1>Free safety badge for your Claude Code skill</h1>
<p>Scan your skill, add one line to your README, and get a page on {esc(site_name)} with your install command and the full scan result. Free, and nobody can pay to change a result.</p>
</section>
<form id="bf" style="display:flex;gap:8px;flex-wrap:wrap;margin:6px 0 10px">
<input id="bf-url" type="text" placeholder="https://github.com/you/your-skill" aria-label="GitHub repository URL" style="flex:1;min-width:240px;padding:11px 12px;border-radius:6px;border:1px solid #333340;background:#0a0a0f;color:var(--fg);font-size:15px">
<button type="submit" class="copy-btn" style="padding:11px 18px;font-size:15px;background:var(--accent);color:#fff;border:0;border-radius:6px;font-weight:600;cursor:pointer">Scan and get my badge</button>
</form>
<p style="font-size:13px;color:var(--muted)">Runs in your browser against the public repo. Nothing is uploaded.</p>
<p style="margin-top:18px"><img src="/badge/example-low.svg" alt="SkillNest.dev scan: low risk" height="20"> <img src="/badge/example-review.svg" alt="SkillNest.dev scan: review first" height="20"> <img src="/badge/scanned.svg" alt="SkillNest.dev scan: checked" height="20"></p>

<h2 style="margin-top:30px">How it works</h2>
<ol>
<li><strong>Scan.</strong> The checker reads your SKILL.md, scripts, hooks and MCP config and reports every finding with its file and line, for free.</li>
<li><strong>Copy the badge.</strong> If nothing high-risk is found you get a Markdown line for your README. Listed skills get a badge that shows their latest weekly result; other repos get a badge that links to a live re-scan.</li>
<li><strong>Get listed.</strong> Every week we look for the badge in the READMEs of indexed skills. Skills that show it always get their own page here, with the install command, the full scan and related skills, and appear in the list below.</li>
</ol>

<h2 style="margin-top:30px">Why authors add it</h2>
<ul>
<li>People ask "is this skill safe?" before they install. The badge answers it on your README, with a link to the evidence.</li>
<li>The scan is re-run every week, so the badge stays honest when your code changes.</li>
<li>Every finding is shown in full with file and line. No paid tier hides the details.</li>
</ul>

<h2 style="margin-top:30px">Already listed? Badge by slug</h2>
<p>Replace <code>YOUR-SKILL-SLUG</code> with the last part of your skill's URL here, for example <code>{site_url}/skills/<strong>my-skill</strong>/</code>. Skill pages also show the ready-made line near the bottom.</p>
<pre style="white-space:pre-wrap"><code>{esc(md_low)}</code></pre>{COPY_BTN.format(cmd=esc(md_low))}
{wall}
<h2 style="margin-top:30px">Check before you install, inside Claude Code</h2>
<p>Installing someone else's skill? The free <a href="/skills/vet-skill/">vet-skill</a> skill runs the same checks from Claude Code and can audit every skill you already have installed.</p>
<p style="font-size:14px;color:var(--muted)">The scan looks for patterns such as remote scripts piped into a shell, auto-running hooks and credential access. It is an automated check, not an audit. Think a result is wrong? <a href="https://github.com/skillnest-dev/awesome-safe-claude-skills/issues">Open an issue</a>.</p>
</div>{BADGE_FORM_JS}"""
    return layout(title=f"Free Safety Badge for Claude Code Skills — {site_name}",
                  description="Scan your Claude Code skill for free, add a safety badge to your README and get a SkillNest.dev page with your install command and full scan result.",
                  body=body, canonical="/badge/")


# ---------- API + feeds ----------

def _page(s: dict, site_url: str, frag: str = "") -> str | None:
    """Skill page URL, or None for skills without a page (most listed skills), so the API never links a 404."""
    if s.get("_has_page") is False:
        return None
    return f"{site_url}/skills/{s['slug']}/{frag}"


def api_safety(s: dict, site_url: str) -> dict:
    """Safety scan summary for the API: verdict plus the distinct flags, no file contents."""
    r = s.get("safety") or {}
    if r.get("verdict") not in ("low", "review", "high"):
        return {"verdict": "not_scanned", "page": _page(s, site_url, "#safety")}
    flags, seen = [], set()
    for f in r.get("findings") or []:
        key = (f.get("rule"), f.get("severity"))
        if key in seen:
            continue
        seen.add(key)
        flags.append({"rule": f.get("rule"), "severity": f.get("severity"), "label": f.get("label")})
    return {"verdict": r["verdict"], "runs_code": bool(r.get("has_code")), "hooks": bool(r.get("hooks")),
            "mcp": bool(r.get("mcp")), "hosts": (r.get("hosts") or [])[:20], "flags": flags,
            "scanned_at": r.get("scanned_at"), "page": _page(s, site_url, "#safety")}


def api_docs(skills_doc: str) -> dict:
    """Split the full API document into a compact search index and one small file per skill."""
    doc = json.loads(skills_doc)
    index = [{"slug": x["slug"], "name": x["name"], "category": x["category"], "description": x["description"],
              "tags": x["tags"], "stars": x["stars"], "verdict": x["safety"]["verdict"]} for x in doc["skills"]]
    per = {x["slug"]: json.dumps(x, ensure_ascii=False, indent=1) for x in doc["skills"]}
    cats: dict[str, list] = {}
    for x in index:
        cats.setdefault(x["category"] or "other", []).append(x)
    head = {"generated_at": doc["generated_at"], "license_note": doc["license_note"]}
    return {"index": json.dumps({**head, "count": len(index), "skills": index}, ensure_ascii=False, separators=(",", ":")),
            "per_skill": per,
            "categories": {c: json.dumps({**head, "category": c, "count": len(v), "skills": v}, ensure_ascii=False, indent=1) for c, v in cats.items()}}


def api_json(skills: list[dict], site_url: str, install_cmd) -> str:
    out = []
    for s in skills:
        m = s.get("meta") or {}
        out.append({
            "slug": s["slug"], "name": s["name"], "author": s.get("author"),
            "url": _page(s, site_url), "repo_url": s.get("repo_url"),
            "category": s.get("category"), "tags": s.get("tags") or [],
            "description": s.get("short_description", ""), "trigger_description": trigger_desc(s),
            "stars": s.get("stars") or 0, "license": m.get("license") or None,
            "last_commit": m.get("pushed_at") or None, "official": is_official(s),
            "includes_scripts": m.get("has_scripts"),
            "install": {"claude_code": install_cmd(s), "skills_cli": skills_cli_cmd(s) or None,
                        "plugin_marketplace": marketplace_cmd(s) or None},
            "safety": api_safety(s, site_url),
        })
    doc = {"generated_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
           "count": len(out), "license_note": "Facts about public GitHub repos; each skill keeps its own license.",
           "skills": out}
    return json.dumps(doc, ensure_ascii=False, indent=1)


def new_feed(items: list[dict], site_url: str, site_name: str) -> str:
    now = datetime.now(timezone.utc).strftime("%a, %d %b %Y %H:%M:%S GMT")
    rows = []
    for s in items[:50]:
        d = (s.get("added_at") or "")[:10]
        try:
            pub = datetime.strptime(d, "%Y-%m-%d").strftime("%a, %d %b %Y 00:00:00 GMT")
        except ValueError:
            pub = now
        rows.append(f"<item><title>{esc(s['name'])} — by {esc(s.get('author'))}</title>"
                    f"<link>{site_url}/skills/{esc(s['slug'])}/</link><guid>{site_url}/skills/{esc(s['slug'])}/</guid>"
                    f"<pubDate>{pub}</pubDate><description>{esc(s.get('short_description', ''))}</description></item>")
    return (f'<?xml version="1.0" encoding="UTF-8"?>\n<rss version="2.0"><channel>'
            f"<title>New Claude Code skills — {esc(site_name)}</title><link>{site_url}/new/</link>"
            f"<description>Claude Code skills newly found on GitHub, updated weekly.</description>"
            f"<lastBuildDate>{now}</lastBuildDate>{''.join(rows)}</channel></rss>\n")


def llms_extra(site_url: str) -> list[str]:
    return ["", "## Tools and data",
            f"- [SKILL.md validator]({site_url}/tools/skill-md-validator/): check frontmatter and naming in the browser",
            f"- [Markdown viewer]({site_url}/tools/markdown-viewer/): preview .md files in the browser and save them as PDF or HTML",
            f"- [JSON to YAML converter]({site_url}/tools/json-to-yaml/): convert JSON to YAML and YAML to JSON in the browser",
            f"- [CSV to JSON converter]({site_url}/tools/csv-to-json/): convert CSV to a JSON array and back, with any delimiter",
            f"- [Token counter]({site_url}/tools/token-counter/): count tokens with OpenAI's o200k and cl100k tokenizers; exact Claude counts via the count_tokens API",
            f"- [LLM API cost calculator]({site_url}/tools/llm-cost-calculator/): compare monthly costs for Claude, GPT and Gemini models",
            f"- [Public API docs]({site_url}/api/): free JSON API, no key; search index, one file per skill and per category",
            f"- [Full dataset]({site_url}/api/v1/skills.json): every skill with install commands, license, last commit, trigger description and safety scan result",
            f"- [Search index]({site_url}/api/v1/index.json): compact list (slug, name, category, description, tags, stars, safety verdict)",
            f"- Per skill: {site_url}/api/v1/skills/<slug>.json",
            f"- [New skills RSS]({site_url}/new/feed.xml): skills added in the weekly GitHub scan",
            f"- [Author badge]({site_url}/badge/): README badge for listed skills",
            f"- [Skill Scan GitHub Action]({site_url}/tools/skill-scan-action/): free action that scans every SKILL.md folder in a repo on each pull request",
            f"- [Claude Code plugin marketplaces]({site_url}/plugins/): every plugin marketplace we track, with install commands and a safety verdict",
            f"- [Guard for Teams]({site_url}/teams/): change alerts and an approved-skills list for teams using agent skills (waitlist)",
            f"- [Is it safe? reviews]({site_url}/is-it-safe/): hand-checked security reviews of popular skills (find-skills, agent-browser, remotion-best-practices, improve-codebase-architecture, hyperframes-registry)"]


def summary_card(s: dict, git_cmd: str, no_generic_cmd: bool = False, all_skills: list | None = None) -> str:
    """Top-of-page card: safety verdict, key repo facts and the one-line install, so the answer to
    "is it safe and how do I install it" is above the fold (competitors show grade + install first)."""
    from safety_page import VERDICTS, chip  # local import: safety_page has no dependency on extras
    import urllib.parse as _u
    r = s.get("safety") or {}
    m = s.get("meta") or {}
    v = r.get("verdict")
    label, _bg, fg, summary = VERDICTS.get(v or "unscanned", VERDICTS["unscanned"])
    scan_bits = []
    if r.get("scanned_at"):
        scan_bits.append(f"scanned {esc(r['scanned_at'])}")
    if r.get("files_scanned"):
        _n = int(r['files_scanned'])
        scan_bits.append(f"{_n:,} file{'s' if _n != 1 else ''}")
    nf = len([x for x in (r.get("findings") or []) if x.get("severity") in ("high", "medium")])
    if v in ("review", "high") and nf:
        scan_bits.append(f"{nf} flagged line{'s' if nf != 1 else ''}")
    head = chip(s) or f'<span class="sv" style="background:#1e1e2a;color:#9aa0a6"><i></i>{esc(label)}</span>'
    recheck = ""
    if s.get("repo_url"):
        recheck = (f' · <a href="/tools/skill-safety-checker/?repo={_u.quote(s["repo_url"], safe=":/")}">re-check live</a>')
    facts = [f"&#9733; {format(s.get('stars') or 0, ',')}",
             f'by <a href="{esc(s.get("author_url") or "#")}" rel="noopener">{esc(s.get("author") or "")}</a>']
    if m.get("license"):
        facts.append(esc(m["license"]))
    if m.get("pushed_at"):
        facts.append(f"updated {esc(m['pushed_at'])}")
    if "has_scripts" in m:
        facts.append("includes scripts" if m["has_scripts"] else "instructions only")
    if m.get("has_marketplace"):
        facts.append('<span class="sc-mk" title="Installs with /plugin install in Claude Code">&#9670; plugin marketplace</span>')
    import quality as Q
    _tok = Q.tokens(s)
    if _tok:
        facts.append(f'<span title="Name + description, loaded in every session once installed">~{_tok} tokens always on</span>')
    _iss = Q.spec_issues(s)
    if Q.facts(s)["has_md"]:
        facts.append('<a href="#quality" class="sc-ok">&#10003; Agent Skills format</a>' if not _iss
                     else f'<a href="#quality" class="sc-warn">{len(_iss)} format issue{"s" if len(_iss) != 1 else ""}</a>')
    if r.get("signed"):
        facts.append('<span class="sc-ok" title="A signature file ships next to SKILL.md">&#9998; signed</span>')
    if r.get("has_evals"):
        facts.append('<span class="sc-ok" title="The author ships evals (tests) for this skill">&#10003; has evals</span>')
    look = ""
    _lk = Q.lookalike(s, all_skills or [])
    if _lk:
        look = (f'<p class="sc-look">&#9888; Similar name to <a href="/skills/{esc(_lk["slug"])}/">{esc(_lk.get("name") or _lk["slug"])}</a> '
                f'by {esc(_lk.get("author") or "")} ({format(_lk.get("stars") or 0, ",")} &#9733;), a different author. '
                'Lookalike names are sometimes used to pass off fake skills, so check this is the one you meant. A similar name alone does not mean this one is fake.</p>')
    stale = ""
    if r.get("scanned_at") and m.get("pushed_at") and str(m["pushed_at"]) > str(r["scanned_at"]):
        stale = (f'<p class="sc-stale">&#9888; The repo was updated on {esc(m["pushed_at"])}, after this scan. '
                 f'Our next automatic rescan will pick it up; to check the new code now, use <a href="#" class="sc-recheck">re-check live</a>.</p>')
    cmd = "" if no_generic_cmd else (skills_cli_cmd(s) or marketplace_cmd(s) or git_cmd)
    if no_generic_cmd:
        inst = ('<p class="sc-note">Installs with the author\'s own steps: see the <a href="#answer">answer below</a>.</p>')
    else:
        inst = (f'<div class="sc-cmd"><code>{esc(cmd)}</code>{COPY_BTN.format(cmd=esc(cmd))}</div>'
                '<p class="sc-note"><a href="#install">More install options</a> · '
                '<a href="/blog/claude-code-skill-not-loading/">not loading?</a></p>')
    owner, repo, sub = repo_parts(s)
    folder = (m.get("skill_md_path") or sub or "").strip("/")
    commit = str(r.get("commit") or "")
    ref = commit if re.fullmatch(r"[0-9a-f]{40}", commit) else "HEAD"
    zip_btn = zip_note = ""
    if owner and repo:
        zname = re.sub(r"[^a-z0-9-]+", "-", (((m.get("skill_md") or {}).get("name")) or folder.rsplit("/", 1)[-1] or s["slug"]).lower()).strip("-") or s["slug"]
        zip_btn = (f'<button type="button" class="sc-zip" data-o="{esc(owner)}" data-r="{esc(repo)}" data-ref="{esc(ref)}" '
                   f'data-p="{esc(folder)}" data-n="{esc(zname)}">Download .zip for Claude.ai</button>')
        zip_note = ('<p class="sc-note sc-zipnote">Upload it in Claude.ai or the Claude desktop app, in the Skills settings. '
                    + ('Built in your browser from the exact commit we scanned.' if ref != "HEAD" else 'Built in your browser from the latest files on GitHub.')
                    + '</p>')
    prompt_btn = ""
    if owner and repo:
        _src = f"https://github.com/{owner}/{repo}" + (f"/tree/HEAD/{folder}" if folder else "")
        _prompt = (f"Install the Claude Code skill \"{zname}\" from {_src} as a global skill in ~/.claude/skills/{zname}/. "
                   "Before you copy anything, read its SKILL.md and any scripts and tell me what they do and whether they run commands, "
                   "use the network or touch files outside the skill folder. Then install it, and check it shows up in /skills.")
        prompt_btn = (f'<button type="button" class="sc-zip sc-prompt" data-cmd="{esc(_prompt)}" '
                      'title="Copies a prompt you can paste into Claude Code, which then installs the skill for you">Copy install prompt</button>')
    return f"""<style>.sc-acts{{display:flex;flex-wrap:wrap;gap:8px;align-items:center;margin-top:12px}}.sc-acts .sc-gh{{margin-top:0}}
.sc-zip{{background:transparent;color:inherit;border:1px solid rgba(127,127,127,.55);border-radius:8px;padding:8px 14px;font-size:14px;font-weight:600;cursor:pointer}}.sc-zip[disabled]{{opacity:.6;cursor:wait}}
.sc-card{{background:var(--card);border:1px solid var(--border);border-radius:14px;padding:16px 18px;margin:16px 0 6px}}
.sc-top{{display:flex;flex-wrap:wrap;gap:8px 12px;align-items:center}}.sc-top .sc-sum{{font-size:14px;color:{fg}}}
.sc-meta{{font-size:13px;color:var(--muted);margin:6px 0 0}}.sc-facts{{display:flex;flex-wrap:wrap;gap:6px 14px;font-size:14px;color:var(--muted);margin:12px 0 0;padding-top:12px;border-top:1px solid var(--border)}}
.sc-cmd{{display:flex;gap:8px;align-items:center;margin:12px 0 0;background:rgba(0,0,0,.35);border:1px solid var(--border);border-radius:8px;padding:8px 10px}}
.sc-cmd code{{flex:1;min-width:0;overflow-x:auto;white-space:nowrap;font-size:13px;background:none;padding:0}}
.sc-note{{font-size:13px;color:var(--muted);margin:6px 0 0}}.sc-stale{{font-size:13px;color:#fcd34d;margin:6px 0 0}}.sc-mk{{color:#c4b5fd}}.sc-ok{{color:#86efac}}.sc-warn{{color:#fcd34d}}.sc-look{{font-size:13.5px;color:#fca5a5;background:#2a1414;border:1px solid #5b2323;border-radius:8px;padding:8px 10px;margin:0 0 10px}}@media(min-width:801px){{.m-only-inline{{display:none!important}}}}.sc-gh{{display:inline-block;background:#fff;color:#000;padding:8px 14px;border-radius:8px;font-weight:600;font-size:14px;text-decoration:none;margin-top:12px}}</style>
<div class="sc-card">
{look}<div class="sc-top">{head}<span class="sc-sum">{esc(summary)}</span></div>
<p class="sc-meta">Automated scan{(" · " + " · ".join(scan_bits)) if scan_bits else ""} · <a href="#safety">see the scan</a>{recheck}</p>
{stale.replace('href="#" class="sc-recheck"', 'href="/tools/skill-safety-checker/?repo=' + _u.quote(s.get("repo_url") or "", safe=":/") + '"')}
<div class="sc-facts">{"<span>" + "</span><span>".join(facts) + "</span>"}</div>
{inst}
<div class="sc-acts">{zip_btn}{prompt_btn}<a class="sc-gh m-only-inline" href="{esc(s.get('repo_url') or '#')}" rel="noopener">View on GitHub &rarr;</a></div>
{zip_note}{'<p class="sc-note">Or paste the install prompt into Claude Code: it reads the skill first, then installs it.</p>' if prompt_btn else ''}
</div>{ZIP_JS if zip_btn else ""}"""


ZIP_JS = r"""<script>
(function(){
  var b=document.querySelector('.sc-zip');if(!b)return;
  function lib(){return window.JSZip?Promise.resolve(window.JSZip):new Promise(function(ok,no){var s=document.createElement('script');
    s.src='https://cdnjs.cloudflare.com/ajax/libs/jszip/3.10.1/jszip.min.js';s.onload=function(){ok(window.JSZip)};s.onerror=no;document.head.appendChild(s);});}
  function say(t){b.textContent=t;}
  b.addEventListener('click',async function(){
    var o=b.dataset.o,r=b.dataset.r,ref=b.dataset.ref,p=b.dataset.p,n=b.dataset.n,label=b.textContent;
    b.disabled=true;say('Preparing…');
    try{
      var Z=await lib();
      var tr=await fetch('https://api.github.com/repos/'+o+'/'+r+'/git/trees/'+encodeURIComponent(ref)+'?recursive=1');
      if(tr.status===403||tr.status===429)throw new Error('GitHub rate limit reached, try again in a few minutes');
      if(!tr.ok)throw new Error('GitHub returned '+tr.status);
      var tree=(await tr.json()).tree||[];var pre=p?p+'/':'';
      var files=tree.filter(function(x){return x.type==='blob'&&(!p||x.path.indexOf(pre)===0)&&!/(^|\/)(\.git|node_modules)\//.test(x.path);});
      if(!files.some(function(x){return x.path===pre+'SKILL.md';}))throw new Error('No SKILL.md found in that folder');
      var total=files.reduce(function(a,x){return a+(x.size||0)},0);
      if(files.length>300||total>15e6)throw new Error('This skill is too big to zip in the browser; download it from GitHub');
      var z=new Z(),root=z.folder(n),i=0;
      async function one(){while(i<files.length){var f=files[i++];
        var res=await fetch('https://raw.githubusercontent.com/'+o+'/'+r+'/'+encodeURIComponent(ref)+'/'+f.path.split('/').map(encodeURIComponent).join('/'));
        if(!res.ok)throw new Error('Could not fetch '+f.path);root.file(f.path.slice(pre.length),await res.arrayBuffer());
        say('Downloading '+i+'/'+files.length+'…');}}
      await Promise.all([one(),one(),one(),one()]);
      var blob=await z.generateAsync({type:'blob'});var a=document.createElement('a');a.href=URL.createObjectURL(blob);a.download=n+'.zip';
      document.body.appendChild(a);a.click();setTimeout(function(){URL.revokeObjectURL(a.href);a.remove();},2000);say('Downloaded ✓');
      setTimeout(function(){say(label);b.disabled=false;},3000);
    }catch(e){say(label);b.disabled=false;alert('Could not build the zip: '+e.message);}
  });
})();
</script>"""


def quality_section(s: dict) -> str:
    """Format and best-practice checks with the reason for each, plus what the skill costs to keep installed."""
    import quality as Q
    if not Q.facts(s)["has_md"]:
        return ""
    rows = []
    passed = total = 0
    for label, ok, detail in Q.checks(s):
        if ok is None:
            continue
        total += 1
        passed += bool(ok)
        mark = '<span style="color:#86efac">&#10003;</span>' if ok else '<span style="color:#fcd34d">&#10007;</span>'
        rows.append(f'<li>{mark} {label}{(" <span class=\"muted\">— " + detail + "</span>") if detail else ""}</li>')
    tok = Q.tokens(s)
    return f"""<div class="section-h" id="quality">Format and best-practice checks</div>
<div class="safety-box"><p style="margin:0 0 6px"><strong>{passed} of {total} checks passed.</strong> Once installed, its name and description take about <strong>{tok} tokens</strong> in every session, even when it is not used. That is small on its own, but it adds up: 100 skills like it would take about {tok * 100:,} tokens.</p>
<ul style="list-style:none;margin:8px 0 0;padding:0">{"".join(rows)}</ul>
<p class="foot">Checks follow the <a href="https://agentskills.io/specification" rel="noopener">Agent Skills specification</a> and common best practice. They say how well the skill is packaged, not whether it works or is safe; see the safety scan above for that.</p></div>"""
