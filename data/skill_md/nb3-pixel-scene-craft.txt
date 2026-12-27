---
name: nb3-pixel-scene-craft
description: >-
  End-to-end V6.2 studio production pipeline for creating, reskinning, or upgrading
  2:1 isometric pixel-art game environments (starting with 640x360 mini-scenes and
  scaling cleanly to 960x540 / 1280x720 / multi-zone connected cities @ 32 ortho-px/m)
  with Nano Banana 3 (NB3). Supports 3 clean modes: (A) 3D Greybox (Three.js / Blender /
  SketchUp) with Pre-Paint Structural Audit, Route A No-Tree Greybox + 1:1 2.5D Tree
  Sprites, Neutral Cool-Grey Ground Albedo, 4-Lane Even/Odd Wavefront Domino Reforge,
  and Mandatory Post-Assembly Seam & 3D Completeness Audit; (B) Pure-2D worldview
  reskinning via 3x3 overlapping 5.25x Domino Reforge; and (C) Zero-Re-Feed
  non-destructive 5.25x prop replacement & 1:1 surgical micro-patching.
---

# Nano Banana 3 Pixel Scene Craft (`nb3-pixel-scene-craft` · V6.2)

**Forge studio-grade `2:1` isometric pixel-art game scenes — from quick `640×360` 9-tile prototypes up to seamless multi-zone `2368×720+` walkable cities — with ZERO `2.1×` pixel soup, ZERO shift `(+0, +0)`, ZERO warm chromatic drift, ZERO visible tile seams, and true `1px` dark structural ink parity with `1:1` RPG character sprites.**

Part of the **Pixel Barista** game-craft suite — pairs directly with `nb3-pixel-character-craft` (`1:1` pixel characters) and `pixel-water-and-25d-layers` (stepped pixel water, walkability & `2.5D` depth occlusion).

---

## 0. Mandatory Agent Protocol, Start-Small Ladder & Mode Routing

Before generating any tiles, guide the user cleanly through these four rules:

1. **Start Small First! *(Recommended Onboarding Ladder)***:
   - **Always recommend starting with a small `640×360` (`3×3` = `9` tiles) mini-scene first** (a single shopfront corner, courtyard, or cozy interior) before tackling `960×540` (`24` tiles), `1280×720` (`42` tiles), or multi-zone streets!
   - A `640×360` 9-tile test proves your `C0` style swatch, `1px` outline weight, cool-grey ground albedo, 3D greybox hygiene, and `1:1` character scale in **~3–5 minutes** with minimal cost. Only scale up once the small scene passes the Post-Assembly Audit and looks sharp at `300%` zoom. (Full ladder in [v62-studio-production-gates.md](./references/v62-studio-production-gates.md).)
2. **Choose the Exact Mode (Never Mix Conflicting Pipelines!)**:
   - **Mode A — 3D Greybox → `5.25×` Pixel Scene *(Recommended for New Worlds & Multi-Screen Cities)***: Uses the **V6.2 Pure-Python Toolchain** (`scripts/domino_v52.py`, `scripts/atomic_domino.py`, `scripts/audit_map_completeness.py`, `scripts/water_25d_utils.py`, `scripts/qa_scene_audit.py`, `scripts/threejs_7pass_template.html` — or legacy Node.js `scripts/domino_pixel_pipeline.mjs`).
   - **Mode B — Pure-2D `5.25×` Domino Reforge / Worldview Reskin *(Zero 3D Needed)***: Transforms or rebuilds a `640×360` 2:1 isometric 2D layout into an original worldview via `3×3` chain-locked `256×144` tiles (`scripts/domino_tile_tools.py`).
   - **Mode C — Zero-Re-Feed Lossless Prop Replacement & V5.2 `1:1` Surgical Patching**: Upgrades furniture/props (`alpha ∈ {0, 255}`, `MAE = 0.000000`) or fixes isolated micro-defects (signboards, clipped corner openings, climbing vines) via `200×200 → 1000×1000` `1:1` surgical patches (`shift=(+0,+0)`, `outer_MAE < 2.0`) without ever re-feeding the master.
