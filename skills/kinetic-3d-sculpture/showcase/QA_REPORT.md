<!-- [Modified by Gemini - 2026-12-04] Gainmotion Skill #06 (kinetic-3d-sculpture) — Dual-Mode Verified Showcase QA Report (Stacko + Open) -->
# Showcase QA Report — Skill #06 (`kinetic-3d-sculpture`)

> **Mode 1 (`stacko` — Structured Interlocking 3D Tower):** [`somebody_to_you_3d_stacko.mp4`](somebody_to_you_3d_stacko.mp4) · [`preview_hero_stacko.jpg`](preview_hero_stacko.jpg) · [`qa_sheet_2fps_stacko.jpg`](qa_sheet_2fps_stacko.jpg) · [`qa_metrics_stacko.json`](qa_metrics_stacko.json) · [`somebody_to_you_stacko.json`](../engine/songs/somebody_to_you_stacko.json)  
> **Mode 2 (`open` — Free-Flow Dynamic Scatter):** [`somebody_to_you_3d_open.mp4`](somebody_to_you_3d_open.mp4) · [`preview_hero_open.jpg`](preview_hero_open.jpg) · [`qa_sheet_2fps_open.jpg`](qa_sheet_2fps_open.jpg) · [`qa_metrics_open.json`](qa_metrics_open.json) · [`somebody_to_you_open.json`](../engine/songs/somebody_to_you_open.json)  
> **Combined Dual-Mode Hero:** [`preview_hero.jpg`](preview_hero.jpg) · **10 fps Micro-Strips (Stacko):** [`qa_strip_10fps_opening.jpg`](qa_strip_10fps_opening.jpg) · [`qa_strip_10fps_climax.jpg`](qa_strip_10fps_climax.jpg)

---

## 1. Container, Video & Audio Sync (`ffprobe` + `shared/tools/video_qa.py`)

> **Audio Verification Honesty:** AI agents cannot listen to audio directly. Audio headroom, loudness, silence, and A/V drift below were verified numerically using `ffprobe` and `shared/tools/video_qa.py`.

| Check | Mode 1: `stacko` | Mode 2: `open` | Gate | Status |
| :--- | :--- | :--- | :--- | :---: |
| **Resolution & Aspect** | `1920 × 1080` (16:9) | `1920 × 1080` (16:9) | Even dimensions | **PASS** |
| **Frame Rate & Count** | Constant `60/1` CFR (`1,374`f, `22.900 s`) | Constant `60/1` CFR (`1,374`f, `22.900 s`) | Constant `60/1` CFR | **PASS** |
| **Pixel Format & Color** | `h264`, `yuv420p`, `bt709/bt709/bt709`, `tv` | `h264`, `yuv420p`, `bt709/bt709/bt709`, `tv` | Full BT.709 limited | **PASS** |
| **Audio Stream** | `aac`, `192.4 kbps`, `44.1 kHz`, stereo | `aac`, `192.2 kbps`, `44.1 kHz`, stereo | AAC `192k` 44.1 kHz | **PASS** |
| **A/V Duration Drift** | **`0.02 ms`** | **`0.00 ms`** | `<= 5.0 ms` | **PASS** |
| **File Size** | `29.57 MiB` (`31,009,410` B) | `21.05 MiB` (`22,075,333` B) | `< 30 MiB` | **PASS** |
| **`video_qa.py` Gate*** | `failed: []` · peak `-2.0 dB` · silence `0.0 s` · still `0.0 s` | `failed: []` · peak `-1.7 dB` · silence `0.0 s` · still `0.0 s` | `failed: []` | **PASS** |

---

## 2. Zero-Pause Optical Flow & Motion Smoothness (`qa_tools.py`, 30 fps Farneback)

| Motion / Lighting Metric | Mode 1: `stacko` | Mode 2: `open` | Gate | Status |
| :--- |---:|---:|---:|:---:|
| **`pct_slow_flow_lt_1_5`** *(camera pauses)* | **`6.27%`** | **`2.62%`** | `<= 8.0%` | **PASS** |
| **`pct_slow_diff_lt_3_0`** | **`11.08%`** | `17.06%` | Low pause ratio | **PASS** |
| **`flow p10 / p25 / p50 / p75 / p90`** | `1.77 / 2.60 / 3.97 / 5.98 / 7.88` | `2.25 / 3.53 / 5.56 / 7.86 / 10.77` | Continuous flow | **PASS** |
| **`diff_cv`** *(stop-burst volatility)* | **`0.611`** | **`0.621`** | Smooth velocity | **PASS** |
| **`30 fps FULL / CENTER mean_jerk`** | **`0.442 / 0.944`** | **`0.542 / 1.134`** | `FULL <= 1.0` | **PASS** |
| **`10 fps near_static (<0.15)` FULL / CTR** | **`0.00% / 0.00%`** | **`0.00% / 0.00%`** | `< 1.0%` | **PASS** |
| **`mean_luma` / `min_luma` / `dark<10`** | `40.20 / 29.06 / 0` | `38.33 / 28.89 / 0` | `dark == 0` | **PASS** |
| **3D Layout Geometry** | 24 core blocks orthogonal `90°` (`max_radius = 2.56`) | Multi-angle free-flow scatter + clean reading matte | Both clean | **PASS** |

---

## 3. Standalone Unit & Portability Tests (`test_engine.py`)

Executed with `python -I -B skills/kinetic-3d-sculpture/engine/test_engine.py`:
- `[1/3] PASS` cross-OS bold font discovery
- `[2/3] PASS` synthetic second-song portrait render (`288×512 @ 30 fps`, 96 frames, `--previews` sheet, 6× shutter exposures, full BT.709, AAC 44.1 kHz stereo, `0.0 ms` drift, wave reveal + zero-pause velocity assertions, RGB face color check)
- `[3/3] PASS` all 4 bundled manifests (`template_song.json`, `somebody_to_you.json`, `somebody_to_you_stacko.json`, `somebody_to_you_open.json`) — verifying strict `90°` Stacko orthogonality, compact tower radius, and `open` mode composition

---

## 4. Visual Audit Summary

Inspected [`preview_hero.jpg`](preview_hero.jpg) (dual-mode 4+4 comparison), [`preview_hero_stacko.jpg`](preview_hero_stacko.jpg) (8 panels), [`preview_hero_open.jpg`](preview_hero_open.jpg) (8 panels), [`qa_sheet_2fps_stacko.jpg`](qa_sheet_2fps_stacko.jpg), [`qa_sheet_2fps_open.jpg`](qa_sheet_2fps_open.jpg), [`qa_strip_10fps_opening.jpg`](qa_strip_10fps_opening.jpg), and [`qa_strip_10fps_climax.jpg`](qa_strip_10fps_climax.jpg):
- **Mode 1 (`stacko`):** Every lyric block locks squarely (`±90°` / `180°` / flush vertical tiers) onto a compact central Stacko tower — forming 3-tier openings, `+` cross-beams, flush red-over-white tiers (`TO YOU` over `is somebody`), flat 90° floor-tilt bases, and a dense 24-block Stacko backdrop behind the final `TO YOU`.
- **Mode 2 (`open`):** Expressive free-angle 3D flight across open space with strong active reading-zone isolation (`history_fade = 0.88`), ultra-low pause percentage (`2.62%`), clean 90° floor-tilt, 3-row crimson echo stacks, and Cobalt-Blue additive optical flares.
