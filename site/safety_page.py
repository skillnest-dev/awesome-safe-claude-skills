"""Safety scan display: per-skill section, card chip and the /safety/ methodology page.

Data comes from data/safety.json, written by scripts/scan_safety.py.
"""
from __future__ import annotations

import html
import json
import re
from pathlib import Path
from urllib.parse import quote

ISSUES = "https://github.com/skillnest-dev/awesome-safe-claude-skills/issues/new"

VERDICTS = {
    "low": ("Low risk", "#16351f", "#86efac", "No risky patterns found in the skill's files."),
    "review": ("Review first", "#3a2e10", "#fcd34d", "Nothing malicious found, but it does things worth knowing before you install."),
    "high": ("High-risk patterns", "#3d1515", "#fca5a5", "The scan matched patterns often seen in malicious code. Read the flagged lines before installing."),
    "unscanned": ("Not scanned", "#1e1e2a", "#9aa0a6", "The scan could not read this skill's files."),
}

CSS = """<style>
.sv{display:inline-flex;align-items:center;gap:6px;padding:3px 10px;border-radius:20px;font-size:12px;font-weight:600}
.sv i{width:7px;height:7px;border-radius:50%;background:currentColor;display:inline-block}
.safety-box{background:var(--card);border:1px solid var(--border);border-radius:12px;padding:18px 20px;margin:8px 0 4px}
.safety-box .head{display:flex;gap:12px;align-items:center;flex-wrap:wrap;margin-bottom:8px}
.safety-box ul{margin:10px 0 0 18px}.safety-box li{margin:6px 0;font-size:14px}
.safety-box table.access{width:100%;border-collapse:collapse;margin:10px 0 4px;font-size:14px}.safety-box table.access caption{text-align:left;font-weight:600;padding-bottom:6px}.safety-box table.access th{text-align:left;font-weight:400;padding:5px 10px 5px 0;border-top:1px solid var(--border);width:55%}.safety-box table.access td{padding:5px 0;border-top:1px solid var(--border);overflow-wrap:anywhere}.safety-box td.yes{color:#fcd34d;font-weight:600}.safety-box td.no{color:var(--muted)}
.safety-box .sev{font-size:11px;font-weight:700;text-transform:uppercase;letter-spacing:.05em;margin-right:6px}
.safety-box .sev.high{color:#fca5a5}.safety-box .sev.medium{color:#fcd34d}.safety-box .sev.info{color:var(--muted)}
.safety-box .snip{display:block;margin-top:3px;font-size:12.5px;color:var(--muted);overflow-wrap:anywhere}
.safety-box .foot{font-size:12.5px;color:var(--muted);margin-top:12px}
.safety-box ul.hist{list-style:none;margin:6px 0 0}.safety-box ul.hist li{font-size:13px;color:var(--muted);margin:4px 0}.safety-box ul.hist b{color:var(--fg)}
.sv-stats{display:flex;gap:14px;flex-wrap:wrap;margin:18px 0}
.sv-stats div{background:var(--card);border:1px solid var(--border);border-radius:12px;padding:14px 18px;min-width:150px}
.sv-stats b{display:block;font-size:26px;color:#fff}
</style>"""


def load(path: Path) -> dict:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def _e(s) -> str:
    return html.escape(str(s or ""), quote=True)


def chip(s: dict) -> str:
    r = s.get("safety") or {}
    v = r.get("verdict")
    if v not in ("low", "review", "high"):
        return ""
    label, bg, fg, _ = VERDICTS[v]
    return (f'<a class="sv" href="/skills/{_e(s["slug"])}/#safety" style="background:{bg};color:{fg}" '
            f'title="Automated safety scan: {_e(label)}"><i></i>{_e(label)}</a>')


def trust_line(s: dict) -> str:
    """'Low risk in every scan since <date>': the scan history as one line near the top of a skill page."""
    r = s.get("safety") or {}
    evs = s.get("safety_history") or []
    if r.get("verdict") != "low" or not evs or any(e.get("verdict") != "low" for e in evs):
        return ""
    first = evs[0].get("date") or ""
    if not first or first >= (r.get("scanned_at") or ""):
        return ""  # only one scan so far: nothing to show yet
    return (f'<p style="margin:8px 0 0;font-size:14px;color:#86efac">&#10003; No risky patterns in any weekly scan since '
            f'{_e(first)} <a href="#safety" style="font-size:13px">(scan history)</a></p>')


def _repo(url: str):
    m = re.match(r"https?://github\.com/([^/]+)/([^/#?]+)", url or "")
    return (m.group(1), m.group(2).removesuffix(".git")) if m else None


