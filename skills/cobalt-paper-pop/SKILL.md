---
name: cobalt-paper-pop
description: Create 60 fps vertical 4:5-style (1088x1344 default or custom even resolution, H.264 BT.709, AAC 192k) Cobalt Paper-Pop & Y2K Polaroid preset edits powered by a GPU-accelerated OpenGL 3.3 compositor (moderngl) with 4x MSAA, 6x tent-weighted temporal shutter blur, and analytical SDF shaders across 5 seamless acts — (1) Circular Iris & 3D tilted Spotify lyrics card with tilt-shift DOF, (2) kinetic cobalt horizontal band with per-letter white-outline-to-charcoal pop flash, double-helix crossing sine ribbons, calligraphy script pill & slit collapse, (3) persistent 3D floating Polaroid gallery with full-bleed cover-cropped portraits, cobalt starbursts, flanking 4-point sparkles, echo-pulse labels & multi-card 3D zoom-out showcase, (4) thick S-curve cobalt spline ribbon wipe into 3-layer staggered flicker word + tilted outline backdrop + white calligraphy script, and (5) giant dual-line condensed pan + fast rewind with full-width cobalt blue-bar white text inversion. Use whenever the user asks for a Cobalt Paper-Pop preset edit, Y2K Polaroid gallery edit, Spotify iris lyrics + Polaroid montage, or to customize Gainmotion Skill #07.
metadata:
  skill_id: "07"
  author: FenomanSKY
  version: "1.0.0"
  repository: https://github.com/FenomanSKY/Gainmotion
  category: preset-edit
---

<!-- [Modified by Gemini - 2026-12-04] Gainmotion Skill #07 — Portable Multi-Agent Contract (OpenGL 3.3 Cobalt Paper-Pop & Polaroid Preset Edit Engine) -->
# Skill #07 — Cobalt Paper-Pop & Polaroid Preset Edit (`cobalt-paper-pop`)

This skill produces fluid, zero-pause **Cobalt Paper-Pop & Y2K Polaroid preset edits** (`1088×1344` default or any even resolution, constant `60/1 fps`, H.264 `yuv420p` full BT.709, AAC `192k` `44.1 kHz` stereo, `0.0 ms` A/V drift) powered by a **hardware-accelerated OpenGL 3.3 GPU compositor (`moderngl`)** with `4× MSAA`, `6×` tent-weighted temporal shutter accumulation (configurable to `12×` via `--subframes 12`), and analytical SDF shaders — 100% reproducible from a single JSON manifest plus portraits and audio, with **zero Alight Motion / XML / After Effects project files**, **zero creator watermarks**, and **zero blank or static frames**.

---

## Mandatory Reading Order (Read Before Generating)

Read files relative to this skill folder (`skills/cobalt-paper-pop/`):

1. **This file (`SKILL.md`)** — End-to-end 5-phase preset workflow, Phase 0 Song-First intake, 5-act preset grammar, JSON manifest schema, and hard visual/motion QA gates.
2. **`references/MOTION_PHYSICS_CHEATSHEET.md`** — Self-contained reference for PCHIP/Catmull-Rom smooth camera splines, Alight Motion cubic-bezier curves, screen-space `gl_FragCoord` iris/slit masking, exact `xs.min()/xs.max()` ink bounds, halo-free white-on-cobalt inversion, and anti-static QA thresholds (works standalone for `npx skills` installs).
3. **`DEPENDENCIES_AND_STACK.md`** — OpenGL 3.3 GPU requirements, Python dependencies, cross-OS 5-role font auto-discovery matrix, and FFmpeg BT.709 encoding flags.
4. **`FRAME_BY_FRAME_ANALYSIS.md`** — Forensic 30 fps dissection of the 5-act Cobalt Paper-Pop visual grammar, locked Cobalt Hue (`234°–240°`), exact typographic proportions (`437 / 243 / 366 / 439 px` + `26 px` gap), and zero-pause roller-coaster velocity metrics.
5. *(When installed as full Gainmotion repo or Claude Code plugin)* **`../../shared/reference-skills/kinetic-mograph-master/SKILL.md`** — Overlapping velocity physics and honest visual QA standards.

---

## Architecture Overview (`engine/`)

