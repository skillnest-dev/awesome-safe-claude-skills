"""Data post: where SkillNest.dev's scan and the three auditors skills.sh shows (Gen Agent Trust Hub, Socket,
Snyk) agree and disagree on the same skills. Built from data/safety.json and data/audits.json at build
time; returns None until enough skills have results from both, so no page with thin numbers is published."""
import json
from collections import Counter
from pathlib import Path

SLUG = "claude-skill-scanners-disagree"
MIN_SKILLS = 40
PROV = {"agent-trust-hub": "Gen Agent Trust Hub", "socket": "Socket", "snyk": "Snyk"}


def _rows(project: Path, skills: list[dict]):
    p = project / "data" / "audits.json"
    if not p.exists():
        return [], ""
    au = json.loads(p.read_text(encoding="utf-8"))
    table = au.get("skills") or {}
    rows = []
    for s in skills:
        k = s.get("audit_key")
        v = (s.get("safety") or {}).get("verdict")
        a = table.get(k) if k else None
        if not a or v not in ("low", "review", "high"):
            continue
        pv = {pk: (x.get("verdict") or "").lower() for pk, x in (a.get("providers") or {}).items() if x.get("verdict")}
        if len(pv) < 2:
            continue
        rows.append((s, v, pv, int(a.get("installs") or 0)))
    return rows, au.get("updated") or ""


