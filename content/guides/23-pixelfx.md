---
url: https://skillnest.dev/skills/pixelfx/
title: "PixelFX Skill: 244 Code-Driven Pixel Art Effects"
description: "Generate, customize, and export 244 procedural pixel art VFX (fire, lightning, explosions, spells) in Claude Code with PixelFX (patch-gg/pixelfx)."
h1: "PixelFX — 244 Code-Driven Pixel Art VFX & Claude Code Skill"
repo: "patch-gg/pixelfx"
---

# PixelFX — 244 Code-Driven Pixel Art VFX & Claude Code Skill

## What PixelFX Does
PixelFX (`patch-gg/pixelfx`, MIT license) combines a library of **244 code-driven pixel art visual effects** with a dedicated Claude Code skill that teaches your agent how to search, tweak, invent, and export game VFX without touching a manual pixel editor. Every effect—from fireballs and chain lightning to coin sparkles, hit flashes, and CRT screen wipes—is a compact piece of code rather than a locked raster sprite, so Claude Code can adjust frame timing, wind-up anticipation, color palettes, and knockback feel in seconds.

Because effects are procedural, indie developers can iterate on combat feel (*"make this hit effect punchier"*) and batch-export entire categories directly as sprite sheets for Godot, Unity, or HTML5 Canvas games.

## 20 Effect Categories Included (244+ Effects)
* **Combat & Elements:** Moves (fireball throw, dash strike), Fire, Explosions, Water, Ice (frost nova, blizzard vortex), Lightning (chain lightning, plasma ball), Melee slashes, Impacts, and Projectiles.
* **RPG & Fantasy:** Arcane beams, Holy shields and heals, Shadow eclipses, Status indicators (burning, poisoned, frozen), and Nature spells.
* **Polish & Game Juice:** Weather (aurora, cherry blossoms, fireflies), Pickups (chest open, coin spin), Spawn/Death dissolves, UI popups (combo counters, crit numbers), Sci-Fi glitches, and Screen Transitions (iris, CRT off, diamond wipe).

## Install Command
Install directly as a Claude Code plugin:

```bash
/plugin marketplace add patch-gg/pixelfx
/plugin install pixelfx@pixelfx
```
*Alternative (portable `SKILL.md` install):* Copy `skills/pixelfx` into `~/.claude/skills/` for Claude Code, Cursor, Codex, or Windsurf.

## Example Prompts
* *"Add a frost nova effect to my mage's ultimate with a 4-frame wind-up."*
* *"Make five variations of a coin pickup sparkle and show me the best two."*
* *"Export the fire and explosions categories as sprite sheets formatted for Godot."*
* *"This hit flash feels floaty—tighten the timing and add stronger impact frames."*

## When to Use vs. When to Skip
* **Use PixelFX** for 2D pixel-art RPGs, roguelikes, platformers, arcade shooters, and game-jam prototypes where crisp, readable combat feedback matters.
* **Skip** for high-resolution painterly art or 3D particle systems (Unity VFX Graph / Unreal Niagara).

## Safety & Permissions Note
PixelFX executes local Node/JavaScript build and export tools to preview effects and render sprite sheets. Inspect `package.json` and `tools/` before running inside a shared repository, and check `NOTICE.md` alongside the MIT license when bundling assets into commercial game builds.

## Related Skills & Guides
Explore [Best Game Dev Skills](/best/game-dev/), [Line-Art Animation](/skills/line-art-animation/) for vector SVG motion, and [Open-Source Skills for Codex & Claude Code](/tag/codex/).

## FAQ
**Can I use PixelFX effects in commercial indie games?**
Yes. PixelFX is open-source under the MIT license (review `NOTICE.md` in the repository for attribution details).

**Does PixelFX export sprite sheets for Godot and other engines?**
Yes. The bundled skill explicitly teaches Claude Code how to customize effects and batch-export categories into engine-ready sprite sheets.

**Do I need Aseprite or Photoshop to customize PixelFX animations?**
No. Because every effect is authored in code, you can modify colors, frame counts, physics, and hit-stop timing purely through Claude Code prompts.
