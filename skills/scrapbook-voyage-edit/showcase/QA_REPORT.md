<!-- [Modified by Gemini - 2026-12-08] Automated & Visual QA Report for Gainmotion Skill #12 (scrapbook-voyage-edit) -->
# QA Report — Skill #12 (`scrapbook-voyage-edit`) Showcase

**Showcase Video:** `skills/scrapbook-voyage-edit/showcase/scrapbook_voyage_sample.mp4`
**Bundled Default Soundtrack:** `skills/scrapbook-voyage-edit/engine/audio/somebody_to_you_44p5s.flac` (`44.500 s` lossless PCM) + `engine/audio/voyage_audio_features_60fps.json`
**Renderer:** `skills/scrapbook-voyage-edit/engine/render.py` (OpenGL 3.3 Core `ModernGL` + `4× MSAA` + adaptive `3×–7×` Float16 shutter accumulation + Layer 7 camera-locked ending lyrics + 2-pass `libx264` High BT.709 `24.06 MB` GitHub showcase encode + AAC `192k`)
**Verification Tools:** `skills/scrapbook-voyage-edit/engine/qa_tools.py`, `shared/tools/video_qa.py`, `skills/scrapbook-voyage-edit/engine/test_engine.py`, plus manual visual inspection of `preview_hero.jpg`, `qa_sheet_2fps.jpg`, `qa_strip_10fps_transitions.jpg`, and `qa_ending_37s_to_44p5s.jpg`.

---

## 1. Broadcast & Stream Contract (`ffprobe`)

| Parameter | Requirement | Measured (`scrapbook_voyage_sample.mp4`) | Status |
| :--- | :--- | :--- | :---: |
| Resolution | Even dims (`1920×1080` default) | **`1920×1080`** | PASS |
| Frame Rate | Constant `60/1` CFR | **`60/1` (`avg: 60/1`, `2,670` frames)** | PASS |
| Duration | Exact match to bundled song | **`44.500 s`** (`video: 44.500 s`, `audio: 44.500 s`) | PASS |
| A/V Drift | `<= 20.0 ms` (`0.0 ms` target) | **`0.0 ms`** | PASS |
| Pixel Format & Color | `yuv420p`, full `bt709` (`tv`) | **`yuv420p`, `bt709 / bt709 / bt709` (`tv`)** | PASS |
| Audio Stream | AAC stereo `44.1 kHz` `~192k` | **`aac`, `44100 Hz`, `2 ch`, `194.0 kbps`** | PASS |
| File Size | `< 30 MB` for fast Git clones | **`24.06 MB`** | PASS |

---

## 2. Automated Continuity & Loudness (`shared/tools/video_qa.py`)

| Metric | Limit | Measured | Status |
| :--- | :---: | :---: | :---: |
| `peak_db` | `<= -0.5 dB` | **`-2.4 dB`** | PASS |
| `mean_db` / `loud_part_db` | — | `-14.3 dB` / `-11.8 dB` | INFO |
| `longest_silence_s` (`silence_pct`) | `<= 1.0 s` (`<= 3.0%`) | **`0.05 s` (`0.1%`)** | PASS |
| `longest_still_s` | `<= 2.0 s` | **`0.0 s`** | PASS |
| `cut_count` / `longest_shot_s` | `<= 12.0 s` | `242` / **`1.5 s`** | PASS |
| `failed` | `[]` | **`[]`** | **PASS** |

> **Audio Verification Honesty:** AI agents cannot physically listen to audio. Audio headroom (`peak_db: -2.4 dB`), mean loudness (`-14.3 dB`), active-section loudness (`-11.8 dB`), minimal silence (`0.05 s / 0.1%`), and exact `0.0 ms` video/audio duration sync were verified numerically via `ffprobe` and `shared/tools/video_qa.py`; human listening review is recommended before public publishing.

---

## 3. 30 FPS Farneback Optical Flow, Smoothness & Luminance (`qa_metrics.json`)

