<!-- [Modified by Gemini - 2026-12-08] Dependencies, Platform Stack & Cross-OS Font Matrix for Gainmotion Skill #12 (scrapbook-voyage-edit) -->
# Dependencies & Platform Stack — Skill #12 (`scrapbook-voyage-edit`)

## 1. Rendering Platform (100% Code-Driven GPU, Zero Paid GUI)

- **GPU Compositor:** OpenGL 3.3 Core standalone context via **`ModernGL` (`moderngl>=5.10,<6`)** + **`glcontext>=3,<4`**.
- **Framebuffer Pipeline:**
  - `4× MSAA` `RGBA16F` scene renderbuffer + `4× MSAA` depth buffer (`1920×1080` default).
  - Resolved Float16 single-sample texture → additive Float16 shutter accumulation buffer (`3×`, `5×`, or `7×` tent-weighted sub-frames driven dynamically by camera velocity).
  - Final 8-bit post-FX pass: velocity-scaled radial chromatic aberration, 4-ring soft bloom, mood-evolving anamorphic light leak/flare, filmic highlight rolloff, soft vignette, and temporal micro-grain.
- **CPU Asset Synthesis:** `Pillow>=10` + `NumPy>=1.26` generate all 5 zone textures, torn-paper edges, halo-free drop shadows, 220 zine clippings, 65 washi tapes, 3D voyage props, 7 torn-paper typography plaque styles, and portrait-safe (`focus_y=0.25`) photo frames once at startup (~4–6 s).
- **Video Encoding & Audio Muxing:** External **`ffmpeg` + `ffprobe`** CLI (`libx264` High profile `yuv420p`, full `BT.709` `tv` range + `h264_metadata` bitstream tagging, `-fps_mode cfr`, AAC `192k` `44.1 kHz` stereo, `+faststart`, `0.0 ms` drift). Optional `--encoder h264_amf` for AMD GPUs.
- **Bundled Default Audio Assets:**
  - `engine/audio/somebody_to_you_44p5s.flac` (`5.07 MB`, lossless PCM, exact `44.500 s`, zero encoder priming delay).
  - `engine/audio/voyage_audio_features_60fps.json` (`2,670` pre-computed 60 fps RMS samples).
- **QA & Optical Flow Analysis:** `opencv-python>=4.8` (`cv2.calcOpticalFlowFarneback`) + Gainmotion `shared/tools/video_qa.py`.

---

## 2. Python Dependencies (`engine/requirements.txt`)

```text
Pillow>=10
numpy>=1.26
opencv-python>=4.8
moderngl>=5.10,<6
glcontext>=3,<4
```

Install cleanly in any Python 3.10+ virtual environment:
```bash
pip install -r skills/scrapbook-voyage-edit/engine/requirements.txt
```

---

## 3. Cross-OS Font Auto-Discovery Matrix (`engine/fonts.py`)

`fonts.py` recursively indexes standard system font directories on **Windows**, **macOS**, and **Linux** (plus optional `matplotlib` bundled TTFs if `matplotlib` is present) with **zero hardcoded personal paths**:

| Role | Visual Usage | Windows | macOS | Linux / Fallback |
| :--- | :--- | :--- | :--- | :--- |
| `impact` | Giant torn-paper headlines, gold `WANNA BE`, `TO YOU!` | `impact.ttf`, `ARIALNB.TTF`, `arialbd.ttf` | `Impact.ttf`, `Anton-Regular.ttf` | `DejaVuSans-Bold.ttf`, `LiberationSans-Bold.ttf` |
| `sans_bold` | Ransom-note headlines, QA headers | `segoeuib.ttf`, `arialbd.ttf`, `bahnschrift.ttf` | `SFNSDisplay-Bold.otf`, `HelveticaNeue.ttc` | `DejaVuSans-Bold.ttf`, `NotoSans-Bold.ttf` |
| `serif_bold` / `serif_italic` | Zine clippings, magazine-torn photo captions | `georgiab.ttf`, `georgiai.ttf` | `Georgia Bold.ttf`, `Georgia Italic.ttf` | `DejaVuSerif-Bold.ttf`, `LiberationSerif-Italic.ttf` |
| `script` | Live-ink love letter, Polaroid/stamp captions, `Dear You,` | `segoeprb.ttf`, `segoescb.ttf`, `comicbd.ttf` | `SnellRoundhand.ttc`, `MarkerFelt.ttc` | `URWChanceryL-MediItal.ttf`, `DejaVuSerif-BoldItalic.ttf` |
| `mono_bold` | Postage stamps, boarding passes, `AIR 01`, 35mm Kodak roll edge | `consolab.ttf` | `Consolas Bold.ttf`, `Menlo.ttc` | `DejaVuSansMono-Bold.ttf`, `LiberationMono-Bold.ttf` |

---

## 4. Supporting Gainmotion Reference Skills & Tools

- [`shared/reference-skills/kinetic-mograph-master/SKILL.md`](../../shared/reference-skills/kinetic-mograph-master/SKILL.md) — Overlapping camera velocity physics and zero-cut continuity standards.
- [`shared/tools/video_qa.py`](../../shared/tools/video_qa.py) — Automated loudness, silence, stillness, and shot-length verification.
- [`shared/tools/extract_audio_features.py`](../../shared/tools/extract_audio_features.py) — Only needed if an advanced user intentionally swaps out the bundled default soundtrack and re-extracts a custom 60 fps RMS curve.
