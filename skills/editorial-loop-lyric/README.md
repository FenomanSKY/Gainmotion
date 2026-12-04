<!-- [Modified by Gemini - 2026-12-05] Gainmotion Skill #09 (editorial-loop-lyric) — Human Overview README -->
# Skill #09 — Theatrical Editorial Kinetic Loop (`editorial-loop-lyric`)

> **Category:** `Motion Text` (`motion-text`) · **Skill ID:** `#09` · **Auto-Theme:** `6` Code-Only Concept Worlds *(Zero AI Image Generation)* · **Engine:** Python 3 + OpenGL 3.3 (`ModernGL`) + GLSL 330 + FFmpeg

![Gainmotion Skill #09 — Auto-Theme 7-Act Theatrical Editorial Loop Preview](showcase/preview_hero.jpg)

---

## Six Auto-Theme Code-Only Concept Worlds (Zero Concept Clashes)

With `"theme_mode": "auto"` enabled by default, the engine reads your song's lyrics and automatically selects one of **6 cohesive, 100% code-drawn visual worlds** — adapting the color palette, Act 3A corridor architecture, Act 3B portal facade + animated emblem, and Act 6 3D vortex props without generating or downloading a single image:

![Gainmotion Skill #09 — 6 Auto-Theme Code-Only Concept Worlds](showcase/six_worlds_showcase.jpg)

| # | Concept World ID | Act 3A Corridor (`100% Code`) | Act 3B Portal & Animated Emblem | Act 6 3D Vortex Props (`3-Level DoF`) |
| :-: | :--- | :--- | :--- | :--- |
| **1** | `golden_romance_youth` | `playground_arches` *(sunlit golden arches + volumetric beams + swaying swing)* | `sunburst_pavilion` + `sunburst_heart` | `love_letter_polaroid` *(Wax-Sealed Love Letter + Framed Polaroid)* |
| **2** | `haunted_noir_winter` | `nested_halls` *(4 nested olive-gold architectural frames)* | `gothic_colonnade` + `cross_window` | `ticket_stub` *(perforated vintage diagonal-striped ticket)* |
| **3** | `celestial_midnight_dream` | `astrolabe_rings` *(counter-rotating celestial rings + compass ticks)* | `lunar_observatory` + `crescent_star` | `celestial_card` *(midnight constellation tarot card)* |
| **4** | `nostalgic_analog_memory` | `cinema_aperture` *(depth-looping 35mm film-gate sprocket frames)* | `sunburst_pavilion` + `vinyl_sun` | `cassette_tape` *(analog audio cassette with twin spools)* |
| **5** | `heartbreak_crimson_rain` | `rain_blinds` *(receding window mullions + diagonal rain streaks)* | `gothic_colonnade` + `broken_prism` | `hourglass_prism` *(geometric glass hourglass & crimson prism)* |
| **6** | `neon_cyber_pulse` | `prism_tunnel` *(counter-rotating octagonal neon prism tunnel)* | `lunar_observatory` + `diamond_core` | `neon_pass` *(glowing soundwave VIP access pass)* |

---

## Contents

- **7-Act Theatrical Seamless Loop:**
  1. **Act 1 (`orbital_opener`)** — Shared orbital loop arc (`phase = 0.0`), staggered bold headline + accent subline, dual silk ribbons on longer tracks, anticipation pullback & horizontal whip-pan bridge.
  2. **Act 2 (`serif_card_flip`)** — Brush calligraphy lead + editorial serif typography → continuous `-106°` dark-to-light card flip with diagonal perspective word → 6 flying striped kinetic bars + rising architectural monolith.
  3. **Act 3 (`corridor_portal`)** — Concept-matched architectural corridor → vertical crane handoff into portal facade + animated emblem → GPU `gl_FragCoord` `-10°` slanted shutter close + living breath bridge.
  4. **Act 4 (`stacked_monument`)** — Auto-fitted 6-line condensed vertical monument + `3.2×` drifting ghost echoes + twin diagonal ribbon slashes → organic warm GPU film burn revealing handwritten bridge word.
  5. **Act 5 (`ribbon_calligraphy`)** — Multi-axis pen-follower write-on calligraphy + 3 luminous RMS-reactive 3D Z-woven ribbons → crisp `55 ms` snap zoom-out (`1.13 → 0.43`) + subtle corner whisper.
  6. **Act 6 (`vortex_3d_props`)** — True OpenGL 3D perspective vortex (`FOV 46°`) of 38 code-only props across 3 optical depth-of-field levels (`sharp`, `mid-blur`, `bokeh`) + orbital 3D camera surges at `zoom_pulses[]`.
  7. **Act 7 (`loop_outro`)** — Smooth vortex dissolve directly back into the exact Act 1 orbital arc (`arc_phase == 0.0` at `t == duration_s`) for infinite seamless looping.
- **Anti-Stiffness Duration-Adaptive Choreography:** Automatically scales camera sweeps, silk guide ribbons, ghost parallax, and breath bridges for both brisk `~30 s` edits and spacious `~45 s` ballads — zero frozen holds and silky low jerk (`0.740`).
- **Guaranteed Zero-Clip Auto-Fit Typography:** Measures exact pixel bounds (`measure_glyph_span`) and scales safely inside peak camera zoom across all 7 cross-OS typography roles.
- **Float16 HDR OpenGL 3.3 Post Pipeline:** `4×–8×` Gaussian-weighted subframe shutter blur, quarter-res multi-pass bloom, smooth directional light-veil atmosphere (zero bokeh clutter), and optional `posterize_fps` step mode.

---

## Output (Verified Showcase)

| Spec | Showcase ([`eighteen_editorial_loop_sample.mp4`](showcase/eighteen_editorial_loop_sample.mp4)) |
| :--- | :--- |
| **Resolution & Aspect** | `1440 × 1080` (`4:3` editorial default; supports any even `[width, height]`) |
| **Frame Rate & Duration** | Constant `60/1 fps` (`2,700` frames, `45.00 s`, `21.64 MB`) |
| **Video & Color** | H.264 `yuv420p`, full **BT.709** (`bt709 / bt709 / bt709`) |
| **Audio & Sync*** | AAC `194.6k` `44.1 kHz` stereo, **`0.0 ms` drift**, peak `-2.5 dB`, `0.0 s` silence |
| **Auto-Theme Mode** | `"theme_mode": "auto"` *(zero manual theme — auto-detected `golden_romance_youth`)* |
| **Optical Flow & Smoothness** | `pct_slow_flow < 1.5`: **`31.13%`** · **`mean_jerk30_full: 0.740`** · `10fps near_static: 2.67%` |
| **Automated QA (`10 / 10 PASS`)** | `video_qa.py`: **`failed: []`** (`still 0.50 s`, `shot 11.0 s`) · Full audit in [`showcase/QA_REPORT.md`](showcase/QA_REPORT.md) |
| **QA Visual Proofs** | [`preview_hero.jpg`](showcase/preview_hero.jpg) · [`six_worlds_showcase.jpg`](showcase/six_worlds_showcase.jpg) · [`qa_sheet_2fps.jpg`](showcase/qa_sheet_2fps.jpg) · [`qa_strip_10fps_cardflip.jpg`](showcase/qa_strip_10fps_cardflip.jpg) · [`qa_strip_10fps_corridor_portal.jpg`](showcase/qa_strip_10fps_corridor_portal.jpg) · [`qa_strip_10fps_ribbons_vortex.jpg`](showcase/qa_strip_10fps_ribbons_vortex.jpg) |

*\*Audio verified numerically via `ffprobe` and `shared/tools/video_qa.py`. Human listening verification is recommended when authoring new tracks.*

---

## Purpose

Produce theatrical, 7-act After Effects / Alight Motion-grade seamless kinetic lyric loops **100% from a portable JSON manifest on GPU** — where switching songs automatically adapts the entire architectural world, color palette, animated emblem, and 3D vortex props strictly from code with zero AI image generation, zero concept clashes, and zero stiffness on longer lyric holds.

---

## Reading Order

1. **This file (`README.md`)** — Overview, 6 auto-theme concept worlds, verified metrics, and quick start.
2. **[`SKILL.md`](SKILL.md)** — Executable AI agent workflow (Phase 0 Song-First intake through Phase 5 QA gates).
3. **[`references/MOTION_PHYSICS_CHEATSHEET.md`](references/MOTION_PHYSICS_CHEATSHEET.md)** — C² quintic curves, `is_long` anti-stiffness rules, RMS smoothing, OpenGL guardrails, and QA thresholds.
4. **[`DEPENDENCIES_AND_STACK.md`](DEPENDENCIES_AND_STACK.md)** — OpenGL 3.3 stack, Python dependencies, and 7-role cross-OS font matrix.
5. **[`FRAME_BY_FRAME_ANALYSIS.md`](FRAME_BY_FRAME_ANALYSIS.md)** — Complete 7-act grammar and 6-world HEX palette & asset map.

---

## Quick Start

```bash
# 1. Install Python dependencies (FFmpeg + FFprobe must be on PATH)
pip install -r skills/editorial-loop-lyric/engine/requirements.txt

# 2. Run the self-contained 5-suite unit & GPU smoke test (zero external media)
python -I -B skills/editorial-loop-lyric/engine/test_engine.py

# 3. Render fast keyframe preview stills before full encode (mandatory visual gate)
python -I -B skills/editorial-loop-lyric/engine/render.py \
  --manifest skills/editorial-loop-lyric/engine/songs/template_editorial_loop.json \
  --previews ./tmp_previews_editorial \
  --previews-only

# 4. Render a full 60 fps BT.709 MP4 (auto-theme resolves from lyrics automatically)
python -I -B skills/editorial-loop-lyric/engine/render.py \
  --manifest ./my_song_editorial.json \
  --out ./my_song_editorial_60fps.mp4

# 5. Run full automated QA, 2 fps sheet, 10 fps transition strips & 6-worlds proof
python -I -B skills/editorial-loop-lyric/engine/qa_tools.py \
  --video ./my_song_editorial_60fps.mp4 \
  --out-json ./qa_out/metrics.json \
  --sheet-2fps ./qa_out/qa_sheet_2fps.jpg \
  --strips-dir ./qa_out \
  --hero-out ./qa_out/preview_hero.jpg
python shared/tools/video_qa.py ./my_song_editorial_60fps.mp4
```
