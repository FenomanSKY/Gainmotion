<!-- [Modified by Gemini - 2026-12-04] Gainmotion Skill #06 (kinetic-3d-sculpture) — Verified Showcase QA Report -->
# Showcase QA Report — Skill #06 (`kinetic-3d-sculpture`)

> **Showcase Asset:** [`somebody_to_you_3d_sample.mp4`](somebody_to_you_3d_sample.mp4) (*The Vamps ft. Demi Lovato — Somebody To You*, `22.900 s`)  
> **Portable Manifest:** [`../engine/songs/somebody_to_you.json`](../engine/songs/somebody_to_you.json)  
> **Visual Proofs:** [`preview_hero.jpg`](preview_hero.jpg) · [`qa_sheet_2fps.jpg`](qa_sheet_2fps.jpg) · [`qa_strip_10fps_opening.jpg`](qa_strip_10fps_opening.jpg) · [`qa_strip_10fps_climax.jpg`](qa_strip_10fps_climax.jpg) · [`qa_metrics.json`](qa_metrics.json)

---

## 1. Container, Video & Audio Sync (`ffprobe` + `shared/tools/video_qa.py`)

> **Audio Verification Honesty:** AI agents cannot listen to audio directly. Audio headroom, loudness, silence, and A/V drift below were verified numerically using `ffprobe` and `shared/tools/video_qa.py`.

| Check | Measured Value | Target / Gate | Status |
| :--- | :--- | :--- | :---: |
| **Resolution & Aspect** | `1920 × 1080` (16:9) | Even dimensions | **PASS** |
| **Frame Rate & Count** | Constant `60/1` CFR (`1,374` frames, `22.900 s`) | Constant `60/1` CFR | **PASS** |
| **Pixel Format & Color** | `h264`, `yuv420p`, `bt709 / bt709 / bt709`, `tv` range | Full BT.709 limited | **PASS** |
| **Audio Stream** | `aac`, `192.4 kbps`, `44,100 Hz`, stereo (`2 ch`) | AAC `192k` 44.1 kHz stereo | **PASS** |
| **A/V Duration Drift** | **`0.02 ms`** (`22.9000 s` video vs `22.9000 s` audio) | `<= 5.0 ms` | **PASS** |
| **File Size** | `29.57 MiB` (`31,009,410` bytes) | `< 30 MiB` | **PASS** |
| **`video_qa.py` Gate*** | `failed: []` · peak `-2.0 dB` · mean `-12.3 dB` · silence `0.0 s` · still `0.0 s` · max shot `2.3 s` | `failed: []` | **PASS** |

---

## 2. Zero-Pause Optical Flow & Motion Smoothness (`qa_tools.py`, 30 fps Farneback)

| Motion / Lighting Metric | Measured Value | Gate | Status |
| :--- |---:|---:|:---:|
| **`pct_slow_flow_lt_1_5`** *(camera pauses)* | **`6.27%`** | `<= 8.0%` | **PASS** |
| **`pct_slow_diff_lt_3_0`** | **`11.08%`** | Low pause ratio | **PASS** |
| **`flow p10 / p25 / p50 / p75 / p90`** | `1.77 / 2.60 / 3.97 / 5.98 / 7.88` | Continuous flow | **PASS** |
| **`diff_cv`** *(stop-burst volatility)* | **`0.611`** | Smooth velocity | **PASS** |
| **`30 fps FULL / CENTER mean_jerk`** | **`0.442 / 0.944`** | `FULL <= 1.0` | **PASS** |
| **`10 fps near_static (<0.15)` FULL / CTR** | **`0.00% / 0.00%`** | `< 1.0%` | **PASS** |
| **`mean_luma` / `min_luma` / `dark<10`** | `40.20 / 29.06 / 0` | `dark == 0` | **PASS** |
| **3D Stacko Tower Geometry** | 24 core blocks orthogonal `90°` (`max_radius = 2.56`), `0` same-plane collisions | Interlocking tower | **PASS** |

---

## 3. Standalone Unit & Portability Tests (`test_engine.py`)

Executed with `python -I -B skills/kinetic-3d-sculpture/engine/test_engine.py`:
- `[1/3] PASS` cross-OS bold font discovery
- `[2/3] PASS` synthetic second-song portrait render (`288×512 @ 30 fps`, 96 frames, `--previews` sheet, 6× shutter exposures, full BT.709, AAC 44.1 kHz stereo, `0.0 ms` drift, wave reveal + zero-pause velocity assertions, RGB face color check)
- `[3/3] PASS` bundled `songs/template_song.json` and `songs/somebody_to_you.json` schema, strict 90° Stacko orthogonality, compact tower radius, and optional `layout="open"` compatibility

---

## 4. Visual Audit Summary

Inspected all 8 panels of [`preview_hero.jpg`](preview_hero.jpg), all 46 tiles of [`qa_sheet_2fps.jpg`](qa_sheet_2fps.jpg), 33 tiles of [`qa_strip_10fps_opening.jpg`](qa_strip_10fps_opening.jpg), and 29 tiles of [`qa_strip_10fps_climax.jpg`](qa_strip_10fps_climax.jpg):
- **Interlocking 3D Stacko Tower (`layout: "stacko"`):** Every lyric block locks squarely (`±90°` / `180°` / flush vertical tiers) onto a compact central monument instead of drifting randomly in space — forming clean 3-tier openings (`YEAH / ALL I WANNA BE / all I`), 90° cross-beams (`+`), flush red-over-white tiers (`TO YOU` over `is somebody`), flat 90° floor-tilt bases (`all I ever` / `wanna be`), and a dense 24-block Stacko backdrop behind the final `TO YOU`.
- Crisp white (`#FFFFFF`) and crimson (`#E41026`) SDF glyphs with solid 3D contour extrusion walls across all camera angles and zero intersecting letters on the final hero word.
- Smooth `0 → 1` anticipation-overlapped letter bloom with C² dolly-arc glides across parallel Stacko tiers (`full_jerk30 = 0.442`), Cobalt-Blue additive optical flares, and clean lens Z-fly-through (`is somebody` → `TO YOU`).
