"""/teams/: SkillNest.dev Guard for Teams — pricing and waitlist (paid tiers not built yet; waitlist only)."""
from __future__ import annotations

import json
from urllib.parse import quote

from is_safe_pages import CSS

MAIL = "hi@skillnest.dev"


def _mailto(plan: str) -> str:
    subject = f"SkillNest Guard waitlist: {plan}"
    body = ("Company:\nTeam size (people using Claude Code / Codex / Cursor):\n"
            "Number of repos:\nWhat you want to block or be alerted about:\n")
    return f"mailto:{MAIL}?subject={quote(subject)}&body={quote(body)}"


FAQ = [
    ("Is the GitHub Action free?",
     "Yes. The Skill Scan GitHub Action is free for public and private repos and runs on your own runner. The Team and Business plans add the features below; they are on a waitlist while we build them."),
    ("Does SkillNest.dev see our code?",
     "No. The action scans files on your GitHub runner. The SkillNest lookup downloads one public file with our scan results and sends nothing about your repo."),
    ("What does a change alert catch?",
     "A skill or plugin your team uses that starts piping a remote script into a shell, reading credentials, adding an auto-running hook or a new MCP server, or talking to a new outside host after an update."),
    ("When will the paid plans launch?",
     "When enough teams join the waitlist to shape them. Waitlist teams get the launch price locked for a year."),
    ("Can a scan prove a skill is safe?",
     "No static scan can. It catches the common ways agent skills go wrong and shows the exact lines, so a person can decide."),
]

PLANS = [
    ("Free", "$0", "For every repo", [
        "Skill Scan GitHub Action on public and private repos",
        "Scans every SKILL.md folder, hooks, .mcp.json and plugin config",
        "Checks installed plugins and marketplaces against the SkillNest.dev scan of 6,500+ public skills",
        "Annotations on the exact lines and a job summary",
     ], "/tools/skill-scan-action/", "Add the free action"),
    ("Team", "$29/month", "Per organization, up to 25 people", [
        "Everything in Free",
        "Change alerts by email when a skill your team uses changes behavior after an update",
        "Team allowlist: approved skills and plugins, with a check that blocks the rest",
        "Weekly report of every skill and plugin across your repos",
     ], None, "Join the Team waitlist"),
    ("Business", "$99/month", "Unlimited people and repos", [
        "Everything in Team",
        "Slack or webhook alerts",
        "Audit export (CSV and PDF) for security reviews",
        "Priority review of skills you ask us to check",
     ], None, "Join the Business waitlist"),
]


def render(layout) -> str:
    cards = []
    for name, price, who, feats, href, cta in PLANS:
        link = href or _mailto(name)
        badge = '' if href else '<span class="soon">Waitlist</span>'
        lis = "".join(f"<li>{f}</li>" for f in feats)
        cards.append(f'<div class="plan"><h3>{name} {badge}</h3><p class="price">{price}</p><p class="who">{who}</p>'
                     f'<ul>{lis}</ul><a class="cta" href="{link}">{cta} →</a></div>')
    faq = "".join(f"<details><summary>{q}</summary><p>{a}</p></details>" for q, a in FAQ)
    body = f"""{CSS}<style>
.isafe .plans{{display:grid;grid-template-columns:repeat(auto-fit,minmax(230px,1fr));gap:14px;margin:18px 0}}
.isafe .plan{{background:var(--card);border:1px solid var(--border);border-radius:14px;padding:16px;display:flex;flex-direction:column}}
.isafe .plan h3{{margin:0 0 4px;font-size:18px}}.isafe .plan .price{{font-size:26px;font-weight:800;margin:4px 0}}
.isafe .plan .who{{color:var(--muted);font-size:14px;margin:0 0 8px}}.isafe .plan ul{{padding-left:18px;margin:0 0 14px;flex:1}}
.isafe .plan li{{margin:4px 0;font-size:14.5px}}.isafe .plan .cta{{margin-top:auto;text-align:center}}
.isafe .soon{{font-size:12px;font-weight:700;background:var(--chip);border:1px solid var(--border);border-radius:999px;padding:2px 8px;vertical-align:middle}}
</style>
<main class="isafe">
<p class="crumb"><a href="/">SkillNest.dev</a> › Teams</p>
<h1>SkillNest.dev Guard for Teams</h1>
<p class="lede">Your team installs agent skills and plugins for Claude Code, Codex and Cursor every week. Guard checks every one of them in pull requests, against the same scan SkillNest.dev runs on 6,500+ public skills, and tells you when a skill you rely on changes what it does.</p>
<div class="verdict ok"><b class="v">✅ The GitHub Action is free today</b><p>Team and Business plans are on a waitlist. Join now and your launch price is locked for a year.</p></div>
<h2>Why teams need it</h2>
<ul class="does">
<li><span>🐚</span><div>Skills can run code: in our scan of public skills, many ship install scripts that pipe a remote file into a shell, and most of those can change after you read them.</div></li>
<li><span>🔄</span><div>A skill that was fine last month can add a hook, an MCP server or a new outside host in an update. Nobody rereads SKILL.md after every update.</div></li>
<li><span>🔒</span><div>The scan runs on your own runner. Your code never leaves GitHub.</div></li>
</ul>
<h2>Plans</h2>
<div class="plans">{''.join(cards)}</div>
<p class="src">Waitlist buttons open an email to {MAIL}. Tell us your team size and what you want to block, and we'll reply in person.</p>
<h2>Questions</h2>
{faq}
<p class="src">Related: <a href="/tools/skill-scan-action/">free Skill Scan GitHub Action</a> · <a href="/safety/">how the safety scan works</a> · <a href="/safety/changes/">recent safety changes</a> · <a href="/blog/curl-bash-in-claude-code-skills/">curl | bash in Claude Code skills</a></p>
</main>"""
    ld = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in FAQ]}
    return layout(title="SkillNest.dev Guard for Teams: Agent Skill Security",
                  description="Check every agent skill and plugin your team installs in pull requests, get alerts when a skill changes behavior, and keep an approved list. Free GitHub Action.",
                  body=body, canonical="/teams/",
                  extra_head=f'<script type="application/ld+json">{json.dumps(ld)}</script>')
