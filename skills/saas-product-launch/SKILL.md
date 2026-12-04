---
name: saas-product-launch
description: Create 60 fps widescreen (1920x1080 default or custom even resolution, H.264 BT.709, AAC 192k) minimalist SaaS & app product launch commercial films powered by a hardware-accelerated OpenGL 3.3 GPU compositor (moderngl) with 4x MSAA, adaptive 12x float16 tent-weighted shutter accumulation, and procedural HiDPI vector/UI synthesis across 9 seamless scenes — (1) soft studio cloud-fog opening blur-in typography, (2) glossy radar squircle expanding via a glowing progressive sonar iris into a barrel-lens procedural vector map + glitch smash headline, (3) persistent 2D canvas Bezier world trail linking 3 glossy squircle icons, (4) 6 procedural SaaS web mockup cards with depth-of-field and left whip-pan, (5) kinetic accent typography with viscous slow-creep zoom, (6) dark CRT scanline + halation contrast cut, (7) true 3D perspective titanium smartphone with Dynamic Island, 24-app grid, badges, and 5 radially orbiting/vacuumed icons, (8) 3 stacked pastel feature cards with GPU SDF overflow:hidden icons and camera pull-back + radial zoom burst, and (9) glossy raised brand logo tile sliding left into a crisp tagline lockup. Use whenever the user asks for a SaaS launch film, Apple/Linear/Notion-style minimalist commercial, startup promo video, app showcase commercial, or to customize Gainmotion Skill #08.
metadata:
  skill_id: "08"
  author: FenomanSKY
  version: "1.0.0"
  repository: https://github.com/FenomanSKY/Gainmotion
  category: product-launch
---

<!-- [Modified by Gemini - 2026-12-05] Gainmotion Skill #08 — Portable Multi-Agent Contract (Category 3: Product Launch — OpenGL 3.3 SaaS Product Launch Film Engine) -->
# Skill #08 — Minimalist SaaS Product Launch Film (`saas-product-launch`)

This skill produces studio-grade, minimalist **SaaS & app product launch commercials** (`1920×1080` default 16:9 or any even resolution, constant `60/1 fps`, H.264 High `yuv420p` full BT.709, AAC `192k` `44.1 kHz` stereo, `0.0 ms` A/V drift) powered by a **hardware-accelerated OpenGL 3.3 GPU compositor (`moderngl`)** with `4× MSAA`, adaptive `12×` float16 tent-weighted temporal shutter accumulation, and 100% procedural HiDPI vector/UI textures — driven completely by a single portable JSON manifest and audio track, with **zero After Effects templates**, **zero third-party watermarks**, **zero cinema letterbox**, and **zero unintended blank frames**.

---

## Mandatory Reading Order (Read Before Generating)

Read files relative to this skill folder (`skills/saas-product-launch/`):

1. **This file (`SKILL.md`)** — 5-phase production workflow, Phase 0 Product-First intake, 9-scene commercial grammar, JSON manifest contract, and hard visual/motion QA gates.
2. **`references/MOTION_PHYSICS_CHEATSHEET.md`** — Self-contained reference for punctuated studio motion curves, adaptive `12×` float16 tent shutter, zero-mean 2D persistent canvas drift, progressive sonar iris (`iris_lin ** 1.55`), dark CRT halation balance, and GPU SDF `overflow: hidden` card clipping (works standalone for `npx skills` installs).
3. **`DEPENDENCIES_AND_STACK.md`** — OpenGL 3.3 GPU requirements, Python dependencies, cross-OS typography auto-discovery, and FFmpeg BT.709 broadcast encoding flags.
4. **`FRAME_BY_FRAME_ANALYSIS.md`** — Measured 30 fps ground truth of the 9-scene minimalist commercial pacing (`mean_luma`, `pct_slow_flow`, `flow_p50/p90`, `30fps mean_jerk`), soft studio cloud-fog HEX bounds (`#E5–#F8`, zero `#FFFFFF` clipping), and micro-detail checklist.
5. *(When installed as full Gainmotion repo or Claude Code plugin)* **`../../shared/reference-skills/kinetic-mograph-master/SKILL.md`** — Overlapping velocity physics and visual QA methodology.

---

## Architecture Overview (`engine/`)

