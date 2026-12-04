<!-- [Modified by Gemini - 2026-12-05] Gainmotion Skill #09 (editorial-loop-lyric) — Verified Showcase QA Report -->
# Visual & Numeric QA Report — Skill #09 (`editorial-loop-lyric`)

## 1. Audited Showcase Output

| Field | Measured Value |
| :--- | :--- |
| **Showcase Video** | [`eighteen_editorial_loop_sample.mp4`](eighteen_editorial_loop_sample.mp4) (`21.64 MB`) |
| **Manifest** | [`../engine/songs/eighteen_editorial_loop.json`](../engine/songs/eighteen_editorial_loop.json) (`"theme_mode": "auto"`, zero manual `theme` block) |
| **Auto-Detected Concept World** | `golden_romance_youth` (`playground_arches` corridor + `sunburst_pavilion` portal + `sunburst_heart` emblem + `love_letter_polaroid` 3D props) |
| **Resolution & Aspect** | `1440 × 1080` (`4:3` editorial canvas) |
| **Frame Rate** | Constant `60/1 fps` (`r_frame_rate == avg_frame_rate == 60/1`, `2,700` frames) |
| **Video Codec & Color** | H.264 (`libx264`), `yuv420p`, full **BT.709** (`color_space=bt709`, `color_primaries=bt709`, `color_transfer=bt709`) |
| **Audio Stream** | AAC, `194.6 kbps`, `44.1 kHz`, stereo (`2 ch`), duration `45.0000 s` |
| **A/V Sync Drift** | **`0.0 ms`** (`video_duration_s == audio_duration_s == 45.0 s`) |

---

## 2. Hard Automated QA Gate Results (`10 / 10 PASS`)

Metrics captured via `engine/qa_tools.py` and `shared/tools/video_qa.py` (full JSON stored in [`qa_metrics.json`](qa_metrics.json)):

| # | Gate | Threshold | Measured | Status |
| :-: | :--- | :---: | :---: | :---: |
| 1 | `resolution_1440x1080` | `1440 × 1080` | `1440 × 1080` | **PASS** |
| 2 | `fps_60_1` | Constant `60/1` | `60/1` (`avg 60/1`) | **PASS** |
| 3 | `pix_fmt_yuv420p` | `yuv420p` | `yuv420p` | **PASS** |
| 4 | `bt709_full` | `bt709` × 3 | `bt709 / bt709 / bt709` | **PASS** |
| 5 | `aac_44100_stereo` | AAC `44.1 kHz` 2 ch | AAC `44.1 kHz` 2 ch (`194.6k`) | **PASS** |
| 6 | `av_drift_le_15ms` | `<= 15.0 ms` | **`0.0 ms`** | **PASS** |
| 7 | `video_qa_clean` | `failed: []` | **`failed: []`** (`still 0.50 s`, `shot 11.0 s`, `silence 0.0 s`) | **PASS** |
| 8 | `jerk30_le_2_2` | `<= 2.2` | **`0.740`** (`ctr 1.128`) | **PASS** |
| 9 | `near_static10_le_6pct` | `<= 6.0%` | **`2.67%`** (`ctr 2.90%`) | **PASS** |
| 10 | `slow_flow_le_38pct` | `<= 38.0%` | **`31.13%`** (`flow_p50 3.156`, `flow_p90 11.606`) | **PASS** |

### Additional `video_qa.py` & Luma Telemetry
- **Peak Headroom:** `-2.5 dB` *(limit `<= -0.5 dB` — clean headroom, zero digital clipping)*
- **Mean Loudness / Active Segments:** `-16.0 dB` / `-13.4 dB`
- **Longest Silence / Silence %:** `0.0 s` / `0.0%`
- **Mean Luma / Peak Flash Frames:** `mean_luma 36.51`, `max_luma 249.70`, `white_gt242: 15` *(intentional Act 2C light card inversion & Act 4 film-burn plateau only)*

---

## 3. Visual Inspection Proofs (All Inspected)

1. **[`preview_hero.jpg`](preview_hero.jpg)** — 8 crisp keyframes spanning Acts 1 through 6: zero clipped letters, zero overlapping graphics, clean golden-hour editorial balance.
2. **[`six_worlds_showcase.jpg`](six_worlds_showcase.jpg)** — Visual proof of all **6 auto-theme code-only concept worlds** (`golden_romance_youth`, `haunted_noir_winter`, `celestial_midnight_dream`, `nostalgic_analog_memory`, `heartbreak_crimson_rain`, `neon_cyber_pulse`), confirming distinct corridors, portals/emblems, and 3D props with zero AI image generation and zero emblem/text collision.
3. **[`qa_sheet_2fps.jpg`](qa_sheet_2fps.jpg)** — Full 90-frame (`2 fps`, `0.00 s` to `44.50 s`) continuity overview verifying smooth progression across all 7 acts and clean return to the Act 1 orbital arc at `t = 44.50–45.00 s`.
4. **10 fps Transition Micro-Strips:**
   - [`qa_strip_10fps_cardflip.jpg`](qa_strip_10fps_cardflip.jpg) (`7.60–10.30 s`) — Smooth rotational Act 2C dark-to-light card flip (`-106°`) into Act 2D kinetic striped bars (`from the`).
   - [`qa_strip_10fps_corridor_portal.jpg`](qa_strip_10fps_corridor_portal.jpg) (`12.60–15.30 s`) — Vertical crane handoff from sunlit golden `playground_arches` + swaying swing into the `sunburst_pavilion` & `sunburst_heart` portal.
   - [`qa_strip_10fps_ribbons_vortex.jpg`](qa_strip_10fps_ribbons_vortex.jpg) (`33.70–36.40 s`) — Crisp `55 ms` Act 5B snap zoom-out (`holding you`) dissolving smoothly into the 3D `love_letter_polaroid` vortex.

---

## 4. Audio Verification Honesty Statement

> **Verification Scope:** Automated QA (`ffprobe` + `shared/tools/video_qa.py`) verified the audio stream **numerically** (AAC `44.1 kHz` stereo, `194.6 kbps`, peak `-2.5 dB`, mean `-16.0 dB`, `0.0 s` silence, `0.0 ms` A/V drift). AI agents do not listen to audio waveforms directly; human listening inspection is recommended whenever swapping in a new song or custom vocal sync.
