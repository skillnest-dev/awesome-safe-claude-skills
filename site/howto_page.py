"""/how-to/ guides: one page per job people want done with Claude Code.

Each guide answers one search ("claude code powerpoint", "humanize ai text claude"...).
The prose is written per page; the skills table (stars, scan verdict, install command,
description) is filled from the directory data at build time, so numbers stay current.
"""
from __future__ import annotations

import html
import json

VERDICT = {"low": ("Low risk", "#16a34a"), "review": ("Review first", "#d97706"),
           "high": ("High risk", "#dc2626"), "not_scanned": ("Not scanned", "#64748b")}

GUIDES = [
{
 "slug": "claude-code-powerpoint",
 "title": "How to Make PowerPoint Slides with Claude Code (2026)",
 "desc": "Create and edit real .pptx decks with Claude Code: which skill to install, what to type, and how to avoid broken layouts and missing fonts.",
 "h1": "How to Make PowerPoint Slides with Claude Code",
 "answer": "Install Anthropic's official <strong>pptx</strong> skill, then ask Claude for the deck in plain words (\"make a 10-slide pitch deck from notes.md, one idea per slide\"). Claude writes a real .pptx file you can open in PowerPoint, Keynote or Google Slides. If you want web-style slides instead of a .pptx, use <strong>frontend-slides</strong>.",
 "intro": "Claude Code cannot open PowerPoint, but it can write .pptx files directly when a skill tells it how. Without a skill, Claude usually falls back to Markdown or HTML and you end up copying text into slides by hand. With one, you get an editable file with real slide layouts, so the work left for you is polish, not rebuilding.",
 "steps": [
  "<strong>Install the skill.</strong> The official pptx skill lives in Anthropic's skills repository; copy its folder into <code>~/.claude/skills/pptx/</code> (the exact command is in the table below) or add it through the plugin marketplace.",
  "<strong>Start a new Claude Code session</strong> in the folder that holds your source material (notes, a report, a CSV). Skills are picked up when a session starts.",
  "<strong>Describe the deck, not the tool.</strong> Say who it is for, how many slides, and what each slide should prove: \"8 slides for investors: problem, market size from data.csv, product, traction, team, ask\". Mentioning \"PowerPoint\" or \".pptx\" helps the skill trigger.",
  "<strong>Ask for an outline first.</strong> \"Show me the slide titles before you build it\" costs one message and saves rebuilding the whole file.",
  "<strong>Open the file and request fixes by slide number</strong> (\"slide 4: chart is too small, move the caption under it\"). Small, numbered requests work far better than \"make it look better\".",
 ],
 "picks": ["pptx", "frontend-slides", "codex-ppt-skill"],
 "pick_notes": {
  "pptx": "Best default: editable .pptx output, maintained by Anthropic.",
  "frontend-slides": "HTML slides with stronger visual design; good for talks and screen sharing, not for files your company template must accept.",
  "codex-ppt-skill": "Builds image-based slides with an image model, so slides look polished but text is part of the picture and harder to edit.",
 },
 "pitfalls": [
  ("Text overflows the slide", "Ask for a word limit per slide (\"max 30 words, 3 bullets\") and for long content to be split across slides."),
  ("Fonts look different on another computer", "Ask Claude to use fonts that ship with PowerPoint (Calibri, Arial) unless your company template says otherwise."),
  ("The skill doesn't seem to run", "Check that the folder is <code>~/.claude/skills/pptx/SKILL.md</code>, not nested one level deeper, and start a fresh session. See <a href=\"/blog/claude-code-skill-not-loading/\">skill not loading</a>."),
  ("Charts are static images", "Ask for native PowerPoint charts from your data if you need to edit numbers later."),
 ],
 "faq": [
  ("Can Claude Code edit an existing PowerPoint file?", "Yes. With the pptx skill, point Claude at the file (\"update deck.pptx: replace Q2 numbers with the ones in q3.csv\") and it edits the slides instead of starting over."),
  ("Can it use my company template?", "Usually yes: give Claude the template .pptx and ask it to build the new deck from those layouts. Check the result for spacing, since templates with unusual placeholders can confuse it."),
  ("Do I need PowerPoint installed?", "No. The skill writes the file directly; you only need PowerPoint, Keynote or Google Slides to view it."),
 ],
 "related": [("/how-to/claude-code-word-docx/", "Word documents"), ("/how-to/claude-code-excel/", "Excel"), ("/how-to/claude-code-pdf/", "PDF")],
},
{
 "slug": "claude-code-pdf",
 "title": "How to Work with PDFs in Claude Code: Best Skills (2026)",
 "desc": "Read, split, merge, fill and create PDFs with Claude Code. The skill to install, prompts that work, and fixes for scanned or locked PDFs.",
 "h1": "How to Work with PDFs in Claude Code",
 "answer": "Install Anthropic's official <strong>pdf</strong> skill. It covers the common jobs: pulling text and tables out of a PDF, merging and splitting files, filling forms and creating new PDFs. For turning a long technical book into something Claude can reference while you work, add <strong>book-to-skill</strong>.",
 "intro": "Claude can read a PDF you attach, but large or scanned files, forms and anything that needs a new PDF written back out go much better with a skill. The skill gives Claude a tested way to handle each job, so it doesn't improvise scripts that lose tables or break form fields.",
 "steps": [
  "<strong>Install the pdf skill</strong> into <code>~/.claude/skills/pdf/</code> (command in the table below).",
  "<strong>Put the PDFs in your project folder</strong> and start a new session there.",
  "<strong>Name the job and the output.</strong> \"Extract every table from report.pdf into tables.csv\", \"Merge the files in /invoices into one PDF sorted by date\", \"Fill form.pdf with the values in data.json\".",
  "<strong>For scanned PDFs, say so.</strong> Text in a scan is an image; ask Claude to run OCR first, and check numbers afterwards.",
  "<strong>Check the output file</strong>, not just Claude's summary. Open the CSV or the new PDF and spot-check a few pages.",
 ],
 "picks": ["pdf", "book-to-skill", "kami"],
 "pick_notes": {
  "pdf": "Best default for reading, splitting, merging, OCR and form filling.",
  "book-to-skill": "Turns a technical book PDF into a reference skill Claude can consult while coding.",
  "kami": "Layout rules and templates for exporting well-designed PDFs from your content.",
 },
 "pitfalls": [
  ("Tables come out jumbled", "Ask for one table at a time with the page number, and for the result as CSV so you can check columns."),
  ("Nothing is extracted from a scan", "The PDF is images; ask Claude to OCR it first."),
  ("Password-protected PDF", "Remove the protection yourself first if you are allowed to; Claude should not try to crack it."),
  ("Huge PDF fills the context", "Ask Claude to work page range by page range (\"pages 1–20 first\")."),
 ],
 "faq": [
  ("Can Claude Code fill in a PDF form?", "Yes, with the pdf skill. Give it the form and the values (a JSON or a list) and ask for a filled copy; keep the original."),
  ("Can it create a PDF from Markdown or HTML?", "Yes. Describe the layout you want; for designed documents, a layout skill like kami gives more consistent results."),
  ("Is my PDF uploaded anywhere?", "Claude Code reads files on your machine and sends the content it needs to the model, like any other file you work on. Don't use it on documents you are not allowed to share with an AI provider."),
 ],
 "related": [("/how-to/claude-code-word-docx/", "Word documents"), ("/how-to/claude-code-excel/", "Excel"), ("/how-to/claude-code-powerpoint/", "PowerPoint")],
},
{
 "slug": "claude-code-excel",
 "title": "How to Use Claude Code with Excel Spreadsheets (2026)",
 "desc": "Create and edit .xlsx files with Claude Code: formulas, formatting, cleaning messy CSVs and charts, plus the official skill to install first.",
 "h1": "How to Use Claude Code with Excel Spreadsheets",
 "answer": "Install Anthropic's official <strong>xlsx</strong> skill. Then ask Claude for the result you want (\"turn sales.csv into a workbook with a monthly summary sheet and working formulas\"). It writes a real .xlsx with formulas and formatting that you can open in Excel, Numbers or Google Sheets.",
 "intro": "Without a skill, Claude tends to compute numbers itself and paste the results as fixed values. With the xlsx skill it builds actual formulas, so the workbook keeps working when the data changes, and it handles formatting, multiple sheets and cleaning up messy CSV exports.",
 "steps": [
  "<strong>Install the xlsx skill</strong> into <code>~/.claude/skills/xlsx/</code> (command below).",
  "<strong>Start a session in the folder with your data</strong> (CSV, existing .xlsx).",
  "<strong>Say you want formulas, not values.</strong> \"Use SUMIFS for the totals so they update\" makes the intent explicit.",
  "<strong>Describe the sheets</strong>: raw data, a summary, a chart. One sentence per sheet is enough.",
  "<strong>Open the file and check one total by hand</strong> before you trust it.",
 ],
 "picks": ["xlsx", "fast-agent"],
 "pick_notes": {
  "xlsx": "Best default: formulas, formatting, multi-sheet workbooks and CSV cleanup.",
  "fast-agent": "A framework for building and evaluating agents; useful if you are automating spreadsheet work in a larger agent, not needed for everyday edits.",
 },
 "pitfalls": [
  ("Totals are fixed numbers", "Ask explicitly for formulas and check a cell: it should show =SUM(...) in the formula bar."),
  ("Dates turn into text", "Ask Claude to store dates as real Excel dates and set the number format."),
  ("Large CSV is slow", "Ask Claude to process it with a script and only write the summary into the workbook."),
  ("Macros", "The skill writes .xlsx; files with macros (.xlsm) need extra care, so ask before editing them."),
 ],
 "faq": [
  ("Can Claude Code edit an existing Excel file?", "Yes. Point it at the file and describe the change; ask it to keep the existing sheets and formatting."),
  ("Can it make charts?", "Yes, native Excel charts from your data. Say which columns and which chart type."),
  ("Does it work with Google Sheets?", "It writes .xlsx, which Google Sheets opens. Editing a live Google Sheet needs a Google connector, not this skill."),
 ],
 "related": [("/how-to/claude-code-pdf/", "PDF"), ("/how-to/claude-code-word-docx/", "Word documents"), ("/how-to/claude-code-powerpoint/", "PowerPoint")],
},
{
 "slug": "claude-code-word-docx",
 "title": "How to Create Word Documents with Claude Code (2026)",
 "desc": "Generate and edit .docx files with Claude Code: reports, forms, tracked changes and templates, with the skills that keep formatting intact.",
 "h1": "How to Create and Edit Word Documents with Claude Code",
 "answer": "Install Anthropic's official <strong>docx</strong> skill and ask for the document you need (\"write the proposal from notes.md as a .docx with headings and a table of contents\"). For editing existing Word files without breaking their formatting, <strong>docx-cli</strong> is a good addition.",
 "intro": "Word files are zipped XML, and editing them with ad-hoc scripts is how documents end up with broken numbering and lost styles. The docx skill gives Claude a reliable way to create new documents and change existing ones, including headings, tables, comments and tracked changes.",
 "steps": [
  "<strong>Install the docx skill</strong> into <code>~/.claude/skills/docx/</code> (command below).",
  "<strong>Start a session in the folder</strong> with your notes or the .docx to edit.",
  "<strong>Say what kind of document</strong> and its structure: \"two-page memo, heading per section, one comparison table\".",
  "<strong>For edits, ask for tracked changes</strong> if someone else will review them, so every change is visible.",
  "<strong>Open the file in Word</strong> and check headings, numbering and the table of contents.",
 ],
 "picks": ["docx", "docx-cli", "word-format-skill"],
 "pick_notes": {
  "docx": "Best default for new documents and normal edits, maintained by Anthropic.",
  "docx-cli": "Focused on editing existing documents safely: forms, tables, restyling.",
  "word-format-skill": "Copies the typography of a reference Word file onto new content.",
 },
 "pitfalls": [
  ("Numbering restarts or breaks", "Ask Claude to use the document's own list styles instead of typing numbers."),
  ("Styles don't match your template", "Give Claude the template and ask it to use its styles by name."),
  ("Table of contents is empty", "Word fills it when you update fields (right-click → Update Field)."),
  ("Edits are invisible to reviewers", "Ask for tracked changes."),
 ],
 "faq": [
  ("Can Claude Code use tracked changes in Word?", "Yes, with the docx skill. Ask for the edits as tracked changes so reviewers can accept or reject each one."),
  ("Can it fill in a Word template?", "Yes. Give it the template and the content, and ask it to keep the template's styles."),
  ("Can it convert Word to PDF?", "It can write the document; converting to PDF needs a converter such as LibreOffice on your machine, which Claude can run if it is installed."),
 ],
 "related": [("/how-to/claude-code-pdf/", "PDF"), ("/how-to/claude-code-powerpoint/", "PowerPoint"), ("/how-to/humanize-ai-text-claude/", "Humanize AI text")],
},
{
 "slug": "claude-code-seo-audit",
 "title": "How to Run an SEO Audit with Claude Code (2026)",
 "desc": "Use Claude Code skills to audit a site's technical SEO, titles, schema and content, and turn the findings into fixes you can ship.",
 "h1": "How to Run an SEO Audit with Claude Code",
 "answer": "Install an SEO skill such as <strong>claude-seo</strong> or the SEO parts of <strong>marketingskills</strong>, open your site's code in Claude Code and ask for an audit of specific pages. Claude checks titles, meta descriptions, headings, canonicals, schema and internal links in the code, and can fix what it finds in the same session.",
 "intro": "An SEO skill turns Claude from \"general advice\" into a checklist it runs against your actual pages. Because Claude Code works on your source code, it can also apply the fixes, which is the part most audit tools leave to you. Treat its output as a strong first pass; ranking still depends on things no audit can see, like backlinks and search demand.",
 "steps": [
  "<strong>Pick and install a skill</strong> from the table below. claude-seo is the most complete; marketingskills also covers copywriting and conversion.",
  "<strong>Open the site's source</strong> (or a built copy) in Claude Code.",
  "<strong>Audit a few templates, not every page</strong>: home, one article, one product or listing page. Most SEO problems repeat per template.",
  "<strong>Ask for findings ranked by impact</strong>, with the file and line to change.",
  "<strong>Fix, rebuild, re-check</strong>, then request indexing for the changed pages in Google Search Console.",
 ],
 "picks": ["claude-seo", "marketingskills", "agentic-seo-skill"],
 "pick_notes": {
  "claude-seo": "Broadest coverage: technical SEO, schema, E-E-A-T, sub-agents. Flagged review first, so read what it runs.",
  "marketingskills": "SEO plus copywriting, CRO and analytics; good if the audit should also improve conversions.",
  "agentic-seo-skill": "LLM-first SEO analysis split into specialist sub-skills.",
 },
 "pitfalls": [
  ("Advice is generic", "Point Claude at real files and ask for file:line fixes."),
  ("It rewrites every title", "Ask it to change only titles that are too long, duplicated or missing the main keyword."),
  ("Live data is missing", "Skills read your code, not Google's data; paste Search Console numbers in if you want priorities based on them."),
 ],
 "faq": [
  ("Can Claude Code check my live website?", "Only if it can fetch the pages; most SEO skills work best on your source code or a local build."),
  ("Will an audit get my pages indexed?", "It removes technical blockers. Indexing and ranking also depend on content value and links from other sites."),
  ("Is it safe to let an SEO skill run commands?", "Read skills flagged review first before installing; the scan result is on each skill's page."),
 ],
 "related": [("/best/seo/", "Best SEO skills"), ("/how-to/claude-code-code-review/", "Code review"), ("/safety/", "How the safety scan works")],
},
{
 "slug": "claude-code-code-review",
 "title": "How to Review Code and Pull Requests with Claude Code",
 "desc": "Set up Claude Code to review diffs and pull requests: skills that add a review checklist, prompts that find real bugs, and how to avoid noise.",
 "h1": "How to Review Code and Pull Requests with Claude Code",
 "answer": "Ask Claude Code to review a diff (\"review the changes on this branch against main\") and add a review skill such as <strong>open-code-review</strong> for a consistent checklist and fewer style nitpicks. Ask for findings ranked by severity with file and line.",
 "intro": "Claude Code can already read a diff, but without guidance reviews drift into style comments. A review skill gives it a fixed process: what to check, how to rank issues and when to stay quiet. The goal is a short list of real problems, not fifty suggestions.",
 "steps": [
  "<strong>Install a review skill</strong> from the table below.",
  "<strong>Check out the branch</strong> and start Claude Code in the repo.",
  "<strong>Ask for a scoped review</strong>: \"review the diff against main for bugs, security issues and missing tests; skip formatting\".",
  "<strong>Ask for evidence</strong>: each finding with file:line and a concrete failure case.",
  "<strong>Re-run after fixes</strong> to confirm nothing new slipped in.",
 ],
 "picks": ["open-code-review", "pstack-claude", "gentle-ai"],
 "pick_notes": {
  "open-code-review": "A structured review tool from Alibaba combining deterministic checks with model review.",
  "pstack-claude": "A broader engineering toolkit for several agents, including review workflows.",
  "gentle-ai": "Configures your coding agents with conventions and workflows, review included.",
 },
 "pitfalls": [
  ("Too many style comments", "Tell Claude to skip anything a formatter or linter would catch."),
  ("Missed context", "Point it at related files or the issue the PR fixes."),
  ("Confident but wrong findings", "Ask for a reproducible failure case for each one, and drop findings it can't support."),
 ],
 "faq": [
  ("Can Claude Code comment on GitHub pull requests?", "With the GitHub CLI or a GitHub integration it can post comments; reviewing locally first is safer."),
  ("Does it replace human review?", "No. Use it to catch obvious bugs before a person reviews design and intent."),
  ("Which model is best for review?", "Larger models catch more subtle bugs; for quick passes on small diffs a faster model is fine."),
 ],
 "related": [("/how-to/claude-code-seo-audit/", "SEO audit"), ("/how-to/claude-code-ui-design/", "UI design"), ("/best/", "Best skills by topic")],
},
{
 "slug": "claude-code-ui-design",
 "title": "How to Make Claude Code Build Better UI Design (2026)",
 "desc": "Stop generic AI-looking interfaces: skills that give Claude Code art direction, design rules and a browser check, and prompts that get specific results.",
 "h1": "How to Make Claude Code Build Better UI Design",
 "answer": "Install a design skill such as <strong>taste-skill</strong>, give Claude a reference (a screenshot or a site you like) and ask it to check the result in a browser. That combination fixes most \"generic AI design\": same gradients, same cards, same spacing everywhere.",
 "intro": "Left alone, coding agents converge on one safe look. Design skills change that by giving Claude rules (type scale, spacing, color), a point of view and a habit of looking at what it built instead of guessing. You still need to say what you want; the skill makes Claude follow through.",
 "steps": [
  "<strong>Install a design skill</strong> from the table below.",
  "<strong>Give a reference</strong>: \"match the density and type of linear.app\" or attach a screenshot.",
  "<strong>Name the constraints</strong>: brand colors, font, light or dark, target device.",
  "<strong>Ask Claude to open the page and screenshot it</strong> (with a browser tool) before calling it done.",
  "<strong>Iterate on one component at a time</strong> rather than the whole page.",
 ],
 "picks": ["taste-skill", "anti-slop", "huashu-design"],
 "pick_notes": {
  "taste-skill": "Art direction, references and a browser check instead of generic output.",
  "anti-slop": "Rules that filter out generic AI patterns in UI, text and code. Flagged review first.",
  "huashu-design": "Design system and layout skill for polished interfaces.",
 },
 "pitfalls": [
  ("Everything looks the same", "Give a concrete reference and ban specific patterns (\"no gradients, no glassmorphism\")."),
  ("Looks fine in code, broken on screen", "Require a browser screenshot before accepting changes."),
  ("Inconsistent spacing", "Ask for a spacing and type scale first, then build with it."),
 ],
 "faq": [
  ("Can Claude Code copy a design from a screenshot?", "It can build something close to a reference screenshot; don't use it to clone another company's branded product."),
  ("Which framework works best?", "Any; skills give design rules, not framework code. Tailwind and plain CSS both work."),
  ("Do I need a designer?", "For a brand, yes. For clean, consistent product UI, a good skill and references go a long way."),
 ],
 "related": [("/best/design/", "Best design skills"), ("/how-to/claude-code-powerpoint/", "PowerPoint"), ("/how-to/claude-code-code-review/", "Code review")],
},
{
 "slug": "humanize-ai-text-claude",
 "title": "How to Humanize AI Text with Claude: Best Skills (2026)",
 "desc": "Make AI-written drafts read like a person wrote them: Claude skills that remove AI writing patterns, how to use them, and what they can't fix.",
 "h1": "How to Humanize AI Text with Claude",
 "answer": "Install <strong>humanizer</strong> and ask Claude to revise a draft (\"humanize post.md; keep the facts and my structure\"). It removes the patterns that make text read as AI-written: inflated vocabulary, rule-of-three lists, empty transitions. For papers and grant proposals, use <strong>academic-humanizer</strong>.",
 "intro": "Readers spot AI text by its habits, not its grammar: the same openers, the same hedges, lists of exactly three, words nobody says out loud. Humanizer skills give Claude a checklist of those habits and rewrite them, while keeping your meaning. They improve readability; they are not a way to pass off work you were required to write yourself.",
 "steps": [
  "<strong>Install a humanizer skill</strong> from the table below.",
  "<strong>Give Claude your draft and your voice</strong>: a paragraph you wrote yourself helps it match tone.",
  "<strong>Say what must not change</strong>: facts, numbers, quotes, structure.",
  "<strong>Ask for a diff or a list of changes</strong> so you can reject edits you don't like.",
  "<strong>Read it aloud.</strong> Anything you wouldn't say, cut.",
 ],
 "picks": ["humanizer", "academic-humanizer", "im-not-ai"],
 "pick_notes": {
  "humanizer": "Best default for blog posts, emails and docs.",
  "academic-humanizer": "Keeps a scholarly voice and citations in papers and grant proposals.",
  "im-not-ai": "Korean-focused humanizer; useful for Korean text.",
 },
 "pitfalls": [
  ("Meaning changes", "Ask Claude to keep every claim and number, and to list what it changed."),
  ("Text gets too casual", "Give a sample of the tone you want."),
  ("Same patterns come back", "Run it once more on the output, or name the patterns you still see."),
 ],
 "faq": [
  ("Will humanized text pass AI detectors?", "No tool can promise that, and detectors are unreliable either way. Aim for text people enjoy reading."),
  ("Is it allowed for school or work?", "Follow your school's or employer's rules on AI assistance; these skills edit style, they don't make undisclosed AI work acceptable."),
  ("Does it work in other languages?", "Most humanizers target English; im-not-ai covers Korean."),
 ],
 "related": [("/best/humanizer/", "Best humanizer skills"), ("/how-to/claude-code-word-docx/", "Word documents"), ("/best/writing/", "Best writing skills")],
},
{
 "slug": "claude-code-video",
 "title": "How to Edit and Make Videos with Claude Code (2026)",
 "desc": "Use Claude Code skills to cut footage with FFmpeg, build promo videos with Remotion, and automate captions and exports, step by step.",
 "h1": "How to Edit and Make Videos with Claude Code",
 "answer": "For editing your own footage, install an FFmpeg-based skill such as <strong>ffmpeg-skill</strong> and describe the edit (\"cut the first 10 seconds, add captions from subs.srt, export 1080p\"). For building videos from scratch, like product promos, use <strong>video-shotcraft</strong> (Remotion) or <strong>hyperframes</strong>.",
 "intro": "Claude Code doesn't have a timeline, but most video work is commands: trim, join, resize, burn in captions, render a template. Video skills give Claude the right tools and recipes, so you describe the result and it runs the steps. Rendering happens on your machine, so install FFmpeg or Node first as the skill asks.",
 "steps": [
  "<strong>Install FFmpeg</strong> (and Node for Remotion-based skills) on your computer.",
  "<strong>Install a video skill</strong> from the table below.",
  "<strong>Put your clips in the project folder</strong> and start Claude Code there.",
  "<strong>Describe the output</strong>: length, format (16:9, 9:16), resolution, captions.",
  "<strong>Render a short preview first</strong>, then the full export.",
 ],
 "picks": ["ffmpeg-skill", "video-shotcraft", "hyperframes"],
 "pick_notes": {
  "ffmpeg-skill": "Local editing of your footage through a set of FFmpeg tools. Flagged review first.",
  "video-shotcraft": "Cinematic product promo videos built with Remotion.",
  "hyperframes": "Open-source AI video editor from HeyGen for editing or remaking videos. Flagged review first.",
 },
 "pitfalls": [
  ("Export takes forever", "Render a 10-second preview at low resolution first."),
  ("Audio drifts out of sync", "Ask Claude to re-encode instead of copying streams when cutting at non-keyframes."),
  ("Captions misaligned", "Provide an SRT file or ask it to transcribe first, then burn in captions."),
 ],
 "faq": [
  ("Can Claude Code edit video without FFmpeg?", "Not really; nearly every video skill uses FFmpeg or Remotion underneath."),
  ("Can it add subtitles automatically?", "Yes, if a transcription tool is available; otherwise give it an SRT file."),
  ("Can it make vertical videos for TikTok or Reels?", "Yes: ask for 9:16 output and safe margins for on-screen text."),
 ],
 "related": [("/best/video/", "Best video skills"), ("/how-to/claude-code-powerpoint/", "PowerPoint"), ("/how-to/claude-code-ui-design/", "UI design")],
},
]


