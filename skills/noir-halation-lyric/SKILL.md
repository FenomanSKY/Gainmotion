---
name: noir-halation-lyric
description: Create 60 fps hybrid 2D-on-footage and sculptural 3D-in-void 35mm darkroom noir halation lyric films (1440x1080 default 4:3 or custom even aspect ratio, H.264 BT.709, AAC 192k) rendered on GPU via OpenGL 3.3 (moderngl) with 4x MSAA, 4x-12x adaptive Float16 optical shutter, 24-slice brushed gunmetal-silver 3D extruded typography + monumental dark brushed-titanium 3D monoliths and hollow portal fly-throughs in empty obsidian voids, strictly flat orthographic 2D negative-space prints (zero 3D bevel/tilt) on sparing real cinema footage (.mp4/.webm) and real photography (.jpg/.png) graded into 35mm panchromatic monochrome, luminous glow-in-the-dark cyan-mint and champagne-rose dual-tier halation, true 1.0-RGB negative inversions, inline calligraphic swash + serif/sans typography, cross-segment 35mm film burns, and 17 choreographic segment types plus 15 built-in offline fallback plates. Use whenever the user asks for a 35mm darkroom halation lyric video, a hybrid 2D-on-footage / 3D-in-void monochrome cinema lyric film, a glow-in-the-dark calligraphic swash 3D lyric edit, or to customize Gainmotion Skill #11.
metadata:
  skill_id: "11"
  author: FenomanSKY
  version: "2.0.0"
  repository: https://github.com/FenomanSKY/Gainmotion
  category: motion-text
---

<!-- [Modified by Gemini - 2026-12-06] Gainmotion Skill #11 v2.0.0 — Portable Multi-Agent Contract (OpenGL 3.3 Hybrid 2D-on-Footage / Sculptural 3D-in-Void 35mm Darkroom Noir Halation Lyric Engine) -->
# Skill #11 — 35mm Darkroom Noir Halation Hybrid 2D/3D Lyric (`noir-halation-lyric` v2)

This skill produces **hybrid 2D-on-footage / sculptural 3D-in-void 35mm darkroom noir halation lyric films** (`1440×1080` default `4:3` academy cinema frame or any even resolution such as `1920×1080` or `1080×1920`, constant `60/1 fps`, H.264 `yuv420p` full BT.709, AAC `192k` `44.1 kHz` stereo, `0.0 ms` drift) powered by an **OpenGL 3.3 (`moderngl`) GPU Darkroom Studio** combining:

- **Sculptural 3D-in-Void (`>= 65%` runtime, `sculpture_3d` + `camera_mode: "3d_onetake"`):** `4× MSAA`, **24-slice brushed gunmetal-silver 3D bevel extrusion**, dark brushed-titanium **monumental 3D monoliths & hollow `"O"` portal fly-throughs**, continuous Fritsch-Carlson `C¹` PCHIP camera choreography with `4×/8×/12×` adaptive Float16 shutter motion blur, 64 3D parallax bokeh dust particles, and **glow-in-the-dark cyan-mint (`#7CE6F5`, `voidGlow = 1.18×`)** or **champagne-rose (`warmth = +0.64`)** dual-tier halation over obsidian `#0D0E10` stock grain.
- **Strictly Flat 2D Negative-Space Print on Real Footage (`<= 35%` runtime, `editorial_2d_print` + `hybrid_2d_on_footage: true`):** Alternating sparingly with the dark 3D void (zero consecutive footage blocks), real moving cinema clips (`.mp4`/`.webm`) and real photographs (`.jpg`/`.png`) are developed via panchromatic 35mm darkroom grading (`plate == 99`) while lyrics automatically switch to a **strictly flat orthographic 2D path (`G == 0.0` mathematically — zero 3D bevel, zero tilt)** cleanly aligned in lower-left negative space so faces, blinking eyes, and silhouettes stay 100% open.

---

## Mandatory Reading Order (Read Before Generating)

Read files relative to this skill folder (`skills/noir-halation-lyric/`):

1. **This file (`SKILL.md`)** — Phase 0 Song-First intake, Hybrid 2D-on-Footage / Sculptural 3D-in-Void rules, 17 segment types, 5-phase execution workflow, and hard QA gates.
2. **`references/MOTION_PHYSICS_CHEATSHEET.md`** — Strict `G == 0.0` 2D-vs-3D separation law, dark brushed-titanium monolith framing, `voidGlow` halation & `1.0 - RGB` negative inversions, zero-pinch C¹ PCHIP camera curves, cross-segment 35mm film burns, and QA thresholds.
3. **`DEPENDENCIES_AND_STACK.md`** — OpenGL 3.3 `4× MSAA` + `12×` Float16 shutter GPU pipeline, Python dependencies, 5-role cross-OS typography matrix (including high-res `480 px` `monumental` face), and real-media vs. offline fallback architecture.
4. **`FRAME_BY_FRAME_ANALYSIS.md`** — Complete aesthetic dissection, HEX palette tokens, 35.0 s hybrid rhythm map (`71.48%` 3D void / `28.52%` 2D real footage), and verified benchmark telemetry.
5. *(When installed as full Gainmotion repo or Claude Code plugin)* **`../../shared/reference-skills/kinetic-mograph-master/SKILL.md`** — Contrast pacing and honest visual QA standards.

