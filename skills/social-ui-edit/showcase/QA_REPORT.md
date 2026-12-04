<!-- [Modified by Gemini - 2026-12-04] Verified Showcase QA Report for Gainmotion Skill #05 (social-ui-edit) -->
# Showcase Quality Assurance Report — Skill #05 (`social-ui-edit`)

**Target Asset:** [`somebody_to_you_sample.mp4`](somebody_to_you_sample.mp4)  
**Preset Manifest:** [`../engine/songs/somebody_to_you_v4.json`](../engine/songs/somebody_to_you_v4.json)  
**Engine:** Gainmotion Skill `#05` OpenGL 3.3 GPU Compositor (`design: "ref4-film"`, rev 4)  
**Date Verified:** `2026-12-04`

---

## 1. Stream & Encoding Verification (`ffprobe`)

| Parameter | Measured Value | Gate |
| :--- | :--- | :---: |
| **Container & File Size** | MP4 (`+faststart`) · `20,784,232` bytes (`19.82 MiB` / `20.78 MB`) | PASS (`< 30 MB`) |
| **Video Codec & Resolution** | H.264 (`libx264`, CRF 16) · `1440×1080` (4:3) | PASS |
| **Frame Rate & Frame Count** | Constant `60/1 fps` (`avg_frame_rate = 60/1`, `1,812` frames) | PASS |
| **Pixel Format & Color Space** | `yuv420p` · `bt709` / `bt709` / `bt709` (`matrix / transfer / primaries`) | PASS |
| **Video Duration** | `30.200000 s` | PASS |
| **Audio Stream** *(numeric only)* | AAC Stereo · `44,100 Hz` · `2 ch` · `192,514 bps` | PASS |
| **Audio Duration & A/V Drift** | `30.200000 s` · **`0.0 ms` drift** | PASS |

> **Audio Verification Honesty Note:** AI agents cannot physically hear audio playback. Audio presence, stereo channel layout, sample rate (`44.1 kHz`), bitrate (`192.5 kbps`), loudness headroom (`-2.6 dB` peak / `-18.2 dB` mean), silence duration (`0.25 s`), and exact `0.0 ms` stream alignment were verified strictly via numeric `ffprobe` and `video_qa.py` analysis.

---

## 2. Automated Quality Gates (`video_qa.py` & `qa_tools.py`)

### A. `shared/tools/video_qa.py`

| Check | Measured Value | Threshold | Result |
| :--- | :---: | :---: | :---: |
| **`failed` list** | **`[]` (empty)** | `[]` | **PASS** |
| **Peak Audio Headroom** | `-2.6 dB` | `< -0.5 dB` | **PASS** |
| **Mean Loudness / Loud Part** | `-18.2 dB` / `-15.9 dB` | — | **PASS** |
| **Longest Silence** | `0.25 s` (at `29.95 s` tail) | `<= 1.0 s` | **PASS** |
| **Silence Percentage** | `1.2%` | — | **PASS** |
| **Longest Still Segment** | `0.50 s` (at `13.17 s` steady Library hold) | `<= 2.0 s` | **PASS** |
| **Longest Shot** | `2.20 s` (at `1.30 s`) | `<= 12.0 s` | **PASS** |
| **Cut Count** | `108` | — | **PASS** |

### B. Motion Smoothness (`qa_metrics.json`, `thresh = 0.15`)

| Sampling Rate | Region | `mean_diff` | `near_static` | `mean_jerk` | Notes |
| :--- | :--- | ---: | ---: | ---: | :--- |
| **`10 fps`** (`302` frames) | FULL FRAME | `19.276` | `9.97%` | `18.105` | Reflects deliberate intentional holds on readable UI cards + fast beat cuts |
| **`10 fps`** (`302` frames) | CENTER (`50%×50%`) | `25.456` | `8.97%` | `19.189` | Strong central subject energy |
| **`30 fps`** (`906` frames) | FULL FRAME | `9.623` | `13.70%` | `5.388` | Crisp non-shaky UI stability paired with fluid 38-curve transitions |
| **`30 fps`** (`906` frames) | CENTER (`50%×50%`) | `13.472` | `13.04%` | `6.674` | Smooth central portraits & live video slots |

---

## 3. Native 1,812-Frame Forensic Audit (`ref4-film` v4)

All 1,812 encoded frames were verified programmatically against the engine specification:

- **Zero Blank / Clipped Frames:**
  - `luma_min = 42.056`, `luma_max = 221.823`, `last_luma = 132.226`.
  - `dark_frames (<10) = 0`, `white_frames (>242) = 0`.