def build_post(project: Path, skills: list[dict]):
    rows, updated = _rows(project, skills)
    n = len(rows)
    if n < MIN_SKILLS:
        return None
    pct = lambda x, d=n: f"{x / (d or 1) * 100:.0f}%"
    sn_flag = lambda v: v in ("review", "high")
    other_flag = lambda pv: any(x in ("fail", "warn") for x in pv.values())
    both_clean = sum(1 for _, v, pv, _ in rows if not sn_flag(v) and not other_flag(pv))
    both_flag = sum(1 for _, v, pv, _ in rows if sn_flag(v) and other_flag(pv))
    only_sn = [r for r in rows if sn_flag(r[1]) and not other_flag(r[2])]
    only_other = [r for r in rows if not sn_flag(r[1]) and other_flag(r[2])]
    split = sum(1 for _, _, pv, _ in rows if len(set(pv.values())) > 1)
    prov_stats = []
    for pk, name in PROV.items():
        got = [pv[pk] for _, _, pv, _ in rows if pk in pv]
        if got:
            c = Counter(got)
            prov_stats.append((name, len(got), c.get("pass", 0), c.get("warn", 0), c.get("fail", 0)))
    prov_rows = "".join(
        f"<tr><td style='text-align:left'>{name}</td><td>{tot:,}</td><td>{pct(p_, tot)}</td><td>{pct(w, tot)}</td><td>{pct(f, tot)}</td></tr>"
        for name, tot, p_, w, f in prov_stats)
    sn = Counter(v for _, v, _, _ in rows)

    def ex(lst):
        lst = sorted(lst, key=lambda r: -r[3])[:6]
        return "".join(
            f'<li><a href="/skills/{r[0]["slug"]}/">{r[0].get("name") or r[0]["slug"]}</a>: SkillNest.dev '
            f'<strong>{ {"low": "Low risk", "review": "Review first", "high": "High-risk patterns"}[r[1]] }</strong>; '
            + ", ".join(f"{PROV.get(k, k)} {v.title()}" for k, v in sorted(r[2].items())) + "</li>" for r in lst)

    html = f"""
<p>Four automated scanners now look at the same public agent skills: SkillNest.dev's own pattern scan, and the three auditors whose results skills.sh shows on every skill page (Gen Agent Trust Hub, Socket and Snyk). We matched <strong>{n:,} skills</strong> that have a result from SkillNest.dev and from at least two of the other three, to see how often they agree.</p>

<h2>Key findings</h2>
<ul>
<li><strong>{pct(both_clean + both_flag)} of the time the scanners agree</strong>: {both_clean:,} skills look clean to everyone and {both_flag:,} are flagged by SkillNest.dev and at least one other auditor.</li>
<li><strong>{len(only_sn):,} skills ({pct(len(only_sn))}) are flagged by SkillNest.dev but pass every other auditor.</strong> SkillNest.dev's Review first comes from concrete patterns such as install lines, hooks or MCP servers: things worth knowing before you install, not proof of anything malicious.</li>
<li><strong>{len(only_other):,} skills ({pct(len(only_other))}) look clean to SkillNest.dev but get a Warn or Fail elsewhere</strong>, which can come from checks a pattern scan does not make, such as how instructions handle credentials or outside content.</li>
<li><strong>The other three disagree with each other on {split:,} skills ({pct(split)})</strong>: one says Pass while another says Warn or Fail.</li>
</ul>

<h2>How often each auditor passes a skill</h2>
<div style="overflow-x:auto"><table class="cmp" style="width:100%;border-collapse:collapse;font-size:14px">
<tr><th style="text-align:left">Auditor</th><th>Skills</th><th>Pass</th><th>Warn</th><th>Fail</th></tr>{prov_rows}
<tr><td style='text-align:left'>SkillNest.dev</td><td>{n:,}</td><td>{pct(sn.get('low', 0))} Low risk</td><td>{pct(sn.get('review', 0))} Review first</td><td>{pct(sn.get('high', 0))} High-risk</td></tr></table></div>

<h2>Why scanners disagree</h2>
<p>They look for different things. SkillNest.dev's scan reads the files that belong to a skill and records concrete patterns: a remote script piped into a shell, hooks that run on their own, a bundled MCP server, credential or wallet access, hidden characters. Every finding points to a file and line. The skills.sh auditors add judgment calls a pattern scan does not make, such as whether instructions handle credentials safely or expose the agent to third-party content. Neither view is complete on its own, which is why it is worth reading more than one.</p>

<h2>Flagged by SkillNest.dev only (most installed)</h2>
<ul>{ex(only_sn)}</ul>
<h2>Flagged by other auditors only (most installed)</h2>
<ul>{ex(only_other)}</ul>

<h2>What to do with two different answers</h2>
<ol>
<li>Treat any Warn, Fail or Review first as a reason to read, not a verdict. Open the flagged file and line.</li>
<li>Check what the skill runs on its own: hooks, MCP config and install lines. These run without you asking each time.</li>
<li>Paste the repo into the free <a href="/tools/skill-safety-checker/">Skill Safety Checker</a> for the latest code, since any scan is only as fresh as the commit it read.</li>
</ol>

<h2>Method and limits</h2>
<p>SkillNest.dev results come from our weekly scan (daily for recently updated repos); the other three are read from each skill's public page on skills.sh{f", last read {updated}" if updated else ""}. A skill is counted only when both sides cover the same skill folder and at least two of the three auditors have a result. Warn and Fail count as flagged; Review first and High-risk patterns count as flagged for SkillNest.dev. Every scanner here is automated and can be wrong in both directions. Numbers update with each scan.</p>
"""
    faq = [
        ("Do Claude skill security scanners agree?",
         f"Mostly. Across {n:,} skills with results from SkillNest.dev and at least two skills.sh auditors, they agreed on {pct(both_clean + both_flag)}. The rest were flagged by one side only."),
        ("Which scanner should I trust for a Claude skill?",
         "None on its own. Each checks different things. Read any Warn, Fail or Review first finding, and check hooks, MCP config and install lines yourself before installing."),
    ]
    return {
        "slug": SLUG,
        "title": f"Claude skill scanners disagree on {pct(len(only_sn) + len(only_other))} of skills: SkillNest.dev vs Gen, Socket and Snyk",
        "seo_title": "Do Claude Skill Scanners Agree? SkillNest.dev vs Snyk, Socket, Gen",
        "description": f"We compared SkillNest.dev's scan with Gen Agent Trust Hub, Socket and Snyk on {n:,} Claude Code skills: where they agree, where they don't, and why.",
        "date": updated or "2026-12-27",
        "updated": updated or "2026-12-27",
        "html": html,
        "faq": faq,
    }
