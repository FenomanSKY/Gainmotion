---
name: motion-text
description: Create 60 fps vertical (1080x1920, BT.709) VSCode-style 3D kinetic lyric and code-poetry videos using the portable Gainmotion Python 3D Pinhole + OpenCV + NumPy Float32 Bloom + FFmpeg engine. Use whenever the user asks to make a motion text or code-lyric video, animate song lyrics as VSCode code, build 3D kinetic typography with a glowing block cursor, or customize the Gainmotion Skill #01 engine.
metadata:
  skill_id: "01"
  author: FenomanSKY
  version: "1.0.0"
  repository: https://github.com/FenomanSKY/Gainmotion
  category: motion-text
---

<!-- [Modified by Gemini - 2026-12-02] Gainmotion Skill #01 — Portable Multi-Agent Contract -->
# Skill #01 — Motion Text (`motion-text`)

This skill produces commercial-grade **VSCode-style 3D kinetic lyric videos** (`1080×1920`, `60.00 fps`, H.264 `yuv420p` BT.709) from any song clip and JSON manifest — completely code-driven with **zero paid GUI editors** and **zero static dead frames**.

---

## Mandatory Reading Order (Read Before Generating)

Read files relative to this skill folder (`skills/motion-text/`):

1. **This file (`SKILL.md`)** — End-to-end 5-phase production workflow, grammar, effects, and QA gates.
2. **`references/MOTION_PHYSICS_CHEATSHEET.md`** — Core Additive Keyframe Overlapping camera physics and anti-static rules (self-contained for standalone `npx skills` installs).
3. **`DEPENDENCIES_AND_STACK.md`** — Full rendering stack, cross-platform font discovery, and supporting skill links.
4. **`FRAME_BY_FRAME_ANALYSIS.md`** — Measured HEX palettes, typographic scale, optical bloom layers, and camera kinematics from reference dissection.
5. *(When installed as full Gainmotion repo or Claude Code plugin)* **`../../shared/reference-skills/kinetic-mograph-master/SKILL.md`** — Deep-dive Alight Motion curve theory and anti-cheat QA guidelines.

---

## 1. Visual & Motion Identity (Hard Standards)

- **Format:** `1080×1920` (9:16 vertical), constant `60.00 fps`, H.264 High L4.2 `yuv420p`, full **BT.709** VUI tags (`color_space`, `color_transfer`, `color_primaries`).
- **Default Theme (`obsidian_crimson`):**
  - Void obsidian backdrop: `#010101` with radial warm vignette `#28130F` → `#5C2412` on climaxes/outros.
  - Keywords / emotional tension (`if`, `while`, `return`, `===`, `break`): `#FF2420` (crimson).
  - Strings / key action verbs / warmth (`"about you"`, `miss`, `think`): `#EEBA6B` (warm amber-gold).
  - Reflective properties / memories / comments (`heart`, `something`, `// ...`): `#8BB2D7` (ice blue).
  - Persona identifiers & punctuation (`I`, `you`, `()`, `{}`, `.`, `;`): `#CED1D7` (silver-white).
  - Gutter line numbers (`01`, `02`, ...): `#555862`.
  - Built-in alternative themes in `engine/engine/theme.py`: `tokyo_midnight` and `cyber_emerald`.
- **Crimson Block Cursor (`#FF2420`):** Width `0.52×` char width, `+0.22×` char gap, 6-frame decaying ghost trail during movement, soft breathing opacity pulse (`0.72 ↔ 1.0`) during vocal holds — never harsh mechanical blinking.
- **Continuous 3D Camera Motion:** Spring-damped horizontal tracking (`3.1×–3.3×` macro scale) + dynamic `rotateX/Y/Z` tilt + diagonal **Carriage-Return Swoop Arc** between lines + constant subtle micro-drift so **`CENTER near_static < 1.0%`** (target `0.00%`).
- **Optical Polish:** 3.5× supersampled FreeType glyphs, 3-level Depth-of-Field dimming on inactive lines, dual-pass Float32 optical bloom + warm phosphor halation, velocity-driven directional motion blur (`> 920 px/s` threshold so normal typing stays razor-crisp), and 1:1 native film grain (`1.65`) to eliminate dark banding.

---

## 2. Code-Poetry Grammar (Converting Lyrics into Poetic Code)

Convert spoken/sung lyrics into syntactically valid, emotionally expressive JavaScript/TypeScript:

1. **Valid Code Blocks:** Use real control structures (`if (...) { ... }`, `while (...)`, `const`, `return`, `// comment`, method calls `subject.verb(object)`), consistent 4-space indentation, and intentional blank lines for emotional pauses.
2. **Concise Line Width (`22–44` chars):** Long enough for graceful horizontal camera tracking, short enough for the entire poem to fit cleanly inside `1080×1920` with ~10% horizontal margins during the Grand Pull-Back outro.
3. **Word-Synced Character Typing:** Map every lyric word to its exact `[start, end]` seconds from the audio track (`words` array in JSON). Syntax punctuation (`(`, `)`, `{`, `}`, `;`, `.`, `//`) types rapidly in vocal breath gaps.
4. **Dramatic Effect Mapping (6 Built-In Effects):**
   - `autocomplete`: VSCode IntelliSense popup with 2 poetic candidates on moments of hesitation, memory lookup, or confession.
   - `reflection`: Glass mirror line + real-time vertically flipped fading reflection (`gap_ratio >= 2.08` to avoid descender collisions) on longing or nostalgic phrases.
   - `echo_tunnel`: 24–28 receding 3D perspective echo layers on repeating vocal hooks or harmonic swells.
   - `bokeh_orb`: RMS-reactive golden-core bokeh orb (`#FFCA65`) with volumetric orange-red halo and horizontal anamorphic streak paired with `echo_tunnel` on the musical peak.
   - `dramatic_snap`: Controlled momentary blackout before the final closing statement for high-contrast punctuation.
   - `overview_outro`: Grand pull-back (`3.2× → 1.0×`), full DOF reveal across all lines, warm ambient wash, gentle slow drift, and smooth fade-out.

