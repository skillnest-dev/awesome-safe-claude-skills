---
url: https://skillnest.dev/how-to/remove-claude-code-skill/
title: "How to Remove, Disable or Hide a Claude Code Skill"
description: "Delete a personal or project skill, uninstall a plugin skill, or keep a skill but stop Claude using it automatically with disable-model-invocation or skillOverrides."
h1: "How to remove, disable or hide a Claude Code skill"
---

# Remove or disable a Claude Code skill

## First, find where the skill lives
Run `/skills` in Claude Code to see what is loaded. Skills come from four places:
| Kind | Location | Shows as |
| :--- | :--- | :--- |
| Personal | `~/.claude/skills/<skill-name>/SKILL.md` | `/skill-name` in every project |
| Project | `.claude/skills/<skill-name>/SKILL.md` | `/skill-name` in that repo |
| Nested | `<subdir>/.claude/skills/<skill-name>/SKILL.md` | Only when working in that folder |
| Plugin | inside an installed plugin | `/plugin-name:skill-name` |

## Remove a personal or project skill
Delete its folder:
```bash
rm -rf ~/.claude/skills/<skill-name>      # personal
rm -rf .claude/skills/<skill-name>        # project
```
Claude Code watches these folders and drops the skill from `/skills` in the current session.

## Remove a plugin skill
Skills that came with a plugin are removed with the plugin. Open `/plugin`, find the plugin, and disable or uninstall it.

## Keep it, but stop Claude using it on its own
Add this to the skill's frontmatter:
```yaml
---
name: my-skill
description: What this skill does
disable-model-invocation: true
---
```
Claude will no longer pick the skill by itself, and its description no longer takes up context. You can still run it with `/my-skill`. The opposite setting, `user-invocable: false`, hides a skill from the `/` menu so only Claude can call it.

## Too many skills? Turn them down instead of deleting
Every listed skill adds its description to context on every turn. The `skillOverrides` setting lets you set each skill to `"on"`, `"name-only"`, `"user-invocable-only"` or `"off"`, so you can keep rarely used skills installed without paying for them in every message.

## A skill you deleted still appears
Run `/reload-skills`. If it is still listed, it is probably installed in a second place (for example both personal and through a plugin); check `/skills` for the source.

## Related
[Claude Code skill not loading](/blog/claude-code-skill-not-loading/) · [Skill not triggering](/blog/claude-code-skill-not-triggering/) · [How to install Claude skills](/blog/how-to-install-claude-skills/)
