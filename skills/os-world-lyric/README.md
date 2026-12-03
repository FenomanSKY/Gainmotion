<!-- [Modified by Gemini - 2026-12-03] Human Overview & Quick Start for Gainmotion Skill #04 (os-world-lyric) -->
# Skill #04 — Interactive 3D OS World Lyric (`os-world-lyric`)

![Skill #04 — OS World Lyric Hero Preview](showcase/preview_hero.jpg)

> **A GPU-accelerated OpenGL 3.3 multi-app 3D OS world lyric engine — turning any song into a continuous 10-surface interactive journey across VS Code Dark+, iMessage, Apple Pages, Apple Notes, Spinning Vinyl + 40-bar RMS EQ, macOS Calendar, iOS Control Center Bento sliders, an editorial Kintsugi Poster, and an `11:11` iOS Lock Screen with 6× full-shutter motion blur.**

---

## Contents

- **Ten Interactive 3D OS Surfaces (`engine/materials.py`, `engine/scenes.py`):**
  1. **Print-Cover Title Card** (`title_card`) — Procedural etched solar-mountain print artwork (or custom cover), orbital starlight rings, sweeping glint sparkle, and editorial typography.
  2. **3D VS Code Dark+ Editor** (`vscode_3d`) — macOS traffic lights, project header, JS file tab, breadcrumbs, line gutter, authentic Dark+ syntax highlighting (`#569CD6`, `#DCDCAA`, `#4EC9B0`, `#CE9178`, `#C586C0`, `#F44747`), blinking caret, continuous caret-tracking camera, and live bottom lyric status row.
  3. **iMessage Dark Chat** (`imessage_chat`) — Typing indicator dots, incoming bubble → elastic outgoing glowing bubble with tail and delivery receipt, plus horizontal reply pan.
  4. **Apple Pages Stationery + 3D Petals** (`pages_document`) — Cream editorial paper, serif + underlined rose italic emphasis lines, copperplate botanical ornament, signature, and 22 depth-layered drifting 3D petals & sparkles.
  5. **Apple Notes Dark Mode** (`apple_notes`) — Status clock, golden `< Notes` / `Done`, ruled dark paper, bold word-synced typing with glowing golden caret, and personal sign-off.
  6. **Spinning Vinyl + 40-Bar Live EQ** (`vinyl_player`) — Specular-grooved rotating vinyl disc carrying the song's album art, 40-bar real-time RMS audio equalizer, scrub bar, and karaoke lyrics.
  7. **macOS Calendar + Perched Figure** (`calendar_card`) — Programmatic month grid for any `[year, month, day]`, rising event popup card (`✓ Yes / No / Maybe`), perched dangling-legs stick figure, and glowing shared match-cut star icon.
  8. **iOS Control Center Bento + Dual Live Sliders** (`control_center_bento`) — Screen-space locked star-icon match-cut from Calendar, Focus tile, mini Now Playing widget, lower karaoke bar, and **2 animated vertical iOS percentage sliders** driven by exact word cues.
  9. **Symbolic Editorial Poster** (`symbolic_poster`) — Giant 2-line condensed background typography, orbital rings, breathing 3D enamel heart with animated golden *kintsugi* stitches (customizable via `"materials"` PNG override), and a hand-holding figure pair.
  10. **iOS Lock Screen Outro** (`lock_screen_outro`) — Oversized slender clock (`11:11`), orbital rings, glowing italic climax lyric on exact vocal cue, frosted Now Playing pill with golden play button, perched sitting figure, and floating miniature heart.
- **OpenGL 3.3 GPU Perspective Compositor (`engine/compositor.py`):** Real-time 3D perspective vertex shader (`yaw/pitch/roll`, `z` parallax), 7 GPU transition shaders (`swipe`, `slash`, `lift`, `flash`, `match`, `dissolve`, `iris`), and a **6× subframe `180°` shutter resolve shader** (`--full-shutter`).
- **3-Arc Overlapping Camera Physics:** Every scene blends three overlapping camera arcs (`A`, `B`, `C` overlapping at ~72%) + continuous multi-frequency breathing + discrete glyph / continuous caret decoupling.
- **100% Data-Driven & Cross-OS Portable:** Single JSON manifest defines scene order, word timing, custom palettes, slider targets, cover art, and custom PNG material swaps; 11 typographic roles auto-discover native fonts across Windows, macOS, and Linux.

---

## Output & Verified Showcase Metrics

| Metric | Measured Result (`showcase/perfection_sample.mp4`) |
| :--- | :--- |
| **Showcase Video** | [`showcase/perfection_sample.mp4`](showcase/perfection_sample.mp4) (`25.16 MB`, `53.600 s`, 12 lines / 63 verified words) |
| **Resolution & FPS** | `1080×1080` (1:1 square; any even dimensions supported) · constant `60/1 fps` (`3,216` frames) |
| **Video & Color** | H.264 `yuv420p` · full **BT.709** (`color_space`, `color_transfer`, `color_primaries`) |
| **Audio** *(verified numerically)* | AAC stereo `44.1 kHz` · `193.6 kbps` · **`0 ms` A/V drift** · `0/0/0` sample offset (`0.9996–0.9998` WAV correlation) |
| **`video_qa.py`** | **`failed: []`** · peak `-2.6 dB` · mean `-15.7 dB` · longest silence **`0.00 s`** · longest freeze **`0.00 s`** · max shot `8.8 s` |
| **10 fps `near_static` (FULL / CENTER)** | **`0.00%` / `0.00%`** (`mean_diff 4.158 / 5.648`) |
| **30 fps `mean_jerk` (FULL / CENTER)** | **`0.230` / `0.449`** (exceptionally smooth 6× full-shutter motion) |
| **Visual QA Proofs** | [Hero Preview](showcase/preview_hero.jpg) · [10-Scene Sheet](showcase/preview_sheet_10scenes.jpg) · [2 fps Contact Sheet](showcase/qa_sheet_2fps.jpg) · [Intro Strip](showcase/qa_strip_10fps_intro.jpg) · [Transition & Match-Cut Strip](showcase/qa_strip_10fps_transition.jpg) · [Climax Strip](showcase/qa_strip_10fps_bestpart.jpg) · [QA Report](showcase/QA_REPORT.md) |

---

## Purpose

Solves the limitation of single-screen lyric videos by giving creators and AI coding agents a **fast, GPU-accelerated, world-building 3D OS cinematography engine** — letting a single song flow organically across code editors, messages, handwritten stationery, private notes, spinning vinyl decks, calendars, interactive sliders, symbolic posters, and lock screens without After Effects or manual keyframing.

---

## Reading Order

1. **[`SKILL.md`](SKILL.md)** — Complete AI agent execution contract & manifest specification.
2. **[`references/MOTION_PHYSICS_CHEATSHEET.md`](references/MOTION_PHYSICS_CHEATSHEET.md)** — Camera overlapping math, 6× shutter blur, and match-cut rules.
3. **[`DEPENDENCIES_AND_STACK.md`](DEPENDENCIES_AND_STACK.md)** — OpenGL 3.3 GPU stack, Python packages, and cross-OS font matrix.
4. **[`FRAME_BY_FRAME_ANALYSIS.md`](FRAME_BY_FRAME_ANALYSIS.md)** — Forensic 10-scene breakdown and semantic adaptation blueprint.
5. **[`showcase/QA_REPORT.md`](showcase/QA_REPORT.md)** — Full `ffprobe`, `video_qa.py`, motion smoothness, and visual inspection report.

---

## Quick Start

```bash
# 1. Install lightweight Python dependencies (OpenGL 3.3 driver + FFmpeg required)
pip install -r skills/os-world-lyric/engine/requirements.txt

# 2. Run the self-contained 3-test suite (fonts, showcase portability, & synthetic 2nd-song GPU MP4 render)
python skills/os-world-lyric/engine/test_engine.py

# 3. Render 10-scene preview stills from the included Perfection manifest
python skills/os-world-lyric/engine/render.py \
  skills/os-world-lyric/engine/songs/perfection.json \
  --previews ./tmp_previews

# 4. Render a full 1080x1080 60 fps BT.709 MP4 with 6x full-shutter motion blur
python skills/os-world-lyric/engine/render.py \
  skills/os-world-lyric/engine/songs/perfection.json \
  --output ./perfection_rendered.mp4 \
  --width 1080 --height 1080 --fps 60 --full-shutter
```

*(To build your own song, duplicate [`engine/songs/template_song.json`](engine/songs/template_song.json) and extract RMS/words via `shared/tools/extract_audio_features.py`.)*
