---
name: vscode-oled-lyric
description: Create 60 fps or 120 fps vertical (1080x1920, BT.709) authentic VS Code 3D macro-OLED kinetic lyric videos with vertical RGB sub-pixel phosphor stripes, active-line vertical mirror floor reflection, glowing color-reactive caret, red squiggly underlines, 3-item IntelliSense autocomplete dropdown, stanza pull-back overview, and Integrated Terminal outro using the portable Gainmotion Python + OpenCV AVX2 + Pillow + FFmpeg engine. Use whenever the user asks for an authentic VS Code coding lyric video, macro OLED screen code animation, IDE terminal outro lyric edit, or to customize Gainmotion Skill #02.
metadata:
  skill_id: "02"
  author: FenomanSKY
  version: "1.0.0"
  repository: https://github.com/FenomanSKY/Gainmotion
  category: motion-text
---

<!-- [Modified by Gemini - 2026-12-03] Gainmotion Skill #02 — Portable Multi-Agent Contract -->
# Skill #02 — VS Code OLED Lyric (`vscode-oled-lyric`)

This skill produces authentic **3D macro-OLED VS Code kinetic lyric videos** (`1080×1920`, `60` or `120 fps`, H.264 `yuv420p` BT.709) from any song excerpt and JSON manifest — **100% code-driven** with zero paid GUI editors, zero browser crashes, and zero dead center frames.

---

## Mandatory Reading Order (Read Before Generating)

Read files relative to this skill folder (`skills/vscode-oled-lyric/`):

1. **This file (`SKILL.md`)** — End-to-end 5-phase production workflow, lyric-to-code transpilation rules, 6 micro-IDE reactive events, and hard QA gates.
2. **`references/MOTION_PHYSICS_CHEATSHEET.md`** — Self-contained Additive Keyframe Overlapping camera physics and anti-static QA rules (for standalone `npx skills` installs).
3. **`DEPENDENCIES_AND_STACK.md`** — Full rendering stack, cross-platform font auto-discovery, and supporting skills inventory.
4. **`FRAME_BY_FRAME_ANALYSIS.md`** — Measured HEX syntax palettes, OLED sub-pixel geometry, active-line mirror reflection math, and 3D pinhole camera choreography.
5. *(When installed as full Gainmotion repo or Claude Code plugin)* **`../../shared/reference-skills/kinetic-mograph-master/SKILL.md`** — Deep-dive Alight Motion bezier physics and anti-cheat QA guidelines.

---

## 1. Visual & Optical Identity (Hard Standards)

- **Format:** `1080×1920` (9:16 vertical), constant `60.00 fps` (or `120.00 fps`), H.264 `yuv420p`, full **BT.709** color tags (`colorspace`, `color_primaries`, `color_trc`, `tv` range), AAC `192k` `48 kHz` audio limited with `alimiter=limit=0.76:level=disabled` (`peak <= -0.5 dB`).
- **Authentic VS Code Window Chrome:**
  - Title Bar with Command Center pill (`<filename> — <WORKSPACE>`) + macOS-style traffic dots.
  - Tab Bar with colored language accent bar, language badge (`RS`, `TS`, `PY`, `GO`), active filename, golden unsaved dirty dot (`●`), and dimmed secondary tab.
  - Breadcrumbs Bar (`WORKSPACE › folder › filename › [fn] function_name`).
  - Gutter with zero-padded line numbers (`01`..`09`, `10`+), vertical green Git added-line diff bar, and subtle vertical indent guides.
- **Default Theme (`vscode_neon_dark`) + Alternative (`tokyo_night_oled`):**
  - True OLED void outer backdrop `#000000`, editor canvas `#04070C`, active-line dark glass band `#0B1520` with `1 px` slate hairlines (`#24384E`).
  - Neon syntax tokens: `keyword` `#9C6CFF`, `type` `#20DEBC`, `function` `#36C6F8`, `string` `#2CD4F6`, `property` `#E8921E`, `method` `#F2C416`, `error` `#F4344A`, `operator` `#7A84E8`, `punctuation` `#DAAA22`, plus 3-tier bracket-pair colorizer (`#EEBC16`, `#9C6CFF`, `#34CEF8`).