3. **Strict Workspace Isolation**: **NEVER write project assets into `<SKILL_DIR>`!** Create a clean working folder inside the user's current workspace (e.g., `./pixel_scenes/<scene_id>/`) and only **read** `scripts/` and `references/` from `<SKILL_DIR>`.
4. **Mandatory Pilot Gate & Dual-Channel NB3 Execution**:
   - Always verify **`C0` (`256×144` → `5.25×`)** with the user at `300%` zoom BEFORE batch-generating remaining Domino tiles!
   - **Channel 1 (Automatic — Built-in Image Tool or API)**: Strictly **1 concurrent call** per built-in image tool (or `2–4` non-overlapping wavefront tiles where supported); at most **1 retry after 15s** on HTTP 503; never retry HTTP 429.
     - **Antigravity Zero-API Fast Path**: Antigravity's built-in Nano Banana image generation outputs native `1344×756` (`5.25×`) 16:9 tiles directly without `TOAPIS_API_KEY` or manual web-relay uploads. Because built-in outputs (and Gemini web downloads) are JPEG-encoded, pass `--extract median` on `atomic_domino.py commit` to strip 1px JPEG block-boundary ringing with phase-locked `3×3` core-median sampling.
     - Optional async runner: `scripts/toapis_nb3.py` when `TOAPIS_API_KEY` is configured.
   - **Channel 2 (Zero-API Web Relay / Multi-Worker Parallel Flow)**: Build exact `1344×756` guides via `scripts/atomic_domino.py`, run `1–4` parallel workers via the **Even/Odd Wavefront** (`--max-shift 3`), and run extraction, shift verification, DP `restitch`, and audits automatically.

---

## 1. Non-Negotiable V6.2 Pixel-Craft Guardrails

- **Zero `2.1×` Pixels in Final Output**: `100%` of the final canvas MUST be forged at **`5.25×` (`256×144` logical tile → `1344×756` or `2K`)** with tight flat clusters (`intra_cell_MAD < 1.5`, `pure_black == 0`).
- **Unified `1px` Dark Structural Ink (`#241d22` / `#2a1b24`)**: Every architectural edge, roof course, pillar, counter rim, lamp, vehicle, bench, stall, and pot shares crisp `1px` dark outlines (matching `1:1` RPG characters), while walkable stone paving keeps delicate low-contrast mortar seams with **NO harsh mechanical black borders**.
- **Neutral Cool-Grey Ground Albedo & Anti-Domino Chromatic Drift (`R - B ≤ 18`)**:
  - Paint walkable stone sidewalks, plazas, and bridges in **clean cool-neutral grey architectural limestone** (`RGB ≈ [178, 175, 170]` sunlit, cool-slate cast shadows) — **leave sunset, golden-hour, twilight, and rainy color grading to the real-time game engine!**
  - **NEVER** put `"warm honey"`, `"golden"`, or `"amber"` in multi-tile Domino prompts (prevents tile-by-tile orange drift cliffs). Enforce `max_region_rb ≤ 18.0` and `delta_rb ≤ 15.0` via `scripts/audit_map_completeness.py`.
- **Route A No-Tree 3D Greybox + `1:1` `2.5D` Tree Sprites**:
  - **Do NOT put 3D geometric tree spheres/blobs in your 3D greybox (`canopy_px == 0`)!** Keep ONLY **empty circular stone-rimmed brown soil tree pits** in 3D (and clean low planters on rooftops — zero faceted poly shrubs), enforce empty tree pits in NB3 prompts, and composite crisp **`1:1` hand-pixeled 2.5D Y-sorted tree sprites** (`#19321f` outlines) at exact `(x, z)` trunk anchors with `2×2` Bayer X-Ray occlusion!
- **Exact `30.0°` 2:1 Camera & Overflow-Safe `uint16` Depth16**:
  - Lock orthographic camera to **`Azimuth = 45.0°`, `Elevation = 30.0°`** (`sin 30° = 0.5`, exact `2:1` iso ratio — NOT `35.264°`).
  - Decode `05_depth16.png` via **`D = R * 256 + B`** (supports up to `65,535 px` without clipping multi-story roofs); `G == 128` = `2×2` Bayer X-Ray, `G == 0` = solid occlusion.
