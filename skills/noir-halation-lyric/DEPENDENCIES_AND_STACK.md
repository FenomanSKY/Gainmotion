<!-- [Modified by Gemini - 2026-12-06] Gainmotion Skill #11 v2.0.0 (noir-halation-lyric) — Dependencies & Rendering Stack -->
# Dependencies & Rendering Stack — Skill #11 (`noir-halation-lyric` v2)

## 1. Core Rendering Platform

| Layer | Technology | Role |
| :--- | :--- | :--- |
| **Hybrid 2D/3D GPU Darkroom Studio** | **Python 3 + OpenGL 3.3 Core (`ModernGL` + `glcontext`)** | Hardware-accelerated standalone offscreen pipeline (`gpu.py`): `4× MSAA` letter renderbuffer, **adaptive `4×/8×/12×` Float16 optical shutter accumulator**, packed single-channel glyph atlas (`up to 4096×4096`), dual render paths (**24-slice 3D perspective mesh + 64 3D dust particles** in void vs **orthographic flat `GLYPH2D` `G == 0.0`** on real footage), 2-tier separable Gaussian halation bloom (`1/4` near + `1/12` far), full-resolution (`1440×1080`) real-cinema FBO (`plate.frag`), 35mm darkroom optics shader (`optics.frag`), and direct GPU **BT.709 YUV420P packer (`PACK`)** |
| **Continuous 3D Camera & Spline Kinematics** | **`camera3d.py` (NumPy + Fritsch-Carlson `C¹` PCHIP)** | Shape-preserving `PchipTrack` camera interpolation (`target`, `yaw`, `pitch`, `dist`, `roll`, `fov`), organic Steadicam breathing, per-frame angular/linear velocity estimation driving adaptive `4×/8×/12×` shutter subsampling, and full-bleed camera-coupled UV transforms for real footage |
| **Flat 2D Negative-Space Layout Engine** | **`layout2d.py` + `score.py`** | Dedicated flat 2D renderer for `editorial_2d_print` and all real-footage moments (`hybrid_2d_on_footage: true`): guarantees `G == 0.0` (zero bevel/rim), left/center/right negative-space alignment, `max_w_frac` bounding, subtle rise transitions (`slide_y_px`), and seeded reverse coda evaporation |
| **Real Cinema Footage & Photography Ingestion** | **OpenCV (`cv2.VideoCapture`) + Pillow (`PIL.Image`)** | Native playback of real moving cinema clips (`.mp4`, `.mov`, `.webm`, `.mkv`) with smooth ping-pong looping and real still photography (`.jpg`, `.png`, `.webp`, `.bmp`) with LANCZOS aspect-fill cropping, panchromatic 35mm darkroom grading (`plate == 99`), per-clip `footage_crop`, `footage_offset_s`, `footage_speed`, and `footage_gain` |
| **5-Role Mixed Calligraphic & Sculptural Typography** | **Pillow (`ImageFont`) + NumPy (`typography.py`)** | Packs 5 cross-OS font roles (`script`, `serif`, `sans`, `hero`, and high-res `480 px` `monumental`) into a single GPU atlas with `swash_indices[]`, `tracking_extra`, deterministic seeded character scramble, and reverse evaporation |
| **Video & Broadcast Audio Mastering** | **FFmpeg + FFprobe** *(external CLI binary)* | Raw YUV420P GPU pipe → H.264 `yuv420p` constant `60/1 fps` (`-fps_mode cfr`) full **BT.709** (`bt709/bt709/bt709`, `tv` range) + iterative post-encode AAC `192k 44.1 kHz` stereo peak calibration (`-2.5 dB` target window `-3.5` to `-1.5 dB`, `0.0 ms` drift) with `--encoder auto|x264|amf` |
| **Automated QA & Visual Proofs** | **`engine/qa_tools.py` + `shared/tools/video_qa.py`** | Stream & color-tag verification (`ffprobe`), loudness/silence/stillness audit (`video_qa.py`), 30 fps Farneback optical flow (`p50`, `p90`, active subject `p98`), jerk, dark-floor luma, 10 fps near-static audit, 8-panel ASCII hero grid, 2 fps contact sheet, and 3 × 10 fps transition micro-strips |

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

## 3. Five-Role Cross-OS Typography Matrix (`engine/typography.py`)

