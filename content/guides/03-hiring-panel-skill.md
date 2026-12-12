---
url: https://skillnest.dev/skills/hiring-panel-skill/
title: "Hiring Panel Skill: Claude Code Resume Review & Rewrite"
description: "Run a 7-agent Claude Code hiring panel to critique and rebuild your resume. Free MIT skill (387 GitHub stars) with safety scan and 1-line install."
h1: "Hiring Panel Skill — Claude Code Resume Review & Rewrite"
repo: "alexyc9381/hiring-panel-skill"
---

# Hiring Panel Skill — Claude Code Resume Review & Rewrite

## What Hiring Panel Skill Does
Hiring Panel Skill (`alexyc9381`, MIT license, 387 GitHub stars) turns Claude Code into an adversarial seven-person hiring committee that tries to reject your resume before rebuilding it from the ground up. Standard AI resume prompts tend to be overly polite—polishing surface phrasing while leaving fatal gaps untouched. This skill flips the workflow: seven specialized reviewer personas hunt for every reason to pass on your application, log each flaw explicitly, and then rewrite the document so every weakness is resolved.

Because the entire workflow runs inside Claude Code against local Markdown or text files, you can version-control tailored resumes per job application, inspect exact line diffs, and keep your career history private on your own machine.

## How the 7-Reviewer Workflow Works
* **Adversarial critique pass:** Evaluates your resume across distinct lenses—recruiter 10-second scan, hiring manager scope check, ATS keyword coverage, technical credibility, impact quantification, career progression, and formatting clarity.
* **Explicit rejection log:** Produces a concrete list of deal-breakers (such as unquantified claims, buzzword stuffing, missing domain keywords, or buried flagship projects) before making a single edit.
* **Targeted rebuild pass:** Rewrites weak responsibility bullets into measurable, outcome-first statements aligned directly with your target job description.

## Install Command
```bash
/plugin marketplace add alexyc9381/hiring-panel-skill
/plugin install hiring-panel-skill@hiring-panel-skill
```
Manual option: copy the repository's `skills/hiring-panel` folder into `~/.claude/skills/` (or `./.claude/skills/` inside one job-search folder), then start a new Claude Code session.

## Example Prompt & Practical Workflow
Place your current resume (`resume.md`) and the target posting (`jd.txt`) in the same folder, then run:

> "Run the hiring panel skill on `resume.md` against `jd.txt`. List every rejection reason from all seven reviewers first. Ask me for any missing metrics instead of guessing, then output a clean rewritten `resume-v2.md`."

Adding the rule *"ask me for missing metrics instead of guessing"* prevents fabricated numbers while still forcing every bullet to highlight concrete impact.

## Generic Prompt vs. Hiring Panel Skill
| Aspect | Standard "Improve My Resume" Prompt | Hiring Panel Skill |
| :--- | :--- | :--- |
| **Feedback tone** | Polite, surface-level grammar tweaks | Adversarial rejection audit across 7 personas |
| **ATS alignment** | Often misses role-specific terminology | Cross-checks directly against target JD |
| **Output structure** | Unstructured prose suggestions | Structured rejection log + full diffable rewrite |

## Safety & Privacy Note
Resumes contain personally identifiable information (email, phone number, address, and employment history). Keep your files local inside a private directory, avoid committing personal folders to public GitHub repos, and verify that no external upload scripts are active before running.

## Related Skills & Guides
After rewriting your Markdown resume, export a clean printable version using [Anthropic Official Skills](/skills/anthropics-skills/), our [Claude Code Word DOCX guide](/how-to/claude-code-word-docx/), or [Claude Code PDF guide](/how-to/claude-code-pdf/), and check [Humanize AI Text in Claude Code](/how-to/humanize-ai-text-claude/).

## FAQ
**Does Hiring Panel Skill fabricate experience or fake metrics on my resume?**
No. The skill is designed to expose weak phrasing and missing evidence. Pair it with an explicit instruction to flag missing numbers so you supply real figures from your own work.

**Which resume file formats work best with this skill?**
Plain Markdown (`.md`) or plain text files produce the cleanest diffs and preserve section hierarchy without layout corruption. Convert to PDF or DOCX only after finalizing the text.

**Is Hiring Panel Skill free to use?**
Yes. It is open-source under the MIT license and requires no paid subscription beyond your existing Claude Code setup.
