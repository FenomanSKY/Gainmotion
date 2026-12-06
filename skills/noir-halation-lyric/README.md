<!-- [Modified by Gemini - 2026-12-06] Gainmotion Skill #11 v2.0.0 (noir-halation-lyric) — Human Overview README -->
# Skill #11 — 35mm Darkroom Noir Halation Hybrid 2D/3D Lyric (`noir-halation-lyric` v2)

> **Category:** `Motion Text` (`motion-text`) · **Skill ID:** `#11` (`v2.0.0`) · **Architecture:** Hybrid **2D-on-Footage / Sculptural 3D-in-Void** 35mm Darkroom Studio *(24-Slice Metallic 3D Monoliths & Hollow Portal Fly-Throughs + Glow-in-the-Dark Swash Halation in Empty Void · Strictly Flat Negative-Space 2D Prints on Sparing Real Cinema Footage & Photography)* · **Engine:** Python 3 + OpenGL 3.3 (`ModernGL`) + `4× MSAA` + `4×–12×` Adaptive Float16 Shutter + GLSL 330 + Direct GPU BT.709 YUV420P Pack + FFmpeg

![Gainmotion Skill #11 v2 — 35mm Darkroom Noir Halation Hybrid 2D/3D Preview](showcase/preview_hero.jpg)

---

## Contents

- **Hybrid 2D-on-Footage / Sculptural 3D-in-Void Architecture (`v2.0.0`):**
  - **Empty Darkroom Void (`71.48%` of showcase runtime, `sculpture_3d`):**
    - **24-Slice Extruded 3D Typography & Architectural Monoliths:** Towering dark brushed-titanium monoliths (`P`, `D`, `S`, `R`, `face_gain = 0.16`) with gleaming cyan-silver metallic bevel rims, plus a **Giant Hollow 3D `"O"` Counterform Portal Fly-Through** (`dist 3.18 -> 1.24`) framing glowing swash lyrics dead-center inside its opening with zero occlusion.
    - **Luminous Glow-in-the-Dark Halation:** Dual-tier separable cyan-mint bloom (`#7CE6F5`, `voidGlow = 1.18×`) over `#0D0E10` silver-halide grain, with per-act darkroom mood shifts (**warm champagne-rose `warmth = +0.64`** for `"rose red Doors"` and **icy winter cyan `warmth = -0.26`** for the climax).
    - **Continuous Zero-Pause `C¹` PCHIP Camera & Adaptive `4×–12×` Optical Shutter:** Smooth Fritsch-Carlson spline orbits, diagonal glides, and Z-cascades with 64 3D parallax bokeh dust particles and zero ghosting or word overlap.
  - **Sparing Real Cinema Footage & Photography (`28.52%` of showcase runtime, `editorial_2d_print`):**
    - **Strictly Flat Orthographic 2D (`G == 0.0`):** Verified mathematically by unit test (`test_09` & `test_10`) — zero 3D bevel, zero tilt — cleanly left-aligned in lower-left negative space so faces, blinking macro eyes, and corridor silhouettes stay 100% unobstructed.
    - **Real Media First (`footage_path`, `plate == 99`) + 15 Offline Fallback Plates:** Native OpenCV/Pillow ingestion of real `.mp4`/`.webm` clips (smooth ping-pong loop) and `.jpg`/`.png` photos graded into 35mm panchromatic monochrome, plus 15 built-in fallback plates (`plates.py:NAMES`) so starter templates and tests run 100% offline.
- **5-Role Cross-OS Calligraphic Typography (`typography.py`):**
  - Packed `4096×4096` GPU glyph atlas with `script` (inline calligraphic swashes on focal capitals), `serif`, `sans`, `hero`, and high-res `480 px` `monumental` sculpture glyphs across Windows, macOS, and Linux, plus seeded scramble and reverse letter-by-letter coda evaporation.
- **17 Choreographic Segment Types (`score.py:KINDS`):**
  - *v2 Hybrid Signatures:* `sculpture_3d`, `editorial_2d_print`.
  - *Full v1 Backward Compatibility (15 Types):* `beat_flash`, `stacked_waterfall`, `split_glide`, `hero_flashback`, `whip_pan`, `step_push`, `eye_scramble`, `dark_breath`, `scattered_finale`, `projector_roll`, `darkroom_interlude`, `duet_echo`, `crescendo_strobe`, `editorial_spread`, `silver_coda` (plus cross-segment 35mm `exit_burn` & 6-mode `1.0 - RGB` negative inversions).

---

## Output (Verified v2 Showcase)

| Spec | Showcase ([`december_noir_halation_sample.mp4`](showcase/december_noir_halation_sample.mp4)) |
| :--- | :--- |
| **Resolution & Aspect** | `1440 × 1080` (`4:3` cinema academy default; supports any even `[width, height]`) |
| **Frame Rate & Duration** | Constant `60/1 fps` (`2,100` frames, `35.00 s`, `22.62 MB`, `libx264` CRF 19) |
| **Video & Color** | H.264 `yuv420p`, full **BT.709** (`bt709 / bt709 / bt709`, `tv` range) |
| **Audio & Sync*** | AAC `192.9k` `44.1 kHz` stereo, **`0.0 ms` drift**, stereo peak **`-2.174 dB`**, `video_qa.py` mono peak **`-3.0 dB`**, silence `0.1 s` (`0.3%`) |
| **Hybrid 2D / 3D Rhythm** | **`71.48%` Sculptural 3D Void** (`1,501` frames: `P`/`O`/`D`/`S`/`R` monoliths + `"O"` portal fly-through + climax cascade) alternating with **`28.52%` Strictly Flat 2D Footage** (`599` frames across 4 non-consecutive real-media scenes: Ice Couple, 4K Blinking Eye, Dark Corridor, Moonlit Pine Lake) |
| **Exposure & Motion Flow** | `mean_luma`: **`40.94`** · `min_luma`: **`13.56`** (`dark_lt10: 0`) · `subject_flow_p98`: **`1.162 px/f`** (`62.73%` active `> 0.8`) · `mean_jerk_30fps`: **`0.898`** · `10fps near_static`: **`0.29%`** |
| **Automated QA (`10 / 10 PASS`)** | `video_qa.py`: **`failed: []`** (`still 0.0 s`, `longest_shot 3.5 s`) · `test_engine.py`: **`10 / 10 PASS`** · Full audit in [`showcase/QA_REPORT.md`](showcase/QA_REPORT.md) |
| **QA Visual Proofs** | [`preview_hero.jpg`](showcase/preview_hero.jpg) · [`qa_sheet_2fps.jpg`](showcase/qa_sheet_2fps.jpg) · [`qa_strip_10fps_portal_O.jpg`](showcase/qa_strip_10fps_portal_O.jpg) · [`qa_strip_10fps_footage_to_void.jpg`](showcase/qa_strip_10fps_footage_to_void.jpg) · [`qa_strip_10fps_climax_3d_to_2d.jpg`](showcase/qa_strip_10fps_climax_3d_to_2d.jpg) |

*\*Audio verified numerically via `ffprobe` and `shared/tools/video_qa.py`. Human listening verification is recommended when authoring new tracks.*

---

## Purpose

Turn any moody rock, indie, ballad, or cinematic track plus 3–5 real cinema clips/photographs into a **glow-in-the-dark 35mm darkroom lyric film** that alternates cleanly between **sculptural 3D architectural voids** (giant monoliths, hollow portal fly-throughs, continuous camera orbits) and **tidy negative-space flat 2D prints over real footage** — directly from one portable JSON manifest on GPU with zero paid editors or plugins.

---

## Reading Order

1. **This file (`README.md`)** — Overview, hybrid 2D/3D darkroom architecture, verified v2 metrics, and quick start.
2. **[`SKILL.md`](SKILL.md)** — Executable AI agent workflow (Phase 0 Song-First + Sparing Real Media intake through Phase 5 QA gates).
3. **[`references/MOTION_PHYSICS_CHEATSHEET.md`](references/MOTION_PHYSICS_CHEATSHEET.md)** — Strict `G == 0.0` 2D-vs-3D separation, dark brushed-titanium monoliths, `voidGlow` halation, `C¹` PCHIP zero-pinch curves, and QA thresholds.
4. **[`DEPENDENCIES_AND_STACK.md`](DEPENDENCIES_AND_STACK.md)** — OpenGL 3.3 `4× MSAA` + `12×` shutter GPU stack, 5-role cross-OS font matrix, and real-media vs. fallback architecture.
5. **[`FRAME_BY_FRAME_ANALYSIS.md`](FRAME_BY_FRAME_ANALYSIS.md)** — Visual grammar, HEX tokens, 35.0 s alternating 3D-void / 2D-footage breakdown, and benchmark telemetry.

---

## Quick Start

```bash
# 1. Install Python dependencies (FFmpeg + FFprobe must be on PATH)
pip install -r skills/noir-halation-lyric/engine/requirements.txt

# 2. Run the self-contained 10-suite unit & GPU smoke test (zero external media)
python -I -B skills/noir-halation-lyric/engine/test_engine.py

# 3. Render preview stills from the portable v2 hybrid starter manifest (works without audio!)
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
  --out-dir ./qa_out \
  --mode 3d_onetake
python shared/tools/video_qa.py ./my_song_noir_60fps.mp4
```
