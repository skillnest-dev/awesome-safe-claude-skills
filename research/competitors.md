# Competitors: Claude Code / agent skills directories

Running log for the daily growth run. Read before each run so findings are not repeated.
Rotate: pick the competitor + aspect checked least recently.
Aspects: rankings (who wins our queries) · missing page types · skill-page content · discovery (search/filters/sort) · trust signals · speed/mobile.

## Competitors

| Site | URL | Known for (from what was seen) |
|---|---|---|
| skills.sh | https://skills.sh | `npx skills` CLI; one page per sub-skill (/owner/repo/skill) with install count, first seen, truncated SKILL.md, and "Security Audits" from Gen Agent Trust Hub, Socket and Snyk (checked 2026-12-25) |
| Claude Marketplaces | https://claudemarketplaces.com | Skills + plugins + MCP servers in one catalog; ranks #1 for "claude code skills directory marketplace" |
| SkillsMP | https://www.skillsmp.com | Skills marketplace (not checked yet) |
| MCP Market | https://mcpmarket.com | MCP + skills; per-platform install guides translated into zh/ja/es |
| mdskills.ai | https://www.mdskills.ai | Skills directory with /learn troubleshooting articles (fr/zh/de copies) |
| agensi.io | https://www.agensi.io | Paid/free skills store with /learn guides (Quick Answer + FAQ) |
| QASkills.sh | https://qaskills.sh | QA-testing skills + very long blog guides |
| claudskills.com | https://claudskills.com | "Open SKILL.md registry" |
| tessl.io registry | https://tessl.io/registry | Per-sub-skill pages with full SKILL.md, Snyk scan, Quality/Impact eval %, and a list of forks/copies with sync status (checked 2026-12-25) |
| skillsdirectory.com | https://www.skillsdirectory.com | Skills directory (not checked yet) |
| mcpservers.org | https://mcpservers.org/agent-skills | Per-sub-skill pages (/agent-skills/obra/brainstorming) with full SKILL.md, install command, ZIP download; URL copies in hi/id/es/pt-BR/tr; no safety info |
| LobeHub / HackerNoon / Mind the Product | lobehub.com/skills, hackernoon.com/skills, mindtheproduct.com/c/resources/agent-skills | Also have per-sub-skill pages ranking for "obra superpowers brainstorming skill" (not opened) |
| Oathe | https://oathe.ai | Security audit badge for skills (seen in rebelytics README next to SkillNest link) — direct competitor to our safety badge |

## Log

### 2026-12-24 — rankings: troubleshooting queries (mdskills.ai, agensi.io, qaskills.sh, mcpmarket)
Checked: WebSearch "claude code skill not triggering", "how to install skills", "claude code skill not loading" (with site: hints, so results are web-wide). Top results: dev.to posts, mdskills.ai/learn/claude-code-skills-not-loading, agensi.io/learn/claude-code-skills-not-working-troubleshooting, qaskills.sh/blog/claude-skill-not-triggering-troubleshooting, mcpmarket.com/tools/skills/how-to-install, claudeissues.com. SkillNest did not appear in any of the ~17 results per query, although we have matching pages (/blog/claude-code-skill-not-loading/, /blog/claude-code-skill-not-triggering/, /blog/how-to-install-claude-skills/).
Competitor pages (fetched): agensi ~1,100 words, "Quick Answer" callout, 7-question FAQ, "Last updated: 3 May 2026". qaskills ~6,000 words, 4-question FAQ, numbered 9-step decision tree, dated 2026-07-15. mdskills ~950 words, prose, no FAQ, paths that do not match ~/.claude/skills (likely wrong). mcpmarket install page ~300 words + platform comparison table, no date.
SkillNest (curl): not-loading 1,503 words, 10 numbered causes, dateModified 2026-11-24, no FAQPage schema, no quick-answer box. not-triggering 1,199 words, no FAQ schema. how-to-install 2,128 words, has FAQPage. None of the competitor pages has an interactive checker; SkillNest has /tools/skill-md-validator/ but only in the nav/footer of these posts.
Proposals:
1. Add a 2–3 sentence "Quick answer" box at the top and a 5–7 question FAQ with FAQPage JSON-LD to /blog/claude-code-skill-not-loading/ and /blog/claude-code-skill-not-triggering/ (site/troubleshoot_posts.py / build.py ~L1192). Matches the format of the pages that rank (agensi, qaskills) and makes the answer quotable in snippets/AI answers. Bump dateModified. Effort S.
2. Embed the SKILL.md validator inline as "Step 0: paste your SKILL.md" on both posts (reuse site/validator_page.py JS). No ranking competitor has an interactive check; it answers causes 2–6 instantly and keeps the visitor on the page. Effort S–M.