- **8/8 Live Video Slots Verified Non-Frozen:**
  - `S03b` (`v01_wave_smile.mp4`, `live_mae 2.35` vs `frozen_mae 43.12`) — **PASS**
  - `S04a` (`v02_hair_cheek.mp4`, `live_mae 2.17` vs `frozen_mae 52.99`) — **PASS**
  - `S04b` (`v02_hair_cheek.mp4`, `live_mae 2.48` vs `frozen_mae 38.59`) — **PASS**
  - `S09` (`v03_laugh_joy.mp4`, `live_mae 2.33` vs `frozen_mae 46.19`) — **PASS**
  - `S11b` (`v03_laugh_joy.mp4`, `live_mae 3.08` vs `frozen_mae 22.56`) — **PASS**
  - `S12a` (`v04_sweet_nod.mp4`, `live_mae 2.49` vs `frozen_mae 27.50`) — **PASS**
  - `S12b` (`v04_sweet_nod.mp4`, `live_mae 3.89` vs `frozen_mae 31.88`) — **PASS**
  - `S17+18` (`v05_finale_smile.mp4`, `live_mae 2.04` vs `frozen_mae 49.96`) — **PASS**
- **38/38 Transition Curves (`T01–T38`) Verified:** Every transition matched its exact `start60`, `peak60`, `end60`, and encoded RGB probe MAE (`1.89–4.19`).
- **2-Stage Cinema Letterbox Verified (`S03` & `S11`):** Both cycles hit `50 px` Stage 1 and `116 px` Stage 2 plateaus within `<= 1 px`, while pinning `Lyrics` and `artist-` side margins (`corr > 0.98`) through the disc exit dissolve.
- **4/4 Isolated 1-Tile Library Column Reels Verified (`T17`, `T18`, `T34`, `T35`):**
  - Native tile pitch `231.47 px`, `max_ease_error_px = 0.47 px`, `max_other_column_shift_px = 0 px`, `lowest_match >= 0.9967`, `outside_mask_mae <= 0.24`.
- **Progressive Word-by-Word Description Reveal Verified (`T16`, `T33`):** `17` distinct word reveals after each grid lands (`20` total words cleanly placed).
- **100% Full-Bleed Editorial Verified (`S09`, `S17+18`):** `clear_color_delta = 0`, max edge MAE `2.13–2.25`, zero exposed checkerboard margins.

---

## 4. Visual Inspection Proofs

Every visual sheet below was inspected directly:

- **[`preview_hero.jpg`](preview_hero.jpg)** — 8-panel curated showcase hero (`1.18 s` SMS with full green bubbles & photo attachment, `2.80 s` 3D Glass Clock behind cutout + PiP, `6.45 s` Cinema Letterbox + CD-R live video, `9.15 s` IG 2-Up Carousel + script signature, `10.50 s` WhatsApp Dark Status rail, `13.85 s` Frameless 3×3 Library + column reel + word reveal, `14.85 s` Full-Bleed Color Editorial, `28.90 s` Monochrome B&W Climax + closing credit).
- **[`qa_sheet_2fps.jpg`](qa_sheet_2fps.jpg)** — Complete 60-tile 2 fps overview (`0.00 s` → `29.50 s`): confirms populated frame `0.00 s`, smooth cycle symmetry, zero dark glitches, and active final B&W frame.
- **[`qa_strip_10fps_intro.jpg`](qa_strip_10fps_intro.jpg)** — 10 fps intro strip (`0.0–3.8 s`): SMS pan, zoom-out, diagonal page-peel, and 3D Glass Clock depth layering.
- **[`qa_strip_10fps_transition.jpg`](qa_strip_10fps_transition.jpg)** — 10 fps transition strip (`3.8–7.2 s` & `12.3–15.2 s`): iris-spin into CD-R, 2-stage cinema letterbox, Library column reels, negative invert flash, and full-bleed color editorial.
- **[`qa_strip_10fps_bestpart.jpg`](qa_strip_10fps_bestpart.jpg)** — 10 fps finale strip (`24.2–30.2 s`): Cycle 2 Library reels, monochrome B&W climax, and wiping closing credit.

---

## 5. Self-Contained Engine Regression Suite (`test_engine.py`)

Command: `python -I -B skills/social-ui-edit/engine/test_engine.py`
- `PASS: all 9 cross-OS font roles resolved and rendered.`
- `PASS: 10 templates, alternate timeline, 9 synthetic images, no cutout, synthetic mono WAV, 100 frames, zero stream drift.`
- `PASS: JPG, H.264, VP9, every manual layout, independent slot clocks, reverse reads, loop and pingpong.`
- `PASS: ref4-film v4 synthetic verification (2-stage cinema bars, isolated 1-tile column reels, word reveal, full-bleed editorial).`
- **`ALL SOCIAL-UI-EDIT ENGINE TESTS PASSED!`**
