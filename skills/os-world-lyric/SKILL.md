---
name: os-world-lyric
description: Create 60 fps interactive multi-app 3D OS world lyric videos (1080x1080 default or custom even aspect ratio, H.264 BT.709, AAC 192k) rendered on GPU via OpenGL 3.3 (moderngl) with 6x full-shutter motion blur across 10 contiguous macOS/iOS surfaces (print-cover title card, 3D VS Code Dark+ editor with diagonal light-slash, iMessage dark chat, Apple Pages stationery + 3D petals, Apple Notes, spinning vinyl deck + 40-bar RMS equalizer, macOS Calendar + perched figure, screen-space locked icon match-cut into iOS Control Center Bento + dual animated percentage sliders, symbolic kintsugi-heart editorial poster, and 11:11 iOS Lock Screen outro). Use whenever the user asks for an interactive multi-app OS lyric video, a world-building 3D desktop/phone UI music video, an OpenGL 6x motion-blur lyric engine, or to customize Gainmotion Skill #04.
metadata:
  skill_id: "04"
  author: FenomanSKY
  version: "1.0.0"
  repository: https://github.com/FenomanSKY/Gainmotion
  category: motion-text
---

<!-- [Modified by Gemini - 2026-12-03] Gainmotion Skill #04 — Portable Multi-Agent Contract (OpenGL 3.3 10-Scene OS World Engine) -->
# Skill #04 — Interactive 3D OS World Lyric (`os-world-lyric`)

This skill produces **interactive, world-building multi-app 3D OS lyric videos** (`1080×1080` default 1:1 square or any even resolution, constant `60 fps`, H.264 `yuv420p` BT.709, AAC `192k` `44.1 kHz` stereo) powered by a **hardware-accelerated OpenGL 3.3 perspective compositor (`moderngl`)** with **6× subframe motion blur** — 100% code-driven from a single JSON song manifest with zero paid GUI video editors and zero static center frames.

---

## Mandatory Reading Order (Read Before Generating)

Read files relative to this skill folder (`skills/os-world-lyric/`):

1. **This file (`SKILL.md`)** — End-to-end 5-phase production workflow, 10 interactive OS surfaces, semantic mood alignment rules, transition shaders, manifest schema, and hard QA gates.
2. **`references/MOTION_PHYSICS_CHEATSHEET.md`** — Self-contained 3-arc overlapping camera math, 6× subframe `180°` shutter blur, screen-space locked icon match-cut geometry, and anti-static QA rules.
3. **`DEPENDENCIES_AND_STACK.md`** — OpenGL 3.3 GPU requirements, Python dependencies, cross-OS font matrix (11 typographic roles), and supporting skills inventory.
4. **`FRAME_BY_FRAME_ANALYSIS.md`** — Forensic dissection of the 10-scene multi-app 3D OS MV grammar, Dark+ syntax palette, transition triggers, and emotional adaptation mapping.
5. *(When installed as full Gainmotion repo or Claude Code plugin)* **`../../shared/reference-skills/kinetic-mograph-master/SKILL.md`** — Deep-dive Additive Keyframe Overlapping theory and anti-cheat QA guidelines.

---

## 1. Visual & Interactive World-Building Architecture (Hard Standards)

