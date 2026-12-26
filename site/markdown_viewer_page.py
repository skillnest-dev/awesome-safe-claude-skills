"""Markdown viewer page (/tools/markdown-viewer/), used by build.py. Its scripts live in vendor/markdown-viewer/."""
import hashlib
import json
from pathlib import Path

VENDOR = Path(__file__).parent / "vendor" / "markdown-viewer"
BASE = "/tools/markdown-viewer/"

CSS = r""":root{--ink:#e8eaed;--mute:#a3a9b0;--violet:#a78bfa;--line:#2a2a38}
.mv{max-width:1320px}.mv h1{font-size:clamp(30px,4vw,42px);line-height:1.1;letter-spacing:-.02em;margin:24px 0 6px}.mv .lead{color:var(--mute);max-width:65ch;margin:0 0 14px}
.mv button,.mv select{font:600 14px/1 inherit;font-family:inherit;min-height:44px;padding:0 14px;border-radius:10px;border:1px solid var(--line);background:var(--card);color:var(--ink);cursor:pointer;display:inline-flex;align-items:center}
.mv button:hover{border-color:var(--violet)}.mv :focus-visible{outline:2px solid var(--violet);outline-offset:2px}
.mv .main{background:var(--violet);border-color:var(--violet);color:#14101f}.mv button:disabled{opacity:.6;cursor:wait}
.bar{display:flex;flex-wrap:wrap;gap:8px;align-items:center}.bar .sp{flex:1}
.panes{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));height:max(420px,min(72vh,820px));margin-top:12px;border:1px solid var(--line);border-radius:14px;overflow:hidden}
.panes.drag{border-color:var(--violet);box-shadow:0 0 0 3px #a78bfa55}
#src{width:100%;height:100%;border:0;resize:none;background:var(--card);color:var(--ink);padding:20px;font:16px/1.6 ui-monospace,SFMono-Regular,Menlo,Consolas,monospace;outline-offset:-3px}
#out{background:#fff;overflow:auto;height:100%;outline-offset:-3px}
.foot{display:flex;flex-wrap:wrap;gap:4px 16px;justify-content:space-between;color:var(--mute);font-size:14px;padding:10px 2px 0;min-height:34px}
#msg button{min-height:32px;margin-left:8px}
.tabs{display:none}
@media(max-width:640px){.tabs{display:grid;grid-template-columns:1fr 1fr;gap:8px;margin-top:10px}.tabs button{justify-content:center}.tabs [aria-pressed=true]{border-color:var(--violet);color:#fff;background:#2a2440}
.panes{grid-template-columns:minmax(0,1fr);height:64vh}.panes[data-v=write] #out,.panes[data-v=read] #src{display:none}.bar .sp{display:none}}
.info{border-top:1px solid var(--line);margin-top:40px;padding-block:44px 64px}
.info .g{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,300px),1fr));gap:32px 48px}
.info h2{font-size:28px;margin:0 0 20px}.info h3{font-size:18px;margin:0 0 6px}.info p{margin:0;color:#c3c7cd}
.info h2:not(:first-child){margin-top:52px}.info code{color:#fff}
.info .g>div{min-width:0}.info code{font-size:.92em}"""

TOOL_HTML = r"""<h1>Markdown viewer</h1>
<p class="lead">Paste Markdown or open a .md file to see it formatted as you type. Save the result as PDF or HTML. Your text is not uploaded.</p>
<div class="bar">
<button id="open" type="button">Open file</button><button id="example" type="button">Example</button><button id="clear" type="button">Clear</button>
<span class="sp"></span>
<button id="copy" type="button">Copy HTML</button><button id="html" type="button">Save HTML</button>
<select id="size" aria-label="PDF page size"><option value="A4">A4</option><option value="LETTER">Letter</option></select>
<button id="pdf" type="button" class="main">Save PDF</button>
<input id="file" type="file" accept=".md,.markdown,.mdx,.txt,text/markdown,text/plain" hidden>
</div>
<div class="tabs"><button id="tw" type="button" aria-pressed="false">Write</button><button id="tr" type="button" aria-pressed="true">Preview</button></div>
<div class="panes" id="panes" data-v="read">
<textarea id="src" spellcheck="false" aria-label="Markdown text" placeholder="Paste Markdown here, or drop a .md file"></textarea>
<div id="out" tabindex="0" role="region" aria-label="Preview"></div>
</div>
<div class="foot"><span id="count"></span><span id="msg" role="status"></span></div>"""