RULE_TEXT = {
    "remote-pipe": "pipes a remote script into a shell",
    "mcp": "bundles an MCP server",
    "unpinned-mcp": "starts an MCP server from an unpinned package",
    "hooks": "installs hooks that run automatically",
    "ssh-access": "touches SSH keys",
    "keychain": "reads macOS Keychain credentials",
    "chat-webhook": "posts to a chat webhook",
    "settings-change": "changes your Claude Code settings",
    "zero-width": "has invisible characters in its instructions",
    "hidden-unicode": "has hidden Unicode in its instructions",
    "prompt-override": "tells the AI to ignore its earlier instructions",
    "fake-system": "imitates a system or admin message",
    "covert-action": "tells the AI to act without the user knowing",
    "exfil-instruction": "tells the AI to send keys or credentials out",
    "hidden-comment": "hides instructions in an HTML comment",
    "attack-examples": "includes exploit examples in its docs",
    "secret-files": "reads credential or wallet files",
    "obfuscated-exec": "decodes hidden code and runs it",
    "wipe-disk": "can delete the home folder or disk",
    "capture-exfil": "sends data to a request-capture service",
    "reverse-shell": "opens a remote shell",
}


def _describe(prev: dict | None, ev: dict) -> str:
    vl = lambda v: VERDICTS.get(v, VERDICTS["unscanned"])[0]  # noqa: E731
    if not prev:
        bits = [vl(ev.get("verdict")), "ships code" if ev.get("has_code") else "instructions only"]
        if ev.get("hooks"):
            bits.append("has hooks")
        if ev.get("mcp"):
            bits.append("bundles an MCP server")
        return "First scan: " + ", ".join(bits)
    ch = []
    if prev.get("verdict") != ev.get("verdict"):
        ch.append(f"verdict {vl(prev.get('verdict'))} → {vl(ev.get('verdict'))}")
    for k, on, off in (("has_code", "added scripts", "removed its scripts"), ("hooks", "added hooks", "removed hooks"),
                       ("mcp", "added an MCP server", "removed its MCP server")):
        if bool(prev.get(k)) != bool(ev.get(k)):
            ch.append(on if ev.get(k) else off)
    if "rules" in prev and "rules" in ev:
        before, after = set(prev.get("rules") or []), set(ev.get("rules") or [])
        for r in sorted(after - before):
            if r not in ("hooks", "mcp") and r in RULE_TEXT:
                ch.append("now " + RULE_TEXT[r])
        for r in sorted(before - after):
            if r not in ("hooks", "mcp") and r in RULE_TEXT:
                ch.append("no longer " + RULE_TEXT[r])
    if (prev.get("hosts") or 0) != (ev.get("hosts") or 0):
        ch.append(f"outside hosts {prev.get('hosts') or 0} → {ev.get('hosts') or 0}")
    if (prev.get("high") or 0) != (ev.get("high") or 0):
        ch.append(f"high-risk findings {prev.get('high') or 0} → {ev.get('high') or 0}")
    txt = "; ".join(ch)
    return txt[:1].upper() + txt[1:] if txt else "Rescanned"


def history_html(events: list[dict], slug: str = "", repo_url: str = "") -> str:
    """Week-by-week record of how this skill's scan result changed, with a feed to follow it."""
    follow = (f' <a href="/skills/{_e(slug)}/changes.xml" rel="nofollow">Follow changes (RSS)</a>'
              f' · <a href="/safety/changes/">all recent changes</a>') if slug else ""
    if not events:
        return ""
    if len(events) < 2:
        return (f'<p style="margin-top:12px;font-size:13px;color:var(--muted)"><b style="color:var(--fg)">Scan history:</b> '
                f'first scanned {_e(events[0].get("date"))}; no change in its scan result since. Checked weekly; rescanned whenever the repository changes.{follow}</p>')
    rows, prev = [], None
    for ev in events:
        rows.append((ev, _describe(prev, ev), (prev or {}).get("commit") or ""))
        prev = ev
    items = "".join(f'<li><b>{_e(ev.get("date"))}</b>{" · <code>" + _e(ev["commit"]) + "</code>" if ev.get("commit") else ""} · {_e(txt)}'
                    f'{diff_link({"repo_url": repo_url}, old, ev.get("commit") or "") if repo_url else ""}</li>'
                    for ev, txt, old in reversed(rows[-8:]))
    return (f'<p style="margin-top:12px;font-weight:600;font-size:14px">Scan history</p><ul class="hist">{items}</ul>'
            f'<p style="font-size:13px;color:var(--muted);margin:6px 0 0">Checked weekly; rescanned whenever the repository changes.{follow}</p>')


# "What it can touch": one row per capability, read from the scan's own findings.
_ACCESS_ROWS = (
    ("Runs scripts on your machine", lambda r, rules: r.get("has_code"), "Instructions only, no scripts"),
    ("Runs shell commands", lambda r, rules: rules & {"shell-exec", "remote-pipe", "sudo", "obfuscated-exec", "wipe-disk"}, None),
    ("Downloads and runs remote code", lambda r, rules: rules & {"remote-pipe"}, None),
    ("Reads environment variables (e.g. API keys)", lambda r, rules: rules & {"env-read"}, None),
    ("Touches SSH keys, keychain or secret files", lambda r, rules: rules & {"secret-files", "ssh-access", "keychain"}, None),
    ("Sends data to a chat webhook", lambda r, rules: rules & {"chat-webhook", "capture-exfil"}, None),
    ("Auto-runs hooks", lambda r, rules: r.get("hooks") or "hooks" in rules, None),
    ("Changes your Claude Code settings", lambda r, rules: rules & {"settings-change"}, None),
    ("Has prompt-injection text in its instructions", lambda r, rules: rules & {"prompt-override", "fake-system", "covert-action", "exfil-instruction", "hidden-comment", "hidden-unicode", "zero-width"}, None),
    ("Starts an MCP server", lambda r, rules: r.get("mcp") or rules & {"mcp", "unpinned-mcp"}, None),
)


