---
url: https://skillnest.dev/skills/xiaodou-open-platform/
title: "Xiaodou Open Platform: Alipay & WeChat Pay Skill"
description: "Integrate China Alipay and WeChat Pay APIs in Claude Code using Xiaodou Open Platform (xiaodou-official/xiaodou-open-platform). RSA2 signing, demo & FAQ."
h1: "Xiaodou Open Platform — Alipay & WeChat Pay Integration Skill for Claude Code"
repo: "xiaodou-official/xiaodou-open-platform"
---

# Xiaodou Open Platform — Alipay & WeChat Pay Integration Skill for Claude Code

## What Xiaodou Open Platform Does
Xiaodou Open Platform (`xiaodou-official/xiaodou-open-platform`) is an open-source payment integration kit and AI Agent Skill built for indie developers and businesses who need to wire Alipay and WeChat Pay (`ALIPAY_H5` and `WECHAT_H5`) into web apps without hunting through scattered Chinese payment docs. Instead of guessing request signatures or webhook formats, you drop the bundled `skill/` instructions into Claude Code so your coding agent implements order creation, order lookup, refunds, and `XD-Webhook-v1` signature verification from a single verified reference.

The repository ships with 15 integration guides, four-language signing examples (Node.js, Java, PHP, Python) with golden test vectors, and a zero-dependency local H5 cashier demo (`demo/h5-cashier/`) that simulates the complete order-to-refund lifecycle offline.

## Key Capabilities
* **Individual and business onboarding support:** Supports individual developer accounts (ID card + bank card, no business license required) alongside sole proprietorships and companies, with settlement handled by licensed payment institutions.
* **Seven core server-to-server endpoints:** Covers create order, retry/re-fetch, query order, close order, refund, query refund, and settlement account lookup.
* **Cryptographic signing examples:** Includes `XD-Signature-v1` (RSA2) request/response signing and `XD-Webhook-v1` raw-byte verification across Node.js, Java, PHP, and Python.
* **Epay protocol compatibility:** Offers zero-code migration for existing Epay plugins plus verified integration compatibility with `Sub2API` and `New API`.

## Install Command
```bash
git clone https://github.com/xiaodou-official/xiaodou-open-platform.git
```
The repository has no plugin installer. Point Claude Code at `skill/SKILL.md` and the `examples/` folder when implementing checkout endpoints in your backend.

## Recommended Implementation Workflow
1. Run the offline `demo/h5-cashier/` simulation first to understand how order states and webhook callbacks transition.
2. Validate your RSA2 signing code against the repository's golden vectors in `examples/node/` (or Java, PHP, Python) before calling live endpoints.
3. Implement server-side order creation and return only `payUrl` or the Alipay `qrCode` to the browser.
4. Fulfill digital goods strictly after verifying a signed webhook (`eventId` deduplicated) or an authenticated server-side order query—never trust a frontend `returnUrl` redirect.

## Safety & Permissions Note
Payment integrations handle real money and cryptographic secrets. Never expose your RSA2 private key, `appId`, or `kid` in browser JavaScript or commit them to Git. Configure server egress IP whitelists, verify raw webhook bytes before updating order records, and test live flows with a ¥0.01 transaction before opening checkout to customers.

## Related Skills & Guides
Pair this skill with [Best Claude Code Skills for Git & GitHub](/best/git/) to review payment diffs cleanly, [Claude Code code review guide](/how-to/claude-code-code-review/), and [SkillNest.dev Directory](/).

## FAQ
**Does Xiaodou Open Platform require a Chinese business license?**
No. Individual developers can onboard with a national ID card and personal bank card, while businesses can register with a business license for higher limits.

**Is this repository an official npm or PyPI SDK?**
No. It is the canonical documentation, reference signing examples, offline demo, and AI agent skill package rather than a compiled library package.

**How should my backend confirm a payment succeeded?**
Never release digital goods when a user lands on `returnUrl`. Confirm payment strictly via a verified `XD-Webhook-v1` callback or a server-side order query response.
