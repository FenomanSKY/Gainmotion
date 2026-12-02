---
name: poetic-spotlight-lyric
description: Create 60 fps vertical (1080x1920, BT.709) one-take poetic spotlight lyric videos with literary serif typography (Garamond Regular + Italic, zero coding UI), a moving golden candlelight spotlight sweeping left-to-right synced strictly per word, golden filigree hairline + ember tip, frosted vertical glass reflection, 3D receding poetic echo, continuous steadicam one-take camera transitions, and 8 procedural A24 dark-luxury atmospheric worlds (forbidden-love / winter cinema motif) using Python + OpenCV + NumPy Float32 + Pillow + FFmpeg. Use whenever the user asks for a poetic non-coding lyric video, single-line spotlight sweeping lyric animation, romantic literary serif one-take lyric reel, or to customize Gainmotion Skill #03.
metadata:
  skill_id: "03"
  author: FenomanSKY
  version: "1.0.0"
  repository: https://github.com/FenomanSKY/Gainmotion
  category: motion-graphics
---

<!-- [Modified by Gemini - 2026-12-03] Gainmotion Skill #03 — Portable Multi-Agent Contract -->
# Skill #03 — Poetic Spotlight Lyric (`poetic-spotlight-lyric`)

This skill produces **one-take literary cinema lyric videos** (`1080×1920`, `60 fps`, H.264 `yuv420p` BT.709, AAC `192k` `44.1 kHz` stereo) from any song excerpt and JSON manifest — **100% code-driven** with zero paid GUI editors, zero coding/IDE overlays, and zero static center frames.

---

## Mandatory Reading Order (Read Before Generating)

Read files relative to this skill folder (`skills/poetic-spotlight-lyric/`):

1. **This file (`SKILL.md`)** — End-to-end 5-phase production workflow, literary serif ink roles, 8 atmospheric worlds, spotlight & one-take camera grammar, and hard QA gates.
2. **`references/MOTION_PHYSICS_CHEATSHEET.md`** — Self-contained spring steadicam physics, spotlight Hermite feathering rules, in-place NumPy compositor discipline, and anti-static QA standards.
3. **`DEPENDENCIES_AND_STACK.md`** — Full rendering stack, cross-platform literary serif font auto-discovery, and supporting skills inventory.
4. **`FRAME_BY_FRAME_ANALYSIS.md`** — Measured HEX palette, Garamond typography & italic overhang kerning math, spotlight & filigree geometry, and 8-world A24 bokeh staging choreography.
5. *(When installed as full Gainmotion repo or Claude Code plugin)* **`../../shared/reference-skills/kinetic-mograph-master/SKILL.md`** — Deep-dive Alight Motion bezier physics and anti-cheat QA guidelines.

---

## 1. Visual & Cinematic Identity (Hard Standards)

- **Format:** `1080×1920` (9:16 vertical), constant `60.00 fps`, H.264 `yuv420p`, full **BT.709** color metadata (`colorspace`, `color_primaries`, `color_trc`, `tv` range), AAC `192k` `44.1 kHz` stereo limited via `alimiter=limit=0.76:attack=2:release=40:level=disabled` (`peak <= -0.5 dB`).
- **Zero Coding UI — Pure Literary Serif Cinema:**
  - Supersampled (`2.6×`) **Garamond Regular + Garamond Italic** (auto-discovered across Windows, macOS, and Linux, or overridden via `font_regular` / `font_italic`).
  - Generous book-grade word spacing (`1.52×` space width) plus `+0.16 em` right-overhang clearance after italic words so slanted glyphs never crowd neighboring words.
  - Four emotional ink roles:
    - `base` (`#F4EFE6`, Regular) — warm luminous ivory parchment for narrative bridge words.
    - `emphasis` (`#F6CF82`, Italic) — champagne gold for emotional anchors and refrains.
    - `heartache` (`#FF6A74`, Italic) — velvet rose-crimson for longing, pain, or forbidden-love pivots.
    - `whisper` (`#B9D0E8`, Italic) — moonlight silver-blue for quiet confessions and distant memories.