---

## 3. Five-Phase Execution Workflow

All engine commands run from `engine/` inside this skill folder (`skills/motion-text/engine/`).

### Phase 0 — Song-First Interactive Intake *(When Invoked Directly Without Full Details)*
If the user invokes `/motion-text` (or `$motion-text`) directly without already supplying their song and asset choices (and did not come through `/gainmotion`), run **two quick sequential steps** in the user's language (using `AskUserQuestion` / `ask_question` or a numbered menu; skip anything already answered):
1. **Song Source First:** Ask whether to **use their own song** *(local audio path, YouTube/TikTok link, or song title + optional timestamp segment)* or **let AI choose a fitting song** *(AI proposes 2–3 tracks matching VSCode 3D kinetic code-poetry and waits for approval)*. Analyze the chosen song's lyrics, emotional arc, and vocal peaks before choosing visual motifs.
2. **Song-Adaptive Assets & Options Second:** Confirm the assets and creative direction tailored strictly to the requested song:
   - **Code Language:** `TypeScript / JavaScript` *(Recommended)*, `Python`, `Rust`, or `Go` — transpile the song's real lyrics into matching poetic code metaphors.
   - **Color Theme:** Auto-adapt palette to the song's emotion *(Recommended)*, or pick `obsidian_crimson`, `tokyo_midnight`, or `cyber_emerald`.
   - **Structure & Effects:** Full Highlight (`25–45 s`, with `autocomplete` / `reflection` / `echo_tunnel` + `bokeh_orb` aligned to this song's climax) vs Short Hook (`15–20 s`).

### Phase 1 — Verify Environment & Engine Portability
```bash
pip install -r engine/requirements.txt
python engine/test_engine.py
```
Must print `ALL ENGINE GENERICITY TESTS PASSED!` before starting production.

### Phase 2 — Prepare Audio Clip, 60 fps RMS & Word Timestamps
Trim the song to the target 20–40 second highlight (e.g., chorus or Most Replayed peak), then extract the 60 fps RMS JSON and optional word-level timestamps:
```bash
# If full repo / Claude plugin is available:
python ../../shared/tools/extract_audio_features.py \
  --audio ./song_clip.wav \
  --out-rms ./song_rms_60fps.json \
  --out-words ./song_words.json \
  --whisper-model small
```
*(Always review Whisper output against the real lyrics and correct any misheard words or clipped timestamps before authoring the manifest.)*

### Phase 3 — Author the Song Manifest JSON
1. Copy `engine/songs/template_song.json` to `engine/songs/<song_slug>.json` (study `engine/songs/about_you.json` as the production reference).
2. Use **relative paths** for `audio_path` and `rms_path` — never hardcode user home directories.
3. Leave `font_path` empty (`null` or omitted) so `engine/engine/schema.py` auto-selects the best monospace font across Windows, macOS, and Linux (`CascadiaMono` / `JetBrainsMono` / `FiraCode` / `DejaVuSansMono`).
4. Place 1–3 special effects (`autocomplete`, `reflection`, `echo_tunnel` + `bokeh_orb`, `dramatic_snap`, `overview_outro`) aligned strictly to vocal timestamps and RMS peaks.

### Phase 4 — Preview Stills First (Mandatory Gate Before Full Render)
Never jump straight into rendering 1,700+ frames without checking key moments first:
```bash
python engine/render.py \
  --song engine/songs/<song_slug>.json \
  --preview 2.0 5.0 12.5 22.0 27.5 \
  --out ./tmp_previews
```
Visually inspect every preview PNG:
- Zero clipped text or popup borders at left/right edges.
- Clean descender clearance above glass reflection horizon (`gap_ratio >= 2.08`).
- Rich golden bokeh core (not clipped white) with dark obsidian corners.
- Full code block comfortably centered in the overview pull-back.

### Phase 5 — Full 60 fps Render & Mandatory QA Audit
```bash
# Full 1080x1920 60 fps BT.709 render
python engine/render.py \
  --song engine/songs/<song_slug>.json \
  --out ./<song_slug>_60fps.mp4

# Generate 2 fps contact sheet, 10 fps micro-strips, ffprobe & motion metrics
python engine/qa_tools.py ./<song_slug>_60fps.mp4 --outdir ./qa_out

# Optional audio/continuity gate (when full repo / plugin is available)
python ../../shared/tools/video_qa.py ./<song_slug>_60fps.mp4
```

---

## 4. Hard QA Acceptance Checklist (Do Not Ship Until All Pass)

- [ ] `ffprobe` confirms `1080×1920`, `60/1` constant fps, `yuv420p`, `bt709` color space/transfer/primaries, and exact video/audio duration match.
- [ ] `10 fps CENTER (50%×50%) near_static < 1.0%` (target `0.00%`).
- [ ] `30 fps CENTER mean_jerk <= 1.0` (smooth continuous velocity without stutter).
- [ ] Audio peak `<= -0.5 dB` (no clipping), verified numerically — always disclose that audio was verified numerically since AI agents cannot listen to audio.
- [ ] Visual inspection of `qa_sheet_2fps.jpg` and 10 fps transition strips confirms zero unintended black flashes, zero NaN artifacts, zero clipped popups, and crisp typography.
- [ ] Clean up temporary preview folders before committing.
