---
url: https://skillnest.dev/skills/playwright-bot-bypass/
title: "playwright-bot-bypass: Why Playwright Gets Detected as a Bot"
description: "Why websites detect Playwright as a bot, what the playwright-bot-bypass skill changes (patchright, real headed Chrome) and what it can't get past. Authorized use."
h1: "playwright-bot-bypass: Why Playwright Gets Flagged as a Bot, and What This Skill Changes"
repo: "greekr4/playwright-bot-bypass"
---

# playwright-bot-bypass: Why Playwright Gets Flagged as a Bot, and What This Skill Changes

## Why Playwright gets detected
A default Playwright session looks different from a person's browser in ways a site can check: headless Chrome reports a "HeadlessChrome" user agent, software-rendered WebGL, an empty plugin list and `navigator.webdriver: true`, and the automation protocol itself leaves traces in the page. Fingerprint test pages such as bot.sannysoft.com show these differences in seconds, which is why scripts that work locally start hitting CAPTCHAs or "you are a bot" pages.

## What the skill does
playwright-bot-bypass (greekr4/playwright-bot-bypass, MIT, version 2.3.0) is a Claude Code plugin and agent skill that sets up browser automation to look like a normal Chrome session. According to its README, it does this mostly by using a real browser rather than faking values: the patchright driver instead of stock Playwright, Google Chrome in headed mode, and removing Playwright's own page markers. The author notes that earlier versions faked more browser values and that each fake became something a detector could spot. It also ships a Python route through undetected-chromedriver and test scripts that check the result against public fingerprint pages.

## What it does not get past
The README is direct about the limits. It does not change your IP reputation or rate limits, and it does not get past behavioral and CAPTCHA systems such as Cloudflare Turnstile, DataDome or Kasada. At least one detector it tests against still flags two signals. It needs a display, because the approach depends on a headed browser.

## Authorized use only
The author limits it to QA, accessibility testing and research on sites you own or are allowed to test, and asks users to respect each site's terms of service, `robots.txt` and the law, and not to use it against paywalls or rate limits. Many sites forbid automated access in their terms, so check before you point it at a site you don't control.

## Install
Claude Code:
```bash
/plugin marketplace add greekr4/playwright-bot-bypass
/plugin install playwright-bot-bypass@playwright-bot-bypass
```
Codex, Cursor and other agents: `npx skills add greekr4/playwright-bot-bypass`. It needs Node.js 18 or newer and Google Chrome installed (Chromium alone is not enough).

## Safety scan
Our weekly scan found no risky patterns in its files. It ships scripts that run on your machine, and the only outside site its code contacts is a fingerprint test page. Check the scan details below before you install.

Commands are copied from the project's README; check it for updates before you run them.
