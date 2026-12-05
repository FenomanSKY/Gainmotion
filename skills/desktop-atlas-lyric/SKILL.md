---
name: desktop-atlas-lyric
description: Create 60 fps multi-world 3D desktop OS, vector cartographic atlas, and living broadsheet lyric videos (1080x1080 default or custom even aspect ratio, H.264 BT.709, AAC 192k) rendered on GPU via OpenGL 3.3 (moderngl) with 4x MSAA, 4x-6x Float16 shutter blur, shape-preserving PCHIP camera splines, pure cross-OS vector UI icons, and 12 seamless scenes (Windows 11 Desktop + Spotify Mini-Player, Google Search dark pill tracking, 3D Explorer folder vortex + VLC, Cobalt VS Code IDE, Vector Atlas + shadowed white-bordered circular medallion & outlined arc typography, Night GPS monogram pin trail + luminous horizon mirror split morphing directly into the Win11 Quick Settings chevron, Maps Place Card + theme-reactive monument ring, 2-column vintage broadsheet with projected map inset, Dark Social Feed, Spotify Lyrics + vector scrubber, and Living Broadsheet with 6 chiaroscuro beat photos pulling back onto a rustic dark-oak desk). Use whenever the user asks for a Windows desktop + maps + living newspaper lyric video, a multi-world OS and cartographic atlas lyric edit, or to customize Gainmotion Skill #10.
metadata:
  skill_id: "10"
  author: FenomanSKY
  version: "1.0.0"
  repository: https://github.com/FenomanSKY/Gainmotion
  category: motion-text
---

<!-- [Modified by Gemini - 2026-12-05] Gainmotion Skill #10 — Portable Multi-Agent Contract (OpenGL 3.3 Hybrid 12-Scene Desktop, Vector Atlas & Living Broadsheet Lyric Engine) -->
# Skill #10 — Multi-World Desktop, Vector Atlas & Living Broadsheet (`desktop-atlas-lyric`)

This skill produces **12-scene multi-world desktop OS, vector cartographic atlas, and living broadsheet lyric videos** (`1080×1080` default `1:1` or any even resolution such as `1080×1920` or `1920×1080`, constant `60/1 fps`, H.264 `yuv420p` full BT.709, AAC `192k` `44.1 kHz` stereo, `0.0 ms` drift) powered by a fast **OpenGL 3.3 (`moderngl`) Hybrid GPU engine** (`~41–43 fps` on integrated GPU) combining **shape-preserving PCHIP camera splines**, **exact screen-space mask transitions**, **rich procedural vector maps & theme-reactive monument artwork**, **6 chiaroscuro living editorial photos**, and **100% pure Pillow vector UI icons** (zero missing-glyph boxes across Windows, macOS, and Linux).

---

## Mandatory Reading Order (Read Before Generating)

Read files relative to this skill folder (`skills/desktop-atlas-lyric/`):

1. **This file (`SKILL.md`)** — Phase 0 Song-First intake, 5-phase execution workflow, 12-scene manifest contract, procedural themes & optional media slots, and hard QA gates.
2. **`references/MOTION_PHYSICS_CHEATSHEET.md`** — Shape-preserving PCHIP camera splines, cue-retargeting anchors, duration-adaptive `long_boost` continuity, exact screen-space mask transitions, `4×–6×` shutter blur, audio peak headroom calibration, and QA thresholds.
3. **`DEPENDENCIES_AND_STACK.md`** — OpenGL 3.3 GPU stack, Python dependencies, pure PIL vector icon system, and 8-role cross-OS font matrix.
4. **`FRAME_BY_FRAME_ANALYSIS.md`** — Complete 12-scene visual grammar, transition mechanics, palette token guide, and verified benchmark data.
5. *(When installed as full Gainmotion repo or Claude Code plugin)* **`../../shared/reference-skills/kinetic-mograph-master/SKILL.md`** — Additive Keyframe Overlapping & anti-static QA standards.

---

## 1. Visual & Architectural Standards (Hard Rules)

