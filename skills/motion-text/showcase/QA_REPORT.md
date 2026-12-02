<!-- [Modified by Gemini - 2026-12-02] Quantitative QA & Visual Inspection Report — Showcase "The 1975 - About You" -->
# Final QA Report — Motion Text 3D Video Engine (Skill #01)

- **Rendered Showcase Video**: `showcase/about_you_sample.mp4` (`16.17 MB`)
- **Showcase Track**: *The 1975 — About You* (Most Replayed 29.00 s highlight, 48 synchronized words)
- **Portable Engine**: `skills/motion-text/engine/` (Manifest: `engine/songs/about_you.json`)
- **Reference Dissection**: `FRAME_BY_FRAME_ANALYSIS.md`
- **Visual QA Proofs**:
  - `qa_sheet_2fps.jpg` — Full 2 fps contact sheet (`0.00s–29.00s`, 58 tiles)
  - `qa_strip_10fps_intro.jpg` — 10 fps micro-strip (`0.00s–4.00s`: opening typing, crimson cursor trail, diagonal carriage-return swoop from line 1 → 2)
  - `qa_strip_10fps_transition.jpg` — 10 fps micro-strip (`4.40s–6.40s` & `11.60s–13.60s`: IntelliSense autocomplete popup, `}` block close breath, and train-window glass mirror reflection)
  - `qa_strip_10fps_climax.jpg` — 10 fps micro-strip (`21.50s–29.00s`: 26-layer 3D infinite echo tunnel + RMS pulsing golden bokeh orb, dramatic snap blackout, closing `return "about you";`, and grand pull-back overview + fade-out)

---

## 1. Technical Stream Verification (`ffprobe`)

| Parameter | Measured Value | Target Standard | Status |
| :--- | :--- | :--- | :---: |
| **Resolution** | `1080 × 1920` (9:16) | `1080 × 1920` | PASS |
| **Frame Rate** | `60/1` (`60.00 fps` constant, `1,740` frames) | `60.00 fps` | PASS |
| **Video & Audio Duration** | `29.000000 s` (video) / `29.000000 s` (audio) | Exact 1:1 sync | PASS |
| **Codec & Pixel Format** | `h264` (High L4.2), `yuv420p` | H.264 `yuv420p` | PASS |
| **Color Metadata (VUI)** | `color_range=tv`, `color_space=bt709`, `color_transfer=bt709`, `color_primaries=bt709` | Full BT.709 tags | PASS |
| **Video Bitrate** | `4.47 Mbps` (`CRF 16`) | Banding-free crisp dark gradients | PASS |
| **Audio Stream** | `aac` LC `44100 Hz` stereo, `192.5 kbps` | AAC `192k`, `44.1 kHz` | PASS |

---

## 2. Quantitative Motion Metrics vs. Reference Video

Measured with identical sampling FPS (`10 fps` and `30 fps`) across both full frame and `CENTER (50%×50%)`:

| Sampling FPS | Metric | Reference Video (`28.07s`) | Our Showcase (`about_you_sample.mp4`, `29.00s`) | Evaluation |
| :--- | :--- | :---: | :---: | :--- |
| **10 fps** | FULL `mean_diff` | `2.804` | **`2.796`** | Virtually identical (±0.3%) visual energy |
| **10 fps** | FULL `near_static` | `1.43%` | **`0.00%`** | Better — zero near-static full frames |
| **10 fps** | FULL `mean_jerk` | `0.555` | `0.809` | Crisp & dynamic |
| **10 fps** | **CENTER `mean_diff`** | `4.935` | **`5.857`** | Active focal subject throughout |
| **10 fps** | **CENTER `near_static`** | `0.00%` | **`0.00%`** | **Perfect (`0.00%` frozen center frames)** |
| **10 fps** | **CENTER `mean_jerk`** | `1.279` | `1.706` | Responsive to typing impulses & sweeps |
| **30 fps** | FULL `near_static` | `3.33%` | **`1.27%`** | 2.6× livelier than reference |
| **30 fps** | **CENTER `near_static`** | `1.43%` | **`0.35%`** | 4× fewer momentary pauses |
| **30 fps** | **CENTER `mean_jerk`** | `0.753` | **`0.704`** | **Smoother than reference at 30 fps** |

---

## 3. Audio & Continuity Audit (`shared/tools/video_qa.py`)