| Metric | Contract Target | Measured (`scrapbook_voyage_sample.mp4`) | Status |
| :--- | :---: | :---: | :---: |
| `mean_luma` (`min – max`) | Balanced vibrant range | **`131.36`** (`56.85 – 176.12`) | PASS |
| `dark_lt10` / `white_gt242` | `0` / `0` | **`0` / `0`** | PASS |
| `flow30_p50` / `flow30_p90` | Fast-tempo whips (`p90 >= 10.0`) | **`1.056` / `13.979`** | PASS |
| `pct_active_gt0_5` | `>= 55.0%` | **`82.76%`** | PASS |
| `mean_jerk_30fps` | Smooth continuous one-take | **`0.535`** | PASS |
| `center_near_static_10fps_pct` | `<= 5.0%` | **`0.00%`** | PASS |
| **All 10 Automated QA Gates** | `10 / 10` | **`10 / 10 PASS`** | **PASS** |

---

## 4. Visual Inspection Summary & Unit Tests

- **`preview_hero.jpg` (8/8 panels verified visually):**
  - `01 (02.20s)` Warm Craft Desk live-ink love letter (`Dear You,`), moving fountain pen, and torn-paper `I USED TO / RUN / AROUND` plaques (zero photo clutter).
  - `02 (10.45s)` Cobalt Aviation Blueprint Sky with face-safe origami airplane lane, postage stamp portrait `sky_heart`, and `LOOKING FOR A WAY / SEE YOUR / FACE`.
  - `03 (18.55s)` Deep Indigo Ocean layered torn-paper waves, heart-sail boat, and `I NEED TO / KNOW / YOUR LIPS`.
  - `04 (21.25s)` Striped collage lighthouse sweeping its golden light beam across `NOTHING EVER MATTERED / MORE / THAN THAT!`.
  - `05 (27.00s)` Terracotta Sunset 2-tier pop-up zine city skyline, festival lights, patchwork hot-air balloon, and `CAN'T EVEN TALK, / STILL / STUTTERING!`.
  - `06 (32.50s)` Ultra-fast `1.95 s` staccato burst (`OH! / OH! / OH! / NOW!`) over sunset collage.
  - `07 (35.85s)` Golden Velvet Stage with 3D vinyl sticker cutout cleanly in front of giant extruded gold `WANNA BE` (true Z-depth layering).
  - `08 (43.80s)` Grand Crane Pull-Out spotlighting the `DELIVERED` Air-Mail envelope & 3D cutout over the dimmed 5-world collage wall, framed sharply by camera-locked `IS SOMEBODY` (top) and `TO YOU!` banner (bottom).
- **`qa_ending_37s_to_44p5s.jpg` (16/16 ending frames verified visually):** Confirms zero motion-blur smear and 100% legibility across `ALL I / WANNA BE,` (`38.82–40.32 s`), `YEAH ALL I / EVER WANNA BE!` (`40.22–42.06 s`), zero-overlap handoff to the rising Hero Envelope + Cutout (`41.72 s`), and locked `IS SOMEBODY / TO YOU!` finale (`42.20–44.50 s`).
- **`qa_sheet_2fps.jpg` & `qa_strip_10fps_transitions.jpg`:** Verified zero hard cuts, zero dark/white flashes, zero face clipping, and clean `7×` motion-blur whip transitions across all 5 worlds.
- **Self-Contained Unit & CLI Tests (`python -I -B skills/scrapbook-voyage-edit/engine/test_engine.py`):** **PASS** (`ALL SCRAPBOOK-VOYAGE-EDIT ENGINE TESTS PASSED!` — 11 cross-OS font roles, bundled `44.500 s` FLAC + `2,670` RMS features, 0 portability leaks, procedural fallback + ending layers, and 120-frame CLI BT.709 60/1 CFR encode + `video_qa.py` `failed: []`).
