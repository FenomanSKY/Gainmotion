---
name: scrapbook-voyage-edit
description: Create 60 fps widescreen 16:9 (1920x1080 default or custom even resolution, H.264 BT.709, AAC 192k) 3D punk-zine scrapbook voyage one-take photo-story preset edits powered by a GPU-accelerated OpenGL 3.3 compositor (moderngl) with 4x MSAA, adaptive 3x-7x Float16 shutter motion blur, and C1 PCHIP roller-coaster camera choreography across 5 tactile collage worlds and 16 rapid story beats (44.50 s) — (1) Warm Desk live-ink love letter + origami airplane launch, (2) Cobalt Aviation Blueprint Sky + clouds & airplane dive, (3) Deep Indigo Nautical Chart Ocean + sailboat, lighthouse beam & -11 deg Dutch-roll gravity drop, (4) Terracotta Sunset Pop-Up Zine City + patchwork hot-air balloon & OH! OH! OH! NOW! burst, and (5) Golden Velvet 3D Cutout Stage + hinged Air-Mail Delivery Envelope + 7x hyper-whip recap & Grand Crane Pull-Out with razor-sharp camera-locked foreground ending lyrics. Ships with its pre-choreographed default soundtrack bundled (The Vamps ft. Demi Lovato — Somebody To You, 44.50 s) so swapping 6 portraits (+ optional RGBA 3D cutout PNG) immediately produces a beat-locked 60 fps film without breaking pacing. Use whenever the user asks for a scrapbook voyage photo edit, one-take 3D collage travel-story video, love-letter airplane-to-ocean photo template, or to customize Gainmotion Skill #12.
metadata:
  skill_id: "12"
  author: FenomanSKY
  version: "1.0.0"
  repository: https://github.com/FenomanSKY/Gainmotion
  category: preset-edit
---

<!-- [Modified by Gemini - 2026-12-08] Gainmotion Skill #12 — Portable Multi-Agent Contract (OpenGL 3.3 3D Scrapbook Voyage One-Take Photo-Story Preset Edit Engine with Bundled Default Soundtrack) -->
# Skill #12 — 3D Scrapbook Voyage One-Take Preset Edit (`scrapbook-voyage-edit`)

This skill produces high-energy, **100% continuous one-take 3D punk-zine scrapbook voyage photo-story edits** (`1920×1080` widescreen 16:9 default or custom even resolution, constant `60/1 fps`, H.264 `yuv420p` full `BT.709`, AAC `192k` `44.1 kHz` stereo, **`0.0 ms` A/V drift**) powered by a **hardware-accelerated OpenGL 3.3 Core GPU compositor (`moderngl`)** with `4× MSAA`, adaptive `3×–7×` Float16 temporal shutter accumulation, and shape-preserving `C¹` PCHIP roller-coaster camera choreography.

> **Bundled Default Soundtrack Lock (Recommended Out-of-the-Box Setting):**
> This template ships with its **pre-choreographed 44.50 s lossless soundtrack (`engine/audio/somebody_to_you_44p5s.flac`)** and **pre-extracted 60 fps RMS audio features (`engine/audio/voyage_audio_features_60fps.json`)** already wired into `engine/songs/default_voyage.json`. Every 16-beat camera whip (`0.38–0.52 s`), live-ink stroke, airplane cloud dive, ocean plunge, `OH! OH! OH! NOW!` burst, hinged air-mail envelope reveal, `7×` hyper-whip recap, and camera-locked ending lyric lockup (`ALL I / WANNA BE,` → `YEAH ALL I / EVER WANNA BE!` → `IS SOMEBODY / TO YOU!`) is timed directly to this track. **Keep the bundled default soundtrack by default** — simply drop in your 6 portraits (+ optional RGBA 3D cutout PNG) and personalize captions/labels. Swapping the audio track is advanced and can alter beat synchronization and visual pacing unless all 16 beat timings and kinetic plaques are re-choreographed.

---

## Mandatory Reading Order (Read Before Generating)

Read files relative to this skill folder (`skills/scrapbook-voyage-edit/`):

