<!-- [Modified by Gemini - 2026-12-03] Skill #02 Human Overview -->
# Skill #02 — VS Code OLED Lyric (`vscode-oled-lyric`)

> **Authentic 3D Macro-OLED VS Code Kinetic Lyric Engine — 1080×1920 · 60 / 120 fps · BT.709 · 100% Code-Driven**

![VS Code OLED Lyric Hero Preview](showcase/preview_hero.jpg)

---

## Summary Card

| Field | Details |
| :--- | :--- |
| **Catalog ID** | **`#02`** |
| **Skill Slug** | `vscode-oled-lyric` (Claude Code slash command: `/gainmotion:vscode-oled-lyric`) |
| **Contents** | Authentic HiDPI VS Code UI chrome (title bar, language tabs, breadcrumbs, gutter, Git diff bar, indent guides), surface-bound vertical RGB OLED sub-pixel phosphor grid, real-time vertical mirror floor reflection, color-reactive glowing vertical caret + white-hot glyph flash, analytical tilted-plane shallow DOF, 6 micro-IDE lyric-reactive effects (auto-close pairs, red squiggly underlines, 3-item IntelliSense autocomplete, symbol occurrence highlights, inlay hint pills, Integrated Terminal outro), and Additive Keyframe Overlapping 3D camera rig. |
| **Output** | Vertical **`1080×1920`, `60.00 fps`, H.264 `yuv420p` BT.709** MP4 ([`showcase/shape_of_my_heart_sample.mp4`](showcase/shape_of_my_heart_sample.mp4), 40.95s, 25.21 MB) + [hero preview](showcase/preview_hero.jpg) + 2 fps contact sheet + 3 transition micro-strips (`10 fps`) + [`showcase/QA_REPORT.md`](showcase/QA_REPORT.md). |
| **Purpose** | Recreate viral macro-filmed VS Code coding lyric edits on OLED displays — complete with IDE popups, red error squiggles, glass floor reflections, and terminal logs — purely from a portable JSON manifest with zero paid GUI editors or GPU driver compilation. |
| **Platform / Stack** | Python 3 + Pillow/FreeType + OpenCV C++ AVX2 3D Homography & Analytical DOF + NumPy + FFmpeg (see [`DEPENDENCIES_AND_STACK.md`](DEPENDENCIES_AND_STACK.md)). |

---

## Measured Showcase Quality (`shape_of_my_heart_sample.mp4`)

> **Audio Verification Note:** Audio metrics below are measured numerically via `video_qa.py` and `ffprobe`; human listening verification is recommended for final creative sign-off.

| Metric | Value | Benchmark Target |
| :--- | :---: | :--- |
| Resolution & FPS | `1080×1920` · `60.00 fps` (`2,457` frames) | Constant 60 fps BT.709 |
| Video / Audio Sync | `40.950 s` / `40.950 s` (`0.000 ms` drift) | Exact sync |
| **`video_qa.py` Status** | **`failed: []` (100% PASS)** | Zero failed gates |
| **10 fps `CENTER near_static`** | **`0.00%`** | `< 1.0%` (zero dead center frames) |
| **30 fps `CENTER near_static`** | **`0.00%`** | `< 1.0%` (continuous momentum) |
| **30 fps `FULL mean_jerk`** | **`1.146`** | Matches 120 fps reference (`1.103`) |
| Audio Peak / Silence / Stillness | **`-0.9 dB`** peak · **`0.05 s`** silence · **`0.0 s`** still | `<= -0.5 dB` peak · `<= 1.0 s` silence |

Visual proofs in [`showcase/`](showcase/):
- [`shape_of_my_heart_sample.mp4`](showcase/shape_of_my_heart_sample.mp4) — Final rendered 60 fps showcase (40.95s, Rust `shape_of_my_heart.rs`)
- [`preview_hero.jpg`](showcase/preview_hero.jpg) — 5 labeled hero moments (macro reflection, crimson squiggle, IntelliSense popup, stanza pull-back, Integrated Terminal outro)
- [`qa_sheet_2fps.jpg`](showcase/qa_sheet_2fps.jpg) — Full 2 fps contact sheet (82 tiles)
- [`qa_strip_10fps_intro.jpg`](showcase/qa_strip_10fps_intro.jpg) — Opening dive-in from VS Code tabs & breadcrumbs into macro typing + reflection
- [`qa_strip_10fps_transition.jpg`](showcase/qa_strip_10fps_transition.jpg) — Crimson danger red squiggle + 3-item IntelliSense hover switch
- [`qa_strip_10fps_climax.jpg`](showcase/qa_strip_10fps_climax.jpg) — Stanza pull-back overview + closing `}` + Integrated Terminal outro

---

## Reading Order

1. **[`SKILL.md`](SKILL.md)** — Agent contract (5-phase workflow, lyric-to-code grammar, 6 micro-IDE events, QA gates).
2. **[`references/MOTION_PHYSICS_CHEATSHEET.md`](references/MOTION_PHYSICS_CHEATSHEET.md)** — Self-contained camera overlapping & anti-static rules.
3. **[`DEPENDENCIES_AND_STACK.md`](DEPENDENCIES_AND_STACK.md)** — Complete rendering stack, libraries, cross-platform fonts, and supporting skills inventory.
4. **[`FRAME_BY_FRAME_ANALYSIS.md`](FRAME_BY_FRAME_ANALYSIS.md)** — Full motion-editor breakdown of the 120 fps reference look & kinematics.
5. **[`showcase/QA_REPORT.md`](showcase/QA_REPORT.md)** — Quantitative metrics, visual audit log, and standalone smoke-test proof.

---

## Quick Start

```bash
cd skills/vscode-oled-lyric/engine
pip install -r requirements.txt

# 1. Run standalone unit & 2.5s TypeScript smoke test suite
python test_engine.py

# 2. Render fast preview stills of the showcase manifest
python renderer.py --config songs/shape_of_my_heart.json \
  --preview-times 2.4,14.8,17.95,20.88,40.5 \
  --preview-dir ./tmp_previews

# 3. Render full 60 fps (or --fps 120) vertical MP4
python renderer.py --config songs/shape_of_my_heart.json \
  --output ./my_render.mp4 --fps 60 --workers 4

# 4. Run contact sheet, 10 fps micro-strips, and FULL+CENTER motion QA
python qa_tools.py ./my_render.mp4 --outdir ./qa_out
```

To animate your own song in Rust, TypeScript, Python, or Go, copy [`engine/songs/template_song.json`](engine/songs/template_song.json) and follow [`SKILL.md`](SKILL.md).
