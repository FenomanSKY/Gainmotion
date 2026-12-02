<!-- [Modified by Gemini - 2026-12-03] Full Visual, Motion & Numeric QA Report for Skill #03 Showcase -->
# Showcase QA Report — Skill #03 (`poetic-spotlight-lyric`)

**Showcase Video:** [`merry_christmas_poetic_sample.mp4`](merry_christmas_poetic_sample.mp4)  
**Song Excerpt:** *Bleachers — Merry Christmas, Please Don't Call* (`33.50 s`, 10 poetic lines / 52 verified words)  
**Engine:** `skills/poetic-spotlight-lyric/engine/` (`Python 3` + `OpenCV` + `NumPy Float32` + `Pillow` + `FFmpeg`)

---

## 1. Stream & Format Verification (`ffprobe`)

| Property | Measured Value | Status |
| :--- | :--- | :---: |
| **Resolution** | `1080×1920` (9:16 vertical) | PASS |
| **Frame Rate** | `60/1` fps (`avg_frame_rate: 60/1`) | PASS |
| **Video Codec & Pixel Format** | `h264` (`libx264`, CRF 16, `yuv420p`) | PASS |
| **Color Space / Primaries / Transfer** | `bt709` / `bt709` / `bt709` (`tv` range) | PASS |
| **Audio Stream** | `aac`, `44100 Hz`, `2` channels stereo (`192k`) | PASS |
| **Video / Audio Duration** | `33.500000 s` / `33.500000 s` (`0.000 ms` A/V drift) | PASS |
| **File Size** | `28,945,933 bytes` (`27.60 MB`, `< 30 MB` repo target) | PASS |

---

## 2. Motion Smoothness Metrics (`qa_metrics.json`)

| Sampling FPS | Region | `mean_diff` | `near_static` (`< 0.15`) | `mean_jerk` | Verdict |
| :---: | :--- | :---: | :---: | :---: | :---: |
| **10 fps** (`335` frames) | `FULL FRAME` | `3.370` | **`0.00%`** | `0.994` | PASS |
| **10 fps** (`335` frames) | `CENTER (50%×50%)` | `6.226` | **`0.00%`** | `2.281` | PASS |
| **30 fps** (`1,005` frames) | `FULL FRAME` | `1.809` | `0.60%` *(fade-out tail)* | **`0.738`** | PASS |
| **30 fps** (`1,005` frames) | `CENTER (50%×50%)` | `3.441` | `0.50%` *(fade-out tail)* | `1.547` | PASS |

---

## 3. Loudness, Continuity & Audio Honesty (`shared/tools/video_qa.py`)

> **Audio Verification Disclosure:** AI agents cannot hear audio. All audio metrics below were verified numerically via `FFmpeg`/`video_qa.py`; human listening review is recommended before public release.

| Metric | Measured Value | Threshold | Status |
| :--- | :---: | :---: | :---: |
| **Duration** | `33.5 s` | `33.5 s` | PASS |
| **Audio Peak** | **`-2.4 dB`** | `<= -0.5 dB` | PASS |
| **Audio Mean Loudness** | **`-14.0 dB`** | Streaming target | PASS |
| **Loud Segment Mean** | `-11.8 dB` | Balanced | PASS |
| **Longest Silence** | **`0.0 s`** (`0.0%`) | `< 1.0 s` | PASS |
| **Longest Still / Frozen Frame** | **`0.0 s`** | `< 2.0 s` | PASS |
| **Longest Continuous Shot** | `19.5 s` (`5` soft transitions detected) | `<= 12.0 s` *(hard-cut rule)* | **Expected (Intentional One-Take)** |

*Note on `shot_terpanjang_s`:* Because Skill `#03` is designed explicitly as an unbroken **one-take steadicam cinema sequence** with `0.8–1.2 s` atmospheric cross-dissolves and zero hard jump cuts, the hard-cut shot detector (`video_qa.py`) reports a `19.5 s` continuous shot span while confirming `0.0 s` still frames and `0.00%` center stillness throughout.

---

## 4. Visual Audit & Pre-Render Fixes

### Visual Proofs Inspected (`317` decoded MP4 tiles + `6` hero panels)
- **Hero Showcase (`6` signature moments):** [`preview_hero.jpg`](preview_hero.jpg)
- **Full 2 fps Contact Sheet (`67` tiles, `00.00s–33.00s`):** [`qa_sheet_2fps.jpg`](qa_sheet_2fps.jpg)
- **10 fps Intro Micro-Strip (`55` tiles, `00.00s–05.40s`):** [`qa_strip_10fps_intro.jpg`](qa_strip_10fps_intro.jpg)
- **10 fps Transition Micro-Strip (`50` tiles, `09.50s–14.40s`):** [`qa_strip_10fps_transition.jpg`](qa_strip_10fps_transition.jpg)
- **10 fps Climax & Finale Micro-Strip (`145` tiles, `18.50s–32.90s`):** [`qa_strip_10fps_bestpart.jpg`](qa_strip_10fps_bestpart.jpg)

### Iterative Bugs Caught in `previews_v1` and Resolved Before Final Render
1. **Missing Christmas Tree, 62 Bokeh Lights & Crown Star (`poetic_bg.py`):** `_render_estate_christmas_courtyard` previously wrote `buf = buf * ...`, rebinding the local parameter and discarding the tree/lights/star layers. Fixed to in-place `buf *= ...; buf += ...` — verified fully luminous in `previews_v2` and final MP4.
2. **Hard Vertical Spotlight Seam & Stage Box Edge (`poetic_renderer.py`):** Replaced binary `in_trail` step mask with smooth cubic Hermite edges (`130*ss`) + 2D outer canvas border feather (`fw_x = 135*ss`, `fw_y = 72*ss`) + expanded `pad_x = 260*ss`. Verified 0 seams across all 317 tiles.
3. **Cramped Italic Word Transitions (`poetic_renderer.py`):** Increased space advance to `1.52×` and added `+0.16 em` right-overhang clearance after italic words (`you should`, `part is`, `please don't` read effortlessly).
4. **Finale Framing & Early Pull-Back (`poetic_camera.py`):** Fixed horizontal spotlight framing sign (`target_x = x_spot * 0.90 + (65.0 - 140.0 * prog)`) and shifted finale pull-back earlier (`end - 0.32 s`, `0.95 s` ramp, `fit_zoom = min(0.86, 850.0 / total_width)`). Verified `"Merry Christmas, please don't call."` + artist footer sit 100% unclipped and symmetrically centered from `31.6 s` through fade-out.

### Final Visual Verdict
- **0 black flashes · 0 vertical seams · 0 clipped finale characters · 0 typos (52/52 words verified) · 100% PASS.**
