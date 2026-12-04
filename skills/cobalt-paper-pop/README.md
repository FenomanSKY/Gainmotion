<!-- [Modified by Gemini - 2026-12-04] Human Overview for Gainmotion Skill #07 (cobalt-paper-pop, Category: Preset Edit) -->
# Skill #07 — Cobalt Paper-Pop & Polaroid Preset Edit (`cobalt-paper-pop`)

> **Category 2 — `Preset Edit` (`preset-edit`) · Smooth, fluid OpenGL 3.3 GPU 5-act Y2K Polaroid & Paper-Pop preset engine (`4× MSAA` + `6×` tent-weighted shutter blur, `60 fps` BT.709, `0.0 ms` drift) — swap portraits, lyrics, palette, and audio in one JSON file.**

![Gainmotion Skill #07 — Cobalt Paper-Pop & Polaroid Preset Edit Showcase](showcase/preview_hero.jpg)

---

## Contents

- **5 Seamless Paper-Pop & Y2K Editorial Acts:**
  1. **Circular Iris & 3D Spotify Card (`spotify_iris_card`):** High-key studio paper vignette opening via a screen-space `gl_FragCoord` circular iris onto a 3D pitched cobalt Spotify lyrics card (`v` chevron, title/artist, 5-point star icon, 4 lyric lines with active white highlight + 13-tap Vogel-disk tilt-shift DOF) and fluid zero-pause PCHIP camera glide.
  2. **Kinetic Cobalt Band (`kinetic_ribbon_band`):** Diagonal slit snapping open into a horizontal cobalt band with per-letter white-outline-to-charcoal pop flashes, 38 parallax 5-point stars, double-helix crossing sine ribbons, calligraphic brush-script pill overlay, and clean slit collapse.
  3. **Persistent 3D Polaroid Gallery (`polaroid_3d_gallery`):** Multiple Polaroid cards persisting simultaneously in 3D space with automatic upper-center face cover cropping (`photo` mode), procedural cobalt posters (`media_path: null`), or classic template `?` slots (`reference_slot` mode), backed by rotating cobalt starbursts, flanking 4-point sparkles, echo-pulse condensed labels, and dramatic multi-card **3D Zoom-Out Showcases**.
  4. **S-Curve Ribbon & 3-Layer Flicker Headline (`spline_ribbon_glitch_word`):** Thick rounded-cap cobalt S-curve spline wiping with anticipation overlap into a 3-layer kinetic composition (giant `+12.5°` tilted cobalt-outline word sliding continuously + staggered flicker charcoal foreground + crisp white calligraphy script) exiting with a temporal-blurred whip-pan.
  5. **Giant Dual-Line Pan & Blue-Bar White Inversion (`giant_dual_pan_invert`):** Ultra-condensed giant 2-line ALL CAPS pan (`366 px` / `365 px`, exact `26 px` gap) whipping into a fast rewind while a `439 px` solid cobalt bar wipes left-to-right behind the bottom line, cleanly inverting the bottom text from charcoal to pure `#FFFFFF` white on the GPU with zero halo.
- **Smooth, Fluid Camera Physics:** Shape-preserving PCHIP/Hermite camera trajectories with damped flow-preserving extrema + Alight Motion cubic-bezier curves + `4× MSAA` + `6×` float16 tent-weighted shutter accumulation (upgradeable to `12×` via `--subframes 12`).
- **100% Portable Cross-OS GPU Engine:** Python 3 + OpenGL 3.3 Core (`moderngl`) + GLSL 330 analytical SDF shaders + cross-OS 5-role font auto-discovery (Windows/macOS/Linux) + automated 30 fps Farneback optical-flow QA (`qa_tools.py`) + self-contained unit test suite (`test_engine.py`).

---

## Output

- **Showcase Sample:** [`showcase/lyla_cobalt_pop_sample.mp4`](showcase/lyla_cobalt_pop_sample.mp4) (`1088×1344`, `60/1 fps` CFR, `858` frames, `14.300 s`, `8.11 MB`, H.264 `yuv420p` full `BT.709`, AAC `192k` `44.1 kHz` stereo, **`0.0 ms` A/V drift**).
- **Verified QA Proofs:**
  - [`showcase/preview_hero.jpg`](showcase/preview_hero.jpg) — 8-panel showcase hero gallery spanning all 5 acts.
  - [`showcase/qa_sheet_2fps.jpg`](showcase/qa_sheet_2fps.jpg) — Full 2 fps overview contact sheet.
  - [`showcase/qa_strip_10fps_iris_band.jpg`](showcase/qa_strip_10fps_iris_band.jpg), [`showcase/qa_strip_10fps_polaroid_zoom.jpg`](showcase/qa_strip_10fps_polaroid_zoom.jpg), [`showcase/qa_strip_10fps_rewind_invert.jpg`](showcase/qa_strip_10fps_rewind_invert.jpg) — 10 fps transition inspection micro-strips.
  - [`showcase/QA_REPORT.md`](showcase/QA_REPORT.md) & [`showcase/qa_metrics.json`](showcase/qa_metrics.json) — Full `ffprobe`, `video_qa.py` (**`failed: []`**), and 30 fps Farneback metrics (`mean_luma: 164.86`, `dark_lt10: 0`, `white_gt242: 0`, `pct_slow_flow < 1.5: 5.84%`, `full_mean_jerk_30fps: 2.717`, `10fps center near_static: 0.00%`, locked Cobalt Hue `238° [238–242]`). *(Audio loudness, silence, and sync verified numerically; AI agents cannot physically hear audio.)*

---

## Purpose

Replaces fragile Alight Motion XML presets and manual After Effects keyframing for viral Y2K Paper-Pop / Polaroid photo-lyric edits. Creators and AI agents simply provide an audio clip, song-synced phrases, and 4–6 portrait photos (or rely on the built-in procedural cobalt fallback) to render a silky-smooth, broadcast-tagged 60 fps BT.709 reel on GPU in under 50 seconds.

---

## Reading Order

1. **[`SKILL.md`](SKILL.md)** — Executable agent contract, Phase 0 Song-First intake, 5-act schema, and hard QA gates.
2. **[`references/MOTION_PHYSICS_CHEATSHEET.md`](references/MOTION_PHYSICS_CHEATSHEET.md)** — Smooth PCHIP spline math, screen-space `gl_FragCoord` masking, exact ink bounds, and QA targets.
3. **[`DEPENDENCIES_AND_STACK.md`](DEPENDENCIES_AND_STACK.md)** — OpenGL 3.3 GPU requirements, Python dependencies, and cross-OS font matrix.
4. **[`FRAME_BY_FRAME_ANALYSIS.md`](FRAME_BY_FRAME_ANALYSIS.md)** — Forensic 30 fps reference dissection behind the 5-act Cobalt Paper-Pop grammar.
5. **[`showcase/QA_REPORT.md`](showcase/QA_REPORT.md)** — Complete numeric and visual verification log.

---

## Quick Start

```bash
# 1. Install dependencies (Python 3.10+ & FFmpeg on PATH required)
pip install -r skills/cobalt-paper-pop/engine/requirements.txt

# 2. Verify portability & GPU rendering via self-contained unit tests (0 external media needed)
python -I -B skills/cobalt-paper-pop/engine/test_engine.py

# 3. Copy starter preset manifest and customize audio, lyrics, and ./photos/p01.jpg..p05.jpg
cp skills/cobalt-paper-pop/engine/songs/template_preset.json ./my_preset.json

# 4. Render fast preview stills first and inspect visually
python -I skills/cobalt-paper-pop/engine/render.py \
  --manifest ./my_preset.json \
  --previews ./tmp_previews --previews-only

# 5. Render final 60 fps BT.709 MP4 (use --subframes 12 for extra-creamy rewind blur)
python -I skills/cobalt-paper-pop/engine/render.py \
  --manifest ./my_preset.json \
  --output ./my_cobalt_pop_60fps.mp4

# 6. Run automated 30 fps optical flow, contact sheet & video_qa checks
python -I skills/cobalt-paper-pop/engine/qa_tools.py \
  --video ./my_cobalt_pop_60fps.mp4 --out-dir ./qa_out
python shared/tools/video_qa.py ./my_cobalt_pop_60fps.mp4
```
