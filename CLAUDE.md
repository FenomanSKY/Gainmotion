<!-- [Modified by Gemini - 2026-12-08] Root Claude Code Instructions for Gainmotion (Motion Text #01–#04, #06, #09, #10, #11 | Preset Edit #05, #07, #12 | Product Launch #08) -->
# CLAUDE.md — Gainmotion Repository Guide

This file is automatically loaded by **Claude Code** when working inside the `Gainmotion` repository.

## Repository Purpose

**Gainmotion** is a categorized, numbered collection of **code-driven motion-graphics skills**, **portable rendering engines**, **camera physics playbooks**, and **verified visual showcases** designed for Claude Code and other AI coding agents — split into three clear categories:
1. **`Motion Text` (`motion-text`)** — Text- and lyric-driven kinetic video engines (`#01–#04`, `#06`, `#09`, `#10`, `#11`).
2. **`Preset Edit` (`preset-edit`)** — Portrait, footage, scrapbook voyage, and social-UI edit preset engines (`#05`, `#07`, `#12`).
3. **`Product Launch` (`product-launch`)** — Commercial SaaS, app, and startup launch film engines (`#08+`).

- **Language Policy:** Everything in this repository — code, comments, documentation, manifests, and QA reports — must be written in **English**.
- **License Policy:** This repository is governed by the **Gainmotion Source-Available Non-Resale License v1.0** (`LICENSE` — free to use for creating videos; strictly no resale, no paid bundling, and no paid SaaS hosting). Never copy GPL/AGPL source code into it. Keep all engine code portable with zero personal paths, credentials, or API keys.

## Skill Discovery & Categorized Catalog

All first-class skills live under `skills/<skill-slug>/` following the [Agent Skills open standard](https://agentskills.io) (`directory name == SKILL.md frontmatter name`, with `metadata.category` set to `router`, `motion-text`, `preset-edit`, or `product-launch`):

### Interactive Launcher (`router`)

| # | Skill Slug | Slash Command | Path | Summary |
| :-: | :--- | :--- | :--- | :--- |
| **`00`** | `gainmotion` | `/gainmotion` *(or `/gainmotion:gainmotion`)* | `skills/gainmotion/SKILL.md` | Interactive 3-step studio launcher: (1) pick category & skill (`#01`–`#12`), (2) choose audio/narrative source (keep bundled default song for `#12`, song source for Motion Text/Preset Edit, or product story + voiceover for Product Launch), (3) adapt visuals/brand/assets before routing to the target engine |

### Category 1 — Motion Text (`motion-text`)

| # | Skill Slug | Slash Command (Plugin) | Path | Summary |
| :-: | :--- | :--- | :--- | :--- |
| **`01`** | `motion-text` | `/gainmotion:motion-text` | `skills/motion-text/SKILL.md` | 60 fps 3D VSCode-style kinetic lyric video engine (Python + OpenCV + NumPy Float32 + Pillow + FFmpeg) |
| **`02`** | `vscode-oled-lyric` | `/gainmotion:vscode-oled-lyric` | `skills/vscode-oled-lyric/SKILL.md` | 60/120 fps authentic 3D macro-OLED VS Code lyric engine with RGB sub-pixels, mirror reflection, IntelliSense & Integrated Terminal outro |
| **`03`** | `poetic-spotlight-lyric` | `/gainmotion:poetic-spotlight-lyric` | `skills/poetic-spotlight-lyric/SKILL.md` | 60 fps one-take literary serif poetic spotlight lyric engine (zero coding UI, moving golden spotlight, filigree + ember, 21 dynamic lyric-reactive A24 atmospheric worlds) |
| **`04`** | `os-world-lyric` | `/gainmotion:os-world-lyric` | `skills/os-world-lyric/SKILL.md` | 60 fps GPU-accelerated OpenGL 3.3 multi-app 3D OS world lyric engine (10 interactive macOS/iOS surfaces, 6× full-shutter motion blur, screen-space icon match-cut, dual live sliders, kintsugi poster & 11:11 Lock Screen) |
| **`06`** | `kinetic-3d-sculpture` | `/gainmotion:kinetic-3d-sculpture` | `skills/kinetic-3d-sculpture/SKILL.md` | 60 fps GPU-accelerated OpenGL 3.3 zero-pause one-take 3D kinetic typography sculpture engine (SDF + extruded 3D contour walls, 18 overlapping C² camera moves, floor-tilt, 180° backside orbit, Z-fly-through climax, Cobalt-Blue optical flares & 6× shutter blur) |
| **`09`** | `editorial-loop-lyric` | `/gainmotion:editorial-loop-lyric` | `skills/editorial-loop-lyric/SKILL.md` | 60 fps GPU-accelerated OpenGL 3.3 Float16 HDR auto-theme 7-act theatrical editorial loop engine (automatic lyric-driven selection across 6 100% code-drawn worlds, zero AI images, `-106°` dark-to-light card flip, 6 procedural corridors, 3 portals/6 emblems, `-10°` GPU shutter, organic film burn, 3D Z-woven calligraphy ribbons + snap zoom-out, 38 DoF 3D props & seamless Act 1↔Act 7 loop) |
| **`10`** | `desktop-atlas-lyric` | `/gainmotion:desktop-atlas-lyric` | `skills/desktop-atlas-lyric/SKILL.md` | 60 fps GPU-accelerated OpenGL 3.3 (`4× MSAA`, `4×–6×` Float16 shutter) 12-world desktop OS, vector cartographic atlas & living broadsheet lyric engine (PCHIP splines, exact screen-space SDF mask transitions, 24 pure PIL vector UI icons, procedural rivers/parks/highways, theme-reactive monument medallions, unclipped Social Feed, Spotify Lyrics & 6 chiaroscuro beat photos on rustic oak desk) |
| **`11`** | `noir-halation-lyric` | `/gainmotion:noir-halation-lyric` | `skills/noir-halation-lyric/SKILL.md` | 60 fps GPU-accelerated OpenGL 3.3 (`4× MSAA`, `4×–12×` Float16 shutter) **v2 Hybrid 2D-on-Footage / Sculptural 3D-in-Void** 35mm darkroom noir halation lyric engine (24-slice brushed gunmetal-silver 3D monoliths `P/D/S/R` + hollow `"O"` portal fly-throughs + continuous `C¹` PCHIP orbits + glow-in-the-dark cyan-mint & champagne-rose halation in void; strictly flat orthographic `G == 0.0` negative-space 2D prints on sparing real cinema footage & photography; cross-segment 35mm film burns, 17 segment types + 15 offline fallback plates, direct GPU BT.709 YUV420P packing) |

### Category 2 — Preset Edit (`preset-edit`)

| # | Skill Slug | Slash Command (Plugin) | Path | Summary |
| :-: | :--- | :--- | :--- | :--- |
| **`05`** | `social-ui-edit` | `/gainmotion:social-ui-edit` | `skills/social-ui-edit/SKILL.md` | 60 fps GPU-accelerated OpenGL 3.3 social-UI & portrait preset edit engine (11 phone/editorial templates, 38 frame-sampled transition curves, 2-stage cinema letterbox, GL-scissored 1-tile Library column reels, GLSL page-peel/iris/warmGrade, native JPG/MP4/WebM slots & 4× shutter blur) |
| **`07`** | `cobalt-paper-pop` | `/gainmotion:cobalt-paper-pop` | `skills/cobalt-paper-pop/SKILL.md` | 60 fps GPU-accelerated OpenGL 3.3 Cobalt Paper-Pop & Y2K Polaroid preset edit engine (5 seamless acts: circular iris 3D Spotify card, kinetic cobalt band + helix + script pill, persistent 3D floating Polaroid gallery + zoom-out showcase, S-curve spline + 3-layer flicker headline, giant dual-line pan + halo-free GPU blue-bar white inversion, fluid PCHIP splines, 4× MSAA & 6× tent shutter) |
| **`12`** | `scrapbook-voyage-edit` | `/gainmotion:scrapbook-voyage-edit` | `skills/scrapbook-voyage-edit/SKILL.md` | 60 fps 16:9 GPU-accelerated OpenGL 3.3 (`4× MSAA`, adaptive `3×–7×` Float16 shutter) 3D punk-zine scrapbook voyage one-take preset edit engine with **pre-bundled choreographed default soundtrack** (*Somebody To You*, `44.50 s` lossless FLAC + 60 fps RMS): 5 contrasting tactile collage worlds (Desk live-ink letter → Cobalt Sky airplane dive → Deep Indigo Ocean sailboat/lighthouse → Terracotta Sunset pop-up city/balloon & `OH! OH! OH! NOW!` → Golden Velvet 3D cutout stage, hinged `DELIVERED` envelope & `7×` hyper-whip Grand Crane Pull-Out), 8/16 pure non-photo story beats + 6 curated portrait cards + optional cutout PNG, and Layer 7 camera-locked foreground ending lyrics |

### Category 3 — Product Launch (`product-launch`)

| # | Skill Slug | Slash Command (Plugin) | Path | Summary |
| :-: | :--- | :--- | :--- | :--- |
| **`08`** | `saas-product-launch` | `/gainmotion:saas-product-launch` | `skills/saas-product-launch/SKILL.md` | 60 fps GPU-accelerated OpenGL 3.3 (`4× MSAA`) minimalist 9-scene SaaS & app product launch commercial engine (opening reveal, radar-to-map iris, curved Bezier app trail, 6 browser tabs, kinetic zoom typography, dark CRT scanline interlude, 3D smartphone + 5 orbiting badges, 3 stacked pastel benefit cards & tactile brand icon + tagline lockup) |

Supporting cross-skill playbooks and utilities live in `shared/`:
- `shared/reference-skills/READING_GUIDE.md` — Reading map for shared reference skills.
- `shared/reference-skills/kinetic-mograph-master/` — Additive Keyframe Overlapping camera physics & anti-static QA playbook.
- `shared/tools/extract_audio_features.py` — 60 fps RMS envelope + optional Faster-Whisper word timestamp extractor.
- `shared/tools/video_qa.py` — Automated video/audio continuity & loudness auditor.

## Mandatory Reading Order for Claude Code

Before generating a video or modifying a skill:
1. Read `HOW_TO_READ_SKILLS.md` (repo-wide reading flow, 3-category overview & cross-agent guide).
2. Read the target skill's `SKILL.md` (e.g., `skills/motion-text/SKILL.md`, `skills/social-ui-edit/SKILL.md`, or `skills/saas-product-launch/SKILL.md`).
3. Read its `references/MOTION_PHYSICS_CHEATSHEET.md` (or `shared/reference-skills/kinetic-mograph-master/SKILL.md` for full physics theory).
4. Inspect `DEPENDENCIES_AND_STACK.md` and `FRAME_BY_FRAME_ANALYSIS.md` before changing visual styling, transition curves, or camera parameters.

## Essential Commands

```bash
# Install Python dependencies for any skill (#01–#12)
pip install -r skills/motion-text/engine/requirements.txt
pip install -r skills/vscode-oled-lyric/engine/requirements.txt
pip install -r skills/poetic-spotlight-lyric/engine/requirements.txt
pip install -r skills/os-world-lyric/engine/requirements.txt
pip install -r skills/social-ui-edit/engine/requirements.txt
pip install -r skills/kinetic-3d-sculpture/engine/requirements.txt
pip install -r skills/cobalt-paper-pop/engine/requirements.txt
pip install -r skills/saas-product-launch/engine/requirements.txt
pip install -r skills/editorial-loop-lyric/engine/requirements.txt
pip install -r skills/desktop-atlas-lyric/engine/requirements.txt
pip install -r skills/noir-halation-lyric/engine/requirements.txt
pip install -r skills/scrapbook-voyage-edit/engine/requirements.txt

# Run the self-contained unit & genericity test suites
python skills/motion-text/engine/test_engine.py
python skills/vscode-oled-lyric/engine/test_engine.py
python skills/poetic-spotlight-lyric/engine/test_engine.py
python skills/os-world-lyric/engine/test_engine.py
python -I -B skills/social-ui-edit/engine/test_engine.py
python -I -B skills/kinetic-3d-sculpture/engine/test_engine.py
python -I -B skills/cobalt-paper-pop/engine/test_engine.py
python -I -B skills/saas-product-launch/engine/test_engine.py
python -I -B skills/editorial-loop-lyric/engine/test_engine.py
python -I -B skills/desktop-atlas-lyric/engine/test_engine.py
python -I -B skills/noir-halation-lyric/engine/test_engine.py
python -I -B skills/scrapbook-voyage-edit/engine/test_engine.py

# Render quick preview stills for Skill #01–#12
python skills/motion-text/engine/render.py --song skills/motion-text/engine/songs/about_you.json --preview 4.9 12.6 22.8 --out ./tmp_previews
python skills/vscode-oled-lyric/engine/renderer.py --config skills/vscode-oled-lyric/engine/songs/shape_of_my_heart.json --preview-times 2.4,14.8,17.95,20.88,40.5 --preview-dir ./tmp_previews_oled
python skills/poetic-spotlight-lyric/engine/render.py --song skills/poetic-spotlight-lyric/engine/songs/merry_christmas_poetic.json --preview 2.4 8.4 11.8 17.2 25.6 32.1 --preview-dir ./tmp_previews_poetic
python skills/os-world-lyric/engine/render.py skills/os-world-lyric/engine/songs/perfection.json --previews ./tmp_previews_os
python skills/social-ui-edit/engine/render.py ./my_edit.json --preview --only-frames 0.0 1.18 2.80 6.45 9.15 13.85 28.90 --frames-dir ./tmp_previews_social
python skills/kinetic-3d-sculpture/engine/render.py --manifest skills/kinetic-3d-sculpture/engine/songs/somebody_to_you.json --previews ./tmp_previews_kinetic3d
python -I skills/cobalt-paper-pop/engine/render.py --manifest skills/cobalt-paper-pop/engine/songs/template_preset.json --previews ./tmp_previews_cobalt --previews-only
python -I skills/saas-product-launch/engine/render.py --manifest skills/saas-product-launch/engine/manifests/template_launch.json --previews ./tmp_previews_launch --previews-only
python -I -B skills/editorial-loop-lyric/engine/render.py --manifest skills/editorial-loop-lyric/engine/songs/template_editorial_loop.json --previews ./tmp_previews_editorial --previews-only
python -I -B skills/desktop-atlas-lyric/engine/render.py --manifest skills/desktop-atlas-lyric/engine/songs/template_desktop_atlas.json --previews ./tmp_previews_atlas --previews-only
python -I -B skills/noir-halation-lyric/engine/render.py --manifest skills/noir-halation-lyric/engine/songs/template_noir_halation.json --out ./tmp_previews_noir/out.mp4 --previews-only --qa-dir ./tmp_previews_noir
python -I -B skills/scrapbook-voyage-edit/engine/render.py --previews-only --preview-dir ./tmp_previews_voyage

# Render a full 60 fps BT.709 MP4 (Skill #08 example)
python -I skills/saas-product-launch/engine/render.py --manifest ./my_product_launch.json --output ./output_launch.mp4

# Run visual + motion smoothness QA
python -I skills/saas-product-launch/engine/qa_tools.py --video ./output_launch.mp4 --out-dir ./qa_out
python shared/tools/video_qa.py ./output_launch.mp4

# List or install Gainmotion skills by category
python scripts/install.py --list
python scripts/install.py --agent claude --category motion-text --dry-run
python scripts/install.py --agent claude --category preset-edit --dry-run
python scripts/install.py --agent claude --category product-launch --dry-run
```

## Hard Quality Gates Before Finishing Any Task

1. **Zero Static Center Frames (Motion Text) / Zero Blank & Checkerboard Frames (Preset Edit & Product Launch):** Verify `CENTER near_static < 1.0%` for text engines, `dark_frames == 0` / `white_frames == 0` / `clear_color_delta == 0` for preset edits, and full-bleed `mean_luma 195–225` / `pct_slow_flow <= 68%` / `white_gt242_frames == 0` / `video_qa failed == []` for SaaS product launches.
2. **Always Visually Inspect Contact Sheets:** Never declare a render finished without inspecting preview frames and the 2 fps contact sheet.
3. **Never Claim Audio Was Heard:** AI agents verify audio numerically (peak dB, silence %, duration match) and must state that clearly.
4. **Adding a New Skill (`#12`, ...):** Strictly follow `CONTRIBUTING_SKILLS.md`, assign `metadata.category` (`motion-text`, `preset-edit`, or `product-launch`), and keep all manifests (`.claude-plugin/`, `.codex-plugin/`, `.cursor-plugin/`, `.antigravity-plugin/`, `gemini-extension.json`, `README.md`, `CLAUDE.md`, `AGENTS.md`, `GEMINI.md`) synchronized.