- **Default Output Format:** `1080×1080` square (`1:1`) default (supports any even `[width, height]` via `--width`/`--height` or manifest `meta.width`/`meta.height`), constant `60/1 fps` (`-fps_mode cfr`), H.264 `yuv420p`, full **BT.709** (`bt709/bt709/bt709`, `tv` range), AAC `192k` `44.1 kHz` stereo with `-2.85 dB` downmix peak calibration + gentle `-2.2 dB` soft ceiling (`av_drift_ms <= 15.0 ms`; target `0.0 ms`).
- **Twelve Contiguous Linked Worlds (`scenes` in Exact Order):**
  1. `s01_desktop_spotify` — Sculpted ribbon desktop + RMS-reactive Spotify album window → 3D whip-pan past video editor timeline into browser.
  2. `s02_google_search` — Dark Google UI button typing (`btn1`, `btn2`) → tight close-up search pill tracking (`search_text`) with kinetic spark bolt.
  3. `s03_explorer_vlc` — File Explorer 3D tumbling folder/file/video vortex → local folder lyric reveal → VLC media card with traffic cone & typed `.mp3` filename.
  4. `s04_vscode_ide` — Deep cobalt/indigo VS Code IDE typing `active_text` live on the highlighted code line → circular screen-space iris closing directly onto the vector atlas.
  5. `s05_map_ring` — Procedural vector atlas (`day` → `night` shift, rivers, parks, contours, `M20/E76/R44` route pills) + shadowed white-bordered circular portrait medallion + dark-outlined radial arc words.
  6. `s06_map_trail_split` — Night atlas monogram GPS pin trail + cluster words → luminous glowing horizon mirror reflection + bold dark-outlined split hero word (`split_word`) → exact screen-space morph into the Quick Settings chevron (`>`).
  7. `s07_win_quick_settings` — Pullback from the highlight tile's `>` chevron across all 6 pure-vector toggle tiles + live brightness slider carrying `slider_text`.
  8. `s08_map_card_monument` — Bright Google Maps Place Card (monument hero banner, drawn 5-star rating, colored lyric pill CTA) sliding away to reveal the rotating theme-reactive Monument medallion & `day` → `teal` atlas shift.
  9. `s09_newspaper_columns` — Exact screen-space projection of the spinning monument map straight into Column 1's printed photograph frame → condensed `col1_headline` → horizontal pan to `col2_headline` + editorial pull quote & monochrome scene.
  10. `s10_social_feed` — Dark social feed post with crisp vector heart/comment/repost/music icons & unclipped `caption_text` tracking (zero third-party creator watermarks).
  11. `s11_spotify_lyrics` — Warm Spotify Lyrics view lighting `active_words` per timestamp + bottom floating vector sun scrubber bar.
  12. `s12_living_newspaper_desk` — Living broadsheet cycling 6 distinct high-contrast chiaroscuro monochrome photographs on `beat_photo_times[]` while typing `headline_text` → dramatic 3D pullback onto warm rustic dark-oak planks → smooth fade to black.
- **Zero External Assets Required (With Full Custom Media Overrides):**
  - Leave `media.wallpaper_path`, `media.avatar_path`, `media.album_cover_path`, `media.monument_path` as `null` and `media.news_photos` as `[]` to render 100% procedural art tailored to `palette` and `media.procedural_theme` (`"blood_moon_ember"` for crimson blood-moon + obsidian spire monument, `"darkside_walker"` for brutalist winged concrete monument, or any custom theme seed).
  - Or supply any relative local image paths inside `media.*` (resolved relative to the manifest JSON directory) to seamlessly embed real artist portraits, album covers, landmarks, or up to 6 editorial photos!
- **Zero-Glyph-Box & Zero-Watermark Guarantee:**
  - All UI icons (Spotify, search, pause/play/prev/next, shuffle, Wi-Fi, Bluetooth, airplane, shield, sun, volume, battery, stars, heart, comment, repost, taskbar) are rendered purely via Pillow vector primitives (`draw_vector_icon`). Never insert raw Unicode symbol characters that can turn into missing-glyph boxes on Linux/macOS.
  - Never include personal absolute file paths or third-party creator watermarks in manifests or code.

---

## 2. Five-Phase Execution Workflow

Run all commands from the repository root or `skills/desktop-atlas-lyric/engine/`.

### Phase 0 — Song-First Interactive Intake *(When Invoked Directly Without Full Details)*
If the user invokes `/desktop-atlas-lyric` (or `$desktop-atlas-lyric`) directly without supplying their song and preferences (and did not come through `/gainmotion`), run **two quick sequential steps** in the user's language (skip any item already answered):
1. **Song Source First:** Ask whether to **use their own song** *(local audio file, YouTube/TikTok link, or song title + optional `32–42 s` highlight range)* or **let AI choose a fitting song** *(propose 2–3 tracks with energetic rhythmic transitions and wait for approval)*. Trim cleanly at vocal/musical boundaries and study the lyrics, emotional arc, and beat peaks first.
2. **Visual Theme, Media Assets & Canvas Options Second:**
   - **Procedural Visual Theme & Palette:**
     - **Adapt palette & monument procedurally to the song's mood** *(Recommended — e.g. `blood_moon_ember` fiery crimson/gold + obsidian monolith, `darkside_walker` twilight cobalt/emerald + brutalist concrete monument, or custom 34-token `palette`)*
     - **Supply custom image overrides** *(optional relative paths for `avatar_path`, `album_cover_path`, `monument_path`, `wallpaper_path`, and/or `news_photos[]`)*
   - **Canvas Aspect Ratio:** `1:1` (`1080×1080`, `60 fps` default square reel) *(Recommended)*, `9:16` (`1080×1920`), or `16:9` (`1920×1080`).

