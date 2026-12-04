<!-- [Modified by Gemini - 2026-12-04] Automated & Visual QA Report for Gainmotion Skill #07 (cobalt-paper-pop) -->
# QA Report — Skill #07 (`cobalt-paper-pop`) Showcase

**Showcase Video:** `skills/cobalt-paper-pop/showcase/lyla_cobalt_pop_sample.mp4`
**Renderer:** `skills/cobalt-paper-pop/engine/render.py` (OpenGL 3.3 Core `ModernGL` + `4× MSAA` + `6×` float16 tent-weighted shutter blur `210°` + FFmpeg `libx264` CRF `16` BT.709 + AAC `192k`)
**Verification Tools:** `skills/cobalt-paper-pop/engine/qa_tools.py`, `shared/tools/video_qa.py`, `skills/cobalt-paper-pop/engine/test_engine.py`, plus manual visual inspection of `preview_hero.jpg`, `qa_sheet_2fps.jpg`, and three 10 fps micro-strips.

---

## 1. Broadcast & Stream Contract (`ffprobe`)

| Parameter | Requirement | Measured (`lyla_cobalt_pop_sample.mp4`) | Status |
| :--- | :--- | :--- | :---: |
| Resolution | Even dims (`1088×1344` default) | **`1088×1344`** | PASS |
| Frame Rate | Constant `60/1` CFR | **`60/1` (`avg: 60/1`, `858` frames)** | PASS |
| Duration | Exact match to audio | **`14.300 s`** (`video: 14.300 s`, `audio: 14.300 s`) | PASS |
| A/V Drift | `<= 2.0 ms` | **`0.0 ms`** | PASS |
| Pixel Format & Color | `yuv420p`, full `bt709` (`tv`) | **`yuv420p`, `bt709 / bt709 / bt709` (`tv`)** | PASS |
| Audio Stream | AAC stereo `44.1 kHz` `~192k` | **`aac`, `44100 Hz`, `2 ch`, `192.8 kbps`** | PASS |
| File Size | `< 30 MB` | **`8.11 MB`** (`45.30 s` GPU render time) | PASS |

---

## 2. Automated Continuity & Loudness (`shared/tools/video_qa.py`)

| Metric | Limit | Measured | Status |
| :--- | :---: | :---: | :---: |
| `peak_db` | `<= -0.5 dB` | **`-1.5 dB`** | PASS |
| `mean_db` / `loud_part_db` | — | `-14.1 dB` / `-11.9 dB` | INFO |
| `longest_silence_s` (`silence_pct`) | `<= 1.0 s` (`<= 3.0%`) | **`0.0 s` (`0.0%`)** | PASS |
| `longest_still_s` | `<= 2.0 s` | **`0.0 s`** | PASS |
| `cut_count` / `longest_shot_s` | `<= 12.0 s` | `69` / **`0.8 s`** | PASS |
| `failed` | `[]` | **`[]`** | **PASS** |

> **Audio Verification Honesty:** AI agents cannot physically listen to audio. Audio headroom (`peak_db: -1.5 dB`), mean loudness (`-14.1 dB`), zero silence (`0.0 s`), and exact `0.0 ms` video/audio duration sync were verified numerically via `ffprobe` and `shared/tools/video_qa.py`; human listening review is recommended before public publishing.

---

## 3. 30 FPS Farneback Optical Flow, Smoothness & Color Stability (`qa_metrics.json`)

| Metric | Contract Target | Measured (`lyla_cobalt_pop_sample.mp4`) | Status |
| :--- | :---: | :---: | :---: |
| `mean_luma` | `150 – 185` | **`166.38`** | PASS |
| `dark_lt10_frames` / `white_gt242_frames` | `0` / `0` | **`0` / `0`** | PASS |
| `right_edge_min_luma` (0% black strip) | `> 45.0` | **`94.14`** | PASS |
| `pct_slow_flow_lt1_5` | `<= 8.0%` | **`5.84%`** | PASS |
| `pct_slow_diff_lt3_0` | `<= 10.0%` | **`7.94%`** | PASS |
| `flow_p50` / `flow_p90` | `6.0–13.0` / `13.0–26.0` | **`6.847` / `19.817`** | PASS |
| `diff_cv` | `0.40 – 0.95` | **`0.709`** | PASS |
| `full_mean_jerk_30fps` | `<= 3.80` | **`2.689`** | PASS |
| `near_static_10fps_center_lt0_15_pct` | `<= 1.0%` | **`0.00%`** | PASS |
| Locked Cobalt Hue (`[min, med, max]`) | `225° – 245°` | **`[234.0°, 234.0°, 236.0°]`** | PASS |

---

## 4. Visual Inspection Summary & Unit Tests

- **`preview_hero.jpg` (8/8 panels verified visually):**
  - `01 (00.32s)` centered circular iris expanding cleanly over studio paper.
  - `02 (03.50s)` tilted 3D Spotify card (`Kamu Cantik Kamu Baik / Lyla (Speed Up)` + chevron + star + 4 lines).
  - `03 (04.65s)` horizontal cobalt band `SEGALANYA` white-outline-to-charcoal pop + 5-point cobalt star field.
  - `04 (05.28s)` crossing double-helix ribbons + crisp white calligraphic `ku beri` pill.
  - `05 (06.79s)` multi-card **3D Polaroid Zoom-Out Showcase** displaying 3 persistent portraits simultaneously in 3D space.
  - `06 (07.10s)` full-bleed upper-center portrait `PUNYA` over giant rotating cobalt starburst + 4-point sparkles.
  - `07 (09.45s)` 3-layer `BAIK` + tilted `HATIMU BAIK` cobalt outline + crisp white calligraphy `sempurna`.
  - `08 (12.25s)` giant dual-line `SEMPURNALAH DUNIAKU / SAAT KAU DI SISIKU` with crisp white-on-cobalt bar inversion and zero halo.
- **10 fps Micro-Strips (`qa_strip_10fps_*.jpg`) & `qa_sheet_2fps.jpg`:** Verified smooth iris close → band snap, fluid Polaroid 3D pull-back and landing, and clean rewind + blue-bar sweep across all 5 CC-BY portraits with zero letterboxing, zero stretching, zero watermarks, and zero dark flashes.
- **Self-Contained Unit Test (`python -I -B skills/cobalt-paper-pop/engine/test_engine.py`):** **PASS** (`ALL COBALT-PAPER-POP ENGINE TESTS PASSED!`, `270` frames @ `60/1` CFR `bt709`, `av_drift_ms: 0.0`, `video_qa_failed: []`, `10` preview stills, all 5 cross-OS font roles and bundled JSON manifests validated).
