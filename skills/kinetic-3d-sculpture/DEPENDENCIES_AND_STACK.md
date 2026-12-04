<!-- [Modified by Gemini - 2026-12-04] Gainmotion Skill #06 — Dependencies & Stack Inventory -->
# Dependencies & Technical Stack (`kinetic-3d-sculpture`)

## 1. Core Rendering Platform

- **Engine:** Portable Python 3 + **OpenGL 3.3 Core (`ModernGL`)** standalone offscreen GPU compositor (`engine/render.py`, `engine/scene.py`, `engine/geometry.py`, `engine/shaders.py`).
- **Zero Paid GUI Editors:** No After Effects, Alight Motion, Cinema 4D, Blender, or headless browser required.
- **Performance Profile:** Renders `1920×1080 @ 60 fps` with **6× subframe shutter accumulation** (`8,244`–`8,424` GPU exposures per 23-second clip) in **~`35–65 seconds`** on integrated GPUs (verified on AMD Radeon Graphics).

---

## 2. Runtime Libraries (`engine/requirements.txt`)

| Package | Version | Role | License |
| :--- | :--- | :--- | :--- |
| **`moderngl`** | `>= 5.10.0` | Standalone OpenGL 3.3 Core context, `sampler2DArray` SDF atlas, multi-exposure framebuffers, and GLSL 330 shader pipeline | MIT |
| **`glcontext`** | `>= 2.5.0` | Cross-platform headless OpenGL context creation (WGL on Windows, CGL on macOS, EGL/GLX on Linux) | MIT |
| **`numpy`** | `>= 1.24.0` | 3D rotation matrices, quintic C² camera spline evaluation, safe-frame B-spline smoothing, and vertex buffer deduplication | BSD-3-Clause |
| **`opencv-python`** | `>= 4.8.0` | Exact Euclidean distance transform (`cv2.distanceTransform`) for SDF glyph generation, polygonal contour extraction (`cv2.findContours` + `approxPolyDP`) for 3D extrusion walls, and 30 fps Farneback optical flow QA | Apache-2.0 |
| **`Pillow`** | `>= 10.0.0` | High-resolution FreeType glyph rasterization (`192 px` em), text width measurement, and labeled preview/QA sheets | HPND (MIT-style) |
| **`FFmpeg` + `FFprobe`** | System CLI | BT.709 H.264 video encoding, latency-compensated AAC `192k` stereo limiting/muxing, and container metadata verification | LGPL/GPL (external CLI only) |

---

## 3. Cross-Platform Font Auto-Discovery (`scene.discover_bold_font`)

Every manifest may specify `"font": "./path/to/BoldFont.ttf"`. When omitted, `scene.py` automatically searches in priority order for a clean **bold geometric sans-serif**:

1. Bundled optional `engine/fonts/Poppins-Bold.ttf` or `Montserrat-Bold.ttf`
2. **Windows:** `Poppins-Bold.ttf`, `Montserrat-Bold.ttf`, `segoeuib.ttf`, `arialbd.ttf`, `calibrib.ttf` (user + system Fonts folders)
3. **macOS:** `Poppins-Bold.ttf`, `Montserrat-Bold.ttf`, `Arial Bold.ttf`, `HelveticaNeue.ttc`, `Avenir Next.ttc`
4. **Linux:** `Poppins-Bold.ttf`, `Montserrat-Bold.ttf`, `DejaVuSans-Bold.ttf`, `LiberationSans-Bold.ttf`, `NotoSans-Bold.ttf`, `FreeSansBold.ttf`

---

## 4. Supporting Shared Skills & Utilities

- **`references/MOTION_PHYSICS_CHEATSHEET.md`** — Bundled inside this skill for standalone `npx skills add` installs.
- **`../../shared/reference-skills/kinetic-mograph-master/SKILL.md`** — Shared Additive Keyframe Overlapping motion physics theory.
- **`../../shared/tools/extract_audio_features.py`** — Extracts 60 fps RMS envelopes and optional Faster-Whisper word-level timestamps.
- **`../../shared/tools/video_qa.py`** — Audits silence, frozen frames, shot duration, and audio peak headroom.
