<!-- [Modified by Gemini - 2026-12-05] Dependencies, GPU Stack, and Cross-OS Font Matrix for Gainmotion Skill #08 (saas-product-launch) -->
# Dependencies & Rendering Stack — Skill #08 (`saas-product-launch`)

## 1. Core Platform & Rendering Stack

- **Execution Model:** 100% code-driven hardware-accelerated GPU pipeline (**zero paid GUI video editors**, **zero After Effects / Blender dependencies**).
- **GPU Compositor:** **OpenGL 3.3 Core** via `moderngl` + `glcontext` standalone offscreen context (no visible OS window required), configured with:
  - `4× MSAA` color + depth renderbuffer for razor-sharp 3D smartphone edges, Bezier ribbons, and angled UI cards.
  - `RGBA16F` (float16) temporal accumulation framebuffer supporting adaptive **`12×` tent-weighted shutter motion blur** during pans, whip-pans, orbital icon bursts, vacuum absorption, and 16-tap radial zoom burst.
  - True 3D perspective mesh renderer for the extruded brushed-titanium smartphone housing, metallic bezel rim, and rounded OLED display glass sheen.
- **Procedural Vector & UI Asset Baking:** `Pillow` (`PIL`) + `NumPy` (2× supersampled typography, glossy macOS/iOS squircles, vector maps, 6 distinct SaaS landing-page mockup templates, 24-app OLED screen, and faceted brand logos).
- **Encoding & Audio Muxing:** External `ffmpeg` / `ffprobe` CLI binary outputting broadcast-compliant **`1920×1080 @ 60/1` CFR H.264 High (`yuv420p`), full `bt709/bt709/bt709` (`tv` range), AAC LC `192k` `44.1 kHz` stereo, `0.0 ms` A/V drift**.

---

## 2. Python & CLI Requirements

Installed via `pip install -r skills/saas-product-launch/engine/requirements.txt`:

| Package / Binary | Minimum Version | License | Purpose |
| :--- | :--- | :--- | :--- |
| **Python** | `3.10+` | PSF | Core runtime & CLI |
| **`moderngl`** | `>= 5.8.2` | MIT | OpenGL 3.3 Core standalone offscreen GPU rendering |
| **`glcontext`** | `>= 2.5.0` | MIT | Headless OpenGL context creation (WGL / EGL / CGL) |
| **`numpy`** | `>= 1.24.0` | BSD-3-Clause | 3D matrix math, procedural gradient/noise maps, QA metrics |
| **`opencv-python`** | `>= 4.8.0` | Apache-2.0 | 30 fps Farneback optical flow QA & frame sampling |
| **`Pillow`** | `>= 10.0.0` | HPND | HiDPI vector squircles, UI cards, typography sprites, QA sheets |
| **`ffmpeg` & `ffprobe`** | `5.0+` (on `PATH`) | LGPL/GPL (CLI only) | Strict CFR BT.709 H.264/AAC encoding & stream inspection |

---

## 3. Cross-OS Typography Auto-Discovery (`engine/typography.py`)

No hardcoded user font files are required; `typography.py` resolves clean neo-grotesque display, variable sans, and serif faces automatically across operating systems:

| Role | Windows | macOS | Linux |
| :--- | :--- | :--- | :--- |
| **Neo-Grotesk Bold / Display** | `arialbd.ttf`, `segoeuib.ttf` | `Inter-Bold.ttf`, `SFNSDisplay-Bold.otf` | `DejaVuSans-Bold.ttf`, `LiberationSans-Bold.ttf` |
| **Neo-Grotesk Semibold / Regular** | `seguisb.ttf`, `arial.ttf`, `segoeui.ttf` | `Inter-SemiBold.ttf`, `SFNSDisplay-Regular.otf` | `DejaVuSans.ttf`, `LiberationSans-Regular.ttf` |
| **Variable Optical Display** | `SegUIVar.ttf` (`opsz=36`) | `SFNS.ttf`, `Inter-VariableFont_opsz,wght.ttf` | Falls back cleanly to static bold/regular |
| **Serif Accent** | `georgiab.ttf`, `timesbd.ttf` | `Georgia Bold.ttf` | `DejaVuSerif-Bold.ttf` |

---

## 4. Supporting Gainmotion Tools

- `shared/tools/video_qa.py` — Automated loudness, peak headroom, silence, still-frame, and shot continuity verification (auto-discovered by `engine/qa_tools.py`).
- `shared/tools/extract_audio_features.py` — Optional 60 fps RMS + word timestamp extraction when aligning scene transitions to a custom voiceover recording.
- `shared/reference-skills/kinetic-mograph-master/SKILL.md` — Overlapping velocity physics and visual inspection methodology.
