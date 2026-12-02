<!-- [Modified by Gemini - 2026-12-02] Complete Platform, Editor, Library & Supporting Skills Inventory -->
# Dependencies, Platform & Stack Inventory — Skill #01 (`motion-text`)

This document records **everything used to design, engineer, render, and verify Skill #01 (`motion-text`)**, including the exact rendering platform, Python libraries, fonts, and supporting AI agent skills.

---

## 1. Platform / Editor Architecture

| Question | Answer |
| :--- | :--- |
| **Was a paid GUI editor (After Effects / Premiere / Alight Motion / CapCut) used?** | **No.** The entire video is rendered **100% from code** — deterministic, version-controllable, and reproducible by any AI agent or CI pipeline. |
| **Core Rendering Platform** | Custom **Python 3 + 3D Pinhole Perspective Projection + OpenCV + NumPy Float32 Optical Bloom + Pillow/FreeType** rasterizer piped directly as raw frames into **FFmpeg (`libx264`, BT.709)**. |
| **Why Python + OpenCV + Float32 instead of a Headless Browser?** | 1. Native `float32` linear-light multi-pass Gaussian optical bloom & warm phosphor halation without 8-bit CSS banding.<br>2. True 3×3 pinhole homography (`cv2.warpPerspective`) with zero Chromium IPC overhead or headless browser crashes.<br>3. Exact 3.5× supersampled FreeType monospace rendering with pre-cached 3-level Depth-of-Field mipmaps.<br>4. Zero Node.js/browser install required — runs anywhere Python + FFmpeg exist. |

---

## 2. Engine Modules (`engine/engine/`)

| Module | Responsibility |
| :--- | :--- |
| `easing.py` | Alight Motion-derived cubic-bezier solver (`amTail`, `amMid`, `amSym`, `amSmooth`, `amOut`, `whip`) + Additive Keyframe Overlapping helpers |
| `theme.py` | 3 dark cinematic IDE palettes (`obsidian_crimson`, `tokyo_midnight`, `cyber_emerald`) + JS/TS syntax auto-tokenizer |
| `schema.py` | Portable JSON manifest loader + cross-platform monospace font auto-discovery (Windows / macOS / Linux) |
| `timeline.py` | Vocal word-synced character reveal solver, glyph ignition flare, and 6-frame decaying cursor ghost trail |
| `camera.py` | Full 3D Pinhole Camera Rig (`x, y, z, pitch, yaw, roll`), critical-damped spring tracking, diagonal carriage-return swoop arc, and continuous anti-static micro-drift |
| `effects.py` | Dual-pass Float32 optical bloom & phosphor halation, velocity-driven directional motion blur (`> 920 px/s`), RMS-pulsing golden bokeh orb + anamorphic flare, warm vignette, and 1:1 native film grain |
| `renderer.py` | Supersampled FreeType text layout, 3-level pre-cached DOF dimming, 3D homography projection, and 6 modular lyric-reactive effects (`autocomplete`, `reflection`, `echo_tunnel`, `bokeh_orb`, `dramatic_snap`, `overview_outro`) |
| `render.py` | CLI entrypoint supporting fast `--preview <t1 t2 ...>` stills and full 60 fps BT.709 MP4 streaming via FFmpeg pipe |
| `qa_tools.py` | Automated 2 fps contact sheets, 10 fps transition micro-strips, `ffprobe` metadata dump, and 10 fps / 30 fps full + center-crop smoothness metrics |
| `test_engine.py` | Self-contained genericity test suite (synthesizes a 1s WAV in a temp folder and verifies multi-theme rendering end to end) |

---

## 3. Runtime & Library Requirements

Installed via `pip install -r engine/requirements.txt`:

- **Python** `>= 3.10`
- **NumPy** `>= 1.24` (BSD-3-Clause)
- **OpenCV** (`opencv-python >= 4.8`, Apache-2.0)
- **Pillow** (`Pillow >= 10.0`, HPND)
- **FFmpeg + FFprobe** available on system `PATH`
- **Optional:** `faster-whisper` (MIT) if extracting word-level timestamps automatically via `../../shared/tools/extract_audio_features.py`

### Cross-Platform Monospace Font Fallback (`engine/engine/schema.py`)
No personal font path is hardcoded. When `font_path` is omitted from a song JSON, the engine searches automatically across:
- **Windows:** `CascadiaMono.ttf`, `JetBrainsMono-Regular.ttf`, `FiraCode-Regular.ttf`, `consola.ttf`
- **macOS:** `SFMono-Regular.otf`, `Menlo.ttc`, `Monaco.ttf`, `Courier New.ttf`
- **Linux:** `JetBrainsMono-Regular.ttf`, `FiraCode-Regular.ttf`, `DejaVuSansMono.ttf`, `LiberationMono-Regular.ttf`, `UbuntuMono-R.ttf`

---

## 4. Supporting AI Agent Skills & Tools Used During Creation

| Skill / Tool | Role in Producing Skill #01 | Location in Gainmotion |
| :--- | :--- | :--- |
| **`kinetic-mograph-master`** | Supplied the Additive Keyframe Overlapping camera physics (65%–84% segment overlap), cubic-bezier curve specs, zero-static discipline, and anti-cheat `CENTER (50%×50%)` motion metrics. | Bundled in [`../../shared/reference-skills/kinetic-mograph-master/`](../../shared/reference-skills/kinetic-mograph-master/SKILL.md) (+ cheatsheet in `references/MOTION_PHYSICS_CHEATSHEET.md`) |
| **`rea-video` & `reverse-any-video`** | Supplied the systematic 2 fps + 12 fps frame-by-frame dissection workflow used to measure exact HEX values, typographic scale (`3.1×–3.3×`), and effect mechanics. | Documented in [`../../shared/reference-skills/READING_GUIDE.md`](../../shared/reference-skills/READING_GUIDE.md) (external Apache-2.0 methodology; zero vendored code) |
| **`extract_audio_features.py`** | Extracted 60 fps normalized RMS envelopes and word-level vocal timestamps via FFmpeg PCM → NumPy → optional Faster-Whisper. | Bundled in [`../../shared/tools/extract_audio_features.py`](../../shared/tools/extract_audio_features.py) |
| **`video_qa.py`** | Audited audio peak headroom, silence duration, longest still segment, and cut structure on the final rendered MP4. | Bundled in [`../../shared/tools/video_qa.py`](../../shared/tools/video_qa.py) |