INFO_HTML = r"""<h2>Markdown cheat sheet</h2>
<table>
<thead><tr><th>You type</th><th>You get</th></tr></thead>
<tbody>
<tr><td><code># Title</code>, <code>## Section</code></td><td>Headings, level 1 and 2</td></tr>
<tr><td><code>**bold**</code>, <code>*italic*</code>, <code>~~gone~~</code></td><td>Bold, italic, strikethrough</td></tr>
<tr><td><code>[text](https://example.com)</code></td><td>A link</td></tr>
<tr><td><code>- item</code> or <code>1. item</code></td><td>Bulleted or numbered list</td></tr>
<tr><td><code>- [ ] todo</code>, <code>- [x] done</code></td><td>Task list with checkboxes</td></tr>
<tr><td><code>&gt; quote</code></td><td>Block quote</td></tr>
<tr><td><code>`code`</code></td><td>Inline code</td></tr>
<tr><td>Three backticks plus a language, e.g. <code>```python</code></td><td>Code block with syntax colors</td></tr>
<tr><td><code>| a | b |</code> then <code>|---|---|</code></td><td>Table</td></tr>
</tbody>
</table>
<h2>Why so many .md files?</h2>
<p>AI coding tools write their notes, plans and instructions as Markdown: <code>CLAUDE.md</code>, <code>SKILL.md</code>, <code>README.md</code>, design docs and changelogs. Opened in a plain editor they are a wall of symbols. Here you can read them formatted, fix a line, and hand a clean PDF to someone who does not use Markdown.</p>
<h2>What the viewer handles</h2>
<div class="g">
<div><h3>GitHub-style Markdown</h3><p>Headings, tables, task lists, strikethrough, links, quotes and fenced code with syntax colors.</p></div>
<div><h3>SKILL.md and frontmatter</h3><p>The block between <code>---</code> lines is shown as a table, so you can read a skill's name and description at a glance. To check it for mistakes, use the <a href="/tools/skill-md-validator/">SKILL.md validator</a>.</p></div>
<div><h3>PDF with real text</h3><p>The PDF has selectable text, clickable web links and page numbers. Pick A4 or Letter before saving.</p></div>
</div>
<h2>Questions</h2>
<div class="g">
<div><h3>How do I open a .md file?</h3><p>Press Open file and choose it, or drag it onto the editor. A .md file is plain text, so any text editor can open it too; this page shows it formatted.</p></div>
<div><h3>Is my text uploaded?</h3><p>No. Formatting and PDF export run on your device. Your last draft is kept in this browser until you press Clear.</p></div>
<div><h3>Can I edit the text?</h3><p>Yes. Type in the editor and the preview updates as you go. Save the result as a PDF or an HTML page, or copy the HTML.</p></div>
<div><h3>What does the PDF leave out?</h3><p>Emoji and Chinese, Japanese, Korean, Arabic, Hebrew, Thai and Hindi letters are not supported in the PDF yet, and web images become links. The preview and HTML file keep the letters and emoji.</p></div>
</div>"""

JSONLD = json.loads(r"""[
 {
  "@context": "https://schema.org",
  "@type": "WebApplication",
  "name": "Markdown Viewer",
  "applicationCategory": "DeveloperApplication",
  "operatingSystem": "Any",
  "offers": {
   "@type": "Offer",
   "price": "0",
   "priceCurrency": "USD"
  },
  "url": "https://skillnest.dev/tools/markdown-viewer/",
  "description": "View Markdown files in the browser and save them as PDF or HTML."
 },
 {
  "@context": "https://schema.org",
  "@type": "FAQPage",
  "mainEntity": [
   {
    "@type": "Question",
    "name": "How do I open a .md file?",
    "acceptedAnswer": {
     "@type": "Answer",
     "text": "Press Open file and choose it, or drag it onto the editor. A .md file is plain text, so any text editor can open it too; this page shows it formatted."
    }
   },
   {
    "@type": "Question",
    "name": "Is my text uploaded?",
    "acceptedAnswer": {
     "@type": "Answer",
     "text": "No. Formatting and PDF export run on your device. Your last draft is kept in this browser until you press Clear."
    }
   },
   {
    "@type": "Question",
    "name": "Can I edit the text?",
    "acceptedAnswer": {
     "@type": "Answer",
     "text": "Yes. Type in the editor and the preview updates as you go. Save the result as a PDF or an HTML page, or copy the HTML."
    }
   },
   {
    "@type": "Question",
    "name": "What does the PDF leave out?",
    "acceptedAnswer": {
     "@type": "Answer",
     "text": "Emoji and Chinese, Japanese, Korean, Arabic, Hebrew, Thai and Hindi letters are not supported in the PDF yet, and web images become links. The preview and HTML file keep the letters and emoji."
    }
   }
  ]
 }
]""")


def render_markdown_viewer(layout) -> str:
    def tag(name):
        v = hashlib.sha256((VENDOR / name).read_bytes()).hexdigest()[:10]
        return f'<script defer src="{BASE}{name}?v={v}"></script>'
    body = ('<div class="wrap mv">' + TOOL_HTML + '</div><div class="info"><div class="wrap">' + INFO_HTML + '</div></div>')
    extra = ("<style>" + CSS + "</style>"
             + "".join(tag(n) for n in ("marked.js", "purify.js", "highlight.js", "app.js"))
             + "".join('<script type="application/ld+json">' + json.dumps(j, ensure_ascii=False).replace("</", "<\\/") + "</script>" for j in JSONLD))
    return layout(
        title="Markdown Viewer Online: Preview & Save as PDF | SkillNest.dev",
        description="Free online Markdown viewer. Paste Markdown or open a .md file, see a live GitHub-style preview and save it as PDF or HTML. Nothing is uploaded.",
        body=body,
        canonical=BASE,
        extra_head=extra,
    )
