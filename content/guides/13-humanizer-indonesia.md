---
url: https://skillnest.dev/skills/humanizer-indonesia/
title: "Humanizer Indonesia (adhiprib/humanizer-indonesia): AI Writing"
description: "Make AI-generated Indonesian papers, reports, and emails read naturally in Claude Code and Antigravity with Humanizer Indonesia. Install, metrics & FAQ."
h1: "Humanizer Indonesia — Natural Bahasa Indonesia Editing Skill for Claude Code"
repo: "adhiprib/humanizer-indonesia"
---

# Humanizer Indonesia — Natural Bahasa Indonesia Editing Skill for Claude Code

## What Humanizer Indonesia Does
Humanizer Indonesia (`adhiprib/humanizer-indonesia`) is an open-source `SKILL.md` editing workflow built specifically to make AI-assisted Bahasa Indonesia prose read naturally, clearly, and idiomatically—without claiming to cheat AI detectors. Generic English humanizers fail badly on Indonesian text because they miss local register shifts, stiff translated connectors, repetitive passive phrasing, and awkward formality mismatches between academic papers, business emails, and teaching modules.

This skill edits Indonesian drafts directly inside Claude Code, Google Antigravity, Codex, or ChatGPT/Gemini while also letting you audit files previously edited by another LLM. It includes a local Python measurement script (`scripts/metrik.py`) and custom voice presets so the final prose matches your real writing habits rather than a generic template.

## Key Capabilities
* **Bahasa Indonesia register calibration:** Tailored for academic papers, abstracts, proceedings, grant proposals, textbooks, teaching modules, institutional reports, and professional emails.
* **Custom personal voice presets:** Gather samples of your own Indonesian writing, ideally written without AI help, into a voice file such as `references/voice-yourname-id.md` so edits preserve your vocabulary and sentence cadence.
* **Transparent local metrics (`scripts/metrik.py`):** Measures readability and stylistic markers locally with Python 3 and reports metrics strictly when executed (never fabricated).
* **Cross-agent portability:** Works natively in Claude Code (`~/.claude/skills/`), Google Antigravity (`~/.gemini/config/skills/`), and portable plugin packages.

## Install Command
```bash
git clone https://github.com/adhiprib/humanizer-indonesia.git ~/.claude/skills/humanizer-indonesia
```
*For Google Antigravity (macOS/Linux):* `git clone https://github.com/adhiprib/humanizer-indonesia.git ~/.gemini/config/skills/humanizer-indonesia`

## Example Workflow
1. Place your draft (`laporan.md` or `abstrak.md`) and one sample of your own prior writing in your project folder.
2. Prompt Claude Code: *"Sunting `abstrak.md` dengan Humanizer Indonesia, register akademik, sesuaikan dengan gaya tulisan saya di `contoh-tulisan.md`, dan jalankan `scripts/metrik.py`."*
3. Review the diff and verify every number, citation, and technical term remains untouched.

## When to Use vs. When to Skip
* **Use Humanizer Indonesia** for Indonesian academic papers, abstracts, proposals, modules, reports, and workplace emails.
* **Skip** for English manuscripts (use [Humanizer](/skills/humanizer/) or [Academic Humanizer](/skills/academic-humanizer/) instead), legal contracts, patents, statutory regulations, direct quotes, or validated survey instruments.

## Safety & Permissions Note
The skill runs `scripts/metrik.py` locally via Python 3 to compute text metrics. Inspect `scripts/metrik.py` before running in restricted environments to confirm it only analyzes local text files and performs zero outbound network requests.

## Related Skills & Guides
Compare with [Academic Humanizer](/skills/academic-humanizer/) for English scholarly papers, [Humanizer](/skills/humanizer/) for general English prose, and our [Humanize AI Text in Claude Code guide](/how-to/humanize-ai-text-claude/).

## FAQ
**Does Humanizer Indonesia bypass AI detectors?**
No—the author explicitly frames it as a readability and style-refinement tool to make Indonesian prose clear and natural, not an evasion tool for hiding AI disclosure.

**Do I need Python 3 to use Humanizer Indonesia?**
Python 3 is only required if you want the agent to run `scripts/metrik.py` for quantitative metrics; the core `SKILL.md` editing rules work even without executing scripts.

**Can I calibrate the skill to match my own Indonesian writing style?**
Yes. You can attach 1–2 personal writing samples per conversation or generate a reusable voice preset file so your cadence stays consistent across projects.
