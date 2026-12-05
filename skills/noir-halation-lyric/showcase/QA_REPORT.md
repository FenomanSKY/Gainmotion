<!-- [Modified by Gemini - 2026-12-05] Gainmotion Skill #11 (noir-halation-lyric) — Verified Showcase QA Report -->
# QA Report — Skill #11 (`noir-halation-lyric`) Showcase

- **Showcase File:** [`december_noir_halation_sample.mp4`](december_noir_halation_sample.mp4)
- **Song Excerpt:** *Neck Deep ft. Chris Carrabba — December (again)* (`35.00 s` cut with smooth tail fade)
- **Visual Media Pipeline:** 100% Real Cinema Footage (8 real moving 4K/2.5K/HD clips) & Real Photography (moonlit lake closing still) developed in GPU via panchromatic 35mm darkroom grading (`plate == 99`)
- **Engine:** OpenGL 3.3 Core (`ModernGL`), dual-tier separable Gaussian halation bloom, true `1.0 - RGB` complementary negative inversions, 2D directional motion blur, and direct GPU BT.709 YUV420P packing
- **Unit & Integration Test Suite:** `python -I -B skills/noir-halation-lyric/engine/test_engine.py` — **7 / 7 PASS**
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
| File Size | `21.33 MB` (`libx264 -preset slow -crf 19`) | **PASS** |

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
| Longest Single Shot | **`4.0 s`** (`47` editorial cuts) | `<= 12.0 s` | **PASS** |

---

## 3. Unified 30 FPS Exposure & Motion Telemetry (`qa_tools.py`, `320×240`)

| Metric | Measured Value | Gate | Status |
| :--- | :---: | :---: | :---: |
| `mean_luma` (0–255) | **`44.69`** (`p95: 126.49`) | `30.0–68.0` darkroom calibration | **PASS** |
| `min_luma` / `dark_lt10_frames` | **`13.39`** / **`0`** | `>= 10.5` & `0` crushed frames | **PASS** |
| `pct_slow_flow < 1.5` (`p90` flow) | **`82.84%`** | `50.0%–88.0%` tripod-steady darkroom calm | **PASS** |
| `flow p50 / p90` | `0.322 / 3.505` | Calm darkroom hold + crisp kinetic snaps | **PASS** |
| `diff_cv` | `3.178` | High rhythmic contrast on burns/inverts | **PASS** |
| `mean_jerk_30fps_full` | **`1.336`** | `<= 2.60` | **PASS** |
| `10 fps near_static < 0.35` | **`0.00%`** | `<= 3.0%` (living film grain & motion) | **PASS** |

---

## 4. Visual Sign-Off Proofs (All Visually Inspected)

1. **[`preview_hero.jpg`](preview_hero.jpg)** — 8/8 showcase keyframes visually inspected (`00.55s` Beat Flash Opening, `05.00s` Stacked Waterfall `"but / tonight / it's kiLLing / me"`, `10.90s` Doors Flashback — Real Ice Couple, `12.15s` Doors Flashback — Real Rain Window, `18.10s` 4K Macro Blinking Eye `"A LONG LONELY DECEMBER"`, `23.70s` Projector Roll — Real Dark Corridor `"PaSSed Out"`, `27.20s` Whip Pan — Real Rain Ripples `"the LaSt thing"`, `32.90s` Silver Coda — Real Moonlit Lake `"DeCeMBer"`): zero clipped text, crisp calligraphic swashes, cohesive panchromatic 35mm darkroom grading.
2. **[`qa_sheet_2fps.jpg`](qa_sheet_2fps.jpg)** — 70 frames covering the complete `35.00 s` timeline (`00.00s`–`34.50s`) visually inspected: verifies warm complementary negative inversion (`01.00s`), full waterfall margins (`04.50s`–`05.50s`), split glides & organic 35mm film burn (`09.00s`), 4-clip real-cinema flashback (`11.00s`–`13.00s`), whip-pans, step-push, 4K macro eye scramble (`17.50s`–`18.50s`), darkroom breath (`19.00s`–`19.50s`), projector roll corridor (`22.50s`–`25.00s`), rain ripples whip-pan (`26.00s`–`28.50s`), winter harbor waterfall (`29.00s`–`32.50s`), and moonlit lake evaporation coda (`33.00s`–`34.50s`).
3. **10 FPS Transition Micro-Strips:**
   - [`qa_strip_10fps_burn_doors.jpg`](qa_strip_10fps_burn_doors.jpg) — Warm 35mm emulsion burn sweeping out of `"BaLLroom"` directly into the `"YOUR Doors"` calligraphic reveal (`08.60s`–`09.50s`).
   - [`qa_strip_10fps_eye_macro.jpg`](qa_strip_10fps_eye_macro.jpg) — Seeded letter scramble resolving crisply over real 4K macro blinking eye cinema footage (`17.40s`–`18.30s`).
   - [`qa_strip_10fps_coda_evap.jpg`](qa_strip_10fps_coda_evap.jpg) — Poetic letter-by-letter evaporation of `"DeCeMBer"` and quiet epilogue reveal over the real moonlit pine lake (`33.20s`–`34.10s`).