`font_files()` automatically searches Windows (`%WINDIR%\Fonts` and local user font directories), macOS (`/System/Library/Fonts`, `/Library/Fonts`), and Linux (`/usr/share/fonts`, `/usr/local/share/fonts`, `~/.local/share/fonts`) with graceful cross-OS fallbacks — zero hardcoded user paths:

| Role | Windows Priority | macOS Fallback | Linux Fallback | Usage |
| :--- | :--- | :--- | :--- | :--- |
| **`script`** | `ITCEDSCR.TTF` → `VLADIMIR.TTF` → `PALSCRI.TTF` → `VIVALDII.TTF` | `SnellRoundhand.ttc` → `Zapfino.ttf` | `URWChanceryL-MediItal.otf` → `LiberationSerif-Italic.ttf` → `DejaVuSerif-Italic.ttf` | Inline calligraphic swash letters selected by `swash_indices[]` (focal capitals) |
| **`serif`** | `BASKVILL.TTF` → `GARA.TTF` → `times.ttf` → `georgia.ttf` | `Georgia.ttf` → `Times.ttc` | `LiberationSerif-Regular.ttf` → `DejaVuSerif.ttf` | Primary lyric display (`serif_swash`) in both 3D void columns and flat 2D footage prints |
| **`sans`** | `arialbd.ttf` → `segoeuib.ttf` → `bahnschrift.ttf` | `Arial Bold.ttf` → `Helvetica.ttc` | `LiberationSans-Bold.ttf` → `DejaVuSans-Bold.ttf` | Tracked uppercase headers (`sans_upper`), `sans_bold`, satellites, epilogues |
| **`hero`** | `arial.ttf` → `segoeuib.ttf` | `Arial.ttf` → `Helvetica.ttc` | `LiberationSans-Regular.ttf` → `DejaVuSans.ttf` | Monumental `hero_sans_swash` focal words (e.g., `"Doors"`) |
| **`monumental`** | `BOD_B.TTF` → `georgiab.ttf` → `timesbd.ttf` → `BASKVILL.TTF` | `Didot.ttc` → `Bodoni 72.ttc` → `Georgia Bold.ttf` | `LiberationSerif-Bold.ttf` → `DejaVuSerif-Bold.ttf` | High-resolution `480 px` architectural 3D monoliths (`P`, `D`, `S`, `R`) & giant hollow `"O"` portals |

---

## 4. Real-Cinema Media Pipeline vs. Built-In Fallback Plates

1. **Primary Production Path — Sparing Real Footage & Real Photography (`footage_path`, `plate == 99`, `<= 35%` runtime):**
   - Supply relative `.mp4`, `.mov`, `.webm`, `.jpg`, `.jpeg`, `.png`, or `.webp` paths on `editorial_2d_print` (or any v1 footage-capable segment), alternating cleanly between sculptural 3D empty voids (`>= 65%`) with zero consecutive footage blocks.
   - Video clips decode smoothly at source FPS with ping-pong looping (`period = (total - 1) * 2`); still photographs crop cleanly to aspect ratio via LANCZOS and stay cached in VRAM.
   - `plate.frag` develops real media directly into matching 35mm panchromatic darkroom contrast and silver-cyan / neutral eye-slate toning while `layout2d.py` locks all overlaid text strictly to flat 2D (`G == 0.0`).
2. **Zero-Asset Portability Path — 15 Built-In Fallback Plates (`plate`):**
   - When `footage_path` is omitted, any slot can reference one of 15 built-in procedural/matte plates (`plates.py:NAMES`):
     `silhouette_foliage`, `ocean_waves`, `reaching_hands`, `backlit_couple`, `winter_streetlight`, `snow_pines`, `rain_window`, `bare_branches`, `macro_eye`, `macro_eye_winter`, `ballroom_chandelier`, `rose_doorway`, `empty_hallway_floor`, `contact_sheet_memories`, `frozen_lake_moon`.
   - Guarantees every starter manifest (`songs/template_noir_halation.json`, `songs/december_noir_halation.json`) and `test_engine.py` (`10 / 10 PASS`) run 100% offline with zero external downloads.

---

## 5. Supporting Reference Skills & Shared Tools

- **`shared/reference-skills/kinetic-mograph-master/SKILL.md`** — Overlapping cadence principles, contrast pacing, and honest visual QA standards.
- **`shared/tools/extract_audio_features.py`** — Extracts 60 fps RMS envelopes and optional Faster-Whisper word-level timestamps for new songs.
- **`shared/tools/video_qa.py`** — Automated broadcast audio peak, silence, stillness, and shot-length auditor.
