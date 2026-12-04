<!-- [Modified by Gemini - 2026-12-05] Gainmotion Skill #09 (editorial-loop-lyric) — Runtime Dependencies, GPU Stack & Cross-OS Font Discovery -->
# Dependencies & Technical Stack — Skill #09 (`editorial-loop-lyric`)

## 1. Core Rendering Architecture

Skill `#09` (**`editorial-loop-lyric`**) renders a seamless 7-act theatrical kinetic lyric loop at **`1440×1080` (`4:3`, default) or any even resolution, constant `60/1 fps`, full BT.709** using a **100% code-driven Python + OpenGL 3.3 (`ModernGL`) GPU pipeline** — requiring **zero paid GUI editors** (no After Effects, Alight Motion, or CapCut) and **zero AI image generation**.

| Layer | Technology | Role in Skill `#09` |
| :--- | :--- | :--- |
| **Auto-Theme & Concept Resolver** | Pure Python (`auto_theme.py`) | Scores lyric text + optional `mood_hint` across **6 built-in concept worlds** (`golden_romance_youth`, `haunted_noir_winter`, `celestial_midnight_dream`, `nostalgic_analog_memory`, `heartbreak_crimson_rain`, `neon_cyber_pulse`), resolving palette, corridor architecture, portal facade, portal emblem, and 3D vortex props automatically. |
| **Procedural 3D Props Engine** | `Pillow` + `NumPy` (`procedural_assets.py`) | Generates 100% code-drawn vector/raster RGBA textures at **3 optical depth-of-field levels** (`sharp`, `mid-blur`, `bokeh`) for 7 bespoke 3D props (Wax-Sealed Love Letter, Framed Polaroid, Vintage Ticket Stub, Celestial Star Card, Analog Cassette Tape, Refracting Hourglass Prism, Neon Waveform Pass). |
| **Typography & Glyph Rasterizer** | `Pillow` / FreeType (`textures.py`) | Discovers 7 cross-OS typography roles, computes tight alpha bounds (`xs.min()/xs.max()`), measures total span (`measure_glyph_span`) for guaranteed zero-clip auto-fit framing, and pre-bakes clean soft drop shadows & directional glow. |
| **Hardware GPU Compositor** | **OpenGL 3.3 Core (`moderngl` + `glcontext`)** (`gl_core.py`) | Standalone headless Float16 HDR render targets (`rgba16f`), `vbo.orphan()` zero-stall dynamic streaming, 2D ribbon/polygon/quad shaders, true 3D perspective projection (`mat4_perspective`) for Act 6 vortex props, quarter-resolution multi-pass optical bloom, directional light-veil atmosphere, screen-space `-10°` slanted shutter mask (`gl_FragCoord`), organic warm film-burn shader, and 4×–8× subframe temporal shutter accumulation. |
| **7-Act Choreography Engine** | `scenes.py` | Orchestrates duration-adaptive (`is_long`) C² quintic camera arcs, RMS musical breathing (`gaussian sigma = 7 frames`), 6 procedural corridors, 3 portal facades + 6 animated emblems, 3D Z-woven ribbons, and mathematically closed Act 1 ↔ Act 7 seamless loop (`arc_phase == 0.0`). |
| **Video/Audio Muxer** | **FFmpeg (`libx264` + `aac`)** (`render.py`) | Pipes raw `rgb24` frames directly to FFmpeg with `-fps_mode cfr`, full-to-TV BT.709 color conversion, `x264` BT.709 VUI flags, and `apad=whole_dur=...` AAC `192k` `44.1 kHz` stereo audio lock (`0.0 ms` drift). |
| **QA & Telemetry Suite** | `OpenCV` + `Pillow` + `FFprobe` (`qa_tools.py`, `shared/tools/video_qa.py`) | Audits resolution/CFR/BT.709/AAC/drift, `video_qa.py` silence/stillness/loudness, 30 fps Farneback optical flow (`pct_slow_flow`, `mean_jerk30_full`, `near_static10`), 2 fps contact sheets, 10 fps transition micro-strips, 8-panel hero grids, and the 6-Concept Worlds visual proof sheet. |

---

## 2. Python & CLI Dependencies

Install Python requirements (`engine/requirements.txt`):

```bash
pip install -r skills/editorial-loop-lyric/engine/requirements.txt
```