| Module | Responsibility |
| :--- | :--- |
| `engine/render.py` | Portable CLI (`--manifest`, `--output`, `--previews`, `--previews-only`, `--preview-times`, `--subframes`, `--crf`, `--preset`), relative `audio_path` resolution, adaptive `12×` tent-weighted shutter loop, and H.264 High BT.709 + AAC 192k FFmpeg muxer. |
| `engine/renderer_gl.py` | OpenGL 3.3 Core `GLStudioRenderer` with `4× MSAA` renderbuffer, float16 accumulation FBO, and custom GLSL 330 shaders (ambient studio cloud-fog, barrel-lens map + glowing sonar iris + glitch modes, anti-aliased Bezier ribbon, dark CRT horizontal scanlines + white halation, true 3D perspective titanium smartphone mesh with metallic specular/fresnel + OLED corner clipping, SDF rounded pill cards + `overflow: hidden` clip rects, and 16-tap radial zoom burst). |
| `engine/scenes.py` | 100% data-driven 9-scene director (`SceneDirector`) controlling zero-mean 2D persistent canvas navigation, progressive sonar iris, 6-card parallax constellation, sticky slow-creep zoom, 3D phone turntable + orbital icon vacuum, stacked pastel card camera pull-back, and brand lockup slide-left choreography. |
| `engine/assets_icons_map.py` | High-DPI procedural vector texture synthesis: glossy macOS/iOS squircles, radar sweep layers, detailed vector city/knowledge maps (`london_bright`, `obsidian_violet`), 3 trail icons (`notes_pad`, `markdown_doc`, `reminders_list`, `tags_bookmarks`, `pages_pen`, `graph_node`), Scene 8 clipped card icons (`checklist`, `document`, `lightbulb`, `link_chain`, `graph_cluster`), and Scene 9 glossy logo tile (`obsidian_crystal`, `monogram`, `notion_cube`, or custom transparent PNG `logo_image_path`). |
| `engine/assets_ui_phone.py` | High-DPI procedural UI textures: 6 SaaS web mockup card styles (`browser_stack`, `dashboard_bars`, `floating_tickets`, `neon_arc`, `wind_turbines`, `concentric_rings`), full 860×1860 smartphone OLED screen (Dynamic Island, status time, procedural wallpaper, 24-app grid, red notification badges, dock), and 10 vector orbit icon types. |
| `engine/typography.py` | Cross-OS font auto-discovery (Windows/macOS/Linux) for neo-grotesque display, variable sans, and serif roles + 2× supersampled tightly tracked per-word baseline sprite baking. |
| `engine/easing.py` | Studio graph-editor easing curves (`ease_settle`, `ease_whip`, `ease_pop_micro`, cubic Bezier 2D evaluator) with zero gratuitous shake or cartoonish bounce. |
| `engine/schema.py` | Strict JSON manifest validator + manifest-relative path resolver for `meta.audio_path` and `scene9_lockup.logo_image_path`. |
| `engine/qa_tools.py` | Portable QA CLI outputting `ffprobe` metadata, 30 fps Farneback optical flow/jerk/luma/full-bleed metrics, `qa_sheet_2fps.jpg`, three 10 fps transition strips (`qa_strip_10fps_*.jpg`), `qa_metrics.json`, and `shared/tools/video_qa.py`. |
| `engine/test_engine.py` | Self-contained 5-part regression suite (zero external media required) validating cross-OS fonts, negative schema checks, bundled manifests, 9-scene GPU sweep, CLI `--previews-only`, and synthetic 1080p60 BT.709 encode + `ffprobe` + `video_qa.py`. |

---

## 9-Scene Commercial Grammar (`manifest.json`)

