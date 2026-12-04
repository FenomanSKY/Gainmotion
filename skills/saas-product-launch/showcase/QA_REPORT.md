<!-- [Modified by Gemini - 2026-12-05] Showcase QA Report for Gainmotion Skill #08 (saas-product-launch — Obsidian Showcase) -->
# QA Report — Skill #08 (`saas-product-launch`, Showcase: Obsidian)

**Verdict: PASS (100% Broadcast, Photometric, Motion, Continuity, and Visual Gates) · 2026-12-05**

- **Showcase Video:** [`obsidian_launch_sample.mp4`](obsidian_launch_sample.mp4) (`12.94 MB`, `1920×1080 @ 60/1 fps`, `1,150` frames, `19.1667 s`)
- **Manifest:** [`../engine/manifests/obsidian_showcase.json`](../engine/manifests/obsidian_showcase.json) (100% data-driven JSON, zero hardcoded brand strings)
- **Visual Proofs:** [`preview_hero.jpg`](preview_hero.jpg) (8 labeled panels) · [`qa_sheet_2fps.jpg`](qa_sheet_2fps.jpg) · [`qa_strip_10fps_iris_map.jpg`](qa_strip_10fps_iris_map.jpg) · [`qa_strip_10fps_trail_tabs.jpg`](qa_strip_10fps_trail_tabs.jpg) · [`qa_strip_10fps_phone_cards_lockup.jpg`](qa_strip_10fps_phone_cards_lockup.jpg) · [`qa_metrics.json`](qa_metrics.json)

---

## 1. Stream & Broadcast Verification (`ffprobe`)

| Stream Field | Measured Value | Contract Target | Status |
| :--- | :--- | :--- | :---: |
| Resolution & Codec | `1920×1080` · `h264` (High) | `1920×1080` H.264 High | PASS |
| Frame Rate (`r` / `avg`) & Count | `60/1` / `60/1` · `1,150` frames | Constant `60/1` CFR | PASS |
| Pixel & Color Pipeline | `yuv420p` · `tv` · `bt709 / bt709 / bt709` | Full BT.709 `tv` range | PASS |
| Audio Stream | `aac` (LC) · `44100 Hz` · `2 ch` · `194.6 kbps` | AAC `~192k` `44.1 kHz` stereo | PASS |
| Video / Audio Duration & Drift | `19.1667 s` / `19.1667 s` · **`0.0 ms`** | `av_drift_ms <= 2.0 ms` | PASS |
| File Size | `12.94 MB` | `< 30 MB` | PASS |

---

## 2. Photometry, Full-Bleed & 30 FPS Motion Audit (`engine/qa_tools.py`)

| Metric | Measured Value | Target | Status |
| :--- | :---: | :---: | :---: |
| `mean_luma` | `211.92` | `198 – 228` | PASS |
| `min_luma` / `max_luma` | `7.12` / `236.77` | Soft studio cloud + dark CRT | PASS |
| `dark_lt10_frames` | `1` *(Scene 6 dark exit only)* | `<= 6` | PASS |
| `white_gt242_frames` | `0` | `0` | PASS |
| `top_border_luma_p50` / `bot_border_luma_p50` | `239.20` / `235.45` | 100% full-bleed (0 letterbox) | PASS |
| `pct_slow_flow_lt1_5` | **`64.98%`** | `38% – 68%` | PASS |
| `pct_slow_diff_lt3_0` | `52.96%` | Diagnostic | PASS |
| `flow_p50` / `flow_p90` | **`0.821`** / **`8.390`** | `0.40–2.80` / `6.50–16.00` | PASS |
| `mean_jerk_30fps_full` | **`2.831`** | `<= 4.20` | PASS |
| `mean_jerk_30fps_center` | `3.580` | Diagnostic | PASS |
| `near_static_10fps` (FULL / CENTER) | `7.85%` / `6.81%` | Diagnostic | PASS |

---

## 3. Continuity & Audio Verification (`shared/tools/video_qa.py`)

> **Audio Honesty Note:** AI agents cannot physically listen to audio. All audio quality indicators (`peak_db`, `mean_db`, `loud_part_db`, `longest_silence_s`, `av_drift_ms`) are verified strictly from numeric `ffprobe` and `shared/tools/video_qa.py` measurements; human listening confirmation is recommended for custom voiceover mixes.

| `video_qa.py` Metric | Measured Value | Limit | Status |
| :--- | :---: | :---: | :---: |
| `peak_db` | `-2.5 dB` | `<= -0.5 dB` | PASS |
| `mean_db` / `loud_part_db` | `-18.4 dB` / `-14.3 dB` | Diagnostic | PASS |
| `longest_silence_s` (`silence_pct`) | `0.15 s` (`1.8%`) | `<= 1.0 s` | PASS |
| `longest_still_s` | `1.17 s` *(Scene 9 hero hold)* | `<= 2.0 s` | PASS |
| `longest_shot_s` (`cut_count`) | `5.8 s` (`33` cuts) | `<= 12.0 s` | PASS |
| **`failed`** | **`[]`** | **`[]`** | **PASS** |

---

## 4. Visual Inspection & Regression Suite

- **Visual Check (`preview_hero.jpg`, `qa_sheet_2fps.jpg`, & all three `10 fps` strips):**
  - 8/8 hero panels in `preview_hero.jpg` verified clean, crisp, and symmetrically framed with zero cropped text, zero clipped edges, and zero watermarks.
  - Progressive violet sonar iris (`01.10s–01.30s`), centered persistent 2D Bezier trail icons (`03.20s–05.30s`), 6 violet web mockup cards + left whip-pan (`05.40s–06.50s`), dark CRT `"context disappears"` (`09.50s–10.00s`), 3D titanium smartphone + 5 orbiting/vacuumed icons (`11.10s–13.50s`), 3 pastel cards with clipped icons + `"Grow together"` pull-back (`13.70s–16.30s`), and Obsidian crystal + `"Think. Connected."` lockup (`16.50s–19.00s`) all verified clean.
- **Unit Test Suite (`python -I -B skills/saas-product-launch/engine/test_engine.py`):** **5/5 PASS** (`ALL SAAS-PRODUCT-LAUNCH ENGINE TESTS PASSED!`) covering cross-OS font discovery, negative schema validation, 9-scene GPU sweep across both bundled manifests (`obsidian_showcase.json` & `template_launch.json`), CLI `--previews-only` relative-path smoke test, and synthetic 1080p60 BT.709 encode + `video_qa.py`.