def _e(s) -> str:
    return html.escape(str(s or ""), quote=True)


def _stars(n: int) -> str:
    return f"{n / 1000:.1f}k".replace(".0k", "k") if n >= 1000 else str(n)


def render_guide(g: dict, by_slug: dict, layout, install_cmd) -> str:
    rows = []
    for slug in g["picks"]:
        s = by_slug.get(slug)
        if not s:
            continue
        v = ((s.get("safety") or {}).get("verdict")) or "not_scanned"
        label, color = VERDICT.get(v, VERDICT["not_scanned"])
        cmd = install_cmd(s)
        rows.append(
            f'<tr><td><a href="/skills/{_e(slug)}/"><strong>{_e(s.get("name") or slug)}</strong></a><br>'
            f'<span style="opacity:.7;font-size:.85em">by {_e(s.get("author"))} · {_stars(s.get("stars") or 0)}★</span></td>'
            f'<td style="white-space:normal">{_e(g["pick_notes"].get(slug, ""))}</td>'
            f'<td><span style="color:{color};font-weight:600">{label}</span></td></tr>'
            f'<tr><td colspan="3" style="white-space:normal"><details><summary>Install {_e(s.get("name") or slug)}</summary>'
            f'<pre><code>{_e(cmd)}</code></pre></details></td></tr>')
    table = ("<h2>Which skill to use</h2><p>Stars, scan results and install commands below come from the SkillNest.dev directory and update every week. <em>Review first</em> means the skill runs commands, adds hooks or talks to remote hosts: read it before installing. <a href=\"/safety/\">How the scan works</a>.</p>"
             f'<div style="overflow-x:auto"><table><thead><tr><th style="text-align:left">Skill</th><th style="text-align:left">Best for</th><th style="text-align:left">Safety scan</th></tr></thead><tbody>{"".join(rows)}</tbody></table></div>') if rows else ""
    steps = "".join(f"<li>{st}</li>" for st in g["steps"])
    pitfalls = "".join(f"<li><strong>{_e(a)}.</strong> {b}</li>" for a, b in g["pitfalls"])
    faq = "".join(f"<h3>{_e(q)}</h3><p>{a}</p>" for q, a in g["faq"])
    related = " · ".join(f'<a href="{_e(u)}">{_e(t)}</a>' for u, t in g["related"])
    others = " · ".join(f'<a href="/how-to/{x["slug"]}/">{_e(x["h1"].replace("How to ", ""))}</a>' for x in GUIDES if x["slug"] != g["slug"])
    faq_ld = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": html.unescape(_strip(a))}} for q, a in g["faq"]]}
    crumbs = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "How-to guides", "item": "https://skillnest.dev/how-to/"},
        {"@type": "ListItem", "position": 2, "name": g["h1"], "item": f"https://skillnest.dev/how-to/{g['slug']}/"}]}
    body = f"""<div class="wrap"><div class="detail" style="display:block;max-width:820px">
<p style="font-size:.85em;opacity:.75"><a href="/how-to/">How-to guides</a> › {_e(g["h1"].replace("How to ", ""))}</p>
<h1>{_e(g["h1"])}</h1>
<p class="answer-box" style="border-left:4px solid var(--accent,#2563eb);background:rgba(37,99,235,.06);padding:.8em 1em;border-radius:8px;margin:1em 0"><strong>Short answer:</strong> {g["answer"]}</p>
<article class="long">
<p>{g["intro"]}</p>
<h2>Step by step</h2>
<ol>{steps}</ol>
{g.get("body_extra","")}
{table}
<h2>Common problems and fixes</h2>
<ul>{pitfalls}</ul>
<h2>FAQ</h2>
{faq}
<p><strong>Related:</strong> {related}</p>
<p style="font-size:.9em;opacity:.8"><strong>More guides:</strong> {others}</p>
</article></div></div>"""
    extra = (f'<script type="application/ld+json">{json.dumps(faq_ld, ensure_ascii=False)}</script>'
             f'<script type="application/ld+json">{json.dumps(crumbs, ensure_ascii=False)}</script>')
    return layout(title=g["title"], description=g["desc"], body=body, canonical=f"/how-to/{g['slug']}/", extra_head=extra)


