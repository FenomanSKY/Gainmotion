<!-- [Modified by Gemini - 2026-12-04] Technical Stack, Shaders & Cross-OS Font Matrix for Gainmotion Skill #05 (social-ui-edit) -->
# Dependencies & Technical Stack — Skill #05 (`social-ui-edit`)

This document details every runtime requirement, GPU shader stage, cross-platform font mapping, and optional cutout matte utility used by `skills/social-ui-edit/engine/`.

---

## 1. Core System Requirements

| Requirement | Specification | Notes |
| :--- | :--- | :--- |
| **Python** | `3.10+` (tested on Python `3.12` / `3.13` / `3.14`) | Safe under isolated mode (`python -I -B`) thanks to explicit `sys.path` guard. |
| **GPU / OpenGL** | OpenGL `3.3+` Core Profile | Runs headless via `moderngl.create_standalone_context(require=330)` on AMD Radeon, NVIDIA GeForce/RTX, Intel Arc/UHD, Apple OpenGL, and Mesa llvmpipe/EGL. |
| **FFmpeg & FFprobe** | FFmpeg `5.x+` on `PATH` | Used for raw RGB24 → H.264 `yuv420p` BT.709 + AAC `192k` `44.1 kHz` stereo encoding, audio duration probing, and `qa_tools.py` / `video_qa.py`. |

---

## 2. Python Package Dependencies (`engine/requirements.txt`)

| Package | Version Constraint | License | Role in Engine |
| :--- | :--- | :---: | :--- |
| **`Pillow`** | `>=10` | HPND / MIT-CMU | TrueType typography rasterization, 3D beveled glass clock masks, 19 procedural UI icons, speech bubbles, procedural `1100×1100` CD-R artwork, EXIF-aware photo loading & Gaussian blur backdrops. |
| **`numpy`** | `>=1.26` | BSD-3-Clause | Procedural diffraction rainbow & glow plates, RMS loudness smoothing, glass gradient bevels, and QA pixel delta calculations. |
| **`opencv-python`** | `>=4.8` | Apache-2.0 | Frame-addressed decoding of `.mp4` (H.264) and `.webm` (VP9) video slots (`media.py`) with LRU cache, sub-frame linear blending (`cv2.addWeighted`), and blurred video backdrops. |
| **`moderngl`** | `>=5.10,<6` | MIT | Headless OpenGL 3.3 standalone context, offscreen FBOs (4 shutter accumulation targets + previous-scene transition buffer + resolve output), mipmapped textures, and GL screen-space scissoring. |
| **`glcontext`** | `>=3,<4` | MIT | Native cross-OS OpenGL backend creation (`wgl` on Windows, `cgl` on macOS, `egl`/`glx` on Linux). |

Install all dependencies in one command:
```bash
pip install -r skills/social-ui-edit/engine/requirements.txt
```

---

## 3. OpenGL 3.3 Shader Pipeline (`engine/graphics.py` & `engine/transitions.py`)

| Shader Program | Purpose | Key Features |
| :--- | :--- | :--- |
| **`VERTEX` + `FRAG`** (`graphics.py`) | Main design-space (`960×720`) 2.5D compositor | Per-group 3D yaw perspective pivot (`local.y`, `local.zw`), camera zoom/pan/roll, anti-aliased rounded-rectangle SDF (`fwidth(d)`), vertical edge feathering (`shape.y`), directional wipe (`shape.zw`), 5-tap radial zoom blur (`radial`), **stage-lighting `warmGrade` blue-spill neutralizer + amber lift**, monochrome (`effect.x`), contrast (`effect.y`), negative invert (`effect.z`), and vignette (`effect.w`). |
| **`RESOLVE`** (`graphics.py`) | Subframe shutter blend & aspect framing | Blends `1` or `4` offscreen subframe FBOs (`count == 4` for `180°` motion blur on fast moves) and maps 4:3 design space cleanly to any requested even resolution (`frameAspect`). |
| **`FRAGMENT`** (`transitions.py`) | Inter-scene GPU transitions | `effect == 1`: Inverse orthographic projection of a page wrapped around a diagonal cylinder (`page-peel` with curled back-page highlight and cast shadow). `effect == 2 / 3`: Rotational circular `iris-spin` shrinking/rotating the outgoing scene into the spinning CD-R. |

---

## 4. Cross-Platform Font Auto-Discovery Matrix (`engine/graphics.py`)

