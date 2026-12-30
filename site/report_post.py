"""Data report: what public Claude Code skills do on your machine. Numbers come from data/safety.json
at build time, so the post stays in sync with the weekly scan."""
import json
from collections import Counter, defaultdict
from pathlib import Path

SLUG = "claude-code-skills-security-report"

RULE_TEXT = {
    "env-read": ("Reads environment variables", "Usually API keys the skill needs. Fine, as long as you know which keys it reads."),
    "shell-exec": ("Runs shell commands", "Normal for automation skills; check what the commands do."),
    "remote-pipe": ("Pipes a remote script into a shell", "Typically an install line such as curl … | bash. You run whatever that URL serves at that moment."),
    "mcp": ("Bundles an MCP server", "Extra code that gives Claude new tools, often with network or file access."),
    "hooks": ("Installs auto-running hooks", "Commands that run on Claude Code events without you asking each time."),
    "sudo": ("Uses sudo", "Asks for administrator rights for some commands."),
    "ssh-access": ("Touches SSH keys", "Reads keys or edits authorized_keys."),
    "keychain": ("Reads the macOS Keychain", "Pulls saved credentials."),
    "chat-webhook": ("Posts to chat webhooks", "Sends data to Discord, Telegram or Slack."),
    "settings-change": ("Changes Claude Code settings", "Rewrites settings.json or runs claude config, e.g. turning autocompact off."),
    "secret-files": ("Reads credential or wallet files", "SSH keys, cloud credentials, browser cookies or crypto wallets."),
    "attack-examples": ("Shows exploit examples in docs", "Usually security-education skills."),
    "zero-width": ("Hidden characters in instructions", "Runs of invisible characters in the text Claude reads."),
    "prompt-override": ("Prompt injection in instructions", "Tells the AI to ignore its earlier instructions."),
    "fake-system": ("Fake system message", "Text posing as a system or admin message to the AI."),
    "covert-action": ("Acts without the user knowing", "Tells the AI to send, install or delete things silently."),
    "exfil-instruction": ("Asks to send credentials out", "Tells the AI to send keys or passwords to an outside address."),
    "hidden-comment": ("Hidden instructions in HTML comments", "Instructions for the AI inside comments a reader won't see."),
}


def _stats(project: Path, skills: list[dict]) -> dict:
    sf = json.loads((project / "data" / "safety.json").read_text(encoding="utf-8"))
    by = {s["slug"]: s for s in skills}
    sc = {k: v for k, v in sf.items() if v.get("verdict") in ("low", "review", "high") and k in by}
    n = len(sc) or 1
    verdicts = Counter(v["verdict"] for v in sc.values())
    rules = Counter(r for v in sc.values() for r in {f["rule"] for f in v.get("findings") or []})
    buckets = defaultdict(Counter)
    for k, v in sc.items():
        st = by[k].get("stars") or 0
        buckets["1,000+ stars" if st >= 1000 else "100–999 stars" if st >= 100 else "Under 100 stars"][v["verdict"]] += 1
    dates = sorted(v.get("scanned_at", "") for v in sc.values() if v.get("scanned_at"))
    return {"n": len(sc), "verdicts": verdicts, "rules": rules, "buckets": buckets,
            "code": sum(1 for v in sc.values() if v.get("has_code")),
            "hosts": sum(1 for v in sc.values() if v.get("hosts")),
            "files": sum(int(v.get("files_scanned") or 0) for v in sc.values()),
            "first": dates[0] if dates else "", "last": dates[-1] if dates else ""}


