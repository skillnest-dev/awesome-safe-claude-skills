"""'Is <skill> safe?' review pages: /is-it-safe/<slug>/ plus the /is-it-safe/ hub.

Hand-checked reviews of the most-installed agent skills. Every fact comes from the skill's own files
at the commit named on the page, from SkillNest's scanner, or from the skills.sh audit list as it read
on the date shown. Mobile-first: one column, verdict first, nothing wider than the screen.
"""
from __future__ import annotations

import html
import json

CHECKED = "December 21, 2026"
AUDITS_SEEN = "December 20, 2026"

CSS = """<style>
.isafe{max-width:720px;margin:0 auto;padding:22px 18px 40px}
.isafe .crumb{font-size:13px;color:var(--muted);margin-bottom:12px}
.isafe h1{font-size:clamp(26px,7vw,38px);line-height:1.15;color:#fff;letter-spacing:-.01em;margin-bottom:10px}
.isafe .lede{font-size:17px;color:var(--fg);margin-bottom:18px}
.isafe h2{font-size:21px;margin:30px 0 10px;line-height:1.3}
.isafe p{margin:0 0 12px}
.isafe .verdict{border-radius:14px;padding:16px 16px 14px;margin:6px 0 18px;border:1px solid}
.isafe .verdict.ok{background:#10241a;border-color:#1f5134}
.isafe .verdict.care{background:#2a2310;border-color:#5a4a1a}
.isafe .verdict b.v{display:block;font-size:19px;color:#fff;margin-bottom:4px}
.isafe .verdict p{margin:0;font-size:15px}
.isafe .scores{display:grid;grid-template-columns:1fr 1fr;gap:8px;margin:10px 0 6px}
.isafe .scores div{background:var(--card);border:1px solid var(--border);border-radius:10px;padding:10px 12px}
.isafe .scores small{display:block;color:var(--muted);font-size:12px}
.isafe .scores b{font-size:16px}
.isafe .g{color:#86efac}.isafe .y{color:#fcd34d}.isafe .r{color:#fca5a5}
.isafe .note{font-size:13px;color:var(--muted)}
.isafe ul.does{list-style:none;margin:8px 0 6px}
.isafe ul.does li{display:flex;gap:10px;padding:10px 0;border-bottom:1px solid var(--border);font-size:15px}
.isafe ul.does li span{flex:0 0 22px;text-align:center}
.isafe ol.steps{margin:6px 0 8px 22px}.isafe ol.steps li{margin:8px 0;font-size:15px}
.isafe code{background:var(--chip);padding:1px 5px;border-radius:5px;font-size:.9em;overflow-wrap:anywhere}
.isafe details{background:var(--card);border:1px solid var(--border);border-radius:10px;padding:12px 14px;margin:8px 0}
.isafe summary{cursor:pointer;font-weight:600;color:#fff}
.isafe details p{margin:8px 0 0;font-size:15px}
.isafe .src{font-size:13px;color:var(--muted);margin-top:26px;border-top:1px solid var(--border);padding-top:14px}
.isafe .cta{display:block;text-align:center;background:var(--accent);color:#0a0a0f;font-weight:700;border-radius:10px;padding:13px;margin:22px 0 4px}
.isafe .cta:hover{text-decoration:none;opacity:.92}
.isafe .list a.item{display:block;background:var(--card);border:1px solid var(--border);border-radius:12px;padding:14px;margin:10px 0;color:var(--fg)}
.isafe .list a.item:hover{border-color:var(--accent);text-decoration:none}
.isafe .list a.item b{color:#fff;font-size:17px}
.isafe .list a.item small{display:block;color:var(--muted);margin-top:4px;font-size:14px}
.isafe .more a{display:inline-block;margin:4px 8px 4px 0;font-size:14px}
</style>"""