- **Default Format:** `1080×1080` (1:1 square; supports any even `--width` / `--height` because background materials dynamically expand to cover arbitrary aspect ratios), constant `60.00 fps`, H.264 `yuv420p`, full **BT.709** metadata (`colorprim=bt709:transfer=bt709:colormatrix=bt709`, `tv` range), AAC `192k` `44.1 kHz` stereo with latency-compensated peak limiting (`alimiter=limit=0.76:attack=2:release=40:level=disabled:latency=1`).
- **Ten Contiguous Interactive OS Surfaces (`TYPES`):**
  Every scene is a tactile, native-scale UI surface projected in 3D space with drop shadows, atmospheric grain, celestial orbits/particles, and overlapping 3-arc camera choreography (`A`, `B`, `C` engaging around ~72% of the preceding arc):

  | # | Scene `type` | Interactive Surface & Visual World Role | Key Manifest Fields |
  | :-: | :--- | :--- | :--- |
  | 1 | `title_card` | Procedural etched solar-mountain print sleeve (or custom `"cover"` image), orbital golden rings, sweeping glint sparkle, bold title, rule bars, artist, and italic edition subtitle. | `edition`, optional top-level `cover` |
  | 2 | `vscode_3d` | macOS VS Code Dark+ window (`● ● ●`, project title, JS tab, breadcrumbs, gutter, status bar) with authentic syntax tokens (`#569CD6`, `#DCDCAA`, `#4EC9B0`, `#CE9178`, `#C586C0`, `#F44747`, `#D4D4D4`), blinking caret, continuous caret-tracking camera, and live bottom lyric status row. | `project`, `file`, `folder`, `line`, `code` (`beats` + `tokens`) |
  | 3 | `imessage_chat` | Dark-mode macOS/iOS Messages card with contact avatar, timestamp, animated 3-dot typing indicator, incoming bubble → elastic outgoing glowing bubble with tail + delivery receipt, and horizontal reply camera pan. | `contact`, `timestamp`, `groups` (2 triplets), `receipt` |
  | 4 | `pages_document` | Warm cream Apple Pages stationery with macOS traffic lights, editorial serif typography, colored italic underlined emphasis lines, copperplate botanical corner ornament, signature, and 22 depth-layered drifting 3D petals & sparkles. | `document`, `section`, `signature`, `groups`, `emphasis` |
  | 5 | `apple_notes` | Dark-mode Apple Notes sheet with status clock, golden `< Notes` / `Done`, date header, ruled lines, bold character-by-character typing with glowing golden caret, and personal italic sign-off. | `clock`, `date`, `groups`, `signature` |
  | 6 | `vinyl_player` | Frosted warm deck with rotating specular-grooved vinyl record carrying the song's cover art on its center label, **40-bar RMS-driven live equalizer**, progress scrub bar + clock, and right-column karaoke synced lyrics with previous/next context lines. | `label`, `lyrics_label`, `line`, `groups` |
  | 7 | `calendar_card` | Tilted light-mode macOS Calendar grid generated programmatically for any `[year, month, day]` (active date circled), sliding event popup card (`✓ Yes / No / Maybe`), perched minimalist sitting figure on the card rim, and the shared glowing star match-cut anchor. | `date` (`[Y,M,D]`), `status`, `event`, `detail`, `line`, optional `next_line` |
  | 8 | `control_center_bento` | Dark frosted iOS Control Center Bento grid seamlessly continuing the shared star icon from `calendar_card`, plus 2 round icons, Focus tile, mini Now Playing card with album cover & live scrub bar, lower karaoke lyric tile, and **2 animated vertical iOS percentage sliders** synced to exact word cues. | `connection`, `connection_detail`, `focus`, `lines`, `sliders` (`label`, `line`, `word`, `from`, `target`) |
  | 9 | `symbolic_poster` | Multi-depth editorial poster with giant condensed 2-line background headline, orbital rings, breathing glowing central symbol (default intact enamel heart with animated golden *kintsugi* stitches — or any custom PNG via `"materials": {"heart": "..."}` and `"stitches": false`), hand-holding figure pair, and bottom karaoke lyric line. | `headline` (2 strings), `lines`, optional `stitches` |
  | 10 | `lock_screen_outro` | Atmospheric iOS Lock Screen with date, slender oversized clock (`11:11`), orbital rings, lead phrase, glowing italic climax lyric entering on exact vocal cue, frosted Now Playing glass pill with cover + golden play button + perched sitting figure + floating miniature heart, and home indicator bar. | `clock`, `date`, `lead`, `line` |

- **Seven GPU Transition Shaders (`transition`):**
  `swipe` (horizontal push), `slash` (diagonal golden light-slash + 3D shear, iconic exit from `vscode_3d`), `lift` (vertical slide), `flash` (warm golden exposure wipe), `match` (screen-space locked star-icon zoom morph between `calendar_card` and `control_center_bento`), `dissolve` (soft drift cross-dissolve), and `iris` (radiant circular golden starburst iris expansion into `lock_screen_outro`).
- **Mandatory Emotional & Semantic Alignment Rule:**
  Before authoring any song manifest, interpret the **true emotional meaning** of the song's lyrics and align every surface — VS Code function names, iMessage replies, Pages stationery phrases, Control Center slider labels, custom `materials` sprites, `"stitches": true/false`, and color palettes (`background`: 3 HEX colors per scene) — so visuals amplify the song rather than clashing with it (e.g., use an intact glowing *kintsugi* heart + hand-holding pair for devotion/healing songs, or swap `"heart"` via `"materials"` for a nautical compass, star, or custom PNG icon).

---

## 2. Five-Phase Execution Workflow

Run all commands from the repository root or `skills/os-world-lyric/engine/`.

### Phase 0 — Song-First Interactive Intake *(When Invoked Directly Without Full Details)*
If the user invokes `/os-world-lyric` (or `$os-world-lyric`) directly without already supplying their song and asset choices (and did not come through `/gainmotion`), run **two quick sequential steps** in the user's language (using `AskUserQuestion` / `ask_question` or a numbered menu; skip anything already answered):
1. **Song Source First:** Ask whether to **use their own song** *(local audio path, YouTube/TikTok link, or song title + optional timestamp segment)* or **let AI choose a fitting song** *(AI proposes 2–3 tracks matching the 10-scene interactive OS world arc and waits for approval)*. Analyze the chosen song's true emotional meaning, imagery, and climax beats first.
2. **Song-Adaptive World Assets & Options Second:** Confirm the visual assets and format tailored strictly to the requested song:
   - **Cover & Symbolic Sprites:** **Procedural / AI-crafted song-matched art** *(Recommended — zero external assets needed; all 10 OS apps, VS Code function names, iMessage replies, Pages stationery, Vinyl cover, Calendar date, Control Center sliders, Symbolic Poster & Lock Screen custom-adapted to the song)* vs **User-supplied custom assets** *(album cover image and/or custom PNG overrides for `heart`/symbol, `petal`, `pair`, etc.)*.
   - **Output Canvas:** `1:1` (`1080×1080`, 60 fps) *(Recommended)*, `9:16` (`1080×1920`), or `16:9` (`1920×1080`).