| Scene | Window (Default `19.17 s`) | Signature Visuals & Punctuated Studio Motion |
| :-: | :--- | :--- |
| **1** | `0.00–0.78 s` (`scene1_opening`) | Soft ambient studio cloud-fog canvas (`#E5–#F8`, zero flat `#FFFFFF` clipping); staggered 2-word blur-in reveal (`sigma 14 → 0 px`) with gentle living scale breath and clean overlap exit. |
| **2** | `0.71–2.40 s` (`scene2_everywhere`) | Glossy radar squircle pops in with rotating sweep cone → progressive glowing sonar iris (`iris_lin ** 1.55`) reveals a procedural barrel-lens vector map with custom labels → 3-beat glitch smash lands on giant bold headline (`"Everywhere"`) → smooth optical push-in (`0.98 → 1.66×`) → radial-blurred crash-zoom cut. |
| **3** | `2.40–5.33 s` (`scene3_trail`) | **True persistent 2D world canvas** — 3 glossy squircle icons connected by two sleek 20 px anti-aliased S-curve Bezier ribbons; camera pans diagonally across world coordinates with zero-mean local drift (keeping every icon vertically centered) before Icon 3 shrinks cleanly to `0.235×` anchor. |
| **4** | `5.30–6.67 s` (`scene4_tabs`) | 6 rich SaaS web mockup cards slide in around the shrunken center anchor (depth-of-field blur on foreground card), glide monotonically across parallax depths with zero shake, and **whip-pan left** with directional shutter blur to clean studio space. |
| **5** | `6.93–9.24 s` (`scene5_slows`) | 3-word staggered blur-in with highlighted brand accent word → fast crash-zoom (`1.06 → 2.52×`) into **sticky viscous slow-creep** (`2.52 → 3.06×`) → swift pull-back exit. |
| **6** | `9.23–10.22 s` (`scene6_dark`) | High-contrast smash into deep obsidian (`#06050A`) with horizontal CRT scanlines, focused white halation, and bold `108 px` contrast copy (`"context disappears"`) gliding up with a subtle accent ghost echo. |
| **7** | `10.23–13.56 s` (`scene7_phone`) | **True 3D perspective titanium smartphone** rises and sweeps smoothly in yaw (`-48° → +44°`) with Dynamic Island, 24-app grid, and red badges → **5 productivity icons burst radially out** from behind the phone, orbit cleanly around the bezel, and **vacuum back into the phone** before a smooth right whip-pan exit. |
| **8** | `13.68–16.39 s` (`scene8_cards`) | 3 stacked pastel feature pills slide and push upward sequentially, each featuring bold left copy and a large right-bottom vector icon clipped cleanly via **GPU SDF `overflow: hidden`** → camera pulls back smoothly to frame all 3 cards beneath the headline (`"Grow together"`) → 16-tap **radial zoom burst** exit. |
| **9** | `16.47–19.17 s` (`scene9_lockup`) | Glossy raised squircle brand logo tile (custom PNG, `obsidian_crystal`, `monogram`, or `notion_cube`) pops in centered → slides smoothly left (`~817 px` balanced lockup) as two crisp tagline words blur-in cleanly on its right → steady hero hold + subtle micro-settle finish. |

---

## 5-Phase Production Workflow (Mandatory)

### Phase 0 — Product-First Interactive Intake *(When Invoked Directly Without Full Details)*
Because Category 3 (`product-launch`) builds **commercial product films** (not lyric edits), run **two focused sequential steps** in the user's language (skip any items already provided):

1. **Product Identity & Core Commercial Message First:**
   - **Product / Brand Name & 2-Word Tagline** (e.g., `Flowspace` — `Work. In Sync.`).
   - **Core Pain → Solution Story** (or let AI draft the full 9-scene script from a 1–2 sentence product description):
     - Scene 1 hook (`2 words`), Scene 2 map headline + 6 domain labels, Scene 3 three workflow concepts, Scene 4 six scattered tool/tab headlines, Scene 5 problem statement (`So, <verb> slows`), Scene 6 dark contrast (`<noun> disappears`), Scene 8 headline + 3 feature pill titles/subtitles.
2. **Voiceover Audio, Visual Branding & Output Specs Second:**
   - **Audio Track (`meta.audio_path`):**
     - **User's own voiceover + music mix** (`.wav`/`.mp3`/`.aac`, ~`19.17 s` for default pacing) *(Recommended)*
     - **AI-generated clean TTS voiceover + ambient bed + UI whoosh/pop SFX** (timed directly to the 9 scene timestamps).
   - **Brand Palette & Logo Asset:**
     - **Auto-match studio palette from brand primary HEX** *(Recommended — soft studio tint `#F5–#F8`, bold accent HEX, matching pastel triad for Scene 8)*
     - **Logo Tile (`scene9_lockup`):** user's transparent PNG (`logo_image_path`), clean geometric **`monogram`** (`logo_text`), faceted **`obsidian_crystal`**, or 3D **`notion_cube`**.
   - **Canvas & Shutter Quality:** `1920×1080` 16:9 `60 fps` (`--subframes 12` adaptive tent shutter) *(Recommended)*, or custom even resolution (`1080×1080`, `1080×1920`).

### Phase 1 — Audio Preparation & Timing Alignment
1. Prepare a clean `44.1 kHz` stereo `.wav` track (`19.1667 s` for default 9-scene timing, normalized to peak `<= -1.5 dB` and `>= -12 dB`, with `longest_silence_s < 1.0 s`).
2. Align scene timestamps in the manifest to the voiceover beats:
   - `0.0–6.5 s`: Problem setup (Scenes 1–4)
   - `6.9–10.2 s`: Friction & dark contrast (Scenes 5–6)
   - `10.2–16.4 s`: Product unification & 3 features (Scenes 7–8)
   - `16.5–19.17 s`: Hero brand logo & tagline lockup (Scene 9)

