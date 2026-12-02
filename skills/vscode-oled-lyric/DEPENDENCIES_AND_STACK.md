<!-- [Modified by Gemini - 2026-12-03] Complete Platform, Editor, Library & Supporting Skills Inventory for Skill #02 -->
# Dependencies, Platform & Stack Inventory — Skill #02 (`vscode-oled-lyric`)

This document records **everything used to design, engineer, render, and verify Skill #02 (`vscode-oled-lyric`)**, including the rendering architecture, Python libraries, cross-platform font fallback, and supporting AI agent skills.

---

## 1. Platform / Editor Architecture

| Question | Answer |
| :--- | :--- |
| **Was a paid GUI editor (After Effects / Premiere / Alight Motion / CapCut) used?** | **No.** Every frame is generated **100% from portable Python code** — deterministic, version-controllable, and reproducible across machines without GUI licenses or C++/GPU driver compilation. |
| **Core Rendering Platform** | Custom **Python 3 + HiDPI Pillow/FreeType + OpenCV C++ AVX2 3D Homography & Analytical DOF + NumPy** renderer streaming raw `bgr24` frames directly into **FFmpeg (`libx264` BT.709 + AAC `192k` limiter)**. |
| **Key Throughput Optimizations** | 1. **Incremental Dirty-Rect Canvas Caching (`editor_canvas.py`):** Caches static chrome, completed lines, and terminal state so each frame updates only the active line strip, mirror reflection, caret halo, and popups.<br>2. **Surface-Bound OLED Sub-Pixel Modulation in Visible ROI:** Applies vertical RGB triad stripes only inside the back-projected visible rectangle before 3D warp — authentic macro detail with zero moire and minimal CPU cost.<br>3. **Pure OpenCV C++ `uint8` Optical Pipeline (`postfx.py`):** 3-tier analytical tilted-plane DOF via `cv2.blendLinear`, two-scale neon bloom (`1/4` + `1/12` res), `cv2.LUT` soft-clip roll-off, and zero-IPC multithreading (`ThreadPoolExecutor`) delivering `~6.7–11.4 fps` on a 4-core laptop CPU (~`6.5×` faster than naive float32 full-canvas loops). |

---

## 2. Engine Modules (`engine/`)

| Module | Responsibility |
| :--- | :--- |
| `themes.py` | Multi-language IDE profiles (`rust`, `typescript`, `python`, `go` — badges, tab accents, commands) + 2 calibrated OLED themes (`vscode_neon_dark`, `tokyo_night_oled`) + token-reactive caret tint solver |
| `schema.py` | Generic song JSON loader & validator, relative `audio_path`/`rms_path`/`font_path` resolver, per-character vocal cadence compiler, automatic `(...)`/`"..."` auto-close detector, squiggle/symbol-highlight/inlay-hint/IntelliSense/Terminal compilers |
| `camera.py` | Full 3D Pinhole Camera Rig (`tx, ty, dist, yaw, pitch, roll, anchor_x, anchor_y, fov_px`) powered by **Additive Keyframe Overlapping** (`ez_am_tail`, `ez_am_mid`, `ez_am_sym`, `ez_am_smooth`, `ez_am_out`, `ez_whip`), overlapping diagonal carriage-return whip-glide, stanza pull-backs, automatic IntelliSense framing pulses, and Integrated Terminal outro |
| `editor_canvas.py` | HiDPI VS Code chrome renderer (Title Bar, Tab Bar, Breadcrumbs, Gutter, Git Diff Bar, Indent Guides), active-line glass band, real-time vertical mirror floor reflection, glowing vertical caret + `160 ms` white-hot glyph flash, surface-bound OLED RGB sub-pixel matrix, 3-item IntelliSense card, and Integrated Terminal panel |
| `postfx.py` | 3D projective warp (`cv2.warpPerspective`), tight 5-tap directional whip blur (`<= 1.5 px` spacing, zero double-ghosting), exact tilted-plane Shallow DOF (`Z(x,y) = 1/(h30·x + h31·y + h32)`), two-scale neon bloom + soft-clip LUT, subtle macro chromatic aberration, and dark-room OLED vignette |
| `renderer.py` | Multithreaded CLI renderer (`--config`, `--output`, `--width`, `--height`, `--fps 30|60|120`, `--workers`, `--preview-times`, `--preview-dir`) piping directly to FFmpeg H.264 BT.709 + AAC `192k` (`alimiter=limit=0.76:level=disabled`) |
| `qa_tools.py` | Automated 2 fps contact sheet, 3 × 10 fps transition micro-strips, and 10 fps / 30 fps `FULL` + `CENTER (50%×50%)` smoothness metrics JSON |
| `test_engine.py` | Self-contained unit & 2.5 s @ 60 fps TypeScript smoke test suite verifying multi-language profiles, continuous camera momentum (`min_v > 0.05`), and valid H.264 BT.709 MP4 via `ffprobe` |