1. **This file (`SKILL.md`)** — End-to-end 5-phase workflow, Phase 0 Template-First intake (default song locked by default), 5-world 16-beat choreography map, JSON customization schema, and hard visual/motion QA gates.
2. **`references/MOTION_PHYSICS_CHEATSHEET.md`** — Self-contained reference for `C¹` PCHIP roller-coaster whips, adaptive `3×–7×` shutter motion blur, Layer 7 camera-locked foreground ending lyrics + spotlight background dimming (`bg_dim`), Z-hinged envelope flap anti-clipping, and anti-static QA thresholds.
3. **`DEPENDENCIES_AND_STACK.md`** — OpenGL 3.3 GPU requirements, Python dependencies, cross-OS 11-role font auto-discovery matrix, and FFmpeg BT.709 encoding contract.
4. **`FRAME_BY_FRAME_ANALYSIS.md`** — Structural breakdown of all 5 tactile collage worlds, 16 fast-tempo beats (`8` pure narrative beats without photo clutter + `6` curated portraits + `1` optional 3D cutout), camera coordinates, and verified telemetry.
5. *(When installed as full Gainmotion repo or Claude Code plugin)* **`../../shared/reference-skills/kinetic-mograph-master/SKILL.md`** — Overlapping camera velocity physics and honest QA rules.

---

## Architecture Overview (`engine/`)

| Module | Responsibility |
| :--- | :--- |
| `engine/render.py` | CLI entrypoint (`--config`, `--photos-dir`, `--audio`, `--out`, `--width`, `--height`, `--crf`, `--preset`, `--maxrate`, `--previews-only`, `--preview-dir`), 5-world persistent 3D collage builder, 16-beat PCHIP camera & origami plane choreographer, adaptive `3×–7×` shutter accumulator, and Layer 7 camera-locked ending typography stage. |
| `engine/assets.py` | High-DPI tactile punk-zine asset generator: 5 textured zone boards (`desk`, `cobalt`, `nautical`, `sunset`, `stage`), 220 zine/ticket/stamp clippings, 65 serrated washi tapes, 35mm Kodak contact strip, live-ink love letter & fountain pen, origami airplane, torn-paper clouds & waves, sailboat, striped lighthouse + golden light cone, 2-tier pop-up zine city skyline, patchwork hot-air balloon, hinged Air-Mail delivery envelope + `DELIVERED` stamp, velvet stage curtains/chandelier/checker floor, 7 torn-paper kinetic typography styles, 3 portrait frame styles (`polaroid`, `postage_stamp`, `magazine_torn`), 3D vinyl sticker cutout border, and procedural travel-poster fallback portraits. |
| `engine/gl_base.py` | OpenGL 3.3 Core `GLRendererBase` with `4× MSAA` RGBA16F scene FBO, Float16 additive shutter accumulation FBO, and post-processing shader (radial velocity-driven chromatic aberration, 4-ring bloom, mood-reactive anamorphic warm/cool flare, filmic highlight rolloff, vignette, and living micro-grain). |
| `engine/camera_rig.py` | Shape-preserving Fritsch-Carlson `C¹` `PchipTrack`, roller-coaster easing, and 4×4 perspective / `look_at` (with roll) / `model_matrix` math. |
| `engine/fonts.py` | Cross-OS font auto-discovery (Windows, macOS, Linux, plus optional `matplotlib` bundled TTFs) across 11 typography styles + portrait-safe upper-center cover crop (`focus_y=0.25–0.26`). |
| `engine/video_io.py` | Deadlock-free FFmpeg rawvideo-to-H.264 BT.709 writer (temp-file `stderr`, `60/1` CFR, `yuv420p`, `bt709×3` + `h264_metadata`, AAC `192k` `44.1 kHz` stereo, `0.0 ms` drift). |
| `engine/audio/` | Bundled lossless default soundtrack (`somebody_to_you_44p5s.flac`, exact `44.500 s`) + pre-computed 60 fps RMS envelope (`voyage_audio_features_60fps.json`). |
| `engine/songs/default_voyage.json` | Ready-to-render template manifest pre-linked to the bundled soundtrack with customizable letter text, envelope recipient, photo captions, and finale lockup. |
| `engine/qa_tools.py` | Portable QA CLI verifying all 10 gates (`ffprobe`, `shared/tools/video_qa.py`, 30 fps Farneback flow/jerk, 10 fps center near-static) and generating `qa_sheet_2fps.jpg`, `qa_strip_10fps_transitions.jpg`, `qa_ending_37s_to_44p5s.jpg`, and `qa_metrics.json`. |
| `engine/test_engine.py` | Self-contained regression & portability test suite (0 external user photos required). |

---

## 5 Tactile Collage Worlds & 16 Fast-Tempo Story Beats (`44.50 s`)

Notice the strict **50% Non-Photo Narrative Rule** (`8/16` beats are pure storytelling set-pieces without photo cards, eliminating slideshow fatigue while keeping dense punk-zine collage energy):

