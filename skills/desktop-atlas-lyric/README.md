<!-- [Modified by Gemini - 2026-12-05] Gainmotion Skill #10 (desktop-atlas-lyric) — Human Overview README -->
# Skill #10 — Multi-World Desktop, Vector Atlas & Living Broadsheet (`desktop-atlas-lyric`)

> **Category:** `Motion Text` (`motion-text`) · **Skill ID:** `#10` · **Architecture:** 12 Linked GPU Worlds *(Hybrid PCHIP Framing + Rich Vector Cartography + Pure PIL Vector Icons)* · **Engine:** Python 3 + OpenGL 3.3 (`ModernGL`) + `4× MSAA` + `4×–6×` Float16 Shutter + FFmpeg

![Gainmotion Skill #10 — Multi-World Desktop, Vector Atlas & Living Broadsheet Preview](showcase/preview_hero.jpg)

---

## Contents

- **12 Contiguous Linked Visual Worlds (Zero External Media Required; Optional Custom Image Overrides Supported):**
  1. **Desktop & Spotify Mini-Player (`s01_desktop_spotify`)** — Sculpted ribbon wallpaper, RMS-reactive 4-bar equalizer, and `6×` shutter whip-pan past a multi-track Video Editor timeline.
  2. **Google Search Dark Pill Tracking (`s02_google_search`)** — Dual button typing (`btn1`, `btn2`) followed by a tight `4.08×–4.50×` close-up horizontal sweep inside the search pill with a kinetic spark bolt.
  3. **File Explorer 3D Folder Vortex & VLC Card (`s03_explorer_vlc`)** — 7 tumbling 3D folders/files/videos spiraling outward around a local folder reveal, panning into a VLC card with striped traffic cone and `.mp3` typing.
  4. **Cobalt / Indigo VS Code IDE (`s04_vscode_ide`)** — Live monospace typing on the highlighted code line, exiting via an **exact screen-space circular iris** directly onto the spinning vector atlas.
  5. **Procedural Vector Atlas & Portrait Medallion (`s05_map_ring`)** — Multi-zone parks, winding dual-branch river, topographic contours, dual-casing highways, `M20/E76/R44` route pills, shadowed white-bordered circular medallion, and dark-outlined radial arc typography shifting smoothly from `day` to `night`.
  6. **Night GPS Pin Trail & Luminous Horizon Mirror Split (`s06_map_trail_split`)** — 14 monogram pins along an S-curve + 5-pin radial cluster + rising mirrored day-atlas reflection with luminous horizon seam and bold outlined split hero word, **morphing via exact screen-space SDF mask straight into the Win11 Quick Settings `>` chevron**.
  7. **Windows 11 Quick Settings Flyout (`s07_win_quick_settings`)** — Smooth pullback from the highlight tile's `>` chevron across 6 pure-vector tiles and a live brightness slider carrying `slider_text`.
  8. **Google Maps Place Card → Theme-Reactive Monument Ring (`s08_map_card_monument`)** — Bright Place Sheet with monument hero banner, drawn 5-star rating (`4.8`), and colored lyric CTA pill sliding aside to reveal the rotating Monument medallion (`Blood Moon + Obsidian Spire` or `Brutalist Winged Monument`) shifting `day → teal`.
  9. **2-Column Editorial Broadsheet (`s09_newspaper_columns`)** — **Exact screen-space projection** of the spinning monument map straight into Column 1's printed photograph frame, condensed uppercase banners, pull quotes, and horizontal pan across both pages.
  10. **Dark Social Feed (`s10_social_feed`)** — Unclipped caption tracking beside vertical cover art with pure vector heart/comment/repost/music icons (zero third-party creator watermarks).
  11. **Spotify Lyrics & Floating Vector Scrubber (`s11_spotify_lyrics`)** — Per-word illumination over dimmed context lines plus a rising scrubber pill with drawn vector sun icon.
  12. **Living Broadsheet on Rustic Dark-Oak Desk (`s12_living_newspaper_desk`)** — 6 genuinely distinct chiaroscuro monochrome living photos swapping strictly on `beat_photo_times[]` while `headline_text` types, followed by a 3D aerial pullback onto warm rustic oak planks and fade to black.
- **Hybrid Motion & Visual Architecture:** Fuses Fritsch-Carlson shape-preserving **PCHIP camera splines** (`cue_paths` retargeting + `long_boost` continuous carrier for `30 fps mean_jerk = 1.027` & `0.00%` center near-static) with rich procedural cartography, theme-reactive monument artwork, and **24 pure Pillow vector UI icons** (zero missing-glyph boxes on Windows, macOS, or Linux).
- **Blazingly Fast Standalone GPU Render:** Sustains **`41–43 fps`** at full `1080×1080 @ 60 fps` on integrated AMD Radeon graphics (`~54 seconds` for a 37-second showcase).

---

## Output (Verified Showcase)

| Spec | Showcase ([`on_my_way_atlas_sample.mp4`](showcase/on_my_way_atlas_sample.mp4)) |
| :--- | :--- |
| **Resolution & Aspect** | `1080 × 1080` (`1:1` default; supports any even `[width, height]`) |
| **Frame Rate & Duration** | Constant `60/1 fps` (`2,232` frames, `37.20 s`, `20.52 MB`) |
| **Video & Color** | H.264 `yuv420p`, full **BT.709** (`bt709 / bt709 / bt709`) |
| **Audio & Sync*** | AAC `192k` `44.1 kHz` stereo, **`0.0 ms` drift**, peak **`-2.3 dB`**, mean `-14.3 dB`, `0.0 s` silence |
| **Procedural Theme** | `"blood_moon_ember"` *(100% code-generated Blood Moon + Obsidian Spire monument & 6 chiaroscuro photos; zero external images)* |
| **Optical Flow & Smoothness** | `pct_slow_flow < 1.5`: **`15.78%`** · `flow p50 / p90`: `3.238 / 13.334` · **`mean_jerk_30fps: 1.027`** · `10fps center near_static: 0.00%` |
| **Automated QA (`11 / 11 PASS`)** | `video_qa.py`: **`failed: []`** (`still 0.0 s`, `longest_shot 3.0 s`) · Full audit in [`showcase/QA_REPORT.md`](showcase/QA_REPORT.md) |
| **QA Visual Proofs** | [`preview_hero.jpg`](showcase/preview_hero.jpg) · [`qa_sheet_2fps.jpg`](showcase/qa_sheet_2fps.jpg) · [`qa_strip_10fps_desktop_google.jpg`](showcase/qa_strip_10fps_desktop_google.jpg) · [`qa_strip_10fps_horizon_quick.jpg`](showcase/qa_strip_10fps_horizon_quick.jpg) · [`qa_strip_10fps_living_desk.jpg`](showcase/qa_strip_10fps_living_desk.jpg) |

*\*Audio verified numerically via `ffprobe` and `shared/tools/video_qa.py`. Human listening verification is recommended when authoring new tracks.*

---

## Purpose

Turn any song into a seamless 12-world desktop OS, vector cartographic atlas, and living newspaper lyric film **100% from a portable JSON manifest on GPU** — eliminating paid GUI editors, fragile template plugins, Unicode icon glitches, and multi-hour render queues.

---

## Reading Order

1. **This file (`README.md`)** — Overview, 12 linked worlds, verified showcase metrics, and quick start.
2. **[`SKILL.md`](SKILL.md)** — Executable AI agent workflow (Phase 0 Song-First intake through Phase 5 QA gates).
3. **[`references/MOTION_PHYSICS_CHEATSHEET.md`](references/MOTION_PHYSICS_CHEATSHEET.md)** — PCHIP splines, cue retargeting, `long_boost`, exact SDF mask transitions, audio headroom, and QA gates.
4. **[`DEPENDENCIES_AND_STACK.md`](DEPENDENCIES_AND_STACK.md)** — OpenGL 3.3 GPU stack, 24 pure PIL vector icons, and 8-role cross-OS font matrix.
5. **[`FRAME_BY_FRAME_ANALYSIS.md`](FRAME_BY_FRAME_ANALYSIS.md)** — Complete 12-scene continuity map, procedural themes, and two-song benchmark telemetry.

---

## Quick Start

```bash
# 1. Install Python dependencies (FFmpeg + FFprobe must be on PATH)
pip install -r skills/desktop-atlas-lyric/engine/requirements.txt

# 2. Run the self-contained 5-suite unit & GPU smoke test (zero external media)
python -I -B skills/desktop-atlas-lyric/engine/test_engine.py

# 3. Render 12 scene preview stills before full encode (works without audio!)
python -I -B skills/desktop-atlas-lyric/engine/render.py \
  --manifest skills/desktop-atlas-lyric/engine/songs/template_desktop_atlas.json \
  --previews ./tmp_previews_atlas \
  --previews-only

# 4. Render a full 60 fps BT.709 MP4 from your own manifest
python -I -B skills/desktop-atlas-lyric/engine/render.py \
  --manifest ./my_song_atlas.json \
  --out ./my_song_atlas_60fps.mp4

# 5. Run full automated QA, 8-panel hero, 2 fps contact sheet & 10 fps transition strips
python -I -B skills/desktop-atlas-lyric/engine/qa_tools.py \
  --video ./my_song_atlas_60fps.mp4 \
  --out-json ./qa_out/qa_metrics.json \
  --sheet-2fps ./qa_out/qa_sheet_2fps.jpg \
  --hero-out ./qa_out/preview_hero.jpg \
  --strips-dir ./qa_out
python shared/tools/video_qa.py ./my_song_atlas_60fps.mp4
```
