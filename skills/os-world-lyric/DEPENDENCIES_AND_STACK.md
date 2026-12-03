<!-- [Modified by Gemini - 2026-12-03] Full Platform, OpenGL GPU Stack, Cross-OS Font Matrix & Supporting Skills Inventory for Skill #04 (os-world-lyric) -->
# Dependencies & Platform Stack (`os-world-lyric` — Skill #04)

## 1. Rendering Platform & Architecture (Zero Paid GUI Editors)

`os-world-lyric` is a **100% code-driven GPU motion-graphics engine** (~1,100 lines of Python + GLSL 330 shaders). No After Effects, Premiere, Blender GUI, or paid plugins are required.

| Layer | Technology | Role | License |
| :--- | :--- | :--- | :--- |
| **GPU 3D Compositor** | **ModernGL (`moderngl >= 5.10, < 6`)** + **OpenGL 3.3 Core** | Standalone headless GPU context (`create_standalone_context(require=330)`), perspective sprite projection (`SPRITE` vertex shader), mipmapped premultiplied RGBA textures, 7 screen-space transition shaders (`BLEND`), and 6× subframe shutter resolve (`RESOLVE`). | MIT |
| **Procedural Artwork & UI Chrome** | **Pillow (`PIL >= 10`)** + **FreeType** | Native-scale macOS/iOS UI plates (VS Code Dark+, iMessage, Pages, Notes, Vinyl Deck, Calendar, Control Center Bento, Lock Screen), procedural print album cover, specular-grooved vinyl, enamel heart, sitting/pair figures, petals, and crisp text glyph atlases. | HPND (MIT-style) |
| **Array & Signal Math** | **NumPy (`>= 1.23`)** | Smooth directional gradients, procedural film grain, vinyl groove specular fields, heart geometry, and frame-buffer validation in unit tests. | BSD-3-Clause |
| **Video/Audio Encoding** | **FFmpeg & FFprobe** *(external CLI binary)* | Raw RGB24 stdin pipe → H.264 `yuv420p` (`-crf 16`, full BT.709 color tags) + latency-compensated `alimiter` (`level=disabled:latency=1`) + stereo AAC `192k` `44.1 kHz` mux with `+faststart`. | LGPL / GPL (CLI invocation only) |
| **Motion & Visual QA** | **OpenCV (`opencv-python >= 4.8`)** *(for `qa_tools.py`)* | Optional for core GPU rendering; required for `engine/qa_tools.py` (10/30 fps `FULL` + `CENTER` `near_static` & `mean_jerk` metrics, 2 fps contact sheets, 10 fps micro-strips). | Apache-2.0 |
| **Speech Alignment** *(optional)* | **Faster-Whisper** *(via `shared/tools/extract_audio_features.py`)* | Optional local word-level timestamp alignment for new songs. | MIT |

---

## 2. System & GPU Requirements

- **Python:** 3.10+
- **OpenGL:** Any desktop or integrated GPU driver supporting **OpenGL 3.3 Core** (verified on AMD Radeon integrated graphics — renders 240-frame 320×180 synthetic test in `~5.3 s` and full 3,216-frame `1080×1080` `60 fps` `--full-shutter` 6× subframe renders in real-world minutes).
  - *Headless Linux servers:* Install Mesa (`libgl1`, `libegl1`) and run via EGL or `xvfb-run` if no physical display is attached.
- **FFmpeg:** `ffmpeg` and `ffprobe` available on `PATH`.

---

## 3. Cross-Platform Font Auto-Discovery (`engine/art.py`)

The engine uses **11 semantic typographic roles** and resolves fonts automatically across **Windows**, **macOS**, and **Linux** (with automatic fallback to `DejaVuSans` / `DejaVuSansMono` / PIL default so it never crashes on a fresh machine):