---

## 3. Runtime & Library Requirements

Installed via `pip install -r engine/requirements.txt`:

- **Python** `>= 3.10`
- **NumPy** `>= 1.26` (BSD-3-Clause)
- **OpenCV** (`opencv-python >= 4.9`, Apache-2.0)
- **Pillow** (`Pillow >= 10.0`, HPND)
- **FFmpeg + FFprobe** available on system `PATH`
- **Optional:** `faster-whisper` (MIT) for extracting word-level vocal timestamps via `../../shared/tools/extract_audio_features.py`

### Cross-Platform Font Auto-Discovery (`engine/editor_canvas.py`)
No personal user path is hardcoded. When `meta.font_path` and `meta.ui_font_path` are omitted, the engine automatically searches across:
- **Code Monospace Fonts:**
  - **Windows:** `CascadiaCode.ttf`, `CascadiaMono.ttf`, `JetBrainsMono-Regular.ttf`, `FiraCode-Regular.ttf`, `consolab.ttf`, `consola.ttf`
  - **macOS:** `JetBrainsMono-Regular.ttf`, `FiraCode-Regular.ttf`, `SFNSMono.ttf`, `Menlo.ttc`, `Monaco.ttf`
  - **Linux:** `JetBrainsMono-Regular.ttf`, `FiraCode-Regular.ttf`, `CascadiaCode.ttf`, `DejaVuSansMono.ttf`, `LiberationMono-Regular.ttf`, `UbuntuMono-R.ttf`
- **UI Chrome Fonts:**
  - **Windows:** `segoeui.ttf` / `segoeuib.ttf`, `arial.ttf`
  - **macOS:** `SFNS.ttf`, `Helvetica.ttc`
  - **Linux:** `DejaVuSans.ttf`, `LiberationSans-Regular.ttf`, `Ubuntu-R.ttf`

---

## 4. Supporting AI Agent Skills & Tools Used During Creation

| Skill / Tool | Role in Producing Skill #02 | Location in Gainmotion |
| :--- | :--- | :--- |
| **`kinetic-mograph-master`** | Supplied Additive Keyframe Overlapping (`65%–82%` segment overlap), cubic-bezier curve specs (`amTail`, `amMid`, `amSym`, `whip`), zero `V=0` stall discipline, and anti-cheat `CENTER (50%×50%)` metrics. | Bundled in [`../../shared/reference-skills/kinetic-mograph-master/`](../../shared/reference-skills/kinetic-mograph-master/SKILL.md) (+ cheatsheet in `references/MOTION_PHYSICS_CHEATSHEET.md`) |
| **`rea-video` & `reverse-any-video`** | Supplied the frame-by-frame forensic dissection methodology (`2 fps` full sheet + `10 fps` micro-strips + FFT sub-pixel & HEX measurement) documented in `FRAME_BY_FRAME_ANALYSIS.md`. | Documented in [`../../shared/reference-skills/READING_GUIDE.md`](../../shared/reference-skills/READING_GUIDE.md) (external Apache-2.0 methodology; zero vendored code) |
| **`extract_audio_features.py`** | Extracts 60 fps normalized RMS envelopes and word-level vocal timestamps from any song clip. | Bundled in [`../../shared/tools/extract_audio_features.py`](../../shared/tools/extract_audio_features.py) |
| **`video_qa.py`** | Audits peak dB headroom, mean loudness, longest silence, stillness, and shot structure on rendered MP4s. | Bundled in [`../../shared/tools/video_qa.py`](../../shared/tools/video_qa.py) |
