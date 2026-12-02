<!-- [Modified by Gemini - 2026-12-03] Runtime Dependencies, Rendering Stack & Cross-OS Font Matrix for Skill #03 -->
# Dependencies & Rendering Stack — Skill #03 (`poetic-spotlight-lyric`)

Skill `#03` is **100% code-driven and cross-platform** — requiring zero paid GUI editors (no After Effects, Premiere Pro, CapCut, or Blender) and zero C++/GPU shader compilation.

---

## 1. Core Rendering Architecture

| Layer | Technology | Role in Pipeline |
| :--- | :--- | :--- |
| **Typography & Glyphs** | `Pillow` (FreeType) | `2.6×` supersampled Garamond Regular + Italic word glyph rasterization with drop shadows, book-grade word spacing (`1.52×`), and `+0.16 em` italic overhang clearance. |
| **Atmospheric Worlds (`bg_scenes`)** | `NumPy` Float32 + `OpenCV` | Half-resolution (`540×960`) procedural A24 dark-luxury telephoto bokeh, silhouettes, wrought-iron gate, sodium light cone, 12-tier pine + 62 bokeh lights + crown star, aurora ribbons, ECG pulse, crimson longing ripples, and 3-layer parallax snowfall. |
| **Spotlight & Stage Compositor** | `NumPy` Float32 + `OpenCV` | Smooth cubic Hermite moving golden spotlight + 2D border-feathered trail, word-by-word bloom + horizontal reveal sweep, golden filigree underline + ember tip, and frosted glass mirror reflection. |
| **One-Take 3D Camera** | Pure Python (`poetic_camera.py`) + `cv2.warpPerspective` | Critically damped second-order spring rig (`zeta = 0.96–0.98`) + telephoto handheld micro-sway driving exact 3D pinhole projective homography (`focal = 1220 px`). |
| **Optical Finishing** | `NumPy` Float32 + `OpenCV` (`effects.py`) | Dual-pass HDR bloom, warm/winter halation color balance (`winter_mix`), subtle organic film grain, cinema vignette, and RMS-reactive golden bokeh orb. |
| **Encoding & Audio Mastering** | `FFmpeg` CLI | Multiprocessing (`spawn`, default `6` workers) raw RGB24 pipe into `libx264` (`crf 16`, `yuv420p`, full **BT.709** color tags, `+faststart`) + AAC `192k` `44.1 kHz` stereo with `alimiter=limit=0.76:attack=2:release=40:level=disabled`. |

---

## 2. Python & System Requirements

- **Python:** `3.10+`
- **FFmpeg & FFprobe:** Installed and available on system `PATH`
- **Python Packages** (`engine/requirements.txt`):
  - `numpy>=1.24.0` (BSD-3-Clause)
  - `opencv-python>=4.8.0` (Apache-2.0)
  - `Pillow>=10.0.0` (HPND / MIT-style)
- **Optional Audio Preprocessing:** `faster-whisper` (MIT) if running `shared/tools/extract_audio_features.py --whisper-model small` for automatic word-level timestamps.

---

## 3. Cross-Platform Literary Serif Font Auto-Discovery

`engine/engine/schema.py` automatically resolves a matched Regular + Italic literary serif font pair across all major operating systems (or accepts explicit `font_regular` and `font_italic` paths in the manifest JSON):

| OS | Priority Fallback Chain (Regular / Italic) |
| :--- | :--- |
| **Windows** | `GARA.TTF` / `GARAIT.TTF` (Garamond) → `pala.ttf` / `palai.ttf` (Palatino) → `georgia.ttf` / `georgiai.ttf` → `BASKVILL.TTF` → `constan.ttf` → `times.ttf` |
| **macOS** | `Garamond.ttf` / `Garamond Italic.ttf` → `Georgia.ttf` / `Georgia Italic.ttf` → `Baskerville.ttc` → `Times New Roman.ttf` |
| **Linux** | `EBGaramond12-Regular` / `Italic` (`.ttf`/`.otf`) → `LiberationSerif-Regular` / `Italic` → `NotoSerif-Regular` / `Italic` → `DejaVuSerif` / `DejaVuSerif-Italic` |

---

## 4. Supporting Gainmotion Skills & Shared Tools

| Supporting Asset | Location | Contribution |
| :--- | :--- | :--- |
| **`kinetic-mograph-master`** | `shared/reference-skills/kinetic-mograph-master/` | Easing curves (`amOut`, `amMid`, `amSmooth`, `amTail`), continuous momentum without `V=0` dead stops, and `CENTER (50%×50%)` anti-static QA methodology. |
| **`extract_audio_features.py`** | `shared/tools/extract_audio_features.py` | Generates 60 fps normalized RMS JSON (`rms_norm`) and optional Whisper word timestamps for new songs. |
| **`video_qa.py`** | `shared/tools/video_qa.py` | Numeric loudness, peak headroom, silence, stillness, and cut-continuity audit. |
| **`qa_tools.py`** | `skills/poetic-spotlight-lyric/engine/qa_tools.py` | Generates 2 fps contact sheets, 10 fps micro-strips, `ffprobe` metadata JSON, and 10 fps / 30 fps `FULL` + `CENTER` motion smoothness metrics. |
