---
url: https://skillnest.dev/skills/reanimate/
title: "reanimate: Reverse-Engineer Web Animations with Claude Code"
description: "reanimate records an animation from a site, video, GIF or Lottie, rebuilds it in your code and compares both until they match. Install and example prompts."
h1: "reanimate: Rebuild Any Animation in Your Code, Then Compare"
repo: "NiazMorshed2007/reanimate"
---

# reanimate: Rebuild Any Animation in Your Code, Then Compare

## What it does
reanimate (NiazMorshed2007/reanimate, MIT) is a Claude Code skill that reverse-engineers animations you like so you can build your own on top. It works from a live site, a screen recording, an MP4, a GIF or a Lottie file. It records the original, rebuilds it in your code, records the copy the same way and compares the two, round after round, until the numbers match.

## Features
* **Measures, does not guess:** a one-shot rebuild from a screenshot misses motion; reanimate films both versions and shows what is still off.
* **Many sources:** a URL, a time range of a screen recording, an MP4, a GIF or a Lottie file.
* **Into your component:** you say where the result should go, for example `components/Hero.tsx`.
* **Examples:** the repo recreates animations from sites such as stripe.com and vercel.com as a study of the technique.

## Install
```bash
npx skills add NiazMorshed2007/reanimate -g
```
Commands are copied from the project's README; check it for updates before you run them, and read the safety scan on this page first.

## Example prompts
* `/reanimate the hero entrance on https://example.com, into components/Hero.tsx`
* `/reanimate this loader, 0:03 to 0:05 of ~/Downloads/loader.mov`

## When to use it
* **Use it when** you saw an animation you like and want a close, editable starting point in your own code.
* **Skip it when** you plan to ship someone else's design as-is: use it to learn the technique and make your own.

## FAQ
**How do I install reanimate?**  
`npx skills add NiazMorshed2007/reanimate -g`, and add `-a claude-code` to skip the agent question.

**What can reanimate copy from?**  
A live site, a screen recording, an MP4, a GIF or a Lottie file.

**Is reanimate affiliated with the sites in its examples?**  
No. The README says the examples are a study of the technique and are not affiliated with or endorsed by those companies.

## Related
[animation-styles](/skills/animation-styles/) · [Best web design skills](/best/web-design/) · [Best video skills](/best/video/)
