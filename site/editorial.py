"""Hand-written 'SkillNest.dev take' notes for the skill pages kept in Google's index.

Each entry: (use_when, skip_if, pair_with_slugs). Written from the skill's own description,
its category and the alternatives listed on SkillNest.dev; no claims of hands-on testing.
"""

TAKES = {
 "rea": ("you need to understand software you didn't write: an app's network behaviour, a file format or a native binary.", "you only want to read source code you already have; a normal code-review skill is lighter.", ["cyber-neo", "vbsec"]),
 "anthropics-skills": ("you want Anthropic's own reference skills (Word, PDF, PowerPoint, Excel, skill-creator) installed in one go.", "you only need one of them; copy that single skill folder instead of the whole set.", ["pdf", "pptx"]),
 "taste-skill": ("Claude keeps producing the same generic-looking pages and you want art direction, references and a visual check.", "you already work from a strict design system; follow that instead.", ["impeccable", "huashu-design"]),
 "impeccable": ("you want words to steer UI polish (\"bolder\", \"critique\", \"audit\") and a review pass that catches generic AI design.", "you need a full design tool rather than guidance for your coding agent.", ["taste-skill", "dashboard-design-skill"]),
 "paperclip": ("you run several agents at work and want one open-source app to manage them.", "you use a single Claude Code session; it adds a whole app you don't need.", ["agents", "planning-with-files"]),
 "open-design": ("you want a local-first workspace for AI design work: prototypes, sites, dashboards and motion.", "you only want design rules inside Claude Code; a skill like impeccable is far lighter.", ["impeccable", "huashu-design"]),
 "career-ops": ("you are job hunting and want an agent to scan boards, score jobs against your CV and tailor applications.", "you only need a resume rewrite; hiring-panel-skill is smaller.", ["hiring-panel-skill", "reactive-resume"]),
 "diagram-design": ("you need clean, editorial-style diagrams from your coding agent across many diagram types.", "you want diagrams generated straight from a codebase; oh-my-mermaid targets that.", ["oh-my-mermaid"]),
 "humanizer": ("drafts read like AI wrote them and you want the tells removed without changing the meaning.", "you write academic papers (use academic-humanizer) or in a language other than English.", ["academic-humanizer", "humanizer-id"]),
 "marketingskills": ("you want one pack covering CRO, copywriting, SEO, analytics and growth work.", "you only need an SEO audit; claude-seo goes deeper on that one job.", ["claude-seo", "hormozi-skills"]),
 "open-code-review": ("you want structured code review that mixes deterministic checks with model review.", "you just want a quick look at a small diff; plain Claude Code review is enough.", ["vbsec", "cyber-neo"]),
 "agentic-awesome-skills": ("you want a very large catalog of ready-made skills to browse and install locally.", "you prefer a few vetted skills; installing thousands makes it harder for Claude to pick the right one.", ["agents", "pm-skills"]),
 "reactive-resume": ("you want a free, privacy-friendly resume builder you can self-host.", "you only need feedback on an existing resume; hiring-panel-skill does that inside Claude.", ["hiring-panel-skill", "career-ops"]),
 "agents": ("you want a broad collection of plugins, agents and commands that works across many coding agents.", "you want one focused skill; big collections add many triggers you won't use.", ["agentic-awesome-skills", "pm-skills"]),
 "book-to-skill": ("you work with a technical book and want Claude to consult it while you code.", "you just need to extract text or tables from a PDF; the official pdf skill does that.", ["pdf", "paper-search-pro"]),
 "context-mode": ("long sessions fill up with tool output and you want to keep the context window small.", "your sessions are short; the extra plugin isn't worth it.", ["planning-with-files"]),
 "frontend-slides": ("you want polished slides built as a web page for talks or screen sharing.", "you need an editable .pptx; use the official pptx skill or mck-ppt-design-skill.", ["mck-ppt-design-skill", "pptx"]),
 "claude-seo": ("you want a thorough SEO audit: technical SEO, schema, E-E-A-T and AI search readiness.", "you want marketing beyond SEO; marketingskills covers copy and CRO too.", ["marketingskills"]),
 "huashu-design": ("you want a design skill with its own system for polished interfaces (README in Chinese).", "you need English documentation; taste-skill or impeccable are easier to start with.", ["taste-skill", "impeccable"]),
 "pm-skills": ("you do product management and want skills for discovery, strategy, launch and growth.", "you only need one PM task; installing 100+ skills is heavy.", ["court-skill", "agents"]),
 "planning-with-files": ("long tasks get lost between sessions and you want plans kept as markdown files Claude can resume.", "your tasks finish in one sitting.", ["context-mode"]),
 "skillspector": ("you want to scan skills for malicious patterns, prompt injection or data exfiltration before installing them.", "you want a quick verdict; SkillNest.dev's own scan result is already on every skill page.", ["vbsec", "cyber-neo"]),
 "brag": ("you just shipped a project and want a short launch video made from it.", "you need launch posts rather than video; humblebrag writes those.", ["humblebrag", "stickman-video-director"]),
 "khazix-skills": ("you read Chinese and want this author's collection of Claude Code skills.", "you need English documentation.", ["agents"]),
 "claude-obsidian": ("you keep notes in Obsidian and want Claude to read, link and file sources into a second brain.", "you only want Claude to remember project context; obsidian-second-brain focuses on memory.", ["obsidian-second-brain"]),
 "ffmpeg-skill": ("you want to edit your own footage locally (cut, join, caption, export) through your coding agent.", "you want to generate videos from scratch; vox-director or stickman-video-director fit better.", ["vox-director", "stickman-video-director"]),
 "autoharness": ("you are interested in agents that learn reusable skills from real work.", "you want a ready-made skill for a specific task today.", ["skyll"]),
 "pixelfx": ("you want pixel-art effects as code, plus a skill to make your own.", "you need sprites and game art guidance; codixel targets that.", ["codixel", "kubai-icons"]),
 "stickman-video-director": ("you make faceless YouTube, Shorts or TikTok videos and want scripts turned into stickman animation.", "you need live-action editing; use ffmpeg-skill.", ["vox-director", "line-art-animation"]),
 "academic-humanizer": ("you write papers or grant proposals and want AI-writing tells removed while keeping a scholarly voice.", "you write blogs or emails; the general humanizer fits better.", ["humanizer", "paper-search-pro"]),
 "scroll-craft": ("you build marketing or portfolio sites and want immersive, scroll-driven pages.", "you build dashboards or app UI; dashboard-design-skill is the better fit.", ["taste-skill", "impeccable"]),
 "obsidian-second-brain": ("you want Claude Code and other agents to keep persistent memory as plain markdown in Obsidian.", "you want a full knowledge-base workflow for sources; claude-obsidian does more filing and linking.", ["claude-obsidian"]),
 "blender-skills": ("you work in Blender and want specialist skills from blockout to engine export.", "you only want quick 3D models from a description; blender-kiln is simpler.", ["blender-kiln"]),
 "drama-skills": ("you read Chinese and write drama or story scripts with Claude.", "you need English documentation.", ["vox-director"]),
 "onetake": ("you want continuous-camera motion films instead of slide-by-slide videos.", "you need a quick slide deck; frontend-slides is faster.", ["frontend-slides", "brag"]),
 "oh-my-mermaid": ("you need architecture diagrams generated from a large codebase.", "you are drawing diagrams by hand from an idea; diagram-design covers more styles.", ["diagram-design", "rederive"]),
 "vox-director": ("you want a topic turned into a finished Vox-style collage explainer video.", "you want to edit existing footage; use ffmpeg-skill.", ["stickman-video-director", "ffmpeg-skill"]),
 "rederive": ("an AI wrote code you now own and you want to really understand its design decisions.", "you wrote the code yourself; a review skill is more useful.", ["oh-my-mermaid", "open-code-review"]),
 "kubai-icons": ("you need animated icons in one consistent style from your coding agent.", "you need static icon sets only.", ["pixelfx"]),
 "line-art-animation": ("you want animated line-art SVG figures and scenes in a TypeScript project.", "you want finished videos rather than components; use stickman-video-director.", ["stickman-video-director"]),
 "dashboard-design-skill": ("you build dashboards and want clean KPI tiles, charts and states.", "you build marketing pages; scroll-craft or taste-skill fit better.", ["impeccable", "taste-skill"]),
 "simplified-technical-english": ("you write manuals or procedures and need ASD-STE100 Simplified Technical English.", "you write marketing or casual text.", ["humanizer"]),
 "xiaodou-open-platform": ("you use the Xiaodou platform and read Chinese.", "you need English documentation.", []),
 "antigravity": ("you want Claude Code to hand tasks to the Antigravity CLI (Gemini) as a second opinion.", "you only use one model.", ["llm-council-skill"]),
 "llm-council-skill": ("you want ChatGPT and Gemini to weigh in on a plan before Claude implements it.", "you don't have access to other models' APIs.", ["court-skill", "antigravity"]),
 "ai-video-generator-claude": ("you make AI videos on Higgsfield with Seedance and want ready prompt templates.", "you edit real footage; use ffmpeg-skill.", ["vox-director"]),
 "court-skill": ("you want an idea stress-tested by a jury of Claude personas before committing.", "you want outside models in the debate; llm-council-skill brings them in.", ["llm-council-skill", "hiring-panel-skill"]),
 "hiring-panel-skill": ("you want harsh feedback on a resume from several reviewer personas, then a rebuilt version.", "you need a full job-search pipeline; career-ops covers that.", ["career-ops", "reactive-resume"]),
 "humanizer-indonesia": ("you write in Indonesian and want AI-sounding text to read naturally.", "you write academic Indonesian; humanizer-id is built for that.", ["humanizer-id", "humanizer"]),
 "mck-ppt-design-skill": ("you want consultant-style PowerPoint decks built with python-pptx.", "you want web slides; frontend-slides fits better.", ["pptx", "frontend-slides"]),
 "vbsec": ("you ship AI-written code and want the most common vulnerabilities checked.", "you need a full OWASP-wide scan; cyber-neo goes broader.", ["cyber-neo", "skillspector"]),
 "hormozi-skills": ("you want help building offers and pricing in Alex Hormozi's style.", "you need broad marketing execution; marketingskills covers more.", ["marketingskills"]),
 "cyber-neo": ("you want a security pass across the OWASP Top 10 and CWE categories.", "you only want a quick check of AI-written code; vbsec is narrower and faster.", ["vbsec", "skillspector"]),
 "codixel": ("you make pixel-art sprites, animations and effects for games.", "you want effect code rather than art guidance; pixelfx fits better.", ["pixelfx"]),
 "humanizer-id": ("you write academic Indonesian and want clearer structure with fewer clichés.", "you write casual Indonesian; humanizer-indonesia fits better.", ["humanizer-indonesia", "academic-humanizer"]),
 "skyll": ("you build autonomous agents that should discover and learn skills on their own.", "you install skills by hand for Claude Code.", ["autoharness"]),
 "paper-search-pro": ("you need academic literature search across several sources from your agent.", "you need to read one PDF you already have; use the pdf skill.", ["academic-humanizer", "book-to-skill"]),
 "blender-kiln": ("you want Claude to build a clean 3D model in Blender from a description or photo.", "you need a full production pipeline; blender-skills is broader.", ["blender-skills"]),
 "claw-hwp": ("you work with Korean HWP documents.", "you work with Word or PDF files; use the official docx or pdf skills.", ["docx", "pdf"]),
 "herdr-skills-manager": ("you use Herdr and want to pin and track the skills you run in each project.", "you don't use Herdr.", ["skill-doctor"]),
 "skill-doctor": ("a skill doesn't load or doesn't trigger and you want the cause found and fixed.", "your skills work as expected.", ["skillspector"]),
 "humblebrag": ("you shipped something and want launch posts that follow each community's rules.", "you want a launch video; brag makes those.", ["brag"]),
 "polymarket-brief": ("you want live prediction-market odds summarised inside your agent, read-only.", "you want to trade; this skill only reads data.", []),
}


def take_html(s: dict, by_slug: dict, esc) -> str:
    t = TAKES.get(s["slug"])
    if not t:
        return ""
    use, skip, pairs = t
    name = esc(s.get("name") or s["slug"])
    links = [f'<a href="/skills/{p}/">{esc((by_slug[p].get("name") or p))}</a>' for p in pairs if p in by_slug]
    pair = f"<li><strong>Look at next:</strong> {', '.join(links)}.</li>" if links else ""
    return (f'<div class="section-h">SkillNest.dev take</div><ul class="take">'
            f"<li><strong>Use {name} when</strong> {esc(use)}</li>"
            f"<li><strong>Skip it if</strong> {esc(skip)}</li>{pair}</ul>")
