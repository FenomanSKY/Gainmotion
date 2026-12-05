<!-- [Modified by Gemini - 2026-12-05] Gainmotion Skill #10 (desktop-atlas-lyric) — Dependencies & Rendering Stack -->
# Dependencies & Rendering Stack — Skill #10 (`desktop-atlas-lyric`)

## 1. Core Rendering Platform

| Layer | Technology | Role |
| :--- | :--- | :--- |
| **3D GPU Compositor** | **Python 3 + OpenGL 3.3 Core (`ModernGL` + `glcontext`)** | Hardware-accelerated standalone offscreen rendering (`4× MSAA`, Float16 temporal shutter accumulation, aspect-safe projective quad batching, SDF screen-space rounded-box & circle masking, subtle studio OLED vignette resolve) |
| **HiDPI UI, Cartography & Editorial Art** | **Pillow (`PIL`) + NumPy + OpenCV** | Pre-rendered HiDPI OS chrome plates (`1.15×–1.55×` oversampled), procedural vector maps (rivers, parks, topographic contours, highways, route shields), theme-reactive monument artwork, 6 chiaroscuro living editorial photos, pure PIL vector UI icons, & tactile paper/wood materials |
| **Motion Choreography** | **NumPy + `CameraSpline` (PCHIP)** | Shape-preserving cubic PCHIP camera splines, manifest cue retargeting, duration-adaptive `long_boost` anti-stiffness drift, and exact screen-space mask handoffs (`iris`, `chevron`, `newsprint photo box`) |
| **Video & Broadcast Audio Muxing** | **FFmpeg + FFprobe** *(external CLI binary)* | Raw RGB24 pipe → H.264 `yuv420p` constant `60/1 fps` full **BT.709** (`bt709/bt709/bt709`, `tv` range) + AAC `192k 44.1 kHz` stereo with measured `-2.85 dB` mono-downmix calibration & `-2.2 dB` soft ceiling (`0.0 ms` drift) |
| **Automated QA & Verification** | **`engine/qa_tools.py` + `shared/tools/video_qa.py`** | Stream & color-tag checks (`ffprobe`), loudness/silence/stillness audit (`video_qa.py`), unified 30 fps `240×240` optical flow (`p90`) / jerk / luma / center near-static audit, 8-panel ASCII hero grid, 2 fps sheet & 10 fps transition strips |

---

## 2. Python Packages (`engine/requirements.txt`)

```text
moderngl>=5.10.0
glcontext>=3.0.0
numpy>=1.26.0
opencv-python>=4.9.0
Pillow>=10.3.0
```

External CLI binaries required on `PATH`: `ffmpeg` and `ffprobe`.

---

## 3. Pure Cross-OS Vector UI Icon System

Rather than relying on OS-specific Unicode symbol fonts (`Segoe UI Symbol`, `Apple Symbols`, etc.) that frequently render as missing-glyph boxes (`□`) on Linux or headless CI environments, `engine/art.py` draws all **24 UI icons** directly using Pillow vector primitives (`draw_vector_icon()`):
- **Media & Player:** `spotify`, `search`, `pause`, `play`, `prev`, `next`, `shuffle`, `plus_circle`, `download`, `dots`, `music`
- **Desktop & Navigation:** `win_logo`, `browser`, `terminal`, `home`, `folder_mini`, `code_file`, `share`, `chevron_right`, `chevron_down`, `arrow_right`
- **System & Social:** `wifi`, `bluetooth`, `airplane`, `shield`, `sun`, `captions`, `volume`, `battery`, `star`, `heart`, `comment`, `repost`

---

## 4. Eight-Role Cross-OS Typography Matrix (`engine/art.py`)

Font resolution automatically searches Windows (`%WINDIR%\Fonts`), Linux (`/usr/share/fonts/...`), and macOS (`/System/Library/Fonts/...`, `/Library/Fonts`) with graceful fallback:

| Role | Windows | Linux | macOS | Usage |
| :--- | :--- | :--- | :--- | :--- |
| `ui` | `segoeui.ttf` | `DejaVuSans.ttf` / `LiberationSans-Regular.ttf` | `Arial.ttf` / `Helvetica.ttc` | OS chrome, Google pill text, Explorer labels, Quick Settings labels |
| `bold` | `segoeuib.ttf` | `DejaVuSans-Bold.ttf` / `LiberationSans-Bold.ttf` | `Arial Bold.ttf` | Track titles, Maps Place Card headers, Social Feed captions |
| `black` | `seguibl.ttf` | `DejaVuSans-Bold.ttf` | `Arial Black.ttf` | Radial arc words, GPS trail words, Horizon split word, Spotify Lyrics |
| `mono` | `consola.ttf` | `DejaVuSansMono.ttf` / `LiberationMono-Regular.ttf` | `Menlo.ttc` | VS Code IDE syntax lines, newspaper folio/issue tags |
| `serif` | `georgia.ttf` | `DejaVuSerif.ttf` / `LiberationSerif-Regular.ttf` | `Times New Roman.ttf` | Editorial broadsheet body columns |
| `mast` | `BOD_BI.TTF` / `georgiaz.ttf` | `DejaVuSerif-BoldItalic.ttf` | `Georgia Bold Italic.ttf` | Living broadsheet masthead & pull quotes |
| `headline` | `BOD_CB.TTF` / `georgiab.ttf` | `DejaVuSerif-Bold.ttf` | `Times New Roman Bold.ttf` | Broadsheet display headlines & sidebar titles |
| `cond` | `impact.ttf` | `DejaVuSansCondensed-Bold.ttf` | `Arial Narrow Bold.ttf` | 2-column broadsheet condensed banners (`col1_headline`, `col2_headline`) |

---

## 5. Supporting Reference Skills

- **`shared/reference-skills/kinetic-mograph-master/SKILL.md`** — Overlapping velocity curves, smooth whip transitions, and center-frame anti-static standards.
- **`shared/tools/extract_audio_features.py`** — Extracts 60 fps RMS envelopes and optional Faster-Whisper word timestamps for new songs.
- **`shared/tools/video_qa.py`** — Automated broadcast audio peak, silence, stillness, and shot pacing audit.