### Phase 1 — Install Dependencies & Run Unit Tests
```bash
pip install -r skills/desktop-atlas-lyric/engine/requirements.txt
python -I -B skills/desktop-atlas-lyric/engine/test_engine.py
```
Expected: `ALL DESKTOP-ATLAS-LYRIC HYBRID ENGINE TESTS PASSED (5/5)!` (verifies cross-OS fonts, pure vector icons & portability hygiene, negative schema validation, all 12 scenes across both procedural themes on GPU, `--previews-only` without audio, and a synthetic `1080×1080 @ 60/1` BT.709 MP4 + `shared/tools/video_qa.py` `failed: []` + `0.0 ms` drift).

### Phase 2 — Extract 60 fps Audio RMS & Word Timestamps
```bash
python shared/tools/extract_audio_features.py \
  --audio ./my_song_clip.wav \
  --fps 60 \
  --out-rms ./my_song_rms_60fps.json \
  --out-words ./my_song_words.json
```
*(Setting `"rms_path": null` is also supported; the engine automatically synthesizes a smooth rhythmic visualizer pulse for the Spotify mini-player when no RMS file is supplied.)*

### Phase 3 — Author the 12-Scene Song Manifest
Start from `skills/desktop-atlas-lyric/engine/songs/template_desktop_atlas.json` (or study `songs/on_my_way_atlas.json`):
- Set relative `"audio_path": "./audio.wav"` and optional `"rms_path": "./rms_60fps.json"`.
- Customize `meta` (`title`, `artist`, `album`, `monogram`), all 34 HEX tokens in `palette`, `media.procedural_theme` (plus any custom image overrides), and all 12 contiguous scenes (`scenes[i].end == scenes[i+1].start`, `s01.start == 0.0`, `s12.end == meta.duration_s`).
- Align all typing intervals (`btn1`, `btn2`, `search`, `vlc`, `vscode`, `slider`, `col1`, `col2`, `social`, `headline`), radial `ring_words[]`, GPS `trail_words[]`/`cluster_words[]`, `s11.active_words[]`, and `s12.beat_photo_times[]` directly to verified vocal/beat timestamps.

### Phase 4 — Mandatory Preview Stills Inspection (Before Full Render)
Never encode 2,000+ frames before visually verifying all 12 scenes:
```bash
python -I -B skills/desktop-atlas-lyric/engine/render.py \
  --manifest ./my_song_atlas.json \
  --previews ./tmp_previews_atlas \
  --previews-only
```
Inspect `preview_01.jpg` through `preview_12.jpg` visually for crisp typography, zero clipping, clean medallion/arc legibility, and palette harmony.

### Phase 5 — Full 60 fps GPU Render & Hard Visual + Automated QA
```bash
# Full 60 fps BT.709 MP4 render (~50-60 s for 37 s on integrated GPU; faster on discrete GPU)
python -I -B skills/desktop-atlas-lyric/engine/render.py \
  --manifest ./my_song_atlas.json \
  --out ./my_song_atlas_60fps.mp4

# Full QA telemetry, 8-panel hero, 2 fps contact sheet & 3 x 10 fps transition strips
python -I -B skills/desktop-atlas-lyric/engine/qa_tools.py \
  --video ./my_song_atlas_60fps.mp4 \
  --out-json ./qa_out/qa_metrics.json \
  --sheet-2fps ./qa_out/qa_sheet_2fps.jpg \
  --hero-out ./qa_out/preview_hero.jpg \
  --strips-dir ./qa_out
python shared/tools/video_qa.py ./my_song_atlas_60fps.mp4
```

**Hard Acceptance Gates (All 11 Must Pass):**
1. Even resolution (`1080×1080` default) & constant `60/1` CFR (`r_frame_rate == avg_frame_rate == 60/1`).
2. `yuv420p` + full **BT.709** (`color_space`, `color_primaries`, `color_transfer == bt709`).
3. AAC `44.1 kHz` stereo, `av_drift_ms <= 15.0 ms` (target `0.0 ms`).
4. `shared/tools/video_qa.py` returns `"failed": []` with mono-downmix `peak_db <= -1.95 dB`.
5. `pct_slow_flow_lt1_5 <= 28.0%`, `mean_jerk_30fps <= 2.4`, `pct_10fps_near_static_center_lt0_15 <= 3.0%`, `white_gt242 <= 2`.
6. **Mandatory Visual Sign-Off:** Visually inspect `preview_hero.jpg`, `qa_sheet_2fps.jpg`, and all 3 `qa_strip_10fps_*.jpg` strips.
7. **Audio Honesty:** Report numeric audio telemetry (`peak_db`, `mean_db`, `longest_silence_s`, `av_drift_ms`) and explicitly note that AI agents verify audio numerically rather than by listening.