- **Mandatory Post-Assembly Full-Map Audit**: Every full build **AND** every partial tile edit MUST finish with `domino_v52.py restitch --margin 12` + `scripts/audit_map_completeness.py` (global seam scan + chromatic drift check + 3D missing-prop/ghost-remnant detector) BEFORE presenting or freezing Read-Only!
- **Zero People / Zero UI / Zero Readable Text** in base environment maps unless explicitly requested.

---

## 2. Mode A — 3D Greybox → `5.25×` Pixel Scene (V6.2 5-Stage SOP)

Best for **new worlds, interiors, and connected multi-screen towns (`640×360` starter → `960×540` / `1280×720` / multi-zone @ `32.0 ortho-px/m`)**. Deep technical specs in [v62-studio-production-gates.md](./references/v62-studio-production-gates.md).

### Stage 0 — Greybox Build & **Mandatory Pre-Paint 3D Structural Audit**
1. Build or export your `2:1` orthographic 3D greybox (`Azim = 45°`, `Elev = 30.0°`, `32.0 ortho-px/m`, empty circular stone tree pits `canopy_px == 0`; Zero-Blender Three.js 7-pass exporter in `scripts/threejs_7pass_template.html`, or Blender checklist in [blender-greybox-handoff.md](./references/blender-greybox-handoff.md) & [anti-shoebox-and-scale.md](./references/anti-shoebox-and-scale.md)).
2. **STOP & Run a Read-Only 3D Structural Audit BEFORE painting any tiles**:
   - Inspect a **6-panel `200%` zoom sheet** + `05_walk_nav.png` + 3D bounding-box intersections to eliminate clipping AC units, colliding signs/lamps, overlapping corner balconies, overhanging neighboring eaves, half-sliced alley windows/doors, faceted rooftop blobs, cut-off edge vehicles/boats, and **vertical retaining walls accidentally marked walkable (`surface_id == 200`)**.
   - On multi-zone 3D worlds, **preserve seeded `rand()` call order** when editing Zone `K+1` and assert **`0 px` diff across all 5 maps of Zone `K`**.

### Stage 1 — Optional Color Blockout (Skip if 3D Render Already Has Grounded Colors)
- If the 3D greybox is raw clay/grey, run **Template 1** in [mode-greybox-prompts.md](./references/mode-greybox-prompts.md) (neutral morning daylight + cool-grey stone ground) and verify `(+0, +0)` alignment before Stage 2.