| Zone | Beats | Window | Narrative & Signature Set-Pieces | Photo Slot |
| :--- | :---: | :---: | :--- | :---: |
| **1 · Warm Craft Desk** | B01–B03 | `0.00–8.25 s` | Live-ink love letter written stroke-by-stroke (`u_reveal_x`) with moving fountain pen → origami paper plane folds & launches → torn-paper portal bursts open into Polaroid #1 (`wake each day`) | B01–B02: **No Photo** · B03: `desk_smile` |
| **2 · Cobalt Blueprint Sky** | B04–B06 | `8.25–16.85 s` | Blazing whip up-right into vintage aviation blueprint sky → airplane glides through face-safe upper lane past postage stamp (`sky_heart`) & giant gold `PHOTOGRAPH` (`sky_glam`) → `-10°` Dutch-roll airplane cloud dive (`MORE THAN THAT!`) | B04: `sky_heart` · B05: `sky_glam` · B06: **No Photo** |
| **3 · Deep Indigo Ocean** | B07–B09 | `16.85–24.85 s` | Fast vertical plunge into torn-paper waves & heart-sail boat → striped collage lighthouse sweeping golden light cone → `-11°` Dutch-roll gravity drop (`LOOK AT ME NOW, I'M FALLING!`) | B07–B08: **No Photo** · B09: `ocean_wink` |
| **4 · Terracotta Sunset City** | B10–B12 | `24.85–33.05 s` | 2-tier pop-up zine city skyline with glowing windows, hanging festival bulbs & rising patchwork hot-air balloon → ground-shaking photo card (`city_marquee`) → ultra-fast `1.95 s` **`OH! OH! OH! NOW!`** rhythmic burst | B10: **No Photo** · B11: `city_marquee` · B12: **No Photo** |
| **5 · Golden Velvet Stage & Camera-Locked Finale** | B13–B16 | `33.05–44.50 s` | Velvet curtains, chandelier, checkered floor & **3D vinyl cutout layered in front of giant gold `WANNA BE`** (true Z-depth) → hinged Air-Mail envelope flips open (`0°→176°`) revealing `finale_heart` + **`DELIVERED`** rubber stamp → `7×` motion-blur 5-world hyper-whip recap & Grand Crane Pull-Out with **Layer 7 camera-locked foreground lyrics** (`ALL I / WANNA BE,` → `YEAH ALL I / EVER WANNA BE!` → `IS SOMEBODY / TO YOU!`) + spotlight background dimming | B13: `cutout_file` · B14: `finale_heart` · B15: **No Photo** · B16: `cutout` + Envelope |

---

## 5-Phase Production Workflow (Mandatory)

### Phase 0 — Template-First Intake *(When Invoked Directly Without Full Details)*
If the user invokes `/scrapbook-voyage-edit` (or `$scrapbook-voyage-edit`) directly without supplying their photos/preferences (and did not come through `/gainmotion`), run **one concise intake pass** in the user's language (skip anything already supplied):

1. **Subject Photos & Optional 3D Cutout (`photos_dir`):**
   - **My own 6 Portraits + Optional Transparent Cutout PNG (`*cutout*.png`)** *(Recommended — automatic upper-center face cover crop `focus_y=0.25`, zero stretching/clipping; 1–6+ `.jpg/.png/.webp` photos work cleanly and cycle automatically if fewer than 6)*
   - **Built-In Procedural Scrapbook Travel Posters (`photos_dir: null`)** *(Zero external images required — renders vintage travel-poster artwork in all 6 slots for immediate template preview/testing)*
2. **Soundtrack Setting *(Default Song Pre-Bundled!)*:**
   - **Keep Bundled Default Song — *The Vamps ft. Demi Lovato — Somebody To You* (`44.50 s`, pre-synced 16 beats)** *(Recommended — Default Lock: preserves exact whip timings, live-ink choreography, `OH! OH! OH! NOW!` explosion, and camera-locked finale)*
   - **Override with Custom Audio (Advanced)** *(Warn user clearly: replacing the audio changes beat alignment and requires adjusting kinetic lyric plaques and `PchipTrack` beat timings in `render.py`)*
3. **Personalization & Export Quality:**
   - Optional text overrides in `default_voyage.json`: `recipient_label` (default `"Dear You,"`), `envelope_to_label` (default `"To: Somebody Special"`), `letter_lines` (3 handwritten opening lines), `photo_cards` captions, and `finale_headline` / `finale_subline`.
   - Export preset: **Studio Quality (`1920×1080`, `--crf 18 --preset medium`)** *(Recommended for local master)* or **Web/Compact (`--crf 23 --maxrate 6000k --bufsize 12000k`, `~25 MB`)**.

### Phase 1 — Prepare Subject Photos (Keep Bundled Soundtrack Intact)
1. Place `1–6+` subject portraits (`.jpg`, `.jpeg`, `.png`, `.webp`) in a clean local folder (e.g., `./my_photos/`).
2. *(Optional for maximum 3D pop in B13 & B16)* Place one transparent-background subject cutout PNG whose filename includes `cutout` (e.g., `subject_cutout.png`) in the same folder. If omitted, the engine gracefully frames your lead portrait card instead.
3. **Do NOT replace or delete `engine/audio/somebody_to_you_44p5s.flac` or `engine/audio/voyage_audio_features_60fps.json`** when using the default template mode — `render.py` loads them automatically!

