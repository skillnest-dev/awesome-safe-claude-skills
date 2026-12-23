"""End-to-end test: real extension in Chromium, GitHub pages replaced by fixtures, real skillnest.dev data."""
import asyncio, json, os, sys, tempfile, time, glob
from playwright.async_api import async_playwright

EXT = sys.argv[1] if len(sys.argv) > 1 else "/home/claude/repo/extension"
CHROME = glob.glob("/opt/pw-browsers/chromium-1243/chrome-linux*/chrome")[0]

def fixture(path):
    # Minimal GitHub-like page: header + a file list. Folders that hold a skill list SKILL.md, like GitHub does.
    skill_md = path.rstrip("/").endswith(("aspnet-core", "my-unlisted-skill"))
    files = ["README.md", "LICENSE"] + (["SKILL.md"] if skill_md else [])
    owner_repo = "/".join(path.strip("/").split("/")[:2])
    links = "".join(f'<tr><td><a href="/{owner_repo}/blob/main/{f}" title="{f}">{f}</a></td></tr>' for f in files)
    nav = '<a id="nav-obra" href="/obra/superpowers">superpowers</a> <a id="nav-sub" href="/' + owner_repo + '/issues">issues</a>'
    return f"<!doctype html><html><head><title>{path} · GitHub</title></head><body><h1>{path}</h1>{nav}<table>{links}</table></body></html>"

async def pill(page, timeout=6):
    end = time.time() + timeout
    while time.time() < end:
        r = await page.evaluate("""() => { const h = document.getElementById('skillnest-pill-host');
            if (!h || !h.shadowRoot) return null;
            const a = h.shadowRoot.querySelector('a'); const b = h.shadowRoot.querySelector('b');
            const d = h.shadowRoot.querySelector('.d'); const w = h.shadowRoot.querySelector('.w'); const dot = h.shadowRoot.querySelector('.dot');
            return {title: b && b.textContent, detail: d && d.textContent, why: w && w.textContent, href: a && a.href, link: a && a.textContent,
                    color: dot && dot.style.background}; }""")
        if r: return r
        await asyncio.sleep(0.25)
    return None

