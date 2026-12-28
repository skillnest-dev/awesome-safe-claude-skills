# Skill page stability log

Daily check from the growth run: each skill page fetched 10 times with curl (no query string). Pages that badges and Google link to must not answer 404.

## 2026-12-27
Flaky on 8 tries each: video-fetcher-to-markdown 6/8 404, clean-your-phone 3/8 404, wifi-optimizer 3/8 404 (from competitors.md side finding).

## 2026-12-28
- ~00:50 UTC: sprite-gen 4/8 404, blender-anything 4/8 404, clean-your-phone 3/10 404. Headers on a 404-era HEAD request: cf-cache-status DYNAMIC, age 125632, cache-control s-maxage=86400, stale-while-revalidate=604800, x-robots-tag noindex.
- 00:58 UTC: the same five slugs (sprite-gen, blender-anything, clean-your-phone, video-fetcher-to-markdown, wifi-optimizer) 15/15 200 each, colos CMH and ATL.
- 01:02 UTC: 93 slugs (all contacted/proposed badge repos + 20 random from sitemap-skills.xml) 10/10 200, 0 flaky.
- Latest Actions runs: Build check 2026-12-28 00:44 UTC, Daily rescan 2026-12-27 13:26 UTC, Weekly scrape 2026-12-27 08:06 UTC. The 404s were seen a few minutes after the 00:44 build check, and they had stopped by 00:58. That fits a short window after a deploy, but this is not confirmed.
- 04:26–04:27 UTC (manual re-run): 98 slugs × 10 = 980 requests (73 skill slugs of contacted/proposed badge repos, the five named slugs, 20 random from sitemap-skills.xml): all 200, 0 flaky, 0 always-404. Colo ORD only, cf-cache-status DYNAMIC, no age header. Badges of today's 5 proposals 200.
- Latest Actions runs: Site check 2026-12-28 02:51 UTC, Build check 00:44 UTC, Daily rescan 2026-12-27 13:26 UTC, Weekly scrape 2026-12-27 08:06 UTC. Clean ~3.7 h after the last build, same as the 00:58/01:02 checks; the 404s were only seen in the first minutes after a deploy so far.
