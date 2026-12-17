"""Claude Code guides, batch 2 (Dec 2026): errors, install, context, models, IDE, MCP.

Facts checked against code.claude.com/docs (errors, setup, memory, model-config, permission-modes,
vs-code-troubleshooting, mcp, context-window, statusline) on Dec 17, 2026.
"""

SETUP2 = [
{
 "slug": "claude-code-529-overloaded",
 "title": "Claude Code \"API Error: Repeated 529 Overloaded errors\": Fix",
 "desc": "What 'Repeated 529 Overloaded errors' and 'Opus is experiencing high load' mean in Claude Code, why it isn't your usage limit, and how to keep working with /model.",
 "h1": "Fix \"API Error: Repeated 529 Overloaded errors\" in Claude Code",
 "answer": "A 529 means the API is temporarily at capacity for everyone, and Claude Code has already retried several times before showing it. It is <strong>not</strong> your usage limit and doesn't count against your quota. Check <code>status.claude.com</code>, wait a few minutes, or run <code>/model</code> and switch to another model: capacity is tracked per model.",
 "intro": "You'll see this as <code>API Error: Repeated 529 Overloaded errors</code>, or as a softer prompt such as <code>Opus is experiencing high load, please use /model to switch to Sonnet</code>. Both are the same thing: too many requests for that model right now. Claude Code retries server errors, overloads and timeouts up to 10 times with exponential backoff before it shows the message, so reinstalling or restarting won't help.",
 "steps": [
  "<strong>Check status:</strong> open <code>status.claude.com</code> (or the provider status page named in the message) for a capacity notice.",
  "<strong>Switch model to keep working:</strong> run <code>/model sonnet</code> (or <code>/model</code> to pick). Each model has separate capacity, so another one is often fine.",
  "<strong>Or wait a few minutes</strong> and send the message again; the session and your work are intact.",
  "<strong>In the Claude desktop app</strong> the message reads <code>Opus is experiencing high load. Switch to Sonnet.</code>: use the app's model picker.",
  "<strong>Stop it happening again:</strong> start with <code>claude --fallback-model sonnet,haiku</code> so Claude Code switches automatically when the main model is overloaded, or save the chain with the <code>fallbackModel</code> setting.",
 ],
 "body_extra": """<h2>529 vs other errors</h2>
<table><thead><tr><th>Message</th><th>What it means</th><th>Your quota?</th></tr></thead><tbody>
<tr><td><code>Repeated 529 Overloaded errors</code></td><td>Model at capacity for all users</td><td>No</td></tr>
<tr><td><code>API Error: 500 Internal server error</code></td><td>Temporary server error</td><td>No</td></tr>
<tr><td><code>You've hit your session limit · resets …</code></td><td>Your plan's usage window ran out</td><td>Yes &mdash; see <a href="/how-to/claude-code-usage-limit/">usage limits</a></td></tr>
<tr><td><code>Context limit reached · /compact or /clear</code></td><td>Conversation too long for the model</td><td>No &mdash; see <a href="/how-to/claude-code-prompt-too-long/">prompt too long</a></td></tr>
</tbody></table>""",
 "picks": [],
 "pick_notes": {},
 "pitfalls": [
  ("Thinking you've been rate-limited", "A 529 isn't a usage limit. Upgrading your plan or waiting for a reset doesn't change it; another model or a few minutes does."),
  ("Restarting Claude Code repeatedly", "Not needed: Claude Code already retries. Switching model in the same session keeps your context."),
  ("Switching models mid-task costs more", "Each model has its own prompt cache, so the first request after a switch re-reads the conversation uncached."),
 ],
 "faq": [
  ("Does a 529 error use up my Claude limit?", "No. Anthropic's docs say a 529 doesn't count against your quota."),
  ("Why does it say Opus is experiencing high load?", "Capacity is per model. When one model is busy, Claude Code suggests switching to another with <code>/model</code>."),
  ("How long do 529 errors last?", "Usually minutes. Check status.claude.com for an active incident."),
 ],
 "related": [("/how-to/claude-code-usage-limit/", "Usage limit reached"), ("/how-to/claude-code-change-model/", "Change model"), ("/how-to/claude-code-prompt-too-long/", "Prompt is too long")],
},
{
 "slug": "claude-code-usage-limit",
 "title": "Claude Code \"You've hit your session limit\": Reset Times & Fixes",
 "desc": "What Claude Code's session, weekly, Opus and Sonnet limits mean, when they reset, how to check usage with /usage, and how to keep working: wait, switch model or add usage credits.",
 "h1": "Claude Code Usage Limits: \"You've Hit Your Session Limit\" Explained",
 "answer": "Subscription plans include a rolling usage allowance. When it runs out, Claude Code shows <code>You've hit your session limit · resets 3:45pm</code> (or weekly, Opus or Sonnet limit) and blocks requests until that time. Run <code>/usage</code> to see limits and reset times. Session and weekly limits are shared across models; for an Opus or Sonnet limit, <code>/model</code> to another family keeps you working.",
 "intro": "There are four messages and they behave differently: the session and weekly limits cover every model, while the Opus and Sonnet limits only cover that model family. Usage counts against the session and weekly windows at the same time, so one heavy burst can use up the weekly allowance before the session window resets.",
 "steps": [
  "<strong>Read the reset time</strong> in the message, e.g. <code>resets Mon 12:00am</code>.",
  "<strong>Check your usage:</strong> run <code>/usage</code> to see each limit and when it resets.",
  "<strong>Opus or Sonnet limit?</strong> Run <code>/model</code> and pick a model outside that family to continue now.",
  "<strong>Let it continue on its own:</strong> in an interactive session on a claude.ai plan, Claude Code can wait and pick the task up shortly after the reset. Keep the session open.",
  "<strong>Need it now:</strong> <code>/usage-credits</code> buys extra usage on Pro, Max and Ultra, or requests it from your admin on Team and Enterprise. Higher base limits need a bigger plan.",
 ],
 "body_extra": """<h2>Which limit did you hit?</h2>
<table><thead><tr><th>Message</th><th>Applies to</th><th>Does /model help?</th></tr></thead><tbody>
<tr><td><code>You've hit your session limit</code></td><td>All models, rolling window</td><td>No</td></tr>
<tr><td><code>You've hit your weekly limit</code></td><td>All models, weekly window</td><td>No</td></tr>
<tr><td><code>You've hit your Opus limit</code></td><td>Opus models only</td><td>Yes, switch to Sonnet</td></tr>
<tr><td><code>You've hit your Sonnet limit</code></td><td>Sonnet models only</td><td>Yes, switch to another family</td></tr>
</tbody></table>
<h2>Make your allowance last</h2>
<ul><li>Run <code>/clear</code> between unrelated tasks instead of carrying one huge conversation.</li>
<li>Use <code>/compact</code> at natural breaks; see <a href="/how-to/claude-code-compact/">/compact and the context window</a>.</li>
<li>Use a lighter model for simple work: <a href="/how-to/claude-code-change-model/">change model</a>.</li>
<li>Watch usage live: a <a href="/how-to/claude-code-statusline/">custom status line</a> can show your 5-hour and 7-day percentages.</li></ul>""",
 "picks": [],
 "pick_notes": {},
 "pitfalls": [
  ("Switching models after a session limit", "Doesn't work: session and weekly limits are shared by every model. Only the Opus and Sonnet limits are per family."),
  ("Confusing it with a 529 error", "<code>Repeated 529 Overloaded</code> is server capacity, not your quota. See the 529 guide."),
  ("Auto-continue stopped", "After three automatic continuations Claude Code stops and shows <code>/rate-limit-options</code> to choose what to do next."),
 ],
 "faq": [
  ("When does the Claude Code limit reset?", "At the time printed in the message, e.g. <code>resets 3:45pm</code>. <code>/usage</code> shows every reset time."),
  ("Does Claude Code warn before the limit?", "Yes, with messages like <code>You've used 85% of your session limit · resets 3:45pm</code>."),
  ("Is the limit shared with claude.ai chat?", "Your subscription's usage covers Claude Code and the Claude apps; check claude.ai/settings/usage."),
 ],
 "related": [("/how-to/claude-code-529-overloaded/", "529 Overloaded"), ("/how-to/claude-code-compact/", "/compact"), ("/how-to/claude-code-change-model/", "Change model")],
},
{
 "slug": "claude-code-prompt-too-long",
 "title": "Claude Code \"Prompt is too long\" / \"Context limit reached\": Fix",
 "desc": "Fix 'Prompt is too long' and 'Context limit reached · /compact or /clear to continue' in Claude Code: /compact, /clear, /context, disable unused MCP servers and trim CLAUDE.md.",
 "h1": "Fix \"Prompt is too long\" in Claude Code",
 "answer": "The conversation plus attached files no longer fits the model's context window. Run <code>/compact</code> to summarize earlier turns, or <code>/clear</code> to start fresh. If <code>/compact</code> says <code>Not enough messages to compact.</code>, one huge paste or file filled the window: <code>/clear</code> and resend less, then run <code>/context</code> to see what else is taking space.",
 "intro": "In an interactive session the error appears as <code>Context limit reached · /compact or /clear to continue</code>. Auto-compact normally prevents it, so seeing it usually means auto-compact is off, a single message was enormous, or what loads at startup (MCP tools, big CLAUDE.md files) leaves too little room.",
 "steps": [
  "<strong>Summarize:</strong> <code>/compact</code>. To steer what survives: <code>/compact keep only the plan and the diff</code>.",
  "<strong>Start fresh</strong> if the old conversation isn't needed: <code>/clear</code>.",
  "<strong>See what's using space:</strong> <code>/context</code> breaks the window down into system prompt, tools, memory files and messages.",
  "<strong>Cut startup weight:</strong> <code>/mcp disable &lt;name&gt;</code> for servers you aren't using; shorten big CLAUDE.md files or move parts into path-scoped rules.",
  "<strong>Turn auto-compact back on</strong> in <code>/config</code> if you disabled it.",
 ],
 "body_extra": """<h2>What the variants mean</h2>
<ul>
<li><code>Prompt is too long · automatic compaction failed: …</code> &mdash; fix the error it names first (e.g. model unavailable, auth); <code>/compact</code> fails the same way until then.</li>
<li><code>Prompt is too long · this conversation is a single exchange</code> &mdash; there are no earlier turns to summarize. Send less content or reduce attached files and tools.</li>
<li><code>Autocompact is thrashing</code> &mdash; a file or tool output refills the window right after each compaction. Ask Claude to read the file in smaller chunks, or move that work to a <a href="/how-to/claude-code-subagents/">subagent</a>.</li>
</ul>""",
 "picks": [],
 "pick_notes": {},
 "pitfalls": [
  ("Pasting a whole log or dataset", "Save it to a file and ask Claude to read the relevant part, instead of pasting it into the prompt."),
  ("Dozens of MCP servers enabled", "Every server's tool definitions load into context. Disable the ones this project doesn't need."),
  ("Huge CLAUDE.md", "Anthropic recommends under 200 lines per CLAUDE.md. Imports don't reduce the cost; path-scoped rules do."),
 ],
 "faq": [
  ("What does /compact keep?", "A summary of the conversation, plus your project CLAUDE.md, current skills, the plan from plan mode and up to five recently edited files are reloaded."),
  ("Is this the same as a usage limit?", "No. It's about one conversation's size, not your plan's allowance."),
  ("Should I switch to a 1M context model?", "It helps for very large work, but compacting and clearing between tasks is cheaper and keeps Claude focused."),
 ],
 "related": [("/how-to/claude-code-compact/", "/compact explained"), ("/how-to/claude-md/", "Writing CLAUDE.md"), ("/how-to/claude-code-mcp-failed-to-connect/", "MCP servers")],
},
{
 "slug": "claude-code-compact",
 "title": "Claude Code /compact, /clear & /context: Manage the Context Window",
 "desc": "When to use /compact vs /clear in Claude Code, how to steer a compaction, what survives it, and how /context shows what fills the context window.",
 "h1": "/compact, /clear and /context in Claude Code",
 "answer": "<code>/compact</code> replaces the conversation history with a summary so you can keep going; <code>/clear</code> starts a fresh conversation; <code>/context</code> shows what's filling the window. Compact at natural breaks between steps of one task, clear between unrelated tasks, and add focus instructions such as <code>/compact keep the API design decisions</code>.",
 "intro": "Long sessions slow down, cost more and make Claude less precise as the context fills with old tool output. Claude Code auto-compacts near the limit, but choosing when to compact yourself keeps the parts you care about and avoids a mid-task pause.",
 "steps": [
  "<strong>Check the window:</strong> <code>/context</code> lists system prompt, tools, memory files and messages with their sizes.",
  "<strong>Compact with a focus:</strong> <code>/compact keep only the plan, the open TODOs and the final diff</code>.",
  "<strong>Clear between tasks:</strong> <code>/clear</code> when you move to something unrelated. Your CLAUDE.md still loads.",
  "<strong>Go back instead of forward:</strong> if a path went wrong, <code>/rewind</code> to an earlier turn rather than compacting the mistake into the summary.",
  "<strong>Keep auto-compact on</strong> (<code>/config</code> → Auto-compact). It's the safety net that prevents <a href='/how-to/claude-code-prompt-too-long/'>Prompt is too long</a>.",
 ],
 "body_extra": """<h2>What survives /compact</h2>
<ul>
<li>System prompt and output style; project-root CLAUDE.md, unscoped rules and auto memory (reloaded from disk).</li>
<li>Your current skill descriptions, and the plan written in plan mode.</li>
<li>Up to five of the most recently modified files Claude read or edited.</li>
<li>Path-scoped rules and nested CLAUDE.md files reload when Claude touches a matching file again.</li>
</ul>
<p>Put rules that must never be lost in the project-root CLAUDE.md, not in a path-scoped rule.</p>""",
 "picks": [],
 "pick_notes": {},
 "pitfalls": [
  ("Not enough messages to compact.", "The conversation is a single exchange. <code>/clear</code> and resend with less pasted text."),
  ("Claude forgot a decision after compacting", "Put lasting decisions in CLAUDE.md, or tell /compact what to keep."),
  ("Compacting an old resumed session is slow", "After the prompt cache expires, the summary request reprocesses the whole history. Compact before you take a long break."),
 ],
 "faq": [
  ("Does /clear delete my session?", "No. The old conversation stays in history and can be reopened with <code>/resume</code>."),
  ("Does /compact cost tokens?", "Yes, a summary request; while the cache is warm it costs a fraction of the full context."),
  ("Can I turn auto-compact off?", "Yes in <code>/config</code>, but then you must run /compact yourself before the window fills."),
 ],
 "related": [("/how-to/claude-code-prompt-too-long/", "Prompt is too long"), ("/how-to/claude-code-resume-session/", "Resume sessions"), ("/how-to/claude-md/", "CLAUDE.md")],
},
{
 "slug": "install-claude-code-windows",
 "title": "Install Claude Code on Windows (PowerShell, CMD or WinGet)",
 "desc": "Install Claude Code natively on Windows 10/11 with PowerShell, CMD or WinGet, whether you need Git for Windows, how to fix PATH errors, and when to use WSL instead.",
 "h1": "How to Install Claude Code on Windows",
 "answer": "In PowerShell run <code>irm https://claude.ai/install.ps1 | iex</code>; in CMD run <code>curl -fsSL https://claude.ai/install.cmd -o install.cmd &amp;&amp; install.cmd &amp;&amp; del install.cmd</code>; or use <code>winget install Anthropic.ClaudeCode</code>. Then open a new terminal and run <code>claude</code>. Admin rights aren't needed. Git for Windows is optional but recommended so Claude can use Bash.",
 "intro": "Claude Code runs natively on Windows 10 1809+ and Windows 11, or inside WSL. Native is simplest for Windows projects; WSL 2 is better for Linux toolchains and is the only Windows option that supports sandboxing. You need a paid Claude plan (Pro, Max, Team, Enterprise) or an API/Console account; the free plan doesn't include Claude Code.",
 "steps": [
  "<strong>Open PowerShell</strong> (prompt starts with <code>PS C:\\</code>) and run <code>irm https://claude.ai/install.ps1 | iex</code>. In CMD use the <code>install.cmd</code> command above.",
  "<strong>Optional: install Git for Windows</strong> from git-scm.com. Claude Code then uses Git Bash for its Bash tool; without it, it runs commands through PowerShell.",
  "<strong>Open a new terminal</strong> and run <code>claude --version</code>. If you get <code>'claude' is not recognized</code>, follow the <a href='/how-to/claude-code-command-not-found/'>PATH fix</a>.",
  "<strong>Start it in your project:</strong> <code>cd C:\\path\\to\\project</code> then <code>claude</code>, and sign in in the browser.",
  "<strong>Health check:</strong> <code>claude doctor</code> reports install problems and settings errors.",
 ],
 "body_extra": """<h2>Native Windows or WSL?</h2>
<table><thead><tr><th>Option</th><th>Needs</th><th>Sandboxing</th><th>Use when</th></tr></thead><tbody>
<tr><td>Native Windows</td><td>Nothing (Git for Windows optional)</td><td>No</td><td>Windows projects and tools</td></tr>
<tr><td>WSL 2</td><td>WSL 2 enabled</td><td>Yes</td><td>Linux toolchains, sandboxed commands</td></tr>
<tr><td>WSL 1</td><td>WSL 1 enabled</td><td>No</td><td>Only if WSL 2 is unavailable</td></tr>
</tbody></table>
<p>For WSL, see <a href="/how-to/claude-code-wsl/">Claude Code in WSL</a>.</p>""",
 "picks": [],
 "pick_notes": {},
 "pitfalls": [
  ("The token '&&' is not a valid statement separator", "You pasted the CMD command into PowerShell. Use the <code>irm … | iex</code> command instead."),
  ("'irm' is not recognized", "You're in CMD. Use the <code>curl … install.cmd</code> command, or switch to PowerShell."),
  ("Claude can't find Git Bash", "Set <code>\"env\": {\"CLAUDE_CODE_GIT_BASH_PATH\": \"C:\\\\Program Files\\\\Git\\\\bin\\\\bash.exe\"}</code> in <code>%USERPROFILE%\\.claude\\settings.json</code>."),
  ("WinGet version is old", "WinGet installs don't auto-update: run <code>winget upgrade Anthropic.ClaudeCode</code>."),
 ],
 "faq": [
  ("Does Claude Code work on Windows without WSL?", "Yes. Native Windows is supported; WSL is optional."),
  ("Where are Claude Code's settings on Windows?", "<code>%USERPROFILE%\\.claude\\settings.json</code>. See the settings.json guide."),
  ("How do I uninstall it on Windows?", "Delete <code>%USERPROFILE%\\.local\\bin\\claude.exe</code> and <code>%USERPROFILE%\\.local\\share\\claude</code>, or <code>winget uninstall Anthropic.ClaudeCode</code>."),
 ],
 "related": [("/how-to/claude-code-wsl/", "Claude Code in WSL"), ("/how-to/claude-code-command-not-found/", "'claude' is not recognized"), ("/blog/install-claude-code-skills-windows/", "Install skills on Windows")],
},
{
 "slug": "claude-code-wsl",
 "title": "Claude Code in WSL: Install, Slow Search & Windows Files",
 "desc": "Run Claude Code inside WSL 2 on Windows: install command, why to keep projects in /home not /mnt/c, slow or incomplete search fixes, and WSL vs native Windows.",
 "h1": "How to Run Claude Code in WSL",
 "answer": "Open your WSL distribution (Ubuntu, etc.) and run the Linux installer there: <code>curl -fsSL https://claude.ai/install.sh | bash</code>. Install and launch <code>claude</code> inside the WSL terminal, not from PowerShell. Keep projects on the Linux filesystem (<code>/home/you/…</code>), not <code>/mnt/c/</code>, for fast, complete file search.",
 "intro": "WSL 2 gives Claude Code a real Linux environment on Windows and supports Claude Code's sandboxing, which native Windows and WSL 1 don't. WSL setups also don't need Git for Windows.",
 "steps": [
  "<strong>Enable WSL 2</strong> and install a distribution if you haven't (e.g. <code>wsl --install</code> in an admin PowerShell, then reboot).",
  "<strong>Open the WSL terminal</strong> and run <code>curl -fsSL https://claude.ai/install.sh | bash</code>.",
  "<strong>Fix PATH if needed:</strong> <code>echo 'export PATH=\"$HOME/.local/bin:$PATH\"' &gt;&gt; ~/.bashrc &amp;&amp; source ~/.bashrc</code>.",
  "<strong>Move the project into Linux:</strong> <code>git clone</code> into <code>~/code/…</code> instead of working in <code>/mnt/c/Users/…</code>.",
  "<strong>Run</strong> <code>claude</code> in the project folder and sign in.",
 ],
 "picks": [],
 "pick_notes": {},
 "pitfalls": [
  ("Search misses files or is slow", "Cross-filesystem reads from <code>/mnt/c/</code> are slow and can return fewer matches. Move the project to <code>/home/</code>, or search with a narrower path."),
  ("Ran claude from PowerShell", "That starts a Windows install (or none). Inside WSL, always run it from the Linux shell."),
  ("Corporate proxy blocks the installer", "Set <code>HTTP_PROXY</code> and <code>HTTPS_PROXY</code> in the WSL shell before running the install command."),
 ],
 "faq": [
  ("WSL or native Windows for Claude Code?", "Native for Windows-only projects; WSL 2 for Linux toolchains, Docker-style workflows and sandboxing."),
  ("Does Claude Code work in WSL 1?", "Yes, but without sandboxing. Use WSL 2 if you can."),
  ("Can VS Code on Windows use Claude Code in WSL?", "Yes, open the folder with VS Code's WSL connection and use the extension or the integrated terminal there."),
 ],
 "related": [("/how-to/install-claude-code-windows/", "Install on Windows"), ("/how-to/claude-code-command-not-found/", "command not found"), ("/how-to/claude-code-vscode-extension-not-working/", "VS Code extension")],
},
{
 "slug": "claude-code-plan-mode",
 "title": "Claude Code Plan Mode: How to Use It (Shift+Tab, /plan)",
 "desc": "Use plan mode in Claude Code: enter with Shift+Tab, /plan or --permission-mode plan, review and edit the plan with Ctrl+G, and approve it into auto or manual mode.",
 "h1": "How to Use Plan Mode in Claude Code",
 "answer": "Plan mode lets Claude read files and explore, then propose a plan before changing anything. Press <code>Shift+Tab</code> to cycle into it, type <code>/plan &lt;task&gt;</code>, or start with <code>claude --permission-mode plan</code>. When the plan is ready, approve it, ask Claude to keep planning, or press <code>Ctrl+G</code> to edit it in your editor first.",
 "intro": "For anything bigger than a one-file fix, planning first prevents Claude from charging down the wrong path. You review the approach in minutes instead of reviewing a wrong diff later.",
 "steps": [
  "<strong>Enter plan mode:</strong> <code>Shift+Tab</code> until the mode shows plan, or <code>/plan refactor the auth module to use JWT</code>, or <code>claude --permission-mode plan</code>.",
  "<strong>Describe the goal and constraints</strong>; Claude reads code and asks questions instead of editing.",
  "<strong>Edit the plan if needed:</strong> press <code>Ctrl+G</code> to open it in your default editor.",
  "<strong>Approve:</strong> pick <em>Yes, and use auto mode</em> (or <em>Yes, auto-accept edits</em>), or <em>Yes, manually approve edits</em> to review each change. <em>No, keep planning</em> keeps iterating.",
  "<strong>Make it the default</strong> with <code>\"permissions\": {\"defaultMode\": \"plan\"}</code> in settings.json.",
 ],
 "picks": [],
 "pick_notes": {},
 "pitfalls": [
  ("Plan mode is off after resuming", "Switch the mode back to plan before your next message."),
  ("Plan lost after /compact", "It isn't: the plan written in plan mode is reloaded from disk after compaction."),
  ("Want a stronger model for planning only", "The <code>opusplan</code> model setting uses Opus in plan mode and Sonnet for the work: <code>/model opusplan</code>."),
 ],
 "faq": [
  ("Can Claude edit files in plan mode?", "No. It explores and plans; edits happen after you approve the plan."),
  ("Is plan mode available in VS Code?", "Yes: switch the permission mode to Plan in the chat panel, or type <code>/plan</code> and your task. The plan opens as a Markdown document you can comment on."),
  ("What's the difference between plan and auto mode?", "Plan mode is read-only until you approve. Auto mode runs actions with a classifier reviewing them in the background."),
 ],
 "related": [("/how-to/claude-code-dangerously-skip-permissions/", "Permission modes"), ("/how-to/claude-code-change-model/", "opusplan and models"), ("/how-to/claude-code-subagents/", "Subagents")],
},
{
 "slug": "claude-md",
 "title": "How to Write a CLAUDE.md File (Locations, /init, Imports, Rules)",
 "desc": "Write an effective CLAUDE.md for Claude Code: where the files go, /init to generate one, @imports, .claude/rules with paths, CLAUDE.local.md, AGENTS.md, and the 200-line guideline.",
 "h1": "How to Write a Good CLAUDE.md for Claude Code",
 "answer": "CLAUDE.md is a Markdown file of standing instructions Claude reads at the start of every session. Put team instructions in <code>./CLAUDE.md</code> (or <code>./.claude/CLAUDE.md</code>), personal ones for every project in <code>~/.claude/CLAUDE.md</code>, and private project notes in <code>./CLAUDE.local.md</code>. Run <code>/init</code> to generate a first draft, then keep it under about 200 lines.",
 "intro": "A good CLAUDE.md holds what Claude can't discover by reading the code: build and test commands, conventions, \"never do X\" rules and where things live. A bloated one costs context on every request and makes Claude follow each rule less reliably.",
 "steps": [
  "<strong>Generate a start:</strong> run <code>/init</code> in the project. Claude analyzes the codebase and writes build commands, test instructions and conventions. If a CLAUDE.md exists, it suggests improvements instead.",
  "<strong>Edit it down:</strong> keep concrete, checkable instructions (\"run <code>pnpm test</code> before committing\") and delete anything obvious from the code.",
  "<strong>Split by area:</strong> put topic files in <code>.claude/rules/</code> (e.g. <code>testing.md</code>). Add <code>paths:</code> frontmatter such as <code>- \"src/api/**/*.ts\"</code> so a rule loads only when Claude touches matching files.",
  "<strong>Reuse docs:</strong> import with <code>@docs/architecture.md</code>. Relative paths resolve from the CLAUDE.md file; imports can nest up to four hops.",
  "<strong>Personal notes:</strong> <code>CLAUDE.local.md</code> at the project root, added to <code>.gitignore</code>.",
 ],
 "body_extra": """<h2>Where CLAUDE.md files go</h2>
<table><thead><tr><th>File</th><th>Who it's for</th></tr></thead><tbody>
<tr><td><code>~/.claude/CLAUDE.md</code></td><td>You, in every project</td></tr>
<tr><td><code>./CLAUDE.md</code> or <code>./.claude/CLAUDE.md</code></td><td>Everyone on the project (commit it)</td></tr>
<tr><td><code>./CLAUDE.local.md</code></td><td>You, this project only (gitignore it)</td></tr>
<tr><td><code>.claude/rules/*.md</code></td><td>Topic rules, optionally scoped with <code>paths:</code></td></tr>
</tbody></table>
<p>Files in parent directories load at launch and are concatenated, not overridden; files in subfolders load when Claude works there. If your repo only has an <code>AGENTS.md</code> (used by Codex and other agents), Claude Code reads that instead.</p>""",
 "picks": ["andrej-karpathy-skills"],
 "pick_notes": {"andrej-karpathy-skills": "A popular four-rule CLAUDE.md you can append to your own."},
 "pitfalls": [
  ("Rules contradict each other", "Claude may pick one arbitrarily. Review CLAUDE.md, nested files and <code>.claude/rules/</code> together and remove conflicts."),
  ("Imports to save context", "Imported files load with the CLAUDE.md that imports them, so they don't reduce context. Path-scoped rules do."),
  ("Windows import paths", "Use forward slashes: <code>@C:/Users/me/docs/api.md</code>. Backslashes don't load."),
  ("CLAUDE.md placed at the filesystem root", "Claude Code skips the root when checking parents; put it in your project folder."),
 ],
 "faq": [
  ("How long should CLAUDE.md be?", "Anthropic's guidance is under 200 lines per file; longer files consume more context and reduce adherence."),
  ("CLAUDE.md vs auto memory?", "You write CLAUDE.md (instructions). Auto memory is notes Claude writes itself from your corrections; browse it with <code>/memory</code>."),
  ("Can I use one file for Claude Code and Codex?", "Yes: keep instructions in AGENTS.md and import it from CLAUDE.md, or rely on Claude Code reading AGENTS.md when there's no CLAUDE.md."),
 ],
 "related": [("/how-to/karpathy-claude-md/", "Karpathy CLAUDE.md"), ("/how-to/claude-code-custom-slash-commands/", "Custom commands"), ("/how-to/claude-code-compact/", "Context window")],
},
{
 "slug": "claude-code-change-model",
 "title": "How to Change the Model in Claude Code (/model, --model, opusplan)",
 "desc": "Switch models in Claude Code with /model, claude --model or settings.json: aliases sonnet, opus, haiku, fable and opusplan, effort levels with /effort, and 1M context.",
 "h1": "How to Change the Model in Claude Code",
 "answer": "Type <code>/model</code> for a picker (Enter saves it as your default, <code>s</code> switches for this session only) or <code>/model sonnet</code> directly. Start a session on a model with <code>claude --model opus</code>, or set <code>\"model\": \"sonnet\"</code> in settings.json. Aliases: <code>sonnet</code>, <code>opus</code>, <code>haiku</code>, <code>fable</code>, <code>opusplan</code>, <code>default</code>.",
 "intro": "Matching the model to the job is the biggest lever on speed and usage: a lighter model for quick edits and questions, the strongest for hard debugging and architecture.",
 "steps": [
  "<strong>In a session:</strong> <code>/model</code> opens the picker, or <code>/model opus</code> switches at once.",
  "<strong>For one launch:</strong> <code>claude --model sonnet</code>. This overrides settings and <code>ANTHROPIC_MODEL</code>.",
  "<strong>As your default:</strong> pick in <code>/model</code> and press Enter, or set <code>\"model\"</code> in <code>~/.claude/settings.json</code>.",
  "<strong>Plan with one, build with another:</strong> <code>/model opusplan</code> uses Opus in plan mode and Sonnet for execution.",
  "<strong>Adjust thinking effort:</strong> <code>/effort low|medium|high|xhigh|max</code>.",
 ],
 "body_extra": """<h2>Which setting wins</h2>
<ol><li><code>/model</code> during a session</li><li><code>claude --model</code> at startup</li><li><code>ANTHROPIC_MODEL</code> environment variable</li><li><code>\"model\"</code> in a settings file</li></ol>
<p>A model change takes effect for new requests right away, but each model has its own prompt cache, so the first message after switching re-reads the conversation uncached.</p>""",
 "picks": [],
 "pick_notes": {},
 "pitfalls": [
  ("New sessions start on a different model", "Something higher in the list sets it: an <code>ANTHROPIC_MODEL</code> export, a <code>--model</code> alias in your shell, or a project settings file."),
  ("Claude Opus is not available with the Claude Pro plan", "Your plan doesn't include that model. Pick another in <code>/model</code>."),
  ("Editing settings.json mid-session doesn't switch", "<code>model</code> is read at session start; use <code>/model</code> to switch now."),
 ],
 "faq": [
  ("What is the default model in Claude Code?", "It depends on your plan and provider; the <code>default</code> alias always means your account's runtime default."),
  ("What is opusplan?", "A setting that uses Opus while planning and Sonnet when executing the plan."),
  ("Can a subagent use a different model?", "Yes: set <code>model:</code> in the subagent's frontmatter."),
 ],
 "related": [("/how-to/claude-code-plan-mode/", "Plan mode"), ("/how-to/claude-code-usage-limit/", "Usage limits"), ("/how-to/claude-code-529-overloaded/", "529 Overloaded")],
},
{
 "slug": "claude-code-vscode-extension-not-working",
 "title": "Claude Code VS Code Extension Not Working? Fixes for Common Errors",
 "desc": "Fix the Claude Code VS Code extension: icon not showing, blank chat panel, 'Not logged in', 'Could not locate the Claude CLI on PATH', and 'claude' not found in the terminal.",
 "h1": "Claude Code VS Code Extension Not Working: Fixes",
 "answer": "Update the extension in the Extensions view, then run <strong>Developer: Reload Window</strong> from the Command Palette (<code>Cmd/Ctrl+Shift+P</code>). If the Claude icon is missing: open a file, trust the workspace (the extension doesn't run in Restricted Mode), check VS Code is 1.94.0 or later, and temporarily disable other AI extensions.",
 "intro": "Most extension problems are fixed by an update plus a window reload. The rest come down to workspace trust, sign-in, or confusion between the extension's private CLI copy and the <code>claude</code> command in your terminal.",
 "steps": [
  "<strong>Update and reload:</strong> update \"Claude Code\" in the Extensions view, then <strong>Developer: Reload Window</strong>.",
  "<strong>Icon missing:</strong> open any file, run <strong>Workspaces: Manage Workspace Trust</strong> to trust the folder, confirm VS Code ≥ 1.94.0 in About, and disable other AI extensions to test for a conflict.",
  "<strong>Can't install it:</strong> search \"Claude Code\" with <code>Ctrl+Shift+X</code>; if it's not listed (e.g. in some forks), download the <code>.vsix</code> from Open VSX and run <strong>Extensions: Install from VSIX</strong>.",
  "<strong>Blank chat panel:</strong> update and reload; if it persists, run <strong>Claude Code: Show Logs</strong> and report the issue.",
  "<strong><code>claude</code> not found in the integrated terminal:</strong> the extension doesn't add the CLI to PATH. Install the standalone CLI and fix PATH.",
 ],
 "picks": [],
 "pick_notes": {},
 "pitfalls": [
  ("Not logged in · Please run /login", "Sign in on the screen that opens; if none opens, reload the window."),
  ("Using ANTHROPIC_API_KEY but VS Code asks to sign in", "Install the standalone CLI, run <code>claude</code> in that shell to approve the key, then start VS Code from that shell with <code>code .</code>."),
  ("This session is still open somewhere else", "Exit <code>claude</code> in the other terminal or window first, or wait about 10 minutes before choosing Open here anyway."),
  ("Extension comes back after uninstall", "Running <code>/ide</code> from the CLI reinstalls it; set <code>autoInstallIdeExtension</code> to false in <code>~/.claude.json</code>."),
 ],
 "faq": [
  ("Does the Claude Code extension work in Cursor?", "It's distributed on Open VSX too, so VS Code-based editors can install it from there."),
  ("Do the extension and CLI share settings?", "Yes: both read <code>~/.claude/settings.json</code> and share session history."),
  ("How do I report an extension bug?", "Type <code>/bug</code> or <code>/feedback</code> in the prompt box, or use Report a problem in the command menu."),
 ],
 "related": [("/how-to/claude-code-command-not-found/", "claude not found"), ("/how-to/claude-code-settings-json/", "settings.json"), ("/blog/install-claude-skills-vscode/", "Skills in VS Code")],
},
{
 "slug": "claude-code-add-mcp-server",
 "title": "claude mcp add: Add an MCP Server to Claude Code (HTTP & stdio)",
 "desc": "Add MCP servers to Claude Code with claude mcp add: remote HTTP servers, local stdio servers with --, env vars, local/project/user scopes, .mcp.json, and /mcp to log in.",
 "h1": "How to Add an MCP Server to Claude Code",
 "answer": "Remote server: <code>claude mcp add --transport http notion https://mcp.notion.com/mcp</code>. Local server: put its command after <code>--</code>, e.g. <code>claude mcp add --transport stdio airtable --env AIRTABLE_API_KEY=KEY -- npx -y airtable-mcp-server</code>. Add <code>--scope project</code> to share it via <code>.mcp.json</code>, or <code>--scope user</code> for all your projects. Then run <code>/mcp</code> to check it and log in.",
 "intro": "MCP servers give Claude Code tools for outside systems: issue trackers, databases, design tools, browsers. Most services now offer a remote HTTP endpoint, which is the recommended transport; SSE is deprecated.",
 "steps": [
  "<strong>Find the server's URL or command</strong> in its docs.",
  "<strong>Add it:</strong> HTTP: <code>claude mcp add --transport http &lt;name&gt; &lt;url&gt;</code>, with <code>--header \"Authorization: Bearer TOKEN\"</code> if it needs a key. stdio: <code>claude mcp add --transport stdio &lt;name&gt; -- &lt;command&gt; &lt;args&gt;</code>.",
  "<strong>Choose the scope:</strong> <code>local</code> (default, this project, stored in <code>~/.claude.json</code>), <code>project</code> (shared, stored in <code>.mcp.json</code> at the repo root), <code>user</code> (all your projects, <code>~/.claude.json</code>).",
  "<strong>Check and authenticate:</strong> run <code>/mcp</code> in Claude Code to see status and sign in to OAuth servers.",
  "<strong>Manage:</strong> <code>claude mcp list</code>, <code>claude mcp get &lt;name&gt;</code>, <code>claude mcp remove &lt;name&gt;</code>.",
 ],
 "picks": ["playwright-mcp", "context7", "chrome-devtools-mcp"],
 "pick_notes": {
  "playwright-mcp": "Browser automation for testing web apps.",
  "context7": "Up-to-date library docs in context.",
  "chrome-devtools-mcp": "Lets Claude inspect pages in Chrome DevTools.",
 },
 "pitfalls": [
  ("--env right before the name is rejected", "Put another option between them, e.g. <code>--env KEY=VAL --transport stdio name -- cmd</code>."),
  ("Server times out at startup", "Raise the startup timeout: <code>MCP_TIMEOUT=10000 claude</code>. See <a href='/how-to/claude-code-mcp-failed-to-connect/'>MCP failed to connect</a>."),
  ("Too many MCP tools fill the context", "Every enabled server's tools load into context; disable unused ones with <code>/mcp disable &lt;name&gt;</code>."),
 ],
 "faq": [
  ("Where are MCP servers stored?", "Local and user scope in <code>~/.claude.json</code>; project scope in <code>.mcp.json</code> at the project root."),
  ("Can I paste a JSON config?", "Yes: <code>claude mcp add-json &lt;name&gt; '&lt;json&gt;'</code>."),
  ("MCP server or skill?", "MCP connects Claude to an outside system; a skill teaches Claude how to do a task. See our skills vs MCP guide."),
 ],
 "related": [("/how-to/claude-code-mcp-config-location/", "MCP config location"), ("/how-to/claude-code-mcp-failed-to-connect/", "MCP failed to connect"), ("/blog/claude-code-skills-vs-mcp-servers/", "Skills vs MCP")],
},
{
 "slug": "claude-code-write-tests",
 "title": "Write Unit Tests with Claude Code: Prompts, Workflow & Skills",
 "desc": "A practical workflow for writing and fixing tests with Claude Code: test-first prompts, running the suite with allow rules, hooks that run tests, and testing skills to install.",
 "h1": "How to Write Tests with Claude Code",
 "answer": "Tell Claude which test framework and command to use, ask it to write failing tests first, then make them pass, and let it run the suite itself. Pre-approve the test command with an allow rule such as <code>\"Bash(npm run test *)\"</code> so it can iterate without prompts, and put the command in CLAUDE.md so every session knows it.",
 "intro": "Claude Code is strongest at testing when it can run the tests and read the failures. The loop \"write test → run → fix → run\" is what turns a plausible-looking test file into one that actually passes and catches bugs.",
 "steps": [
  "<strong>Give it the contract:</strong> in CLAUDE.md, write the framework and command (\"Tests use pytest; run <code>pytest -q</code>\").",
  "<strong>Ask for tests first:</strong> \"Write failing tests for <code>parse_invoice()</code> covering empty input, bad dates and currency rounding. Don't change the implementation yet.\"",
  "<strong>Let it run them:</strong> add <code>\"Bash(pytest *)\"</code> or <code>\"Bash(npm run test *)\"</code> to <code>permissions.allow</code> in <code>.claude/settings.json</code>.",
  "<strong>Then implement:</strong> \"Now make the tests pass. Don't edit the tests.\"",
  "<strong>Automate:</strong> a <code>Stop</code> or <code>PostToolUse</code> <a href='/how-to/claude-code-hooks/'>hook</a> can run the suite every time Claude finishes.",
 ],
 "picks": [],
 "pick_notes": {},
 "pitfalls": [
  ("Claude edits the tests to make them pass", "Say explicitly that tests are fixed, or deny edits to the test folder with a deny rule while it implements."),
  ("Tests pass but test nothing", "Ask for edge cases and a short list of what each test proves; review assertions, not just green output."),
  ("Huge test output fills the context", "Run with quiet flags (<code>-q</code>, <code>--silent</code>) and ask Claude to rerun only failing tests."),
 ],
 "faq": [
  ("Which testing skills are worth installing?", "See our <a href='/best/testing/'>best testing skills</a> list; most add framework-specific conventions and test-first workflows."),
  ("Can Claude Code write tests for legacy code?", "Yes: ask it to write characterization tests that capture current behaviour before refactoring."),
  ("Should I use a subagent for tests?", "A test-runner subagent keeps long test output out of your main conversation."),
 ],
 "related": [("/best/testing/", "Best testing skills"), ("/how-to/claude-code-hooks/", "Hooks"), ("/how-to/claude-code-code-review/", "Code review")],
},
]
