<!-- [Modified by Gemini - 2026-12-05] Human Overview for Gainmotion Skill #08 (saas-product-launch, Category 3: Product Launch) -->
# Skill #08 — Minimalist SaaS Product Launch Film (`saas-product-launch`)

> **Category:** Category 3 — **`Product Launch`** (`product-launch`)  
> **Engine:** 100% Data-Driven Python + **OpenGL 3.3 (`ModernGL`) GPU Compositor** (`4× MSAA`, adaptive `12×` float16 tent-weighted shutter, custom GLSL 330 shaders) + HiDPI Procedural Pillow/NumPy Vectors + FFmpeg BT.709

![Gainmotion Skill #08 — SaaS Product Launch Preview](showcase/preview_hero.jpg)

---

## Contents

- **9 Seamless Minimalist Commercial Scenes** driven 100% from a single JSON manifest:
  1. **Opening Typography** on a soft ambient studio cloud-fog canvas (`#E5–#F8`, zero flat white glare).
  2. **Radar Squircle → Progressive Glowing Sonar Iris → Barrel-Lens Procedural Vector Map + Glitch Headline** (`"Everywhere"`).
  3. **Persistent 2D World Canvas Trail** linking 3 glossy macOS/iOS squircle icons along two smooth S-curve Bezier ribbons with zero-mean camera tracking.
  4. **6 Procedural SaaS Web Mockup Cards** (`browser_stack`, `dashboard_bars`, `floating_tickets`, `neon_arc`, `wind_turbines`, `concentric_rings`) with foreground DoF blur and directional whip-pan left.
  5. **Kinetic Accent Typography + Viscous Slow-Creep Zoom** highlighting the friction point (`"So, thinking slows"`).
  6. **High-Contrast Dark CRT Cut** (`#06050A`) with horizontal CRT scanlines, focused white halation, and upward ghost echo (`"context disappears"`).
  7. **True 3D Perspective Titanium Smartphone** (Dynamic Island, status bar, 24-app grid, notification badges, reflective OLED screen) with **5 productivity icons bursting radially out, orbiting cleanly, and vacuuming back inside** before a smooth right whip-pan.
  8. **3 Stacked Pastel Feature Cards** with **GPU SDF `overflow: hidden`** clipped bottom-right icons, camera pull-back headline (`"Grow together"`), and 16-tap **radial zoom burst** exit.
  9. **Glossy Raised Brand Logo Tile → Slide-Left Tagline Lockup** supporting custom transparent PNG logos (`logo_image_path`), procedural `obsidian_crystal`, clean geometric `monogram`, or 3D `notion_cube`.
- **Starter Manifests Included:**
  - [`engine/manifests/obsidian_showcase.json`](engine/manifests/obsidian_showcase.json) — Complete **Obsidian** showcase configuration.
  - [`engine/manifests/template_launch.json`](engine/manifests/template_launch.json) — Neutral emerald-teal **Flowspace** starter template ready for any SaaS or app brand.

---

## Verified Showcase Output

| Metric | Verified Result ([`obsidian_launch_sample.mp4`](showcase/obsidian_launch_sample.mp4)) |
| :--- | :--- |
| **Resolution & Frame Rate** | `1920×1080` (16:9) · constant **`60/1 fps`** (`1,150` frames, `19.1667 s`) |
| **Video & Color Pipeline** | `H.264 High` (`yuv420p`), full **`bt709/bt709/bt709`** (`tv` range), `12.94 MB` |
| **Audio & Sync** *(verified numerically)* | `AAC LC` `44.1 kHz` stereo `194.6 kbps` · **`0.0 ms` A/V drift** · peak `-2.5 dB` |
| **30 fps Motion & Smoothness** | `pct_slow_flow<1.5: 64.98%` · `flow_p50: 0.821` · `flow_p90: 8.390` · **`mean_jerk: 2.831`** |
| **Luminance & Full-Bleed** | `mean_luma: 211.92` · `dark_lt10: 1` (Scene 6 only) · `white_gt242: 0` · 100% edge-to-edge |
| **Automated QA (`video_qa.py`)** | **`failed: []`** (`longest_silence: 0.15 s`, `longest_still: 1.17 s`, `longest_shot: 5.8 s`) |
| **Visual Proof** | [Hero Banner](showcase/preview_hero.jpg) · [2 fps Sheet](showcase/qa_sheet_2fps.jpg) · [10 fps Strips](showcase/qa_strip_10fps_iris_map.jpg) · [QA Report](showcase/QA_REPORT.md) |

---

## Purpose

Empower solo founders, product teams, and AI coding agents to generate **Apple / Linear / Notion-caliber minimalist SaaS product launch commercials** in ~73 seconds on GPU straight from JSON — without After Effects licenses, fragile `.aep` templates, or manual keyframe scrubbing.

---

## Reading Order

1. **[`SKILL.md`](SKILL.md)** — Agent contract, Phase 0 Product-First intake, 9-scene grammar, and QA gates.
2. **[`references/MOTION_PHYSICS_CHEATSHEET.md`](references/MOTION_PHYSICS_CHEATSHEET.md)** — Punctuated studio motion curves, adaptive `12×` shutter, zero-mean 2D canvas tracking, and shader formulas.
3. **[`DEPENDENCIES_AND_STACK.md`](DEPENDENCIES_AND_STACK.md)** — Hardware/GPU stack, Python libraries, and cross-OS font resolution.
4. **[`FRAME_BY_FRAME_ANALYSIS.md`](FRAME_BY_FRAME_ANALYSIS.md)** — Measured 30 fps reference dissection and numeric targets.
5. **[`showcase/QA_REPORT.md`](showcase/QA_REPORT.md)** — Full `ffprobe`, optical flow, and `video_qa.py` proof for the bundled Obsidian showcase.

---

## Quick Start

```bash
# 1. Install dependencies (Python 3.10+, FFmpeg on PATH, OpenGL 3.3 GPU driver)
pip install -r skills/saas-product-launch/engine/requirements.txt

# 2. Verify portability & GPU pipeline on your machine (0 external media required)
python -I -B skills/saas-product-launch/engine/test_engine.py

# 3. Render 13 fast hero preview stills from the starter template
python -I skills/saas-product-launch/engine/render.py \
  --manifest skills/saas-product-launch/engine/manifests/template_launch.json \
  --previews ./tmp_previews \
  --previews-only

# 4. Customize your brand JSON + audio.wav, then render full 1080p60 BT.709 MP4
python -I skills/saas-product-launch/engine/render.py \
  --manifest ./my_brand_launch.json \
  --output ./my_brand_launch_60fps.mp4 \
  --subframes 12 --crf 16

# 5. Run full visual + numeric QA
python -I skills/saas-product-launch/engine/qa_tools.py \
  --video ./my_brand_launch_60fps.mp4 \
  --out-dir ./my_brand_qa
python shared/tools/video_qa.py ./my_brand_launch_60fps.mp4
```
