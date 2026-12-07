<!-- [Modified by Gemini - 2026-12-08] Human Overview for Gainmotion Skill #12 (scrapbook-voyage-edit, Category: Preset Edit) -->
# Skill #12 — 3D Scrapbook Voyage One-Take Preset Edit (`scrapbook-voyage-edit`)

> **Category 2 — `Preset Edit` (`preset-edit`) · High-tempo OpenGL 3.3 GPU 5-world punk-zine scrapbook voyage one-take preset (`4× MSAA`, adaptive `3×–7×` Float16 shutter blur, `16` rapid beats, camera-locked ending lyrics, `1920×1080 @ 60 fps` BT.709, `0.0 ms` drift) — ships with its pre-choreographed default soundtrack bundled so dropping in 6 portraits immediately produces a beat-locked film.**

![Gainmotion Skill #12 — 3D Scrapbook Voyage One-Take Preset Edit Showcase](showcase/preview_hero.jpg)

---

## Contents

- **Pre-Bundled Choreographed Default Soundtrack (Ready Out of the Box):** Ships with the exact `44.500 s` lossless soundtrack (`engine/audio/somebody_to_you_44p5s.flac`) and pre-extracted 60 fps RMS curve (`engine/audio/voyage_audio_features_60fps.json`) already linked in `engine/songs/default_voyage.json`. Keeping this default song preserves every beat whip, live-ink stroke, chorus explosion, and ending lockup without manual re-timing.
- **5 Contrasting Tactile Punk-Zine Collage Worlds (100% Continuous One-Take, Zero Hard Cuts):**
  1. **Warm Craft Desk (`0.00–8.25 s`):** Live-ink love letter (`u_reveal_x`) written stroke-by-stroke by a moving fountain pen → origami airplane launch → torn-paper portal bursting open into Polaroid #1.
  2. **Cobalt Aviation Blueprint Sky (`8.25–16.85 s`):** Blazing whip up-right into torn-paper clouds, face-safe airplane lane, postage stamp & giant gold `PHOTOGRAPH`, culminating in a `-10°` Dutch-roll airplane cloud dive (`MORE THAN THAT!`).
  3. **Deep Indigo Nautical Chart Ocean (`16.85–24.85 s`):** Vertical plunge into layered paper waves, heart-sail boat, striped collage lighthouse sweeping a golden light cone, and a `-11°` Dutch-roll gravity drop (`I'M FALLING!`).
  4. **Terracotta Sunset Pop-Up City (`24.85–33.05 s`):** 2-tier pop-up zine skyline with glowing windows, hanging festival string lights, patchwork hot-air balloon, and an ultra-fast `1.95 s` **`OH! OH! OH! NOW!`** typographic explosion.
  5. **Golden Velvet 3D Cutout Stage & Camera-Locked Finale (`33.05–44.50 s`):** Velvet curtains, chandelier, checkered floor, and optional RGBA 3D subject cutout layered in front of giant gold `WANNA BE` → hinged Air-Mail envelope flipping open (`0°→176°`) with `DELIVERED` rubber stamp → `7×` motion-blur hyper-whip recap & Grand Crane Pull-Out with **Layer 7 camera-locked foreground lyrics** (`ALL I / WANNA BE,` → `YEAH ALL I / EVER WANNA BE!` → `IS SOMEBODY / TO YOU!`) over a spotlight-dimmed 5-world collage wall.
- **Anti-Slideshow 50% Story Balance:** `8` of `16` beats are pure creative storytelling moments (zero photo spam), paired with `6` curated portrait cards (`polaroid`, `postage_stamp`, `magazine_torn`) + `1` optional 3D vinyl cutout sticker (or built-in procedural travel-poster fallback cards when `photos_dir` is omitted).
- **100% Portable Cross-OS GPU Engine:** Python 3 + OpenGL 3.3 Core (`moderngl`) + 11-role cross-OS font auto-discovery (Windows/macOS/Linux) + automated 10-gate QA (`qa_tools.py`) + self-contained unit & CLI test suite (`test_engine.py`).

---

## Output

- **Showcase Sample:** [`showcase/scrapbook_voyage_sample.mp4`](showcase/scrapbook_voyage_sample.mp4) (`1920×1080`, `60/1 fps` CFR, `2,670` frames, `44.500 s`, `24.06 MB` GitHub-optimized 2-pass H.264 `yuv420p` full `BT.709`, AAC `192k` `44.1 kHz` stereo, **`0.0 ms` A/V drift**).
- **Verified QA Proofs:**
  - [`showcase/preview_hero.jpg`](showcase/preview_hero.jpg) — 8-panel showcase hero gallery spanning all 5 worlds & the camera-locked finale.
  - [`showcase/qa_sheet_2fps.jpg`](showcase/qa_sheet_2fps.jpg) — Full 2 fps overview contact sheet (`44.50 s`).
  - [`showcase/qa_strip_10fps_transitions.jpg`](showcase/qa_strip_10fps_transitions.jpg) — Three 10 fps zero-cut whip-transition micro-strips.
  - [`showcase/qa_ending_37s_to_44p5s.jpg`](showcase/qa_ending_37s_to_44p5s.jpg) — 16-frame ending proof directly from the final MP4 confirming razor-sharp camera-locked lyrics during the `7×` hyper-whip & Grand Crane Pull-Out.
  - [`showcase/QA_REPORT.md`](showcase/QA_REPORT.md) & [`showcase/qa_metrics.json`](showcase/qa_metrics.json) — Full `10/10` gates PASS, `video_qa.py` **`failed: []`**, `0.00%` near-static center, `82.76%` active motion, `flow30 p90: 13.979`, `mean_jerk_30fps: 0.535`. *(Audio loudness, silence, and sync verified numerically; AI agents cannot physically hear audio.)*

---

## Purpose

Turns any `1–6+` subject portraits (+ optional transparent cutout PNG) into a fast-paced, emotional, handmade-feeling 16:9 travel-story scrapbook reel in one command — complete with its pre-choreographed soundtrack, zero paid GUI editors (no After Effects / CapCut / Alight Motion XML templates), zero watermarks, and zero slideshow monotony.

---

## Reading Order

1. **[`SKILL.md`](SKILL.md)** — Executable agent contract, Phase 0 template-first intake (bundled default song lock), 5-world 16-beat map, and hard QA gates.
2. **[`references/MOTION_PHYSICS_CHEATSHEET.md`](references/MOTION_PHYSICS_CHEATSHEET.md)** — `C¹` PCHIP roller-coaster whips, adaptive `3×–7×` shutter blur, Layer 7 camera-locked ending lyrics, and Z-hinged flap anti-clipping.
3. **[`DEPENDENCIES_AND_STACK.md`](DEPENDENCIES_AND_STACK.md)** — OpenGL 3.3 GPU stack, Python packages, cross-OS 11-role font discovery, and FFmpeg BT.709 contract.
4. **[`FRAME_BY_FRAME_ANALYSIS.md`](FRAME_BY_FRAME_ANALYSIS.md)** — World coordinates, 16-beat timeline, typography palette, and telemetry targets.
5. **[`showcase/QA_REPORT.md`](showcase/QA_REPORT.md)** — Complete numeric and visual verification log.

---

## Quick Start

```bash
# 1. Install dependencies (Python 3.10+ & FFmpeg on PATH required)
pip install -r skills/scrapbook-voyage-edit/engine/requirements.txt

# 2. Verify portability, bundled default soundtrack & GPU rendering (0 external photos needed)
python -I -B skills/scrapbook-voyage-edit/engine/test_engine.py

# 3. Render 16-beat previews with your own photos folder (uses bundled default song automatically!)
python -I -B skills/scrapbook-voyage-edit/engine/render.py \
  --photos-dir ./my_photos \
  --previews-only --preview-dir ./tmp_previews

# 4. Render full 60 fps 1920x1080 BT.709 MP4 (uses bundled default song automatically!)
python -I -B skills/scrapbook-voyage-edit/engine/render.py \
  --photos-dir ./my_photos \
  --out ./my_scrapbook_voyage_60fps.mp4

# 5. Run automated 10-gate QA & visual proof sheets
python -I -B skills/scrapbook-voyage-edit/engine/qa_tools.py \
  --video ./my_scrapbook_voyage_60fps.mp4 --out-dir ./qa_out
python shared/tools/video_qa.py ./my_scrapbook_voyage_60fps.mp4
```