### 2026-12-25 — skills.sh (+ tessl, mcpservers.org): skill-page content and trust signals
Checked: WebSearch "skills.sh obra superpowers brainstorming skill" → ~19 results, all per-sub-skill pages: skills.sh (several forks too), mcpservers.org (6 language URLs), tessl.io (3 copies), lobehub, hackernoon, mindtheproduct. No SkillNest result. Fetched (web-fetch; skills.sh and mcpservers came back as stored copies from 2026-12-24/23; skills.sh is not reachable from the run's shell): skills.sh/obra/superpowers/brainstorming (~200 words: install cmd `npx skills add https://github.com/obra/superpowers --skill brainstorming`, 476.8K installs, first seen Jan 19 2026, short summary, SKILL.md cut at "Show more", Security Audits: Gen Agent Trust Hub Pass, Socket Pass, Snyk Fail; no FAQ, no last-updated). tessl.io/registry/skills/github/openai/plugins/brainstorming (full SKILL.md, Snyk "Passed", Quality 71%, Impact 88%, "last updated 3 months ago", list of copies marked in sync / Stale / Modified). mcpservers.org/agent-skills/obra/brainstorming (full SKILL.md, install cmd, ZIP, no safety).
SkillNest (curl): /skills/superpowers/ 200, 84 KB, ~7,900 words incl. nav, 0.16 s; quick answer, install cmd, SessionStart-hook explanation, "review first" verdict, skills.sh install totals, FAQPage + SoftwareApplication JSON-LD, dateModified 2026-12-18, "Watch out for copies" section. But /skills/brainstorming/ and /skills/systematic-debugging/ are 404: sub-skills of collections have no page. Also no mention of other scanners' results (Snyk/Socket/Gen) anywhere on the page. Side note: many listed skills 301 to GitHub (e.g. /skills/agent-browser/, /skills/vercel-labs-agent-skills/) or 404 (/skills/reanimate/) because of the December index prune; skill `skill-creator` in skills.json points to a fork (daillyteen3056-rgb/claude-skills-dir), worth checking.
Proposals:
1. Sub-skill sections with their own anchor URLs, then pages only for the biggest collections: for the ~10 most-installed collections (superpowers first), render one block per sub-skill on the collection page (#brainstorming: its description/trigger, file count, own scan findings, `npx skills add … --skill X` and the Claude Code plugin command), and generate /skills/<collection>/<sub-skill>/ pages only where the SKILL.md is substantial, canonical back to the collection unless it has Search Console impressions. Every competitor ranks for "<sub-skill> skill" queries with one page per sub-skill; SkillNest's richer content is invisible for them. Touches site/build.py (skill page generation), data/skill_md, data/index-keep.json policy. Effort M.
2. "What other scanners say" row in the safety section: skills.sh already shows Gen/Socket/Snyk verdicts per skill (Snyk Fail on brainstorming while ours says review first because of the hook). Show those verdicts next to ours with a one-line reason when they differ ("Snyk flags X; we flag the SessionStart hook"), linking each source. Turns SkillNest into the page that explains disagreements instead of one more verdict, a trust signal no competitor has. Needs the skills.sh fetch that already feeds install counts (data/installs.json) to also store audit results. Touches site/safety_page.py / skill page safety block in build.py. Effort S–M.

