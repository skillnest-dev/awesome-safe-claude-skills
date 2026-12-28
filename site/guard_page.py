"""/tools/skill-scan-action/: landing page for the free SkillNest.dev Skill Scan GitHub Action."""
from __future__ import annotations

import json

from is_safe_pages import CSS

YAML = """name: Skill scan
on: [pull_request, push]
jobs:
  scan:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v5
      - uses: skillnest-dev/skill-scan-action@v1
        with:
          fail-on: high   # high | review | never
          lookup: true    # check installed plugins against SkillNest.dev"""

FAQ = [
    ("Does the action upload my code?",
     "No. It runs on your GitHub runner with standard-library Python and reads the files in your checkout. With lookup on (the default) it downloads one public file of SkillNest.dev scan results; nothing about your repo is sent."),
    ("Does it check plugins we install from other repos?",
     "Yes. Marketplaces and plugins named in .claude/settings.json and .claude-plugin/marketplace.json are looked up in the SkillNest.dev scan of 7,000+ public skills, with a link to each result. Set lookup: false to turn this off."),
    ("Which files does it scan?",
     "Every folder that contains a SKILL.md, plus repo-level .mcp.json, .claude/settings.json and plugin hook files, since those affect every skill."),
    ("Is it free?",
     "Yes, for public and private repos. It only uses your normal GitHub Actions minutes."),
    ("Can it prove a skill is safe?",
     "No static scan can. It catches the common ways skills go wrong: remote scripts piped into a shell, credential reads, auto-running hooks and bundled MCP servers."),
]


def render(layout) -> str:
    code = YAML.replace("&", "&amp;").replace("<", "&lt;")
    faq = "".join(f"<details><summary>{q}</summary><p>{a}</p></details>" for q, a in FAQ)
    body = f"""{CSS}<style>.isafe pre{{background:var(--card);border:1px solid var(--border);border-radius:10px;padding:12px;overflow-x:auto;font-size:13px;line-height:1.5}}
.isafe .copy{{background:var(--chip);border:1px solid var(--border);color:var(--fg);border-radius:8px;padding:7px 12px;font-size:14px;margin:4px 0 0;cursor:pointer}}</style>
<main class="isafe">
<p class="crumb"><a href="/">SkillNest.dev</a> › Tools › Skill scan action</p>
<h1>Scan agent skills in every pull request</h1>
<p class="lede">A free GitHub Action that checks every <code>SKILL.md</code> folder in your repo for remote shell pipes, credential reads, auto-running hooks and bundled MCP servers, and fails the check before a risky skill is merged.</p>
<div class="verdict ok"><b class="v">✅ Free · runs on your runner · 2-minute setup</b><p>Same rules as the weekly SkillNest.dev scan of 7,000+ public skills. Nothing about your repo leaves your runner.</p></div>
<h2>Add it to your repo</h2>
<p>Save this as <code>.github/workflows/skill-scan.yml</code>:</p>
<pre id="y">{code}</pre>
<button class="copy" onclick="navigator.clipboard.writeText(document.getElementById('y').innerText);this.textContent='Copied ✓'">Copy YAML</button>
<h2>What it flags</h2>
<ul class="does">
<li><span>🐚</span><div>Remote scripts piped into a shell (<code>curl … | bash</code>) and unpinned downloads</div></li>
<li><span>🔑</span><div>Reads of SSH keys, cloud credentials, browser cookies or crypto wallets</div></li>
<li><span>🪝</span><div>Hooks that run commands automatically (<code>PreToolUse</code>, <code>PostToolUse</code>, <code>.claude/settings.json</code>)</div></li>
<li><span>🔌</span><div>Bundled MCP servers, plus every outside host the skill's code talks to</div></li>
</ul>
<h2>What you get</h2>
<p>A table in the job summary (skill, verdict, code, hooks, MCP, hosts), inline annotations on the exact flagged lines in the pull request, and a <code>verdict</code> output you can use in later steps. Set <code>fail-on: review</code> for a stricter gate or <code>never</code> to only report.</p>
<h2>Questions</h2>
{faq}
<a class="cta" href="https://github.com/marketplace/actions/skillnest-skill-scan" rel="noopener">Get it on GitHub Marketplace →</a> <a href="https://github.com/skillnest-dev/skill-scan-action" rel="noopener">Source on GitHub</a>
<p class="src">Running Claude Code across a team? <a href="/teams/">Guard for Teams</a> adds change alerts and an approved-skills list (waitlist open).</p>
<p class="src">Want to check one skill without setting anything up? Use the <a href="/tools/skill-safety-checker/">online safety checker</a> or read our <a href="/is-it-safe/">reviews of popular skills</a>.</p>
</main>"""
    ld = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in FAQ]}
    return layout(title="Skill Scan GitHub Action: check agent skills in every PR",
                  description="Free GitHub Action that scans every SKILL.md folder in your repo for curl | bash, credential reads, auto-running hooks and MCP servers, and fails risky pull requests.",
                  body=body, canonical="/tools/skill-scan-action/",
                  extra_head=f'<script type="application/ld+json">{json.dumps(ld)}</script>')
