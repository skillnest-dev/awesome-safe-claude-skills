# Competitors: Claude Code / agent skills directories

Running log for the daily growth run. Read before each run so findings are not repeated.
Rotate: pick the competitor + aspect checked least recently.
Aspects: rankings (who wins our queries) · missing page types · skill-page content · discovery (search/filters/sort) · trust signals · speed/mobile.

## Competitors

| Site | URL | Known for (from what was seen) |
|---|---|---|
| skills.sh | https://skills.sh | `npx skills` CLI and skill listings (pages not checked yet) |
| Claude Marketplaces | https://claudemarketplaces.com | Skills + plugins + MCP servers in one catalog; ranks #1 for "claude code skills directory marketplace" |
| SkillsMP | https://www.skillsmp.com | Skills marketplace (not checked yet) |
| MCP Market | https://mcpmarket.com | MCP + skills; per-platform install guides translated into zh/ja/es |
| mdskills.ai | https://www.mdskills.ai | Skills directory with /learn troubleshooting articles (fr/zh/de copies) |
| agensi.io | https://www.agensi.io | Paid/free skills store with /learn guides (Quick Answer + FAQ) |
| QASkills.sh | https://qaskills.sh | QA-testing skills + very long blog guides |
| claudskills.com | https://claudskills.com | "Open SKILL.md registry" |
| tessl.io registry | https://tessl.io/registry | Skill registry (seen in search results, not checked yet) |
| skillsdirectory.com | https://www.skillsdirectory.com | Skills directory (not checked yet) |
| Oathe | https://oathe.ai | Security audit badge for skills (seen in rebelytics README next to SkillNest link) — direct competitor to our safety badge |

## Log

### 2026-12-24 — rankings: troubleshooting queries (mdskills.ai, agensi.io, qaskills.sh, mcpmarket)
Checked: WebSearch "claude code skill not triggering", "how to install skills", "claude code skill not loading" (with site: hints, so results are web-wide). Top results: dev.to posts, mdskills.ai/learn/claude-code-skills-not-loading, agensi.io/learn/claude-code-skills-not-working-troubleshooting, qaskills.sh/blog/claude-skill-not-triggering-troubleshooting, mcpmarket.com/tools/skills/how-to-install, claudeissues.com. SkillNest did not appear in any of the ~17 results per query, although we have matching pages (/blog/claude-code-skill-not-loading/, /blog/claude-code-skill-not-triggering/, /blog/how-to-install-claude-skills/).
Competitor pages (fetched): agensi ~1,100 words, "Quick Answer" callout, 7-question FAQ, "Last updated: 3 May 2026". qaskills ~6,000 words, 4-question FAQ, numbered 9-step decision tree, dated 2026-07-15. mdskills ~950 words, prose, no FAQ, paths that do not match ~/.claude/skills (likely wrong). mcpmarket install page ~300 words + platform comparison table, no date.
SkillNest (curl): not-loading 1,503 words, 10 numbered causes, dateModified 2026-11-24, no FAQPage schema, no quick-answer box. not-triggering 1,199 words, no FAQ schema. how-to-install 2,128 words, has FAQPage. None of the competitor pages has an interactive checker; SkillNest has /tools/skill-md-validator/ but only in the nav/footer of these posts.
Proposals:
1. Add a 2–3 sentence "Quick answer" box at the top and a 5–7 question FAQ with FAQPage JSON-LD to /blog/claude-code-skill-not-loading/ and /blog/claude-code-skill-not-triggering/ (site/troubleshoot_posts.py / build.py ~L1192). Matches the format of the pages that rank (agensi, qaskills) and makes the answer quotable in snippets/AI answers. Bump dateModified. Effort S.
2. Embed the SKILL.md validator inline as "Step 0: paste your SKILL.md" on both posts (reuse site/validator_page.py JS). No ranking competitor has an interactive check; it answers causes 2–6 instantly and keeps the visitor on the page. Effort S–M.