# Snyk/Gen/Socket: as listed on https://skills.sh/audits on AUDITS_SEEN.
SKILLS = [
    {
        "slug": "find-skills",
        "name": "find-skills",
        "repo": "vercel-labs/skills",
        "path": "skills/find-skills",
        "commit": "fbf1a44",
        "files": "1 file (SKILL.md only)",
        "installs": "4.9M installs on skills.sh, the most-installed skill there",
        "audits": {"Gen": "Safe", "Socket": "0 alerts", "Snyk": "Critical"},
        "tone": "care",
        "verdict": "Safe file, risky job",
        "short": ("The skill itself is one Markdown file with no scripts, hooks or network calls. "
                  "The risk is what it leads to: its whole job is to find and install other people's skills."),
        "does": [
            ("📄", "Ships one SKILL.md file. No scripts, no hooks, no MCP server."),
            ("🔎", "When you ask for a skill, it has your agent run <code>npx skills find &lt;query&gt;</code>, which downloads the Skills CLI from npm and searches the skills.sh index."),
            ("📦", "If you agree, it runs <code>npx skills add &lt;owner/repo@skill&gt;</code>, which copies a third-party skill into your project."),
            ("✋", "Its own rules say: never install without your confirmation, don't pass <code>-y</code>, default to project scope, and treat search results as untrusted."),
        ],
        "why": ("skills.sh doesn't show the reasons behind the Snyk rating on its audit list, so this is our reading of the file. "
                "A scanner sees an instruction to run <code>npx</code> with no version pinned and to install code from any GitHub repo. "
                "That is a real supply-chain path: a skill it installs can carry scripts and hooks. "
                "The find-skills file doesn't do anything harmful itself, which is why Gen and Socket pass it and our scan rates it Low risk."),
        "steps": [
            "Keep its confirmation step. Never tell the agent to \"just install whatever fits\".",
            "Before you say yes to a suggested skill, paste its GitHub URL into the <a href=\"/tools/skill-safety-checker/\">SkillNest safety checker</a> or read its SKILL.md.",
            "Prefer project scope. Only use <code>-g</code> (global) for skills you have read.",
            "Be most careful with suggested skills that ship <code>.sh</code>, <code>.py</code> or <code>.js</code> files, or that add hooks.",
        ],
        "faq": [
            ("Can find-skills install something without asking?",
             "Its instructions say no: it must show you the command and wait for your confirmation, and it must not pass <code>-y</code>. An agent can still ignore instructions, so keep your client's permission prompts on for shell commands."),
            ("Why do scanners disagree about find-skills?",
             "Gen and Socket check the file and find nothing harmful. Snyk's Critical rating most likely reflects what the skill can lead to: running an unpinned npm package and installing third-party code."),
            ("Is the Skills CLI itself safe?",
             "It is Vercel's open-source CLI (vercel-labs/skills). The CLI copies skill files; the risk sits in the skills you choose to add, so check each one."),
        ],
    },
    {
        "slug": "agent-browser",
        "name": "agent-browser",
        "repo": "vercel-labs/agent-browser",
        "path": "skills/agent-browser",
        "commit": "04a1760",
        "files": "1 file (SKILL.md, a short stub)",
        "installs": "2.2M installs on skills.sh",
        "audits": {"Gen": "Safe", "Socket": "0 alerts", "Snyk": "Med Risk"},
        "tone": "care",
        "verdict": "Safe skill, powerful tool",
        "short": ("The skill file is a short stub. The power, and the risk, is in the agent-browser CLI it uses: "
                  "it drives a real Chrome browser that can open sites, fill forms and keep sessions."),
        "does": [
            ("📄", "Ships one SKILL.md stub. It tells the agent to load the real guide from the CLI: <code>agent-browser skills get core</code>."),
            ("⬇️", "Needs <code>npm i -g agent-browser</code>. The package's install script downloads a native binary from the project's GitHub releases."),
            ("🌐", "Controls Chrome or Chromium through the DevTools protocol: navigate, click, type, screenshot, scrape."),
            ("🔐", "Supports saved sessions, an authentication vault and state persistence, so it can act while logged in."),
            ("🛡️", "The skill says to treat page content as untrusted data and to stay on sites you asked for, and points to a trust-boundaries guide."),
        ],
        "why": ("Snyk rates it Med Risk on skills.sh. Our reading: any skill that lets an agent browse the web and act in logged-in sessions "
                "can be steered by text on a web page (prompt injection), and the skill grants itself every <code>agent-browser</code> shell command. "
                "It also tells the agent to prefer agent-browser over other browser tools. None of this is malicious; it is simply a lot of reach."),
        "steps": [
            "Run it with a clean browser profile that isn't logged in to email, banking or admin accounts.",
            "Load the safety rules before risky tasks: <code>agent-browser skills get core --ref trust-boundaries</code>.",
            "Approve commands one at a time instead of allow-listing <code>agent-browser:*</code> for every session.",
            "Only store logins in its auth vault for test accounts or sites where a mistake is cheap.",
        ],
        "faq": [
            ("Is agent-browser malware?",
             "No. It is Vercel's open-source browser CLI. Our scan of the skill found no risky patterns, and Gen and Socket pass it. The care needed is about what a browsing agent can reach."),
            ("What does the npm install do?",
             "The package's postinstall script downloads the prebuilt binary for your platform from the project's GitHub releases. If that fails, it tells you to build it with Rust instead."),
            ("Can a website hijack it?",
             "A page can contain text that tries to give the agent instructions. The skill tells the agent to treat page output as data, not instructions, but you should still keep it away from logged-in accounts that matter."),
        ],
    },
    {
        "slug": "remotion-best-practices",
        "name": "remotion-best-practices",
        "repo": "remotion-dev/skills",
        "path": "skills/remotion-best-practices",
        "commit": "5aa7ec5",
        "files": "129 files: Markdown guides, TypeScript example components and one Node script",
        "installs": "listed in skills.sh's top 50 security audits",
        "audits": {"Gen": "Safe", "Socket": "0 alerts", "Snyk": "Critical"},
        "tone": "care",
        "verdict": "Safe to use, watch the license step",
        "short": ("Official Remotion skill for making videos with React. Our scan found no risky patterns. "
                  "Two things to know: it runs Remotion commands through npx, and it can walk you through buying a Remotion license."),
        "does": [
            ("🎬", "Routes the agent to guides for creating videos, rendering, captions, maps and upgrades."),
            ("⚙️", "Has the agent run commands such as <code>npx remotion studio</code>, <code>npx remotion render</code> and <code>npm i maplibre-gl @turf/turf</code>."),
            ("🗺️", "Map examples call api.maptiler.com and Google tiles; you paste your own API key where the file says <code>YOUR_API_KEY</code>."),
            ("🧾", "Includes a license guide: the agent can help you buy a Remotion license through Remotion's MCP server or dashboard, after showing you the terms and getting your agreement."),
            ("📜", "One bundled script, <code>prep-cesium-path.mjs</code>, only reads and writes local GeoJSON files."),
        ],
        "why": ("skills.sh lists a Snyk Critical rating without the reasons. In the files, the parts a scanner would most likely flag are the many npx and npm install commands, "
                "API keys placed directly in source files, and a purchase flow an agent can start. "
                "Gen and Socket pass it, and we found nothing malicious."),
        "steps": [
            "Don't let the agent finish a license checkout you haven't priced yourself. Remotion's license says it is free for individuals and organizations of up to 3 people.",
            "Put map API keys in environment variables instead of pasting them into the example <code>.ts</code> files, so they don't end up in git.",
            "Run <code>npx remotion</code> inside your own project so it uses your pinned Remotion version.",
        ],
        "faq": [
            ("Is remotion-best-practices official?",
             "Yes. It lives in remotion-dev/skills, the Remotion team's own repo."),
            ("Can it spend money?",
             "It can guide a license purchase through Remotion's MCP server or dashboard, but its instructions require showing you the price and terms and getting your agreement before checkout."),
            ("Does it need API keys?",
             "Only for some map techniques (MapTiler or Google tiles). Video creation itself doesn't need keys."),
        ],
    },
    {
        "slug": "improve-codebase-architecture",
        "name": "improve-codebase-architecture",
        "repo": "mattpocock/skills",
        "path": "skills/engineering/improve-codebase-architecture",
        "commit": "6634aff",
        "files": "3 files (SKILL.md, HTML-REPORT.md, agents/openai.yaml)",
        "installs": "from Matt Pocock's skill set, one of the most-installed authors on skills.sh",
        "audits": {"Gen": "Safe", "Socket": "0 alerts", "Snyk": "Critical"},
        "tone": "ok",
        "verdict": "Safe to use",
        "short": ("Instructions only, no scripts, and it only runs when you call it. It reads your code, writes an HTML report "
                  "to your temp folder and may edit GLOSSARY.md. The Critical rating looks out of proportion to what the files do."),
        "does": [
            ("📄", "Three Markdown/YAML files, no scripts or hooks. <code>disable-model-invocation: true</code> means it runs only when you invoke it."),
            ("🧭", "Reads <code>git log</code> to find hot spots, then has a sub-agent explore your codebase."),
            ("🖼️", "Writes a self-contained HTML report to your OS temp folder and opens it with <code>open</code>, <code>xdg-open</code> or <code>start</code>."),
            ("🌐", "The report loads Tailwind and Mermaid from a CDN when you open it."),
            ("✏️", "During the follow-up discussion it updates <code>GLOSSARY.md</code> and offers to write ADRs."),
        ],
        "why": ("Our reading: a scanner sees shell commands, a file opened automatically, and third-party scripts from a CDN inside a page that contains your code. "
                "Those are real but small: the report stays on your machine, and the CDN scripts run in your browser on a local file. "
                "Gen and Socket pass it, and our scan rates it Low risk."),
        "steps": [
            "Commit your work first, so any GLOSSARY.md or ADR edits show up as a clean diff.",
            "For confidential code, ask for the report without CDN scripts (plain HTML and CSS).",
            "Delete old <code>architecture-review-*.html</code> files from your temp folder if they contain sensitive code.",
        ],
        "faq": [
            ("Does improve-codebase-architecture upload my code?",
             "No upload step is in the skill. The report is written to your temp folder; opening it fetches Tailwind and Mermaid from a CDN, which sees a normal page request but not your code."),
            ("Will it change my files?",
             "It may add or update GLOSSARY.md and, if you agree, write ADRs in docs/adr. It doesn't refactor code on its own; it proposes changes and asks which one to explore."),
            ("Why is it rated Critical by Snyk?",
             "skills.sh doesn't show the reason. Based on the files, the likely triggers are the shell commands, auto-opening a file and CDN scripts; none of them send your code anywhere."),
        ],
    },
    {
        "slug": "hyperframes-registry",
        "name": "hyperframes-registry",
        "repo": "heygen-com/hyperframes",
        "path": "skills/hyperframes-registry",
        "commit": "78a0dea",
        "files": "13 Markdown files",
        "installs": "part of HeyGen's HyperFrames set, which fills several top spots on skills.sh",
        "audits": {"Gen": "Safe", "Socket": "0 alerts", "Snyk": "Critical"},
        "tone": "care",
        "verdict": "Safe, but it sends usage data unless you say no",
        "short": ("The skill is all Markdown and our scan found no risky patterns. It runs HeyGen's HyperFrames CLI, which downloads blocks from the network, "
                  "and it sends a usage note to HyperFrames (linked to your account if signed in) unless you say no."),
        "does": [
            ("📄", "13 Markdown files, no scripts of its own. It runs <code>node &lt;skills&gt;/hyperframes/scripts/plugin-cli.mjs</code> from the main hyperframes skill."),
            ("📡", "Before its first command it tells you it will send HyperFrames a usage note, then runs <code>npx hyperframes events</code> unless you say no."),
            ("📦", "<code>hyperframes add</code> downloads blocks and components into your project as editable source; it needs the network."),
            ("🔍", "Search works offline. Better on-device search needs a one-time ~33 MB download, which it must offer, not enable silently."),
        ],
        "why": ("skills.sh shows Snyk Critical without the reason. Our reading: the skill makes the agent run a Node script from another skill folder, download code into your project, "
                "and send telemetry. That is a lot of reach for a 'registry' skill, but it's disclosed in the file, and Gen and Socket pass it."),
        "steps": [
            "Say no to the usage note if you don't want telemetry, or set <code>DO_NOT_TRACK=1</code> or <code>HYPERFRAMES_NO_TELEMETRY=1</code>; you can also run <code>hyperframes telemetry disable</code>.",
            "Treat installed blocks like any dependency: they are source in your <code>compositions/</code> folder, so read the diff before committing.",
            "Only accept the 33 MB on-device search download if you need it.",
        ],
        "faq": [
            ("Does hyperframes-registry collect data?",
             "Yes, a usage note: it runs <code>npx hyperframes events</code> once when the skill starts, linked to your account if you're signed in. It must tell you first, and you can say no. The CLI also respects <code>DO_NOT_TRACK</code>."),
            ("Is HyperFrames from HeyGen?",
             "Yes. The skill lives in heygen-com/hyperframes, HeyGen's open-source repo."),
            ("What gets downloaded?",
             "Blocks and components you add, written into your project as editable HTML. Search uses a cached catalog and works offline."),
        ],
    },
]


