"""Honest comparison pages: SkillNest.dev vs other Claude Code skill directories.

Facts about other sites were read from their own pages in December 2026; each page says so and links to the
source. Keep these factual and fair: say what the other site does better, and when to use it instead.
"""
from __future__ import annotations

CHECKED = "December 2026"

CSS = """<style>.alt .section-h{font-size:14px;color:var(--muted);text-transform:uppercase;letter-spacing:.06em;margin:32px 0 12px;font-weight:600}
.alt p,.alt li{font-size:16px;line-height:1.7}.alt ul{margin:0 0 8px 18px}
.alt table{width:100%;border-collapse:collapse;font-size:14px}.alt th,.alt td{text-align:left;vertical-align:top;padding:9px 10px;border-bottom:1px solid #22222d;line-height:1.5}
.alt th{color:var(--muted);font-weight:600;font-size:12px}.alt td:first-child{color:var(--muted);min-width:140px}</style>"""

# One row per aspect: (aspect, SkillNest.dev, skills.sh, Skills Directory, SkillsMP, skills-hub.ai)
ROWS = [
    ("Main focus", "Safety-checked directory of Claude Code skills", "Leaderboard of agent skills ranked by installs",
     "Large directory with A–F security grades", "Large catalog by category, task and occupation", "Catalog plus CLI, bundles and publishing"),
    ("Safety check", "Free pattern scan of every listed skill: Low risk, Review first or High risk, with the file and line of each finding",
     "Per-skill results from three partners: Gen Agent Trust Hub, Socket and Snyk", "A–F grade from a 100-point score with deductions per finding",
     "Install prompt asks the agent to review SKILL.md and scripts first", "Security review when a skill is published"),
    ("Re-checks after install", "Checked weekly, rescanned when the repo changes; scan history and free RSS alerts per skill",
     "Not stated on the audits page", "Change alerts in the paid Pro plan", "Not stated", "Not stated"),
    ("Install", "One command per skill; packs install the exact commit that was scanned", "npx skills add owner/repo",
     "CLI and one-click ZIP packs (Pro)", "Copy an install prompt into your agent", "npx @skills-hub-ai/cli install"),
    ("Popularity data", "GitHub stars, star growth and weekly installs from skills.sh", "All-time, trending and hot install counts",
     "Views, stars and votes", "Not a live ranking", "Weekly installs and trending"),
    ("Browser extension", "Chrome extension that shows the scan on GitHub pages (coming soon, in Chrome Web Store review)", "Not listed", "Yes", "Not listed", "Not listed"),
    ("Tools", "Free safety checker, SKILL.md validator, three free read-only skills (vet-skill, skill-tidy, skill-compare)",
     "CLI", "Static scanner, SKILL.md validator, skill manager", "MCP directory", "MCP server, combos, scheduled tasks"),
    ("API", "Free JSON API, no key", "Documented API", "Documented API", "Documented API", "MCP server"),
    ("Languages", "English", "English", "English", "9 languages", "English"),
    ("Price", "Free", "Free", "Free, Pro $39 one-time", "Has a pricing page", "Free"),
]

SITES = {
    "skills-sh": {
        "name": "skills.sh", "url": "https://skills.sh/", "col": 2,
        "title": "skills.sh Alternative: SkillNest.dev vs skills.sh Compared (2026)",
        "desc": "SkillNest.dev vs skills.sh for Claude Code skills: install counts and partner audits vs a free file-and-line safety scan, change alerts and pinned packs.",
        "intro": "skills.sh, built by Vercel, is the biggest leaderboard of agent skills: it ranks skills by how many times they were installed with its <code>npx skills</code> CLI. SkillNest.dev is a smaller directory built around one question: is this skill safe to install, and did that change since?",
        "better_them": [
            "Install counts: all-time, trending and hot rankings based on real installs through its CLI. SkillNest.dev shows those weekly install numbers too, but skills.sh is the source.",
            "Three security partners per skill (Gen Agent Trust Hub, Socket and Snyk) instead of one pattern scanner.",
            "One CLI that installs a skill into many agents at once.",
        ],
        "better_us": [
            "Each finding links to the exact file and line, so you can read the code yourself.",
            "Weekly re-check: when a skill adds hooks, an MCP server or a remote script, its page and free RSS feed say so.",
            "Skill packs install the exact commit that was scanned, with a short script you can read first.",
            "The free vet-skill plugin checks any skill from inside Claude Code, and a Chrome extension that shows the result on GitHub pages is in review.",
        ],
        "use_them": "you want to know what most people install, or you install for several agents with one CLI.",
        "use_us": "you want to know what a skill does on your machine before installing it, and to hear when that changes.",
    },
    "skills-directory": {
        "name": "Skills Directory", "url": "https://www.skillsdirectory.com/", "col": 3,
        "title": "Skills Directory Alternative: SkillNest.dev vs skillsdirectory",
        "desc": "SkillNest.dev vs Skills Directory (skillsdirectory.com): A–F grades and Pro packs vs a free scan with file and line, free change alerts and commit-pinned packs.",
        "intro": "Skills Directory (skillsdirectory.com) lists a very large number of skills and gives each an A–F security grade. SkillNest.dev lists fewer skills and spends the effort on showing exactly what each one does and telling you when that changes, for free.",
        "better_them": [
            "Size: far more skills and pages, including pages by profession and by agent.",
            "A single A–F grade that is quick to read.",
            "A learning hub, a newsletter and a Pro plan with one-click ZIP packs for Claude.ai.",
        ],
        "better_us": [
            "Change alerts are free: every skill page has a scan history and an RSS feed (Skills Directory puts change alerts in its paid Pro plan).",
            "Each finding links to its file and line in the repository.",
            "Skill packs install the exact commit that was scanned, with a short script instead of a ZIP.",
            "Free read-only skills for Claude Code (vet-skill, skill-tidy, skill-compare) that check skills on your own machine.",
        ],
        "use_them": "you want the largest catalog, browsing by profession, or ready-made ZIP packs for Claude.ai.",
        "use_us": "you want to read why a skill was flagged, follow changes for free, or install a set of skills pinned to what was checked.",
    },
}

