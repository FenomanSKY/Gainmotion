<!-- [Modified by Gemini - 2026-12-03] Skill #02 Showcase QA Report, Independent Metrics & Smoke Test Verification -->
# QA Report — Skill #02 (`vscode-oled-lyric`) Showcase

- **Showcase Video:** [`shape_of_my_heart_sample.mp4`](shape_of_my_heart_sample.mp4)
- **Song Manifest:** [`../engine/songs/shape_of_my_heart.json`](../engine/songs/shape_of_my_heart.json) (*Backstreet Boys — Shape of My Heart*, Most Replayed highlight, 17 Rust lines, 63 word-synced tokens)
- **Visual Proofs:**
  - [`preview_hero.jpg`](preview_hero.jpg) — 5 labeled hero keyframes extracted directly from the final MP4
  - [`qa_sheet_2fps.jpg`](qa_sheet_2fps.jpg) — Full 2 fps contact sheet (82 tiles across `0.00 s – 40.95 s`)
  - [`qa_strip_10fps_intro.jpg`](qa_strip_10fps_intro.jpg) — 10 fps opening dive-in, typing cadence & vertical mirror floor reflection (`0.0 s – 3.2 s`)
  - [`qa_strip_10fps_transition.jpg`](qa_strip_10fps_transition.jpg) — 10 fps crimson danger squiggle (`14.0 s – 15.6 s`) & 3-item IntelliSense hover switch (`17.2 s – 18.8 s`)
  - [`qa_strip_10fps_climax.jpg`](qa_strip_10fps_climax.jpg) — 10 fps stanza pull-back (`20.0 s – 22.0 s`) & closing `}` Integrated Terminal outro (`39.2 s – 40.95 s`)

---

## 1. Stream Metadata & Sync Verification (`ffprobe`)

| Parameter | Target Standard | Measured Showcase Result | Status |
| :--- | :--- | :--- | :---: |
| Resolution | `1080×1920` (9:16) | `1080×1920` | PASS |
| Frame Rate | `60/1` constant fps | `60/1 fps` (`2,457` frames) | PASS |
| Video Codec & Color | H.264 `yuv420p`, `BT.709` | `h264`, `yuv420p`, `bt709` (`4.96 Mbps`) | PASS |
| Audio Codec & Bitrate | AAC `192k`, `48 kHz` stereo | `aac`, `48000 Hz`, `192.9 kbps` | PASS |
| Video / Audio Duration | Exact sync (`0 ms` drift) | `40.950000 s` / `40.950000 s` (`0.000 ms` drift) | PASS |
| File Size | `< 30 MB` repo budget | `25.21 MB` (`26,429,648` bytes) | PASS |
| Full Render Throughput | Offline CPU multithread | `368.2 s` (`6.67 fps`, 4 OpenCV AVX2 threads) | PASS |

---

## 2. Automated Continuity & Loudness Gate (`shared/tools/video_qa.py`)

> **Audio Verification Disclosure:** AI agents cannot listen to audio directly. All audio metrics below are measured numerically via `shared/tools/video_qa.py` and `ffprobe`; human listening review is recommended before publishing.

```json
{
  "duration_s": 41.0,
  "peak_db": -0.9,
  "mean_db": -11.8,
  "loud_part_db": -10.2,
  "longest_silence_s": 0.05,
  "silence_start_s": 0.0,
  "silence_pct": 0.1,
  "longest_still_s": 0.0,
  "still_start_s": 0.0,
  "cut_count": 28,
  "longest_shot_s": 8.5,
  "shot_start_s": 8.8,
  "thresholds": {
    "longest_silence_s": 1.0,
    "longest_still_s": 2.0,
    "longest_shot_s": 12
  },
  "failed": []
}
```

- **Result:** **`failed: []` (100% PASS)**.
- **Iterative Fix Logged:** Initial render hit `-0.0 dB` inter-sample peak after AAC encode + mono downmix. Adding `-af "alimiter=limit=0.76:attack=2:release=40:level=disabled"` directly to `engine/renderer.py` locked peak headroom safely at **`-0.9 dB`** while preserving full dynamic punch (`-11.8 dB` mean RMS, `0.05 s` longest silence).

