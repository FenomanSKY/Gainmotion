<!-- [Modified by Gemini - 2026-12-02] Skill #01 Human Overview -->
# Skill #01 — Motion Text (`motion-text`)

> **VSCode 3D Kinetic Lyric Video Engine — 1080×1920 · 60 fps · BT.709 · 100% Code-Driven**

![Motion Text Hero Preview](showcase/preview_hero.jpg)

---

## Summary Card

| Field | Details |
| :--- | :--- |
| **Catalog ID** | **`#01`** |
| **Skill Slug** | `motion-text` (Claude Code slash command: `/gainmotion:motion-text`) |
| **Contents** | Poetic lyric-to-code JS/TS grammar, 3D Pinhole camera physics (continuous spring tracking + diagonal carriage-return swoop arc), crimson block cursor with 6-frame ghost trail, 3 dark cinematic IDE themes, 6 lyric-reactive visual effects, and automated visual/motion QA. |
| **Output** | Vertical **`1080×1920`, `60.00 fps`, H.264 `yuv420p` BT.709** MP4 ([`showcase/about_you_sample.mp4`](showcase/about_you_sample.mp4), 29.0s, 16.17 MB) + contact sheet (`2 fps`) + 3 transition micro-strips (`10 fps`) + [`showcase/QA_REPORT.md`](showcase/QA_REPORT.md). |
| **Purpose** | Turn any song excerpt and word-level timestamps into a cinematic 3D IDE lyric video for Reels, TikTok, or YouTube Shorts automatically from a single JSON manifest — zero manual keyframing and zero paid GUI editors. |
| **Platform / Stack** | Python 3 + 3D Pinhole Projection + OpenCV + NumPy Float32 Optical Bloom + Pillow/FreeType + FFmpeg (see [`DEPENDENCIES_AND_STACK.md`](DEPENDENCIES_AND_STACK.md)). |

---

## Measured Showcase Quality (`about_you_sample.mp4`)

| Metric | Value | Benchmark Target |
| :--- | :---: | :--- |
| Resolution & FPS | `1080×1920` · `60.00 fps` (`1,740` frames) | Constant 60 fps BT.709 |
| **10 fps `CENTER near_static`** | **`0.00%`** | `< 1.0%` (zero dead center frames) |
| **10 fps `FULL mean_diff`** | **`2.796`** | Matches 60 fps reference (`2.804`, ±0.3%) |
| **30 fps `CENTER mean_jerk`** | **`0.704`** | Smoother than reference (`0.753`) |
| Audio Peak / Silence | **`-1.1 dB`** peak · **`0.0 s`** silence | `<= -0.5 dB` peak (clipping-free) |

Visual proofs in [`showcase/`](showcase/):
- [`about_you_sample.mp4`](showcase/about_you_sample.mp4) — Final rendered 60 fps showcase
- [`preview_hero.jpg`](showcase/preview_hero.jpg) — 6 labeled hero moments
- [`qa_sheet_2fps.jpg`](showcase/qa_sheet_2fps.jpg) — Full 2 fps contact sheet (58 tiles)
- [`qa_strip_10fps_intro.jpg`](showcase/qa_strip_10fps_intro.jpg) — Opening typewriter + cursor trail + diagonal swoop
- [`qa_strip_10fps_transition.jpg`](showcase/qa_strip_10fps_transition.jpg) — IntelliSense autocomplete popup + glass mirror reflection
- [`qa_strip_10fps_climax.jpg`](showcase/qa_strip_10fps_climax.jpg) — 26-layer 3D echo tunnel + RMS golden bokeh orb + dramatic snap + grand pull-back

---

## Reading Order

1. **[`SKILL.md`](SKILL.md)** — Agent contract (5-phase workflow, code-poetry grammar, 6 effects, QA gates).
2. **[`references/MOTION_PHYSICS_CHEATSHEET.md`](references/MOTION_PHYSICS_CHEATSHEET.md)** — Self-contained camera overlapping & anti-static rules.
3. **[`DEPENDENCIES_AND_STACK.md`](DEPENDENCIES_AND_STACK.md)** — Complete rendering stack, libraries, fonts, and supporting skills inventory.
4. **[`FRAME_BY_FRAME_ANALYSIS.md`](FRAME_BY_FRAME_ANALYSIS.md)** — Full motion-editor breakdown of the reference look & kinematics.
5. **[`showcase/QA_REPORT.md`](showcase/QA_REPORT.md)** — Quantitative metrics and iterative engineering log.

---

## Quick Start

```bash
cd skills/motion-text/engine
pip install -r requirements.txt

# 1. Run standalone genericity & portability tests
python test_engine.py

# 2. Render fast preview stills of the showcase manifest
python render.py --song songs/about_you.json --preview 1.9 4.9 12.6 22.8 28.2 --out ./tmp_previews

# 3. Render full 60 fps vertical MP4
python render.py --song songs/about_you.json --out ./my_render.mp4

# 4. Run contact sheet & motion smoothness QA
python qa_tools.py ./my_render.mp4 --outdir ./qa_out
```

To animate your own song, copy [`engine/songs/template_song.json`](engine/songs/template_song.json) and follow [`SKILL.md`](SKILL.md).