SOURCES = [
    ("skills.sh", "https://skills.sh/"), ("skills.sh audits", "https://skills.sh/audits"),
    ("Skills Directory", "https://www.skillsdirectory.com/"), ("Skills Directory security", "https://www.skillsdirectory.com/security"),
    ("SkillsMP", "https://skillsmp.com/"), ("skills-hub.ai", "https://skills-hub.ai/"),
]


def _table(cols: list[int], heads: list[str], esc) -> str:
    th = "".join(f"<th>{esc(h)}</th>" for h in [""] + heads)
    rows = "".join("<tr>" + "".join(f"<td>{esc(r[i])}</td>" for i in [0] + cols) + "</tr>" for r in ROWS)
    return f'<div style="overflow-x:auto"><table><tr>{th}</tr>{rows}</table></div>'


def _sources(esc) -> str:
    return ('<p style="font-size:13px;color:var(--muted)">Facts about other sites come from their own pages, checked in ' + CHECKED +
            ": " + " · ".join(f'<a href="{esc(u)}" rel="nofollow noopener">{esc(n)}</a>' for n, u in SOURCES) +
            '. Something out of date? <a href="https://github.com/skillnest-dev/awesome-safe-claude-skills/issues" rel="nofollow noopener">Open an issue</a> and we will fix it.</p>')


def render_site(key: str, layout, esc) -> str:
    s = SITES[key]
    li = lambda xs: "".join(f"<li>{x}</li>" for x in xs)  # noqa: E731
    body = f"""{CSS}<div class="wrap alt" style="max-width:900px">
<div class="breadcrumb" style="margin-top:24px"><a href="/">Home</a> › <a href="/alternatives/">Directories compared</a> › {esc(s['name'])}</div>
<section class="hero" style="padding:24px 0 8px"><h1>{esc(s['name'])} alternative: SkillNest.dev vs {esc(s['name'])}</h1>
<p>{s['intro']}</p></section>
<div class="section-h">Side by side</div>
{_table([1, s['col']], ["SkillNest.dev", s['name']], esc)}
<div class="section-h">What {esc(s['name'])} does better</div><ul>{li(s['better_them'])}</ul>
<div class="section-h">What SkillNest.dev does differently</div><ul>{li(s['better_us'])}</ul>
<div class="section-h">Which one to use</div>
<p>Use <a href="{esc(s['url'])}" rel="nofollow noopener">{esc(s['name'])}</a> when {esc(s['use_them'])} Use SkillNest.dev when {esc(s['use_us'])} Many people use both: find a skill on {esc(s['name'])}, then check it on SkillNest.dev or with the <a href="/tools/skill-safety-checker/">safety checker</a> before installing.</p>
<p>A note on any safety scan, ours included: it looks for risky patterns and can miss things or flag harmless code. Low risk means no risky patterns were found, not that a person audited the code.</p>
<p>See also: <a href="/alternatives/">all directories compared</a> · <a href="/safety/">how the SkillNest.dev scan works</a> · <a href="/packs/">skill packs</a> · <a href="/safety/changes/">this week's safety changes</a></p>
{_sources(esc)}
</div>"""
    return layout(title=s["title"], description=s["desc"], body=body, canonical=f"/alternatives/{key}/")


def render_index(layout, esc) -> str:
    body = f"""{CSS}<div class="wrap alt" style="max-width:1100px">
<section class="hero" style="padding:44px 0 8px"><h1>Claude Code skill directories compared</h1>
<p>Five places to find Claude Code skills, and what each is best at. Checked {CHECKED}.</p></section>
{_table([1, 2, 3, 4, 5], ["SkillNest.dev", "skills.sh", "Skills Directory", "SkillsMP", "skills-hub.ai"], esc)}
<div class="section-h">Short version</div>
<ul>
<li><strong>skills.sh</strong> for what most people install (<a href="/alternatives/skills-sh/">SkillNest.dev vs skills.sh</a>).</li>
<li><strong>Skills Directory</strong> for the biggest catalog with A–F grades (<a href="/alternatives/skills-directory/">SkillNest.dev vs Skills Directory</a>).</li>
<li><strong>SkillsMP</strong> to browse by task or occupation, in nine languages.</li>
<li><strong>skills-hub.ai</strong> to install and publish with a CLI or MCP server.</li>
<li><strong>SkillNest.dev</strong> to see what a skill does on your machine, file by file, and to hear when that changes.</li>
</ul>
{_sources(esc)}
</div>"""
    return layout(title="Claude Skill Directories Compared: skills.sh, SkillsMP & More",
                  description="skills.sh, Skills Directory, SkillsMP, skills-hub.ai and SkillNest.dev compared: safety checks, change alerts, install, popularity data, API and price.",
                  body=body, canonical="/alternatives/")