| Package | Version Floor | License | Purpose |
| :--- | :--- | :--- | :--- |
| `moderngl` | `>= 5.10.0` | MIT | OpenGL 3.3 Core standalone GPU context & GLSL 330 shaders |
| `glcontext` | `>= 3.0.0` | MIT | Cross-platform headless OpenGL backend (WGL / CGL / EGL / GLX) |
| `numpy` | `>= 1.24.0` | BSD-3-Clause | 4×4 matrix math, ribbon geometry, RMS Gaussian smoothing, telemetry |
| `Pillow` | `>= 10.0.0` | HPND | FreeType glyph rasterization, 100% code-drawn 3D props, QA sheets |
| `opencv-python` | `>= 4.8.0` | Apache-2.0 | Farneback 30 fps optical flow, frame extraction for contact sheets |

**External CLI binaries required on `PATH`:**
- **`ffmpeg`** (tested with FFmpeg 7.x–9.x; uses modern `-fps_mode cfr` rather than deprecated `-vsync`)
- **`ffprobe`** (ships with FFmpeg)

**GPU Requirements:**
- Any OpenGL 3.3 Core-capable integrated or discrete GPU (Intel Iris/UHD, AMD Radeon, NVIDIA GeForce/RTX, Apple Silicon).
- Headless Linux servers: run with EGL (`moderngl.create_standalone_context(backend="egl")`) or `xvfb-run` when no display server is active.

---

## 3. Cross-OS 7-Role Typography Matrix (`textures.py`)

No font files are vendored (preserving clean font licensing). `discover_fonts()` searches Windows (`C:\Windows\Fonts`), macOS (`/System/Library/Fonts`, `/Library/Fonts`), and Linux (`/usr/share/fonts`) across 7 distinct editorial roles, with safe fallback to any installed TrueType font:

| Role Key | Visual Character | Windows Preferred | macOS Preferred | Linux Fallback |
| :--- | :--- | :--- | :--- | :--- |
| `sans_heavy` | Bold display sans (Act 1 headline/subline, Act 2C card flip) | `arialbd.ttf`, `segoeuib.ttf`, `Poppins-Bold.ttf` | `HelveticaNeue.ttc`, `Arial Bold.ttf` | `DejaVuSans-Bold.ttf`, `LiberationSans-Bold.ttf` |
| `sans_heavy_italic` | Bold italic sans (Act 2D hero bar word) | `arialbi.ttf`, `segoeuiz.ttf` | `HelveticaNeue.ttc` | `DejaVuSans-BoldOblique.ttf` |
| `serif_editorial` | High-contrast theatrical serif (Act 2A/B, Act 3A/B) | `BOD_R.TTF`, `didot.ttf`, `georgia.ttf` | `Didot.ttc`, `Bodoni 72.ttc`, `Georgia.ttf` | `DejaVuSerif.ttf`, `LiberationSerif-Regular.ttf` |
| `calligraphy_brush` | Expressive brush/script (Act 2A lead, Act 4 reveal, Act 5A) | `BRUSHSCI.TTF`, `MTCORSVA.TTF`, `SCRIPTBL.TTF` | `SnellRoundhand.ttc`, `Brush Script.ttf` | `DejaVuSerif-Italic.ttf` |
| `formal_script` | Flowing formal script (Act 3 lead, Act 4 ghosts, Act 5 hero) | `VIVALDII.TTF`, `KUNSTLER.TTF`, `EDWARDIAN.TTF`, `FREESCPT.TTF` | `SnellRoundhand.ttc`, `Zapfino.ttf` | `DejaVuSerif-Italic.ttf` |
| `condensed_bold` | Tall condensed monument sans (Act 4 stacked monument) | `impact.ttf`, `BAHNSCHRIFT.TTF`, `arialbd.ttf` | `Impact.ttf`, `DIN Condensed Bold.ttf` | `LiberationSansNarrow-Bold.ttf`, `DejaVuSans-Bold.ttf` |
| `thin_italic` | Delicate editorial italic (Act 5 corner whisper, Act 6 subtitles) | `georgiai.ttf`, `segoeuii.ttf`, `timesi.ttf` | `Georgia Italic.ttf`, `Times New Roman Italic.ttf` | `DejaVuSerif-Italic.ttf` |

---

## 4. Supporting Gainmotion Tools & Reference Skills

- **`shared/tools/extract_audio_features.py`** — Extracts normalized 60 fps audio RMS (`rms_60fps.json`) and optional Faster-Whisper word timestamps (`words.json`).
- **`shared/tools/video_qa.py`** — Audits peak headroom, silence duration/percentage, longest still frame, and shot duration.
- **`shared/reference-skills/kinetic-mograph-master/SKILL.md`** — Overlapping camera physics, C² easing, and anti-stiffness verification principles.