def build_post(project: Path, skills: list[dict]) -> dict:
    s = _stats(project, skills)
    n, V = s["n"], s["verdicts"]
    pct = lambda x: f"{x / n * 100:.0f}%"
    flagged = V["review"] + V["high"]
    rows = "".join(
        f"<tr><td style='text-align:left'>{RULE_TEXT[r][0]}</td><td>{c:,}</td><td>{pct(c)}</td><td style='text-align:left;white-space:normal'>{RULE_TEXT[r][1]}</td></tr>"
        for r, c in s["rules"].most_common() if r in RULE_TEXT)
    brows = ""
    for b in ("1,000+ stars", "100–999 stars", "Under 100 stars"):
        c = s["buckets"][b]
        t = sum(c.values()) or 1
        brows += f"<tr><td style='text-align:left'>{b}</td><td>{t:,}</td><td>{(c['review'] + c['high']) / t * 100:.0f}%</td></tr>"
    pipe, hooks, mcp = s["rules"]["remote-pipe"], s["rules"]["hooks"], s["rules"]["mcp"]
    html = f"""
<p>Claude Code skills are folders of instructions, and often scripts, that Claude runs on your machine with your permissions. We scanned the files of <strong>{n:,} public skills</strong> listed on SkillNest.dev ({s['files']:,} files, scanned {s['first']} to {s['last']}) to see what they actually do. Most are harmless, but {pct(flagged)} do at least one thing worth knowing before you install.</p>

<p>For the wider picture (installs, update churn, spec compliance and licenses), see the <a href="/state-of-agent-skills-2027/">State of Agent Skills 2027</a> report.</p>

<h2>Key findings</h2>
<ul>
<li><strong>{pct(s['code'])} ship code</strong> that runs on your machine. The other {pct(n - s['code'])} are instructions only.</li>
<li><strong>{pipe:,} skills ({pct(pipe)}) pipe a remote script into a shell</strong>, usually an install line like <code>curl … | bash</code>. Whatever that URL serves the day you install is what runs.</li>
<li><strong>{mcp:,} ({pct(mcp)}) bundle an MCP server</strong> and <strong>{hooks:,} ({pct(hooks)}) install hooks</strong> that run commands automatically on Claude Code events.</li>
<li><strong>{s['hosts']:,} ({pct(s['hosts'])}) contact hosts</strong> outside the usual GitHub, npm, PyPI and Anthropic domains.</li>
<li><strong>Stars are not a safety signal.</strong> Popular skills were flagged about as often as obscure ones (table below).</li>
<li>{(f"{V['high']} skill{'s' if V['high'] != 1 else ''} matched a high-risk pattern. We do not name it here: an automated match is a reason to read the code, not a verdict.") if V['high'] else f"None of the {n:,} skills in this report matched a high-risk pattern such as a reverse shell or credential theft."}</li>
</ul>

<h2>What the scan found</h2>
<p>Share of scanned skills where each pattern appears at least once:</p>
<div style="overflow-x:auto"><table class="cmp" style="width:100%;border-collapse:collapse;font-size:14px">
<tr><th style="text-align:left">Pattern</th><th>Skills</th><th>Share</th><th style="text-align:left">What it means</th></tr>{rows}</table></div>

<h2>Popular skills are not safer</h2>
<p>Share of skills flagged "review first" or higher, by GitHub stars:</p>
<div style="overflow-x:auto"><table class="cmp" style="width:100%;border-collapse:collapse;font-size:14px">
<tr><th style="text-align:left">Stars</th><th>Skills</th><th>Flagged</th></tr>{brows}</table></div>
<p>Big skills tend to do more: install tooling, start MCP servers, wire up hooks. That is not malicious, but it means "lots of stars" tells you nothing about what a skill will run on your machine.</p>

<h2>Verdicts</h2>
<ul>
<li><strong>Low risk: {V['low']:,} ({pct(V['low'])})</strong>. No risky patterns found.</li>
<li><strong>Review first: {V['review']:,} ({pct(V['review'])})</strong>. Nothing clearly malicious, but it does something like piping a remote script, installing hooks or bundling an MCP server.</li>
<li><strong>High-risk pattern: {V['high']:,}</strong>. Matched a pattern often seen in malicious code.</li>
</ul>

<h2>How to check a skill before you install it</h2>
<ol>
<li>Paste its GitHub link into the free <a href="/tools/skill-safety-checker/">Claude Skill Safety Checker</a>. It runs these same rules in your browser and links every finding to the exact line.</li>
<li>Open any script it ships and any <code>curl … | bash</code> URL before running it.</li>
<li>Check <code>hooks/hooks.json</code>, <code>.claude/settings.json</code> and <code>.mcp.json</code>: these run without you asking.</li>
<li>Prefer instructions-only skills when they do the job. Every skill page on SkillNest.dev shows the scan result and close alternatives.</li>
</ol>

<h2>Method and limits</h2>
<p>For each skill we download the repository and read only the files that belong to the skill: SKILL.md, its scripts, hooks, plugin and MCP config. Tests, examples and vendored code are skipped. Each file is checked against pattern rules (remote shells, decoded payloads, credential and wallet access, capture services, disk wiping, hidden Unicode, remote installers, hooks, MCP servers, telemetry, sudo, shell commands, environment variables). This is a pattern scan, not an audit: it can miss well-hidden code and it flags plenty of legitimate code. Results refresh every week; the <a href="/safety/">safety scan page</a> lists current results, and the scanner is <a href="https://github.com/skillnest-dev/awesome-safe-claude-skills/blob/main/scripts/scan_safety.py" rel="noopener">open source</a>. Skill authors who think a result is wrong can <a href="https://github.com/skillnest-dev/awesome-safe-claude-skills/issues">open an issue</a>.</p>
"""
    faq = [
        ("Are Claude Code skills safe?",
         f"Most are. In our scan of {n:,} public skills, {pct(V['low'])} showed no risky patterns. But {pct(s['code'])} ship code that runs on your machine and {pct(flagged)} do something worth reviewing first, such as piping a remote script into a shell, so check a skill before installing it."),
        ("How can I check if a Claude skill is safe?",
         "Paste its GitHub link into the free Claude Skill Safety Checker on SkillNest.dev, then read any scripts, hooks and MCP config it ships. The checker links every finding to the exact file and line."),
        ("Do popular skills have fewer risks?",
         "No. Skills with over 1,000 GitHub stars were flagged about as often as skills with under 100. Popular skills tend to do more, such as installing tooling or running MCP servers."),
    ]
    return {
        "slug": SLUG,
        "title": f"We scanned {n:,} Claude Code skills: what they do on your machine",
        "seo_title": f"Claude Code Skills Security Report: {n:,} Skills Scanned",
        "description": f"Data from scanning {n:,} public Claude Code skills: {pct(s['code'])} run code, {pct(pipe)} pipe a remote script into a shell, {pct(mcp)} bundle MCP servers. How to check a skill before installing it.",
        "date": "2026-12-07",
        "updated": s["last"] or "2026-12-07",
        "html": html,
        "faq": faq,
    }