---

## 1. Visual & Architectural Standards (Hard Rules)

- **Default Output Format:** `1440×1080` (`4:3` academy cinema default; supports any even `[width, height]` in manifest), constant `60/1 fps` (`-fps_mode cfr`), H.264 `yuv420p`, full **BT.709** (`bt709/bt709/bt709`, `tv` range), AAC `192k` `44.1 kHz` stereo with iterative post-encode peak calibration (`-3.5` to `-1.5 dB`, target `-2.5 dB`, `drift_ms <= 15.0 ms`; target `0.0 ms`).
- **Hybrid 2D-on-Footage / 3D-in-Void Contract (`hybrid_2d_on_footage: true`):**
  - **Void Moments (`>= 65%` of total frames, `camera_mode: "3d_onetake"`):** Full 3D extruded typography (`24` slices, `extrude_depth: 0.108`), monumental 3D letters/portals (`monoliths[]` with dark brushed-titanium `face_gain: 0.16..0.22` and gleaming cyan-silver bevel rims), glowing cyan-mint (`voidGlow = 1.18×`) or champagne-rose halation, 64 3D dust particles, continuous C¹ PCHIP camera motion, and **zero overlapping words**.
  - **Footage Moments (`<= 35%` of total frames, alternating cleanly with zero consecutive footage blocks):** Strictly flat orthographic 2D ink (`G == 0.0`, `hasBevel == 0` in `optics.frag`), left-aligned in clean negative space (`x_rel: 0.065–0.09`, `y_rel: 0.65–0.88`, `max_w_frac: 0.30–0.48`) leaving the primary visual subject 100% unobstructed.
  - **Clean Calligraphic Swash Discipline:** Place inline calligraphic swashes (`swash_indices[]`) selectively on focal capitals (e.g., `Pain`, `Permanent`, `kiLLing`, `BaLLroom`, `Doors`, `LoneLy`, `DeCeMBer`), avoiding wispy lowercase swashes on 2D footage lines so readability stays razor-sharp.
- **Real Footage & Real Photography First (`footage_path`, `plate == 99`):**
  - **Production Preference:** For production reels, bind **real moving cinema clips (`.mp4`/`.webm`) and real photographs (`.jpg`/`.png`)** via relative `"footage_path"` rather than procedural drawings or AI-generated images. `plate.frag` (`plate == 99`) grades real media into cohesive 35mm panchromatic monochrome with silver-cyan (`clip_tint_hex`) or neutral eye-slate (`eye_tint_hex` via `"use_eye_tint": true`) toning, per-clip framing (`footage_crop: [cx, cy, zoom]`), timing (`footage_offset_s`, `footage_speed`), exposure (`footage_gain`), and seamless ping-pong looping.
  - **Zero-Asset Offline Fallback (`plate`):** When running unit tests, starter templates, or offline previews without external media, any footage slot can reference one of **15 built-in fallback plates** (`plates.py:NAMES`):
    `silhouette_foliage`, `ocean_waves`, `reaching_hands`, `backlit_couple`, `winter_streetlight`, `snow_pines`, `rain_window`, `bare_branches`, `macro_eye`, `macro_eye_winter`, `ballroom_chandelier`, `rose_doorway`, `empty_hallway_floor`, `contact_sheet_memories`, `frozen_lake_moon`.