- **Single-Line Moving Golden Spotlight Sweep:**
  - A warm candlelight spotlight halo (`#FFE0A3`, dynamically warming toward rose on `heartache` words and silver-blue on `whisper` words) glides continuously left-to-right synced strictly to each sung word's `[start, end]` timestamps.
  - Each word blooms organically upward (`15 px -> 0 px`, `amOut` curve) behind a feathered horizontal light-reveal sweep, underlined by a tapered golden filigree hairline (`#E8BD70`) led by a tiny luminous ember point (never a block cursor).
  - **Seamless Optical Rules:** Spotlight trails use smooth cubic Hermite falloffs (never binary step functions) and a 2D outer canvas border feather inside `260×ss` horizontal margins so 3D perspective warping never exposes a vertical seam or rectangular box edge.
- **Continuous One-Take 3D Steadicam Choreography:**
  - Critically damped second-order spring rig (`zeta = 0.96–0.98`) plus gentle telephoto handheld breathing keeps `10 fps CENTER near_static = 0.00%`.
  - Between lines, the previous phrase floats ethereally upward and recedes into depth DOF (`0.65 s` overlap) while the next phrase blooms cleanly in-camera — **zero hard cuts, zero black flashes**.
  - Emotional peaks support optional **frosted vertical mirror reflection** (`"reflection": true`) and a **5-layer 3D receding poetic echo** (`echo_start` / `echo_end`) plus an RMS-pulsing golden bokeh orb.
  - Finale pull-back (`is_finale: true`) begins `0.32 s` before the final word ends (`0.95 s` easing) and automatically scales (`fit_zoom = min(0.86, 850 / total_width)`) to center the full closing phrase symmetrically beneath the crowning visual motif and an understated artist/title footer.

---

## 2. Procedural A24 Dark-Luxury Atmospheric Worlds (`bg_scenes`)

Compose continuous multi-act storytelling behind the single-line poetry by layering overlapping `bg_scenes` entries (`fade_in` / `fade_out` `0.8–1.2 s` cross-dissolves):

| Scene Type | Visual Atmosphere & Symbolic Role | Key Optional `params` |
| :--- | :--- | :--- |
| `gilded_divide_embers` | Warm palace-gold chandelier bokeh (right) vs. cold midnight-indigo shadow (left) + rolling crimson ECG heartbeat pulse. | — |
| `palace_ballroom_halls` | Deep receding gothic palace arches drifting forward in atmospheric fog with distant golden chandelier orbs. | `run_speed` (default `1.05`) |
| `iron_gate_lovers` | Wrought-iron aristocratic estate gate bars dividing two rim-lit lover silhouettes (indigo cold world vs. warm palace gold) gently reaching across the status divide. | — |
| `lonely_streetlamp_snow` | Volumetric amber sodium streetlamp cone cutting through midnight fog with a lone coat silhouette walking slowly away. | — |
| `estate_christmas_courtyard` | Distant glowing arched manor window (with blurred silhouette gazing out) + 12-tier silhouetted Nordic pine tree + 62 spherical-aberration fairy bokeh lights + blazing golden crown star with anamorphic cross rays. | `climax_curve`: `[[t, val], ...]` |
| `winter_aurora_parting` | Undulating glacial-teal and midnight-violet northern aurora ribbons drifting across the upper sky. | — |
| `longing_ring_pulse` | Concentric crimson radar-like longing ripples pulsing outward on unanswered-call climaxes. | `period` (default `1.75`) |
| `winter_snowfall` | 3-layer 3D parallax winter snowfall (far + mid background layers plus periphery-only out-of-focus foreground lens bokeh that keeps the central poetic band 100% crisp). | `density_curve`, `wind_curve`, `density`, `wind` |

*(Always preserve a soft central dark-luxury readability scrim across `gy = 0.50` so serif hairlines stay razor-legible over bright bokeh highlights.)*

---

## 3. Five-Phase Execution Workflow

Run all engine commands from `engine/` inside this skill folder (`skills/poetic-spotlight-lyric/engine/`).

### Phase 1 — Verify Environment & Engine Genericity
```bash
pip install -r engine/requirements.txt
python engine/test_engine.py
```
Must print `ALL POETIC ENGINE TESTS PASSED!` before authoring a new song.