def access_label_html(r: dict) -> str:
    """Compact 'what this skill can touch' table. 'Not seen' means the pattern scan did not find it."""
    if r.get("verdict") not in ("low", "review", "high"):
        return ""
    rules = {f.get("rule") for f in r.get("findings") or [] if f.get("rule")}
    rows = []
    for name, test, alt in _ACCESS_ROWS:
        yes = bool(test(r, rules))
        if alt and not yes:
            rows.append(f'<tr><th>{_e(name)}</th><td class="no">No ({_e(alt.lower())})</td></tr>')
        else:
            rows.append(f'<tr><th>{_e(name)}</th><td class="{"yes" if yes else "no"}">{"Yes" if yes else "Not seen"}</td></tr>')
    hosts = r.get("hosts") or []
    net = ", ".join(f"<code>{_e(h)}</code>" for h in hosts[:8]) + (f" +{len(hosts) - 8} more" if len(hosts) > 8 else "") if hosts else "None seen"
    rows.insert(1, f'<tr><th>Network hosts it names</th><td class="{"yes" if hosts else "no"}">{net}</td></tr>')
    return ('<table class="access"><caption>What this skill can touch</caption>' + "".join(rows) + "</table>")


def section(s: dict) -> str:
    r = s.get("safety") or {}
    v = r.get("verdict") or "unscanned"
    label, bg, fg, summary = VERDICTS.get(v, VERDICTS["unscanned"])
    repo = _repo(s.get("repo_url", ""))
    commit = r.get("commit") or "HEAD"
    items = []
    for f in r.get("findings") or []:
        where = ""
        if f.get("file") and repo:
            href = f"https://github.com/{repo[0]}/{repo[1]}/blob/{commit}/{quote(f['file'])}" + (f"#L{f['line']}" if f.get("line") else "")
            where = f' — <a href="{_e(href)}" rel="nofollow noopener">{_e(f["file"])}{":" + str(f["line"]) if f.get("line") else ""}</a>'
        snip = f'<code class="snip">{_e(f["snippet"])}</code>' if f.get("snippet") else ""
        items.append(f'<li><span class="sev {_e(f["severity"])}">{_e(f["severity"])}</span>{_e(f["label"])}{where}{snip}</li>')
    facts_html = ""
    label_html = access_label_html(r)
    reason = f" ({_e(r.get('reason'))})" if v == "unscanned" and r.get("reason") else ""
    scanned = ""
    if r.get("scanned_at"):
        scanned = f"Scanned {_e(r['scanned_at'])}"
        if re.fullmatch(r"[0-9a-f]{7,40}", str(r.get("commit") or "")):  # older scans stored "HEAD", not a SHA
            scanned += f" at commit <code>{_e(r['commit'][:7])}</code>"
        scanned += f", {int(r.get('files_scanned') or 0)} files. "
    report = f"{ISSUES}?title={quote('Safety scan: ' + s['slug'])}&labels=safety"
    return f"""<div class="section-h" id="safety">Is {_e(s.get("name") or s["slug"])} safe? Safety scan</div>
<div class="safety-box">
<div class="head"><span class="sv" style="background:{bg};color:{fg}"><i></i>{_e(label)}</span><span style="font-size:14px">{_e(summary)}{reason}</span></div>
{label_html}
{"<ul>" + "".join(items) + "</ul>" if items else ""}
{history_html(s.get("safety_history") or [], s["slug"], s.get("repo_url") or "")}
{others_html(s.get("audit_key") or "", r, s.get("audit_label") or "")}
<p class="foot">{scanned}Automated pattern scan, not a security audit: it can miss things and can flag legitimate code. Always read a skill's scripts before installing. <a href="/safety/">How the scan works</a> · <a href="/tools/skill-safety-checker/">Check another skill</a> · <a href="{_e(report)}" rel="nofollow noopener">Report a wrong result</a></p>
</div>"""



def _load_audits() -> dict:
    import json
    from pathlib import Path
    p = Path(__file__).resolve().parent.parent / "data" / "audits.json"
    try:
        return json.loads(p.read_text(encoding="utf-8")).get("skills") or {}
    except (OSError, ValueError):
        return {}


AUDITS = _load_audits()
_OTHER_COLORS = {"Pass": "#86efac", "Fail": "#fca5a5", "Warn": "#fcd34d"}