- **Macro-OLED Optical Surface:**
  - **Surface-Bound Vertical RGB Sub-Pixel Phosphor Matrix:** Modulates texture space *before* 3D perspective warping so vertical RGB stripes look crisp and authentic during macro close-ups (`macro_factor -> 1.0`) and fade naturally during pull-backs with zero moire.
  - **Active-Line Vertical Mirror Floor Reflection:** Real-time vertically flipped (`scaleY(-1)`), vertically compressed (`0.72×`), soft-blurred (`sigma 1.7`) reflection directly below the active-line hairline, fading smoothly to `#000000`.
  - **Color-Reactive Luminous Vertical Caret (`|`) + White-Hot Glyph Flash:** Caret core and precomputed radial halo shift tint dynamically with the active token (`cyan` / `gold` / `violet` / `crimson` on danger tokens), paired with a `160 ms` white-hot ignition flash on each newly typed character.
  - **Analytical Tilted-Plane Shallow Depth-of-Field (DOF) + Two-Scale Neon Bloom:** Exact depth `Z(x,y)` derived from `H_inv` drives a 3-tier bokeh pyramid (`cv2.blendLinear`), followed by tight + wide optical halation, subtle macro lens chromatic aberration, and a dark-room OLED vignette.

---

## 2. Lyric-to-Code Transpilation Grammar

Transform sung lyrics into idiomatic, readable code (`rust`, `typescript`, `python`, or `go`) while keeping **1:1 left-to-right vocal reading order**:

1. **Function Wrapper Narrative:** Line 1 (`preset: true`) opens the song's function signature (e.g., `fn shape_of_my_heart() -> Truth {`), stanzas fill the function body, and the final typed line closes the block (`}`) right before the Integrated Terminal outro.
2. **Left-to-Right Vocal Order:** Never invert spoken phrasing just to satisfy rigid compiler idioms. Use fluent method chains (`object.verb(arg).next()`) or path expressions (`namespace::noun`) so every syllable reveals naturally left-to-right as it is sung.
3. **Breath-Paced Line Lengths (`18–34` chars):** Split long lyrical sentences into 2 indented lines of 3–5 words each so macro close-ups remain large, punchy, and legible on 9:16 mobile screens.
4. **6 Data-Driven Micro-IDE Narrative Events:**
   - **Auto-Closing Brackets & Quotes:** Automatically detected on every `(...)` and `"..."` pair — dimmed closing glyph appears right of the caret while typing inside and flashes an amber bracket-match highlight box when closed.
   - **Red Squiggly Error Underline (`squiggles`):** Crimson zigzag error wave under emotionally painful, conflicted, or dangerous tokens (paired with `"kind": "error"` and `"caret_mood": "error"`).
   - **3-Item IntelliSense Autocomplete Dropdown (`intellisense`):** Dark glass completion card triggered at a dot `.` on moments of choice or confession, with 3 contrasting candidates (`[■]` primary, red `[■]` emotional opposite, `[f]` fallback), animated selection hover switch, and right-aligned return-type hints.
   - **Symbol Occurrence Highlight (`symbol_highlights`):** Translucent cyan boxes illuminating repeated motif identifiers across lines.
   - **Inlay Hint Ghost Pill (`inlay_hint`):** Subtle rounded inline hint pill revealing unspoken subtext at the end of a key line.
   - **Integrated Terminal Outro (`terminal` + `terminal_outro`):** Camera smoothly pulls back from closing `}` to reveal the full bottom VS Code panel (`PROBLEMS  OUTPUT  TERMINAL  DEBUG CONSOLE`) streaming 3–5 poetic execution log lines (`info`, `warn`, `error`, `ok`) before fading cleanly to black.

---

## 3. Five-Phase Execution Workflow

Run all engine commands from `engine/` inside this skill folder (`skills/vscode-oled-lyric/engine/`).

### Phase 0 — Song-First Interactive Intake *(When Invoked Directly Without Full Details)*
If the user invokes `/vscode-oled-lyric` (or `$vscode-oled-lyric`) directly without already supplying their song and asset choices (and did not come through `/gainmotion`), run **two quick sequential steps** in the user's language (using `AskUserQuestion` / `ask_question` or a numbered menu; skip anything already answered):
1. **Song Source First:** Ask whether to **use their own song** *(local audio path, YouTube/TikTok link, or song title + optional timestamp segment)* or **let AI choose a fitting song** *(AI proposes 2–3 tracks suited to macro-OLED VS Code lyric storytelling and waits for approval)*. Analyze the song's lyrics, conflict/climax words, and tempo before authoring IDE details.
2. **Song-Adaptive IDE Assets & Options Second:** Confirm the assets and coding direction tailored strictly to the requested song:
   - **Coding Language:** `Rust` *(Recommended)*, `TypeScript`, `Python`, or `Go` — adapt filename, workspace name, red-squiggle words, 3-item IntelliSense candidates, and Integrated Terminal outro logs directly to the song's lyrics and mood.
   - **Target Frame Rate:** `60 fps` *(Recommended)* or `120 fps` ultra-smooth OLED capture.
   - **Theme:** Auto-matched to the song (`vscode_neon_dark` vs `tokyo_night_oled`).

