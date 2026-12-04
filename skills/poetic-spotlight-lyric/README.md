<!-- [Modified by Gemini - 2026-12-04] Human Overview & Quick Start for Skill #03 (poetic-spotlight-lyric, 21 Lyric-Reactive Worlds + Song-First Flow) -->
# Skill #03 — Poetic Spotlight Lyric (`poetic-spotlight-lyric`)

> **One-take literary cinema lyric videos (`1080×1920`, `60 fps`, BT.709): supersampled Garamond Regular + Italic typography, moving golden candlelight spotlight sweeping rightward word-by-word, filigree hairline + ember tip, frosted glass reflection, 3D poetic echo, and 21 procedural A24 dark-luxury atmospheric worlds (13 universal lyric-reactive worlds + 8 classic winter/palace worlds) switching dynamically to match every lyric's situation and mood — 100% code-driven with zero coding UI.**

![Skill #03 — Poetic Spotlight Lyric Hero Preview](showcase/preview_hero.jpg)

---

## Skill Summary

| Field | Details |
| :--- | :--- |
| **Catalog ID** | **`#03`** |
| **Skill Slug (`SKILL.md` name)** | `poetic-spotlight-lyric` |
| **Claude Code Command** | `/gainmotion:poetic-spotlight-lyric` |
| **Contents** | Literary serif typography (Garamond Regular + Italic with italic overhang kerning), 4 emotional ink roles (`base`, `emphasis`, `heartache`, `whisper`), seamless Hermite-feathered moving golden spotlight + tapered filigree hairline + ember point, frosted vertical mirror reflection, 5-layer 3D receding poetic echo, critically damped 3D one-take steadicam camera rig, and **21 procedural A24 dark-luxury atmospheric worlds** (`13` universal lyric worlds in `poetic_bg_extended.py` + `8` classic winter/palace worlds in `poetic_bg.py`) supporting rapid `2.5–5.0 s` lyric-reactive scene transitions. |
| **Output** | Vertical **`1080×1920` · `60 fps` · H.264 BT.709 · AAC 192k** MP4 ([showcase video](showcase/merry_christmas_poetic_sample.mp4), `33.50 s`, `27.60 MB`), [6-panel hero preview](showcase/preview_hero.jpg), [2 fps contact sheet](showcase/qa_sheet_2fps.jpg), three 10 fps micro-strips, and [full QA report](showcase/QA_REPORT.md). |
| **Purpose** | Create romantic, film-grade one-take lyric reels without code/IDE chrome — ideal for ballads, forbidden-love storytelling, winter cinema edits, and poetic spoken-word shorts driven entirely by a portable JSON manifest. |
| **Engine / Platform** | **100% code-driven (zero paid GUI):** Python 3 + 3D Pinhole Homography (`OpenCV`) + `NumPy` Float32 Optical Bloom & Procedural Bokeh + `Pillow`/FreeType (`2.6×` supersampled serif) + `FFmpeg` BT.709. |

---

## Verified Showcase Metrics (*Bleachers — Merry Christmas, Please Don't Call*)

| Metric | Measured Result |
| :--- | :--- |
| **Resolution / FPS / Color** | `1080×1920` · `60/1 fps` · `yuv420p` · Full **BT.709** (`tv` range) |
| **Duration & A/V Sync** | `33.500000 s` video / `33.500000 s` audio (`0.000 ms` drift) |
| **Audio Codec & Loudness** *(numeric only)* | AAC `192k`, `44.1 kHz` stereo · Peak **`-2.4 dB`** · Mean **`-14.0 dB`** · Longest silence **`0.0 s`** |
| **10 fps Smoothness (`FULL` / `CENTER 50%`)** | `near_static`: **`0.00%`** / **`0.00%`** · `mean_diff`: `3.370` / `6.226` |
| **30 fps Smoothness (`FULL` / `CENTER 50%`)** | `mean_jerk`: **`0.738`** / `1.547` · `near_static`: `0.60%` / `0.50%` (fade-out tail only) |
| **Visual QA (`317` inspected tiles)** | **0 black flashes · 0 vertical spotlight seams · 0 box edges · 0 clipped words · 52/52 words verified** |

See **[`showcase/QA_REPORT.md`](showcase/QA_REPORT.md)** for full `ffprobe` dumps, micro-strips, and pre-render fixes.

---

## Reading Order

1. **[`SKILL.md`](SKILL.md)** — Executable AI agent contract, song-first intake & 5-phase pipeline, ink roles, and 21 atmospheric worlds (`13` universal lyric-reactive + `8` classic).
2. **[`references/MOTION_PHYSICS_CHEATSHEET.md`](references/MOTION_PHYSICS_CHEATSHEET.md)** — Self-contained steadicam physics, Hermite spotlight feathering, and anti-static QA cheatsheet.
3. **[`DEPENDENCIES_AND_STACK.md`](DEPENDENCIES_AND_STACK.md)** — Runtime dependencies, cross-OS literary serif font discovery, and supporting playbooks.
4. **[`FRAME_BY_FRAME_ANALYSIS.md`](FRAME_BY_FRAME_ANALYSIS.md)** — Optical palette, typographic geometry, camera framing math, and 8-world choreography.
5. **[`showcase/QA_REPORT.md`](showcase/QA_REPORT.md)** — Complete numeric & visual audit report.

---

## Quick Start (Reproducible on a Fresh Machine)

```bash
# 1. Install minimal Python dependencies (requires FFmpeg on PATH)
pip install -r skills/poetic-spotlight-lyric/engine/requirements.txt

# 2. Run the self-contained unit & genericity test suite
python skills/poetic-spotlight-lyric/engine/test_engine.py

# 3. Render fast preview stills from the included showcase manifest
python skills/poetic-spotlight-lyric/engine/render.py \
  --song skills/poetic-spotlight-lyric/engine/songs/merry_christmas_poetic.json \
  --preview 2.4 8.4 11.8 17.2 25.6 32.1 \
  --preview-dir ./tmp_poetic_previews

# 4. Render a full 1080x1920 60 fps BT.709 MP4 from your own manifest
python skills/poetic-spotlight-lyric/engine/render.py \
  --song skills/poetic-spotlight-lyric/engine/songs/template_song.json \
  --out ./my_poetic_lyric.mp4 \
  --workers 6
```
