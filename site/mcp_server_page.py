"""Landing page for the SkillNest MCP server (skillnest-mcp on npm)."""

PUBLISHED = False  # flip to True once `npm publish` has run, so the page shows the install command as live


def render(layout, esc) -> str:
    status = ("" if PUBLISHED else
              '<p><strong>Coming soon to npm.</strong> The source is on <a href="https://github.com/skillnest-dev/awesome-safe-claude-skills/tree/main/mcp-server" rel="noopener">GitHub</a>; the commands below work once the package is published.</p>')
    body = f"""<div class="wrap" style="max-width:820px">
<section class="hero" style="padding:48px 0 16px">
<h1>SkillNest MCP server: find safe Claude Code skills from inside your agent</h1>
<p>Ask Claude Code, Cursor or any MCP client to find a skill for a task, and get only skills whose safety scan found no risky patterns, with what each one does on your machine and its install command.</p>
{status}
</section>
<section style="padding-top:8px">
<h2>Install</h2>
<p><strong>Claude Code</strong></p>
<pre><code>claude mcp add skillnest -- npx -y skillnest-mcp</code></pre>
<p><strong>Cursor, Claude Desktop, Windsurf and other MCP clients</strong>: add this to the MCP config.</p>
<pre><code>{esc('{ "mcpServers": { "skillnest": { "command": "npx", "args": ["-y", "skillnest-mcp"] } } }')}</code></pre>
<p>Needs Node.js 18 or newer.</p>
<h2>Tools</h2>
<ul class="long" style="margin:0 0 6px 18px">
<li><code>search_skills</code>: find skills for a task. Low-risk skills only, unless you ask for flagged ones too.</li>
<li><code>get_skill</code>: one skill's repo, license, last commit, scan result (scripts, hooks, MCP servers, outside hosts) and install commands.</li>
<li><code>check_repo</code>: look up any GitHub repo before installing a skill someone sent you.</li>
</ul>
<p>Try: <em>"Find a safe skill for making slides"</em> or <em>"Is github.com/obra/superpowers safe to install?"</em></p>
<h2>Privacy and safety</h2>
<ul class="long" style="margin:0 0 6px 18px">
<li>Read-only: it downloads SkillNest's public files from <a href="/api/">skillnest.dev/api/v1/</a> and searches them on your machine.</li>
<li>It never runs commands, installs anything or writes files. Install commands are shown to you, not run.</li>
<li>No account, no tracking.</li>
</ul>
<p class="long">The scan is automated pattern matching, not a security audit. It can miss things and can flag harmless code. See <a href="/safety/">how the scan works</a>.</p>
</section>
</div>"""
    return layout(title="SkillNest MCP Server: Find Safe Claude Code Skills in Your Agent",
                  description="Free MCP server: search safety-scanned Claude Code skills, check any skill repo and get install commands from Claude Code, Cursor or any MCP client. Read-only.",
                  body=body, canonical="/tools/skillnest-mcp/", noindex=not PUBLISHED)
