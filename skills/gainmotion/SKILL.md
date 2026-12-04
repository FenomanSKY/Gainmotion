---
name: gainmotion
description: Interactive studio launcher and skill router for Gainmotion. Use whenever the user invokes /gainmotion, $gainmotion, or asks to create a motion-graphics, kinetic lyric, 3D kinetic typography sculpture, social-UI portrait edit, or Cobalt Paper-Pop Polaroid preset video without specifying which Gainmotion skill to use. Follows a mandatory 3-step song-first creation workflow — (1) pick category & skill (#01-#07), (2) choose song source (user's own song vs AI-selected song), and (3) adapt visuals to the requested song's lyrics/mood and select the assets to use — before handing off directly to the chosen Gainmotion skill engine.
metadata:
  skill_id: "00"
  author: FenomanSKY
  version: "1.3.0"
  repository: https://github.com/FenomanSKY/Gainmotion
  category: router
---

<!-- [Modified by Gemini - 2026-12-04] Gainmotion Interactive Master Router Skill (/gainmotion) — 3-Step Song-First Creation Flow (Skill -> Song -> Song-Adaptive Assets) -->
# Gainmotion Interactive Studio Launcher (`gainmotion`)

This is the single-command interactive entry point (**`/gainmotion`** / **`$gainmotion`**) for the entire **Gainmotion** video production suite. It guides the user through a crisp **3-step song-first creation flow** so every video's visuals, backgrounds, props, colors, typography, and pacing are tailored to the actual song rather than locked to a static showcase template:

1. **Step 1 — Pick Category & Skill** (`Motion Text` `#01`–`#04`, `#06` vs `Preset Edit` `#05`, `#07+`).
2. **Step 2 — Choose Song Source** (**Use my own song** vs **Let AI choose a fitting song**).
3. **Step 3 — Song-Adaptive Visual Direction & Asset Selection** (determine assets to use and tailor every visual motif to the chosen song's lyrics, emotion, and beat).

> **Language Adaptation Rule:** Always present the interactive questions and explanations in the **user's language** (matching their latest message), while keeping all generated Gainmotion repository code and manifests in English.

> **Skip-If-Specified Rule:** If the user already answered any step in their initial prompt (e.g., already named a skill, pasted a song link, or gave an asset folder), carry those answers forward and ask **only** the remaining steps in order. Never repeat answered questions.

---

## Interactive 3-Step Song-First Workflow (Mandatory)

Use your platform's native multiple-choice UI tool whenever available (`AskUserQuestion` in Claude Code, `ask_question` in Antigravity, or a clean numbered menu in terminal/CLI agents like Codex, Gemini CLI, Cursor, or Hermes).

### Step 1 — Pick Category & Skill First

*(Scan `references/CATALOG_MAP.md` and sibling `skills/*/SKILL.md` so any newly added `#08+` skills appear automatically.)*

#### Question 1A — Pick a Category
1. **Motion Text (`motion-text`)** — Text- & lyric-focused kinetic videos (VSCode code-poetry, macro OLED coding, poetic literary serif spotlight, interactive 10-scene 3D OS worlds, or zero-pause 3D extruded kinetic typography sculptures).
2. **Preset Edit (`preset-edit`)** — Portrait, footage & viral editorial montage presets (phone/social-UI multi-app montages or Y2K Cobalt Paper-Pop & 3D Polaroid gallery edits).

#### Question 1B — Pick the Visual Style / Skill
- **If Category = `Motion Text` (`motion-text`):**
  1. **`#01 motion-text`** — *3D VSCode Kinetic Code-Poetry* (`1080×1920`, `60 fps` CPU): crimson block cursor + ghost trail, 3D pinhole swoop arcs, IntelliSense popup, glass reflection, 3D echo tunnel & bokeh orb.
  2. **`#02 vscode-oled-lyric`** — *Authentic Macro-OLED VS Code Coding* (`1080×1920`, `60/120 fps` CPU): vertical RGB OLED sub-pixel phosphor grid, mirror floor reflection, red squiggles, 3-item IntelliSense, Integrated Terminal outro (Rust / TS / Python / Go).
  3. **`#03 poetic-spotlight-lyric`** — *One-Take Poetic Literary Serif* (`1080×1920`, `60 fps` CPU, zero coding UI): Garamond Regular + Italic, sweeping golden candlelight spotlight, filigree ember hairline, and **21 procedural A24 dark-luxury atmospheric worlds** switching dynamically (`2.5–5.0 s`) to match every lyric shift.
  4. **`#04 os-world-lyric`** — *Interactive 10-Scene 3D OS World* (`1080×1080` or custom, `60 fps` OpenGL 3.3 GPU): 6× full-shutter motion blur flowing across VS Code Dark+, iMessage, Apple Pages + 3D petals, Notes, Spinning Vinyl + 40-bar EQ, Calendar, Control Center dual sliders, Symbolic Poster & Lock Screen.
  5. **`#06 kinetic-3d-sculpture`** — *Zero-Pause One-Take 3D Kinetic Typography Sculpture* (`1920×1080` or custom, `60 fps` OpenGL 3.3 GPU): true SDF + solid triangular extruded 3D text monument, overlapping C² quintic camera across 18 moves (90° rolls, floor-tilt, 180° backside orbit, 3-row echo stacks & Z-fly-through climax), anticipation-overlapped wave reveal, 3D bokeh dust, Cobalt-Blue optical flares & 6× shutter blur.

- **If Category = `Preset Edit` (`preset-edit`):**
  1. **`#05 social-ui-edit`** — *Viral Phone/Social-UI & Portrait Montage* (`1440×1080` 4:3 or custom, `60 fps` OpenGL 3.3 GPU): 11 social/editorial templates driven by 38 frame-sampled curves (`T01–T38`), 2-stage cinema letterbox CD-R, GL-scissored 1-tile Library column reels, GLSL page-peel/iris/warmGrade, native JPG/MP4/WebM support & 4× shutter blur.
  2. **`#07 cobalt-paper-pop`** — *Cobalt Paper-Pop & 3D Polaroid Preset Edit* (`1088×1344` portrait or custom, `60 fps` OpenGL 3.3 GPU): fluid damped-extrema PCHIP camera across 5 seamless acts — circular iris + 3D tilted Spotify lyrics card, kinetic cobalt band + crossing double-helix + calligraphy pill, persistent 3D floating Polaroid gallery + multi-card zoom-out showcase, S-curve spline + 3-layer flicker headline, and giant dual-line pan + halo-free white-on-cobalt rewind inversion (`4× MSAA` + `6×` tent shutter).

---

### Step 2 — Choose Song Source (Before Visual Mood or Assets!)

Do **not** ask about visual mood, background worlds, or media assets until the song is decided. Ask the user how they want to pick the music:

1. **Use my own song** *(Recommended)* — User provides a local audio file path, a YouTube/TikTok link, or a song title & artist (plus optional timestamp range such as `2:13–end` or `chorus`).
2. **Let AI choose a fitting song** — Ask if they want a specific mood/genre/language (or let AI propose 2–3 tracks best suited to the chosen skill's visual rhythm and emotional showcase), then wait for the user's pick before downloading or extracting audio.

**Mandatory Song Analysis Gate (Right After Song Selection):**
- Verify the audio source, trim cleanly around musical/breath boundaries (zero abrupt mid-word cuts and zero trailing digital silence), extract 60 fps RMS + verified word timestamps, and study the **actual lyrics, narrative imagery, emotional shifts, and musical climaxes**.
- Every downstream visual decision in Step 3 MUST be anchored to this song's real meaning and mood.

---

### Step 3 — Song-Adaptive Visual Direction & Asset Selection

> **Universal Song-Adaptation Law (All Skills `#01`–`#07+`):**
> Every Gainmotion skill MUST adapt its backgrounds, props, color mood, code metaphors, UI copy, symbols, and scene pacing strictly to the **requested song's lyrics, situation, condition, and emotional arc**. Never blindly reuse legacy showcase themes (e.g., never put Christmas trees in a non-holiday song, never use heartbreak rain props for an uplifting love song, and never linger passively on one static scene when the lyric mood shifts).

Present **one focused intake pass** tailored to the chosen skill **and** the chosen song to confirm the **assets to use** and creative options:

#### If `#01 motion-text` was selected:
- **Code & Visual Assets (choice):**
  1. **Coding Language:** `TypeScript / JavaScript` *(Recommended)*, `Python`, `Rust`, or `Go` (lyrics transpiled into valid code metaphors matching the song's story).
  2. **Song-Matched Color Theme:** Auto-adapt palette to the song's mood *(Recommended)*, or lock `obsidian_crimson`, `tokyo_midnight`, or `cyber_emerald`.
  3. **Edit Structure:** Full Highlight (`25–45 s`, climax `echo_tunnel + bokeh_orb` & grand pull-back) vs Short Hook (`15–20 s`).

#### If `#02 vscode-oled-lyric` was selected:
- **IDE & Visual Assets (choice):**
  1. **Coding Language:** `Rust` *(Recommended)*, `TypeScript`, `Python`, or `Go` (filename, workspace name, red-squiggle conflict tokens, 3-item IntelliSense choices, and Terminal outro logs all custom-written from the song's lyrics).
  2. **Frame Rate:** `60 fps` *(Recommended)* or `120 fps` ultra-smooth OLED capture.
  3. **Color Theme:** Auto-matched to song (`vscode_neon_dark` vs `tokyo_night_oled`).

#### If `#03 poetic-spotlight-lyric` was selected:
- **Background & World Assets (choice):**
  1. **Dynamic Lyric-Reactive Worlds (`2.5–5.0 s` transitions)** *(Recommended)* — Choreograph rapid, seamless world changes across the **21 built-in A24 dark-luxury worlds** (13 universal lyric worlds + 8 classic cinema worlds) — or author custom procedural worlds if the song calls for unique imagery — so every phrase's situation and emotion gets its own matching world and never lingers too long on one backdrop.
  2. **Minimalist Mood Palette** — Focus on 3–5 cohesive worlds matching one tight atmosphere (e.g., nocturnal rain & sea, golden dawn & lanterns, or winter cinema).
- **Edit Structure:** Full Highlight (`25–50 s` with frosted reflection, 5-layer 3D echo & symmetric finale) vs Short Hook (`15–20 s`).

#### If `#04 os-world-lyric` was selected:
- **OS World Assets (choice):**
  1. **Cover Art & Symbolic Sprites:**
     - **Procedural / AI-crafted song-matched art** *(Recommended — zero external images needed; all 10 OS apps, iMessage copy, Pages stationery, Vinyl cover, Calendar date, Control Center sliders, Symbolic Poster & Lock Screen custom-adapted to the song's lyrics)*
     - **User-supplied custom assets** *(provide album cover PNG/JPG and/or custom sprite overrides for `heart`/symbol, `petal`, `pair`, etc.)*
  2. **Output Canvas:** `1:1` (`1080×1080`, 60 fps) *(Recommended)*, `9:16` (`1080×1920`, 60 fps), or `16:9` (`1920×1080`, 60 fps).

#### If `#05 social-ui-edit` was selected:
- **Visual Media Assets (choice):**
  1. **Asset Source & Mix:**
     - **My own Photos + Short Video Clips (`.jpg/.png` + `.mp4/.webm`)** *(Recommended — richest organic motion with GPU `warm_grade`)*
     - **My own Photos Only (`.jpg/.png/.webp`)** *(Zero blank frames; smooth full-bleed motion on every slot)*
     - **AI-sourced open-licensed (CC-BY) solo portrait/clip media** *(for demo/testing when user does not supply footage)*
  2. **3D Glass Clock Depth Cutout:**
     - **Yes — Layer 3D Glass Clock behind subject** *(provide cutout PNG or generate locally via ORMBG)*
     - **No cutout — Clean foreground glass overlay** *(fastest setup)*
  3. **Preset Length & Aspect Ratio:**
     - Full 2-Cycle Cinema Preset (`ref4-film`, ~30 s) *(Recommended)* / Single-Cycle Short (~15 s) / Custom order.
     - `4:3` (`1440×1080`, 60 fps) *(Recommended)* / `1:1` (`1080×1080`) / `9:16` (`1080×1920`).
  4. **Subject Identity & Song Copy:** Request subject `name`, `@handle`, optional `badge`/`outro_credit` (all in-app lyrics, SMS bubbles, WhatsApp Channel copy, and editorial captions automatically adapt to the chosen song).

#### If `#06 kinetic-3d-sculpture` was selected:
- **3D Sculpture & Optical Assets (choice):**
  1. **3D Layout Style:**
     - **`stacko` — Structured Interlocking 3D Stacko Tower** *(Recommended — neat `90°` orthogonal interlocking blocks forming a compact central tower)*
     - **`open` — Free-Flow / Dynamic Scatter 3D** *(Expressive multi-angle flight across open 3D space with isolated active reading zone)*
  2. **Color Mood & Optical Lens Flare Palette:**
     - **Auto-match palette & flares to the song's emotion** *(Recommended — adapts primary/accent extruded ink, overhead volumetric dome, bokeh dust & optical flare tint to the song)*
     - **Classic Cinema Reference Palette** (`#FFFFFF` white + `#E41026` crimson + `#4F6FFF` cobalt-blue optical flare on `#50565B → #0C1318` dome)
  3. **Output Canvas:** `16:9` (`1920×1080`, 60 fps) *(Recommended cinema widescreen)*, `9:16` (`1080×1920`, Reels/Shorts), or `1:1` (`1080×1080`).
  4. **Typography Font:** Auto-discover bold geometric sans-serif *(Recommended — Poppins Bold / Montserrat Bold / Segoe UI Bold / Helvetica Neue / DejaVu Sans Bold)* or supply a custom `.ttf`/`.otf` font path.

#### If `#07 cobalt-paper-pop` was selected:
- **Polaroid Media, Palette & Canvas Assets (choice):**
  1. **Polaroid Gallery Assets (`polaroid_mode`):**
     - **My own 4–6 Portrait Photos (`.jpg/.png/.webp`)** *(Recommended — automatic upper-center face cover crop, zero stretching/letterbox)*
     - **Procedural Cobalt Editorial Posters (`media_path: null`)** *(Zero external images needed; crisp geometric cobalt/white artwork inside every Polaroid)*
     - **Clean Template Placeholder Slots (`reference_slot`)** *(Matte charcoal `?` slots matching classic Y2K XML template previews)*
  2. **Accent Color Palette:**
     - **Signature Studio Paper & Royal Cobalt (`#FFFFFF` paper + `#4956E2` cobalt)** *(Recommended)*
     - **Song-Matched Custom Accent** *(Adapts `cobalt_light/primary/deep` to match the song's mood while preserving crisp high-key studio paper contrast)*
  3. **Output Canvas & Shutter:** `1088×1344` (~4:5 portrait, `60 fps`, `6×` tent shutter) *(Recommended)*, `1080×1920` (9:16), or `1080×1080` (1:1); optional `--subframes 12` for extra-smooth rewind blur.

---

### Step 4 — Resolve & Execute the Chosen Skill

1. Locate the target skill's `SKILL.md` in priority order:
   - Sibling Gainmotion repo path: `../<chosen-slug>/SKILL.md`
   - Installed user skill folder: `~/.claude/skills/<chosen-slug>/SKILL.md`, `~/.agents/skills/<chosen-slug>/SKILL.md`, or `~/.gemini/config/skills/<chosen-slug>/SKILL.md`
2. **Read the target skill's `SKILL.md` and `references/MOTION_PHYSICS_CHEATSHEET.md` completely** before writing any manifest or rendering.
3. Carry all choices already gathered in Steps 1–3 directly into the target skill's workflow (skip its duplicate Phase 0 questions).
4. Follow the target skill's mandatory **Preview Stills Inspection → Full 60 fps BT.709 Render → Visual + Automated QA (`qa_tools.py` + `video_qa.py`)** gates before presenting the finished video.

---

## Reference Catalog

See [`references/CATALOG_MAP.md`](references/CATALOG_MAP.md) for the complete self-contained capability matrix of every Gainmotion skill across both categories.
