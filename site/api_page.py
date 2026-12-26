"""/api/ page: documents the free, static JSON API (no key, CORS open) and how to use it from an agent."""
from __future__ import annotations

import html

SITE = "https://skillnest.dev"

AGENT_PROMPT = """Before you suggest or install a Claude Code skill, look it up on SkillNest.dev:
1. Fetch https://skillnest.dev/api/v1/index.json and pick skills whose name, description
   or tags match the task. Prefer verdict "low", then "review"; never suggest "high".
2. For each pick, fetch https://skillnest.dev/api/v1/skills/<slug>.json and read
   safety.flags, safety.hosts, license and last_commit.
3. Show me the install command from install.claude_code and link the skill's page so
   I can read the source before installing."""

FAQ = [
    ("Do I need an API key?", "No. The API is a set of static JSON files rebuilt every week from a fresh GitHub scan. There is no key, no sign-up and no rate limit beyond Cloudflare's normal protection."),
    ("Can I call it from a browser app?", "Yes. Every file under /api/ is served with Access-Control-Allow-Origin: *, so client-side code on any site can fetch it."),
    ("How fresh is the data?", "Skills, GitHub stars and safety scans are refreshed by the weekly scrape. Each file has a generated_at timestamp, and each safety result has its own scanned_at date."),
    ("What does the safety verdict mean?", "It is the result of an automated static scan of the skill's files: low (nothing risky found), review (things worth reading first, such as shell commands, hooks or remote hosts) or high (a pattern that can run downloaded code or read secrets). It is a starting point for your own review, not a guarantee."),
    ("Can I use the data in my own project?", "Yes, with a link back to skillnest.dev. The data describes public GitHub repositories; each skill keeps its own license, shown in the license field."),
]


def render_api(layout, count: int, categories: list[str]) -> str:
    ex = "https://skillnest.dev/api/v1/skills/skill-creator.json"
    cat_links = " · ".join(f'<a href="/api/v1/categories/{html.escape(c)}.json">{html.escape(c)}</a>' for c in sorted(categories))
    faq = "".join(f"<h3>{html.escape(q)}</h3><p>{html.escape(a)}</p>" for q, a in FAQ)
    body = f"""<div class="wrap"><div class="detail" style="display:block;max-width:820px">
<h1>SkillNest.dev API: Claude Code skills as JSON</h1>
<p class="short">A free, open JSON API for {count:,} Claude Code skills: install commands, GitHub stats, license and the result of our safety scan. No key, CORS open, updated weekly.</p>
<article class="long">
<h2>Endpoints</h2>
<table><thead><tr><th>File</th><th style="text-align:left">What it holds</th></tr></thead><tbody>
<tr><td><a href="/api/v1/index.json">/api/v1/index.json</a></td><td style="text-align:left;white-space:normal">Compact search index: slug, name, category, description, tags, stars and safety verdict for every skill. Small enough for an agent to load in one fetch.</td></tr>
<tr><td><code>/api/v1/skills/&lt;slug&gt;.json</code></td><td style="text-align:left;white-space:normal">One skill in full: repo URL, trigger description, license, last commit, install commands (Claude Code, skills CLI, plugin marketplace) and the safety scan (verdict, flags, hosts, hooks, MCP). Example: <a href="/api/v1/skills/skill-creator.json">skill-creator.json</a>.</td></tr>
<tr><td><code>/api/v1/categories/&lt;category&gt;.json</code></td><td style="text-align:left;white-space:normal">The index filtered to one category: {cat_links}.</td></tr>
<tr><td><a href="/api/v1/skills.json">/api/v1/skills.json</a></td><td style="text-align:left;white-space:normal">Everything in one file (about 1 MB), for bulk use.</td></tr>
</tbody></table>

<h2>Quick examples</h2>
<p>Low-risk design skills, most starred first:</p>
<pre><code>curl -s https://skillnest.dev/api/v1/categories/design.json \\
  | jq -r '.skills | map(select(.verdict=="low")) | sort_by(-.stars)[:10][] | "\\(.stars)\\t\\(.slug)"'</code></pre>
<p>Check one skill before installing it:</p>
<pre><code>curl -s {ex} | jq '{{verdict: .safety.verdict, flags: [.safety.flags[].label], install: .install.claude_code}}'</code></pre>
<p>From JavaScript:</p>
<pre><code>const {{ skills }} = await fetch("https://skillnest.dev/api/v1/index.json").then(r =&gt; r.json());
const hits = skills.filter(s =&gt; /pdf/i.test(s.name + " " + s.description) &amp;&amp; s.verdict !== "high");</code></pre>

<h2>Let your coding agent use it</h2>
<p>Paste this into your <code>CLAUDE.md</code>, <code>AGENTS.md</code> or Cursor rules so Claude Code, Codex or Cursor checks SkillNest.dev before suggesting or installing a skill:</p>
<pre><code>{html.escape(AGENT_PROMPT)}</code></pre>
<p>Want to check a skill that is not listed yet? The <a href="/tools/skill-safety-checker/">skill safety checker</a> runs the same scan on any public GitHub repo in your browser.</p>

<h2>Fields</h2>
<ul>
<li><code>verdict</code> / <code>safety.verdict</code>: <code>low</code>, <code>review</code>, <code>high</code> or <code>not_scanned</code>. See <a href="/safety/">how the scan works</a>.</li>
<li><code>safety.flags</code>: one entry per kind of finding (for example "Runs shell commands", "Pipes a download into a shell"), with its severity.</li>
<li><code>safety.hosts</code>: web hosts the skill's files mention; <code>safety.hooks</code> and <code>safety.mcp</code>: whether it adds hooks or MCP servers.</li>
<li><code>install</code>: ready-to-run commands; <code>skills_cli</code> and <code>plugin_marketplace</code> are null when they don't apply.</li>
<li><code>trigger_description</code>: the description Claude reads to decide when to load the skill.</li>
</ul>

<h2>FAQ</h2>
{faq}
</article></div></div>"""
    return layout(title="SkillNest.dev API: Free JSON API for Claude Code Skills",
                  description=f"Free JSON API for {count:,} Claude Code skills with install commands, GitHub stats and safety scan results. No key, CORS open, updated weekly.",
                  body=body, canonical="/api/")
