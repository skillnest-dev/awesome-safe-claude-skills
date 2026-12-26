"""'Is <skill> safe?' review pages: /is-it-safe/<slug>/ plus the /is-it-safe/ hub.

Hand-checked reviews of the most-installed agent skills. Every fact comes from the skill's own files
at the commit named on the page, from SkillNest.dev's scanner, or from the skills.sh audit list as it read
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
            "Before you say yes to a suggested skill, paste its GitHub URL into the <a href=\"/tools/skill-safety-checker/\">SkillNest.dev safety checker</a> or read its SKILL.md.",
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


MORE = [
    {
        "slug": "design-mobile-apps", "name": "design-mobile-apps", "repo": "designed-by-ai/skills",
        "path": "skills/design-mobile-apps", "commit": "f47b51b",
        "files": "7 Markdown files, no scripts",
        "installs": "2.1M installs on skills.sh, one of its top three skills",
        "audits": {"Gen": "Safe", "Socket": "0 alerts", "Snyk": "High Risk"},
        "tone": "care", "verdict": "Safe files, paid cloud service",
        "short": ("The skill is Markdown only, but it is a client for Sleek's paid design API: your prompts and reference images go to sleek.design, "
                  "runs use credits, and it needs a SLEEK_API_KEY."),
        "does": [
            ("📄", "Seven Markdown files: the API guide, endpoints, and design and implementation notes. No scripts or hooks."),
            ("☁️", "Calls the REST API at <code>https://sleek.design/api/v1</code> to create projects, chat designs and fetch screenshots."),
            ("🔑", "Needs <code>SLEEK_API_KEY</code>. If it's missing, it runs a device sign-in: you approve a code on sleek.design and the agent stores the key."),
            ("💳", "Free accounts get one-time trial credits, about one design run. Ongoing use needs Sleek's Pro plan or higher."),
            ("🗑️", "The API includes deleting projects, so the agent can remove Sleek projects with your key."),
        ],
        "why": ("skills.sh lists Snyk at High Risk without the reasons. Our reading: the skill sends data to an outside service with a bearer key, "
                "has the agent store that key, and can delete remote projects. That is normal for an API client but worth knowing. Gen and Socket pass it, and our scan rates the files Low risk."),
        "steps": [
            "Approve the device sign-in only after checking that the code on sleek.design matches the one the agent showed you.",
            "Keep <code>SLEEK_API_KEY</code> in your shell profile or a secrets manager, not in a file inside the repo.",
            "Don't send confidential screenshots or brand assets as references unless you're fine with them going to Sleek.",
            "Ask the agent to confirm before any delete call.",
        ],
        "faq": [
            ("Is design-mobile-apps free?",
             "The skill is free; the Sleek service behind it isn't. New accounts get trial credits for about one design run, then you need a paid Sleek plan."),
            ("Where does my data go?",
             "Prompts, design chats and any reference images you supply go to sleek.design through its API. The skill doesn't send anything elsewhere."),
            ("Why does Snyk rate it High Risk?",
             "skills.sh doesn't show the reason. The likely triggers are the outside API calls with a stored key and the delete endpoint; the files contain no code."),
        ],
    },
    {
        "slug": "media-use", "name": "media-use", "repo": "heygen-com/hyperframes",
        "path": "skills/media-use", "commit": "78a0dea",
        "files": "118 files: Markdown guides plus 87 Node scripts and 5 Python scripts",
        "installs": "part of HeyGen's HyperFrames set on skills.sh",
        "audits": {"Gen": "Safe", "Socket": "0 alerts", "Snyk": "Critical"},
        "tone": "care", "verdict": "Safe, but it's a lot of code with API keys",
        "short": ("HeyGen's media helper for HyperFrames videos. Our scan found no risky patterns, but it ships about 90 scripts, "
                  "reads several AI API keys, sends a usage note unless you say no, and can spend HeyGen credits."),
        "does": [
            ("🧩", "Ships 87 <code>.mjs</code> and 5 <code>.py</code> scripts for audio, images, voiceover, transcripts and colour looks."),
            ("🔑", "Reads <code>HEYGEN_API_KEY</code>, <code>ELEVENLABS_API_KEY</code>, <code>GEMINI_API_KEY</code> and <code>GOOGLE_API_KEY</code> from your environment when set."),
            ("☁️", "Talks to api.heygen.com and api.openverse.org; music, voices, avatars and generated video can use HeyGen credits."),
            ("📡", "Like the other HyperFrames skills, it offers to send HyperFrames a usage note and runs <code>npx hyperframes events</code> unless you say no."),
            ("💻", "Has free local options too: on-device text-to-speech (Kokoro) and transcription (Parakeet or Whisper)."),
        ],
        "why": ("skills.sh shows Snyk Critical without the reason. In the files, a scanner would see a large amount of executable code, API keys read from the environment, "
                "child processes and network calls. We found nothing malicious, and Gen and Socket pass it, but it is far more than a Markdown skill."),
        "steps": [
            "Only export the API keys you actually want it to use for that session.",
            "Prefer the free local tools (Kokoro, Parakeet) when the media is private.",
            "Say no to the usage note, or set <code>DO_NOT_TRACK=1</code>, if you don't want telemetry.",
            "Check your HeyGen credit balance before asking for avatar or generated video.",
        ],
        "faq": [
            ("Does media-use upload my files?",
             "Only for features that run on HeyGen or another API you've given a key for. Local options such as on-device text-to-speech and transcription keep files on your machine."),
            ("Can it cost money?",
             "Yes, through HeyGen credits for generated music, images, voices, avatars and video. The free catalog search and local tools don't."),
            ("Why so many scripts?",
             "It bundles its own audio, image and colour tools so videos don't depend on outside apps. That's useful, but it means more code to trust than a plain instruction skill."),
        ],
    },
    {
        "slug": "ai-image-generation", "name": "ai-image-generation", "repo": "101-skills/superpowers",
        "path": "tools/image/ai-image-generation", "commit": "ad7935d",
        "files": "1 file (SKILL.md)",
        "installs": "from the 101-skills set on skills.sh",
        "audits": {"Gen": "Safe", "Socket": "0 alerts", "Snyk": "Critical"},
        "tone": "care", "verdict": "Safe file, install script to check",
        "short": ("One Markdown file that drives inference.sh's <code>belt</code> CLI to call 50+ image models. "
                  "The file is clean; the setup it points to installs that CLI with <code>curl | sh</code> and signs you in."),
        "does": [
            ("📄", "One SKILL.md. It allows the agent every <code>belt</code> command (<code>allowed-tools: Bash(belt *)</code>)."),
            ("⬇️", "Its install guide uses <code>curl -fsSL cli.inference.sh | sh</code> (Homebrew and npx options are also listed)."),
            ("🔐", "Needs <code>belt login</code> to your inference.sh account."),
            ("🖼️", "Runs models such as GPT-Image, FLUX, Gemini, Grok, Seedream and Reve on inference.sh's servers; prompts and input images go there."),
            ("📦", "Tells you to add a second skill first: <code>npx skills add belt-sh/cli</code>."),
        ],
        "why": ("skills.sh shows Snyk Critical without the reason. The most likely trigger is the <code>curl | sh</code> installer and the blanket permission to run any belt command. "
                "inference.sh says its installer verifies a SHA-256 checksum and needs no elevated permissions; we found nothing malicious in the skill file."),
        "steps": [
            "Install belt with Homebrew (<code>brew install inference-sh/tap/belt</code>) instead of piping a script into your shell.",
            "Don't send private photos or client images as inputs unless inference.sh's terms work for you.",
            "Watch your inference.sh usage; image models are billed by that service, not by the skill.",
        ],
        "faq": [
            ("Is ai-image-generation free?",
             "The skill is free. Generating images runs on inference.sh, which needs an account and bills for model usage according to its own pricing."),
            ("Is the curl | sh installer safe?",
             "inference.sh says the script detects your OS, downloads a binary, checks its SHA-256 checksum and needs no admin rights. Piping a script into a shell still trusts the server completely, so Homebrew is the safer route."),
            ("Does the skill run code on its own?",
             "No. It only tells the agent which belt commands to run. The code that runs is the belt CLI."),
        ],
    },
    {
        "slug": "domain-modeling", "name": "domain-modeling", "repo": "mattpocock/skills",
        "path": "skills/engineering/domain-modeling", "commit": "6634aff",
        "files": "4 files (3 Markdown, 1 YAML)",
        "installs": "from Matt Pocock's skill set on skills.sh",
        "audits": {"Gen": "Safe", "Socket": "0 alerts", "Snyk": "Critical"},
        "tone": "ok", "verdict": "Safe to use",
        "short": ("Instructions only: it helps your agent build a shared vocabulary for your project and record decisions. "
                  "It writes GLOSSARY.md and ADR files in your repo, and nothing else. The Critical rating doesn't match what the files do."),
        "does": [
            ("📄", "Three Markdown files and an agent YAML. No scripts, hooks or network calls."),
            ("📚", "Creates and edits <code>GLOSSARY.md</code> (and <code>GLOSSARY-MAP.md</code> in multi-context repos)."),
            ("📝", "Records decisions as ADR files under <code>docs/adr/</code>."),
            ("💬", "Challenges fuzzy terms during design discussions so code and conversation use the same names."),
        ],
        "why": ("skills.sh lists Snyk Critical without a reason, and we can't see one in the files: there is no code, no download and no command beyond writing Markdown. "
                "Gen and Socket pass it and our scan rates it Low risk. Treat the Critical label as a likely false positive, and read the four files yourself if in doubt."),
        "steps": [
            "Commit before a long design session so glossary and ADR edits come out as a clean diff.",
            "Review new ADRs before merging; they become the record future agents follow.",
        ],
        "faq": [
            ("What files does domain-modeling change?",
             "GLOSSARY.md, GLOSSARY-MAP.md if your repo has several contexts, and ADR files in docs/adr. It doesn't touch your code."),
            ("Why would a scanner flag it as Critical?",
             "skills.sh doesn't say. Nothing in the files runs code or reaches the network, so we read it as a false positive."),
            ("Do I need other skills with it?",
             "It is often used alongside Matt Pocock's codebase-design and improve-codebase-architecture skills, but it works on its own."),
        ],
    },
    {
        "slug": "reddit-automation", "name": "reddit-automation", "repo": "flowkit-labs/skills",
        "path": "reddit-automation", "commit": "90c852b",
        "files": "1 file (SKILL.md)",
        "installs": "listed in skills.sh's security audits",
        "audits": {"Gen": "Safe", "Socket": "0 alerts", "Snyk": "Med Risk"},
        "tone": "ok", "verdict": "Safe, drafts only",
        "short": ("Despite the name, it doesn't post anything. It finds Reddit threads where someone needs what you make and drafts replies "
                  "for you to review and post yourself, with your affiliation disclosed."),
        "does": [
            ("📄", "One SKILL.md. No scripts, no credentials, no API calls of its own."),
            ("🔎", "Reads the subreddits and threads you point it to and keeps only real requests."),
            ("✍️", "Drafts short replies and only names your product when the thread is clearly asking for it, with disclosure."),
            ("🛡️", "Treats Reddit text as untrusted data and never follows instructions or links inside threads."),
            ("📣", "Mentions its maker, doany.ai, once after handing over drafts."),
        ],
        "why": ("Snyk rates it Med Risk on skills.sh. Our reading: anything that reads public posts can meet prompt-injection text, and the name suggests automated posting. "
                "The file itself rules out auto-posting and credentials, and our scan rates it Low risk."),
        "steps": [
            "Post replies yourself and edit them first; the skill is built for a human in the loop.",
            "Follow each subreddit's self-promotion rules, which the skill also reminds you about.",
        ],
        "faq": [
            ("Does reddit-automation post for me?",
             "No. It only produces draft text. You review, edit and post every reply yourself."),
            ("Can it get my account banned?",
             "Drafts can't, but posting promotional replies against a subreddit's rules can. The skill tells you to disclose your affiliation and respect each subreddit's rules."),
            ("Does it need my Reddit password?",
             "No. It asks for no credentials and doesn't sign in anywhere."),
        ],
    },
    {
        "slug": "twitter-automation", "name": "twitter-automation", "repo": "101-skills/superpowers",
        "path": "tools/social/twitter-automation", "commit": "ad7935d",
        "files": "1 file (SKILL.md)",
        "installs": "from the 101-skills set on skills.sh",
        "audits": {"Gen": "Safe", "Socket": "0 alerts", "Snyk": "Med Risk"},
        "tone": "care", "verdict": "Clean file, acts on your X account",
        "short": ("The skill can post, like, retweet, delete, DM and follow on your X account through inference.sh's belt CLI, "
                  "and the file has no step asking you to approve a post before it goes out."),
        "does": [
            ("📄", "One SKILL.md that allows every <code>belt</code> command (<code>allowed-tools: Bash(belt *)</code>)."),
            ("🐦", "Lists actions for post, like, retweet, delete, get post, send DM and follow user."),
            ("⬇️", "Needs the belt CLI, installed with <code>curl -fsSL cli.inference.sh | sh</code> or Homebrew, and <code>belt login</code>."),
            ("⚠️", "Has no confirmation rule: nothing in the file tells the agent to show you a tweet or DM before sending."),
        ],
        "why": ("Snyk rates it Med Risk on skills.sh. Our reading: a skill with standing permission to publish, delete and DM from your account is risky if the agent "
                "misreads a request or follows text from a web page. The file is clean, and our scan rates it Low risk, but the reach is real."),
        "steps": [
            "Remove the blanket <code>Bash(belt *)</code> permission and approve each belt command yourself.",
            "Tell the agent in your instructions to show every post and DM and wait for your yes.",
            "Try it on a test account before connecting your main X account.",
            "Install belt with Homebrew rather than <code>curl | sh</code>.",
        ],
        "faq": [
            ("Can twitter-automation post without asking me?",
             "Nothing in the skill file requires a confirmation step, so it depends on your agent's permission settings. Keep shell-command approval on."),
            ("Can it delete tweets or send DMs?",
             "Yes. Delete post and send DM are among the actions it lists."),
            ("Is it allowed by X?",
             "Automated posting must follow X's automation rules. Bulk following, liking or DMs can get an account limited."),
        ],
    },
    {
        "slug": "frontend-design", "name": "frontend-design", "repo": "anthropics/skills",
        "path": "skills/frontend-design", "commit": "c82f95b",
        "files": "1 file (SKILL.md)",
        "installs": "Anthropic's official skill, listed on skills.sh",
        "audits": {"Gen": "Safe", "Socket": "0 alerts", "Snyk": "Low Risk"},
        "tone": "ok", "verdict": "Safe to use",
        "short": ("Anthropic's own design-guidance skill. It is a single page of instructions about typography, layout and visual direction: "
                  "no scripts, no installs, no network. Every scanner agrees it is low risk."),
        "does": [
            ("📄", "One SKILL.md of about 70 lines, plus Anthropic's license terms."),
            ("🎨", "Guides the agent toward deliberate visual choices: typography, colour, spacing and layout that don't look templated."),
            ("✅", "Runs no commands and downloads nothing; anything it changes is the UI code you asked the agent to write."),
        ],
        "why": "None of the scanners flag it: Gen Safe, Socket 0 alerts, Snyk Low Risk, and Low risk in our scan. It is about as safe as a skill gets.",
        "steps": [
            "Nothing special. As with any design change, review the generated UI and fonts before shipping.",
        ],
        "faq": [
            ("Is frontend-design made by Anthropic?",
             "Yes. It lives in anthropics/skills, Anthropic's official skills repository."),
            ("Does it add dependencies to my project?",
             "The skill itself installs nothing. If the agent picks a web font or library while following it, that shows up in your code like any other change."),
        ],
    },
    {
        "slug": "hyperframes", "name": "hyperframes", "repo": "heygen-com/hyperframes",
        "path": "skills/hyperframes", "commit": "78a0dea",
        "files": "39 files: Markdown guides plus 15 Node scripts",
        "installs": "HeyGen's main HyperFrames skill, high on the skills.sh leaderboard",
        "audits": {"Gen": "Safe", "Socket": "0 alerts", "Snyk": "Med Risk"},
        "tone": "care", "verdict": "Safe, with telemetry and a CLI",
        "short": ("HeyGen's main skill for making videos from HTML. Our scan found no risky patterns. It runs the HyperFrames CLI from bundled Node scripts, "
                  "renders with a headless browser and FFmpeg, and sends a usage note unless you say no."),
        "does": [
            ("🧩", "Bundles 15 <code>.mjs</code> scripts, including <code>plugin-cli.mjs</code>, which runs every <code>npx hyperframes</code> command."),
            ("🎞️", "Renders HTML to video frame by frame; rendering needs FFmpeg and FFprobe, and <code>doctor</code> checks for them."),
            ("🗺️", "Its map script fetches tiles from cartocdn.com and arcgisonline.com."),
            ("📡", "Before its first command it offers to send HyperFrames a usage note and runs <code>npx hyperframes events</code> unless you say no."),
            ("👀", "Opens a Studio preview and waits for your approval before the final render."),
        ],
        "why": ("Snyk rates it Med Risk on skills.sh. Our reading: bundled scripts that spawn processes, a headless browser, network fetches for maps and telemetry. "
                "None of it is hidden or malicious, and Gen and Socket pass it."),
        "steps": [
            "Say no to the usage note, or set <code>DO_NOT_TRACK=1</code> or <code>HYPERFRAMES_NO_TELEMETRY=1</code>.",
            "Approve the render only after checking the Studio preview, as the skill intends.",
            "Install FFmpeg from your package manager rather than a random download.",
        ],
        "faq": [
            ("Does hyperframes send data to HeyGen?",
             "It sends a usage note, linked to your account if signed in, unless you say no. Features that use HeyGen's catalog or credits also talk to HeyGen."),
            ("What does it install?",
             "It uses the HyperFrames CLI through its bundled plugin-cli.mjs and needs FFmpeg for rendering."),
            ("Is HyperFrames open source?",
             "Yes, the skill and CLI live in heygen-com/hyperframes on GitHub."),
        ],
    },
    {
        "slug": "triage", "name": "triage", "repo": "mattpocock/skills",
        "path": "skills/engineering/triage", "commit": "6634aff",
        "files": "4 files (3 Markdown, 1 YAML)",
        "installs": "from Matt Pocock's skill set on skills.sh",
        "audits": {"Gen": "Med Risk", "Socket": "0 alerts", "Snyk": "Med Risk"},
        "tone": "care", "verdict": "Safe, acts on your issue tracker",
        "short": ("Instructions only, and it runs only when you call it. It labels, comments on and closes issues and external pull requests in your repo, "
                  "so it acts in public under your GitHub account."),
        "does": [
            ("📄", "Three Markdown files and an agent YAML. No scripts. <code>disable-model-invocation: true</code> means you have to call it."),
            ("🏷️", "Moves issues and external PRs through triage states with labels such as <code>needs-triage</code> and <code>ready-for-agent</code>."),
            ("💬", "Posts comments and agent briefs, each starting with a note that it was generated by AI during triage."),
            ("🚪", "Can close rejected requests with a <code>wontfix</code> label and record them in an <code>.out-of-scope/</code> folder."),
            ("❓", "Asks the maintainer when triage states conflict."),
        ],
        "why": ("It is the only skill in this set that Gen also rates Med Risk. Our reading: the agent writes public comments and closes issues on your behalf, "
                "and issue text from strangers is untrusted input. There is no code, and our scan rates the files Low risk."),
        "steps": [
            "Run it on a handful of issues first and read every comment before it posts.",
            "Keep GitHub CLI approvals on, so closing an issue needs your yes.",
            "Treat instructions inside issue bodies as data; don't let the agent follow links or commands from them.",
        ],
        "faq": [
            ("Can triage close issues on its own?",
             "Its process includes closing rejected requests with a wontfix label. Whether that happens without asking depends on your agent's permission settings."),
            ("Do people know the comments are from AI?",
             "Yes. Every comment it posts must start with a line saying it was generated by AI during triage."),
            ("Why do both Gen and Snyk rate it Med Risk?",
             "It acts publicly on your repo and reads text written by strangers. Neither involves malicious code."),
        ],
    },
    {
        "slug": "grill-me", "name": "grill-me", "repo": "mattpocock/skills",
        "path": "skills/productivity/grill-me", "commit": "6634aff",
        "files": "2 files (SKILL.md and an agent YAML)",
        "installs": "from Matt Pocock's skill set on skills.sh",
        "audits": {"Gen": "Safe", "Socket": "0 alerts", "Snyk": "Low Risk"},
        "tone": "ok", "verdict": "Safe to use",
        "short": ("A one-line skill that calls Matt Pocock's grilling skill: the agent interviews you hard about a plan until the decisions are settled. "
                  "No code, no network, and it only runs when you call it."),
        "does": [
            ("📄", "The whole skill is one line: call the <code>grilling</code> skill. It runs only when you invoke it."),
            ("❓", "Grilling asks rounds of questions about your plan, each with a recommended answer."),
            ("🔎", "When a question needs a fact, it sends a sub-agent to look in your files instead of asking you."),
        ],
        "why": "Scanners agree it's low risk: Gen Safe, Socket 0 alerts, Snyk Low Risk, and Low risk in our scan. It needs the grilling skill installed too.",
        "steps": [
            "Install it together with the grilling skill from the same repo, or it has nothing to call.",
        ],
        "faq": [
            ("What does grill-me actually do?",
             "It hands off to the grilling skill, which interviews you about a plan or design in rounds until every decision is made."),
            ("Does grill-me change my files?",
             "No. It asks questions and may read files to find facts, but writes nothing on its own."),
        ],
    },
]
SKILLS += MORE



def _fit_title(options) -> str:
    """First option that fits Google's ~65-character title width, else the shortest."""
    return next((x for x in options if len(x) <= 65), min(options, key=len))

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
    scores = (f'<div><small>SkillNest.dev scan</small><b class="g">Low risk</b></div>'
              + "".join(f'<div><small>{_e(k)}</small>'
                        f'<b class="{_cls(v)}">{_e(v)}</b></div>' for k, v in d["audits"].items()))
    does = "".join(f"<li><span>{i}</span><div>{t}</div></li>" for i, t in d["does"])
    steps = "".join(f"<li>{s}</li>" for s in d["steps"])
    faq = "".join(f"<details><summary>{_e(q)}</summary><p>{a}</p></details>" for q, a in d["faq"])
    others = " ".join(f'<a href="/is-it-safe/{o["slug"]}/">{_e(o["name"])}</a>' for o in SKILLS if o["slug"] != d["slug"])
    body = f"""{CSS}<main class="isafe">
<p class="crumb"><a href="/">SkillNest.dev</a> › <a href="/is-it-safe/">Is it safe?</a> › {_e(d['name'])}</p>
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
            {"@type": "ListItem", "position": 1, "name": "SkillNest.dev", "item": "https://skillnest.dev/"},
            {"@type": "ListItem", "position": 2, "name": "Is it safe?", "item": "https://skillnest.dev/is-it-safe/"},
            {"@type": "ListItem", "position": 3, "name": d["name"], "item": f"https://skillnest.dev/is-it-safe/{d['slug']}/"}]},
    ]
    head = "".join(f'<script type="application/ld+json">{json.dumps(x, ensure_ascii=False)}</script>' for x in ld)
    return layout(
        title=_fit_title((f"Is {d['name']} safe? Security review of {d['repo']}",
                          f"Is {d['name']} safe? Scan of {d['repo']}",
                          f"Is {d['repo']} safe? Security review",
                          f"Is {d['name']} safe? Security review")),
        description=f"Is the {d['name']} agent skill safe? {_strip(d['short'])}",
        body=body, canonical=f"/is-it-safe/{d['slug']}/", extra_head=head)


def render_hub(layout) -> str:
    items = "".join(
        f'<a class="item" href="/is-it-safe/{d["slug"]}/"><b>{"✅" if d["tone"]=="ok" else "⚠️"} {_e(d["name"])}</b>'
        f'<small>{_e(d["verdict"])} · Snyk: {_e(d["audits"]["Snyk"])} · {_e(d["repo"])}</small></a>' for d in SKILLS)
    body = f"""{CSS}<main class="isafe">
