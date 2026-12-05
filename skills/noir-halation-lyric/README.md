<!-- [Modified by Gemini - 2026-12-05] Gainmotion Skill #11 (noir-halation-lyric) — Human Overview README -->
# Skill #11 — 35mm Darkroom Noir Halation & Real-Cinema Lyric (`noir-halation-lyric`)

> **Category:** `Motion Text` (`motion-text`) · **Skill ID:** `#11` · **Architecture:** 35mm Darkroom Optical Compositor *(Real Cinema Footage & Photography Grading + Dual-Tier Cyan Halation + `1.0 - RGB` Negative Inversions + Inline Calligraphic Swashes)* · **Engine:** Python 3 + OpenGL 3.3 (`ModernGL`) + GLSL 330 + Direct GPU BT.709 YUV420P Pack + FFmpeg

![Gainmotion Skill #11 — 35mm Darkroom Noir Halation & Real-Cinema Lyric Preview](showcase/preview_hero.jpg)

---

## Contents

- **Real Footage & Real Photography First (`footage_path`, `plate == 99`):**
  - Native OpenGL ingestion of **real moving cinema clips (`.mp4`/`.mov`/`.webm`)** with smooth ping-pong looping and **real still photographs (`.jpg`/`.png`/`.webp`)** with LANCZOS aspect-fill cropping.
  - Real-time GLSL 330 **panchromatic 35mm darkroom grading** (`plate.frag`), developing color footage seamlessly into moody monochrome contrast with silver-cyan (`clip_tint_hex`) or neutral eye-slate (`eye_tint_hex`, `use_eye_tint: true`) toning, per-clip `footage_crop`, `footage_offset_s`, `footage_speed`, and `footage_gain`.
  - Also includes **15 built-in zero-asset fallback plates** (`plates.py:NAMES`) so starter manifests and unit tests run 100% offline with zero external media downloads.
- **Authentic 35mm Darkroom Optical Pipeline (`optics.frag`):**
  - **Dual-Tier Separable Halation Bloom:** Near (`1/4` res) + far (`1/12` res) Gaussian cyan-mint optical halation (`#7ADCF0`) around warm-white `#FDFCFA` ink on `#0D0E10` silver-halide obsidian grain.
  - **True `1.0 - RGB` Negative Inversions (6 Modes):** Whole-frame, left-half, right-half, top-half, bottom-half, and radial-iris darkroom negative flips that naturally transform cyan halation into **warm peach-salmon complementary bleed**.
  - **2D Directional Motion Blur & Organic Film Burn:** Horizontal whip-pan (`whip_pan`), vertical 35mm projector film-gate roll (`projector_roll`), `splitPrism` optical ghosting, soft anamorphic `letterbox`, `gateWeave`, and directional emulsion film burns (`exit_burn`).
- **Inline Calligraphic Swash & Editorial Typography (`typography.py`):**
  - Packed `4096×4096` GPU glyph atlas mixing inline calligraphic swash letters (`swash_indices[]`) directly inside `serif`, `sans`, and monumental `hero` letterforms with automatic Windows/macOS/Linux font resolution, seeded letter scramble (`eye_scramble`, `scattered_finale`), and reverse letter-by-letter evaporation (`silver_coda`).
- **15 Choreographic Segment Types (`score.py:KINDS`):**
  - *Core 9:* `beat_flash`, `stacked_waterfall`, `split_glide`, `hero_flashback`, `whip_pan`, `step_push`, `eye_scramble`, `dark_breath`, `scattered_finale`.
  - *Extended 6:* `projector_roll`, `darkroom_interlude`, `duet_echo`, `crescendo_strobe`, `editorial_spread`, `silver_coda`.

---

## Output (Verified Showcase)

| Spec | Showcase ([`december_noir_halation_sample.mp4`](showcase/december_noir_halation_sample.mp4)) |
| :--- | :--- |
| **Resolution & Aspect** | `1440 × 1080` (`4:3` cinema academy default; supports any even `[width, height]`) |
| **Frame Rate & Duration** | Constant `60/1 fps` (`2,100` frames, `35.00 s`, `21.33 MB`) |
| **Video & Color** | H.264 `yuv420p`, full **BT.709** (`bt709 / bt709 / bt709`, `tv` range) |
| **Audio & Sync*** | AAC `192.9k` `44.1 kHz` stereo, **`0.0 ms` drift**, stereo peak **`-2.174 dB`**, `video_qa.py` mono peak **`-3.0 dB`**, silence `0.1 s` (`0.3%`) |
| **Background Media** | **100% Real Cinema Footage & Real Photography** (8 moving 4K/2.5K/HD clips + real moonlit lake photograph graded via `plate == 99`) |
| **Darkroom Exposure & Flow** | `mean_luma`: **`44.69`** · `min_luma`: `13.39` (`dark_lt10: 0`) · `pct_slow_flow < 1.5`: **`82.84%`** · `mean_jerk_30fps`: **`1.336`** · `10fps near_static`: **`0.00%`** |
| **Automated QA (`10 / 10 PASS`)** | `video_qa.py`: **`failed: []`** (`still 0.0 s`, `longest_shot 4.0 s`) · Full audit in [`showcase/QA_REPORT.md`](showcase/QA_REPORT.md) |
| **QA Visual Proofs** | [`preview_hero.jpg`](showcase/preview_hero.jpg) · [`qa_sheet_2fps.jpg`](showcase/qa_sheet_2fps.jpg) · [`qa_strip_10fps_burn_doors.jpg`](showcase/qa_strip_10fps_burn_doors.jpg) · [`qa_strip_10fps_eye_macro.jpg`](showcase/qa_strip_10fps_eye_macro.jpg) · [`qa_strip_10fps_coda_evap.jpg`](showcase/qa_strip_10fps_coda_evap.jpg) |

*\*Audio verified numerically via `ffprobe` and `shared/tools/video_qa.py`. Human listening verification is recommended when authoring new tracks.*

---

## Purpose

Turn any moody rock, indie, ballad, or cinematic track plus real footage/photographs into a **35mm darkroom noir halation lyric film** directly from one portable JSON manifest on GPU — eliminating paid After Effects / Alight Motion plugins, manual glow/invert layering, and brittle project files.

---

## Reading Order

1. **This file (`README.md`)** — Overview, real-cinema darkroom architecture, verified showcase metrics, and quick start.
2. **[`SKILL.md`](SKILL.md)** — Executable AI agent workflow (Phase 0 Song-First + Real Media intake through Phase 5 QA gates).
3. **[`references/MOTION_PHYSICS_CHEATSHEET.md`](references/MOTION_PHYSICS_CHEATSHEET.md)** — Darkroom stillness-vs-snap contrast law, panchromatic grading, `1.0 - RGB` negative inversions, margin ceilings, and QA thresholds.
4. **[`DEPENDENCIES_AND_STACK.md`](DEPENDENCIES_AND_STACK.md)** — OpenGL 3.3 GPU pipeline, cross-OS 4-role font matrix, and real-media vs. fallback plate guide.
5. **[`FRAME_BY_FRAME_ANALYSIS.md`](FRAME_BY_FRAME_ANALYSIS.md)** — Reference dissection, HEX token measurements, 35.0 s visual pacing arc, and verified metrics.

---

## Quick Start

```bash
# 1. Install Python dependencies (FFmpeg + FFprobe must be on PATH)
pip install -r skills/noir-halation-lyric/engine/requirements.txt

# 2. Run the self-contained 7-suite unit & GPU smoke test (zero external media)
python -I -B skills/noir-halation-lyric/engine/test_engine.py

# 3. Render preview stills from the portable starter manifest (works without audio!)
python -I -B skills/noir-halation-lyric/engine/render.py \
  --manifest skills/noir-halation-lyric/engine/songs/template_noir_halation.json \
  --out ./tmp_previews_noir/out.mp4 \
  --previews-only \
  --qa-dir ./tmp_previews_noir

# 4. Render a full 60 fps BT.709 MP4 from your own manifest (attach real clips/photos via footage_path!)
python -I -B skills/noir-halation-lyric/engine/render.py \
  --manifest ./my_song_noir.json \
  --out ./my_song_noir_60fps.mp4 \
  --encoder x264 \
  --crf 19

# 5. Run full automated QA, 8-panel hero, 2 fps contact sheet & 3 x 10 fps strips
python -I -B skills/noir-halation-lyric/engine/qa_tools.py \
  --video ./my_song_noir_60fps.mp4 \
  --out-dir ./qa_out
python shared/tools/video_qa.py ./my_song_noir_60fps.mp4
```