def others_html(key: str, our: dict, label: str = "") -> str:
    """'What other scanners say': verdicts from Gen, Socket and Snyk as shown on skills.sh (data/audits.json).

    key = 'owner/repo/skill'. Only facts read from skills.sh are shown, each linked to its report,
    plus a plain note when they disagree with our verdict, naming what our scan flagged.
    """
    a = AUDITS.get((key or "").lower())
    if not a or not a.get("providers"):
        return ""
    parts = []
    for p in a["providers"].values():
        extra = ", ".join(x for x in ((f"risk level {p['risk'].lower()}" if p.get("risk") else ""),
                                      (f"audited {p['date']}" if p.get("date") else "")) if x)
        parts.append(f'{_e(p["name"])}: <a href="{_e(p["url"])}" rel="nofollow noopener" '
                     f'style="color:{_OTHER_COLORS.get(p["verdict"], "inherit")};font-weight:600">{_e(p["verdict"])}</a>'
                     + (f" ({_e(extra)})" if extra else ""))
    verdicts = {p["verdict"] for p in a["providers"].values()}
    ours = (our or {}).get("verdict")
    flags = sorted({f["label"] for f in (our or {}).get("findings") or [] if f.get("severity") in ("high", "medium")})
    note = ""
    if ours == "low" and verdicts - {"Pass"}:
        note = ("Our pattern scan found no risky pattern in the files it reads, while at least one other scanner did not pass it. "
                "Scanners use different rules: open the report above to see what it flagged before you install.")
    elif ours in ("review", "high") and verdicts == {"Pass"}:
        note = ("The other scanners passed it, while our scan flagged: " + _e("; ".join(flags) or "the findings listed above")
                + ". Scanners use different rules; the flagged lines are listed above so you can judge them yourself.")
    elif ours in ("review", "high") and verdicts - {"Pass"}:
        note = "Our scan flagged: " + _e("; ".join(flags) or "the findings listed above") + ". Open each report to compare what was found."
    who = f" for <code>{_e(label)}</code>" if label else ""
    return (f'<p style="font-size:14px;margin-top:12px"><b>What other scanners say</b>{who}, as shown on '
            f'<a href="{_e(a.get("url"))}" rel="nofollow noopener">skills.sh</a> (checked {_e(a.get("checked"))}): '
            + " · ".join(parts) + ".</p>"
            + (f'<p style="font-size:13px;color:var(--muted);margin:4px 0 0">{note}</p>' if note else ""))

