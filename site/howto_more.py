"""More /how-to/ guides, picked from Search Console queries the site already shows for."""

MORE = [
{
 "slug": "anthropic-official-skills",
 "title": "Anthropic Official Skills (anthropics/skills): Install Guide",
 "desc": "What is in Anthropic's official skills repo on GitHub, how to install it in Claude Code with the plugin marketplace or git clone, and how it differs from Skilljar courses.",
 "h1": "Anthropic's Official Skills Repo: What's Inside and How to Install It",
 "answer": "Anthropic publishes its own skills at <code>github.com/anthropics/skills</code>. In Claude Code, run <code>/plugin marketplace add anthropics/skills</code>, then <code>/plugin install document-skills@anthropic-agent-skills</code> for the Word, PDF, PowerPoint and Excel skills, or <code>example-skills@anthropic-agent-skills</code> for the rest. On paid claude.ai plans these skills are already built in.",
 "intro": "The repository is Anthropic's reference set of Agent Skills: the document skills Claude uses to create real files, plus examples for creative, development and enterprise work. Many people land on it by searching the GitHub URL or pasting <code>git clone https://github.com/anthropics/skills.git</code> into Google. This page explains what you get and the cleanest way to install it. Note that <strong>Anthropic Skilljar</strong> (anthropic.skilljar.com) is something else: it hosts Anthropic's free training courses, not installable skills.",
 "steps": [
  "<strong>Add the marketplace</strong> inside Claude Code: <code>/plugin marketplace add anthropics/skills</code>.",
  "<strong>Install a bundle</strong>: <code>/plugin install document-skills@anthropic-agent-skills</code> (docx, pdf, pptx, xlsx) and/or <code>/plugin install example-skills@anthropic-agent-skills</code>. You can also pick them from <code>/plugin</code> → Browse and install plugins.",
  "<strong>Prefer plain folders?</strong> Clone once and copy only the skills you want: <code>git clone --depth 1 https://github.com/anthropics/skills.git /tmp/anthropic-skills</code>, then <code>cp -r /tmp/anthropic-skills/skills/pdf ~/.claude/skills/</code>.",
  "<strong>Start a new session</strong> and ask for a task the skill covers (\"turn report.md into a PDF\"). Skills load when a session starts.",
  "<strong>Using claude.ai or the API instead?</strong> Paid claude.ai plans already include these skills, and the API can use Anthropic's pre-built skills too. No install needed there.",
 ],
 "picks": ["pptx", "pdf", "docx", "xlsx", "skill-creator"],
 "pick_notes": {
  "pptx": "Create and edit PowerPoint decks.",
  "pdf": "Read, merge, split, fill and create PDFs.",
  "docx": "Create and edit Word documents, including tracked changes.",
  "xlsx": "Spreadsheets with real formulas and formatting.",
  "skill-creator": "Helps you write and test your own skills.",
 },
 "pitfalls": [
  ("Cloned the whole repo into ~/.claude/skills", "Each skill must be its own folder directly under <code>~/.claude/skills/</code> (for example <code>~/.claude/skills/pdf/SKILL.md</code>). Copy single skill folders, not the repo."),
  ("Plugin install says marketplace not found", "Add the marketplace first, and use the exact name <code>anthropic-agent-skills</code> after the @."),
  ("Expecting guaranteed behaviour", "Anthropic labels the repo as demonstration and educational material; behaviour in your setup can differ."),
 ],
 "faq": [
  ("Are Anthropic's skills free?", "Yes. The repository is public, and its README says many skills, including the four document skills, are Apache 2.0. Check the license file inside each skill before reusing it."),
  ("What is Anthropic Skilljar?", "anthropic.skilljar.com is Anthropic's training site with free courses about Claude. It is unrelated to installing skills from the anthropics/skills repository."),
  ("Do these skills work in Codex or Cursor?", "Skills use the open SKILL.md format, so most work in other agents that support it: copy the folder into that agent's skills directory."),
 ],
 "related": [("/how-to/claude-code-powerpoint/", "PowerPoint"), ("/how-to/claude-code-pdf/", "PDF"), ("/blog/how-to-install-claude-skills/", "Install any skill")],
},
{
 "slug": "karpathy-claude-md",
 "title": "Karpathy CLAUDE.md (andrej-karpathy-skills): Rules & Install",
 "desc": "What the viral andrej-karpathy-skills CLAUDE.md contains, its four rules for AI coding, and how to install it as a Claude Code plugin or a CLAUDE.md file.",
 "h1": "The Karpathy CLAUDE.md: Four Rules and How to Install Them",
 "answer": "<strong>andrej-karpathy-skills</strong> is a single CLAUDE.md file by developer Forrest Chang, based on Andrej Karpathy's public observations about how AI coding agents fail. It is not written by Karpathy. Install it with <code>/plugin marketplace add forrestchang/andrej-karpathy-skills</code> and <code>/plugin install andrej-karpathy-skills@karpathy-skills</code>, or download the file into your project with curl.",
 "intro": "Karpathy described the habits that make coding agents frustrating: making silent assumptions, overcomplicating code and touching lines nobody asked them to change. The repository turns those complaints into short rules Claude Code reads at the start of every session. It became one of the most-starred Claude Code repositories because it is one file, takes a minute to install and changes behaviour you notice in your diffs.",
 "steps": [
  "<strong>As a plugin (all projects):</strong> in Claude Code run <code>/plugin marketplace add forrestchang/andrej-karpathy-skills</code>, then <code>/plugin install andrej-karpathy-skills@karpathy-skills</code>.",
  "<strong>As a file (one project):</strong> <code>curl -o CLAUDE.md https://raw.githubusercontent.com/forrestchang/andrej-karpathy-skills/main/CLAUDE.md</code> in the project root.",
  "<strong>Already have a CLAUDE.md?</strong> Append instead of overwriting: <code>echo \"\" &gt;&gt; CLAUDE.md</code>, then <code>curl https://raw.githubusercontent.com/forrestchang/andrej-karpathy-skills/main/CLAUDE.md &gt;&gt; CLAUDE.md</code>.",
  "<strong>Or with the skills CLI:</strong> <code>npx skills add forrestchang/andrej-karpathy-skills</code>.",
  "<strong>Start a new session</strong> and give Claude a real task; look at how small and focused the diff is.",
 ],
 "body_extra": """<h2>The four rules</h2>
<ol>
<li><strong>Think before coding.</strong> State assumptions, surface trade-offs and ask when something is unclear, instead of guessing silently.</li>
<li><strong>Simplicity first.</strong> Write the least code that solves the problem: no speculative abstractions or features nobody asked for.</li>
<li><strong>Surgical changes.</strong> Touch only what the task needs; don't reformat, rename or "improve" unrelated code.</li>
<li><strong>Goal-driven execution.</strong> Turn the request into checkable success criteria (often tests) and loop until they pass.</li>
</ol>
<p>The rules trade a little speed for fewer wrong turns, so they matter most on non-trivial work. For a one-line fix they barely change anything.</p>""",
 "picks": [],
 "pick_notes": {},
 "pitfalls": [
  ("Overwrote your existing CLAUDE.md", "Use the append command, or merge the rules by hand; keep your project's own instructions at the top."),
  ("Claude asks more questions now", "That is rule 1 working. Give clearer success criteria up front, or say which assumptions are fine."),
  ("Rules seem ignored", "CLAUDE.md is read when a session starts, so start a new one. Very long CLAUDE.md files dilute every rule; keep yours short."),
 ],
 "faq": [
  ("Did Andrej Karpathy write this CLAUDE.md?", "No. Forrest Chang wrote it, based on Karpathy's posts about LLM coding pitfalls. The name refers to the source of the ideas."),
  ("Is it a skill or a CLAUDE.md?", "Both: the repo ships the CLAUDE.md file, a packaged skill version and a Cursor rule, so you can pick the format your tool reads."),
  ("Does it work with Cursor or Codex?", "Yes. The repo includes a Cursor rule, and the same text can go in AGENTS.md for Codex."),
 ],
 "related": [("/how-to/claude-code-code-review/", "Code review"), ("/blog/how-to-install-claude-skills/", "Install skills"), ("/how-to/anthropic-official-skills/", "Anthropic's official skills")],
},
]
