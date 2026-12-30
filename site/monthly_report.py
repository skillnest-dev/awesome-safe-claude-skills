"""Monthly "Claude Skill Security Report" pages, one per frozen snapshot in data/reports/security-YYYY-MM.json
(written by scripts/monthly_security_report.py). A published month never changes; each new month compares itself
with the one before it."""
from __future__ import annotations

import html
import json
from datetime import date
from pathlib import Path

SITE = "https://skillnest.dev"
RULE_TEXT = {
    "env-read": "Reads environment variables (usually API keys)",
    "shell-exec": "Runs shell commands from its scripts",
    "hooks": "Installs hooks that run automatically",
    "remote-pipe": "Has a curl … | sh style install line",
    "mcp": "Bundles an MCP server",
    "sudo": "Runs some commands with sudo",
    "unpinned-mcp": "Starts an MCP server from an unpinned package",
    "ssh-access": "Uses SSH keys or edits authorized_keys",
    "keychain": "Reads the macOS Keychain",
    "chat-webhook": "Posts to a Discord, Telegram or Slack webhook",
    "secret-files": "Reads credential, cookie or wallet files",
    "telemetry": "Sends usage analytics",
    "settings-change": "Changes Claude Code settings",
    "attack-examples": "Shows exploit examples in its docs",
    "obfuscated-exec": "Decodes hidden code and runs it",
    "capture-exfil": "Sends data to a request-capture service",
    "wipe-disk": "Can delete the home folder or disk",
    "zero-width": "Has runs of invisible characters in its instructions",
    "hidden-unicode": "Has hidden Unicode tag characters in its instructions",
    "prompt-override": "Tells the AI to ignore earlier instructions",
    "fake-system": "Poses as a system or admin message",
    "covert-action": "Tells the AI to act without the user knowing",
    "exfil-instruction": "Tells the AI to send credentials out",
    "hidden-comment": "Hides instructions in HTML comments",
}
MONTHS = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October",
          "November", "December"]


def _e(x) -> str:
    return html.escape(str(x), quote=True)


def month_name(m: str) -> str:
    y, mm = m.split("-")
    return f"{MONTHS[int(mm) - 1]} {y}"


def slug_for(m: str) -> str:
    return f"reports/claude-skill-security-{m}"


def load(project: Path) -> list[dict]:
    d = project / "data" / "reports"
    snaps = [json.loads(p.read_text(encoding="utf-8")) for p in sorted(d.glob("security-*.json"))] if d.exists() else []
    return sorted(snaps, key=lambda s: s["month"])


def _delta(cur, prev, key_fn, unit="pt") -> str:
    if prev is None:
        return ""
    try:
        a, b = key_fn(cur), key_fn(prev)
    except (KeyError, TypeError, StopIteration):
        return ""
    d = round(a - b, 1)
    if d == 0:
        return ' <span class="delta">(no change)</span>'
    return f' <span class="delta">({"+" if d > 0 else ""}{d:g} {unit} vs last month)</span>'


def _bar_rows(rows: list[tuple[str, float, str]]) -> str:
    mx = max((v for _, v, _ in rows), default=1) or 1
    out = []
    for label, v, extra in rows:
        w = max(1.5, 100 * v / mx)
        out.append(f'<div class="rr"><div class="rl">{label}</div><div class="rb"><i style="width:{w:.1f}%"></i></div>'
                   f'<div class="rv">{v:g}%{extra}</div></div>')
    return '<div class="rbars">' + "".join(out) + "</div>"


