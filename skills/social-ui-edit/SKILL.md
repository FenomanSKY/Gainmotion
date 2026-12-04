---
name: social-ui-edit
description: Create 60 fps 4:3 (1440x1080 default or custom even resolution, H.264 BT.709, AAC 192k) viral phone/social-UI and portrait edit presets powered by a GPU-accelerated OpenGL 3.3 compositor (moderngl) with 4x subframe shutter blur, 11 social/editorial templates (iOS SMS + photo bubble, 3D Glass Clock behind subject cutout + PiP + LIVE card, 2-stage cinema letterbox spinning CD-R 700MB + Sharpie + desktop 23x23px + iMessage, full-bleed portrait video, 4-strip collage + circular spotlight, IG 2-up carousel + cursive signature, WhatsApp Dark Status horizontal track + Channel, IG Stories swipe, frameless 3x3 iOS Photos Library with isolated 1-tile column reels & word-by-word description reveal, full-bleed color editorial, and high-contrast monochrome B&W climax + closing credit), 38 frame-sampled transition curves, GLSL page-peel & iris-spin shaders, GLSL warm stage-lighting neutralizer, and native JPG/PNG/MP4/WebM support. Use whenever the user asks for a social-UI portrait edit, a phone-interface fan/creator preset edit, a CD-R + WhatsApp + IG + Library montage preset, or to customize Gainmotion Skill #05.
metadata:
  skill_id: "05"
  author: FenomanSKY
  version: "1.0.0"
  repository: https://github.com/FenomanSKY/Gainmotion
  category: preset-edit
---

<!-- [Modified by Gemini - 2026-12-04] Gainmotion Skill #05 — Portable Multi-Agent Contract (OpenGL 3.3 Preset Edit Engine) -->
# Skill #05 — Social-UI & Portrait Preset Edit (`social-ui-edit`)

This skill produces high-energy **phone/social-UI & portrait preset edits** (`1440×1080` default 4:3 or any even resolution, constant `60 fps`, H.264 `yuv420p` BT.709, AAC `192k` `44.1 kHz` stereo) driven by a **hardware-accelerated OpenGL 3.3 GPU compositor (`moderngl`)** — 100% reproducible from a single JSON preset manifest plus photos/video clips, with **zero After Effects / Alight Motion project files** and **zero blank or static dead frames**.

---

## Mandatory Reading Order (Read Before Generating)

Read files relative to this skill folder (`skills/social-ui-edit/`):

1. **This file (`SKILL.md`)** — End-to-end 5-phase preset workflow, 11 scene templates, 3 choreography modes, media slot schema, and hard craft/QA gates.
2. **`references/MOTION_PHYSICS_CHEATSHEET.md`** — Self-contained reference for the 38 frame-sampled transition curves, 2-stage cinema letterbox aperture, GL scissor 1-tile column reels, `warmGrade` shader, 4× shutter resolve, and anti-jitter/anti-blank rules (works standalone for `npx skills` installs).
3. **`DEPENDENCIES_AND_STACK.md`** — OpenGL 3.3 GPU requirements, Python packages, cross-OS 9-role font discovery matrix, and optional subject cutout matte workflow.
4. **`FRAME_BY_FRAME_ANALYSIS.md`** — Forensic 907-frame 30 fps dissection of the viral social-UI reference grammar, `S01–S18` shot table, and all `T01–T38` timing/velocity curves.
5. *(When installed as full Gainmotion repo or Claude Code plugin)* **`../../shared/reference-skills/kinetic-mograph-master/SKILL.md`** — Motion-design principles and honest visual QA standards.

---

## Architecture Overview (`engine/`)