---

## 3. Anti-Cheat Motion Smoothness Metrics (`engine/qa_tools.py`, Matching Sampling FPS)

| Sampling & Area | Metric | 120 fps Reference | Skill #02 Showcase | Assessment |
| :--- | :--- |---:|---:| :--- |
| **10 fps · Full Frame** | `mean_diff` | `6.347` | `8.438` | Vibrant active motion |
| **10 fps · Full Frame** | `near_static` | `0.62%` | **`0.00%`** | Zero frozen frames |
| **10 fps · Full Frame** | `mean_jerk` | `1.030` | `2.248` | Energetic whip & pull-back rhythm |
| **10 fps · Center 50%×50%** | `mean_diff` | `12.299` | `16.292` | Focal typing region constantly alive |
| **10 fps · Center 50%×50%** | `near_static` | `0.62%` | **`0.00%`** | Passes strict `< 1.0%` anti-cheat gate |
| **10 fps · Center 50%×50%** | `mean_jerk` | `2.708` | `5.672` | High-energy vocal cadence |
| **30 fps · Full Frame** | `mean_diff` | `4.821` | `6.527` | Consistent with reference |
| **30 fps · Full Frame** | `near_static` | `0.83%` | **`0.08%`** | Virtually zero static frames |
| **30 fps · Full Frame** | `mean_jerk` | `1.103` | **`1.146`** | Nearly matches reference smoothness (`1.103`) |
| **30 fps · Center 50%×50%** | `mean_diff` | `9.604` | `12.368` | Smooth continuous momentum |
| **30 fps · Center 50%×50%** | `near_static` | `0.72%` | **`0.00%`** | **0.00%** dead center frames at 30 fps |
| **30 fps · Center 50%×50%** | `mean_jerk` | `2.386` | `2.994` | Close to reference (`2.386`) |
| **Full Black-Flash Scan (`0.0 s – 40.6 s`)** | Dark frames | — | **`0 / 2,457`** | Zero unintended black flashes |

---

## 4. Visual Inspection & Engineering Iterations

Visual inspection covered three passes (`preview_v1` → `preview_v2/v3` → final MP4 `qa_sheet_2fps.jpg` + `preview_hero.jpg` + three 10 fps micro-strips):

1. **IntelliSense Card Margin Calibration:** Initial preview pushed right-aligned type hints close to the right edge; tuned `card_w = 500` and dedicated IntelliSense camera pulse (`dz_mult = 0.52`, `dx = +3.4 char_w`), keeping all 3 candidates (`show -> Truth`, `hide -> Dark`, `pretend Result<(), Mask>`) cleanly inside the frame.
2. **White-Hot Glyph Ignition Refinement:** Replaced boxy glyph flash backgrounds with smooth white-hot glyph brightening + radial halo blending seamlessly with the caret glow.
3. **Integrated Terminal Outro & Anti-Ghost Whip Blur:** Handed closing `}` ownership cleanly to `terminal_outro` in `camera.py` and tightened directional motion blur taps to `<= 1.5 px` spacing in `postfx.py`, producing a crisp centered terminal outro with zero double-vision ghosting during carriage-return sweeps.

---

## 5. Standalone Portability & Multi-Language Smoke Test (`engine/test_engine.py`)

Verified directly inside the repository on an independent synthetic TypeScript song (`midnight_rain.ts`, `tokyo_night_oled` theme, `2.5 s @ 60 fps`):
- Multi-language profiles (`rust`, `typescript`, `python`, `go`) & dual OLED themes (`vscode_neon_dark`, `tokyo_night_oled`): **PASS**.
- Auto-close detection (`()` and `""`), squiggle, IntelliSense, inlay hint, and Terminal panel: **PASS**.
- Continuous camera velocity (`min = 2.54 px/frame`, `median = 22.64 px/frame`, zero `V = 0` stalls): **PASS**.
- Full end-to-end 150-frame `1080×1920` 60 fps H.264 BT.709 render verified via `ffprobe`: **PASS**.