| Role Key | Used For | Windows Primary | macOS Fallback | Linux Fallback |
| :--- | :--- | :--- | :--- | :--- |
| `ui` | App labels, calendar dates, timestamps | `segoeui.ttf` | `SFNS.ttf`, `HelveticaNeue.ttc` | `LiberationSans-Regular.ttf`, `NotoSans-Regular.ttf`, `DejaVuSans.ttf` |
| `bold` | Headlines, chat bubbles, Notes body, sliders | `segoeuib.ttf` | `SFNSDisplay-Bold.otf`, `Arial Bold.ttf` | `LiberationSans-Bold.ttf`, `NotoSans-Bold.ttf`, `DejaVuSans-Bold.ttf` |
| `light` | Oversized Lock Screen `11:11` clock, chevrons | `segoeuil.ttf` | `HelveticaNeue-Thin.otf`, `SFNSDisplay-Thin.otf` | `NotoSans-Light.ttf`, `DejaVuSans-ExtraLight.ttf` |
| `mono` | VS Code gutter, breadcrumbs, status bar, lyric bar | `consola.ttf` | `Menlo.ttc`, `SFNSMono.ttf` | `LiberationMono-Regular.ttf`, `DejaVuSansMono.ttf` |
| `monob` | VS Code syntax-highlighted code tokens | `consolab.ttf` | `Menlo.ttc`, `JetBrainsMono-Bold.ttf` | `LiberationMono-Bold.ttf`, `DejaVuSansMono-Bold.ttf` |
| `serif` | Apple Pages body, Calendar month, Lock Screen lead | `georgia.ttf` | `Georgia.ttf`, `Palatino.ttc` | `LiberationSerif-Regular.ttf`, `NotoSerif-Regular.ttf`, `DejaVuSerif.ttf` |
| `italic` | Underlined Pages emphasis, signatures, climax word | `georgiai.ttf` | `Georgia Italic.ttf`, `Times Italic.ttf` | `LiberationSerif-Italic.ttf`, `NotoSerif-Italic.ttf`, `DejaVuSerif-Italic.ttf` |
| `display` | Procedural print album cover title | `BOD_B.TTF` | `Didot.ttc`, `Georgia Bold.ttf` | `LiberationSerif-Bold.ttf`, `DejaVuSerif-Bold.ttf` |
| `cond` | Giant 2-line Symbolic Poster backdrop headline | `ARIALNB.TTF` | `HelveticaNeue-CondensedBold.ttf`, `Impact.ttf` | `LiberationSansNarrow-Bold.ttf`, `DejaVuSansCondensed-Bold.ttf` |
| `caps` | Small-caps headers (`NOW PLAYING`, slider captions) | `bahnschrift.ttf` | `Futura.ttc`, `AvenirNext.ttc` | `LiberationSans-Bold.ttf`, `NotoSans-SemiBold.ttf` |
| `symbol` | Control Center / Notes UI icons (`☾`, `◉`, `♬`, `☷`) | `seguisym.ttf` | `Apple Symbols.ttf` | `Symbola.ttf`, `NotoSansSymbols2-Regular.ttf`, `DejaVuSans.ttf` |

---

## 4. Supporting Reference Skills & Shared Tools

- **Bundled Self-Contained Reference:** [`references/MOTION_PHYSICS_CHEATSHEET.md`](references/MOTION_PHYSICS_CHEATSHEET.md)
- **Gainmotion Shared Playbooks:**
  - `../../shared/reference-skills/kinetic-mograph-master/` — Additive Keyframe Overlapping theory & anti-cheat QA.
  - `../../shared/reference-skills/READING_GUIDE.md` — Reference dissection methodologies (`rea-video`, `reverse-any-video`, Apache-2.0, referenced only).
- **Gainmotion Shared CLI Utilities:**
  - `../../shared/tools/extract_audio_features.py` — 60 fps RMS + optional Whisper word timestamp extractor.
  - `../../shared/tools/video_qa.py` — Automated loudness, silence, freeze, and shot-length auditor.