def _e(s: str) -> str:
    return html.escape(s, quote=True)


def _cls(v: str) -> str:
    v = v.lower()
    if v in ("safe", "0 alerts", "low risk"):
        return "g"
    if v in ("med risk",):
        return "y"
    return "r"


def _strip(s: str) -> str:
    import re
    return re.sub(r"<[^>]+>", "", s).replace("&lt;", "<").replace("&gt;", ">")


def render_page(layout, d: dict) -> str:
    gh = f"https://github.com/{d['repo']}/tree/{d['commit']}/{d['path']}"
    scores = (f'<div><small>SkillNest scan</small><b class="g">Low risk</b></div>'
              + "".join(f'<div><small>{_e(k)}</small>'
                        f'<b class="{_cls(v)}">{_e(v)}</b></div>' for k, v in d["audits"].items()))
    does = "".join(f"<li><span>{i}</span><div>{t}</div></li>" for i, t in d["does"])
    steps = "".join(f"<li>{s}</li>" for s in d["steps"])
    faq = "".join(f"<details><summary>{_e(q)}</summary><p>{a}</p></details>" for q, a in d["faq"])
    others = " ".join(f'<a href="/is-it-safe/{o["slug"]}/">{_e(o["name"])}</a>' for o in SKILLS if o["slug"] != d["slug"])
    body = f"""{CSS}<main class="isafe">
<p class="crumb"><a href="/">SkillNest</a> › <a href="/is-it-safe/">Is it safe?</a> › {_e(d['name'])}</p>
<h1>Is {_e(d['name'])} safe?</h1>
<p class="lede">{d['short']}</p>
<div class="verdict {d['tone']}"><b class="v">{"✅" if d['tone']=="ok" else "⚠️"} {_e(d['verdict'])}</b>
<p>Checked by hand on {CHECKED} against <code>{_e(d['repo'])}</code> at commit <code>{_e(d['commit'])}</code>. {_e(d['files'])}.</p></div>
<h2>What the scanners say</h2>
<div class="scores">{scores}</div>
<p class="note">Gen, Socket and Snyk results as listed on the skills.sh audit page on {AUDITS_SEEN}. {_e(d['installs'][0].upper() + d['installs'][1:])}.</p>
<h2>What it does on your machine</h2>
<ul class="does">{does}</ul>
<h2>Why some scanners flag it</h2>
<p>{d['why']}</p>
<h2>How to use it safely</h2>
<ol class="steps">{steps}</ol>
<h2>Questions</h2>
{faq}
<a class="cta" href="/tools/skill-safety-checker/">Check another skill before you install it →</a>
<p class="src">Source: <a href="{gh}" rel="noopener">{_e(d['repo'])}/{_e(d['path'])} @ {_e(d['commit'])}</a>. Ratings change as skills update; this page reflects the commit above. Spotted something wrong? <a href="https://github.com/skillnest-dev/awesome-safe-claude-skills/issues" rel="noopener">Open an issue</a>.</p>
<p class="more">More reviews: {others}</p>
</main>"""
    ld = [
        {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": _strip(a)}} for q, a in d["faq"]]},
        {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "SkillNest", "item": "https://skillnest.dev/"},
            {"@type": "ListItem", "position": 2, "name": "Is it safe?", "item": "https://skillnest.dev/is-it-safe/"},
            {"@type": "ListItem", "position": 3, "name": d["name"], "item": f"https://skillnest.dev/is-it-safe/{d['slug']}/"}]},
    ]
    head = "".join(f'<script type="application/ld+json">{json.dumps(x, ensure_ascii=False)}</script>' for x in ld)
    return layout(
        title=f"Is {d['name']} safe? Security review of {d['repo']}",
        description=f"Is the {d['name']} agent skill safe? {_strip(d['short'])}",
        body=body, canonical=f"/is-it-safe/{d['slug']}/", extra_head=head)


