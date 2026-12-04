<!-- [Modified by Gemini - 2026-12-04] Gainmotion Skill #06 — Human Overview README -->
# Skill #06 — 3D Kinetic Typography Sculpture (`kinetic-3d-sculpture`)

> **Category:** `Motion Text` (`motion-text`) · **Skill ID:** `#06` · **Modes:** `stacko` *(Structured 90° Interlocking Tower)* & `open` *(Free-Flow Dynamic Scatter)* · **Engine:** Python 3 + OpenGL 3.3 (`ModernGL`) + GLSL 330 + FFmpeg

![Gainmotion Skill #06 — Dual-Mode 3D Kinetic Typography Sculpture Preview](showcase/preview_hero.jpg)

---

## Two Built-In 3D Layout Modes (Both Included & Ready to Render)

| Mode | Visual Character | Showcase Video (1080p60 BT.709) | 8-Panel Hero Preview | Manifest |
| :--- | :--- | :--- | :--- | :--- |
| **`stacko`** *(Structured / Default)* | Strict `±90°` / `180°` / flush vertical tiers interlocked tightly into a compact central 3D Stacko/Jenga tower (`max_radius = 2.56`), dense 24-block monument backdrop (`history_fade = 0.42`), and C² dolly-arc glides across parallel tiers. | [`somebody_to_you_3d_stacko.mp4`](showcase/somebody_to_you_3d_stacko.mp4) (`29.57 MiB`) | [`preview_hero_stacko.jpg`](showcase/preview_hero_stacko.jpg) | [`somebody_to_you_stacko.json`](engine/songs/somebody_to_you_stacko.json) |
| **`open`** *(Free-Flow / Dynamic Scatter)* | Free multi-angle 3D flight (`38°–80°` turns) scattering phrases dynamically across open 3D depth with strong active reading-zone isolation (`history_fade = 0.88`) and ultra-low flow pauses (`2.62%`). | [`somebody_to_you_3d_open.mp4`](showcase/somebody_to_you_3d_open.mp4) (`21.05 MiB`) | [`preview_hero_open.jpg`](showcase/preview_hero_open.jpg) | [`somebody_to_you_open.json`](engine/songs/somebody_to_you_open.json) |

### Full 8-Panel Galleries

**Mode 1 — Structured 3D Stacko Tower (`--layout stacko`)**
![Stacko Mode 8-Panel Preview](showcase/preview_hero_stacko.jpg)

**Mode 2 — Free-Flow / Open Dynamic Scatter (`--layout open`)**
![Open Free-Flow Mode 8-Panel Preview](showcase/preview_hero_open.jpg)

---

## Contents

- **True 3D Extruded SDF Typography:** Every glyph is rendered with a Signed Distance Field (SDF) front & back face plus **solid triangular extruded 3D contour walls (`0.044 em`)** with directional wall lighting — crisp at extreme close-ups and solid from oblique 3D angles.
- **Dual 3D Sculpture Architectures (`stacko` + `open`):** Switch instantly via `"layout": "stacko" | "open"` in the manifest or `--layout stacko|open` on the CLI — choose between a disciplined, orthogonal 90° interlocking **Stacko tower** or an expressive, free-flying **Open multi-angle scatter**.
- **Zero-Pause Overlapping C² Camera Rig (`18` Moves):** Overlapping quintic C² ramps + smooth camera-only dolly-arcs across parallel Stacko tiers + active-ink safe-frame B-spline framing across 18 choreography presets (`hero_open`, `roll_90_cw/ccw`, `pitch_floor/up/down`, `yaw_orbit/swing`, `orbit_135/180`, `spiral_whip`, `dramatic_roll`, `whip_snap`, `track_glide`, `glide_right`, `punch_dolly`, `pullback_setup`, and `z_flythrough_climax`).
- **Anticipation-Overlapped Wave Reveal:** Letters start blooming `80–160 ms` ahead of vocal onset while the camera swings in, growing smoothly from `0 → 1` with zero cartoonish bounce and zero dead pause.
- **6× Subframe Shutter Blur + Optical Compositor:** Six independent 3D exposures blended per 60 fps frame, volumetric overhead lighting dome (`#50565B → #0C1318`), 238 parallax bokeh/dust particles, additive Cobalt-Blue optical lens flares (core + halo + concentric rings + anamorphic streak + 3 opposing chromatic ghosts), and fine sensor grain.

---

## Output (Both Verified Showcases)

| Spec | Mode 1: `stacko` ([`somebody_to_you_3d_stacko.mp4`](showcase/somebody_to_you_3d_stacko.mp4)) | Mode 2: `open` ([`somebody_to_you_3d_open.mp4`](showcase/somebody_to_you_3d_open.mp4)) |
| :--- | :--- | :--- |
| **Resolution & FPS** | `1920 × 1080` · Constant `60/1 fps` (`1,374`f, `22.900 s`) | `1920 × 1080` · Constant `60/1 fps` (`1,374`f, `22.900 s`) |
| **Video & Color** | H.264 `yuv420p`, full **BT.709**, `29.57 MiB` | H.264 `yuv420p`, full **BT.709**, `21.05 MiB` |
| **Audio & Sync*** | AAC `192.4k` 44.1 kHz, **`0.02 ms` drift**, peak `-2.0 dB`, `0.0 s` silence | AAC `192.2k` 44.1 kHz, **`0.00 ms` drift**, peak `-1.7 dB`, `0.0 s` silence |
| **Optical Flow & Smoothness** | `pct_slow_flow < 1.5`: **`6.27%`** · `diff < 3`: **`11.08%`** · **`jerk30: 0.442`** · `10fps near_static: 0.00%` | `pct_slow_flow < 1.5`: **`2.62%`** · `diff < 3`: `17.06%` · **`jerk30: 0.542`** · `10fps near_static: 0.00%` |
| **Dark Frames / `video_qa`** | `0` dark frames · `failed: []` | `0` dark frames · `failed: []` |
| **QA Artifacts** | [`qa_sheet_2fps_stacko.jpg`](showcase/qa_sheet_2fps_stacko.jpg) · [`qa_metrics_stacko.json`](showcase/qa_metrics_stacko.json) | [`qa_sheet_2fps_open.jpg`](showcase/qa_sheet_2fps_open.jpg) · [`qa_metrics_open.json`](showcase/qa_metrics_open.json) |

*\*Audio verified numerically via `ffprobe` and `shared/tools/video_qa.py`. Full comparison in [`showcase/QA_REPORT.md`](showcase/QA_REPORT.md).*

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

# 3. Render quick preview stills (choose Stacko structured OR Open free-flow)
python skills/kinetic-3d-sculpture/engine/render.py \
  --manifest skills/kinetic-3d-sculpture/engine/songs/somebody_to_you_stacko.json \
  --previews ./tmp_previews_stacko

python skills/kinetic-3d-sculpture/engine/render.py \
  --manifest skills/kinetic-3d-sculpture/engine/songs/somebody_to_you_open.json \
  --previews ./tmp_previews_open

# 4. Render a full 1080p60 BT.709 MP4 in either mode (or override via --layout stacko|open)
python skills/kinetic-3d-sculpture/engine/render.py \
  --manifest skills/kinetic-3d-sculpture/engine/songs/somebody_to_you_stacko.json \
  --output ./somebody_to_you_stacko_out.mp4

python skills/kinetic-3d-sculpture/engine/render.py \
  --manifest skills/kinetic-3d-sculpture/engine/songs/somebody_to_you_open.json \
  --output ./somebody_to_you_open_out.mp4

# 5. Audit motion flow, contact sheets, and audio/video hygiene
python skills/kinetic-3d-sculpture/engine/qa_tools.py ./somebody_to_you_stacko_out.mp4 --out-dir ./qa_out
python shared/tools/video_qa.py ./somebody_to_you_stacko_out.mp4
```
