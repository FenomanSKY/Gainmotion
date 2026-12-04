---
name: editorial-loop-lyric
description: Create 60 fps seamless 7-act theatrical editorial kinetic lyric loop videos (1440x1080 default 4:3 or custom even aspect ratio, H.264 BT.709, AAC 192k) rendered on GPU via OpenGL 3.3 (moderngl) with automatic lyric-driven theme & concept resolution across 6 100% code-drawn worlds (zero AI image generation), 4x-8x subframe shutter blur, Float16 HDR bloom, dark-to-light card flip inversion, 6 procedural architectural corridors, 3 portal facades + 6 animated emblems, screen-space -10-degree shutter close, stacked monument + organic GPU film burn, 3D Z-woven RMS-reactive calligraphy ribbons with snap zoom-out, 38 depth-of-field 3D vortex props, and mathematically closed Act 1-to-Act 7 seamless looping. Use whenever the user asks for a theatrical editorial loop lyric video, a 7-act dark-to-light card-flip and corridor/portal lyric edit, an auto-theme code-only concept-adaptive lyric engine, or to customize Gainmotion Skill #09.
metadata:
  skill_id: "09"
  author: FenomanSKY
  version: "1.0.0"
  repository: https://github.com/FenomanSKY/Gainmotion
  category: motion-text
---

<!-- [Modified by Gemini - 2026-12-05] Gainmotion Skill #09 — Portable Multi-Agent Contract (OpenGL 3.3 Auto-Theme 7-Act Theatrical Editorial Loop Engine) -->
# Skill #09 — Theatrical Editorial Kinetic Loop (`editorial-loop-lyric`)

This skill produces **seamless 7-act theatrical editorial kinetic lyric loops** (`1440×1080` default `4:3` or any even resolution such as `1920×1080` or `1080×1920`, constant `60/1 fps`, H.264 `yuv420p` full BT.709, AAC `192k` `44.1 kHz` stereo, `0.0 ms` drift) powered by a fast **OpenGL 3.3 (`moderngl`) Float16 HDR GPU engine** with **automatic lyric-driven theme & 6-world concept resolution** — 100% code-drawn from a single JSON manifest with **zero AI image generation**, **zero concept clashes across songs**, and **zero paid GUI editors**.

---

## Mandatory Reading Order (Read Before Generating)

Read files relative to this skill folder (`skills/editorial-loop-lyric/`):

1. **This file (`SKILL.md`)** — Phase 0 Song-First intake, 5-phase workflow, 7-act manifest contract, 6 auto-theme concept worlds, and hard QA gates.
2. **`references/MOTION_PHYSICS_CHEATSHEET.md`** — C² quintic easing, duration-adaptive `is_long` anti-stiffness choreography, RMS Gaussian breathing, zero-clip typography guards, OpenGL 3.3 shader rules, and QA thresholds.
3. **`DEPENDENCIES_AND_STACK.md`** — OpenGL 3.3 GPU stack, Python dependencies, and 7-role cross-OS font matrix.
4. **`FRAME_BY_FRAME_ANALYSIS.md`** — Complete 7-act grammar and 6-world HEX palette, corridor, portal, emblem, and 3D prop specifications.
5. *(When installed as full Gainmotion repo or Claude Code plugin)* **`../../shared/reference-skills/kinetic-mograph-master/SKILL.md`** — Additive Keyframe Overlapping & anti-static verification standards.

---

## 1. Visual & Architectural Standards (Hard Rules)

- **Default Output Format:** `1440×1080` `4:3` editorial frame (supports any even `[width, height]`), constant `60/1 fps` (`-fps_mode cfr`), H.264 `yuv420p`, full **BT.709** (`bt709/bt709/bt709`, `tv` range), AAC `192k` `44.1 kHz` stereo with `apad=whole_dur=...` (`av_drift_ms <= 15.0 ms`; target `0.0 ms`).
- **100% Code-Only Procedural Assets (Zero AI Images):**
  - Never generate raster background images or AI prop textures for this skill. All 6 corridors, 3 portal facades, 6 animated emblems, silk ribbons, and 38 depth-sorted 3D vortex props (`sharp` / `mid` / `bokeh`) are rendered purely in Python + OpenGL 3.3 + Pillow vector geometry.
