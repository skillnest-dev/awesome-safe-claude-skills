"""Claude Code setup and troubleshooting guides (Dec 2026).

Facts checked against the official docs at code.claude.com/docs (settings, hooks, sub-agents,
statusline, permission-modes, cli-reference, troubleshoot-install) on Dec 17, 2026.
"""

SETUP = [
{
 "slug": "claude-code-command-not-found",
 "title": "\"claude: command not found\" After Installing Claude Code: Fix",
 "desc": "Fix 'zsh: command not found: claude' or 'claude is not recognized' after installing Claude Code: add ~/.local/bin to PATH on macOS, Linux and Windows.",
 "h1": "Fix \"command not found: claude\" After Installing Claude Code",
 "answer": "The native installer puts the program at <code>~/.local/bin/claude</code> (macOS/Linux) or <code>%USERPROFILE%\\.local\\bin\\claude.exe</code> (Windows) but does not change your PATH. Add that folder to PATH: on macOS with Zsh run <code>echo 'export PATH=\"$HOME/.local/bin:$PATH\"' &gt;&gt; ~/.zshrc</code> then <code>source ~/.zshrc</code>, and open a new terminal.",
 "intro": "The install finished, but typing <code>claude</code> prints <code>zsh: command not found: claude</code> on macOS, <code>bash: claude: command not found</code> on Linux, or <code>'claude' is not recognized as an internal or external command</code> on Windows. In almost every case Claude Code is installed fine and your shell just can't see the folder it lives in. The installer even says so under <em>Setup notes</em>: <code>Native installation exists but ~/.local/bin is not in your PATH.</code>",
 "steps": [
  "<strong>Check the program exists.</strong> macOS/Linux: <code>ls -la ~/.local/bin/claude</code>. Windows PowerShell: <code>Test-Path \"$env:USERPROFILE\\.local\\bin\\claude.exe\"</code>. If it's missing, the install didn't finish: run it again with <code>curl -fsSL https://claude.ai/install.sh | bash</code> (macOS/Linux) or <code>irm https://claude.ai/install.ps1 | iex</code> (PowerShell).",
  "<strong>Check your PATH.</strong> macOS/Linux: <code>echo $PATH | tr ':' '\\n' | grep -Fx \"$HOME/.local/bin\"</code>. Windows: <code>$env:PATH -split ';' | Select-String '\\.local\\\\bin'</code>. No output means the folder is missing.",
  "<strong>Add it (Zsh, the macOS default):</strong> <code>echo 'export PATH=\"$HOME/.local/bin:$PATH\"' &gt;&gt; ~/.zshrc</code> then <code>source ~/.zshrc</code>. <strong>Bash on Linux:</strong> same line into <code>~/.bashrc</code>. <strong>Bash on macOS:</strong> use <code>~/.bash_profile</code>, because Terminal starts a login shell that ignores <code>~/.bashrc</code>.",
  "<strong>Windows:</strong> <code>$currentPath = [Environment]::GetEnvironmentVariable('PATH', 'User')</code>, then <code>[Environment]::SetEnvironmentVariable('PATH', \"$currentPath;$env:USERPROFILE\\.local\\bin\", 'User')</code>, then restart the terminal.",
  "<strong>Verify:</strong> open a <em>new</em> terminal window and run <code>claude --version</code>. If <code>claude</code> starts but something else is wrong, run <code>claude doctor</code> for an automated check.",
 ],
 "picks": [],
 "pick_notes": {},
 "pitfalls": [
  ("Old terminal window", "A window that was already open keeps its old PATH, and an editor's built-in terminal inherits the editor's PATH. Open a new window, or quit and reopen VS Code/Cursor."),
  ("Line went to the wrong file", "Run <code>echo $0</code> to see which shell you use, then add the line to that shell's file. <code>grep -n '.local/bin' ~/.zshrc</code> shows whether it was saved."),
  ("permission denied: ~/.zshrc", "Your user can't write the file. Check the owner with <code>ls -l ~/.zshrc</code>; fix with <code>sudo chown $(whoami) ~/.zshrc</code> or <code>chmod u+w ~/.zshrc</code>."),
  ("Only installed the VS Code extension", "The extension bundles a private copy of the CLI and does not add <code>claude</code> to PATH. Run the standalone installer to use it from a terminal."),
 ],
 "faq": [
  ("Where does Claude Code install on Mac?", "The native installer places the launcher at <code>~/.local/bin/claude</code>, a link into <code>~/.local/share/claude/versions/</code>."),
  ("Should I install with npm instead?", "The native installer is the documented method. If you have both an npm and a native install, remove one so <code>claude</code> doesn't resolve to an old copy."),
  ("Homebrew says the cask doesn't exist", "Your Homebrew index is stale: run <code>brew update</code>, then <code>brew install --cask claude-code</code>."),
 ],
 "related": [("/how-to/claude-code-settings-json/", "settings.json location"), ("/blog/install-claude-code-skills-windows/", "Skills on Windows"), ("/how-to/claude-code-mcp-failed-to-connect/", "MCP failed to connect")],
},
{
 "slug": "claude-code-dangerously-skip-permissions",
 "title": "claude --dangerously-skip-permissions: What It Skips & Safer Options",
 "desc": "What --dangerously-skip-permissions (bypassPermissions mode) does in Claude Code, what it still blocks, why it fails as root, and safer alternatives like auto mode and allow rules.",
 "h1": "--dangerously-skip-permissions in Claude Code: What It Really Does",
 "answer": "<code>claude --dangerously-skip-permissions</code> starts Claude Code in <strong>bypassPermissions</strong> mode: tool calls run without asking, including edits and shell commands. Deny rules and explicit <code>ask</code> rules still apply. Anthropic says to use it only in isolated containers or VMs. For everyday work, <code>--permission-mode auto</code> or <code>acceptEdits</code> with allow rules is safer.",
 "intro": "Permission prompts are the main thing that slows Claude Code down, so this flag is popular. It is also the one setting that lets a prompt-injected instruction run unreviewed on your machine. This page explains exactly what the flag skips, what it still stops, and the alternatives most people actually want.",
 "steps": [
  "<strong>One session:</strong> <code>claude --dangerously-skip-permissions</code> (same as <code>claude --permission-mode bypassPermissions</code>). Interactive sessions show a one-time warning; accepting it saves <code>skipDangerousModePermissionPrompt: true</code> in <code>~/.claude/settings.json</code>.",
  "<strong>Keep it available but off:</strong> <code>claude --allow-dangerously-skip-permissions</code> adds bypass to the <code>Shift+Tab</code> mode cycle without starting in it. You can't switch into bypass from a session that didn't enable it at start.",
  "<strong>As a default:</strong> set <code>\"permissions\": {\"defaultMode\": \"bypassPermissions\"}</code> in <code>~/.claude/settings.json</code>. Project files (<code>.claude/settings.json</code>, <code>.claude/settings.local.json</code>) can't turn it on, so a cloned repo can't silently enable it.",
  "<strong>Unattended runs:</strong> <code>claude -p \"&lt;prompt&gt;\" --dangerously-skip-permissions</code>, inside a container, VM or sandbox, as a non-root user.",
  "<strong>Check the mode:</strong> the status bar shows <code>⏵⏵ bypass permissions on</code>.",
 ],
 "body_extra": """<h2>What it still stops</h2>
<ul>
<li><strong>Deny rules</strong> from any settings file still block. <strong>Allow rules have no effect</strong> in this mode, since everything is allowed.</li>
<li>Explicit <code>ask</code> rules, questions Claude asks you, and MCP tools that require user interaction.</li>
<li>Recognised dangerous <code>rm</code>/<code>rmdir</code> commands on critical paths.</li>
<li>Reads or writes outside the working directories if your settings block them.</li>
</ul>
<h2>Safer options that remove most prompts</h2>
<table><thead><tr><th>Mode / setting</th><th>What runs without asking</th></tr></thead><tbody>
<tr><td><code>--permission-mode auto</code></td><td>Everything, with a classifier reviewing actions and blocking risky ones</td></tr>
<tr><td><code>--permission-mode acceptEdits</code></td><td>File edits and common filesystem commands (<code>mkdir</code>, <code>mv</code>, <code>cp</code>…), not arbitrary shell commands</td></tr>
<tr><td>Allow rules, e.g. <code>\"Bash(npm run test *)\"</code></td><td>Only the commands you list</td></tr>
<tr><td><code>--permission-mode dontAsk</code> + <code>--allowedTools</code></td><td>Pre-approved tools only; anything else is denied (good for CI)</td></tr>
</tbody></table>""",
 "picks": [],
 "pick_notes": {},
 "pitfalls": [
  ("cannot be used with root/sudo privileges", "On Linux and macOS the flag refuses to run as root or under sudo. Run Claude Code as a normal user; in containers, create a non-root user."),
  ("Set it in the project settings and nothing changed", "<code>bypassPermissions</code> as <code>defaultMode</code> only works from user settings, <code>--settings</code> or managed settings, not from project files."),
  ("Your company blocks it", "Admins can set <code>permissions.disableBypassPermissionsMode</code> to <code>\"disable\"</code> in managed settings; then the flag won't work."),
  ("Using it on your real machine", "Prompt injection from a web page, issue or file can then run commands unchecked. Prefer auto mode or a dev container."),
 ],
 "faq": [
  ("Is --dangerously-skip-permissions the same as YOLO mode?", "Yes, that's the nickname. The official mode name is <code>bypassPermissions</code>."),
  ("How do I turn it off?", "Start a new session without the flag, or remove <code>defaultMode</code> from <code>~/.claude/settings.json</code>. <code>Shift+Tab</code> switches to another mode inside a session."),
  ("Does it work in VS Code?", "The VS Code extension needs its <em>Allow dangerously skip permissions</em> setting turned on first."),
 ],
 "related": [("/how-to/claude-code-settings-json/", "settings.json and permissions"), ("/how-to/claude-code-hooks/", "Block commands with hooks"), ("/safety/", "Skill safety scan")],
},
{
 "slug": "claude-code-settings-json",
 "title": "Claude Code settings.json Location, Precedence & Permission Rules",
 "desc": "Where Claude Code's settings.json files live on Mac, Linux and Windows, which one wins (user, project, local, managed), and how to write allow/deny permission rules.",
 "h1": "Claude Code settings.json: Where It Is and Which File Wins",
 "answer": "Claude Code reads <code>~/.claude/settings.json</code> (you, every project), <code>.claude/settings.json</code> (the project, committed for your team), <code>.claude/settings.local.json</code> (you, this project only) and managed settings from your organization. Precedence, highest first: managed, command line <code>--settings</code>, project local, shared project, user. Lists such as <code>permissions.allow</code> merge across files.",
 "intro": "Installing Claude Code doesn't create any settings file, which is why people go looking for it. Claude Code writes <code>~/.claude/settings.json</code> the first time you save a preference, and <code>.claude/settings.local.json</code> when you answer a permission prompt with \"Yes, and don't ask again\". On Windows, <code>~</code> means <code>%USERPROFILE%</code>.",
 "steps": [
  "<strong>Pick the scope.</strong> Personal preferences and your own permission rules go in <code>~/.claude/settings.json</code>; team permissions, hooks and plugins in <code>.claude/settings.json</code> (commit it); personal overrides for one project in <code>.claude/settings.local.json</code>.",
  "<strong>Edit it as strict JSON</strong> (no comments, no trailing commas). Add <code>\"$schema\": \"https://json.schemastore.org/claude-code-settings.json\"</code> at the top for autocomplete in VS Code and Cursor.",
  "<strong>Example: allow tests, block .env reads</strong>: <code>{\"permissions\": {\"allow\": [\"Bash(npm run lint)\", \"Bash(npm run test *)\"], \"deny\": [\"Read(./.env)\", \"Read(./.env.*)\"]}}</code>.",
  "<strong>Or use the menu:</strong> <code>/config</code> inside Claude Code changes common options and saves them for you.",
  "<strong>Confirm it loaded:</strong> run <code>/status</code> and look at the <code>Setting sources</code> line. Most edits apply to the running session without a restart; <code>model</code> waits for a new session (use <code>/model</code> to switch now).",
 ],
 "body_extra": """<h2>Which file wins</h2>
<ol>
<li><strong>Managed settings</strong> (your organization) &mdash; nothing overrides these</li>
<li><strong>Command line</strong>: <code>claude --settings '{...}'</code>, one session only</li>
<li><strong>Project local</strong>: <code>.claude/settings.local.json</code></li>
<li><strong>Shared project</strong>: <code>.claude/settings.json</code></li>
<li><strong>User</strong>: <code>~/.claude/settings.json</code></li>
</ol>
<p>Single values (like <code>model</code>) come from the highest file that sets them. Lists (like <code>permissions.allow</code>) are combined, so every file can add rules. Not everything lives here: MCP servers and your account state are in <code>~/.claude.json</code>, a separate file Claude Code manages itself.</p>""",
 "picks": [],
 "pick_notes": {},
 "pitfalls": [
  ("Settings Error at startup", "The file isn't valid JSON (often a comment or trailing comma). Claude Code offers to fix it; <code>claude doctor</code> lists each rejected entry."),
  ("Teammates don't get your committed allow rules", "<code>permissions.allow</code> in a repo file applies only after each person trusts the folder. <code>deny</code> and <code>ask</code> rules apply right away."),
  ("A setting is ignored", "A higher level sets the same key, or the key can't be set from that file: e.g. <code>defaultMode: \"bypassPermissions\"</code> doesn't work from project files."),
  ("Committed your local file by accident", "Claude Code adds <code>**/.claude/settings.local.json</code> to your global git excludes when it creates it, but not if you made the file by hand: add it to <code>.gitignore</code>."),
 ],
 "faq": [
  ("Where is Claude Code's config file on Mac?", "<code>~/.claude/settings.json</code>, i.e. <code>/Users/you/.claude/settings.json</code>. Create it if it doesn't exist."),
  ("Where are MCP servers configured?", "In <code>~/.claude.json</code> for your user, or a project <code>.mcp.json</code>, not in settings.json. See the MCP config guide."),
  ("Can I move the .claude folder?", "Set the <code>CLAUDE_CONFIG_DIR</code> environment variable; Claude Code then keeps settings, history and plugins there."),
 ],
 "related": [("/how-to/claude-code-mcp-config-location/", "MCP config location"), ("/how-to/claude-code-hooks/", "Hooks"), ("/how-to/claude-code-dangerously-skip-permissions/", "Skip permission prompts")],
},
{
 "slug": "claude-code-hooks",
 "title": "Claude Code Hooks: Setup Guide with Working Examples",
 "desc": "How to set up Claude Code hooks in settings.json: event names, matchers, exit code 2 to block, CLAUDE_PROJECT_DIR, and examples that lint after edits and block rm -rf.",
 "h1": "How to Set Up Claude Code Hooks (with Examples)",
 "answer": "Hooks are shell commands Claude Code runs at fixed points, such as <code>PreToolUse</code> (before a tool runs) or <code>PostToolUse</code> (after). Add them under <code>\"hooks\"</code> in <code>.claude/settings.json</code> or <code>~/.claude/settings.json</code>: event → matcher (e.g. <code>\"Edit|Write\"</code>) → <code>{\"type\": \"command\", \"command\": \"...\"}</code>. A hook that exits with code <strong>2</strong> blocks the action.",
 "intro": "Skills and CLAUDE.md are instructions Claude may or may not follow. Hooks are guaranteed: they run every time the event fires, which makes them the right tool for formatting, linting, notifications and hard safety rules.",
 "steps": [
  "<strong>Pick the file.</strong> <code>.claude/settings.json</code> for a hook the whole team should get, <code>~/.claude/settings.json</code> for all your projects, <code>.claude/settings.local.json</code> for just you in one project.",
  "<strong>Lint after every edit:</strong> <code>{\"hooks\": {\"PostToolUse\": [{\"matcher\": \"Edit|Write\", \"hooks\": [{\"type\": \"command\", \"command\": \"${CLAUDE_PROJECT_DIR}/.claude/hooks/lint.sh\"}]}]}}</code>.",
  "<strong>Write the script</strong> in <code>.claude/hooks/</code>, make it executable with <code>chmod +x</code>. It receives the event as JSON on stdin; read fields with <code>jq</code>, e.g. <code>jq -r '.tool_input.command'</code>.",
  "<strong>Block something:</strong> in a <code>PreToolUse</code> hook with matcher <code>\"Bash\"</code>, exit with code <code>2</code> and print the reason to stderr when the command matches what you want to stop.",
  "<strong>Check it's registered:</strong> type <code>/hooks</code> in Claude Code to browse every configured hook and the file it came from. Settings edits apply without a restart.",
 ],
 "body_extra": """<h2>Events you'll use most</h2>
<table><thead><tr><th>Event</th><th>Fires</th><th>Typical use</th></tr></thead><tbody>
<tr><td><code>PreToolUse</code></td><td>Before a tool call</td><td>Block dangerous commands, protect files</td></tr>
<tr><td><code>PostToolUse</code></td><td>After a tool call succeeds</td><td>Format or lint edited files</td></tr>
<tr><td><code>UserPromptSubmit</code></td><td>When you send a prompt</td><td>Add context, reject prompts</td></tr>
<tr><td><code>Notification</code></td><td>When Claude needs your attention</td><td>Desktop or phone notifications</td></tr>
<tr><td><code>Stop</code></td><td>When Claude finishes responding</td><td>Run tests, play a sound</td></tr>
<tr><td><code>SessionStart</code> / <code>SessionEnd</code></td><td>Session begins / ends</td><td>Load context, clean up</td></tr>
</tbody></table>
<h2>Exit codes</h2>
<ul><li><code>0</code>: success; JSON printed to stdout is applied, no output means no decision.</li>
<li><code>2</code>: blocking error; on events that can block, the action stops and stderr is shown as the reason.</li>
<li>Anything else: a non-blocking error; the action continues.</li></ul>""",
 "picks": ["cc-safety-net"],
 "pick_notes": {"cc-safety-net": "Ready-made hooks that block destructive commands."},
 "pitfalls": [
  ("Hook never fires", "Check the matcher matches the tool name exactly (<code>Edit|Write</code>, <code>Bash</code>) and that <code>/hooks</code> lists it. An unknown event name is skipped with a Settings Warning."),
  ("Permission denied running the script", "Make it executable: <code>chmod +x .claude/hooks/your-script.sh</code>."),
  ("Relative path breaks in subfolders", "Use <code>${CLAUDE_PROJECT_DIR}</code> in the command path instead of a relative path."),
  ("Need to turn them all off", "Set <code>\"disableAllHooks\": true</code> in a settings file."),
 ],
 "faq": [
  ("Hooks vs skills: which should I use?", "Use a hook when something must happen every time (format, block, notify). Use a skill when Claude should know <em>how</em> to do a task and decide when."),
  ("How long can a hook run?", "Command hooks time out after 600 seconds by default."),
  ("Can a skill or plugin ship hooks?", "Yes. Plugins can include <code>hooks/hooks.json</code>, and skill or subagent frontmatter can define hooks scoped to them."),
 ],
 "related": [("/how-to/claude-code-settings-json/", "settings.json"), ("/how-to/claude-code-dangerously-skip-permissions/", "Permission modes"), ("/best/security/", "Security skills")],
},
{
 "slug": "claude-code-subagents",
 "title": "Claude Code Subagents: Create, Configure & Use Custom Agents",
 "desc": "How to create Claude Code subagents in .claude/agents/: file format, frontmatter (name, description, tools, model), how Claude picks one, and how to call one explicitly.",
 "h1": "How to Create and Use Subagents in Claude Code",
 "answer": "A subagent is a Markdown file in <code>.claude/agents/</code> (project) or <code>~/.claude/agents/</code> (all projects) with YAML frontmatter: <code>name</code> and <code>description</code> are required; <code>tools</code> and <code>model</code> are optional. The body is its system prompt. Claude delegates automatically based on the description, or you can ask for it by name or @-mention it.",
 "intro": "Subagents run in their own context window with their own instructions and tool limits. That keeps big searches, test runs or reviews out of your main conversation, and lets you give a reviewer read-only tools.",
 "steps": [
  "<strong>Create the folder:</strong> <code>mkdir -p .claude/agents</code> (or <code>~/.claude/agents</code> for every project).",
  "<strong>Add a file</strong>, e.g. <code>.claude/agents/code-reviewer.md</code>, starting with frontmatter: <code>name: code-reviewer</code>, <code>description: Reviews code for quality and best practices</code>, <code>tools: Read, Glob, Grep</code>, <code>model: sonnet</code>, then the prompt below the closing <code>---</code>.",
  "<strong>Write a sharp description.</strong> Claude chooses subagents from it; adding \"use proactively\" encourages delegation.",
  "<strong>Use it:</strong> just ask (\"use the code-reviewer subagent on my last commit\"), @-mention it, or run a whole session as it with <code>claude --agent code-reviewer</code>.",
  "<strong>No restart needed:</strong> Claude Code watches the agents folders and picks up changes.",
 ],
 "picks": [],
 "pick_notes": {},
 "pitfalls": [
  ("Subagent is ignored", "Files missing <code>name</code> or <code>description</code>, or with broken YAML, are skipped. Field names are camelCase; unknown fields are silently ignored."),
  ("Two agents with the same name", "Priority: managed &gt; <code>--agents</code> flag &gt; project <code>.claude/agents/</code> &gt; user <code>~/.claude/agents/</code> &gt; plugins. The <code>name</code> field is the identity, not the file path."),
  ("It can do too much", "List only the tools it needs in <code>tools</code>; omitting the field gives it every tool. <code>disallowedTools</code> removes specific ones."),
 ],
 "faq": [
  ("Subagent vs skill?", "A skill adds instructions to the current conversation. A subagent is a separate worker with its own context, tools and model, which reports back."),
  ("Which models can a subagent use?", "<code>model</code> accepts an alias like <code>sonnet</code>, <code>opus</code> or <code>haiku</code>, a full model ID, or <code>inherit</code> to use the main session's model."),
  ("Where do plugin subagents show up?", "With a scoped name such as <code>my-plugin:code-reviewer</code>."),
 ],
 "related": [("/how-to/claude-code-custom-slash-commands/", "Custom slash commands"), ("/how-to/claude-code-hooks/", "Hooks"), ("/how-to/claude-code-code-review/", "Code review")],
},
{
 "slug": "claude-code-custom-slash-commands",
 "title": "Claude Code Custom Slash Commands: Create Your Own /commands",
 "desc": "Create custom slash commands in Claude Code with .claude/commands/*.md or a skill folder, pass arguments with $ARGUMENTS, and share them with your team.",
 "h1": "How to Create Custom Slash Commands in Claude Code",
 "answer": "Save a Markdown file as <code>.claude/commands/deploy.md</code> (project) or <code>~/.claude/commands/deploy.md</code> (all projects) and Claude Code gives you <code>/deploy</code>. Commands and skills are now the same system: <code>.claude/skills/deploy/SKILL.md</code> also creates <code>/deploy</code>, and adds a description Claude can use to run it on its own.",
 "intro": "A custom command saves a prompt you keep retyping: \"review the staged diff\", \"write the changelog\", \"deploy to staging\". Put the instructions in a file once and run them with a slash.",
 "steps": [
  "<strong>Create the folder:</strong> <code>mkdir -p .claude/commands</code> in your project (commit it to share with the team), or <code>~/.claude/commands</code> for yourself.",
  "<strong>Write the prompt</strong> in <code>.claude/commands/changelog.md</code>, e.g. \"Read the commits since the last tag and write a CHANGELOG entry grouped by feature, fix and chore.\"",
  "<strong>Take input with <code>$ARGUMENTS</code>:</strong> \"Fix GitHub issue #$ARGUMENTS and add a test\" lets you run <code>/fix-issue 123</code>.",
  "<strong>Want Claude to use it without being asked?</strong> Make it a skill instead: <code>.claude/skills/changelog/SKILL.md</code> with frontmatter <code>name</code> and <code>description</code>. It still works as <code>/changelog</code>.",
  "<strong>Run it:</strong> type <code>/</code> in Claude Code and pick it from the menu. New files are picked up without a restart.",
 ],
 "picks": ["skill-creator"],
 "pick_notes": {"skill-creator": "Anthropic's skill that drafts and tests a SKILL.md for you."},
 "pitfalls": [
  ("Command doesn't appear", "Check the path: <code>.claude/commands/name.md</code> directly, or <code>.claude/skills/name/SKILL.md</code> in its own folder. Validate a SKILL.md with the <a href='/tools/skill-md-validator/'>validator</a>."),
  ("Same name in two places", "A personal skill or command replaces a project one with the same name; rename one of them."),
  ("Claude never runs it on its own", "Plain command files only run when you type them. Use a skill with a clear <code>description</code> if you want automatic use."),
 ],
 "faq": [
  ("Are custom commands deprecated?", "No. They were merged into skills: existing <code>.claude/commands/</code> files keep working, and skills add optional extras such as supporting files."),
  ("Can I use commands from a plugin?", "Yes. Plugin commands are namespaced, e.g. <code>/plugin-name:command</code>."),
  ("Do custom commands work in Codex or Cursor?", "Skills use the shared SKILL.md format and work in other agents that support it; <code>.claude/commands/</code> files are Claude Code specific."),
 ],
 "related": [("/blog/how-to-install-claude-skills/", "Install skills"), ("/blog/claude-code-skill-not-loading/", "Skill not loading"), ("/how-to/claude-code-subagents/", "Subagents")],
},
{
 "slug": "claude-code-resume-session",
 "title": "Resume a Claude Code Session: --continue, --resume & /resume",
 "desc": "How to resume a previous Claude Code conversation: claude -c for the last session, claude --resume to pick one, named sessions, /resume inside a session and --fork-session.",
 "h1": "How to Resume a Previous Session in Claude Code",
 "answer": "Run <code>claude -c</code> (<code>--continue</code>) to reopen the most recent conversation in the current folder, or <code>claude --resume</code> to pick from a list. Name sessions with <code>claude -n \"auth-refactor\"</code> or <code>/rename</code>, then return with <code>claude -r \"auth-refactor\"</code>. Inside Claude Code, <code>/resume</code> opens the same picker.",
 "intro": "Closed the terminal, hit a crash, or want to pick up yesterday's work with its full context? Claude Code keeps session transcripts on your machine, per folder, so you can reopen them.",
 "steps": [
  "<strong>Go to the same project folder</strong>: sessions are listed per directory.",
  "<strong>Last session:</strong> <code>claude --continue</code> (or <code>claude -c</code>).",
  "<strong>Pick one:</strong> <code>claude --resume</code> opens a picker; or <code>/resume</code> inside a running session.",
  "<strong>Named sessions:</strong> start with <code>claude -n \"my-feature\"</code> or run <code>/rename my-feature</code>, then <code>claude -r \"my-feature\"</code> later. You can add a first prompt: <code>claude -r \"my-feature\" \"finish the PR\"</code>.",
  "<strong>Branch instead of continuing:</strong> add <code>--fork-session</code> to start a new session ID from the old conversation.",
 ],
 "picks": [],
 "pick_notes": {},
 "pitfalls": [
  ("-c opens the wrong conversation", "It takes the most recent one in the current directory and skips <code>claude -p</code> runs; use <code>--resume</code> to choose."),
  ("Memory warning in a long session", "Restart and run <code>claude --continue</code> to carry on in a fresh process."),
  ("Context is full when you come back", "Run <code>/compact</code> to summarise, or <code>/clear</code> if the old conversation isn't needed."),
 ],
 "faq": [
  ("Where are Claude Code sessions stored?", "Locally on your machine under the Claude Code config folder (<code>~/.claude</code> by default), per project."),
  ("Can I resume a session in the desktop app?", "Yes: <code>claude --desktop --continue</code> opens the latest session in the Claude desktop app."),
  ("Does resuming cost tokens?", "The next message sends the restored conversation as context, so long sessions cost more; compact first if you don't need all of it."),
 ],
 "related": [("/how-to/claude-code-statusline/", "Status line"), ("/how-to/claude-code-settings-json/", "settings.json"), ("/how-to/claude-code-command-not-found/", "command not found fix")],
},
{
 "slug": "claude-code-statusline",
 "title": "Claude Code Custom Status Line: /statusline Setup & Examples",
 "desc": "Add a custom status line to Claude Code with /statusline or a script: show model, folder, git branch and context usage. settings.json format and the JSON fields available.",
 "h1": "How to Customize the Claude Code Status Line",
 "answer": "Run <code>/statusline</code> and describe what you want (\"show model name and context percentage with a progress bar\"); Claude Code writes a script in <code>~/.claude/</code> and updates your settings. To do it by hand, add <code>\"statusLine\": {\"type\": \"command\", \"command\": \"~/.claude/statusline.sh\"}</code> to settings.json; the script gets session JSON on stdin and prints the line.",
 "intro": "The status line is a bar at the bottom of Claude Code that shows whatever your script prints. The most useful thing to put there is context usage, so you know when to compact, plus model and git branch.",
 "steps": [
  "<strong>Fastest:</strong> <code>/statusline show model name, git branch and context percentage</code>. Remove it later with <code>/statusline delete</code>.",
  "<strong>One-liner without a script:</strong> <code>\"statusLine\": {\"type\": \"command\", \"command\": \"jq -r '\\\"[\\\\(.model.display_name)] \\\\(.context_window.used_percentage // 0)% context\\\"'\"}</code>.",
  "<strong>Script version:</strong> save <code>~/.claude/statusline.sh</code> that reads stdin with <code>input=$(cat)</code>, extracts <code>.model.display_name</code>, <code>.workspace.current_dir</code> and <code>.context_window.used_percentage</code> with <code>jq</code>, and echoes a line. Then <code>chmod +x ~/.claude/statusline.sh</code>.",
  "<strong>Point settings at it:</strong> <code>\"statusLine\": {\"type\": \"command\", \"command\": \"~/.claude/statusline.sh\", \"padding\": 2}</code> in <code>~/.claude/settings.json</code>.",
  "<strong>Show a clock or live data?</strong> Add <code>\"refreshInterval\": 5</code> to re-run every 5 seconds; otherwise it updates on session events.",
 ],
 "picks": [],
 "pick_notes": {},
 "pitfalls": [
  ("Status line is blank", "Run the script by hand with sample JSON piped in; check it's executable and that <code>jq</code> is installed."),
  ("Shows null", "Use a fallback in jq, e.g. <code>.context_window.used_percentage // 0</code>; some fields are absent early in a session or outside git."),
  ("Hints disappeared from the footer", "With a custom status line, Claude Code hides some footer hints such as <code>? for shortcuts</code>. That's expected."),
 ],
 "faq": [
  ("What data can the status line show?", "Model, current and project directory, added directories, git repo and worktree info, context window usage, and session cost and duration."),
  ("Where is the status line configured?", "In the <code>statusLine</code> key of a settings file, usually <code>~/.claude/settings.json</code>."),
  ("Does it work on Windows?", "Yes, with a command your shell can run, such as a PowerShell script."),
 ],
 "related": [("/how-to/claude-code-settings-json/", "settings.json"), ("/how-to/claude-code-hooks/", "Hooks"), ("/how-to/claude-code-resume-session/", "Resume sessions")],
},
]
