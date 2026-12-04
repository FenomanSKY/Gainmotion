---
name: gainmotion
description: Interactive studio launcher and skill router for Gainmotion. Use whenever the user invokes /gainmotion, $gainmotion, or asks to create a motion-graphics, kinetic lyric, or social-UI portrait edit video without specifying which Gainmotion skill to use. Guides the user through an interactive category picker (Motion Text vs Preset Edit), style selector (#01-#05), and quick customization intake before handing off directly to the selected Gainmotion skill engine.
metadata:
  skill_id: "00"
  author: FenomanSKY
  version: "1.0.0"
  repository: https://github.com/FenomanSKY/Gainmotion
  category: router
---

<!-- [Modified by Gemini - 2026-12-04] Gainmotion Interactive Master Router Skill (/gainmotion) -->
# Gainmotion Interactive Studio Launcher (`gainmotion`)

This is the single-command interactive entry point (**`/gainmotion`** / **`$gainmotion`**) for the entire **Gainmotion** video production suite. When invoked, it interviews the user with crisp, clickable choices to select the **category**, **visual style / preset**, and **edit options**, then seamlessly loads and runs the matching Gainmotion skill (`skills/<slug>/SKILL.md`).

> **Language Adaptation Rule:** Always present the interactive questions and explanations in the **user's language** (matching their latest message), while keeping all generated Gainmotion repository code and manifests in English.

---

## Interactive Routing Workflow (Mandatory)

> **Skip-If-Specified Rule:** If the user already specified both the style/skill and key options in their initial prompt, skip the answered questions and ask only what is still missing. Otherwise, run Steps 1–3 cleanly without overwhelming the user.

### Step 1 — Present the Category & Style Picker

Use your platform's native multiple-choice UI tool whenever available (`AskUserQuestion` in Claude Code, `ask_question` in Antigravity, or a clean numbered menu in terminal/CLI agents like Codex, Gemini CLI, Cursor, or Hermes).

#### Question 1 — Pick a Category
Ask which type of edit the user wants to make:
1. **Motion Text (`motion-text`)** — Text- & lyric-focused kinetic videos (VSCode code-poetry, macro OLED coding, poetic literary serif spotlight, or interactive 10-scene 3D OS worlds).
2. **Preset Edit (`preset-edit`)** — Portrait, footage & viral social-UI montage presets (iOS SMS, 3D Glass Clock with cutout, 2-stage Cinema Letterbox CD-R, IG Carousel, WhatsApp Dark Status, 3×3 Library column reels, and full-bleed Color/B&W editorial finales).

#### Question 2 — Pick the Visual Style / Preset
*(If the agent supports multi-question forms, you may either ask Step 1 first then Step 2 dynamically, or check `references/CATALOG_MAP.md` and scan sibling `skills/*/SKILL.md` so any newly added `#06+` skills appear automatically.)*

- **If Category = `Motion Text` (`motion-text`):**
  1. **`#01 motion-text`** — *3D VSCode Kinetic Code-Poetry* (`1080×1920`, `60 fps` CPU): crimson block cursor + ghost trail, 3D pinhole swoop arcs, IntelliSense popup, 3D echo tunnel & bokeh orb.
  2. **`#02 vscode-oled-lyric`** — *Authentic Macro-OLED VS Code Coding* (`1080×1920`, `60/120 fps` CPU): vertical RGB OLED sub-pixel phosphor grid, mirror floor reflection, red squiggles, 3-item IntelliSense, Integrated Terminal outro (Rust / TS / Python / Go).
  3. **`#03 poetic-spotlight-lyric`** — *One-Take Poetic Literary Serif* (`1080×1920`, `60 fps` CPU, zero coding UI): Garamond Regular + Italic, sweeping golden candlelight spotlight, filigree ember hairline, 8 A24 dark-luxury atmospheric bokeh worlds.
  4. **`#04 os-world-lyric`** — *Interactive 10-Scene 3D OS World* (`1080×1080` or custom, `60 fps` OpenGL 3.3 GPU): 6× full-shutter motion blur flowing across VS Code Dark+, iMessage, Apple Pages + 3D petals, Notes, Spinning Vinyl + 40-bar EQ, Calendar, Control Center dual sliders, Kintsugi Poster & `11:11` Lock Screen.

- **If Category = `Preset Edit` (`preset-edit`):**
  1. **`#05 social-ui-edit`** — *Viral Phone/Social-UI & Portrait Montage* (`1440×1080` 4:3 or custom, `60 fps` OpenGL 3.3 GPU): 11 social/editorial templates driven by 38 frame-sampled curves (`T01–T38`), 2-stage cinema letterbox CD-R, GL-scissored 1-tile Library column reels, GLSL page-peel/iris/warmGrade, native JPG/MP4/WebM support & 4× shutter blur.

---

### Step 2 — Collect Quick Edit Options (Single Focused Pass)

Once the user selects a style, ask **one compact pass** of customization choices tailored to that category:

#### If `Motion Text` (`#01`–`#04`) was selected:
- **Edit Configuration (choice):**
  - *Full Showcase Structure* (recommended — default duration, full climax effects & outro)
  - *Short Hook / Reel Cut* (`15–20 s`, tight intro → climax)
  - *Custom Timing & Effects* (user dictates exact timestamps & visual motifs)
- **Visual Mood / Language (when relevant):**
  - `#01` / `#02`: Coding language (`JavaScript/TypeScript`, `Rust`, `Python`, `Go`) + color theme.
  - `#03`: Atmospheric world mood (warm golden winter cinema, moody midnight rain, custom palette).
  - `#04`: Semantic emotional arc (romantic/warm healing, nostalgic, energetic, custom cover/sprite swaps).
- **Required Assets to Request in Plain Text:** Audio file path (or song + timestamp segment) and lyrics text (if not transcribing via Whisper).

#### If `Preset Edit` (`#05 social-ui-edit`) was selected:
- **Preset Structure (choice):**
  1. **Full 2-Cycle Cinema Preset (`ref4-film`, ~30 s)** *(Recommended)* — All 18 shots across 2 cycles, 38 measured transition curves, 2-stage `50/116 px` cinema letterbox on CD-R, 4 isolated 1-tile Library column reels, and full-bleed B&W finale.
  2. **Single-Cycle Short Preset (~15 s)** — Compact 1-cycle arc (SMS → Glass Clock → Cinema CD-R → Collage → IG Feed → WhatsApp Status → Story → Library Reel → Full-Bleed B&W Finale).
  3. **Custom Scene Order (`manual` / base)** — Pick and reorder specific templates from the 11 available layouts.
- **Media Type (choice):**
  1. **Photos + Short Video Clips (`.jpg/.png` + `.mp4/.webm`)** *(Recommended — richest organic motion with GPU `warm_grade`)*
  2. **Photos Only (`.jpg/.png/.webp`)** *(Zero blank frames; smooth full-bleed motion on every slot)*
- **3D Glass Clock Depth Cutout (choice):**
  1. **Yes — Layer 3D Glass Clock behind subject** *(provide cutout PNG or generate locally with ORMBG)*
  2. **No cutout — Clean foreground glass overlay** *(fastest setup)*
- **Aspect Ratio (choice):**
  1. **4:3 (`1440×1080`, 60 fps)** *(Recommended — authentic Ref #4 canvas)*
  2. **1:1 (`1080×1080`, 60 fps)** or **9:16 (`1080×1920`, 60 fps)**
- **Required Assets to Request in Plain Text:** Folder path containing subject photos/clips, audio file path, and subject identity (`name`, `@handle`, song title/artist).

---

### Step 3 — Resolve & Execute the Chosen Skill

1. Locate the target skill's `SKILL.md` in priority order:
   - Sibling Gainmotion repo path: `../<chosen-slug>/SKILL.md`
   - Installed user skill folder: `~/.claude/skills/<chosen-slug>/SKILL.md`, `~/.agents/skills/<chosen-slug>/SKILL.md`, or `~/.gemini/config/skills/<chosen-slug>/SKILL.md`
2. **Read the target skill's `SKILL.md` and `references/MOTION_PHYSICS_CHEATSHEET.md` completely** before generating any manifest or render.
3. Carry all choices already gathered in Steps 1–2 directly into the target skill's workflow (do **not** repeat questions the user already answered!).
4. Follow the target skill's mandatory **Preview Inspection → Full 60 fps BT.709 Render → Visual + Automated QA (`qa_tools.py` + `video_qa.py`)** gates before presenting the finished video.

---

## Reference Catalog

See [`references/CATALOG_MAP.md`](references/CATALOG_MAP.md) for the complete self-contained capability matrix of every Gainmotion skill across both categories.
