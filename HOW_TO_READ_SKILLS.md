<!-- [Modified by Gemini - 2026-12-08] Skill Reading Reference Guide for Humans and AI Agents (Motion Text, Preset Edit & Product Launch Categories, #01–#12) -->
# How to Read Gainmotion Skills (`HOW_TO_READ_SKILLS.md`)

This guide explains **how to read, combine, and execute** every skill inside **Gainmotion** across its three top-level categories so both human creators and AI agents (**Claude Code**, **Codex**, **Cursor**, **Gemini**, **OpenCode**, **Hermes**) consistently produce studio-grade motion graphics, viral preset edits, and SaaS product launch commercials rather than stiff, slide-like animations.

---

## 1. Three Skill Categories in Gainmotion

| Category (`metadata.category`) | Focus | Included Skills | Primary Input |
| :--- | :--- | :--- | :--- |
| **Category 1 — Motion Text (`motion-text`)** | Text- & lyric-driven kinetic video engines (IDE code-poetry, OLED macro coding, literary spotlight cinema, interactive 3D OS worlds, zero-pause 3D kinetic typography sculptures, auto-theme 7-act theatrical editorial loops, 12-world desktop/vector-atlas/living-broadsheet films, 35mm darkroom noir halation real-cinema lyric films) | `#01 motion-text`, `#02 vscode-oled-lyric`, `#03 poetic-spotlight-lyric`, `#04 os-world-lyric`, `#06 kinetic-3d-sculpture`, `#09 editorial-loop-lyric`, `#10 desktop-atlas-lyric`, `#11 noir-halation-lyric` | Audio excerpt + word-level lyrics JSON (+ optional real cinema footage/photos for `#11`) |
| **Category 2 — Preset Edit (`preset-edit`)** | Portrait, footage, scrapbook voyage & social-UI montage edit presets driven by smooth curves and 3D GPU choreography | `#05 social-ui-edit`, `#07 cobalt-paper-pop`, `#12 scrapbook-voyage-edit` | Subject photos &/or short video clips + optional cutout PNG (+ bundled default soundtrack for `#12` or custom audio/lyrics JSON) |
| **Category 3 — Product Launch (`product-launch`)** | Commercial SaaS, app & startup launch films combining minimalist editorial UI choreography, interactive maps, Bezier app trails, 3D phone mockups, pastel benefit cards, and tactile brand lockups | `#08 saas-product-launch` | Product narrative + brand manifest JSON + optional logo PNG + voiceover/ambient audio |

*(All skills live in a flat `skills/<slug>/SKILL.md` directory so `agentskills.io`, Claude Code plugins, and `npx skills add` work seamlessly; `scripts/install.py --category motion-text|preset-edit|product-launch` filters automatically via `metadata.category`.)*

---

## 2. Anatomy of a Gainmotion Skill

Every numbered skill in `skills/<slug>/` separates **creative grammar**, **motion physics**, **code execution**, and **measurable visual proof** into predictable files:

| File | Primary Reader | What It Gives You |
| :--- | :--- | :--- |
| **`README.md`** | Human | High-level summary: Skill ID (`#01`–`#12`), Category, Contents, Output specs, Purpose, Showcase gallery, and Quick Start. |
| **`SKILL.md`** | AI Agent | The executable contract (`agentskills.io` standard): trigger description, `metadata.category`, step-by-step workflow, parameter rules, and hard QA gates. |
| **`references/MOTION_PHYSICS_CHEATSHEET.md`** | AI Agent (standalone) | Concise camera/curve physics & anti-static/anti-jitter rules bundled directly inside the skill folder so `npx skills add` installs work self-contained. |
| **`DEPENDENCIES_AND_STACK.md`** | Human & Agent | Exact rendering platform/engine (CPU OpenCV or OpenGL 3.3 GPU), Python/CLI dependencies, font discovery rules, and supporting tools. |
| **`FRAME_BY_FRAME_ANALYSIS.md`** | Motion Designer & Agent | Measured ground truth from reference dissection: exact HEX palettes, typographic ratios, camera kinematics, and transition curves. |
| **`engine/`** | Agent & Runtime | Generic, data-driven code engine + starter template JSON + `requirements.txt` + self-contained unit test (`test_engine.py`). |
| **`showcase/`** | Human & Reviewer | Real rendered output (`.mp4`), labeled `preview_hero.jpg`, 2 fps contact sheet, 10 fps micro-strips, and `QA_REPORT.md`. |

---

## 3. Recommended Reading Order

### For Humans (Understanding & Customizing a Skill in 5 Minutes)
1. Pick your category (**Motion Text**, **Preset Edit**, or **Product Launch**) from the **Categorized & Numbered Skill Catalog** in root [`README.md`](README.md).
2. Open the skill's `README.md` and inspect `showcase/preview_hero.jpg` + the rendered `.mp4` showcase.
3. Skim `DEPENDENCIES_AND_STACK.md` to confirm runtime requirements (Python + FFmpeg; OpenGL 3.3 driver for GPU skills `#04`–`#12`).
4. Read `FRAME_BY_FRAME_ANALYSIS.md` to understand *why* the lighting, typography, curves, and micro-details feel cinematic.
5. Copy the starter template JSON (`engine/songs/template_song.json`, `engine/songs/template_edit.json`, `engine/songs/template_preset.json`, `engine/songs/template_editorial_loop.json`, `engine/songs/template_desktop_atlas.json`, `engine/songs/template_noir_halation.json`, `engine/songs/default_voyage.json`, or `engine/manifests/template_launch.json`) to build your own video.

### For AI Agents (Claude Code, Codex, Cursor, Gemini, Hermes)
1. **Load the Skill Contract First:** Read `skills/<slug>/SKILL.md` completely before touching any JSON or code.
2. **Load the Physics & Craft Rules:** Read `skills/<slug>/references/MOTION_PHYSICS_CHEATSHEET.md` (and inside the full repo or Claude Code plugin, read `shared/reference-skills/kinetic-mograph-master/SKILL.md`).
3. **Inspect Reference Ground Truth:** Read `FRAME_BY_FRAME_ANALYSIS.md` before tuning colors, curves, cinema bars, or camera arcs.
4. **Verify Runtime Portability:** Run `python skills/<slug>/engine/test_engine.py` before generating a new manifest.
5. **Follow the Preview → Full Render → QA Loop:** Always render preview frames first, inspect them visually, then render the full 60 fps MP4, then run `qa_tools.py` + `shared/tools/video_qa.py` and inspect the 2 fps contact sheet & 10 fps strips.

---

## 4. How Supporting Skills Shape the Final Visual Output

```text
Reference Video / Creative Concept
   │
   ├─► [Reference Dissection]  rea-video / reverse-any-video (documented in READING_GUIDE.md)
   │        └─ Produces: FRAME_BY_FRAME_ANALYSIS.md (measured palette, timing, curves, effects map)
   │
   ├─► [Motion & Camera Physics]  shared/reference-skills/kinetic-mograph-master/
   │        └─ Enforces: Additive Keyframe Overlapping, roller-coaster transition curves,
   │                     zero gratuitous UI shake, zero blank/checkerboard frames
   │
   ├─► [Code Engine Execution]  skills/<slug>/engine/
   │        └─ Renders: CPU OpenCV/NumPy (#01–#03) or OpenGL 3.3 GPU (#04–#12)
   │                    with 4× MSAA / 4×–8× shutter blur or 35mm darkroom optics → 60 fps BT.709 H.264/AAC MP4
   │
   └─► [Automated & Visual QA]  engine/qa_tools.py + shared/tools/video_qa.py
            └─ Verifies: Contact sheet (2 fps), micro-strips (10 fps), motion smoothness,
                         audio peak headroom, 0 ms drift, and zero unintended black flashes
```

See [`shared/reference-skills/READING_GUIDE.md`](shared/reference-skills/READING_GUIDE.md) for section-by-section reading pointers into each supporting skill.

---

## 5. Effective Prompt Patterns (Claude Code & Other Agents)

### Interactive Studio Launcher (Single Shortcut for All Styles)
```text
/gainmotion
```
*(Runs Gainmotion's 3-step creation workflow: **(1)** pick `Motion Text` `#01–#04, #06, #09, #10, #11`, `Preset Edit` `#05, #07, #12`, or `Product Launch` `#08`, **(2)** choose your audio/narrative source — keep bundled default song for `#12`, own song vs AI song, or product pitch + voiceover/music — and **(3)** adapt visuals/brand/copy and select assets. Calling any individual skill `#01`–`#12` bare also triggers its built-in Phase 0 intake.)*

### Category 1 — Motion Text (`motion-text`)
```text
/gainmotion:motion-text
Create a 25-second 1080x1920 60fps VSCode 3D kinetic lyric video using ./my_song.mp3
from 0:42 to 1:07. Map the chorus peak to echo_tunnel + bokeh_orb, inspect previews first, and run QA.
```

```text
/gainmotion:vscode-oled-lyric
Create a 35-second 1080x1920 60fps authentic macro-OLED VS Code coding lyric video in Rust
using ./my_song.wav with red squiggles, a 3-item IntelliSense dropdown, and Integrated Terminal outro.
```

```text
/gainmotion:poetic-spotlight-lyric
Create a 33-second 1080x1920 60fps one-take poetic spotlight lyric video (zero coding UI) using
./my_ballad.wav with Garamond serif/italic typography and A24 winter cinema bokeh worlds.
```

```text
/gainmotion:os-world-lyric
Create a 53-second 1080x1080 60fps interactive 10-scene 3D OS world lyric video with OpenGL 3.3
and 6x full-shutter motion blur using ./my_song.wav, aligned to the true meaning of the lyrics.
```

```text
/gainmotion:kinetic-3d-sculpture
Create a 23-second 1920x1080 60fps one-take 3D kinetic typography sculpture lyric video with
OpenGL 3.3 extruded SDF text, zero-pause C2 camera orbits, floor-tilt, 3-row echo stacks,
Cobalt-Blue optical lens flares, and Z-fly-through climax using ./my_song.wav.
```

```text
/gainmotion:editorial-loop-lyric
Create a 45-second 1440x1080 60fps seamless 7-act theatrical editorial kinetic lyric loop
using ./my_song.wav with theme_mode "auto" so the engine selects the matching code-only
concept world, corridor architecture, portal emblem, and 3D vortex props directly from the
lyrics (zero AI images). Render previews first, inspect visually, then run full QA.
```

```text
/gainmotion:desktop-atlas-lyric
Create a 37-second 1080x1080 60fps 12-world desktop OS, vector cartographic atlas, and
living broadsheet lyric video using ./my_song.wav. Adapt the 34-token palette and monument
theme to the song's emotion, inspect all 12 preview stills first, then render and run full QA.
```

```text
/gainmotion:noir-halation-lyric
Create a 35-second 1440x1080 60fps hybrid 2D-on-footage / sculptural 3D-in-void 35mm darkroom noir halation lyric film using ./my_song.wav and 3-4 real cinema clips/photographs in ./media/. Alternate glow-in-the-dark 3D monoliths, a giant hollow 'O' portal fly-through, champagne-rose climax lighting, and cross-segment 35mm film burns in empty obsidian void (>=65%) with strictly flat lower-left negative-space 2D prints on real footage (<=35%). Inspect preview stills first, then render and run full QA.
```

### Category 2 — Preset Edit (`preset-edit`)
```text
/gainmotion:social-ui-edit
Create a 30-second 1440x1080 60fps viral social-UI & portrait edit preset using the portraits
and short clips in ./my_subject_media/ and ./audio.wav. Include the 3D Glass Clock with cutout
matte, 2-stage cinema letterbox spinning CD-R, IG 2-up carousel, WhatsApp Dark Status rail,
3x3 Library with isolated 1-tile column reels, and full-bleed B&W editorial climax. Inspect
preview frames first and run full visual + numeric QA.
```

```text
/gainmotion:cobalt-paper-pop
Create a 14-second 1088x1344 60fps Cobalt Paper-Pop & Polaroid preset edit using ./audio.wav
and the 5 portraits in ./photos/. Sync the 3D Spotify iris card, kinetic cobalt band + script
pill, persistent 3D Polaroid gallery with zoom-out showcase, S-curve flicker headline, and
giant dual-line rewind with white-on-blue inversion. Inspect previews first and run full QA.
```

```text
/gainmotion:scrapbook-voyage-edit
Create a 44.5-second 1920x1080 60fps 3D punk-zine scrapbook voyage one-take photo edit using
the bundled default soundtrack and my 6 portraits + cutout PNG in ./my_photos/. Personalize
the love letter greeting to "Dear Sarah," and run 16-beat previews before final render + QA.
```

### Category 3 — Product Launch (`product-launch`)
```text
/gainmotion:saas-product-launch
Create a 19-second 1920x1080 60fps minimalist SaaS product launch commercial for my app
"Flowspace" (brand hex #2563EB, logo ./flowspace_logo.png, voiceover ./vo_mix.wav).
Adapt all 9 scenes (opening reveal, radar-to-map iris, Bezier app trail, 6 browser tabs,
kinetic zoom phrase, dark CRT interlude, 3D phone + 5 orbiting badges, 3 pastel benefit
cards, and final brand lockup). Render previews first, inspect visually, then run full QA.
```

---

## 6. Common Mistakes That Ruin Quality

- **Skipping `SKILL.md` and writing raw animation code from scratch:** Leads to linear or rushed transitions that feel like a slideshow.
- **Skipping preview frames (`--preview` / `--only-frames` / `--previews-only`):** Rendering 1,150–1,800+ frames at 60 fps before checking margins, cinema bars, logo framing, or cutout alignment wastes minutes per fix.
- **Adding gratuitous high-frequency camera shake on steady UI cards:** Makes readable phone interfaces and portraits tremble instead of letting clean roller-coaster transitions carry the energy.
- **Leaving exposed checkerboard borders or black dead frames on full-bleed shots:** Always inspect frame `0.00 s`, transition edges, and the final frame.
- **Claiming audio sounds good without listening:** AI agents cannot hear audio — always report exact numeric metrics (`peak_db`, `mean_db`, `longest_silence_s`, `drift_ms`) and clearly state that human listening verification is recommended.