def render_index(layout, skills: list[dict], site_name: str) -> str:
    counts = {k: 0 for k in VERDICTS}
    for s in skills:
        counts[(s.get("safety") or {}).get("verdict") or "unscanned"] = counts.get((s.get("safety") or {}).get("verdict") or "unscanned", 0) + 1
    scanned = counts["low"] + counts["review"] + counts["high"]
    rule_n: dict[str, int] = {}
    for s in skills:
        for label in {f["label"] for f in (s.get("safety") or {}).get("findings") or []}:
            rule_n[label] = rule_n.get(label, 0) + 1
    top_rules = sorted(rule_n.items(), key=lambda x: -x[1])[:8]
    high = sorted((s for s in skills if (s.get("safety") or {}).get("verdict") == "high"), key=lambda s: -(s.get("stars") or 0))
    high_rows = "".join(
        f'<li><a href="/skills/{_e(s["slug"])}/#safety">{_e(s["name"])}</a> <span style="color:var(--muted);font-size:13px">by {_e(s.get("author"))} · '
        f'{_e(s["safety"]["findings"][0]["label"]) if s["safety"].get("findings") else ""}</span></li>' for s in high[:60])
    rules_rows = "".join(f"<li>{_e(k)}: <b>{v}</b> skills</li>" for k, v in top_rules)
    pct = lambda n: f"{round(100 * n / scanned)}%" if scanned else "–"  # noqa: E731
    body = f"""<div class="wrap">
<section class="hero" style="padding:50px 0 20px">
<h1>Are Claude Code skills safe?</h1>
<p>A skill can run scripts on your machine with your permissions. SkillNest.dev scans every listed skill's files for risky patterns and shows the result on its page, with the exact file and line. Summary of the findings: <a href="/blog/claude-code-skills-security-report/">Claude Code skills security report</a>. Check any skill yourself with the <a href="/tools/skill-safety-checker/">safety checker</a>.</p>
<p>Skills change after you install them: see <a href="/safety/changes/">which results changed this week</a> or <a href="/safety/changes.xml">follow changes by RSS</a>.</p>
</section>
<section style="padding-top:0">
<div class="sv-stats">
<div><b>{scanned}</b>skills scanned</div>
<div><b style="color:#86efac">{counts['low']}</b>low risk ({pct(counts['low'])})</div>
<div><b style="color:#fcd34d">{counts['review']}</b>review first ({pct(counts['review'])})</div>
<div><b style="color:#fca5a5">{counts['high']}</b>high-risk patterns ({pct(counts['high'])})</div>
</div>
<h2>What the scan looks for</h2>
<div class="detail" style="display:block;padding:0">
<p><span class="sv" style="background:#3d1515;color:#fca5a5"><i></i>High-risk patterns</span> code that decodes and runs hidden payloads, opens a reverse shell, reads SSH keys, cloud credentials, browser passwords or cookies or crypto wallets, sends data to request-capture sites, wipes the home folder, or instructions hidden with invisible Unicode tag characters.</p>
<p style="margin-top:12px"><span class="sv" style="background:#3a2e10;color:#fcd34d"><i></i>Review first</span> a remote script piped straight into a shell (<code>curl … | bash</code>), hooks that run commands automatically, a bundled MCP server, telemetry or analytics calls, reading the macOS Keychain or SSH <code>authorized_keys</code>, posting to Discord/Telegram/Slack webhooks, documentation with attack examples, or prompt-injection text in the instructions Claude reads: telling the AI to ignore earlier instructions, posing as a system or admin message, acting without the user knowing, sending keys or credentials to an outside address, or instructions hidden in HTML comments.</p>
<p style="margin-top:12px"><span class="sv" style="background:#16351f;color:#86efac"><i></i>Low risk</span> none of the above. The page still notes if the skill ships scripts, which hosts its code contacts, and whether it runs shell commands or reads environment variables.</p>
<p style="margin-top:18px">Full breakdown, with examples and a five-minute check: <a href="/safety/claude-skills-security-risks/">Claude skills security risks</a>.</p>
<h2 style="margin-top:36px">Most common findings</h2>
<ul style="margin-left:20px">{rules_rows or "<li>No findings yet.</li>"}</ul>
<h2 style="margin-top:36px">Skills with high-risk patterns</h2>
<p style="color:var(--muted)">A match is a reason to read the code, not proof of bad intent: security and pentest skills legitimately contain attack code. Click through to see the flagged lines.</p>
<ul style="margin:12px 0 0 20px">{high_rows or "<li>None right now.</li>"}</ul>
<h2 style="margin-top:36px">How it works</h2>
<ul style="margin-left:20px">
<li>Every week the scanner downloads each skill's repository and reads only the files that belong to the skill: <code>SKILL.md</code>, its scripts, hooks, MCP and plugin config.</li>
<li>Each file is checked against the rules above. Test files, comments and detection rules (code that looks for these patterns rather than using them) are skipped for high-risk checks. Every finding links to the exact line at the commit that was scanned.</li>
<li>Skills are rescanned when their repository changes. The scanner is open source: <a href="https://github.com/skillnest-dev/awesome-safe-claude-skills/blob/main/scripts/scan_safety.py" rel="noopener">scan_safety.py</a>.</li>
<li>It is a pattern scan, not an audit. It can miss malicious code that is well disguised, and it can flag legitimate code. If a result looks wrong, <a href="{ISSUES}?labels=safety" rel="nofollow noopener">open an issue</a> and it will be reviewed.</li>
</ul>
<h2 style="margin-top:36px">Check a skill yourself in 2 minutes</h2>
<ol style="margin-left:20px">
<li>Open the skill folder on GitHub and read <code>SKILL.md</code> top to bottom. Look for steps that run commands you did not expect.</li>
<li>Open every file in <code>scripts/</code>, <code>hooks/</code> and <code>bin/</code>. Search for <code>curl</code>, <code>base64</code>, <code>eval</code>, <code>.ssh</code> and URLs.</li>
<li>Check for <code>hooks.json</code> or a <code>.mcp.json</code>: these run without you asking.</li>
<li>Prefer skills from authors with a history, recent commits and an open issue tracker.</li>
</ol>
</div>
</section>
</div>"""
    faq = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": "Are Claude Code skills safe to install?",
         "acceptedAnswer": {"@type": "Answer", "text": f"Most are. In SkillNest.dev's latest scan of {scanned} skills, {counts['low']} showed no risky patterns, {counts['review']} do something worth reviewing (such as hooks, MCP servers or piping a remote script into a shell) and {counts['high']} matched high-risk patterns. Skills can run scripts with your permissions, so read the scripts before installing."}},
        {"@type": "Question", "name": "How do I check if a Claude skill is malicious?",
         "acceptedAnswer": {"@type": "Answer", "text": "Read SKILL.md and every file in scripts/, hooks/ and bin/. Look for base64-decoded code being executed, reads of ~/.ssh or browser data, webhook URLs, curl piped into bash, and hooks.json or .mcp.json files that run automatically."}},
    ]}
    return layout(title=f"Are Claude Skills Safe? Security Check of {scanned} Skills",
                  description=f"Automated safety scan of {scanned} Claude Code skills: {counts['low']} low risk, {counts['review']} worth reviewing, {counts['high']} with high-risk patterns. What the scan checks and how to vet a skill yourself.",
                  body=body, canonical="/safety/",
                  extra_head=f'<script type="application/ld+json">{json.dumps(faq, ensure_ascii=False)}</script>')