| Module | Responsibility |
| :--- | :--- |
| `engine/render.py` | CLI entrypoint (`--manifest`, `--output`, `--previews`, `--previews-only`, `--preview-times`, `--subframes`, `--shutter`, `--crf`, `--preset`), relative `audio_path` & Polaroid `media_path` resolution, tent-weighted shutter loop, and H.264 BT.709 + AAC 192k FFmpeg muxer. |
| `engine/gl_core.py` | OpenGL 3.3 Core `GLRenderer` with `4× MSAA` renderbuffer + float16 accumulation FBO + 7 GLSL 330 shaders (`PAPER_BG_FS`, `QUAD_3D_FS` with 13-tap Vogel-disk tilt-shift DoF + screen-space `gl_FragCoord` iris/slit + GPU blue-bar wipe color inversion, `RECT_3D_FS`, `STAR_3D_FS` analytical 4-point astroid & 5-point polygon SDF, `RIBBON_FS` rounded-cap polyline SDF, `ACCUM_FS`, `RESOLVE_FS`). |
| `engine/scenes.py` | 100% data-driven 5-act scene director (`spotify_iris_card`, `kinetic_ribbon_band`, `polaroid_3d_gallery`, `spline_ribbon_glitch_word`, `giant_dual_pan_invert`) with persistent 3D Polaroid world space and automatic smooth PCHIP camera pathing. |
| `engine/textures.py` | Supersampled CPU texture synthesis (`3200×2400` 3D Spotify lyrics card, SDF-uniform-outlined ultra-condensed ALL CAPS display sprites with exact `xs.min()/xs.max()` & `ink_x0` bounds, calligraphic brush-script overlays, and `1024×1200` Polaroid frames with upper-center portrait full-bleed cover crop, procedural cobalt graphic fallback, or `reference_slot` template mode). |
| `engine/motion.py` | Exact Newton-Raphson CSS/Alight Motion `cubic_bezier`, roller-coaster open/close curves, shape-preserving Fritsch-Carlson PCHIP splines with damped flow-preserving extrema, and column-major 4×4 perspective/transform math. |
| `engine/fonts.py` | Cross-OS font auto-discovery across Windows, macOS, and Linux for 5 typography roles (`sans_bold`, `sans_regular`, `display`, `script`, `script_thin`). |
| `engine/qa_tools.py` | Portable QA CLI computing `ffprobe` metadata, 30 fps Farneback optical flow (`216×267`), 30 fps jerk, 10 fps `CENTER` near-static %, cobalt hue stability, full-bleed right-edge luma check, `qa_sheet_2fps.jpg`, three 10 fps transition micro-strips, and `shared/tools/video_qa.py`. |
| `engine/test_engine.py` | Self-contained regression test (0 external media required) validating cross-OS fonts, bundled JSON manifests, full 5-act GPU CLI render, BT.709 broadcast contract, `video_qa.py`, and 30 fps motion/color/full-bleed gates. |

---

## 5-Act Preset Grammar (`acts[].type`)

| Act | `type` | Signature Visuals & Smooth Camera Choreography |
| :-: | :--- | :--- |
| **1** | `spotify_iris_card` | High-key studio paper vignette → centered circular iris expansion (`gl_FragCoord` immune to 3D tilt) → 3D pitched cobalt Spotify lyrics card (`v` chevron, title/artist, 5-point star icon, 4 lyric lines with active white line & 13-tap tilt-shift DOF) → fluid PCHIP pan & pull-back with continuous zero-pause drift → feathered circular iris collapse. |
| **2** | `kinetic_ribbon_band` | Thin diagonal cobalt slit snapping open (`+5.5° → 0°`) into a full-bleed horizontal cobalt band → per-letter white-outline-to-solid-charcoal pop flash + 38 parallax 5-point cobalt stars → crossing double-helix sine ribbons settling into a diagonal stripe → cobalt pill box with left-to-right calligraphy script reveal → clean horizontal slit collapse. |
| **3** | `polaroid_3d_gallery` | Persistent 3D floating Polaroid gallery (`3–8+` cards remaining simultaneously in 3D space) — each card mounts a full-bleed cover-cropped portrait (or procedural cobalt fallback / `?` slot) over a giant rotating cobalt starburst, flanked by 4-point concave sparkles + echo-pulse condensed labels, connected by fluid PCHIP camera arcs and dramatic multi-card **3D Zoom-Out Showcases** (`zoom_out_showcase_start_s/end_s`). |
| **4** | `spline_ribbon_glitch_word` | Anticipation-overlapped thick rounded-cap S-curve cobalt spline ribbon sweeping across the exiting Polaroid → 3-layer kinetic headline: giant `+12.5°` tilted cobalt-outline background word sliding continuously + staggered random-flicker solid charcoal word + sleek white calligraphy script overlay + floating 4-point stars → temporal-blurred horizontal whip-pan exit left. |
| **5** | `giant_dual_pan_invert` | Giant ultra-condensed 2-line ALL CAPS typography (`366 px` top, `365 px` bottom, exact `26 px` gap) whipping in and panning right → explosive rewind left while a `439 px` solid cobalt bar sweeps left-to-right behind the bottom line, **GPU-inverting the bottom text cleanly from charcoal to pure `#FFFFFF` white with zero halo** → smooth final reading sweep & clean whip-exit left with flanking 4-point outline & solid stars. |

