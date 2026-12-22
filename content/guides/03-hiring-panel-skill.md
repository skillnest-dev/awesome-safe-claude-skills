---
url: https://skillnest.dev/skills/hiring-panel-skill/
title: "Hiring Panel Skill (alexyc9381/hiring-panel-skill): Install Guide"
description: "Run a 7-agent Claude Code hiring panel to critique and rebuild your resume. Free MIT skill (387 GitHub stars) with safety scan and 1-line install."
h1: "Hiring Panel Skill — Claude Code Resume Review & Rewrite"
repo: "alexyc9381/hiring-panel-skill"
---

# Hiring Panel Skill — Claude Code Resume Review & Rewrite

## What Hiring Panel Skill Does
Hiring Panel Skill (`alexyc9381`, MIT license, 387 GitHub stars) turns Claude Code into an adversarial seven-person hiring committee that tries to reject your resume before rebuilding it from the ground up. Standard AI resume prompts tend to be overly polite—polishing surface phrasing while leaving fatal gaps untouched. This skill flips the workflow: seven reviewers try to reject your resume, their findings are merged into one list of mistakes (worst first), and then the resume is rebuilt with every mistake fixed, using the same facts and inventing nothing.

It runs inside Claude Code on a resume file on your machine (the README's example is a PDF in `~/Documents`) and writes its output to a `.hiring-panel/` folder, so your career history stays local.

## How the 7-reviewer workflow works
* **Seven readers, each with one job:** an automated screen that checks which of the job's key terms are missing, a recruiter who reads only the top third in about 30 seconds, a hiring manager, and readers playing a CEO, another applicant and a future teammate.
* **One list of mistakes:** the panel merges everything it found into a single list, worst first.
* **A rebuilt resume:** it then rewrites the resume with every mistake fixed. Facts stay the same and nothing is invented. Paste the job posting for the sharpest read.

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
| **Output structure** | Unstructured prose suggestions | One merged list of mistakes, worst first, plus a rebuilt resume |

## Safety & Privacy Note
Resumes contain personally identifiable information (email, phone number, address, and employment history). Keep your files local inside a private directory, avoid committing personal folders to public GitHub repos, and verify that no external upload scripts are active before running.

## Related Skills & Guides
After the rebuild, export a clean printable version using [Anthropic Official Skills](/skills/anthropics-skills/), our [Claude Code Word DOCX guide](/how-to/claude-code-word-docx/), or [Claude Code PDF guide](/how-to/claude-code-pdf/), and check [Humanize AI Text in Claude Code](/how-to/humanize-ai-text-claude/).

## FAQ
**Does Hiring Panel Skill fabricate experience or fake metrics on my resume?**
No. The README says the rebuilt resume keeps the same facts and invents nothing. If a bullet needs a number you do not have, add the real figure yourself.

**Which resume file can I give it?**
The README's example points it at a PDF (`~/Documents/resume.pdf`). Output is written to a `.hiring-panel/` folder in your project.

**Is Hiring Panel Skill free to use?**
Yes. It is open-source under the MIT license and requires no paid subscription beyond your existing Claude Code setup.
