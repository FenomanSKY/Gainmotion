---
name: noir-halation-lyric
description: Create 60 fps 35mm darkroom noir halation lyric videos (1440x1080 default 4:3 or custom even aspect ratio, H.264 BT.709, AAC 192k) rendered on GPU via OpenGL 3.3 (moderngl) with dual-tier separable cyan-mint optical halation, true 1.0-RGB darkroom negative inversions (flipping cyan to warm peach-salmon), inline calligraphic swash + editorial serif/sans typography, native real-cinema footage (.mp4/.webm) and real photography (.jpg/.png) panchromatic darkroom grading with smooth ping-pong looping, 35mm film burn transitions, 2D directional whip-pan and projector-roll motion blur, deterministic seeded letter scramble/evaporation, and 15 choreographic segment types plus 15 built-in fallback plates. Use whenever the user asks for a 35mm darkroom halation lyric video, a monochrome noir cinema lyric edit with real footage and calligraphic swashes, a negative-invert halation typography film, or to customize Gainmotion Skill #11.
metadata:
  skill_id: "11"
  author: FenomanSKY
  version: "1.0.0"
  repository: https://github.com/FenomanSKY/Gainmotion
  category: motion-text
---

<!-- [Modified by Gemini - 2026-12-05] Gainmotion Skill #11 — Portable Multi-Agent Contract (OpenGL 3.3 35mm Real-Cinema Darkroom Noir Halation Lyric Engine) -->
# Skill #11 — 35mm Darkroom Noir Halation & Real-Cinema Lyric (`noir-halation-lyric`)

This skill produces **35mm darkroom noir halation lyric films** (`1440×1080` default `4:3` cinema academy frame or any even resolution such as `1920×1080` or `1080×1920`, constant `60/1 fps`, H.264 `yuv420p` full BT.709, AAC `192k` `44.1 kHz` stereo, `0.0 ms` drift) powered by a fast **OpenGL 3.3 (`moderngl`) GPU Darkroom Studio** with **native real cinema footage (`.mp4`/`.webm`) & real photography (`.jpg`/`.png`) panchromatic grading**, **dual-tier separable cyan-mint halation bloom**, **true `1.0 - RGB` negative inversions** (naturally flipping cyan halation to warm peach-salmon), **inline calligraphic swash + editorial serif/sans typography**, **35mm film burns**, **2D directional whip-pan & projector-roll blur**, and **direct GPU BT.709 YUV420P packing**.

---

## Mandatory Reading Order (Read Before Generating)

Read files relative to this skill folder (`skills/noir-halation-lyric/`):

1. **This file (`SKILL.md`)** — Phase 0 Song-First intake, **Real Footage & Photography First** rule, 15 segment types, 5-phase execution workflow, and hard QA gates.
2. **`references/MOTION_PHYSICS_CHEATSHEET.md`** — Darkroom stillness-vs-snap contrast law, real-cinema panchromatic grading (`plate == 99`), `1.0 - RGB` complementary halation inversion, 2D blur, margin ceilings, and QA thresholds.
3. **`DEPENDENCIES_AND_STACK.md`** — OpenGL 3.3 GPU pipeline, Python dependencies, 4-role cross-OS typography matrix, and real-media vs. fallback plate architecture.
4. **`FRAME_BY_FRAME_ANALYSIS.md`** — Complete aesthetic dissection, measured palette HEX tokens, typography ratios, 35.0 s showcase pacing map, and benchmark telemetry.
5. *(When installed as full Gainmotion repo or Claude Code plugin)* **`../../shared/reference-skills/kinetic-mograph-master/SKILL.md`** — Contrast pacing and honest visual QA standards.

---

## 1. Visual & Architectural Standards (Hard Rules)

- **Default Output Format:** `1440×1080` (`4:3` academy cinema default; supports any even `[width, height]` in manifest), constant `60/1 fps` (`-fps_mode cfr`), H.264 `yuv420p`, full **BT.709** (`bt709/bt709/bt709`, `tv` range), AAC `192k` `44.1 kHz` stereo with iterative post-encode peak calibration (`-3.5` to `-1.5 dB`, target `-2.5 dB`, `drift_ms <= 15.0 ms`; target `0.0 ms`).
- **Real Footage & Real Photography First (`footage_path`, `plate == 99`):**
  - **Production Preference:** Whenever making a full video for a user, prefer **real moving cinema clips (`.mp4`/`.webm`) and real photographs (`.jpg`/`.png`)** attached via relative `"footage_path"` rather than synthetic procedural drawings or AI-generated plates. The GPU shader (`plate.frag`, `plate == 99`) automatically grades real footage into cohesive 35mm panchromatic monochrome with silver-cyan (`clip_tint_hex`) or neutral eye-slate (`eye_tint_hex` via `"use_eye_tint": true`) toning, per-clip framing (`footage_crop: [cx, cy, zoom]`), timing (`footage_offset_s`, `footage_speed`), exposure (`footage_gain`), and seamless ping-pong looping.
  - **Zero-Asset Offline Fallback (`plate`):** When testing, previewing offline, or when no local media is supplied, any slot can reference one of **15 built-in fallback plates** (`plates.py:NAMES`):
    `silhouette_foliage`, `ocean_waves`, `reaching_hands`, `backlit_couple`, `winter_streetlight`, `snow_pines`, `rain_window`, `bare_branches`, `macro_eye`, `macro_eye_winter`, `ballroom_chandelier`, `rose_doorway`, `empty_hallway_floor`, `contact_sheet_memories`, `frozen_lake_moon`.
