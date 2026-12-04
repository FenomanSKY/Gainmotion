<!-- [Modified by Gemini - 2026-12-04] Dependencies, GPU Architecture & Cross-OS Font Matrix for Gainmotion Skill #07 (cobalt-paper-pop) -->
# Dependencies & Technical Stack — Skill #07 (`cobalt-paper-pop`)

---

## 1. Rendering Architecture

- **Platform:** **100% code-driven GPU renderer** — Python 3.10+ + **OpenGL 3.3 Core (`moderngl`)** + **GLSL 330 analytical SDF shaders** + **FFmpeg** (`libx264` BT.709 + `aac`). Zero paid GUI editors, zero After Effects/Alight Motion project files, and zero Node.js/browser dependencies.
- **Anti-Aliasing & Motion Blur Pipeline:**
  - `4× MSAA` color renderbuffer (`gl_core.py`, graceful fallback to single-sample if an environment disables MSAA)
  - Float16 temporal accumulation FBO (`dtype="f2"`) blending `6×` tent-weighted subframes across a `210°` shutter angle per output 60 fps frame (configurable via `--subframes 1..12`, `--shutter <deg>`)
  - Analytical GLSL 330 fragment shaders (`PAPER_BG_FS`, `QUAD_3D_FS` 13-tap Vogel-disk tilt-shift DOF + `gl_FragCoord` circular iris/horizontal slit + GPU wipe color inversion, `RECT_3D_FS`, `STAR_3D_FS` exact 4-point concave astroid & Inigo Quilez 5-point star SDF, `RIBBON_FS` rounded-cap polyline SDF)
- **Measured Performance:** ~`42–46 s` for `804–858` frames (`1088×1344 @ 60 fps`, `4× MSAA` + `6×` subframes) on an integrated AMD Radeon GPU (~`20 fps` effective throughput).

---

## 2. Python Packages & External Binaries

Install via `pip install -r skills/cobalt-paper-pop/engine/requirements.txt`:

| Package / Binary | Version / Requirement | License | Purpose |
| :--- | :--- | :--- | :--- |
| **Python** | `>= 3.10` | PSF | Core runtime |
| **`moderngl`** | `>= 5.10, < 6` | MIT | Standalone OpenGL 3.3 Core GPU context, MSAA FBOs, mipmapped anisotropic textures, GLSL 330 shaders |
| **`glcontext`** | `>= 3, < 4` | MIT | Headless OpenGL context backend across Windows/macOS/Linux |
| **`Pillow`** | `>= 10` | HPND | Supersampled typography plates (`3200×2400` Spotify card, condensed display sprites, brush script, `1024×1200` Polaroids), EXIF-safe cover crop, QA sheets |
| **`numpy`** | `>= 1.26` | BSD-3-Clause | Gradients, float32 alpha compositing, SDF contour math, audio/QA array metrics |
| **`opencv-python`** | `>= 4.8` | Apache-2.0 | Exact Euclidean distance transforms (`distanceTransform`) for uniform SDF outlines on condensed display letters, Gaussian shadows, and 30 fps Farneback optical flow QA |
| **`ffmpeg` & `ffprobe`** | System CLI on `PATH` | LGPL/GPL (invoked externally) | Streaming RGB24 → `yuv420p` full `BT.709` H.264 + AAC 192k 44.1 kHz muxing and stream inspection |

---

## 3. Cross-OS Font Auto-Discovery Matrix (`engine/fonts.py`)

`engine/fonts.py` recursively indexes standard system font directories on **Windows** (`C:\Windows\Fonts`), **macOS** (`/System/Library/Fonts`, `/Library/Fonts`, `~/Library/Fonts`), and **Linux** (`/usr/share/fonts`, `/usr/local/share/fonts`, `~/.local/share/fonts`) and resolves 5 roles automatically with graceful fallbacks:

| Role | Visual Usage | Windows Priority | macOS Priority | Linux Priority |
| :--- | :--- | :--- | :--- | :--- |
| `sans_bold` | Spotify card title & bold lyrics | `segoeuib.ttf`, `arialbd.ttf` | `SFNSDisplay-Bold.otf`, `HelveticaNeue.ttc` | `DejaVuSans-Bold.ttf`, `LiberationSans-Bold.ttf`, `NotoSans-Bold.ttf` |
| `sans_regular` | Spotify card artist subtitle | `segoeui.ttf`, `arial.ttf` | `SFNSDisplay-Regular.otf`, `HelveticaNeue.ttc` | `DejaVuSans.ttf`, `LiberationSans-Regular.ttf`, `NotoSans-Regular.ttf` |
| `display` | Ultra-condensed ALL CAPS (`AWALNYA`, Polaroid labels, `KETAGIHAN`, Act 5 giant 2-line pan) | `impact.ttf`, `ARIALNB.TTF` | `Impact.ttf`, `Anton-Regular.ttf`, `Oswald-Bold.ttf`, `BebasNeue-Regular.ttf` | `DejaVuSansCondensed-Bold.ttf`, `LiberationSansNarrow-Bold.ttf` |
| `script` | Act 2 cobalt-pill calligraphy overlay | `BRUSHSCI.TTF`, `segoescb.ttf`, `segoesc.ttf` | `Brush Script.ttf`, `SnellRoundhand.ttc`, `Zapfino.ttf` | `URWChanceryL-MediItal.ttf`, `DejaVuSans-Oblique.ttf` |
| `script_thin` | Act 4 delicate calligraphy overlay | `segoesc.ttf`, `FRSCRIPT.TTF`, `BRUSHSCI.TTF` | `SnellRoundhand.ttc`, `Brush Script.ttf` | `URWChanceryL-MediItal.ttf` |

---

## 4. Supporting Gainmotion Tools & Playbooks

- **`shared/reference-skills/kinetic-mograph-master/SKILL.md`** — Overlapping velocity curves, roller-coaster timing, and anti-static QA philosophy.
- **`shared/tools/extract_audio_features.py`** — Extracts 60 fps RMS envelopes and optional Faster-Whisper word timestamps for aligning acts to any song.
- **`shared/tools/video_qa.py`** — Automated loudness, peak headroom, silence, stillness, and shot-rhythm gate invoked automatically by `engine/qa_tools.py` and `engine/test_engine.py`.
