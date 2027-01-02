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

## 2026-12-29
- 00:42 UTC: 96 slugs × 10 (all 87 contacted/proposed badge-repo slugs incl. today's 4 picks, the five named slugs, 20 random from sitemap-skills.xml). 923×200, 37×404. Every 404 is one of the five named slugs: sprite-gen 8/10 404, blender-anything 8/10, video-fetcher-to-markdown 9/10, wifi-optimizer 7/10, clean-your-phone 5/10. All other 91 slugs 10/10 200.
- 00:48 UTC re-run of the five: 404 8/10, 7/10, 9/10, 5/10, 9/10. Today's picks 10/10 200, badges 200.
- Pattern: every 404 came from colo CMH (cf-cache-status DYNAMIC, no age, cache-control no-store, 404 page). The 200s for these five came only from ORD and carried an age header of 212,093–288,188 s (2.5–3.3 days old copies). Other pages on ORD have no age header. So the current deploy has no page for these slugs (in site/build.py thin skills get a page only if their repo is in badge-outreach contacted/proposed; none of the five is), and ORD still serves stale copies. Not a random origin fault.
- Latest Actions runs: Build check + Site check 2026-12-29 00:40 UTC (deploy ~1 min before the first check), Daily rescan 2026-12-28 16:48 UTC, Build check 2026-12-28 10:27 and 07:23 UTC. Weekly scrape not in the last 8 runs.
- Note: the 5 proposals from 2026-12-23 dropped today will lose their pages at the next build for the same reason (fine, no issue was opened).

## 2026-12-30
- 00:40–00:41 UTC: 97 slugs × 10 = 970 requests (75 slugs of contacted/proposed badge repos incl. the 5 proposals expired today, the six retired slugs, 20 random from sitemap-skills.xml). 910×200, 60×301, 0×404, 0 flaky.
- Six retired slugs (sprite-gen, blender-anything, clean-your-phone, video-fetcher-to-markdown, wifi-optimizer, delegate-skills): 10/10 301 each, Location = own GitHub repo (cf-cache-status DYNAMIC). All other 91 slugs 10/10 200. Colos CMH 775, ORD 117, ATL 78.
- Side note: the same retired URL without the trailing slash (/skills/sprite-gen) answers 404; the 301 rule only covers /skills/SLUG/.
- Latest Actions runs: Build check 2026-12-30 00:38, 00:27 and 2026-12-29 23:55 UTC; Daily rescan 2026-12-29 15:06 UTC; Site check 2026-12-29 13:44 UTC. Weekly scrape not in the last 8 runs. Checked ~2 min after a deploy and still clean.

## 2026-12-31
- 00:40:48–00:41:17 UTC: 121 slugs × 10 = 1,210 requests (69 slugs of contacted/proposed badge repos incl. the 4 proposals expired today, 25 accepted submissions, the six retired slugs, 20 random from sitemap-skills.xml). 1,150×200, 60×301, 0×404, 0 flaky. Colos CMH 696, ORD 514.
- Six retired slugs 10/10 301 each, Location = own GitHub repo. All submitted slugs 10/10 200.
- Method note: a first pass read the status from `curl -D -` and got 200 for everything, because the run's HTTPS proxy adds a "HTTP/1.1 200 Connection established" line first. Use `-w %{http_code}`. Earlier 404 counts were not affected (a 404 can't come from that line).
- Latest Actions runs: Build check + Site check 2026-12-31 00:36 UTC (commit 505a505; Build check success), earlier builds 00:21, 00:13, 2026-12-30 23:58 UTC; Daily rescan 2026-12-30 14:26 UTC; Weekly scrape 2026-12-30 08:56 UTC. Checked ~4 min after a deploy and clean.

## 2027-01-01
- 00:40:18–00:40:52 UTC: 115 slugs × 10 = 1,150 requests (61 slugs of contacted/proposed badge repos, 28 accepted submissions, the six retired slugs, 20 random from sitemap-skills.xml). 1,090×200, 60×301, 0×404, 0 flaky, 0 unexpected.
- Six retired slugs 10/10 301 each, Location = own GitHub repo (re-checked 00:41 one by one). Colos (one extra pass, 115 requests): ORD 105, CMH 10.
- Latest Actions runs: Build check 2026-12-31 23:06 UTC (8eef60d, success), Submission alert 18:30, Daily rescan 14:38, Build check 03:42 / 02:18 / 01:14, Site check 03:41. Checked ~1.5 h after the last deploy; clean.
- Note: gh api only answers under the old repo name (skillnest-dev/claude-skills-dir); the new name is refused for this run.

## 2027-01-02
- 13:53:58–13:54:26 UTC: 112 slugs × 10 = 1,120 requests (57 slugs of contacted/proposed badge repos, 29 accepted submissions, the six retired slugs, 20 random from sitemap-skills.xml). 1,060×200, 60×301, 0×404, 0 flaky, 0 unexpected. Colo ORD only, cf-cache-status DYNAMIC, no age header.
- Six retired slugs 10/10 301 each, Location = own GitHub repo. All submitted slugs 10/10 200.
- Latest Actions runs: Build check + Site check 2027-01-02 13:48 UTC (1aa3a3a, success), Daily rescan 13:49 (running), Submission alert 09:32, Site check 03:26, Daily rescan 2027-01-01 15:01, Build check 2027-01-01 00:47. Checked ~5 min after a deploy; clean. Weekly scrape not in the last 8 runs.