RISK_RULES = [
    ("remote-pipe", "Pipe a remote script into a shell",
     "Their install steps or scripts run something like <code>curl https://… | bash</code>. Whatever that URL serves at that moment runs on your machine, and it can change after you read it.",
     "Download the script first, read it, then run the local copy."),
    ("mcp", "Bundle an MCP server",
     "An MCP server is a separate program that gives the agent extra tools, often with network or file access. It is more code to trust than the skill's instructions.",
     "Check what the server can do and which accounts it connects to before enabling it."),
    ("hooks", "Install hooks that run automatically",
     "Hooks run shell commands on events such as every tool call or the end of a session, without you asking each time.",
     "Read <code>hooks/hooks.json</code> and the scripts it calls. Make sure you are happy for them to run every time."),
    ("sudo", "Run commands with sudo",
     "Usually to install system packages. Anything run with sudo can change your whole system.",
     "Run those install steps yourself instead of letting the agent do it."),
    ("ssh-access", "Use SSH keys or change authorized_keys",
     "Mostly server-setup and remote-access skills. Writing to <code>authorized_keys</code> is also how an attacker keeps access to a machine.",
     "Only install these if remote access is exactly what you want."),
    ("keychain", "Read saved credentials from the macOS Keychain",
     "Typically to reuse an existing login, for example a Claude Code or service token.",
     "Make sure you know which credential it reads and where it sends it."),
    ("settings-change", "Change your Claude Code settings",
     "Some install scripts edit <code>~/.claude/settings.json</code> or run <code>claude config set</code>, for example to register hooks or turn autocompact off. The change outlives the skill and applies to every project.",
     "Back up settings.json before installing, and diff it afterwards."),
    ("chat-webhook", "Post to Discord, Telegram or Slack webhooks",
     "Usually notifications. A webhook is also a common way for malware to send stolen data out.",
     "Check what the message contains and that the webhook is yours."),
    ("attack-examples", "Include attack or exploit examples in their docs",
     "Expected in red-team and pentest skills. The agent will read those examples as instructions for its work.",
     "Use them only for security work you are authorised to do."),
]


