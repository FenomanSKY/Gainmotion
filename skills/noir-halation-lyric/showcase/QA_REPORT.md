<!-- [Modified by Gemini - 2026-12-06] Gainmotion Skill #11 v2.0.0 (noir-halation-lyric) — Verified Showcase QA Report -->
# QA Report — Skill #11 (`noir-halation-lyric` v2) Showcase

- **Showcase File:** [`december_noir_halation_sample.mp4`](december_noir_halation_sample.mp4)
- **Song Excerpt:** *Neck Deep ft. Chris Carrabba — December (again)* (`35.00 s` cut with smooth tail fade)
- **Hybrid 2D/3D Visual Architecture:** **`71.48%` Sculptural 3D Empty Void** (`1,501 / 2,100` frames: dark brushed-titanium monoliths `P`/`D`/`S`/`R`, giant hollow 3D `"O"` portal fly-through, 24-slice metallic bevels, glow-in-the-dark cyan-mint & champagne-rose halation, continuous `C¹` PCHIP camera) alternating rhythmically with **`28.52%` Strictly Flat 2D Negative-Space Print** (`599 / 2,100` frames across 4 non-consecutive real-media scenes: 3 real cinema clips + 1 real moonlit lake photograph graded via `plate == 99`, zero procedural plates, zero AI images)
- **Engine:** OpenGL 3.3 Core (`ModernGL`), `4× MSAA`, adaptive `4×/8×/12×` Float16 optical shutter, dual-tier halation, cross-segment 35mm film burns, and direct GPU BT.709 YUV420P packing
- **Unit & Integration Test Suite:** `python -I -B skills/noir-halation-lyric/engine/test_engine.py` — **10 / 10 PASS**
- **Overall Showcase QA Verdict:** **10 / 10 GATES PASS** (raw JSON: [`qa_metrics.json`](qa_metrics.json))

---

## 1. Stream & Broadcast Color Verification (`ffprobe`)

| Check | Measured Value | Status |
| :--- | :--- | :---: |
| Resolution | `1440 × 1080` (`4:3` academy cinema, even integers) | **PASS** |
| Frame Rate | `60/1` CFR (`r_frame_rate == avg_frame_rate == 60/1`, `2,100` frames) | **PASS** |
| Pixel Format & Color Tags | `yuv420p` · `bt709 / bt709 / bt709` (`tv` range) | **PASS** |
| Audio Stream | `aac`, `44,100 Hz`, `2 ch` stereo (`192.9 kbps` avg) | **PASS** |
| Video / Audio Duration | `35.000000 s` / `35.000000 s` | **PASS** |
| A/V Sync Drift | **`0.0 ms`** (`<= 15.0 ms`) | **PASS** |
| File Size | `22.62 MB` (`libx264` CRF 19) | **PASS** |

---

## 2. Audio & Continuity Audit (`shared/tools/video_qa.py`)

> **Audio Verification Honesty:** AI agents cannot listen to audio directly. All audio metrics below were verified strictly via `ffprobe` and `shared/tools/video_qa.py`; human listening inspection is recommended before public release.

| Metric | Measured Value | Limit / Gate | Status |
| :--- | :---: | :---: | :---: |
| `video_qa.py` Failed Gates | **`[]`** | `[]` | **PASS** |
| Decoded Stereo Float32 Peak | **`-2.174 dB`** | `-3.5` to `-1.5 dB` | **PASS** |
| Mono-Downmix Peak (`video_qa.py`) | **`-3.0 dB`** | `-3.5` to `-1.5 dB` | **PASS** |
| Mean Loudness | `-16.2 dB` (loud part `-14.8 dB`) | — | **PASS** |
| Longest Silence | **`0.1 s`** (`0.3%`, natural closing tail at `34.9 s`) | `<= 1.0 s` | **PASS** |
| Longest Still Segment | **`0.0 s`** | `<= 2.0 s` | **PASS** |
| Longest Single Shot | **`3.5 s`** (`30` editorial cuts) | `<= 12.0 s` | **PASS** |

---

## 3. Unified 30 FPS Exposure & Hybrid 3D Motion Telemetry (`qa_tools.py --mode 3d_onetake`, `320×240`)

| Metric | Measured Value | Gate | Status |
| :--- | :---: | :---: | :---: |
| `mean_luma` (0–255) | **`40.94`** (`p95: 63.06`) | `30.0–68.0` darkroom calibration | **PASS** |
| `min_luma` / `dark_lt10_frames` | **`13.56`** / **`0`** | `>= 10.5` & `0` crushed frames | **PASS** |
| `subject_flow_p98_median` | **`1.162 px/frame`** | Active 3D sculptural flow | **PASS** |
| `subject_pct_active_gt0_8` | **`62.73%`** | `>= 55.0%` continuous motion | **PASS** |
| `flow p50 / p90` | `0.509 / 1.056` | Smooth glide + crisp kinetic transitions | **PASS** |
| `diff_cv` | `3.468` | High rhythmic contrast on burns/inverts | **PASS** |
| `mean_jerk_30fps_full` | **`0.898`** | `<= 2.40` | **PASS** |
| `10 fps near_static < 0.35` | **`0.29%`** | `<= 1.0%` (living film grain & motion) | **PASS** |

---

## 4. Visual Sign-Off Proofs (All Visually Inspected)

1. **[`preview_hero.jpg`](preview_hero.jpg)** — 8/8 showcase keyframes visually inspected (`01.90s` Void 3D Monolith `"P"` + `"Pain / IS NEVER / Permanent"`, `04.65s` Footage 2D Ice Couple lower-left negative-space print, `08.55s` Void 3D Giant `"O"` Portal + `"BaLLroom / fLoor"` 100% unobstructed, `11.60s` Void 3D Champagne-Rose Chamber `"Doors"` + `"D"` monolith, `18.20s` Footage 2D 4K Macro Eye lower-left print, `21.65s` Void 3D Monolith `"S"` + `"that LeSS / IS MORE"`, `24.75s` Footage 2D Dark Corridor left-wall print, `31.65s` Void 3D Climax Cascade `"IT'S BEEN / a Long / LoneLy / DeCeMBer"`): zero word overlaps, crisp glow-in-the-dark swashes, clean 2D negative-space framing on every footage clip.
2. **[`qa_sheet_2fps.jpg`](qa_sheet_2fps.jpg)** — 70 frames covering the complete `35.00 s` timeline (`00.00s`–`34.50s`) visually inspected: verifies clean Void 3D ↔ Footage 2D alternation across all 13 chapters with zero consecutive footage blocks and zero dark-floor crush.
3. **10 FPS Transition Micro-Strips:**
   - [`qa_strip_10fps_portal_O.jpg`](qa_strip_10fps_portal_O.jpg) — Smooth camera dolly straight through the glowing 24-slice brushed-titanium `"O"` portal framing `"BaLLroom / fLoor"` (`07.80s`–`08.70s`).
   - [`qa_strip_10fps_footage_to_void.jpg`](qa_strip_10fps_footage_to_void.jpg) — Flat 2D Ice Couple footage melting via organic 35mm film burn directly into the 3D void (`04.75s`–`05.65s`).
   - [`qa_strip_10fps_climax_3d_to_2d.jpg`](qa_strip_10fps_climax_3d_to_2d.jpg) — 4-plane 3D climax cascade melting via warm 35mm film burn seamlessly into the flat 2D moonlit lake evaporation coda (`32.00s`–`32.90s`).