- **Seventeen Choreographic Segment Types (`score.py:KINDS`):**
  - *Signature v2 Hybrid 2D/3D Segments (Recommended Default):*
    1. **`sculpture_3d`** — Empty-void architectural 3D showcase combining dark brushed-titanium `monoliths[]` (giant side monoliths `P`/`D`/`S`/`R` or hollow `"O"` counterform portal fly-throughs with custom `near_fade_min`/`near_fade_span`), tidy left/center/right 3D editorial `lines[]` (`z_offset`, `yaw_deg`, `depth`, `scramble_seed`), custom PCHIP `camera_keys[]`, beat `flashes[]`, 6-mode `inversions[]`, `warmth` mood shifts, and cross-segment `exit_burn`.
    2. **`editorial_2d_print`** — Strictly flat orthographic 2D negative-space print (`G == 0.0`) over a real video clip or real photograph (`footage_path` or `plate` fallback) with subtle rise entrance (`slide_y_px`), `max_w_frac` negative-space bounding, optional `letterbox_start`/`letterbox_end`, `iris_vignette`, `gate_weave`, `tail_dim`, cross-segment `exit_burn`, and optional reverse letter-by-letter evaporation (`evap_start_s`, `evap_dur_s`, `seed`) for poetic codas.
  - *Full v1 Backward-Compatible Editorial Segments (15 Types — All Supported in Both 2D & Hybrid 3D Modes):*
    3. `beat_flash` · 4. `stacked_waterfall` · 5. `split_glide` · 6. `hero_flashback` · 7. `whip_pan` · 8. `step_push` · 9. `eye_scramble` · 10. `dark_breath` · 11. `scattered_finale` · 12. `projector_roll` · 13. `darkroom_interlude` · 14. `duet_echo` · 15. `crescendo_strobe` · 16. `editorial_spread` · 17. `silver_coda`.
- **Cleanliness & Portability Rules:**
  - Never include personal absolute paths, credentials, or third-party creator watermarks anywhere in manifests, renders, or scripts.

---

## 2. Five-Phase Execution Workflow

Run all commands from the repository root or `skills/noir-halation-lyric/engine/`.

### Phase 0 — Song-First Interactive Intake *(When Invoked Directly Without Full Details)*
If the user invokes `/noir-halation-lyric` (or `$noir-halation-lyric`) directly without supplying their song and preferences (and did not come through `/gainmotion`), run **two quick sequential steps** in the user's language (skip any item already answered):
1. **Song Source First:** Ask whether to **use their own song** *(local audio file, YouTube/TikTok link, or song title + optional `20–45 s` highlight range — trim cleanly at a lyric/musical ending with a smooth tail fade)* or **let AI choose a fitting song** *(propose 2–3 tracks suited to moody 35mm darkroom hybrid 2D/3D storytelling and wait for approval)*. Extract audio timestamps and study the real lyrics, emotional shifts, and climaxes first.
2. **Real Media Assets, Halation Mood & Canvas Options Second:**
   - **Background Visual Source (Sparing `<= 35%` Real-Media Rhythm):**
     - **Real cinema footage & real photography (`footage_path`, Recommended)** — Supply 3–5 local `.mp4`/`.webm` B-roll clips and/or `.jpg`/`.png` photographs (e.g., silhouettes, macro blinking eye, dark corridor, moonlit landscape) alternating rhythmically with sculptural 3D darkroom voids (`>= 65%`), or let AI curate matching real media.
     - **Zero-Asset Built-In Fallback Plates (`plate`)** — Fast offline mode using the 15 built-in darkroom matte/procedural plates when no footage folder is supplied.
   - **Darkroom Halation Mood:** Luminous Cyan-Mint Void (`#7CE6F5`) + Champagne-Rose Climax Shift (`warmth: +0.64`) *(Recommended)*, Classic Cyan-Mint Only, or Icy Winter Slate (`warmth: -0.28`).
   - **Visual Architecture Mode:** Hybrid 2D-on-Footage / Sculptural 3D-in-Void (`camera_mode: "3d_onetake"`, `hybrid_2d_on_footage: true`) *(Recommended default)* vs Classic 2D Tripod Darkroom (`camera_mode: "2d_classic"`).
   - **Canvas Aspect Ratio:** `4:3` Cinema Academy (`1440×1080`, `60 fps` default) *(Recommended)*, `16:9` (`1920×1080`), `9:16` (`1080×1920`), or `1:1` (`1080×1080`).

### Phase 1 — Install Dependencies & Run Unit Tests
```bash
pip install -r skills/noir-halation-lyric/engine/requirements.txt
python -I -B skills/noir-halation-lyric/engine/test_engine.py
```
Expected: **`Ran 10 tests ... OK`** (verifies manifest validation, portability & cross-OS 5-role fonts, 24-slice 3D bevel + continuous PCHIP camera, `--previews-only` without audio, `bt709` encode + `video_qa.py` `failed: []` + `0.0 ms` drift, full-bleed real `.mp4` + `.jpg` playback, 3D frustum safety on final invert, all 6 extended v1 segments + plates, mathematical `G == 0.0` vs `G > 0.0` hybrid 2D-vs-3D proof, and `sculpture_3d` giant `"O"` portal + lower-left `editorial_2d_print` negative-space contract).