### Phase 1 — Verify Environment & Engine Genericity
```bash
pip install -r engine/requirements.txt
python engine/test_engine.py
```
Must print `ALL ENGINE UNIT & SMOKE TESTS PASSED!` before starting a new song.

### Phase 2 — Extract Audio RMS & Word Timestamps
Trim the target song highlight (typically 25–45 s around the chorus or Most Replayed peak), then extract 60 fps RMS and word timestamps:
```bash
# When full Gainmotion repo or Claude Code plugin is installed:
python ../../shared/tools/extract_audio_features.py \
  --audio ./my_song_clip.wav \
  --out-rms ./my_song_rms_60fps.json \
  --out-words ./my_song_words.json \
  --whisper-model small
```
*(Always cross-check Whisper timestamps against the verified official lyrics and refine any slipped boundaries before authoring the manifest.)*

### Phase 3 — Author the Song Manifest JSON
1. Copy `engine/songs/template_song.json` to `engine/songs/<song_slug>.json` (study `engine/songs/shape_of_my_heart.json` as the full production reference).
2. Use **relative paths** for `meta.audio_path` and `meta.rms_path` (or inline `meta.rms_60fps`). Never hardcode personal absolute paths.
3. Omit `meta.font_path` and `meta.ui_font_path` unless overriding with a bundled font; `editor_canvas.py` automatically discovers system monospace and UI fonts across Windows, macOS, and Linux.
4. Schedule 1–2 `stanza_pullback` camera events between sections, 1 `intellisense` popup at a meaningful dot-chain choice, `squiggles` on emotional tension lines, and a `terminal_outro` event covering the final 2–4 seconds.

### Phase 4 — Preview Stills First (Mandatory Gate Before Full Render)
Always render key moments first (`~1–2 s` total) and inspect every PNG visually:
```bash
python engine/renderer.py \
  --config engine/songs/<song_slug>.json \
  --preview-times 0.3,2.4,14.8,17.95,20.88,40.5 \
  --preview-dir ./tmp_previews
```
Verify:
- Crisp active-line reflection directly below the hairline with zero overlap.
- All 3 IntelliSense items and right-aligned type hints fit cleanly inside the frame.
- Stanza pull-back and Integrated Terminal outro stay well-framed with clean legibility.

### Phase 5 — Full 60 fps (or 120 fps) Render & Mandatory QA Audit
```bash
# Full 1080x1920 60 fps BT.709 render (set --fps 120 for 120 fps output)
python engine/renderer.py \
  --config engine/songs/<song_slug>.json \
  --output ./<song_slug>_60fps.mp4 \
  --width 1080 --height 1920 --fps 60 --workers 4

# Generate 2 fps contact sheet, 10 fps micro-strips, and FULL+CENTER motion metrics
python engine/qa_tools.py ./<song_slug>_60fps.mp4 --outdir ./qa_out

# Audit loudness, silence, stillness, and cut continuity (full repo / plugin)
python ../../shared/tools/video_qa.py ./<song_slug>_60fps.mp4
```

---

## 4. Hard QA Acceptance Checklist (Do Not Ship Until All Pass)

- [ ] `ffprobe` confirms `1080×1920`, constant `60/1` (or `120/1`) fps, `yuv420p`, `bt709` color space/primaries/transfer, and exact video/audio duration match (`0 ms` sync drift).
- [ ] `video_qa.py` returns `"failed": []` (audio peak `<= -0.5 dB`, longest silence `<= 1.0 s`, longest frozen segment `<= 2.0 s`, longest shot `<= 12.0 s`).
- [ ] `10 fps CENTER (50%×50%) near_static < 1.0%` (target `0.00%`).
- [ ] Zero unintended black flashes across the active timeline.
- [ ] Audio disclosure: always state explicitly that audio metrics were verified numerically (`video_qa.py` / `ffprobe`), as AI agents cannot listen to audio.
- [ ] Visual inspection of `qa_sheet_2fps.jpg` and all three 10 fps micro-strips confirms clean OLED sub-pixel texture, intact IntelliSense framing, sharp syntax contrast, and centered Terminal outro.
- [ ] Clean up temporary preview/QA directories before committing.