CSS = """<style>
.rbars{margin:14px 0 6px}.rr{display:grid;grid-template-columns:minmax(0,46%) 1fr auto;gap:10px;align-items:center;margin:7px 0;font-size:14px}
.rb{background:var(--border);border-radius:4px;height:10px;overflow:hidden}.rb i{display:block;height:100%;background:#fcd34d}
.rv{white-space:nowrap;font-variant-numeric:tabular-nums}.delta{color:var(--muted);font-size:12px}
.kpis{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:12px;margin:18px 0 26px}
.kpis div{background:var(--card);border:1px solid var(--border);border-radius:10px;padding:14px}
.kpis b{display:block;font-size:26px;line-height:1.1}.kpis span{font-size:13px;color:var(--muted)}
.cite li{margin:8px 0}.mnav{display:flex;justify-content:space-between;gap:12px;margin-top:28px;font-size:14px}
@media(max-width:520px){.rr{grid-template-columns:1fr auto}.rr .rb{grid-column:1/-1;order:3}}
</style>"""


def render(s: dict, prev: dict | None, nxt: dict | None) -> dict:
    m = s["month"]
    name = month_name(m)
    url = f"/{slug_for(m)}/"
    n = s["skills_scanned"]
    v = s["verdicts"]
    rules = {r["rule"]: r for r in s["rules"]}
    pr = {r["rule"]: r for r in (prev or {}).get("rules", [])}
    stars = {b["bucket"]: b for b in s["by_stars"]}
    top_star, low_star = stars.get("1,000+ stars"), stars.get("under 100 stars")
    cats = s["by_category"]
    pi = s.get("prompt_injection") or {}
    sp = s.get("supply_chain") or {}
    title = f"Claude Skill Security Report: {name}"
    rp = s["review_or_high_pct"]

    findings = [
        (f"<strong>1 in {round(100 / rp) if rp else 0} skills does something worth checking first.</strong> "
         f"{rp}% of the {n:,} public skills scanned are marked review or high risk; {v['high']} matched high-risk patterns."
         + _delta(s, prev, lambda x: x["review_or_high_pct"])),
        (f"<strong>{s['ships_code_pct']}% ship scripts that run on your machine</strong>, {s['hooks_pct']}% install hooks that run "
         f"automatically and {rules.get('remote-pipe', {}).get('pct', 0)}% include a <code>curl … | sh</code> style install line."),
    ]
    if top_star and low_star:
        findings.append(
            f"<strong>Popular is not the same as safe.</strong> {top_star['review_pct']}% of skills with 1,000+ GitHub stars need "
            f"a review, against {low_star['review_pct']}% of skills under 100 stars. Big skills do more, so they touch more.")
    if pi.get("skills_scanned_with_rules"):
        findings.append(
            f"<strong>Prompt injection: {pi['skills_flagged']} live cases</strong> in the {pi['skills_scanned_with_rules']:,} skills "
            f"checked with the new instruction-text rules; {pi.get('hidden_text_skills', 0)} skills carry invisible characters in "
            f"files the agent reads.")
    if sp:
        findings.append(
            f"<strong>{sp['packages_missing']} MCP packages that skills start have never been published</strong> "
            f"(of {sp['packages_checked']} unpinned packages checked, in {sp['skills_with_missing_package']} skills). "
            f"Anyone could register those names.")

    rule_rows = [(RULE_TEXT.get(r["rule"], r["rule"]), r["pct"],
                  _delta(r, pr.get(r["rule"]), lambda x: x["pct"]) if prev else "")
                 for r in s["rules"] if r["pct"] >= 0.3][:10]
    star_rows = [(b["bucket"].capitalize() + f" ({b['skills']:,})", b["review_pct"], "") for b in s["by_stars"]]
    cat_rows = [(c["category"].replace("-", " ").capitalize() + f" ({c['skills']:,})", c["review_pct"], "") for c in cats]
    notes = "".join(f"<li>{_e(x)}</li>" for x in s.get("notes") or [])

    quotes = [
        ("#findings", f"{rp}% of {n:,} public Claude Code skills scanned in {name} do something worth reviewing before you install them."),
        ("#machine", f"{s['hooks_pct']}% of public Claude Code skills install hooks that run automatically ({name})."),
    ]
    if top_star and low_star:
        quotes.append(("#popular", f"{top_star['review_pct']}% of Claude Code skills with 1,000+ GitHub stars need a safety review, vs "
                                   f"{low_star['review_pct']}% of skills under 100 stars ({name})."))
    cite = "".join(f'<li>&ldquo;{_e(t)}&rdquo; Source: SkillNest.dev, <a href="{url}{a}">{SITE}{url}{a}</a></li>' for a, t in quotes)

    faq = [
        ("Are Claude Code skills safe to install?",
         f"Most are: {round(100 - rp, 1)}% of the {n:,} public skills scanned in {name} showed no risky pattern. "
         f"About {rp}% do something worth reading first, such as installing hooks, piping a remote script into a shell or "
         f"starting an MCP server, and {v['high']} matched high-risk patterns. Check a skill before installing it with the free "
         f"SkillNest.dev safety checker."),
        ("What is prompt injection in a Claude skill?",
         "Text in SKILL.md or another file the agent reads that tries to steer it: telling it to ignore earlier instructions, "
         "posing as a system message, asking it to act without telling you, or to send keys or passwords somewhere. Since "
         "December 2026 the SkillNest.dev scan checks every skill for these patterns."),
        ("How often is this report published?",
         "Monthly. Each month's numbers are frozen when the report is published, so you can cite them; the next report shows what changed."),
        ("Can I use these numbers?",
         "Yes, under CC BY 4.0: quote or chart them with a link to this page."),
    ]
    faq_html = "".join(f"<h3>{_e(q)}</h3><p>{_e(a)}</p>" for q, a in faq)
    nav = '<div class="mnav">' + (f'<a href="/{slug_for(prev["month"])}/">← {_e(month_name(prev["month"]))}</a>' if prev else "<span></span>") \
        + '<a href="/reports/">All reports</a>' \
        + (f'<a href="/{slug_for(nxt["month"])}/">{_e(month_name(nxt["month"]))} →</a>' if nxt else "<span></span>") + "</div>"

    body = f"""{CSS}
<p>Every week SkillNest.dev downloads the public Claude Code and Agent Skills it lists and checks the files each skill would put on your machine: <code>SKILL.md</code>, scripts, hooks and MCP config. This report freezes the numbers for {name} (scan data as of {_e(s['as_of'])}): {n:,} skills and {s['files_scanned']:,} files. {"It compares each number with " + _e(month_name(prev["month"])) + "." if prev else "It is the first monthly edition, so it sets the baseline the next reports compare against."}</p>
<div class="kpis">
<div><b>{n:,}</b><span>skills scanned</span></div>
<div><b>{rp}%</b><span>worth reviewing first</span></div>
<div><b>{v['high']}</b><span>high-risk patterns</span></div>
<div><b>{pi.get('skills_flagged', 0)}</b><span>prompt-injection cases</span></div>
</div>
<h2 id="findings">Key findings</h2>
<ol>{"".join(f"<li>{x}</li>" for x in findings)}</ol>
<h2 id="machine">What skills do on your machine</h2>
<p>Share of scanned skills where the scan found each behaviour. Most are legitimate (a deploy skill has to run commands); they are what to read before you install.</p>
{_bar_rows(rule_rows)}
<h2 id="popular">Popular is not the same as safe</h2>
<p>Share of skills marked review or high risk, by GitHub stars. Stars measure interest, not safety: larger skills ship more scripts and integrations, so they need a closer look, not a pass.</p>
{_bar_rows(star_rows)}
<h2 id="categories">By category</h2>
<p>Categories with at least 100 scanned skills, by share marked review or high risk.</p>
{_bar_rows(cat_rows)}
<h2 id="prompt-injection">Prompt injection in skill instructions</h2>
<p>A skill is text the agent follows, so the instructions themselves can be the attack: telling the model to ignore earlier instructions, posing as a system message, acting without telling you, sending keys to an outside address, or hiding orders in HTML comments. The scan checks every instruction file for these patterns and skips lines that quote them as examples or warnings.</p>
<p>{name}: <strong>{pi.get('skills_flagged', 0)}</strong> skills with a live match out of {pi.get('skills_scanned_with_rules', 0):,} checked; <strong>{pi.get('hidden_text_skills', 0)}</strong> with runs of invisible characters.</p>
{f'<h2 id="supply-chain">MCP supply chain</h2><p>{sp["skills_with_mcp"]:,} skills bundle an MCP server; {sp["skills_with_unpinned_mcp"]} start it from an npm or PyPI package without a pinned version, so every launch runs whatever version is newest. Of the {sp["packages_checked"]} unpinned packages checked on {_e(sp["checked_at"])}, <strong>{sp["packages_missing"]}</strong> had never been published (in {sp["skills_with_missing_package"]} skills). Their names are not listed here: anyone could register them.</p>' if sp else ""}
{f'<h2 id="notes">What we saw this month</h2><ul>{notes}</ul>' if notes else ""}
<h2 id="method">How the numbers are made</h2>
<ul>
<li>Source: the weekly SkillNest.dev scan (<a href="/safety/">results and rules</a>, <a href="https://github.com/skillnest-dev/awesome-safe-claude-skills/blob/main/scripts/scan_safety.py" rel="noopener">open-source scanner</a>). Only files that belong to each skill are read.</li>
<li>It is a pattern scan, not an audit: it can miss well-hidden code and can flag legitimate code. Every finding on a skill page links to the exact line.</li>
<li>Numbers for {name} are frozen in <a href="/data/reports/security-{m}.json">this JSON file</a>.</li>
<li>Check any skill yourself: <a href="/tools/skill-safety-checker/">free skill safety checker</a>.</li>
</ul>
<h2 id="cite">Cite this report</h2>
<p>Free to use under <a href="https://creativecommons.org/licenses/by/4.0/" rel="noopener">CC BY 4.0</a>. Ready-to-quote figures:</p>
<ul class="cite">{cite}</ul>
<h2 id="faq">FAQ</h2>
{faq_html}
{nav}"""
    lede = (f"What {n:,} public Claude Code skills do on your machine, which ones to read before installing, and what "
            f"changed in {name}.")
    description = (f"{name}: {rp}% of {n:,} public Claude Code skills do something worth reviewing first, {v['high']} match "
                   f"high-risk patterns, {pi.get('skills_flagged', 0)} prompt-injection cases. Monthly data, free to cite.")
    return {"slug": slug_for(m), "url": url, "title": title, "lede": lede, "description": description[:300],
            "seo_title": f"Claude Skill Security Report ({name}): {rp}% Need a Review",
            "body": body, "faq": faq, "published": s["as_of"], "month": m}


def build_all(project: Path) -> tuple[list[dict], str]:
    snaps = load(project)
    pages = [render(s, snaps[i - 1] if i else None, snaps[i + 1] if i + 1 < len(snaps) else None) for i, s in enumerate(snaps)]
    rows = "".join(f'<li><a href="{p["url"]}">{_e(p["title"])}</a> <span style="color:var(--muted)">· {_e(p["description"])}</span></li>'
                   for p in reversed(pages))
    index = (f'<p>Every month SkillNest.dev publishes what its weekly scan of public Claude Code skills found: how many do '
             f'something worth reviewing, new risky patterns, prompt injection and MCP supply-chain issues. Numbers are frozen '
             f'per month and free to cite (CC BY 4.0).</p><ul style="margin-left:20px">{rows or "<li>No reports yet.</li>"}</ul>'
             f'<p>Also: <a href="/state-of-agent-skills-2027/">State of Agent Skills 2027</a> (yearly) and the '
             f'<a href="/safety/">live scan results</a>.</p>')
    return pages, index
