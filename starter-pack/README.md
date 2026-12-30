# SkillNest Starter Pack for Claude Code

Free, from [SkillNest.dev](https://skillnest.dev/starter-pack/). Skills are folders of instructions and scripts that teach
Claude Code a task; anyone can publish one, and they run with your permissions. This pack gives you CLAUDE.md templates,
24 skills rated low risk by SkillNest's automated weekly scan, and a ten-minute check for any other skill.

What's inside:

| File | What it is |
|---|---|
| [`claude-md/`](claude-md/) | Six `CLAUDE.md` templates: any project, web app, backend API, mobile app, data/ML, CLI or library |
| [`SKILLS.md`](SKILLS.md) | 24 popular skills, sorted by job, rated low risk by the SkillNest scan, each with its install command and scan notes |
| [`CHECKLIST.md`](CHECKLIST.md) | A ten-minute check to run before you install any skill |

**Read this first:** the scan is an automated pattern check, not a security audit or a guarantee. A skill rated low
risk can still have bugs or change after it was scanned, and installing one is your decision. This pack is provided
"as is", without warranty of any kind (see [LICENSE](LICENSE)).

## Use it

1. **CLAUDE.md** is a file in your project's root folder that Claude Code reads at the start of every session: your
   commands, layout and rules. Start Claude Code in your project (`claude`) and type `/init`: Claude scans the repo and
   writes a first `CLAUDE.md`. Then open the template in `claude-md/` that matches your project, copy in the sections
   `/init` didn't write, and replace every `<placeholder>`. Keep it short: Anthropic suggests under 200 lines, with
   instructions you can check ("run `pnpm test` before committing", not "test your changes").
2. **Skills** add know-how for one kind of task. Pick two or three skills from `SKILLS.md` for the work you do most. Fewer is better: every installed skill
   adds its description to each session.
3. **Any other skill:** run the [checklist](CHECKLIST.md) before you install it.

## Stay current

Skills change after they're listed. Each entry links to its SkillNest page, where the scan result is updated weekly
and every change is logged. This pack is updated when the list changes: the newest version is always at
https://skillnest.dev/starter-pack/ (source: https://github.com/skillnest-dev/awesome-safe-claude-skills/tree/main/starter-pack)

## License

Everything in this folder (templates, checklist, skill list) is MIT licensed (see [LICENSE](LICENSE)): copy, change and
share it, including in commercial projects. The skills listed in SKILLS.md are not included: each one stays on its
author's GitHub, belongs to its author and is under its own license (most are MIT or Apache 2.0; check the repo before
you reuse its files). The descriptions and scan notes are SkillNest's summaries, not the authors' words or endorsements.

If this saved you time, share https://skillnest.dev/starter-pack/ with someone starting out.

Found a problem or a skill that should be here? [Open an issue](https://github.com/skillnest-dev/awesome-safe-claude-skills/issues).

SkillNest is an independent project, not affiliated with or endorsed by Anthropic. Claude and Claude Code are
trademarks of Anthropic, PBC; they are used here only to say what this pack is for.