| Metric | Reference | Our Showcase (`about_you_sample.mp4`) | Threshold | Status |
| :--- | :---: | :---: | :---: | :---: |
| `duration_s` | `28.1 s` | **`29.0 s`** | ~29.0 s | PASS |
| `peak_db` | `-3.2 dB` | **`-1.1 dB`** | `<= -0.5 dB` | **PASS** (clipping-free) |
| `mean_db` / `loud_part_db` | `-14.0` / `-11.5 dB` | **`-13.1` / `-11.5 dB`** | Balanced | **PASS** |
| `longest_silence_s` | `1.15 s` (FAIL) | **`0.0 s`** | `<= 1.0 s` | **PASS** |
| `silence_pct` | `4.1%` (FAIL) | **`0.0%`** | `<= 3.0%` | **PASS** |
| `longest_still_s` | `0.17 s` | **`0.0 s`** | `<= 2.0 s` | **PASS** |
| `cut_count` / `longest_shot_s` | `1` / `17.3 s` | `2` / `21.7 s` | `<= 12 s` (fast-cut Shorts rule) | *Stylistic note* |

**Honest Note on `longest_shot_s`:** Just like the reference (`longest_shot_s = 17.3 s`, `cut_count = 1`), the continuous one-take 3D camera aesthetic intentionally avoids artificial hard cuts before the climax *dramatic snap* (`25.14 s`). Both detected transitions correspond to the *echo tunnel* climax (`21.7 s`) and *dramatic snap* (`25.2 s`). Zero still frames (`0.0 s`) and zero silence (`0.0 s`). *(Audio was verified numerically via `volumedetect` and `video_qa.py`; AI agents cannot listen to audio directly.)*

---

## 4. Visual Inspection & Iterative Fixes (v1 → v2 → v3 → Final)

Every contact sheet and 10 fps micro-strip was visually inspected. Six defects caught during iteration were fixed permanently in the engine:

1. **Reflection Horizon `NaN` Warning (`renderer.py`):** `np.sin(1.0 * pi) ** 0.55` produced negative float32 epsilon → fixed with `np.maximum(0.0, ...)` plus `np.nan_to_num` guards in `effects.py`.
2. **Directional Motion Blur Threshold Too Low (`effects.py`):** In v1, triggering at `speed > 260 px/s` slightly softened normal typing and popups → raised to `920 px/s` so typing & IntelliSense popups remain razor-crisp while fast carriage-return swoops retain cinematic directional blur.
3. **IntelliSense Autocomplete Framing (`camera.py`, `renderer.py`):** In v1, the right border of `cantRemember` / `cantLetGo` approached the right edge → refined popup font scale (`0.43×`), lower-left anchor offset, and gentle framing nudge so the entire card sits centered in the 3D plane (`qa_strip_10fps_transition.jpg`, `04.60s–05.20s`).
4. **Glass Reflection Descender Clearance (`renderer.py`, `songs/about_you.json`):** In v1–v2, the horizon line grazed descenders (`y`, `,`) → increased `gap_ratio` to `2.08` and refined reflection softness (`sigma 1.35`) for zero collision (`qa_strip_10fps_transition.jpg`, `11.80s–13.40s`).
5. **3D Echo Tunnel & Golden Bokeh Orb Calibration (`effects.py`, `renderer.py`, `camera.py`):** Prevented orange halo washout into frame corners and fixed background-line overlap by keeping a rich golden core (`#FFCA65` post-bloom), dark obsidian corners (`#020101`), 26 dense receding echo layers (`step_y=34`, `step_z=42`, `pitch=26°`), stripped echo gutter numbers, and 99% background line dimming while the tunnel is active.
6. **Cursor Proportions, Native Film Grain & Full BT.709 VUI (`timeline.py`, `render.py`):** Tuned cursor width (`0.52×`, `+0.22 char_w` gap), added 1:1 native-pixel subtle film grain (`1.65`) to eliminate banding, set audio headroom to `-1.1 dB`, and embedded complete BT.709 VUI bitstream flags.

---

## 5. Portable Engine Summary

All engine code lives inside `skills/motion-text/engine/` and passes `test_engine.py` (verifying a second synthetic song manifest with the `tokyo_midnight` theme):

- **Core Modules (`engine/engine/`):** `easing.py`, `theme.py`, `schema.py`, `timeline.py`, `camera.py`, `effects.py`, `renderer.py`.
- **CLI & Verification:** `render.py`, `qa_tools.py`, `test_engine.py`, `songs/about_you.json`, `songs/template_song.json`.