### Phase 2 — Extract Word Timestamps & Vocal Peaks
```bash
python shared/tools/extract_audio_features.py \
  --audio ./my_song_clip.wav \
  --fps 60 \
  --out-rms ./my_song_rms_60fps.json \
  --out-words ./my_song_words.json
```
Ensure `duration_s` lands cleanly on an integer frame boundary (`duration_s * fps` is an exact integer) and trim audio cleanly around the final lyric ring-out.

### Phase 3 — Author the Song Manifest
Start from `skills/noir-halation-lyric/engine/songs/template_noir_halation.json` (or study `songs/december_noir_halation.json`):
- Set `"camera_mode": "3d_onetake"`, `"hybrid_2d_on_footage": true`, `"extrude_depth": 0.108`, `"extrude_slices": 24`, relative `"audio_path": "./my_song_clip.wav"`, and exact `"duration_s"`.
- Alternate **`sculpture_3d`** darkroom void acts (`>= 65%` total duration — mixing margin monoliths with `face_gain: 0.16` at `pos_offset: [±1.34..1.38, y, -0.38]`, hollow `"O"` portal fly-throughs with `scale: 2.88` & `dist: 3.18 -> 1.24`, and clean left/center 3D lyric columns) with sparing **`editorial_2d_print`** real-footage moments (`<= 35%` total duration, `0` consecutive footage blocks, lower-left `x_rel: 0.065–0.09`, `y_rel: 0.65–0.88`, `max_w_frac: 0.30–0.48`).
- Weld key Void ↔ Footage transitions with cross-segment `exit_burn` (`peak_s` placed directly on the segment seam) and keep `swash_indices[]` clean on focal capitals.

### Phase 4 — Mandatory Preview Stills Inspection (Before Full Render)
Never encode 2,000+ frames before inspecting representative keyframes:
```bash
python -I -B skills/noir-halation-lyric/engine/render.py \
  --manifest ./my_song_noir.json \
  --out ./my_song_noir_60fps.mp4 \
  --previews-only \
  --qa-dir ./tmp_previews_noir
```
Visually inspect the PNG frames in `./tmp_previews_noir/` to confirm:
- Zero overlapping words in 3D voids and unobstructed framing inside hollow `"O"` portals from frame 1.
- Strictly flat 2D text (`0` bevel/tilt) tucked cleanly in negative space on every real-footage frame, keeping faces/eyes/silhouettes 100% open.
- Crisp dark brushed-titanium monolith rims with luminous glow-in-the-dark ivory lyrics on top.

### Phase 5 — Full 60 fps GPU Render & Hard Visual + Automated QA
```bash
# Full 60 fps BT.709 MP4 render (--encoder x264 recommended for crisp CRF 19 distribution)
python -I -B skills/noir-halation-lyric/engine/render.py \
  --manifest ./my_song_noir.json \
  --out ./my_song_noir_60fps.mp4 \
  --encoder x264 \
  --crf 19

# Full automated QA, 8-panel hero, 2 fps contact sheet & 3 x 10 fps transition strips
python -I -B skills/noir-halation-lyric/engine/qa_tools.py \
  --video ./my_song_noir_60fps.mp4 \
  --out-dir ./qa_out \
  --mode 3d_onetake
python shared/tools/video_qa.py ./my_song_noir_60fps.mp4
```

**Hard Acceptance Gates (All 10 Must Pass):**
1. Even resolution (`1440×1080` default) & constant `60/1` CFR (`r_frame_rate == avg_frame_rate == 60/1`).
2. `yuv420p` + full **BT.709** (`color_space == color_transfer == color_primaries == "bt709"`, `tv` range).
3. Audio: `aac`, `44,100 Hz`, `2 ch` stereo.
4. A/V sync drift `<= 15.0 ms` (target `0.0 ms`).
5. Audio peak inside `[-3.5, -1.5] dB` (both float32 stereo and `video_qa.py` mono-downmix; zero clipping).
6. Darkroom exposure balance: `mean_luma` in `[30.0, 68.0]`.
7. Protected black floor: `min_luma >= 10.5` & `dark_lt10_frames == 0`.
8. Continuous hybrid 3D flow (`--mode 3d_onetake`): `subject_pct_active_gt0_8 >= 55.0%` & `near_static_10fps_pct <= 1.0%` *(or `pct_slow_flow_lt1_5` in `[50.0%, 88.0%]` for `--mode 2d_classic`)*.
9. Smoothness & living grain continuity: `mean_jerk_30fps_full <= 2.40` & `near_static_10fps_pct <= 2.5%`.
10. `shared/tools/video_qa.py` returns `failed: []` + visual inspection of `preview_hero.jpg`, `qa_sheet_2fps.jpg`, and all 3 `qa_strip_10fps_*.jpg` confirms 0 word overlaps, crisp 3D monoliths/portals in void, and clean flat 2D negative-space prints on footage.