- **Fifteen Choreographic Segment Types (`score.py:KINDS`):**
  - *Core 9 Darkroom Editorial Segments:*
    1. `beat_flash` — Crisp centered words with 2-frame white exposure flash (`flash_white_s`) + 2-frame full negative invert (`invert_s`).
    2. `stacked_waterfall` — Multi-line vertical typographic accumulation with continuous slow zoom (`zoom_start` → `zoom_end <= 1.38`), horizontal perspective stretch, and optional 35mm `exit_burn`.
    3. `split_glide` — Dramatic large serif words entering with optional negative invert, punctuated by left/right half-frame `split_invert` flips (`left_then_right` / `right_then_left`) and horizontal glide exits.
    4. `hero_flashback` — Monumental hero word (`hero_sans_swash`) framed by uppercase/justified editorial `satellites[]`, transitioning into rapid beat-synced real-cinema B-roll `clips[]` and white/invert `exit_climax`.
    5. `whip_pan` — High-velocity horizontal whip-pan words with directional optical motion blur (`blur_px`), optional wrap-tiling (`wrap_tile`), and optional background footage.
    6. `step_push` — Rapid escalatory uppercase `sans_bold` step-cuts building tension via zoom punches (`growth_end`) and horizontal snap-blur (`snap_blur_s`) into an `exit_burn`.
    7. `eye_scramble` — Close-up real blinking-eye footage (`use_eye_tint: true`, or fallback `macro_eye_winter`) paired with deterministic seeded letter scramble (`scramble_dur_s`), micro exposure `flickers[]`, and `fade_out_s`.
    8. `dark_breath` — Controlled 35mm darkroom silver-grain breathing pause (stays above `luma >= 11` — never dead digital black).
    9. `scattered_finale` — Multi-line seeded scramble climax with auto-fitted `climax_invert` zoom punch (`<= 94%` width margin protection).
  - *Extended 6 Cinematic Choreography Segments:*
    10. `projector_roll` — 35mm vertical film-gate slip roll (`blur_y`, `wrap_tile`, `gate_weave`) cascading downward/upward over moving cinema footage.
    11. `darkroom_interlude` — Atmospheric letterboxed 35mm filmstrip montage for instrumental passages with breathing exposure pulse and floating uppercase captions.
    12. `duet_echo` — Intimate confessional phrasing pairing sharp foreground lyrics (auto-fitted inside `84%` width), drifting split-prism ghost echoes, and optional lower second-voice replies (`sub_text`).
    13. `crescendo_strobe` — Full-band climax beats with 6-mode inversions (`1` whole, `2` left, `3` right, `4` top, `5` bottom, `6` radial iris), `x`/`y`/`xy` slam blur, and cutaway footage.
    14. `editorial_spread` — Grand monumental chorus spread combining counter-sliding architectural `ribbons[]`, centerpiece `hero_text`, editorial `satellites[]`, and live cinema `clips[]`.
    15. `silver_coda` — Poetic ring-out ending over a real still photograph (or `frozen_lake_moon` fallback) with animated anamorphic `letterbox`, `iris_vignette`, reverse letter-by-letter evaporation (`reverse_reveal`), and whispered `epilogue` — smoothly dimmed while preserving `min_luma >= 11`.
- **Cleanliness & Portability Rules:**
  - Never include personal absolute paths, credentials, or third-party creator watermarks anywhere in manifests, renders, or scripts.
  - Keep `stacked_waterfall` `zoom_end <= 1.38` and long-line `size_rel <= 0.114` so wide phrases never clip at left/right margins.

---

## 2. Five-Phase Execution Workflow

Run all commands from the repository root or `skills/noir-halation-lyric/engine/`.