All 9 typographic roles auto-discover native fonts across Windows (`%WINDIR%/Fonts`), macOS (`/System/Library/Fonts`, `/Library/Fonts`, `~/Library/Fonts`), and Linux (`/usr/share/fonts`, `~/.local/share/fonts`) with O(1) direct lookup followed by recursive case-insensitive fallback:

| Role | Usage in Templates | Windows Primary | macOS Fallback | Linux Fallback |
| :--- | :--- | :--- | :--- | :--- |
| **`ui`** | SMS input, subtitles, Library description, pills | `segoeui.ttf` | `SFNS.ttf` / `HelveticaNeue.ttc` | `LiberationSans-Regular.ttf` / `DejaVuSans.ttf` |
| **`bold`** | Headers (`Updates`, `Library`, `Lyrics`, handles) | `segoeuib.ttf` | `SFNSDisplay-Bold.otf` / `Arial Bold.ttf` | `LiberationSans-Bold.ttf` / `DejaVuSans-Bold.ttf` |
| **`light`** | Delicate secondary UI captions | `segoeuil.ttf` | `HelveticaNeue-Thin.otf` | `NotoSans-Light.ttf` / `DejaVuSans.ttf` |
| **`mono`** | Desktop file labels (`photo.jpg`, `23x23px`), closing credit | `consola.ttf` | `Menlo.ttc` / `SFNSMono.ttf` | `LiberationMono-Regular.ttf` / `DejaVuSansMono.ttf` |
| **`serif`** | CD-R markings (`CD-R`, `700 MB`), Color editorial title | `georgia.ttf` | `Georgia.ttf` / `Palatino.ttc` | `LiberationSerif-Regular.ttf` / `DejaVuSerif.ttf` |
| **`italic`** | CD-R `Recordable`, B&W climax title | `georgiai.ttf` | `Georgia Italic.ttf` / `Times Italic.ttf` | `LiberationSerif-Italic.ttf` / `DejaVuSerif-Italic.ttf` |
| **`marker`** | Hand-written Sharpie track title on CD-R face | `MISTRAL.TTF` | `MarkerFelt.ttc` / `ChalkboardSE.ttc` | `Caveat-Bold.ttf` / `DejaVuSans-BoldOblique.ttf` |
| **`script`** | Cursive signature beneath IG Feed carousel | `BRUSHSCI.TTF` | `SnellRoundhand.ttc` / `Brush Script.ttf` | `Pacifico-Regular.ttf` / `DejaVuSerif-Italic.ttf` |
| **`clock`** | Giant 3D beveled glass numerals (`23 / 05`) | `ARIALN.TTF` | `HelveticaNeue-CondensedBold.ttf` / `DINCondensed-Bold.ttf` | `LiberationSansNarrow-Regular.ttf` / `DejaVuSansCondensed.ttf` |

---

## 5. Optional Foreground Cutout Matte Workflow (For `clock` Depth Layering)

To place the giant 3D glass numerals (`23 / 02..05`) **behind** your subject's head and shoulders in the `clock` scene:

1. Provide a transparent RGBA cutout PNG matching the dimensions of the `clock` hero portrait (e.g., `"p04": {"file": "p04.jpg", "cutout": "p04_cutout.png", "focus": [0.48, 0.31]}`).
2. You can generate the cutout using any local matting model (ORMBG 1024 px ONNX, `rembg`, or Photoshop/GIMP alpha mask):
   - **Important ORMBG normalization note:** When running `ormbg_quantized.onnx` directly via `onnxruntime`, normalize input strictly as `rgb.astype(np.float32) / 255.0` (do **not** subtract `0.5`, which is specific to IS-Net and causes alpha holes in striped/high-contrast clothing).
3. If `"cutout"` is omitted, the engine gracefully renders the glass clock cleanly over the hero portrait with zero errors.

---

## 6. Shared Gainmotion Tools

- `../../shared/tools/extract_audio_features.py` — Extracts `60 fps` RMS envelopes (`rms_60fps.json`) and optional `faster-whisper` word timestamps (`lyrics.json`).
- `../../shared/tools/video_qa.py` — Audits silence, frozen segments, shot durations, and audio headroom (`failed: []` gate).
- `../../shared/reference-skills/kinetic-mograph-master/SKILL.md` — Shared motion physics and honest visual QA guidelines.
