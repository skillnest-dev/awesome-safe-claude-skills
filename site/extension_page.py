"""Landing page for the SkillNest.dev browser extension (also its privacy statement for the Chrome Web Store)."""

STORE_URL = "https://chromewebstore.google.com/detail/fbkoglodbbajpplofjdllhemakagndpk"


def render(layout, esc) -> str:
    cta = (f'<p><a class="cta" style="display:inline-block;background:#7c5cff;color:#fff;padding:12px 18px;border-radius:10px;font-weight:600;text-decoration:none" href="{esc(STORE_URL)}" rel="noopener">Add to Chrome — free</a></p>'
           if STORE_URL else '<p><strong>Coming soon to the Chrome Web Store.</strong> The source code is open on <a href="https://github.com/skillnest-dev/awesome-safe-claude-skills/tree/main/extension" rel="noopener">GitHub</a>.</p>')
    body = f"""<div class="wrap" style="max-width:820px">
<section class="hero" style="padding:48px 0 16px">
<h1>SkillNest.dev for Chrome: see if a Claude Code skill is safe, right on GitHub and skills.sh</h1>
<p>Open any Claude Code skill's repository on GitHub, or its page on skills.sh, and a small badge in the corner shows its SkillNest.dev safety scan result: Low risk, Review first or High risk, with a link to the full findings.</p>
{cta}
</section>
<section style="padding-top:8px">
<h2>What it does</h2>
<ul class="long" style="margin:0 0 6px 18px">
<li><strong>Listed skills:</strong> shows the result of our weekly <a href="/safety/">safety scan</a>, why (for example "installs hooks that run automatically"), and when it ran, with a link to the skill's page.</li>
<li><strong>Toolbar icon:</strong> a colored mark on the SkillNest.dev icon (✓, ! or !!) and the full result when you click it, even with the corner badge turned off.</li>
<li><strong>Repositories with several skills:</strong> shows the riskiest result among them, or the one for the folder you are looking at.</li>
<li><strong>Skills we have not scanned:</strong> if the repository has a SKILL.md, it offers to scan it with the free <a href="/tools/skill-safety-checker/">skill safety checker</a>, which runs in your browser.</li>
<li>Click × to hide the badge for that repository until you close the tab, or turn the corner badge off in the extension's menu.</li>
</ul>
<h2 id="privacy">Privacy</h2>
<ul class="long" style="margin:0 0 6px 18px">
<li>The extension does not collect, store or send any data about you or the pages you visit.</li>
<li>Twice a day it downloads one public file, <a href="/api/v1/repos.json">skillnest.dev/api/v1/repos.json</a>, the same list anyone can read. Looking up the repository you are viewing happens on your computer.</li>
<li>It only runs on github.com and skills.sh. On GitHub it reads the page address and whether the file list shows a SKILL.md; on skills.sh it reads only the page address.</li>
<li>Permissions: <code>storage</code>, to keep that public file for 12 hours and your corner-badge setting; <code>activeTab</code>, so the menu can show the result for the tab you clicked it on. No analytics, no ads, no accounts.</li>
</ul>
<h2>Why a badge on GitHub?</h2>
<p class="long">Most people find skills through a link to a GitHub repository or a leaderboard like skills.sh. On skills.sh the badge also warns when a skill is not hosted on GitHub, which is how thousands of the malicious skills in the December 2026 skills.sh campaign were served. A skill is code that Claude runs with your permissions, so the moment you are about to copy the install command is the moment a second opinion helps. The scan is pattern-based: Low risk means no risky patterns were found, not that a person audited the code.</p>
</section>
</div>"""
    return layout(title="SkillNest.dev Chrome Extension: Claude Skill Safety on GitHub",
                  description="Free Chrome extension that shows the SkillNest.dev safety scan result for Claude Code skills on their GitHub page. No tracking, one permission.",
                  body=body, canonical="/tools/skillnest-extension/")
