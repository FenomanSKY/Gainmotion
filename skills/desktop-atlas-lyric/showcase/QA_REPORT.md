<!-- [Modified by Gemini - 2026-12-05] Gainmotion Skill #10 (desktop-atlas-lyric) — Verified Showcase QA Report -->
# QA Report — Skill #10 (`desktop-atlas-lyric`) Showcase

- **Showcase File:** [`on_my_way_atlas_sample.mp4`](on_my_way_atlas_sample.mp4)
- **Song Excerpt:** *Alan Walker, Sabrina Carpenter & Farruko — On My Way* (`37.20 s`, `blood_moon_ember` procedural theme, zero external images)
- **Engine:** OpenGL 3.3 Core Hybrid (`ModernGL`, `4× MSAA`, `4×–6×` Float16 shutter, PCHIP splines, pure PIL vector UI icons)
- **Unit & Integration Test Suite:** `python -I -B skills/desktop-atlas-lyric/engine/test_engine.py` — **5 / 5 PASS**
- **Overall Showcase QA Verdict:** **11 / 11 GATES PASS** (raw JSON: [`qa_metrics.json`](qa_metrics.json))

---

## 1. Stream & Broadcast Color Verification (`ffprobe`)

| Check | Measured Value | Status |
| :--- | :--- | :---: |
| Resolution | `1080 × 1080` (even integers) | **PASS** |
| Frame Rate | `60/1` CFR (`r_frame_rate == avg_frame_rate == 60/1`, `2,232` frames) | **PASS** |
| Pixel Format & Color Tags | `yuv420p` · `bt709 / bt709 / bt709` (`tv` range) | **PASS** |
| Audio Stream | `aac`, `44,100 Hz`, `2 ch` stereo | **PASS** |
| Video / Audio Duration | `37.200000 s` / `37.200000 s` | **PASS** |
| A/V Sync Drift | **`0.0 ms`** (`<= 15.0 ms`) | **PASS** |
| File Size | `20.52 MB` | **PASS** |

---

## 2. Audio & Continuity Audit (`shared/tools/video_qa.py`)

> **Audio Verification Honesty:** AI agents cannot listen to audio directly. All audio metrics below were verified strictly via `ffprobe` and `shared/tools/video_qa.py`; human listening inspection is recommended before public release.

| Metric | Measured Value | Limit / Gate | Status |
| :--- | :---: | :---: | :---: |
| `video_qa.py` Failed Gates | **`[]`** | `[]` | **PASS** |
| Mono-Downmix Peak | **`-2.3 dB`** | `<= -1.95 dB` (0 clipping) | **PASS** |
| Mean Loudness | `-14.3 dB` | — | **PASS** |
| Longest Silence | **`0.0 s`** | `<= 1.0 s` | **PASS** |
| Longest Still Segment | **`0.0 s`** | `<= 2.0 s` | **PASS** |
| Longest Single Shot | **`3.0 s`** | `<= 12.0 s` | **PASS** |

---

## 3. Unified 30 FPS Motion & Exposure Telemetry (`qa_tools.py`, `240×240`)

| Metric | Measured Value | Gate | Status |
| :--- | :---: | :---: | :---: |
| `mean_luma` (0–255) | `81.00` | Balanced dark-UI + print range | **PASS** |
| `dark_lt10` / `white_gt242` | `9` (outro black fade) / **`0`** | `white_gt242 <= 2` | **PASS** |
| `pct_slow_flow < 1.5` (`p90` flow) | **`15.78%`** | `<= 28.0%` | **PASS** |
| `flow p10 / p25 / p50 / p90` | `1.185 / 2.045 / 3.238 / 13.334` | Dynamic continuous flow + whips | **PASS** |
| `diff_cv` | `0.711` | Rhythmic velocity contrast | **PASS** |
| `mean_jerk_30fps` | **`1.027`** | `<= 2.4` | **PASS** |
| `10 fps center near_static < 0.15` | **`0.00%`** | `<= 3.0%` | **PASS** |

---

## 4. Visual Sign-Off Proofs (All Visually Inspected)

1. **[`preview_hero.jpg`](preview_hero.jpg)** — 8/8 showcase keyframes verified visually (`00.93s` Desktop & Spotify, `04.65s` Google Pill Track, `10.60s` VS Code IDE, `13.95s` Atlas Medallion `"TAKE AIM AND FIRE AWAY"`, `17.15s` Horizon Mirror Split `"SAFE"`, `25.18s` Blood Moon Obsidian Monument `"BLOOD MOON ON THE RISE"`, `28.46s` Editorial Press `"IN MY EYES"`, `35.86s` Living Broadsheet on Oak Desk): zero missing-glyph boxes, zero clipped captions, crisp radial arc readability.
2. **[`qa_sheet_2fps.jpg`](qa_sheet_2fps.jpg)** — 75 frames across the full `37.20 s` timeline verified visually: all 12 linked worlds, 24 pure PIL vector icons, 5-star Maps Place Card, unclipped Social Feed, and 6 distinct chiaroscuro living photos confirmed clean.
3. **10 FPS Transition Strips:**
   - [`qa_strip_10fps_desktop_google.jpg`](qa_strip_10fps_desktop_google.jpg) — Smooth `6×` shutter desktop-to-editor-to-Google whip-pan.
   - [`qa_strip_10fps_horizon_quick.jpg`](qa_strip_10fps_horizon_quick.jpg) — Rising luminous mirror horizon morphing straight into the Win11 Quick Settings `>` chevron.
   - [`qa_strip_10fps_living_desk.jpg`](qa_strip_10fps_living_desk.jpg) — Live broadsheet headline typing, on-beat chiaroscuro photo switch, and 3D aerial pullback onto warm rustic dark-oak wood planks.