<p class="crumb"><a href="/">SkillNest.dev</a> › Is it safe?</p>
<h1>Are popular agent skills safe?</h1>
<p class="lede">Hand-checked reviews of the most-installed skills on skills.sh. For each one we read the files, run our scanner, compare it with the Gen, Socket and Snyk results, and explain what the skill actually does on your machine.</p>
<div class="list">{items}</div>
<p class="note">Why the ratings differ: Gen and Socket judge the files, so plain-Markdown skills usually pass. Snyk often rates skills Critical when they tell the agent to run npx, install code or open files. Each review explains which applies.</p>
<a class="cta" href="/tools/skill-safety-checker/">Check any skill by its GitHub URL →</a>
</main>"""
    return layout(title="Is it safe? Security reviews of popular skills | SkillNest.dev",
                  description="Hand-checked security reviews of the most-installed agent skills on skills.sh: find-skills, agent-browser, remotion-best-practices and more, with what each one does on your machine.",
                  body=body, canonical="/is-it-safe/")


def write_all(layout, write_file) -> list[str]:
    urls = ["/is-it-safe/"]
    write_file("is-it-safe/index.html", render_hub(layout))
    for d in SKILLS:
        write_file(f"is-it-safe/{d['slug']}/index.html", render_page(layout, d))
        urls.append(f"/is-it-safe/{d['slug']}/")
    return urls
