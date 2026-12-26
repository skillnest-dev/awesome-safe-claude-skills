"""Data post: `curl | bash` lines inside public Claude Code skills. Numbers come from data/safety.json at
build time, so the post stays in sync with the weekly scan."""
import json
import re
from collections import Counter, defaultdict
from pathlib import Path

SLUG = "curl-bash-in-claude-code-skills"

# What the common installer hosts are, so readers can tell a vendor's own installer from a script in a repo.
HOST_NOTE = {
    "raw.githubusercontent.com": "a file in someone's GitHub repository",
    "github.com": "a file or release on GitHub",
    "astral.sh": "Astral's installer for uv",
    "claude.ai": "Anthropic's Claude Code installer",
    "sh.rustup.rs": "the Rust installer",
    "bun.sh": "the Bun installer",
    "deb.nodesource.com": "the NodeSource Node.js repository",
    "get.docker.com": "Docker's install script",
    "tailscale.com": "the Tailscale installer",
    "opencode.ai": "the OpenCode installer",
    "antigravity.google": "Google's Antigravity installer",
}


def _where(path: str) -> str:
    p = path.lower()
    if p.endswith("skill.md"):
        return "skill"
    if p.endswith(".md"):
        return "docs"
    return "code"


def _stats(project: Path, skills: list[dict]) -> dict:
    sf = json.loads((project / "data" / "safety.json").read_text(encoding="utf-8"))
    names = {s["slug"] for s in skills}
    sc = {k: v for k, v in sf.items() if v.get("verdict") in ("low", "review", "high") and k in names}
    pipes = [(k, f) for k, v in sc.items() for f in v.get("findings") or [] if f.get("rule") == "remote-pipe"]
    where = defaultdict(set)
    for k, f in pipes:
        where[_where(f.get("file", ""))].add(k)
    hosts = Counter()
    refs = Counter()
    for _, f in pipes:
        sn = f.get("snippet", "")
        m = re.search(r"https?://([^/\s\"'|)`]+)", sn)
        if not m:
            continue
        host = m.group(1).lower()
        hosts[host] += 1
        if host == "raw.githubusercontent.com":
            r = re.search(r"raw\.githubusercontent\.com/[^/\s]+/[^/\s]+/([^/\s\"'|)`]+)/", sn)
            ref = r.group(1) if r else ""
            if re.fullmatch(r"[0-9a-f]{40}", ref):
                refs["commit"] += 1
            elif re.match(r"v?\d+\.\d+", ref):
                refs["tag"] += 1
            elif ref in ("main", "master", "HEAD", "develop", "dev"):
                refs["branch"] += 1
            else:
                refs["other"] += 1
    dates = sorted(v.get("scanned_at", "") for v in sc.values() if v.get("scanned_at"))
    return {"n": len(sc) or 1, "skills": len({k for k, _ in pipes}), "lines": len(pipes), "where": where,
            "hosts": hosts, "refs": refs, "sudo": sum(1 for _, f in pipes if "sudo" in f.get("snippet", "").lower()),
            "last": dates[-1] if dates else ""}