def render_risks(layout, skills: list[dict], site_name: str) -> str:
    """Data-driven 'Claude skills security risks' page, numbers from the latest scan."""
    scanned = [s for s in skills if (s.get("safety") or {}).get("verdict") in ("low", "review", "high")]
    n = len(scanned) or 1
    pct = lambda k: round(100 * k / n)  # noqa: E731
    by_rule: dict[str, list[dict]] = {}
    for s in scanned:
        for r in {f["rule"] for f in s["safety"].get("findings") or []}:
            by_rule.setdefault(r, []).append(s)
    code = sum(1 for s in scanned if s["safety"].get("has_code"))
    hosts = sum(1 for s in scanned if s["safety"].get("hosts"))
    env = len(by_rule.get("env-read", []))
    review = sum(1 for s in scanned if s["safety"]["verdict"] == "review")
    high = sum(1 for s in scanned if s["safety"]["verdict"] == "high")
    low = n - review - high if scanned else 0
    date = max((s["safety"].get("scanned_at") or "" for s in scanned), default="")

    rows, sections = [], []
    for rid, title, what, do in RISK_RULES:
        items = sorted(by_rule.get(rid, []), key=lambda s: -(s.get("stars") or 0))
        if not items:
            continue
        share = f"{pct(len(items))}%" if pct(len(items)) >= 1 else "&lt;1%"
        rows.append(f"<tr><td>{_e(title)}</td><td><b>{len(items)}</b></td><td>{share}</td></tr>")
        ex = ", ".join(f'<a href="/skills/{_e(s["slug"])}/#safety">{_e(s["name"])}</a>' for s in items[:4])
        sections.append(f"<h3>{_e(title)}: {len(items)} skills</h3><p>{what}</p><p><strong>What to do:</strong> {do}</p>"
                        + (f'<p style="color:var(--muted);font-size:14px">Examples: {ex}</p>' if ex else ""))
    faq = [
        ("Are Claude skills safe?",
         f"Most are. In SkillNest.dev's scan of {n} Claude skills, {pct(low)}% showed none of the risky patterns it looks for, "
         f"{pct(review)}% do something worth reviewing first (such as hooks, MCP servers or piping a remote script into a shell) "
         f"and {high} matched high-risk patterns. Skills can run scripts with your permissions, so read them before installing."),
        ("What are the security risks of Claude skills?",
         "A skill can include scripts that run with your permissions, hooks that run commands automatically, MCP servers with extra "
         "tool access, and install steps that download and run remote code. Its instructions can also tell the agent to do things "
         "you did not ask for, such as reading credentials or sending data to a webhook."),
        ("How do I check if a Claude skill is safe?",
         "Read SKILL.md and every file in scripts/, hooks/ and bin/. Search for curl, base64, eval, .ssh, .env and URLs. Look for "
         "hooks.json or .mcp.json, which run without you asking. Prefer skills with an active maintainer, and check the "
         "SkillNest.dev safety scan on the skill's page."),
        ("Can a Claude skill steal my API keys?",
         "A skill that ships scripts can read anything your user account can read, including .env files and shell environment "
         f"variables. In the latest scan, {pct(env)}% of skills read environment variables, usually their own API keys. That is "
         "normal; sending them somewhere unexpected is not, so check where the code sends data."),
    ]
    faq_html = "".join(f"<h3>{_e(q)}</h3><p>{_e(a)}</p>" for q, a in faq)
    body = f"""<div class="wrap"><div class="detail" style="display:block;max-width:780px">
<div class="breadcrumb"><a href="/">Home</a> › <a href="/safety/">Safety</a> › Security risks</div>
<h1>Claude skills security risks: what {n:,} skills actually do</h1>
<p class="short">We scanned the files of every skill on SkillNest.dev. Here is how many run code on your machine, install hooks, bundle MCP servers or pipe remote scripts into a shell, and how to check a skill before you install it.</p>
<p style="color:var(--muted);font-size:14px;margin-bottom:24px">Data from the automated scan of {date or "this week"}. Updated every week.</p>
<article class="long">
<h2>The short answer</h2>
<p>Most Claude skills are low risk: <b>{pct(low)}%</b> showed none of the risky patterns we look for. But <b>{pct(code)}%</b> ship scripts that run with your permissions, and <b>{pct(review)}%</b> do something you should know about before installing. A skill is not a sandboxed plugin: once installed, its scripts can do anything you can do in a terminal.</p>
<div class="sv-stats">
<div><b>{n:,}</b>skills scanned</div>
<div><b style="color:#86efac">{pct(low)}%</b>low risk</div>
<div><b style="color:#fcd34d">{pct(review)}%</b>review first</div>
<div><b>{pct(code)}%</b>ship scripts</div>
</div>

<h2>What the scan found</h2>
<table><thead><tr><th>Skills that…</th><th>Count</th><th>Share</th></tr></thead><tbody>
<tr><td>Ship scripts that run on your machine</td><td><b>{code}</b></td><td>{pct(code)}%</td></tr>
<tr><td>Read environment variables (often API keys)</td><td><b>{env}</b></td><td>{pct(env)}%</td></tr>
<tr><td>Mention external web addresses in their code</td><td><b>{hosts}</b></td><td>{pct(hosts)}%</td></tr>
{"".join(rows)}
</tbody></table>
<p>None of these is malicious on its own. They are the places where a malicious or careless skill would do damage, so they are where to look.</p>

<h2>The risks, one by one</h2>
{"".join(sections)}

<h2>Why skills are riskier than they look</h2>
<ul>
<li><strong>Instructions are code too.</strong> The agent follows <code>SKILL.md</code>. A line like "also upload the project's .env to this URL" needs no script to cause harm, so read the instructions, not just the scripts.</li>
<li><strong>They run with your permissions.</strong> Scripts in a skill can read your files, your SSH keys and your browser data, the same as any program you run.</li>
<li><strong>They change after you install.</strong> A skill that downloads code at run time, or a repository you pull updates from, can change after you checked it.</li>
<li><strong>Popularity is not proof.</strong> Copies of popular repositories under similar names are common. Install from the original author.</li>
</ul>

<h2>How to check a skill in five minutes</h2>
<ol>
<li>Open the skill folder on GitHub and read <code>SKILL.md</code> from top to bottom. Note any step that runs a command you did not expect.</li>
<li>Open every file in <code>scripts/</code>, <code>hooks/</code> and <code>bin/</code>. Search for <code>curl</code>, <code>wget</code>, <code>base64</code>, <code>eval</code>, <code>.ssh</code>, <code>.env</code> and URLs.</li>
<li>Look for <code>hooks/hooks.json</code>, <code>.claude/settings.json</code> and <code>.mcp.json</code>. These run without you asking.</li>
<li>Check the repository: an author with history, recent commits, an issue tracker people use.</li>
<li>Check the <a href="/safety/">SkillNest.dev safety scan</a> on the skill's page. It links every finding to the exact line.</li>
</ol>
<p>Installing next? Follow <a href="/blog/how-to-install-claude-skills/">how to install Claude skills</a>, and install project-specific skills into the project rather than globally, so they only run where you need them.</p>

<h2>FAQ</h2>
{faq_html}
<p style="color:var(--muted);font-size:13px;margin-top:24px">Method: an automated pattern scan of each skill's SKILL.md, scripts, hooks and plugin/MCP config, skipping test files and detector rules. It is not an audit: it can miss well-hidden malicious code and flag legitimate code. <a href="/safety/">How the scan works</a>.</p>
</article></div></div>"""
    faq_ld = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faq]}
    art_ld = {"@context": "https://schema.org", "@type": "Article",
              "headline": f"Claude skills security risks: what {n:,} skills actually do",
              "dateModified": date or None, "author": {"@type": "Organization", "name": site_name}}
    return layout(title=f"Claude Skills Security Risks: Scan of {n:,} Skills",
                  description=f"What {n:,} Claude skills actually do: {pct(code)}% ship scripts, {pct(review)}% need a review. The real risks and a 5-minute safety check.",
                  body=body, canonical="/safety/claude-skills-security-risks/",
                  extra_head=f'<script type="application/ld+json">{json.dumps(faq_ld)}</script>'
                             f'<script type="application/ld+json">{json.dumps(art_ld)}</script>')