---

## 5-Phase Production Workflow (Mandatory)

### Phase 0 — Song-First Interactive Intake *(When Invoked Directly Without Full Details)*
If the user invokes `/cobalt-paper-pop` (or `$cobalt-paper-pop`) directly without supplying their song and asset choices (and did not come through `/gainmotion`), run **two quick sequential steps** in the user's language (using `AskUserQuestion` / `ask_question` or a numbered menu; skip anything already provided):

1. **Song Source First (Before Choosing Photos or Palette!):**
   - **Use my own song** *(Recommended)* — User provides a local audio file path, YouTube/TikTok link, or song title + artist (plus optional highlight window such as `0:40–0:54` or `chorus`).
   - **Let AI choose a fitting song** — AI proposes 2–3 upbeat pop/speed-up tracks suited to the 5-act rhythm (`12–18 s` hook) and waits for user approval before downloading audio.
   - Analyze the song's chorus lyrics, vocal beats, and emotional mood first so every act's typography (`header_title`, 4 Spotify lines, Act 2 `word` + `script_overlay`, Act 3 Polaroid labels, Act 4 `word` + `bg_outline_word` + `script_overlay`, and Act 5 `top_line` + `bottom_line`) syncs authentically to the song.

2. **Polaroid Assets, Palette & Canvas Second:**
   - **Polaroid Media Assets (`polaroid_mode`):**
     - **My own Photos (`photo` mode, 4–6 portraits `.jpg/.png/.webp`)** *(Recommended — automatic upper-center face cover crop, zero stretching/letterbox)*
     - **Procedural Cobalt Editorial Graphics (`photo` mode with `media_path: null`)** *(Zero external images required — renders crisp geometric cobalt/white posters inside every Polaroid)*
     - **Clean Template Placeholder Slots (`reference_slot` mode)** *(Matte charcoal `?` cards matching classic Y2K XML template previews)*
   - **Color Palette:**
     - **Signature Studio Paper & Cobalt (`#FFFFFF` paper + `#4956E2` cobalt + `#353639` charcoal)** *(Recommended)*
     - **Song-Matched Custom Palette** *(Swap `cobalt_light/primary/deep` to match the song's mood, e.g., cherry crimson, emerald sage, or royal violet, while preserving high-key studio paper contrast)*
   - **Output Canvas & Shutter Quality:**
     - `1088×1344` (~4:5 Reels/TikTok portrait, `60 fps`) *(Recommended)*, `1080×1920` (9:16), or `1080×1080` (1:1).
     - `6×` tent-weighted shutter (`--subframes 6`, fast GPU ~45 s) *(Recommended)* or `12×` ultra-smooth whip-pan shutter (`--subframes 12`).

### Phase 1 — Audio Preparation & Lyric Segmentation
1. Trim a crisp `12–18 s` chorus/highlight segment (`44.1 kHz` stereo `.wav`, normalized to `-2.0 dB` peak with gentle `40 ms` fade-in and `250 ms` fade-out so `peak_db <= -0.5 dB` and `longest_silence_s < 1.0 s`).
2. Extract 60 fps RMS and verified word timestamps:
   ```bash
   python shared/tools/extract_audio_features.py \
     --audio ./my_preset/audio.wav \
     --out-rms ./my_preset/rms_60fps.json \
     --out-words ./my_preset/words.json
   ```
3. Map lyrics across all 5 acts cleanly:
   - **Act 1 (`~30%` of clip):** 4 full chorus lines on the 3D Spotify card (highlight line `0` in white).
   - **Act 2 (`~9%`):** 1 punchy ALL CAPS keyword + short lowercase calligraphy bridge (`script_overlay`).
   - **Act 3 (`~22%`):** 4–6 sequential keywords/phrases paired with 4–6 Polaroid portraits (`zoom_out_showcase` on beat transitions).
   - **Act 4 (`~10%`):** 1 climax keyword (`word`), longer phrase for the giant tilted outline backdrop (`bg_outline_word`), and lyrical accent (`script_overlay`), entering with `~167 ms` anticipation overlap over the final Polaroid.
   - **Act 5 (`~29%`):** Final 2-line punchline (`top_line` + `bottom_line`) with fast rewind and cobalt blue-bar white text inversion synced to the final vocal beat.

### Phase 2 — Author the Portable Manifest (`manifest.json`)
1. Copy [`engine/songs/template_preset.json`](engine/songs/template_preset.json) into your project directory.
2. Replace `title`, `artist`, `audio_path` (relative `./audio.wav` works out of the box), `duration_s`, `palette`, all 5 act timestamps/lyrics, and `cards[].media_path` (relative `./photos/p01.jpg` ... or `null` for procedural cobalt fallback).
3. Never include third-party creator watermarks or black side margins; every pixel must remain 100% full-bleed.

### Phase 3 — Fast Preview Stills & Visual Inspection (Mandatory Gate)
Before rendering the full 60 fps video, render diagnostic preview stills and inspect them visually:
```bash
python -I skills/cobalt-paper-pop/engine/render.py \
  --manifest ./my_preset/manifest.json \
  --previews ./my_preset/previews \
  --previews-only
```
Verify visually:
1. Circular iris opens centered on studio paper (zero oval distortion) and all 4 Spotify lines read crisply.
2. Act 2 word fits edge-to-edge without edge clipping and the calligraphy script pill is sharp and unclipped.
3. Every Polaroid photo fills its inner frame 100% full-bleed with faces framed cleanly in the upper-center (zero stretching, zero black borders).
4. Act 4 S-curve ribbon, tilted outline, charcoal word, and white script layer cleanly.
5. Act 5 top/bottom lines align left cleanly and the blue-bar white inversion has crisp edges with zero fuzzy halo.

### Phase 4 — Full 60 fps BT.709 GPU Render
```bash
python -I skills/cobalt-paper-pop/engine/render.py \
  --manifest ./my_preset/manifest.json \
  --output ./my_preset/final_60fps.mp4 \
  --subframes 6 --shutter 210 --crf 16 --preset medium
```
*(Pass `--subframes 12` if you want extra-creamy optical motion blur on extreme rewind whip-pans.)*

### Phase 5 — Automated & Visual QA (Mandatory Gate)
```bash
# 1. Generate 2 fps contact sheet, three 10 fps transition micro-strips, ffprobe, and 30 fps optical flow metrics
python -I skills/cobalt-paper-pop/engine/qa_tools.py \
  --video ./my_preset/final_60fps.mp4 \
  --out-dir ./my_preset/qa

# 2. Run Gainmotion automated audio/video continuity check
python shared/tools/video_qa.py ./my_preset/final_60fps.mp4
```

**Hard Acceptance Criteria:**
- `ffprobe`: requested even resolution (default `1088×1344`), constant `60/1 fps`, `yuv420p`, full `bt709` (`color_space`, `color_primaries`, `color_transfer`), `aac` `44100 Hz` stereo `~192k`, `av_drift_ms <= 2.0 ms`.
- `video_qa.py`: `"failed": []` (`peak_db <= -0.5 dB`, `longest_silence_s <= 1.0`, `longest_still_s <= 2.0`, `longest_shot_s <= 12.0`).
- `qa_tools.py` 30 fps metrics: `dark_lt10_frames == 0`, `white_gt242_frames == 0`, `right_edge_min_luma > 45.0` (0% black strip), `pct_slow_flow_lt1_5 <= 8.0%`, `full_mean_jerk_30fps <= 3.80`, `near_static_10fps_center_lt0_15_pct <= 1.0%`.
- Visually inspect `qa_sheet_2fps.jpg` and all three `qa_strip_10fps_*.jpg` strips.
- **Audio Honesty:** Explicitly note in all reports that audio quality (`peak_db`, `mean_db`, `longest_silence_s`, `av_drift_ms`) is verified numerically because AI agents cannot physically listen to audio.

---

## Quick Verification Command

```bash
python -I -B skills/cobalt-paper-pop/engine/test_engine.py
```
Must print `ALL COBALT-PAPER-POP ENGINE TESTS PASSED!` (validates all 5 cross-OS font roles, bundled JSON manifests, full 5-act GPU CLI render with synthetic portrait + procedural fallback, `ffprobe` BT.709 60/1 CFR AAC contract, `shared/tools/video_qa.py`, and 30 fps optical flow/color/full-bleed gates).