def build_post(project: Path, skills: list[dict]) -> dict:
    s = _stats(project, skills)
    n, k = s["n"], s["skills"]
    pct = lambda x, d=n: f"{x / (d or 1) * 100:.0f}%"
    raw = sum(s["refs"].values())
    branch = s["refs"]["branch"]
    docs, skill_md, code = len(s["where"]["docs"]), len(s["where"]["skill"]), len(s["where"]["code"])
    host_rows = "".join(
        f"<tr><td style='text-align:left'><code>{h}</code></td><td>{c:,}</td>"
        f"<td style='text-align:left;white-space:normal'>{HOST_NOTE.get(h, '')}</td></tr>"
        for h, c in s["hosts"].most_common(16) if h in HOST_NOTE)
    html = f"""
<p>A lot of Claude Code skills tell you, or tell Claude, to install something with a one-liner like <code>curl -fsSL https://… | bash</code>. That line downloads a script and runs it immediately, with your permissions, without you ever seeing it. We looked at these lines in the <strong>{n:,} public skills</strong> SkillNest.dev scans to see where those scripts come from and whether they can change after you read them.</p>

<h2>Key findings</h2>
<ul>
<li><strong>{k:,} skills ({pct(k)}) pipe a remote script into a shell</strong>, with at least {s['lines']:,} such lines between them.</li>
<li><strong>At least {skill_md:,} put the line in SKILL.md</strong>, the instructions Claude itself reads and follows. Another {code:,} run it from a script or hook, and {docs:,} have it in their other docs, such as the README.</li>
<li><strong>{raw:,} lines fetch a file straight from a GitHub repository</strong> (<code>raw.githubusercontent.com</code>). <strong>{branch:,} of them ({pct(branch, raw)}) point at a branch</strong> such as <code>main</code>, so the script can change at any time. {s['refs']['tag']:,} point at a version tag and {"none" if not s['refs']['commit'] else f"{s['refs']['commit']:,}"} at a fixed commit.</li>
<li><strong>{s['sudo']:,} lines also run the script with <code>sudo</code></strong>, as administrator.</li>
</ul>

<h2>Why a branch URL matters</h2>
<p>A URL like <code>https://raw.githubusercontent.com/user/repo/main/install.sh</code> serves whatever is on the <code>main</code> branch today. If you read the script last week, you read a different file. The same is true if the repository changes hands or the author's account is taken over: the next person to run the line gets the new script, and nothing in the skill looks different. A URL with a commit hash in place of <code>main</code> always serves the same bytes.</p>
<p>That is the part a one-time review cannot cover. Scanning a skill tells you what the install line points at, not what the script will contain when you run it.</p>

<h2>Where the scripts come from</h2>
<div style="overflow-x:auto"><table class="cmp" style="width:100%;border-collapse:collapse;font-size:14px">
<tr><th style="text-align:left">Host</th><th>Lines</th><th style="text-align:left">What it is</th></tr>{host_rows}</table></div>
<p>A vendor's own installer from its own domain (uv, Rust, Bun, Claude Code itself) is a different kind of trust than a script on a branch of someone's repository. Both run unseen, but the first is an installer the vendor publishes and maintains for all its users; the second is whatever one account has on that branch today.</p>

<h2>Instructions in SKILL.md run differently</h2>
<p>When the line is in a README, a person reads it and decides. When it is in SKILL.md, Claude reads it as an instruction. Depending on your permission settings, Claude may ask before running it, or may not. Either way, the decision now happens in the middle of a task, which is not when most people stop to open a script.</p>

<h2>How to check an install line in 30 seconds</h2>
<ol>
<li>Copy the URL out of the line and open it in your browser. Read the script before you run anything.</li>
<li>Look at the path. <code>/main/</code>, <code>/master/</code> or <code>/HEAD/</code> means it can change later; a 40-character commit hash means it cannot.</li>
<li>Prefer the vendor's documented installer or a package manager (<code>brew</code>, <code>npm</code>, <code>pipx</code>, <code>uv</code>) when the skill only needs a well-known tool.</li>
<li>Paste the skill's GitHub link into the free <a href="/tools/skill-safety-checker/">Claude Skill Safety Checker</a>. It finds these lines and links each one to the exact file and line.</li>
</ol>

<h2>For skill authors</h2>
<ul>
<li>Pin the URL to a commit: replace <code>main</code> with the full commit hash, and update it when you release.</li>
<li>Or publish a release and point at the tagged file, ideally with a checksum the script can verify.</li>
<li>Keep install steps out of SKILL.md when you can: put them in the README, where a person runs them on purpose.</li>
</ul>

<h2>Method and limits</h2>
<p>For each skill we read the files that belong to it (SKILL.md, scripts, hooks, plugin and MCP config, and its docs) and match a pattern for <code>curl</code> or <code>wget</code> piped into <code>sh</code>, <code>bash</code> or <code>zsh</code>, and PowerShell's <code>iwr | iex</code>. The scanner records up to three matching lines per skill, so every count of lines on this page is a minimum. Lines where the URL is in a variable are counted but have no host. This is a pattern scan, not an audit, and an install line is not malicious by itself: most are ordinary installers. Data from the scan of {s['last']}; numbers on this page update with every weekly scan. The scanner is <a href="https://github.com/skillnest-dev/awesome-safe-claude-skills/blob/main/scripts/scan_safety.py" rel="noopener">open source</a>. For every other pattern we check, see the <a href="/blog/claude-code-skills-security-report/">Claude Code skills security report</a>.</p>
"""
    faq = [
        ("Is it safe to run curl | bash from a Claude Code skill?",
         "Only after you have read the script at that URL. The line runs whatever the URL serves at that moment. If the URL points at a branch such as main, the script can change after you read it; a URL pinned to a commit hash cannot."),
        ("How many Claude Code skills use curl | bash?",
         f"In our scan of {n:,} public skills, {k:,} ({pct(k)}) pipe a remote script into a shell somewhere in their files, and at least {skill_md:,} put that line in SKILL.md, where Claude reads it as an instruction."),
        ("How do I tell if an install URL can change?",
         "Look at the path after the repository name. /main/, /master/ or /HEAD/ is a branch and can change at any time. A 40-character commit hash always serves the same file."),
    ]
    return {
        "slug": SLUG,
        "title": f"{pct(branch, raw)} of GitHub-hosted curl | bash scripts in Claude Code skills can change after you read them",
        "seo_title": "curl | bash in Claude Code Skills: What Runs When You Install",
        "description": f"We checked {s['lines']:,}+ curl | bash lines in {n:,} Claude Code skills: {pct(branch, raw)} of GitHub-hosted install scripts point at a branch that can change.",
        "date": "2026-12-25",
        "updated": s["last"] or "2026-12-25",
        "html": html,
        "faq": faq,
    }