- **Automatic Lyric-Driven Concept Resolution (`"theme_mode": "auto"`):**
  - Omit the `theme` dict (or set `"theme_mode": "auto"`) so `auto_theme.py` inspects `title`, optional English `mood_hint`, and all 7 acts' lyrics to select the exact matching world automatically:
    1. **`golden_romance_youth`** — `playground_arches` + `sunburst_pavilion` (`sunburst_heart`) + `love_letter_polaroid` (Wax-Sealed Love Letter + Framed Polaroid)
    2. **`haunted_noir_winter`** — `nested_halls` + `gothic_colonnade` (`cross_window`) + `ticket_stub`
    3. **`celestial_midnight_dream`** — `astrolabe_rings` + `lunar_observatory` (`crescent_star`) + `celestial_card`
    4. **`nostalgic_analog_memory`** — `cinema_aperture` + `sunburst_pavilion` (`vinyl_sun`) + `cassette_tape`
    5. **`heartbreak_crimson_rain`** — `rain_blinds` + `gothic_colonnade` (`broken_prism`) + `hourglass_prism`
    6. **`neon_cyber_pulse`** — `prism_tunnel` + `lunar_observatory` (`diamond_core`) + `neon_pass`
  - **Non-English Songs Rule:** Because `auto_theme.py`'s keyword lexicon is English, when rendering a non-English song (e.g., Indonesian, Japanese, Korean, Spanish), populate `"mood_hint"` with 4–6 descriptive English mood/imagery words translated from the song's real lyrics (e.g., `"romance kiss warm sunset eighteen"` or `"rain tears goodbye broken alone"`) so auto-theme resolves cleanly with zero concept clash!
  - Fine-tune any single palette/label property cleanly via `"theme_overrides": { ... }` without disabling automatic world resolution.