### Phase 1 — Install Dependencies & Verify OpenGL 3.3 Engine
```bash
pip install -r skills/os-world-lyric/engine/requirements.txt
python skills/os-world-lyric/engine/test_engine.py
```
Expected: `ALL OS-WORLD-LYRIC ENGINE TESTS PASSED!` (verifies all 11 cross-OS font roles, showcase manifest portability, and a full 10-scene synthetic second-song OpenGL render + `ffprobe` BT.709/AAC check).

### Phase 2 — Extract 60 fps RMS & Word-Level Timestamps
Use the shared Gainmotion extractor (or your own verified word-aligned JSON):
```bash
python shared/tools/extract_audio_features.py \
  --audio ./my_song_clip.wav \
  --fps 60 \
  --out-rms ./my_song_rms_60fps.json \
  --out-words ./my_song_lyrics.json
```
Always cross-check word timestamps against official lyrics so every cue matches actual vocal onset.

### Phase 3 — Author the Contiguous 10-Scene Song Manifest
Copy `skills/os-world-lyric/engine/songs/template_song.json` (or study `songs/perfection.json` and `songs/northern_tide.json`):
- Scenes must start at `0`, be strictly contiguous (`scenes[i-1]["end"] == scenes[i]["start"]`), and end exactly at `duration`.
- Scene order is 100% flexible — reorder scenes freely (for an automatic screen-space icon match-cut, place `control_center_bento` immediately after `calendar_card` with `"transition": "match"`).
- `groups` entries use zero-based `[line_index, start_word_index, end_word_index_exclusive]`.
- `vscode_3d` `code` rows map `beats: [word_idx_a, word_idx_b]` onto valid VS Code Dark+ token classes: `keyword`, `function`, `type`, `string`, `control`, `accent`, `plain`.
- Override any built-in sprite via `"materials"` (`heart`, `pair`, `sitter`, `sitterDark`, `petal`, `starbutton`, `play`, `disc`, `spark`, `orbit`) or supply a custom `"cover"` image path.

### Phase 4 — Mandatory Preview Stills Inspection (Before Full Render)
Never spend a full 60 fps render before visually verifying all 10 surfaces:
```bash
python skills/os-world-lyric/engine/render.py \
  skills/os-world-lyric/engine/songs/perfection.json \
  --previews ./tmp_previews
```
Open `./tmp_previews/preview_sheet.jpg` and individual scene JPGs to verify typography fit, caret alignment, slider legibility, icon clearance, and semantic harmony.

### Phase 5 — Full 60 fps OpenGL Render (`--full-shutter`) & Automated QA
```bash
# Full 6x subframe shutter blur across every frame (highest motion smoothness)
python skills/os-world-lyric/engine/render.py \
  ./my_song_manifest.json \
  --output ./my_song_os_world.mp4 \
  --width 1080 --height 1080 --fps 60 --full-shutter

# Motion smoothness, 2 fps contact sheet & 10 fps transition micro-strips
python skills/os-world-lyric/engine/qa_tools.py \
  ./my_song_os_world.mp4 \
  --out-dir ./qa_out \
  --intro 0,6 \
  --transition 25,32 \
  --bestpart 46,53.6

# Audio headroom, silence, freeze & shot-length audit
python shared/tools/video_qa.py ./my_song_os_world.mp4
```

---

## 3. Hard QA Acceptance Gates

Do not declare any render complete until **every gate passes**:
1. **Stream Integrity (`ffprobe`):** Exact even dimensions (`1080×1080` default), constant `60/1 fps`, H.264 `yuv420p`, all three BT.709 color tags (`bt709`), AAC stereo `44100 Hz` `~192 kbps`, `0 ms` audio/video duration drift.
2. **Continuous Motion (`qa_tools.py`):** Both **10 fps FULL** and **10 fps CENTER (50%×50%)** `near_static < 1.0%` (showcase achieves **`0.00%` / `0.00%`** and `30 fps FULL mean_jerk = 0.230`).
3. **Continuity & Loudness (`video_qa.py`):** `failed: []` (zero clipping `peak <= -0.5 dB`, `longest_silence_s <= 1.0 s`, `longest_freeze_s <= 2.0 s`, `longest_shot_s <= 12.0 s`).
4. **Visual Inspection:** Directly inspect `preview_sheet.jpg`, `qa_sheet_2fps.jpg`, and all 10 fps micro-strips to verify zero text overflow, zero broken match-cut icons, zero unintended black flashes, and 100% emotional alignment with the song.
5. **Honest Audio Reporting:** AI agents cannot hear audio — always report exact numeric metrics (`peak_db`, `mean_db`, `longest_silence_s`, `end_drift_ms`) and explicitly state that audio was verified numerically.
