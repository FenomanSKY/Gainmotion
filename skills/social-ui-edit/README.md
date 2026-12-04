<!-- [Modified by Gemini - 2026-12-04] Human Overview & Quick Start for Gainmotion Skill #05 (social-ui-edit) -->
# Skill #05 — Social-UI & Portrait Preset Edit (`social-ui-edit`)

![Skill #05 — Social-UI & Portrait Preset Edit Hero Preview](showcase/preview_hero.jpg)

> **Category: `Preset Edit` (`preset-edit`) — A GPU-accelerated OpenGL 3.3 viral social-UI & portrait edit preset engine turning photos and/or short video clips of any subject into a high-energy 60 fps montage across iOS SMS, 3D Glass Clock with subject depth cutout, 2-stage Cinema Letterbox spinning CD-R, 4-strip Spotlight Collage, IG 2-Up Carousel, WhatsApp Dark Status rail, IG Stories swipe, frameless 3×3 iOS Photos Library with isolated 1-tile column reels, and full-bleed Color/B&W editorial finales — driven by 38 frame-sampled transition curves.**

---

## Contents

- **Eleven Phone/Social-UI & Editorial Templates (`engine/scenes.py`, `engine/manual.py`, `engine/reference_scene.py`):**
  1. **iOS SMS + Photo Attachment (`sms`)** — Incoming green bubbles (`#26C35E`), photo bubble pan with cool sky flare, `< 5` back pill, avatar header, and bottom SMS input bar.
  2. **3D Glass Clock + Depth Cutout (`clock`)** — Oversized beveled translucent `23 / 02..05` numerals layered *behind* the subject's RGBA cutout matte, twilight amber/indigo bokeh, beat-swapping tilted PiP frame, and `LIVE` comment card.
  3. **Cinema Letterbox Spinning CD-R (`disc`)** — 2-stage cinema aperture (`0 → 50 px → 116 px → 0 px`), procedural `1100×1100` brushed-aluminum 700 MB CD-R with rainbow diffraction & Sharpie marker, pinned `Lyrics` & `photo.jpg / 23×23px / artist-` desk columns, iMessage blue/white bubbles, and circular live video reveal.
  4. **Full-Bleed Portrait Punch (`portrait`)** — Continuous live video bridge bursting out of the CD-R reveal.
  5. **4-Strip Spotlight Collage (`collage`)** — Four vertical photo strips sliding behind a shrinking circular live spotlight, dark lyric pill, and floating media controls.
  6. **Instagram 2-Up Carousel (`feed`)** — Edge-on 3D perspective card landing (`land_yaw: -68°`), seamless 1→2 split carousel, wiping cursive signature, heart & engagement row, and blue page indicator.
  7. **WhatsApp Dark Status Rail (`status`)** — `#11191D` dark theme, horizontal sliding Status card track with colored avatar rings, `Create Status`, `Channel` live lyric preview, `Explore` pill, and bottom nav bar.
  8. **Instagram Stories Swipe (`story`)** — Seamless `status_zoom` continuity expanding the last Status card directly into full-screen Stories with progress bars, audio subtitle, horizontal Story #2 swipe, and dark lyric capsule.
  9. **Frameless 3×3 iOS Photos Library (`library`)** — Blurred backdrop transitioning into a clean 3×3 portrait grid with **4 isolated 1-tile vertical column reels** (`ease_out_expo`, GL screen-space scissor with `0 px` drift on non-target columns) and progressive word-by-word description reveal.
  10. **Full-Bleed Color & B&W Editorial (`editorial`)** — 100% full-bleed warm-graded color video (`S09`) and high-contrast monochrome B&W climax (`S17+18`) with drifting lens glow, custom artist badge, serif/italic title, and wiping outro credit.
  11. **Standalone Dark Outro (`outro`)** — Optional clean credit wipe for custom timelines.
- **OpenGL 3.3 GPU Pipeline (`engine/graphics.py`, `engine/transitions.py`, `engine/media.py`):**
  - GLSL 330 `page-peel` (inverse orthographic cylinder wrap) and `iris-spin` fullscreen transition shaders.
  - GLSL `warmGrade` blue/violet stage-spill neutralizer + amber skin lift.
  - Native mixed media: JPG/PNG/WebP stills + frame-accurate H.264 MP4 / VP9 WebM clips (`start_sec`, `speed`, `loop`, `pingpong`, sub-frame blend).
  - **4× subframe `180°` shutter resolve** (`RESOLVE` shader) for cinematic smoothness without camera-shake jitter.
- **100% Data-Driven & Cross-OS Portable:** Single JSON preset manifest (`engine/songs/template_edit.json`) includes all 38 measured transition curves (`T01–T38`), `cinema_bars`, and `reel_starts30`; 9 typographic roles auto-discover native fonts across Windows, macOS, and Linux.

---

## Output & Verified Showcase Metrics

| Metric | Measured Result (`showcase/somebody_to_you_sample.mp4`) |
| :--- | :--- |
| **Showcase Video** | [`showcase/somebody_to_you_sample.mp4`](showcase/somebody_to_you_sample.mp4) (`19.82 MiB` / `20.78 MB`, `30.200 s`, 18 shots across 2 cycles + climax) |
| **Resolution & FPS** | `1440×1080` (4:3 preset canvas; any even dimensions supported) · constant `60/1 fps` (`1,812` frames) |
| **Video & Color** | H.264 `yuv420p` · full **BT.709** (`color_space`, `color_transfer`, `color_primaries`) |
| **Audio** *(verified numerically)* | AAC stereo `44.1 kHz` · `192.5 kbps` · **`0.0 ms` A/V drift** · peak `-2.6 dB` · mean `-18.2 dB` |
| **`video_qa.py`** | **`failed: []`** · longest silence **`0.25 s`** · longest still **`0.50 s`** · max shot **`2.20 s`** |
| **Native 1,812-Frame Audit** | `luma 42.06–221.82` · `last_luma 132.23` · **`0` black frames** (`<10`) · **`0` clipped white frames** (`>242`) |
| **Feature Verification** | **`8/8`** live video slots verified non-frozen · **`38/38`** transition curves verified · **`2/2`** 2-stage cinema letterbox cycles (`50 px` & `116 px`) · **`4/4`** isolated 1-tile Library column reels (`0 px` neighbor shift) · **`100%`** full-bleed editorial (`0` checkerboard) |
| **Visual QA Proofs** | [Hero Preview](showcase/preview_hero.jpg) · [2 fps Contact Sheet](showcase/qa_sheet_2fps.jpg) · [Intro Strip](showcase/qa_strip_10fps_intro.jpg) · [Transition Strip](showcase/qa_strip_10fps_transition.jpg) · [Climax Strip](showcase/qa_strip_10fps_bestpart.jpg) · [QA Report](showcase/QA_REPORT.md) |

---

## Purpose

Launches Gainmotion's **Category 2 (`Preset Edit`)** line — giving creators and AI coding agents a reusable, code-driven **portrait & social-UI video preset engine** where swapping a subject's photos, short video clips, handle, and audio track produces a ready-to-post 60 fps viral edit without After Effects, Alight Motion, or CapCut templates.

---

## Reading Order

1. **[`SKILL.md`](SKILL.md)** — Complete AI agent execution contract, 11 templates, and craft/QA gates.
2. **[`references/MOTION_PHYSICS_CHEATSHEET.md`](references/MOTION_PHYSICS_CHEATSHEET.md)** — 38 curves, 2-stage cinema aperture, GL scissor reels, and anti-jitter math.
3. **[`DEPENDENCIES_AND_STACK.md`](DEPENDENCIES_AND_STACK.md)** — OpenGL 3.3 stack, Python dependencies, 9-role font matrix, and ORMBG cutout tips.
4. **[`FRAME_BY_FRAME_ANALYSIS.md`](FRAME_BY_FRAME_ANALYSIS.md)** — Forensic 907-frame 30 fps shot & transition breakdown (`S01–S18`, `T01–T38`).
5. **[`showcase/QA_REPORT.md`](showcase/QA_REPORT.md)** — Complete `ffprobe`, `video_qa.py`, native audit, and visual inspection evidence.

---

## Quick Start

```bash
# 1. Install lightweight Python dependencies (OpenGL 3.3 driver + FFmpeg required)
pip install -r skills/social-ui-edit/engine/requirements.txt

# 2. Run the self-contained 4-suite test (fonts, 10 templates, JPG/MP4/WebM slots, ref4-film v4 reels & cinema bars)
python -I -B skills/social-ui-edit/engine/test_engine.py

# 3. Customize your own edit from the starter preset template
cp skills/social-ui-edit/engine/songs/template_edit.json ./my_edit.json
# Populate ./media (p01..p12 JPG/PNG + optional v01..v05 MP4/WebM + optional p04_cutout.png) and ./audio.wav

# 4. Inspect fast preview frames before full render
python skills/social-ui-edit/engine/render.py ./my_edit.json \
  --preview --only-frames 0.0 1.18 2.80 6.45 9.15 13.85 28.90 --frames-dir ./tmp_previews

# 5. Render the full 1440x1080 60 fps BT.709 H.264/AAC MP4
python skills/social-ui-edit/engine/render.py ./my_edit.json \
  --output ./my_edit_60fps.mp4
```