### Phase 2 — Extract Audio RMS & Verified Word Timestamps
Trim the target song highlight (typically `25–45 s` around the emotional arc/climax), then extract 60 fps RMS and word-level timestamps:
```bash
# When full Gainmotion repo or Claude Code plugin is installed:
python ../../shared/tools/extract_audio_features.py \
  --audio ./my_song_clip.wav \
  --out-rms ./my_song_rms_60fps.json \
  --out-words ./my_song_words.json \
  --whisper-model small
```
*(Always verify word spelling and punctuation against official lyrics and tighten any loose Whisper timestamps before building the manifest.)*

### Phase 3 — Author the Poetic Song Manifest JSON
1. Copy `engine/songs/template_song.json` to `engine/songs/<song_slug>.json` (study `engine/songs/merry_christmas_poetic.json` as the full 10-line, 52-word, 8-world showcase reference).
2. Keep `audio_path` and `rms_path` **relative** to the manifest folder. Never embed personal absolute paths.
3. Group lyrics into breath-paced poetic phrases (`3–9 words` per line), tagging each word with `role` (`base`, `emphasis`, `heartache`, `whisper`) and `italic` (`true`/`false`).
4. Choreograph `bg_scenes` with `0.8–1.2 s` overlapping fades so each lyrical chapter transitions organically into the next world, and mark the closing phrase with `"is_finale": true` (plus optional `"reflection": true` and `echo_start` / `echo_end`).

### Phase 4 — Preview Stills First (Mandatory Gate Before Full Render)
Always render 6–9 key timestamps first (`~8–11 s` total) and visually inspect every PNG:
```bash
python engine/render.py \
  --song engine/songs/<song_slug>.json \
  --preview 2.4 4.8 8.4 11.8 17.2 21.6 25.6 31.8 32.3 \
  --preview-dir ./tmp_previews
```
Verify visually:
- Zero vertical seam or rectangular box edge on the moving spotlight halo.
- Clean word spacing after every italic word (no cramped glyph pairs).
- All scheduled `bg_scenes` props (e.g., iron gate, silhouettes, pine tree + 62 bokeh lights + golden star) visibly composited and well-balanced behind the text.
- Finale closing line 100% unclipped and symmetrically centered above the artist/title footer.

### Phase 5 — Full 60 fps Master Render & Mandatory QA Audit
```bash
# Full 1080x1920 60 fps BT.709 render
python engine/render.py \
  --song engine/songs/<song_slug>.json \
  --out ./<song_slug>_poetic_60fps.mp4 \
  --workers 6 --crf 16 --preset medium

# Generate 2 fps contact sheet, 10 fps micro-strips, ffprobe & FULL/CENTER motion metrics
python engine/qa_tools.py ./<song_slug>_poetic_60fps.mp4 \
  --out-dir ./qa_out \
  --intro 0.0,5.5 \
  --transition 9.5,14.5 \
  --bestpart 18.5,33.0

# Audit audio loudness, silence, and stillness (full repo / plugin)
python ../../shared/tools/video_qa.py ./<song_slug>_poetic_60fps.mp4 --json
```

---

## 4. Hard QA Acceptance Gates

Before declaring any video complete:
1. **`ffprobe` Spec Match:** `1080×1920`, `60/1` fps, `h264`, `yuv420p`, `bt709` (`color_space`, `color_transfer`, `color_primaries`), `aac` `44100 Hz` stereo, `|video_duration - audio_duration| < 0.05 s`.
2. **Smooth Living Motion (`qa_metrics.json`):** `10 fps FULL near_static < 1.0%`, `10 fps CENTER (50%×50%) near_static < 1.0%`, `30 fps FULL mean_jerk < 1.2`.
3. **Visual Sheet Inspection:** Directly open and inspect `qa_sheet_2fps.jpg` and all `qa_strip_10fps_*.jpg` strips — zero black flashes, zero spotlight box edges, zero clipped finale typography, zero typos.
4. **Honest Audio Reporting:** Confirm `puncak_dB <= -0.5 dB`, `sunyi_terpanjang_s < 1.0 s`, and `gambar_diam_terpanjang_s < 2.0 s` via `video_qa.py`, and **always state explicitly that audio was verified numerically** (AI agents cannot hear audio). Note transparently that `shot_terpanjang_s` may flag `> 12 s` on true one-take continuous cross-dissolve pieces by design.