### Phase 0 — Song-First Interactive Intake *(When Invoked Directly Without Full Details)*
If the user invokes `/noir-halation-lyric` (or `$noir-halation-lyric`) directly without supplying their song and preferences (and did not come through `/gainmotion`), run **two quick sequential steps** in the user's language (skip any item already answered):
1. **Song Source First:** Ask whether to **use their own song** *(local audio file, YouTube/TikTok link, or song title + optional `20–45 s` highlight range — trim cleanly at a lyric/musical ending with a smooth tail fade)* or **let AI choose a fitting song** *(propose 2–3 tracks suited to moody 35mm darkroom storytelling and wait for approval)*. Extract audio timestamps and study the real lyrics, emotional shifts, and climaxes first.
2. **Real Media Assets, Halation Tone & Canvas Options Second:**
   - **Background Visual Source:**
     - **Real cinema footage & real photography (`footage_path`, Recommended)** — User provides local `.mp4`/`.webm` B-roll clips and/or `.jpg`/`.png` photographs (e.g., moody close-up eye, rain window, silhouettes, corridor, night landscape), or lets AI curate open-licensed/local real clips matching each lyric cue.
     - **Zero-Asset Built-In Fallback Plates (`plate`)** — Fast offline mode using the 15 built-in darkroom matte/procedural plates when no footage folder is provided.
   - **Darkroom Halation Tone:** Classic Cold Cyan-Mint (`#7ADCF0` / `#7DE3CC`, flips to warm peach on negative invert) *(Recommended)*, Icy Winter Slate (`warmth: -0.3`), or Champagne Rose Amber (`warmth: +0.75`).
   - **Canvas Aspect Ratio:** `4:3` Cinema Academy (`1440×1080`, `60 fps` default) *(Recommended)*, `16:9` (`1920×1080`), `9:16` (`1080×1920`), or `1:1` (`1080×1080`).

### Phase 1 — Install Dependencies & Run Unit Tests
```bash
pip install -r skills/noir-halation-lyric/engine/requirements.txt
python -I -B skills/noir-halation-lyric/engine/test_engine.py
```
Expected: **`Ran 7 tests ... OK`** (verifies manifest schema validation, portability & cross-OS fonts, `--previews-only` without audio, `bt709` encode + `video_qa.py` `failed: []` + `0.0 ms` drift, real moving `.mp4` + still `.jpg` playback via `plate == 99`, final invert margin protection, and all 6 extended segment types + 5 extended plates).

### Phase 2 — Extract Word Timestamps & Vocal Peaks
```bash
python shared/tools/extract_audio_features.py \
  --audio ./my_song_clip.wav \
  --fps 60 \
  --out-rms ./my_song_rms_60fps.json \
  --out-words ./my_song_words.json
```
Ensure `duration_s` lands cleanly on an integer frame boundary (`duration_s * fps` is an exact integer) and trim the audio cleanly around the final lyric ring-out.

### Phase 3 — Author the Song Manifest
Start from `skills/noir-halation-lyric/engine/songs/template_noir_halation.json` (or study `songs/december_noir_halation.json`):
- Set relative `"audio_path": "./my_song_clip.wav"` and exact `"duration_s"`.
- Bind real clips/photos via relative `"footage_path": "./media/clip_01.mp4"` (plus `footage_offset_s`, `footage_crop: [cx, cy, zoom]`, `footage_gain`, and `"use_eye_tint": true` for macro eye shots), or use built-in `"plate"` names for zero-asset testing.
- Map `swash_indices[]` onto 1–2 focal characters per phrase (`serif_swash`, `hero_sans_swash`, `sans_swash`) and align `flash_white_s`, `invert_s`, `split_invert`, `exit_burn`, `whip_pan`, `projector_roll`, and `silver_coda` strictly to vocal onsets.

### Phase 4 — Mandatory Preview Stills Inspection (Before Full Render)
Never encode 2,000+ frames before inspecting representative keyframes:
```bash
python -I -B skills/noir-halation-lyric/engine/render.py \
  --manifest ./my_song_noir.json \
  --out ./my_song_noir_60fps.mp4 \
  --previews-only \
  --qa-dir ./tmp_previews_noir
```
Visually inspect the PNG frames in `./tmp_previews_noir/` to confirm crisp calligraphic swashes, clean left/right safety margins on every zoomed waterfall/invert line, balanced darkroom contrast behind text, and natural framing of real footage/photographs.

### Phase 5 — Full 60 fps GPU Render & Hard Visual + Automated QA
```bash
# Full 60 fps BT.709 MP4 render (--encoder auto uses AMD AMF if available or portable libx264; use --encoder x264 for highest compression efficiency)
python -I -B skills/noir-halation-lyric/engine/render.py \
  --manifest ./my_song_noir.json \
  --out ./my_song_noir_60fps.mp4 \
  --encoder x264 \
  --crf 19

# Full automated QA, 8-panel hero, 2 fps contact sheet & 3 x 10 fps transition strips
python -I -B skills/noir-halation-lyric/engine/qa_tools.py \
  --video ./my_song_noir_60fps.mp4 \
  --out-dir ./qa_out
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
8. Controlled tripod-steady darkroom pacing: `pct_slow_flow_lt1_5` in `[50.0%, 88.0%]`.
9. Smoothness & living grain continuity: `mean_jerk_30fps_full <= 2.60` & `near_static_10fps_pct <= 3.0%`.
10. `shared/tools/video_qa.py` returns `failed: []` + visual inspection of `preview_hero.jpg`, `qa_sheet_2fps.jpg`, and all 3 `qa_strip_10fps_*.jpg` confirms crisp typography and real-footage grading.