def render_hub(layout) -> str:
    items = "".join(
        f'<a class="item" href="/is-it-safe/{d["slug"]}/"><b>{"✅" if d["tone"]=="ok" else "⚠️"} {_e(d["name"])}</b>'
        f'<small>{_e(d["verdict"])} · Snyk: {_e(d["audits"]["Snyk"])} · {_e(d["repo"])}</small></a>' for d in SKILLS)
    body = f"""{CSS}<main class="isafe">
<p class="crumb"><a href="/">SkillNest</a> › Is it safe?</p>
<h1>Are popular agent skills safe?</h1>
<p class="lede">Hand-checked reviews of the most-installed skills on skills.sh. For each one we read the files, run our scanner, compare it with the Gen, Socket and Snyk results, and explain what the skill actually does on your machine.</p>
<div class="list">{items}</div>
<p class="note">Why the ratings differ: Gen and Socket judge the files, so plain-Markdown skills usually pass. Snyk often rates skills Critical when they tell the agent to run npx, install code or open files. Each review explains which applies.</p>
<a class="cta" href="/tools/skill-safety-checker/">Check any skill by its GitHub URL →</a>
</main>"""
    return layout(title="Is it safe? Security reviews of popular agent skills | SkillNest",
                  description="Hand-checked security reviews of the most-installed agent skills on skills.sh: find-skills, agent-browser, remotion-best-practices and more, with what each one does on your machine.",
                  body=body, canonical="/is-it-safe/")


def write_all(layout, write_file) -> list[str]:
    urls = ["/is-it-safe/"]
    write_file("is-it-safe/index.html", render_hub(layout))
    for d in SKILLS:
        write_file(f"is-it-safe/{d['slug']}/index.html", render_page(layout, d))
        urls.append(f"/is-it-safe/{d['slug']}/")
    return urls
