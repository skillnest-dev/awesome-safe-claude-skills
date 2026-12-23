#!/usr/bin/env python3
"""Check that the live site's JavaScript features work, in a real browser.

The HTTP check (site_check.py) only sees that pages answer 200. In Dec 2026 the home search was
broken for days ("hasScr is not defined") while every page still answered 200. This opens the
pages in Chromium and uses them like a visitor:

  1. Home search: typing a word shows results, the "Has scripts" filter toggles, ?q= works.
  2. Desktop nav: the Tools dropdown opens and lists its links.
  3. Phone nav: "Check a skill" is visible and the menu button opens the menu.
  4. Safety checker: the form reacts to input (no network: it rejects a non-skill link).
  5. No JavaScript errors on the pages visited.

Prints a Markdown report. Exits 1 if anything failed.
Needs: pip install playwright && python -m playwright install --with-deps chromium
"""
from __future__ import annotations

import os
import sys

from playwright.sync_api import sync_playwright

SITE = os.environ.get("SITE_URL", "https://skillnest.dev").rstrip("/")
BLOCK = ("googletagmanager", "googlesyndication", "google-analytics", "cloudflareinsights")
PAGES = ["/", "/tools/skill-safety-checker/", "/best/", "/skills/humanizer/", "/category/development/", "/blog/"]


def main() -> int:
    problems: list[str] = []
    errors: list[str] = []

    def watch(page, label):
        page.on("pageerror", lambda e: errors.append(f"{label}: {e}"))
        page.route("**/*", lambda r: r.abort() if any(b in r.request.url for b in BLOCK) else r.continue_())

    def check(ok: bool, what: str):
        if not ok:
            problems.append(what)

    with sync_playwright() as p:
        b = p.chromium.launch()

        # --- Desktop ---
        ctx = b.new_context(viewport={"width": 1280, "height": 800})
        page = ctx.new_page()
        watch(page, "desktop")
        page.goto(SITE + "/", wait_until="domcontentloaded")
        page.fill("#q", "pdf")
        try:
            page.wait_for_selector("#results article", timeout=15000)
        except Exception:
            pass
        n = page.locator("#results article").count()
        check(n >= 5, f"Home search: typing \"pdf\" showed {n} results (expected at least 5).")
        page.click("#qScripts")
        page.wait_for_timeout(500)
        check(page.get_attribute("#qScripts", "aria-pressed") == "true", "Home search: the \"Has scripts\" button does not toggle.")
        n2 = page.locator("#results article").count()
        check(n2 >= 1, f"Home search: with \"Has scripts\" on, \"pdf\" showed {n2} results (expected at least 1).")

        page.click("#qScripts")  # off again
        page.click("#qLow")
        page.wait_for_timeout(500)
        check(page.get_attribute("#qLow", "aria-pressed") == "true", "Home search: the \"Low risk\" button does not toggle.")
        n_low = page.locator("#results article").count()
        chips = page.locator("#results article .chip", has_text="Low risk").count()
        check(n_low >= 1 and chips >= n_low, f"Home search: \"Low risk\" filter showed {n_low} results, {chips} marked Low risk.")

        page.goto(SITE + "/category/development/", wait_until="load")
        before = page.locator("section .grid article").count()
        page.click("#catLowToggle")
        page.wait_for_timeout(300)
        after = page.locator("section .grid article").count()
        check(page.get_attribute("#catLowToggle", "aria-pressed") == "true" and 0 < after <= before,
              f"Category page: \"Low risk only\" went from {before} to {after} skills.")

        page.goto(SITE + "/?q=seo", wait_until="domcontentloaded")
        try:
            page.wait_for_selector("#results article", timeout=15000)
        except Exception:
            pass
        n3 = page.locator("#results article").count()
        check(n3 >= 5, f"Home search: /?q=seo showed {n3} results (expected at least 5).")

        nav_h = page.evaluate("Math.round(document.querySelector('nav').getBoundingClientRect().height)")
        check(nav_h <= 90, f"Desktop nav is {nav_h}px tall: it no longer fits on one line.")
        page.click("nav .navl .dd summary")
        page.wait_for_timeout(200)
        tools = page.locator("nav .navl .dd .ddp a").count()
        vis = page.is_visible("nav .navl .dd .ddp")
        check(vis and tools >= 5, f"Desktop nav: the Tools dropdown did not open properly ({tools} links, visible={vis}).")

        page.goto(SITE + "/tools/skill-safety-checker/", wait_until="domcontentloaded")
        page.fill("#sc-url", "not a link")
        page.click("#sc-run")
        page.wait_for_timeout(500)
        out = page.inner_text("#sc-out")
        check("Enter a GitHub URL" in out, "Safety checker: the form did not react to input (its script may be broken).")

        for path in PAGES:
            pg = ctx.new_page()
            watch(pg, path)
            r = pg.goto(SITE + path, wait_until="load")
            check(r is not None and r.status == 200, f"{path} answered {r.status if r else 'nothing'}.")
            over = pg.evaluate("document.documentElement.scrollWidth - window.innerWidth")
            check(over <= 2, f"{path} on desktop is {over}px wider than the screen.")
            pg.close()
        ctx.close()

        # --- Phone ---
        ctx = b.new_context(**p.devices["iPhone 13"])
        page = ctx.new_page()
        watch(page, "phone")
        page.goto(SITE + "/", wait_until="load")
        check(page.is_visible("nav .mcheck"), "Phone nav: the \"Check a skill\" button is not visible.")
        page.click("nav .mm summary")
        page.wait_for_timeout(200)
        links = page.locator("nav .mm .ddp a").count()
        check(page.is_visible("nav .mm .ddp") and links >= 8, f"Phone nav: the menu did not open properly ({links} links).")
        over = page.evaluate("document.documentElement.scrollWidth - window.innerWidth")
        check(over <= 2, f"Home on a phone is {over}px wider than the screen.")
        page.fill("#q", "pdf")
        try:
            page.wait_for_selector("#results article", timeout=20000)
        except Exception:
            pass
        n4 = page.locator("#results article").count()
        check(n4 >= 5, f"Phone: home search for \"pdf\" showed {n4} results (expected at least 5).")
        ctx.close()
        b.close()

    for e in errors[:10]:
        problems.append(f"JavaScript error: {e}")

    if problems:
        print(f"\n## Browser check: {len(problems)} problem(s)\n")
        print("\n".join(f"- {x}" for x in problems))
        return 1
    print("\nBrowser check: search, filters (scripts, low risk), nav menus and the safety checker work on desktop and phone.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
