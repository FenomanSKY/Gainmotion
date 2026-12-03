<!-- [Modified by Gemini - 2026-12-03] Independent Verification & Visual QA Report for Gainmotion Skill #04 (os-world-lyric) Showcase -->
# QA Report — `os-world-lyric` Showcase (`perfection_sample.mp4`)

> **Audio Verification Disclosure:** Because AI agents cannot listen to audio directly, all audio findings below (`peak_db`, `mean_db`, silence duration, sample offset, WAV correlation, and stream duration) are verified objectively from numeric telemetry (`ffprobe` + `shared/tools/video_qa.py`). Human listening verification is recommended before public release.

---

## 1. Stream & Encoding Verification (`ffprobe` + `video_qa.py`)

| Check | Measured Result | Target Standard | Status |
| :--- | :--- | :--- | :---: |
| **Showcase File** | [`perfection_sample.mp4`](perfection_sample.mp4) (`25,160,110 bytes` / `25.16 MB`) | `< 30 MB` | **PASS** |
| **Resolution & Frame Rate** | `1080×1080` · constant `60/1 fps` (`3,216` frames) | Even dims · `60/1 fps` | **PASS** |
| **Video Codec & Color** | H.264 `yuv420p` · `bt709 / bt709 / bt709` (`color_space / transfer / primaries`) | H.264 `yuv420p` BT.709 | **PASS** |
| **Audio Stream** *(numeric)* | AAC stereo `44,100 Hz` · `193.6 kbps` (`2,310` AAC frames) | AAC `192k` `44.1 kHz` stereo | **PASS** |
| **A/V Duration & Sync Drift** | Video `53.600000 s` · Audio `53.600000 s` · **`0.0 ms` drift** | `0 ms` drift | **PASS** |
| **Decoded Audio vs. Source WAV** *(numeric)* | `0 / 0 / 0` sample offset at `1.4 / 27.6 / 51.4 s` (correlation `0.99958 / 0.99965 / 0.99983`) | `0` sample drift | **PASS** |
| **Audio Peak / Mean Loudness** *(numeric)* | **`-2.6 dB`** peak · `-15.7 dB` mean · `-13.5 dB` loud sections | Peak `<= -0.5 dB` | **PASS** |
| **Longest Silence / Longest Freeze** | **`0.00 s`** (`0.0%`) / **`0.00 s`** | `<= 1.0 s` / `<= 2.0 s` | **PASS** |
| **Longest Detected Shot (`33` cuts)** | **`8.8 s`** (starts `37.2 s`) | `<= 12.0 s` | **PASS** |
| **`video_qa.py` `failed` List** | **`[]`** | `[]` | **PASS** |

---

## 2. Motion Smoothness Telemetry (`qa_metrics.json`)

Measured using `engine/qa_tools.py` (difference threshold `0.15`, `CENTER` crop `50% × 50%`). All `3,216` frames were rendered with **`--full-shutter`** (6× subframe evaluations per frame within a `180°` shutter window).

| Sampling Rate | Evaluated Frames | Region | `mean_diff` | `near_static_pct` | `mean_jerk` | Target | Status |
| :---: | :---: | :--- | :---: | :---: | :---: | :---: | :---: |
| **10 fps** | `536` | **FULL FRAME** | `4.1584` | **`0.00%`** | `1.8096` | `< 1.0%` | **PASS** |
| **10 fps** | `536` | **CENTER (50%×50%)** | `5.6479` | **`0.00%`** | `3.0540` | `< 1.0%` | **PASS** |
| **30 fps** | `1,608` | **FULL FRAME** | `1.9296` | **`0.19%`** | **`0.2301`** | Ultra-smooth | **PASS** |
| **30 fps** | `1,608` | **CENTER (50%×50%)** | `2.5755` | **`0.37%`** | **`0.4486`** | Ultra-smooth | **PASS** |

---

## 3. Direct Visual Inspection Summary

All visual proof sheets in `showcase/` were directly inspected frame-by-frame:
- [`preview_hero.jpg`](preview_hero.jpg) — 8-panel GitHub hero grid decoded directly from `perfection_sample.mp4`.
- [`preview_sheet_10scenes.jpg`](preview_sheet_10scenes.jpg) — Complete 10-scene pre-render verification grid.
- [`qa_sheet_2fps.jpg`](qa_sheet_2fps.jpg) — Full `2 fps` contact sheet (`107` tiles, `00.00 s – 53.00 s`).
- [`qa_strip_10fps_intro.jpg`](qa_strip_10fps_intro.jpg) — `10 fps` intro & VS Code diagonal golden light-slash (`05.45 s – 05.65 s`).
- [`qa_strip_10fps_transition.jpg`](qa_strip_10fps_transition.jpg) — `10 fps` strip verifying iMessage reply pan, Pages petals, Notes, Vinyl warm flash, **Calendar → Control Center screen-space locked star match-cut (`30.55 s – 31.15 s`)**, `92%`/`100%` sliders, and radiant golden `iris` starburst into Lock Screen (`46.20 s – 46.50 s`).
- [`qa_strip_10fps_bestpart.jpg`](qa_strip_10fps_bestpart.jpg) — `10 fps` closing strip confirming `Perfection` entrance right on cue (`49.68 s`), `11:11` clock, orbital rings, perched sitting figure + miniature heart, and live motion through the audio tail.

### Key Fixes Applied Before Final Render
1. Re-calibrated `vscode_3d` camera framing so macOS traffic lights, gutter numbers, and all 4 syntax lines remain legible during line breaks.
2. Moved Calendar's star anchor to the right of the event card so the event title never collides with the match-cut icon.
3. Added smooth `tail_gain` cushioning + latency-compensated `alimiter` (`level=disabled:latency=1`) and explicit `x264-params` BT.709 VUI flags to eliminate a `0.05 s` tail silence and ensure all three BT.709 tags are written cleanly.
4. Tuned `symbolic_poster` → `lock_screen_outro` starburst `iris` transition to keep maximum detected shot length safely at `8.8 s` (`<= 12.0 s`).

---

## 4. Reusability & Portability Verification (`test_engine.py`)

`python skills/os-world-lyric/engine/test_engine.py` passes **3/3 tests**:
1. `test_font_roles_and_10_scene_registry` — Confirms all 10 scene types and all 11 cross-OS font faces resolve cleanly.
2. `test_showcase_manifest_portability` — Loads `engine/songs/perfection.json` using relative paths only (`../../showcase/perfection_sample.mp4`, `perfection_lyrics.json`, `perfection_rms_60fps.json`).
3. `test_synthetic_second_song_all_10_scenes_and_mp4` — Renders a completely different synthetic song (*Northern Tide — Sable Quay*, reordered 10 scenes, custom compass PNG material override, maritime blue palette, `77%`/`88%` sliders) to a 240-frame `320×180 @ 24 fps` BT.709 + AAC stereo MP4 via OpenGL 3.3 GPU and verifies every stream via `ffprobe`.