| Module | Responsibility |
| :--- | :--- |
| `engine/render.py` | CLI entrypoint, JSON manifest validation (`.wav` + `ffprobe` fallback for `.mp3`/`.m4a`/`.mp4`), `Film` scheduler, 2-stage `cinema_bars` overlay, 4× subframe shutter sampler, and atomic H.264 BT.709 + AAC 192k FFmpeg encoder (`*.rendering.mp4` temp file). |
| `engine/graphics.py` | OpenGL 3.3 `Canvas`, GLSL 330 `VERTEX` (roll + yaw perspective pivot), `FRAG` (anti-aliased rounded SDF, vertical feathering, wipe, `warmGrade` blue-spill neutralizer + amber lift, radial blur, monochrome, contrast, invert, vignette), `RESOLVE` (4× shutter blend), procedural 3D bevel glass lettering, and cross-OS 9-role font discovery. |
| `engine/media.py` | `Clip` frame-addressed OpenCV decoder (`.mp4`, `.webm`) with LRU frame cache, `start_sec`, `speed`, `loop`, `pingpong`, and sub-frame linear blending. |
| `engine/art.py` | 19 crisp vector-style UI icons, anti-aliased iMessage/SMS bubbles with directional tails, procedural `1100×1100` brushed aluminum 700 MB CD-R with diffraction rainbow & Sharpie marker text, defocused stage backdrops, glow/bokeh/shade plates, and focal-point clamping. |
| `engine/transitions.py` | GLSL 330 fullscreen transition shaders: diagonal cylindrical `page-peel` (`effect == 1`) and rotational `iris-spin` (`effect == 2 / 3`). |
| `engine/scenes.py` | Base `Scene` class implementing 10 self-contained social/editorial templates (`sms`, `clock`, `disc`, `collage`, `feed`, `status`, `story`, `library`, `editorial`, `outro`). |
| `engine/manual.py` | `ManualScene` subclass adding full-bleed `portrait` clips, explicit local keyframe choreography, and `status_zoom` continuity from WhatsApp Status into IG Stories. |
| `engine/reference_scene.py` | `ReferenceScene` (`design: "ref4-film"`) adding frame-sampled 38-curve evaluation (`motion_events`), 2-stage cinema letterbox margin pinning, frameless 3×3 `Library` with GL-scissored isolated 1-tile column reels (`reel_starts30`), progressive word-by-word description reveal, and full-bleed editorial climax/outro. |
| `engine/qa_tools.py` | Visual QA CLI generating 2 fps contact sheet, 10 fps transition micro-strips, `ffprobe` metadata, and 10/30 fps FULL + CENTER smoothness metrics. |
| `engine/test_engine.py` | 4-suite self-contained regression test (`test_fonts`, `exercise`, `test_video_slots`, `test_ref4_film_v4` — 0 external assets required). |

---

## 11 Preset Scene Templates

| Template (`type`) | Visual Grammar & Signature Micro-Details |
| :--- | :--- |
| **`sms`** | iOS Messages canvas (`#EFECEE`), `< 5` back pill, avatar + `handle ›`, green `#26C35E` pop-in word bubbles, photo attachment pan with cool sky flare, bottom SMS composer (`+` / `Text messages · SMS` / mic). |
| **`clock`** | Twilight bokeh stage (`amber_haze` + `indigo_haze` + `clock_bokeh`), oversized 3D beveled translucent glass numerals (`23 / 02→05`) layered **behind** the optional subject cutout PNG, tilted framed PiP card swapping on exact beats, and translucent `LIVE` + song + comment overlay. |
| **`disc`** | Warm studio desk (`#DFD6CA`) with optional **2-stage cinema letterbox bars** (`0 → 50 px → 116 px → 0 px`), rotating metallic 700 MB CD-R (`−118.97°/s`) with Sharpie title & hub portrait, pinned `Lyrics` right panel and `photo.jpg / 23×23px / artist-` left panel, blue sent / white reply iMessage bubbles, and circular live video reveal inside the disc. |
| **`portrait`** | Full-bleed live video or hero portrait punch-in (`disc_zoom`) bridging the CD-R reveal into the 4-strip collage. |
| **`collage`** | 4 vertical photo strips sliding symmetrically behind a shrinking circular live video spotlight, floating dark lyric pill above, and 3 circular camera/chat/music action buttons below. |
| **`feed`** | Clean light Instagram Feed card (`#F2F1EF`) landing from an edge-on 3D yaw flip (`land_yaw: -68°`), splitting seamlessly into a 2-up photo carousel (`T11/T28`), script signature reveal (`wipe`), red heart + metrics, bookmark, and blue indicator dot. |
| **`status`** | WhatsApp Dark (`#11191D`) `Updates` + `Status` horizontal card rail scrolling smoothly left with blue/green avatar rings, `Create Status` card, `Channel` live lyric preview, `Explore` pill, `11.50` timestamp, unread badge, and bottom navigation bar. |
| **`story`** | Seamless zoom expansion (`status_zoom`) from the final Status card directly into full-screen IG Stories with segmented progress bars, music header, horizontal slide to Story #2 (`T15/T32`), and dark bottom lyric capsule. |
| **`library`** | Blurred backdrop darkening into a frameless 3×3 iOS Photos `Library` (`15 November 2026`, `Select` pill). With `reel_starts30`, triggers **isolated 1-tile vertical column reels** (`ease_out_expo`, GL screen-space scissor so adjacent columns stay `0 px` locked) while revealing the bottom editorial description word by word. |
| **`editorial`** | 100% full-bleed color (`S09`) or high-contrast monochrome B&W (`S17+18`) live video with drifting lens glow, bottom-left scrim, publisher badge (`identity.badge`), serif/italic title, session subtitle, and right-aligned wiping closing credit (`identity.outro_credit`). Zero checkerboard or exposed side margins! |
| **`outro`** | Standalone dark credit plate (base mode) or continuous live monochrome extension (`ref4-film` mode — eliminates dead black endings). |