### Phase 2 — Author the Portable Manifest (`manifest.json`)
1. Copy [`engine/manifests/template_launch.json`](engine/manifests/template_launch.json) (or [`engine/manifests/obsidian_showcase.json`](engine/manifests/obsidian_showcase.json)) into your project directory.
2. Replace `meta.brand_name`, `meta.audio_path` (relative `./audio.wav` works out of the box), `palette`, all 9 scenes' copy/labels/colors, and `scene9_lockup` (`logo_type` or relative `logo_image_path`).
3. Keep studio background luminance in the soft cloud-fog range (`#E1–#F8`) — never flat `#FFFFFF` (`white_gt242_frames` must remain `0`).

### Phase 3 — Fast Preview Stills & Visual Inspection (Mandatory Gate)
Render all 13 canonical hero stills across the 9 scenes and inspect them visually before full video encoding:
```bash
python -I skills/saas-product-launch/engine/render.py \
  --manifest ./my_launch/manifest.json \
  --previews ./my_launch/previews \
  --previews-only
```
Verify visually:
1. Soft studio cloud-fog canvas fills 100% edge-to-edge with zero black borders or clipped white glare.
2. Sonar iris ring opens symmetrically around the radar center; barrel-lens map labels and headline read cleanly.
3. All 3 Scene 3 icons sit centered along the Bezier ribbon; all 6 Scene 4 web mockup cards are legible and balanced.
4. Scene 6 dark CRT headline has crisp scanlines and readable contrast.
5. Scene 7 3D smartphone bezel, Dynamic Island, app grid, and 5 orbiting icons have clean clearance (zero overlap artifacts).
6. Scene 8 three pastel pills clip their bottom-right icons cleanly (`overflow: hidden`) under the pull-back headline; Scene 9 lockup is horizontally centered with zero overlap.

### Phase 4 — Full 60 fps BT.709 GPU Render
```bash
python -I skills/saas-product-launch/engine/render.py \
  --manifest ./my_launch/manifest.json \
  --output ./my_launch/launch_60fps.mp4 \
  --subframes 12 --crf 16 --preset medium
```

### Phase 5 — Automated & Visual QA (Mandatory Gate)
```bash
# 1. Generate 2 fps contact sheet, three 10 fps transition strips, ffprobe, and 30 fps flow/jerk/luma JSON
python -I skills/saas-product-launch/engine/qa_tools.py \
  --video ./my_launch/launch_60fps.mp4 \
  --out-dir ./my_launch/qa

# 2. Run Gainmotion automated audio/video continuity check
python shared/tools/video_qa.py ./my_launch/launch_60fps.mp4
```

**Hard Acceptance Criteria:**
- `ffprobe`: requested even resolution (default `1920×1080`), constant `60/1 fps`, `yuv420p`, full `bt709` (`color_space`, `color_primaries`, `color_transfer`, `color_range=tv`), `aac` `44100 Hz` stereo `~192k`, `av_drift_ms <= 2.0 ms`.
- `video_qa.py`: `"failed": []` (`peak_db <= -0.5 dB`, `longest_silence_s <= 1.0`, `longest_still_s <= 2.0`, `longest_shot_s <= 12.0`).
- `qa_tools.py` 30 fps metrics: `mean_luma` in `198–228`, `dark_lt10_frames <= 6` (only Scene 6 dark cut), `white_gt242_frames == 0`, `pct_slow_flow_lt1_5` in `38%–68%`, `flow_p50` in `0.4–2.8`, `flow_p90` in `6.5–16.0`, `mean_jerk_30fps_full <= 4.20`.
- Visually inspect `qa_sheet_2fps.jpg` and all three `qa_strip_10fps_*.jpg` strips.
- **Audio Honesty:** Explicitly note in all reports that audio quality (`peak_db`, `mean_db`, `longest_silence_s`, `av_drift_ms`) is verified numerically because AI agents cannot physically listen to audio.

---

## Quick Verification Command

```bash
python -I -B skills/saas-product-launch/engine/test_engine.py
```
Must print `ALL SAAS-PRODUCT-LAUNCH ENGINE TESTS PASSED!` (validates cross-OS fonts, negative schema checks, both bundled manifests, 9-scene GPU sweep, CLI `--previews-only`, synthetic 1080p60 BT.709 render, `ffprobe`, full-bleed luma, and `shared/tools/video_qa.py`).
