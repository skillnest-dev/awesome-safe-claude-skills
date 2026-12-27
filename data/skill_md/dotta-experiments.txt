---
name: dotta-experiments
description: Builds, changes and checks single 3D objects in hi-bit style, real 3D drawn as crisp, detailed pixel art, for the browser (WebGPU + Three.js + TSL), above all weapons and machines - swords, axes, bows, staffs, guns, jets - that float before a dark wall, are turned by hand and reward a close look, with accelerating shimmer, soft light shafts, particles, attachments, sounds, a second look in low poly blocks, and an optional desktop exe. Comes with three finished ones to start from - a katana, a pistol that can be taken apart, and an F-35 in flight with wingmen, missiles and pilots on the radio. Use it whenever the user wants a pixel art weapon, vehicle or object in 3D ("make me an ice sword", "a pixel art axe", "a revolver like that pistol", "a helicopter like the jet"), wants to change one of these, says one of them looks blurry, low FPS or jumpy, wants an exe of one, or works in a folder with src/flat, even when the skill is not named.
---

# Dotta Experiments

One object, built as a real 3D model from many true parts, drawn as clean pixel art. Three finished ones come along:

| Id | What it is | Start from it for |
|---|---|---|
| `katana` | sword with a cherry branch, chain and petals; looks: pixel, blocks, cel | blades, shafts, anything held still and looked at |
| `pistol` | slide, magazine, sight, laser, lamp, silencer, colour themes, shots, comes apart into 80 pieces; looks: pixel, blocks | anything with moving parts and attachments |
| `f35` | jet in flight over a coast by night, wingmen, enemies, missiles, flares, cameras, pilots who talk; look: pixel | anything that flies or drives through a scene |

`<skill>` below is the folder this file is in. Its scripts find the project from the current folder or from `--project=<folder>`. Never write into the skill folder: everything that belongs to the user lives in their project.

## First

1. No project yet? `node <skill>/scripts/new-project.mjs <folder> "<Name>"`, then `npm install` and `npm run dev` in that folder. It gets all three objects; `--with=katana` takes only some.
2. Read `notes/taste.md` in the project: what this user likes and has turned down. It decides more than anything below.
3. Start the dev server if it is not running (`npm run dev`, the port is in `package.json`).
4. Look before changing anything: `node tools/flat.mjs katana 4` writes `shots/katana-4.png`.
5. Read [references/engine.md](references/engine.md), and for the pistol or the jet also [references/pistol.md](references/pistol.md) or [references/jet.md](references/jet.md).

Needs Node 20.19 or newer, and Chrome or Edge with WebGPU for the picture tools. The desktop app is for Windows and needs Rust. Making the sounds anew needs Python with numpy, scipy and soundfile; the finished ones are included.

## Where things are

`src/flat/<id>/`:

| Change | File |
|---|---|
| Name, place in the menu, page colour, icon crop | `meta.js` |
| Shape and parts | `model.js` |
| Colours, metal, lines on the surface, how light runs over it | `look.js`; colour themes of the pistol in `themes.js` |
| Outlines, wall, light shafts, shadow, how it is put on the screen | `post.js` |
| Floating, turning, zoom, moving parts, views, when the lights run | `index.js` |
| The look in blocks, the cel look | `blocks.js`, `cel.js` (katana) |
| Loose petals | `petals.js` (katana) |
| Attachments, fire, sounds | `kit.js`, `glow.js`, `sound.js` (pistol) |
| Weapons, manoeuvres, scenes and what the pilots say, clouds, land | `arsenal.js` and `arms.js`, `flight.js`, `story.js`, `clouds.js`, `sky.js` (jet) |

Shared: `src/flat/switch.js` (switch between looks, view buttons, colour dots, attachment bar), `src/flat/scenes.js` (menu), `src/flat/stage.js` (wall), `src/flat/forge.js` (helpers and colours), `src/style.css`. A new folder with `meta.js` and `index.js` shows up in the menu by itself.

## The jobs

**A new object.** Follow [references/new-weapon.md](references/new-weapon.md). It starts with `node <skill>/scripts/new-weapon.mjs <id> "<Name>" [--from=katana|pistol|f35]`, which makes a working copy.

**A movement.** Take curves and numbers from [references/motion.md](references/motion.md) before inventing any.

**A change.** Find the file above, change it, look at it from the side, from behind, from close by and from far away in one go:
`node tools/flat.mjs <id> 4 --pose=0,0,0.1,1,0,0,5,front:0.2,0,3.3,1,0,0,5,back:0,0,0.1,2.6,-2.6,-1.4,5,near:0,0,0.1,0.7,0,0,5,far`
The seventh number is the clock of the lights: 5 is quiet, 0 to 2.5 is the big shimmer, 6 to 10 the small ones. `--style=1` shows the block look, `--style=2` the cel look. The jet has its own tool: `node tools/f35.mjs views`, `play <scene> <seconds,...> [trio]`.

**Something moves badly or looks soft.** `node <skill>/scripts/motion.mjs <id>` (katana, pistol and copies of them) measures the live frame rate, how evenly it floats and how sharp the pixels stay while it is dragged. "Low FPS" is seldom the frame rate: read the section on motion in engine.md first.

**A desktop app (Windows).** `npm run app -- <id>` draws the icon, builds, and puts `<Name>.exe` on the desktop; `--to=<folder>` puts it elsewhere. While the dev server runs, every saved change is also built into `dist`, and an open exe reloads by itself.

## Ending a round

1. `node <skill>/scripts/finish.mjs "<what changed>"`. It renews stale menu pictures, opens every object, and adds a line to `notes/changelog.md`. It stops when one has errors.
2. If the user liked, disliked or corrected something, write it into the project's `notes/taste.md`.