---

## 5-Phase Production Workflow (Mandatory)

### Phase 0 — Song-First Interactive Intake *(When Invoked Directly Without Full Details)*
If the user invokes `/social-ui-edit` (or `$social-ui-edit`) directly without already supplying their song and asset choices (and did not come through `/gainmotion`), run **two quick sequential steps** in the user's language (using `AskUserQuestion` / `ask_question` or a numbered menu; skip anything already answered):

1. **Song Source First (Before Choosing Media Assets or Preset Timing!):**
   - **Use my own song** *(Recommended)* — User provides a local audio file path, YouTube/TikTok link, or song title + optional timestamp segment.
   - **Let AI choose a fitting song** — AI proposes 2–3 upbeat/rhythmic tracks suited to the social-UI preset cadence and waits for user approval before fetching audio.
   - Analyze the song's beats, lyric phrases, and mood first so every in-app text element (SMS bubbles, CD-R Sharpie title, iMessage thread, WhatsApp Channel lyric, IG Story caption, Library blurb, and editorial credits) adapts directly to the requested song.

2. **Media Assets & Preset Options Second:**
   - **Visual Media Source & Mix:**
     - **My own Photos + Short Video Clips (`.jpg/.png` + `.mp4/.webm`)** *(Recommended — live expressions in CD-R, collage, and editorial slots with GPU `warm_grade`)*
     - **My own Photos Only (`.jpg/.png/.webp`)** *(Zero blank frames; smooth full-bleed motion on every slot)*
     - **AI-sourced open-licensed (CC-BY) solo portrait/clip media** *(for demo/testing when user does not supply footage)*
   - **3D Glass Clock Depth Cutout:**
     - **Yes — Layer 3D Glass Clock behind subject** *(use supplied cutout PNG or generate locally via ORMBG)*
     - **No cutout — Clean foreground glass overlay** *(fastest setup)*
   - **Preset Structure & Output Canvas:**
     - **Full 2-Cycle Cinema Preset (`ref4-film`, ~30 s)** *(Recommended)* / **Single-Cycle Short (~15 s)** / **Custom Template Sequence (`manual` / base)**.
     - **4:3 (`1440×1080`, 60 fps)** *(Recommended)* / **1:1 (`1080×1080`)** / **9:16 (`1080×1920`)**.
   - **Subject Identity & Media Path:** Request the media folder path (when using own media) and subject identity (`name`, `@handle`, optional `badge`/`outro_credit`). *(Skip Phase 0 completely if the user already gave all required inputs in their prompt.)*

### Phase 1 — Gather Consistent Subject Media & Optional Cutout
1. Collect **8–12 cohesive solo portraits** (`.jpg`/`.png`/`.webp`) and optionally **2–5 short motion clips** (`.mp4`/`.webm`) of the **same subject** with consistent lighting/identity.
   - If the user provides **no video footage**, fill every slot with high-resolution portraits (the engine adds continuous subtle zoom/parallax so **no scene is ever blank or frozen**).
   - For stage or cool-lit clips, set `"warm_grade": 0.75` or `1.0` on that media entry so the GPU shader neutralizes violet/blue skin spill to match warm editorial photos.
2. *(Optional, recommended for `clock` depth illusion)* Generate a clean RGBA subject cutout PNG (`p04_cutout.png`) for the `clock` hero portrait so the 3D glass numerals pass cleanly **behind** the subject's head/shoulders.
   - When using ORMBG ONNX (`ormbg_quantized.onnx`), normalize input as **`rgb / 255.0`** (do **not** subtract `0.5`, which punches holes in patterned clothing).
   - If no cutout is supplied, `clock` automatically falls back to clean foreground glass compositing without crashing.

### Phase 2 — Audio, Word Timestamps & RMS Envelope
1. Prepare a clean `.wav` (or `.mp3`/`.m4a`/`.mp4`) excerpt (`15–45 s`, stereo `44.1 kHz`).
2. Extract word-level timestamps and 60 fps RMS loudness envelope:
   ```bash
   python shared/tools/extract_audio_features.py \
     --audio ./my_edit/audio.wav \
     --out-rms ./my_edit/rms_60fps.json \
     --out-words ./my_edit/lyrics.json
   ```