### Stage 2 — `256×144` (`5.25×`) Master Style Swatch (`C0` Pilot Gate)
1. Initialize the V6.2 Domino workspace (pass `--hard-mask 02_hard_mask.png --erode-margin 12` when available):
   ```bash
   python3 <SKILL_DIR>/scripts/domino_v52.py init \
     --guide ./pixel_scenes/<scene>/01_color.png \
     --out ./pixel_scenes/<scene>/work_domino \
     --double-key \
     --hard-mask ./pixel_scenes/<scene>/02_hard_mask.png \
     --erode-margin 12
   ```
   *(For multi-zone Zone `K+1`, copy Zone `K`'s frozen rightmost `192×720` directly into `working_canvas.png[:, 0:192]` and set `locked_mask.png[:, 0:192] = 255` for `0.000 px` cross-zone continuity!)*
2. Build `C0` (`python3 <SKILL_DIR>/scripts/atomic_domino.py guide --work <work_dir> --tile C0`), generate via **Template 2** in [mode-greybox-prompts.md](./references/mode-greybox-prompts.md), inspect at `300%` with the user (**Pilot Gate!**), and commit with **`--max-shift 3`**:
   ```bash
   python3 <SKILL_DIR>/scripts/atomic_domino.py commit \
     --work ./pixel_scenes/<scene>/work_domino \
     --tile C0 --raw ./pixel_scenes/<scene>/raw/c0.png --max-shift 3
   ```
3. Crop a dedicated **Cool-Grey Road/Plaza Craft Twin (`craft_twin_road_coolgrey_1344x756.png`)** from a verified cool-grey ground tile (`R - B ≤ 12`) to anchor all street/plaza/bridge tiles!

### Stage 3 — Overlapping Domino Reforge (Sequential or 4-Lane Even/Odd Wavefront)
- **Starter `640×360` (`9` tiles)**: Radiate outward from `C0` (`T1 → T8`).
- **Large `1280×720` (`42` tiles, `6×7` grid)**: Run **4-Lane Even/Odd Wavefront** via `scripts/atomic_domino.py` (zero overlap, `3–4×` speedup):
  - **Wave 1 (4 parallel workers, `48px` vertical gaps)**: Even rows `R0 (y=0)`, `R2 (y=192)`, `R4 (y=384)`, `R6 (y=576)` left-to-right (`24` tiles).
  - **Wave 2 (3 parallel workers, top + bottom already locked)**: Odd rows `R1 (y=96)`, `R3 (y=288)`, `R5 (y=480)` left-to-right (`18` tiles).
- Use **Template 3** (`Image 1` = Domino Guide, `Image 2` = Architecture Master Swatch OR Cool-Grey Road Twin, optional `Image 3` = Vehicle/Prop Craft Sheet). Always commit via `--max-shift 3` and verify `shift=(+0,+0)`, `pure_black=0`, `MAD < 1.5`, `overlap_MAE < 12`, and sunlit ground `R - B ≤ 18`.

### Stage 4 — DP Restitch, **Mandatory Post-Assembly Full-Map Audit** & Seam-Bridge
1. Run V5.1/V5.2 Dynamic-Programming minimum-energy restitch:
   ```bash
   python3 <SKILL_DIR>/scripts/domino_v52.py restitch \
     --work ./pixel_scenes/<scene>/work_domino \
     --out ./pixel_scenes/<scene>/Master_DP.png --margin 12
   ```
2. **MANDATORY — Run the Full-Map Seam, Chromatic-Drift & 3D Completeness Audit**:
   ```bash
   python3 <SKILL_DIR>/scripts/audit_map_completeness.py \
     --master ./pixel_scenes/<scene>/Master_DP.png \
     --maps-dir ./pixel_scenes/<scene>/maps \
     --out-dir ./pixel_scenes/<scene>/audit_report \
     --max-rb 18.0 --max-delta-rb 15.0
   ```
   - Fix **every** flagged horizontal seam, missing new prop, or ghost remnant using `domino_v52.py bridge-guide` → **Template 8** → `domino_v52.py bridge-apply` (remember: `bridge_meta.json`'s `patch_roi` uses **tile-local** `[gx0, gy0, gx1, gy1]`)!
   - Fix **every** isolated visual micro-defect (weird signboard, clipped wall opening, floating ledge pots → climbing vines) using **Template 7 (`200×200 → 1000×1000` `1:1` surgical patch)** verified at `shift=(+0,+0)` and `outer_MAE < 2.0`.
   - Re-run `audit_map_completeness.py` until **`overall_pass: true`**!

### Stage 5 — Freeze Read-Only Master, Composite `1:1` `2.5D` Trees & Character Parity Gate
1. Lock the final master Read-Only with SHA-256 manifest:
   ```bash
   python3 <SKILL_DIR>/scripts/domino_v52.py lock-master \
     --master ./pixel_scenes/<scene>/Master-Final.png \
     --out-json ./pixel_scenes/<scene>/Master-Final.lock.json --chmod-readonly
   ```
2. Build `WaterUnderbed` (`scripts/water_25d_utils.py`, verifying `dry_diff == 0`), composite your **`1:1` hand-pixeled 2.5D tree sprites** into the empty circular stone pits for showcase verification, and composite a real `1:1` RPG character sprite (`nb3-pixel-character-craft`) at `2×–3.2×` zoom to confirm outline, lighting, and door/counter scale parity!

---

## 3. Mode B — Pure-2D `5.25×` Domino Reforge / Worldview Reskin (No 3D)

Best for **transforming or rebuilding a `640×360` 2D isometric layout into a 100% original worldview** without building a 3D model.

1. **Phase 1 — Worldview De-Anchoring & Step 1 Shell (`640×360`)**:
   - Explicitly purge all source-culture architectural tropes, characters, weather overlays, and UI using **Templates 1–2** in [mode-pure2d-prompts.md](./references/mode-pure2d-prompts.md).
   - For **interiors**, generate an **empty architectural shell** keeping native sunlit/shaded floors intact (0 furniture — never run destructive floor-wiping scripts), then birth furniture directly at `5.25×`.
   - Downsample Step 1 via `-filter Mitchell -resize 640x360!` and inspect with a `64×36` coordinate grid via `<SKILL_DIR>/scripts/domino_tile_tools.py`.
2. **Phase 2 — `3×3` Chain-Locked `5.25×` Domino Reforge (Right → Center → Left)**:
   - Right (`x=384`): `T1 (384,0)` → `T2 (384,108)` → `T3 (384,216)`
   - Center (`x=184`, `56px` overlap): `T4 (184,144)` → `T5 (184,0)` → `T6 (184,216)` *(L-anchor)*
   - Left (`x=0`, `72px` overlap): `T7 (0,0)` → `T8 (0,108)` *(L-anchor)* → `T9 (0,216)` *(L-anchor)*
   - Build Hybrid Domino Guides with `domino_tile_tools.py`, generate with **Template 3** in [mode-pure2d-prompts.md](./references/mode-pure2d-prompts.md), extract via `-filter Box -resize 256x144!`, and verify `(+0, +0)` via `domino_tile_tools.py verify-composite`.
3. **Phase 3 — Mandatory Full-Map Seam Audit & Ground Harmonization**:
   - Run `domino_tile_tools.py seam-audit` across `(140,88)`, `(335,88)`, `(136,196)`, `(340,196)` at `300%` AND run `scripts/audit_map_completeness.py --master <final.png> --out-dir <audit_dir>` to verify `pure_black == 0` and zero global horizontal seam cliffs!

---

## 4. Mode C — Zero-Re-Feed `5.25×` Non-Destructive Prop Replacement & `1:1` Surgical Patches

Best for **upgrading/swapping furniture or polishing isolated details on a frozen Read-Only master** with **0 bytes modified on the base master** (or exact `shift=(+0,+0)` surgical splicing).

Full playbook in [lossless-525x-reforge-and-extract.md](./references/lossless-525x-reforge-and-extract.md):
1. **Read-Only Master**: Freeze the base map (`SHA-256` asserted unchanged) — never repeatedly re-feed the full map.
2. **Prop Replacement (Binary-Alpha Lossless Layers)**: Paint `32.0 ortho-px/m` replacements in pure `5.25× Point` in-context guides, run V2 3-Pass Semantic Extract (`scripts/asset_extractor_v2.py`), and export tight RGBA PNGs (`alpha ∈ {0, 255}`, `MAE = 0.000000`) indexed in `manifest.json`.
3. **Micro-Detail Surgical Patching**: For isolated wall/sign/foliage refinements (e.g., swapping a sign, removing clipped alley openings, turning ledge pots into climbing vines), use **Template 7 (`200×200 → 1000×1000` `1:1`)**, verify `shift == (+0, +0)` and `outer_MAE < 2.0`, splice strictly inside the interior ROI, and re-run `audit_map_completeness.py`!

---

## 5. Next Step in the Pixel Barista Pipeline

Once your static `640×360` starter scene or multi-zone connected city passes `audit_map_completeness.py`, hand it to **`pixel-water-and-25d-layers`** to add stepped `7/9 FPS` pixel water shaders, `walk` + `elevation` SDF navigation, real-time dynamic morning/sunset/night lighting on top of your cool-grey albedo, and `2.5D` Y-sorted trees & Bayer X-Ray depth occlusion for Godot 4 and Web Canvas2D!
