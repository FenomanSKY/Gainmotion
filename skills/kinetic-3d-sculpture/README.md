<!-- [Modified by Gemini - 2026-12-04] Gainmotion Skill #06 — Human Overview README -->
# Skill #06 — 3D Kinetic Typography Sculpture (`kinetic-3d-sculpture`)

> **Category:** `Motion Text` (`motion-text`) · **Skill ID:** `#06` · **Engine:** Python 3 + OpenGL 3.3 (`ModernGL`) + GLSL 330 + FFmpeg

![Gainmotion Skill #06 — 3D Kinetic Typography Sculpture Preview](showcase/preview_hero.jpg)

---

## Contents

- **True 3D Extruded SDF Typography:** Every glyph is rendered with a Signed Distance Field (SDF) front & back face plus **solid triangular extruded 3D contour walls (`0.044 em`)** with directional wall lighting — crisp at extreme close-ups and solid from oblique 3D angles.
- **Interlocking 3D Stacko Tower (`layout: "stacko"` Default):** Instead of scattering phrases randomly across 3D space, every lyric block locks orthogonally (`±90°`, `180°`, or flush vertical tiers) onto a compact central Stacko/Jenga monument — building 3-tier stacks, `+` cross-beams, flat 90° floor-tilt bases, and a dense 24-block backdrop behind the final climax (optional `"layout": "open"` preserves the looser legacy spread).
- **Zero-Pause Overlapping C² Camera Rig (`18` Moves):** Overlapping quintic C² ramps + smooth camera-only dolly-arcs across parallel Stacko tiers + active-ink safe-frame B-spline framing across 18 choreography presets (`hero_open`, `roll_90_cw/ccw`, `pitch_floor/up/down`, `yaw_orbit/swing`, `orbit_135/180`, `spiral_whip`, `dramatic_roll`, `whip_snap`, `track_glide`, `glide_right`, `punch_dolly`, `pullback_setup`, and `z_flythrough_climax`).
- **Anticipation-Overlapped Wave Reveal:** Letters start blooming `80–160 ms` ahead of vocal onset while the camera swings in, growing smoothly from `0 → 1` with zero cartoonish bounce and zero dead pause.
- **6× Subframe Shutter Blur + Optical Compositor:** Six independent 3D exposures blended per 60 fps frame, volumetric overhead lighting dome (`#50565B → #0C1318`), 238 parallax bokeh/dust particles, additive Cobalt-Blue optical lens flares (core + halo + concentric rings + anamorphic streak + 3 opposing chromatic ghosts), and fine sensor grain.

---

## Output

| Spec | Showcase Measured Result ([`somebody_to_you_3d_sample.mp4`](showcase/somebody_to_you_3d_sample.mp4)) |
| :--- | :--- |
| **Resolution & FPS** | `1920 × 1080` (16:9 default; supports any even resolution) · Constant `60/1 fps` (`1,374` frames, `22.900 s`) |
| **Video & Color** | H.264 `yuv420p`, full **BT.709** (`bt709/bt709/bt709`, `tv` range), `29.57 MiB` |
| **Audio & Sync** | AAC `192.4k` `44.1 kHz` stereo, **`0.02 ms` A/V drift**, peak `-2.0 dB`, `0.0 s` silence *(verified numerically)* |
| **Motion Flow & Smoothness** | **`pct_slow_flow < 1.5 = 6.27%`**, `pct_slow_diff < 3.0 = 11.08%`, `10 fps near_static = 0.00% / 0.00%`, **`30 fps FULL mean_jerk = 0.442`**, `0` dark frames |
| **GPU Render Speed** | **~`40–65 s`** on integrated AMD Radeon GPU (`21–32 fps` with 6× shutter blur) |
| **QA Artifacts** | [`preview_hero.jpg`](showcase/preview_hero.jpg) · [`qa_sheet_2fps.jpg`](showcase/qa_sheet_2fps.jpg) · [`qa_strip_10fps_opening.jpg`](showcase/qa_strip_10fps_opening.jpg) · [`qa_strip_10fps_climax.jpg`](showcase/qa_strip_10fps_climax.jpg) · [`QA_REPORT.md`](showcase/QA_REPORT.md) |

---

## Purpose

Reproduce high-craft, one-take Alight Motion / After Effects 3D kinetic typography sculpture music videos **100% from a portable JSON manifest** in under a minute on standard GPU hardware — with zero manual keyframing, zero paused camera dead air, and full palette/aspect-ratio customization for any song.

---

## Reading Order

1. **This file (`README.md`)** — Overview, visual showcase, and quick start.
2. **[`SKILL.md`](SKILL.md)** — Executable AI agent workflow (Phase 0 Song-First intake through Phase 5 QA gates).
3. **[`references/MOTION_PHYSICS_CHEATSHEET.md`](references/MOTION_PHYSICS_CHEATSHEET.md)** — Zero-pause trajectory math, anticipation wave timing, and flow QA benchmarks.
4. **[`DEPENDENCIES_AND_STACK.md`](DEPENDENCIES_AND_STACK.md)** — Runtime stack, OpenGL 3.3 requirements, and cross-OS font discovery.
5. **[`FRAME_BY_FRAME_ANALYSIS.md`](FRAME_BY_FRAME_ANALYSIS.md)** — Measured 30 fps reference dissection (colors, flares, camera moves, and why colors appear to shift optically).

---

## Quick Start

```bash
# 1. Install Python dependencies (FFmpeg + FFprobe must be on PATH)
pip install -r skills/kinetic-3d-sculpture/engine/requirements.txt

# 2. Run the self-contained unit & genericity test suite (zero external media)
python -I -B skills/kinetic-3d-sculpture/engine/test_engine.py

# 3. Render quick preview stills from the bundled showcase manifest
python skills/kinetic-3d-sculpture/engine/render.py \
  --manifest skills/kinetic-3d-sculpture/engine/songs/somebody_to_you.json \
  --previews ./tmp_previews_kinetic3d

# 4. Render a full 1080p60 BT.709 MP4 (reproducible directly from the repo!)
python skills/kinetic-3d-sculpture/engine/render.py \
  --manifest skills/kinetic-3d-sculpture/engine/songs/somebody_to_you.json \
  --output ./somebody_to_you_3d_out.mp4

# 5. Audit motion flow, contact sheets, and audio/video hygiene
python skills/kinetic-3d-sculpture/engine/qa_tools.py ./somebody_to_you_3d_out.mp4 --out-dir ./qa_out
python shared/tools/video_qa.py ./somebody_to_you_3d_out.mp4
```