3. Verify every word timestamp satisfies `0 <= start < end` and align `line` IDs (`L01..L17`) with scene boundaries.

### Phase 3 — Author the Preset Manifest (`my_edit.json`)
1. Copy [`engine/songs/template_edit.json`](engine/songs/template_edit.json) — it already contains the full **38 frame-sampled transition curves (`T01–T38`)**, **2-stage `cinema_bars`**, and **`reel_starts30`** structure for `design: "ref4-film"`.
2. Customize:
   - `title`, `artist`, `duration`, `width` (`1440`), `height` (`1080`), `fps` (`60`), `audio`, `lyrics`, `rms`, `media_dir`.
   - `identity`: `name`, `handle`, `avatar`, `signature`, `date`, `sms_stamp`, `badge`, `bio`, `meaning`, `session_label`, `outro_credit`.
   - `media`: map `p01..p12` and `v01..v05` with accurate face `focus: [fx, fy]` (e.g. `[0.50, 0.34]`) so every vertical strip, square tile, and circular mask frames the subject's face cleanly.
   - *(Optional)* For custom non-reference timings or shorter clips, set `"choreography": "manual"` (without `"design": "ref4-film"`) or omit both to use the self-timed 10-template `Scene` engine.

### Phase 4 — Fast Preview & Visual Micro-Detail Inspection (Mandatory Gate)
Before rendering all 1,800+ frames at 60 fps, render key diagnostic frames and inspect them visually:
```bash
python skills/social-ui-edit/engine/render.py ./my_edit/manifest.json \
  --preview --only-frames 0.0 1.18 2.80 6.45 9.15 10.50 13.85 14.85 28.90 \
  --frames-dir ./my_edit/previews
```
Verify **all 4 permanent craft & micro-detail gates** visually:
1. **Micro-detail fidelity:** Cinema letterbox bars frame the CD-R cleanly without clipping `Lyrics` or `artist-` margins; Library tiles sit centered and isolated column reels stay strictly inside the 3×3 viewport.
2. **Zero blank or checkerboard frames:** Frame `0.00 s` is immediately rich (never solid black), no scene displays exposed transparent checkerboard edges, and the final frame stays alive with full-bleed media + closing credit.
3. **Zero gratuitous camera jitter:** Steady UI views (`feed`, `status`, `library`, `editorial`) never tremble with synthetic high-frequency camera shake.
4. **Roller-coaster transition pacing:** Transitions use deliberate slow-anticipation → fast-peak → smooth-settle curves (never rushed linear pops).

### Phase 5 — Full 60 fps BT.709 Render & Objective QA
```bash
# 1. Full 1440x1080 60 fps BT.709 render (H.264 CRF 16 + AAC 192k 44.1 kHz)
python skills/social-ui-edit/engine/render.py ./my_edit/manifest.json \
  --output ./my_edit/final_60fps.mp4

# 2. Generate 2 fps contact sheet, 10 fps micro-strips, ffprobe, and motion metrics
python skills/social-ui-edit/engine/qa_tools.py ./my_edit/final_60fps.mp4 \
  --out-dir ./my_edit/qa

# 3. Run Gainmotion automated video/audio QA gate
python shared/tools/video_qa.py ./my_edit/final_60fps.mp4
```

**Hard Acceptance Criteria:**
- `ffprobe`: `1440×1080` (or requested even dims), constant `60/1 fps`, `yuv420p`, full `bt709` (`color_space`, `color_transfer`, `color_primaries`), `aac` `44100 Hz` stereo `~192k`, `|video_dur - audio_dur| <= 0.01 s`.
- `video_qa.py`: `"failed": []` (`longest_silence_s <= 1.0`, `longest_still_s <= 2.0`, `longest_shot_s <= 12.0`).
- Visual inspection of `qa_sheet_2fps.jpg` & 10 fps strips confirms crisp framing, 0 clipped handles/text, 0 black dead frames, and 0 exposed checkerboard borders.
- **Audio Honesty:** Always note explicitly in reports that audio quality and sync were verified via numeric metrics (`ffprobe`, `video_qa.py`) because AI agents cannot physically listen to audio.

---

## Quick Verification Command

```bash
python -I -B skills/social-ui-edit/engine/test_engine.py
```
Must print `ALL SOCIAL-UI-EDIT ENGINE TESTS PASSED!` (tests all 9 cross-OS font roles, 10 base templates + BT.709 H.264/AAC encode, JPG/H.264/VP9 live video slots, and `ref4-film` v4 2-stage cinema letterbox + isolated 1-tile Library column reels + full-bleed editorial).