### Phase 2 — Optional Manifest Personalization
To keep default captions & recipient text, you do **not** even need to edit JSON — pass `--photos-dir ./my_photos` directly!
To personalize text or map specific filenames to the 6 slots, copy `engine/songs/default_voyage.json` into your working directory, set `audio.wav_path` / `audio.features_path` (or omit `audio` to auto-fallback to the bundled track!), and edit `project.recipient_label`, `project.envelope_to_label`, `project.letter_lines`, `curated_photos`, or `photo_cards`.

### Phase 3 — Fast 16-Beat & Motion-Strip Previews (Mandatory Gate)
Always inspect the 16-beat grid and 3 motion strips before running the full 2,670-frame GPU render:
```bash
python -I -B skills/scrapbook-voyage-edit/engine/render.py \
  --photos-dir ./my_photos \
  --previews-only \
  --preview-dir ./tmp_previews
```
Verify visually in `./tmp_previews/preview_16story_beats.jpg` and `./tmp_previews/preview_motion_strips.jpg`:
1. All 6 portrait faces are cleanly framed (never cropped at forehead/chin).
2. If a transparent cutout PNG is supplied, its white vinyl sticker outline stands cleanly in front of `WANNA BE` at B13 and beside the `DELIVERED` envelope at B16.
3. Ending camera-locked plaques (`ALL I / WANNA BE,` → `YEAH ALL I / EVER WANNA BE!` → `IS SOMEBODY / TO YOU!`) sit sharply in safe top/bottom bands with zero overlap over the cutout or envelope.

### Phase 4 — Full 60 FPS BT.709 GPU Render
```bash
# One-command render using the bundled default soundtrack + your photos folder:
python -I -B skills/scrapbook-voyage-edit/engine/render.py \
  --photos-dir ./my_photos \
  --out ./my_scrapbook_voyage_60fps.mp4 \
  --crf 18 --preset medium
```
*(Add `--crf 23 --maxrate 6000k --bufsize 12000k` if you want a compact `~25 MB` social/web upload file.)*

### Phase 5 — Automated & Visual QA (Mandatory Gate)
```bash
# 1. Run 10-gate automated QA + generate 2 fps sheet, 10 fps transition strips, & 16-frame ending proof
python -I -B skills/scrapbook-voyage-edit/engine/qa_tools.py \
  --video ./my_scrapbook_voyage_60fps.mp4 \
  --out-dir ./qa_out

# 2. Run Gainmotion shared continuity & loudness audit
python shared/tools/video_qa.py ./my_scrapbook_voyage_60fps.mp4
```

**Hard Acceptance Criteria:**
- `ffprobe`: even resolution (`1920×1080` default), constant `60/1 fps` CFR, `2670` frames (`44.500 s`), `yuv420p`, full `bt709` (`color_space`, `color_primaries`, `color_transfer`), `aac` `44100 Hz` stereo `~192k`, `av_drift_ms <= 20.0 ms` (target `0.0 ms`).
- `video_qa.py`: `"failed": []` (`peak_db <= -0.5 dB`, `longest_silence_s <= 1.0`, `longest_still_s <= 2.0`, `longest_shot_s <= 12.0`).
- `qa_tools.py`: `all_gates_pass == true` (`dark_lt10 == 0`, `white_gt242 == 0`, `center_near_static_10fps_pct <= 5.0%` [target `0.0%`], `pct_active_gt0_5 >= 55.0%` [target `~82%`], `flow30_p90 >= 10.0`).
- Visually inspect `qa_sheet_2fps.jpg`, `qa_strip_10fps_transitions.jpg`, and `qa_ending_37s_to_44p5s.jpg` directly from the final MP4.
- **Audio Honesty:** Explicitly note in all reports that audio headroom, loudness, silence, and sync (`peak_db`, `mean_db`, `longest_silence_s`, `av_drift_ms`) are verified numerically because AI agents cannot physically hear audio.

---

## Quick Verification Command

```bash
python -I -B skills/scrapbook-voyage-edit/engine/test_engine.py
```
Must print `ALL SCRAPBOOK-VOYAGE-EDIT ENGINE TESTS PASSED!` (validates all 11 cross-OS font roles, bundled `44.500 s` default soundtrack & 60 fps RMS features, 0 portability leaks, procedural fallback + camera-locked ending rendering, and full CLI BT.709 60/1 CFR encode + `video_qa.py`).