- **Seven-Act Seamless Loop Structure (Exact Act Order):**
  1. `orbital_opener` (`arc_phase_start: 0.0`) → whip-pan bridge
  2. `serif_card_flip` (dark editorial serif → `-106°` light card inversion → kinetic striped bars + rising monolith)
  3. `corridor_portal` (concept corridor → crane handoff into portal + emblem → `-10°` slanted GPU shutter close + living breath bridge)
  4. `stacked_monument` (up to 6 auto-fitted condensed lines + `3.2×` parallax ghosts + twin ribbon slashes → warm organic GPU film burn + handwritten reveal word)
  5. `ribbon_calligraphy` (write-on upper/lower script + 3 RMS-reactive 3D Z-woven ribbons → hero script + `55 ms` snap zoom-out + corner whisper)
  6. `vortex_3d_props` (true 3D OpenGL perspective vortex of 38 concept-matched props + `zoom_pulses[]` orbital surges + bottom italic subtitles)
  7. `loop_outro` (`arc_phase_end: 0.0` returning seamlessly to Act 1's exact starting arc)
- **Zero-Clip & Anti-Stiffness Guarantee:**
  - Never hardcode oversized fonts or bypass `_safe_fit_scale()`.
  - Never add raw high-frequency camera shake; rely on `smootherstep` C² curves, Gaussian-smoothed RMS (`sigma = 7`), and automatic `is_long` camera/ribbon arcs.
  - Never inject third-party creator watermarks or personal local file paths into manifests or code.

---

## 2. Five-Phase Execution Workflow

Run all commands from the repository root or `skills/editorial-loop-lyric/engine/`.

### Phase 0 — Song-First Interactive Intake *(When Invoked Directly Without Full Details)*
If the user invokes `/editorial-loop-lyric` (or `$editorial-loop-lyric`) directly without supplying their song and preferences (and did not come through `/gainmotion`), run **two quick sequential steps** in the user's language (skip any item already answered):
1. **Song Source First:** Ask whether to **use their own song** *(local audio file, YouTube/TikTok link, or song title + optional `30–50 s` highlight range)* or **let AI choose a fitting song** *(propose 2–3 tracks with distinct emotional arcs and wait for approval)*. Trim cleanly at vocal/musical boundaries and study the actual lyrics, emotional peak, and imagery first.
2. **Auto-Theme Concept & Canvas Options Second:**
   - **Concept World Selection (`theme_mode`):**
     - **Auto-detect from lyrics (`"theme_mode": "auto"`)** *(Recommended — automatically chooses the best matching world among all 6 code-only worlds from lyrics + optional `mood_hint`)*
     - **Pin a specific code-only world** (`golden_romance_youth`, `haunted_noir_winter`, `celestial_midnight_dream`, `nostalgic_analog_memory`, `heartbreak_crimson_rain`, or `neon_cyber_pulse`) with optional `theme_overrides`
   - **Canvas Aspect Ratio & Motion Feel:**
     - `4:3` (`1440×1080`, `60 fps` native shutter blur) *(Recommended theatrical editorial frame)*, `16:9` (`1920×1080`), `1:1` (`1080×1080`), or `9:16` (`1080×1920`)
     - Optional stylized frame cadence (`posterize_fps: null` for silky 60 fps *(Recommended)* vs `15` for stop-motion film feel)

### Phase 1 — Install Dependencies & Run Unit Tests
```bash
pip install -r skills/editorial-loop-lyric/engine/requirements.txt
python -I -B skills/editorial-loop-lyric/engine/test_engine.py
```
Expected: `ALL EDITORIAL-LOOP-LYRIC ENGINE TESTS PASSED!` (verifies auto-theme detection across all 6 worlds, 24 code-only procedural props, OpenGL 3.3 GPU smoke across all 6 worlds, full synthetic `1440×1080 @ 60/1` BT.709 MP4 + `shared/tools/video_qa.py` + `--previews-only` + `posterize_fps=15`, and portability hygiene).

### Phase 2 — Extract 60 fps Audio RMS & Word Timestamps
```bash
python shared/tools/extract_audio_features.py \
  --audio ./my_song_clip.wav \
  --fps 60 \
  --out-rms ./my_song_rms_60fps.json \
  --out-words ./my_song_words.json
```
Trim audio cleanly so `duration_s` matches exact vocal/musical phrase ends with zero dead trailing silence.

### Phase 3 — Author the 7-Act Song Manifest
Start from `skills/editorial-loop-lyric/engine/songs/template_editorial_loop.json` (or study `songs/eighteen_editorial_loop.json`):
- Set `"theme_mode": "auto"`, relative `"audio_path": "./audio.wav"`, and relative `"rms_json_path": "./rms_60fps.json"`.
- For non-English lyrics, set `"mood_hint"` to 4–6 English mood/imagery keywords matching the lyrics.
- Partition the `30–50 s` highlight cleanly into all 7 contiguous acts (`act[i].end == act[i+1].start`, `act[0].start == 0.0`, `act[-1].end == duration_s`), assigning `0.75–0.90 s` to Act 7 (`loop_outro`) for the seamless orbital return.
- Place Act 2's `card_flip_start`, Act 3's `corridor_start`/`portal_start`/`shutter_start`, Act 4's `film_burn_peak`, Act 5's `snap_zoomout_time`, and Act 6's `zoom_pulses[]` directly on vocal/beat accents.

### Phase 4 — Mandatory Preview Stills Inspection (Before Full Render)
Never encode 1,800–2,700 frames before visually checking framing, auto-detected world, and typography legibility:
```bash
python -I -B skills/editorial-loop-lyric/engine/render.py \
  --manifest ./my_song_manifest.json \
  --previews ./tmp_previews_editorial \
  --previews-only
```
Check `[auto-theme]` stdout to confirm the resolved concept world matches the song's emotion, and visually inspect the saved `preview_*.png` files for zero clipped glyphs, crisp emblem spacing, and clean card-flip/ribbon legibility.

### Phase 5 — Full 60 fps GPU Render & Hard Visual + Automated QA
```bash
# Full 60 fps BT.709 MP4 render (~150-240 s for 45s on integrated GPU; faster on discrete GPU)
python -I -B skills/editorial-loop-lyric/engine/render.py \
  --manifest ./my_song_manifest.json \
  --out ./my_song_editorial_60fps.mp4

# Full QA telemetry, 2 fps contact sheet, 10 fps transition strips & 8-panel hero
python -I -B skills/editorial-loop-lyric/engine/qa_tools.py \
  --video ./my_song_editorial_60fps.mp4 \
  --out-json ./qa_out/qa_metrics.json \
  --sheet-2fps ./qa_out/qa_sheet_2fps.jpg \
  --strips-dir ./qa_out \
  --hero-out ./qa_out/preview_hero.jpg
python shared/tools/video_qa.py ./my_song_editorial_60fps.mp4
```

**Hard Acceptance Gates (All 10 Must Pass):**
1. Target even resolution (`1440×1080` default) & constant `60/1` CFR (`r_frame_rate == avg_frame_rate == 60/1`).
2. `yuv420p` + full **BT.709** (`color_space`, `color_primaries`, `color_transfer == bt709`).
3. AAC `44.1 kHz` stereo, `av_drift_ms <= 15.0 ms`.
4. `shared/tools/video_qa.py` returns `"failed": []`.
5. `mean_jerk30_full <= 2.2`, `pct_10fps_near_static_full_lt_0_15 <= 6.0%`, `pct_slow_flow_lt_1_5 <= 38.0%`.
6. **Mandatory Visual Sign-Off:** Inspect `preview_hero.jpg`, `qa_sheet_2fps.jpg`, and all 3 `qa_strip_10fps_*.jpg` strips visually.
7. **Audio Honesty:** Report numeric audio telemetry (`peak_db`, `mean_db`, `longest_silence_s`, `av_drift_ms`) and explicitly note that AI agents verify audio numerically rather than by listening.