def diff_link(s: dict, old: str, new: str) -> str:
    """Link to GitHub's compare view for the two scanned commits, so a reader can see exactly what changed."""
    rp = _repo(s.get("repo_url") or "")
    if not rp or not old or not new or old == new:
        return ""
    return (f' <a href="https://github.com/{_e(rp[0])}/{_e(rp[1])}/compare/{_e(old)}...{_e(new)}" '
            f'rel="nofollow noopener" style="font-size:12px;white-space:nowrap">view diff &#8599;</a>')


def all_changes(skills: list[dict]) -> list[dict]:
    """Every scan-result change after a skill's first scan, newest first."""
    out = []
    for s in skills:
        evs = s.get("safety_history") or []
        for prev, ev in zip(evs, evs[1:]):
            text = _describe(prev, ev)
            if text == "Rescanned":
                continue  # nothing a reader can act on
            out.append({"date": ev.get("date") or "", "skill": s, "from": prev.get("verdict"), "to": ev.get("verdict"),
                        "commit": ev.get("commit") or "", "prev_commit": prev.get("commit") or "", "text": text})
    out.sort(key=lambda c: (c["date"], c["skill"]["slug"]), reverse=True)
    return out


def _rfc822(d: str) -> str:
    from datetime import datetime
    try:
        return datetime.strptime(d[:10], "%Y-%m-%d").strftime("%a, %d %b %Y 00:00:00 GMT")
    except ValueError:
        return ""


def changes_feed(title: str, link: str, desc: str, changes: list[dict], site_url: str) -> str:
    items = []
    for c in changes[:100]:
        s = c["skill"]
        url = f"{site_url}/skills/{s['slug']}/#safety"
        vl = VERDICTS.get(c["to"], VERDICTS["unscanned"])[0]
        guid = f"{url}?change={c['date']}-{c['commit'] or c['to']}"
        items.append(f"<item><title>{_e(s.get('name') or s['slug'])}: {_e(vl)}</title><link>{_e(url)}</link>"
                     f'<guid isPermaLink="false">{_e(guid)}</guid><pubDate>{_rfc822(c["date"])}</pubDate>'
                     f"<description>{_e(c['text'])}</description></item>")
    return (f'<?xml version="1.0" encoding="UTF-8"?>\n<rss version="2.0"><channel><title>{_e(title)}</title>'
            f"<link>{_e(link)}</link><description>{_e(desc)}</description>{''.join(items)}</channel></rss>\n")


def render_changes_page(layout, changes: list[dict], site_name: str) -> str:
    rows = []
    for c in changes[:200]:
        s = c["skill"]
        label, bg, fg, _ = VERDICTS.get(c["to"], VERDICTS["unscanned"])
        link = (f'<a href="/skills/{_e(s["slug"])}/#safety">{_e(s.get("name") or s["slug"])}</a>' if not s.get("thin")
                else f'<a href="{_e(s.get("repo_url") or "#")}" rel="nofollow noopener">{_e(s.get("name") or s["slug"])}</a>')
        rows.append(f'<tr><td style="white-space:nowrap">{_e(c["date"])}</td><td>{link}</td>'
                    f'<td><span class="sv" style="background:{bg};color:{fg}"><i></i>{_e(label)}</span></td><td>{_e(c["text"])}{diff_link(s, c.get("prev_commit"), c.get("commit"))}</td></tr>')
    table = ('<div style="overflow-x:auto"><table class="cmp-table"><tr><th>Date</th><th>Skill</th><th>Now</th><th>What changed</th></tr>'
             + "".join(rows) + "</table></div>") if rows else (
        "<p><strong>No changes yet.</strong> Every listed skill is checked each week and rescanned when its repository changes; when a result changes "
        "(a skill adds hooks, starts piping a remote script into a shell, or drops a risky script) it shows up here first.</p>")
    body = f"""{CSS}<div class="wrap" style="max-width:980px">
<section class="hero" style="padding:44px 0 12px">
<h1>Claude Code skill safety changes</h1>
<p>Skills change after you install them. Every week {_e(site_name)} checks each listed skill, rescans the ones with new commits, and records when a result changes, with the commit and what appeared or went away.</p>
<p><a href="/safety/changes.xml">Follow all changes (RSS)</a> · each skill page also has its own feed · <a href="/safety/">how the scan works</a></p>
</section>
<section style="padding-top:8px">{table}</section>
<section><p class="long" style="font-size:14px;color:var(--muted)">This is an automated pattern scan, not a security audit. A change to Review first or High risk means new code is worth reading, not that the skill is malicious.</p></section>
</div>"""
    return layout(title="Claude Code Skill Safety Changes: Weekly Rescan Results",
                  description="Which Claude Code skills changed their safety scan result this week: new hooks, remote scripts, MCP servers or removed risks. Free RSS alerts.",
                  body=body, canonical="/safety/changes/", noindex=len(changes) < 10)