def render_index(layout) -> str:
    cards = "".join(
        f'<li><a href="/how-to/{g["slug"]}/"><strong>{_e(g["h1"])}</strong></a><br><span style="opacity:.8">{_e(g["desc"])}</span></li>'
        for g in GUIDES)
    body = f"""<div class="wrap"><div class="detail" style="display:block;max-width:820px">
<h1>Claude Code How-To Guides</h1>
<p class="short">Step-by-step guides for getting real work done with Claude Code: which skill to install for each job, what to type, and how to fix the usual problems. Every guide compares skills using live data from the SkillNest.dev directory, including their safety scan results.</p>
<article class="long"><ul style="list-style:none;padding:0;display:grid;gap:1em">{cards}</ul></article></div></div>"""
    return layout(title="Claude Code How-To Guides: Skills for Every Job | SkillNest.dev",
                  description="Step-by-step Claude Code guides: make PowerPoint, PDF, Excel and Word files, run SEO audits, review code, improve UI design, humanize text and edit video.",
                  body=body, canonical="/how-to/")


def _strip(s: str) -> str:
    import re
    return re.sub(r"<[^>]+>", "", s)


from howto_more import MORE as _MORE
GUIDES.extend(_MORE)
from howto_setup import SETUP as _SETUP
GUIDES.extend(_SETUP)
from howto_setup2 import SETUP2 as _SETUP2
GUIDES.extend(_SETUP2)
