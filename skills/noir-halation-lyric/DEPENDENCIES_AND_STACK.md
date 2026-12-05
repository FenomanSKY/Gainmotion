<!-- [Modified by Gemini - 2026-12-05] Gainmotion Skill #11 (noir-halation-lyric) — Dependencies & Rendering Stack -->
# Dependencies & Rendering Stack — Skill #11 (`noir-halation-lyric`)

## 1. Core Rendering Platform

| Layer | Technology | Role |
| :--- | :--- | :--- |
| **35mm Darkroom GPU Compositor** | **Python 3 + OpenGL 3.3 Core (`ModernGL` + `glcontext`)** | Hardware-accelerated standalone offscreen pipeline: packed single-channel glyph atlas (`up to 4096×4096`), 2-tier separable Gaussian halation bloom (`1/4` near + `1/12` far), full-resolution (`1440×1080`) real-cinema FBO (`plate.frag`), 35mm darkroom optics shader (`optics.frag`), and direct GPU **BT.709 YUV420P packer (`PACK`)** streaming raw planar frames straight to FFmpeg |
| **Real Cinema Footage & Photography Ingestion** | **OpenCV (`cv2.VideoCapture`) + Pillow (`PIL.Image`)** | Native playback of real moving cinema clips (`.mp4`, `.mov`, `.webm`, `.mkv`) with smooth ping-pong looping and real still photography (`.jpg`, `.png`, `.webp`, `.bmp`) with LANCZOS aspect-fill cropping, panchromatic darkroom grading, per-clip `footage_crop`, `footage_offset_s`, `footage_speed`, and `footage_gain` |
| **Mixed Calligraphic Typography** | **Pillow (`ImageFont`) + NumPy** | Mixed-role glyph-level typesetting combining calligraphic swash capitals (`script`) inline with editorial `serif`, heavy `sans`, and `hero` letterforms, supporting `swash_indices[]`, `tracking_extra`, deterministic seeded character scramble (`random_ranks`), and reverse letter-by-letter evaporation (`reverse_reveal`) |
| **Video & Broadcast Audio Mastering** | **FFmpeg + FFprobe** *(external CLI binary)* | Raw YUV420P GPU pipe → H.264 `yuv420p` constant `60/1 fps` (`-fps_mode cfr`) full **BT.709** (`bt709/bt709/bt709`, `tv` range) + iterative post-encode AAC `192k 44.1 kHz` stereo peak calibration (`-2.5 dB` target window `-3.5` to `-1.5 dB`, `0.0 ms` drift) with automatic AMD `h264_amf` or portable `libx264` selection (`--encoder auto|x264|amf`) |
| **Automated QA & Visual Proofs** | **`engine/qa_tools.py` + `shared/tools/video_qa.py`** | Stream & color-tag verification (`ffprobe`), loudness/silence/stillness audit (`video_qa.py`), 30 fps Farneback optical flow / jerk / dark-floor luma telemetry, 10 fps near-static audit, 8-panel ASCII hero grid, 2 fps contact sheet, and 3 × 10 fps transition micro-strips |

---

## 2. Python Packages (`engine/requirements.txt`)

```text
moderngl>=5.10.0
glcontext>=3.0.0
numpy>=1.26.0
opencv-python>=4.9.0
Pillow>=10.3.0
```

External CLI binaries required on `PATH`: `ffmpeg` and `ffprobe`.

---

## 3. Four-Role Cross-OS Typography Matrix (`engine/typography.py`)

`font_files()` automatically searches Windows (`%WINDIR%\Fonts` and user font directories), macOS (`/System/Library/Fonts`, `/Library/Fonts`), and Linux (`/usr/share/fonts`, `/usr/local/share/fonts`, `~/.local/share/fonts`) with graceful cross-OS fallbacks — zero hardcoded user paths:

| Role | Windows Priority | macOS Fallback | Linux Fallback | Usage |
| :--- | :--- | :--- | :--- | :--- |
| **`script`** | `ITCEDSCR.TTF` → `VLADIMIR.TTF` → `PALSCRI.TTF` → `VIVALDII.TTF` | `SnellRoundhand.ttc` → `Zapfino.ttf` | `URWChanceryL-MediItal.otf` → `LiberationSerif-Italic.ttf` → `DejaVuSerif-Italic.ttf` | Inline calligraphic swash letters selected by `swash_indices[]` |
| **`serif`** | `BASKVILL.TTF` → `GARA.TTF` → `times.ttf` → `georgia.ttf` | `Georgia.ttf` → `Times.ttc` | `LiberationSerif-Regular.ttf` → `DejaVuSerif.ttf` | Primary lyric display (`serif_swash`), waterfalls, whip-pans, projector rolls, silver coda |
| **`sans`** | `arialbd.ttf` → `segoeuib.ttf` → `bahnschrift.ttf` | `Arial Bold.ttf` → `Helvetica.ttc` | `LiberationSans-Bold.ttf` → `DejaVuSans-Bold.ttf` | `step_push`, `eye_scramble`, `scattered_finale`, uppercase satellites, epilogue |
| **`hero`** | `arial.ttf` → `segoeuib.ttf` | `Arial.ttf` → `Helvetica.ttc` | `LiberationSans-Regular.ttf` → `DejaVuSans.ttf` | Monumental `hero_flashback` & `editorial_spread` centerpiece (`hero_sans_swash`) |

---

## 4. Real-Cinema Media Pipeline vs. Built-In Fallback Plates

1. **Primary Production Path — Real Footage & Real Photography (`footage_path`, `plate == 99`):**
   - Supply any relative `.mp4`, `.mov`, `.webm`, `.jpg`, `.jpeg`, `.png`, or `.webp` path on `hero_flashback.clips[]`, `eye_scramble`, `projector_roll`, `whip_pan`, `stacked_waterfall`, `darkroom_interlude.clips[]`, `duet_echo`, `crescendo_strobe.beats[]`, `editorial_spread`, or `silver_coda`.
   - Video clips decode smoothly at source FPS with ping-pong looping (`period = (total - 1) * 2`) so short clips never jump abruptly; still photographs crop cleanly to aspect ratio via LANCZOS and stay cached in VRAM.
   - `plate.frag` develops real media directly into matching 35mm panchromatic darkroom contrast, grain-ready density, and silver-cyan / neutral eye-slate tinting.
2. **Zero-Asset Portability Path — 15 Built-In Fallback Plates (`plate`):**
   - When `footage_path` is omitted, any slot can reference one of 15 built-in procedural/matte plates (`plates.py:NAMES`):
     `silhouette_foliage`, `ocean_waves`, `reaching_hands`, `backlit_couple`, `winter_streetlight`, `snow_pines`, `rain_window`, `bare_branches`, `macro_eye`, `macro_eye_winter`, `ballroom_chandelier`, `rose_doorway`, `empty_hallway_floor`, `contact_sheet_memories`, `frozen_lake_moon`.
   - This guarantees every starter manifest and `test_engine.py` runs completely offline with zero external downloads.

---

## 5. Supporting Reference Skills & Shared Tools

- **`shared/reference-skills/kinetic-mograph-master/SKILL.md`** — Overlapping cadence principles, contrast pacing, and honest visual QA standards.
- **`shared/tools/extract_audio_features.py`** — Extracts 60 fps RMS envelopes and optional Faster-Whisper word-level timestamps for new songs.
- **`shared/tools/video_qa.py`** — Automated broadcast audio peak, silence, stillness, and shot-length auditor.