async def main():
    results = []
    def check(name, ok, info=""):
        results.append((name, ok)); print(("PASS " if ok else "FAIL ") + name + ("" if ok else f"  -> {info}"))
    async with async_playwright() as p:
        ctx = await p.chromium.launch_persistent_context(tempfile.mkdtemp(), executable_path=CHROME, headless=True,
            args=["--headless=new", f"--disable-extensions-except={EXT}", f"--load-extension={EXT}",
                  "--proxy-server=" + os.environ.get("HTTPS_PROXY", "http://127.0.0.1:35545")])
        errors = []
        async def gh(route):
            url = route.request.url
            path = url.split("github.com", 1)[1].split("?")[0] or "/"
            await route.fulfill(status=200, content_type="text/html", body=fixture(path))
        await ctx.route("https://github.com/**", gh)
        async def ssh(route):
            path = route.request.url.split("skills.sh", 1)[1].split("?")[0] or "/"
            await route.fulfill(status=200, content_type="text/html",
                                body=f"<!doctype html><html><head><title>{path} | skills.sh</title></head><body><h1>{path}</h1></body></html>")
        await ctx.route("https://skills.sh/**", ssh)
        await ctx.route("https://www.skills.sh/**", ssh)
        page = await ctx.new_page()
        page.on("console", lambda m: errors.append(m.text) if m.type == "error" else None)
        page.on("pageerror", lambda e: errors.append(str(e)))

        sw = ctx.service_workers[0] if ctx.service_workers else await ctx.wait_for_event("serviceworker", timeout=10000)
        check("service worker started", bool(sw), "no SW")

        t0 = time.time()
        await page.goto("https://github.com/blader/humanizer")
        r = await pill(page, 12)
        check("humanizer shows Low risk", r and r["title"] == "Low risk", r)
        check("humanizer links to its SkillNest page", r and r["href"] == "https://skillnest.dev/skills/humanizer/", r)
        print(f"     first lookup incl. download: {time.time()-t0:.1f}s")

        await page.goto("https://github.com/obra/superpowers")
        r = await pill(page)
        check("superpowers shows Review first", r and r["title"] == "Review first", r)

        await page.goto("https://github.com/anthropics/skills")
        r = await pill(page)
        check("anthropics/skills root uses whole-repo result", r and r["title"] == "Low risk", r)

        await page.goto("https://github.com/anthropics/skills/tree/main/skills/docx")
        r = await pill(page)
        check("unscanned sub-skill offers a check", r and "not scanned" in r["title"] and "skill-safety-checker" in r["href"], r)

        await page.goto("https://github.com/openai/skills/tree/main/skills/.curated/aspnet-core")
        r = await pill(page)
        check("unlisted folder with SKILL.md offers a check", r and "not in SkillNest" in r["title"], r)
        check("check link scans that folder", r and "tree%2Fmain%2Fskills%2F.curated%2Faspnet-core" in r["href"], r)

        await page.goto("https://github.com/openai/skills")
        r = await pill(page, 5)
        check("unlisted repo without SKILL.md shows nothing", r is None, r)

        await page.goto("https://github.com/settings/profile")
        r = await pill(page, 3)
        check("GitHub settings page shows nothing", r is None, r)

        # In-page navigation like GitHub's (no reload)
        await page.goto("https://github.com/blader/humanizer")
        await pill(page)
        await page.evaluate("history.pushState({}, '', '/obra/superpowers')")
        await asyncio.sleep(2)
        r = await pill(page)
        check("in-page navigation updates the badge", r and r["title"] == "Review first", r)

        # Dismiss
        await page.goto("https://github.com/obra/superpowers")
        await pill(page)
        await page.evaluate("document.getElementById('skillnest-pill-host').shadowRoot.querySelector('button').click()")
        await asyncio.sleep(0.5)
        gone = await page.evaluate("!document.getElementById('skillnest-pill-host')")
        check("× hides the badge", gone)
        await page.goto("https://github.com/obra/superpowers/tree/main/skills")
        r = await pill(page, 3)
        check("stays hidden in the same repo", r is None, r)
        await page.goto("https://github.com/blader/humanizer")
        r = await pill(page)
        check("other repos still show", r and r["title"] == "Low risk", r)

        # v1.2: skills.sh pages
        await page.goto("https://www.skills.sh/blader/humanizer/humanizer")
        r = await pill(page)
        check("skills.sh: listed skill shows its result", r and r["title"] == "Low risk", r)
        await page.goto("https://www.skills.sh/anthropics/skills/docx")
        r = await pill(page)
        check("skills.sh: skill name picks that skill in a collection", r and "not scanned" in r["title"] and "skills.sh" in r["href"], r)
        await page.goto("https://www.skills.sh/obra/superpowers/brainstorming")
        r = await pill(page)
        check("skills.sh: unknown skill name falls back to the repo", r and r["title"] == "Review first", r)
        await page.goto("https://www.skills.sh/vercel-react-kit.surge.sh/find-skills")
        r = await pill(page)
        check("skills.sh: non-GitHub source gets a warning", r and r["title"] == "Not hosted on GitHub", r)
        await page.goto("https://www.skills.sh/someone-unknown/not-a-repo/x")
        r = await pill(page)
        check("skills.sh: unlisted skill offers a check of the skills.sh link", r and "not in SkillNest" in r["title"] and "skills.sh" in r["href"], r)
        await page.goto("https://www.skills.sh/audits")
        r = await pill(page, 3)
        check("skills.sh: audits page shows nothing", r is None, r)
        await page.goto("https://skills.sh/")
        r = await pill(page, 3)
        check("skills.sh: home page shows nothing", r is None, r)

        # Cache: the list is downloaded once
        c1 = await sw.evaluate("chrome.storage.local.get('repoCache').then(x => x.repoCache && x.repoCache.t)")
        await page.goto("https://github.com/obra/superpowers"); await pill(page)
        c2 = await sw.evaluate("chrome.storage.local.get('repoCache').then(x => x.repoCache && x.repoCache.t)")
        check("list is cached, not re-downloaded per page", c1 and c1 == c2, (c1, c2))
        n = await sw.evaluate("chrome.storage.local.get('repoCache').then(x => Object.keys(x.repoCache.repos).length)")
        check("cached list has thousands of repos", n > 4000, n)

        # Offline with no cache: nothing breaks
        await sw.evaluate("chrome.storage.local.clear()")
        await ctx.route("https://skillnest.dev/**", lambda r: r.abort())
        await page.goto("https://github.com/blader/humanizer")
        r = await pill(page, 4)
        check("offline, no cache: no badge, no crash", r is None, r)
        await ctx.unroute("https://skillnest.dev/**")

        # v1.1: why-line, toolbar badge, setting, popup
        await page.evaluate("sessionStorage.clear()")
        await page.goto("https://github.com/obra/superpowers/tree/main/docs")
        r = await pill(page)
        check("review badge explains why", r and "hooks" in (r.get("why") or ""), r)
        tab_id = await sw.evaluate("chrome.storage.session.get(null).then(s => +Object.keys(s).find(k => s[k] && s[k].repo === 'obra/superpowers').split(':')[1])")
        bt = await sw.evaluate(f"chrome.action.getBadgeText({{tabId: {tab_id}}})")
        check("toolbar icon shows ! for Review first", bt == "!", bt)
        await page.goto("https://github.com/blader/humanizer")
        r = await pill(page)
        check("low badge explains why", r and "no risky patterns" in (r.get("why") or "") or "Instructions only" in (r.get("why") or ""), r)
        bt = await sw.evaluate(f"chrome.action.getBadgeText({{tabId: {tab_id}}})")
        check("toolbar icon shows ✓ for Low risk", bt == "✓", bt)
        await page.goto("https://github.com/settings/profile"); await asyncio.sleep(1.5)
        bt = await sw.evaluate(f"chrome.action.getBadgeText({{tabId: {tab_id}}})")
        check("toolbar icon clears off skill pages", bt == "", bt)

        ext_id = sw.url.split("/")[2]
        pop = await ctx.new_page()
        await pop.add_init_script(f"chrome.tabs.query = async () => [{{id: {tab_id}, url: location.search ? 'https://github.com/x/y' : 'https://github.com/obra/superpowers'}}];")
        await page.goto("https://github.com/obra/superpowers"); await pill(page)
        await pop.goto(f"chrome-extension://{ext_id}/popup.html")
        await asyncio.sleep(0.8)
        txt = await pop.inner_text("#result")
        check("popup shows the current page's result", "Review first" in txt and "obra/superpowers" in txt, txt)
        await pop.click("#showPill")
        await asyncio.sleep(0.8)
        hidden = await page.evaluate("!document.getElementById('skillnest-pill-host')")
        check("unticking the setting hides the corner badge live", hidden)
        bt = await sw.evaluate(f"chrome.action.getBadgeText({{tabId: {tab_id}}})")
        check("toolbar icon still works with the corner badge off", bt == "!", bt)
        await pop.click("#showPill"); await asyncio.sleep(0.8)
        shown = await page.evaluate("!!document.getElementById('skillnest-pill-host')")
        check("ticking it again brings the badge back", shown)
        await pop.close()

        ext_errors = [e for e in errors if "skillnest" in e.lower() or "extension" in e.lower()]
        check("no extension errors in the page console", not ext_errors, ext_errors[:3])
        await ctx.close()
    bad = [n for n, ok in results if not ok]
    print(f"\n{len(results)-len(bad)}/{len(results)} passed")
    sys.exit(1 if bad else 0)

asyncio.run(main())
