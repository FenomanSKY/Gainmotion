---
name: gainmotion
description: Interactive studio launcher and skill router for Gainmotion. Use whenever the user invokes /gainmotion, $gainmotion, or asks to create a motion-graphics, kinetic lyric, 3D kinetic typography sculpture, theatrical 7-act editorial loop lyric, 12-world desktop/vector-atlas/living-broadsheet lyric, 35mm darkroom noir halation real-cinema lyric, social-UI portrait edit, Cobalt Paper-Pop Polaroid preset, 3D scrapbook voyage one-take photo-story preset, or minimalist SaaS product launch commercial video without specifying which Gainmotion skill to use. Follows a mandatory 3-step source-first creation workflow — (1) pick category & skill (#01-#12 across Motion Text, Preset Edit, and Product Launch), (2) choose audio/narrative source (bundled default soundtrack for #12 scrapbook-voyage-edit, song source for Motion Text/Preset Edit, or product story + voiceover/audio for Product Launch), and (3) adapt visuals/brand/assets to the chosen track or product — before handing off directly to the chosen Gainmotion skill engine.
metadata:
  skill_id: "00"
  author: FenomanSKY
  version: "1.9.0"
  repository: https://github.com/FenomanSKY/Gainmotion
  category: router
---

<!-- [Modified by Gemini - 2026-12-08] Gainmotion Interactive Master Router Skill (/gainmotion) — 3 Categories (Motion Text, Preset Edit #05/#07/#12, Product Launch) + 3-Step Source-First Flow -->
# Gainmotion Interactive Studio Launcher (`gainmotion`)

This is the single-command interactive entry point (**`/gainmotion`** / **`$gainmotion`**) for the entire **Gainmotion** video production suite. It guides the user through a crisp **3-step creation flow** so every video's visuals, backgrounds, props, colors, typography, and pacing are tailored to the actual song or product rather than locked to a static showcase template:

1. **Step 1 — Pick Category & Skill** (`Motion Text` `#01`–`#04`, `#06`, `#09`, `#10`, `#11` vs `Preset Edit` `#05`, `#07`, `#12` vs `Product Launch` `#08+`).
2. **Step 2 — Choose Audio / Narrative Source**:
   - *For `#12 scrapbook-voyage-edit`:* **Bundled Default Soundtrack Lock (Recommended)** (*The Vamps ft. Demi Lovato — Somebody To You*, `44.50 s`, pre-synced to all 16 beats so results stay beat-locked out of the box; optional advanced custom audio override with pacing warning).
   - *For `Motion Text` & other `Preset Edit` (`#05`, `#07`):* **Song-First** (**Use my own song** vs **Let AI choose a fitting song**).
   - *For `Product Launch`:* **Product-First** (**Product story, target tagline, & voiceover/audio source** — User's own VO/music vs AI TTS + procedural ambient bed).
3. **Step 3 — Adaptive Visual Direction & Asset Selection** (determine assets to use and tailor every visual motif, color role, and UI copy strictly to the chosen song or product).

> **Language Adaptation Rule:** Always present the interactive questions and explanations in the **user's language** (matching their latest message), while keeping all generated Gainmotion repository code and manifests in English.

> **Skip-If-Specified Rule:** If the user already answered any step in their initial prompt (e.g., already named a skill, pasted a song link, named their SaaS app, or gave an asset folder), carry those answers forward and ask **only** the remaining steps in order. Never repeat answered questions.

---

## Interactive 3-Step Creation Workflow (Mandatory)

Use your platform's native multiple-choice UI tool whenever available (`AskUserQuestion` in Claude Code, `ask_question` in Antigravity, or a clean numbered menu in terminal/CLI agents like Codex, Gemini CLI, Cursor, or Hermes).

### Step 1 — Pick Category & Skill First

*(Scan `references/CATALOG_MAP.md` and sibling `skills/*/SKILL.md` so any newly added `#13+` skills appear automatically.)*

#### Question 1A — Pick a Category
1. **Motion Text (`motion-text`)** — Text- & lyric-focused kinetic videos (VSCode code-poetry, macro OLED coding, poetic literary serif spotlight, interactive 10-scene 3D OS worlds, zero-pause 3D extruded kinetic typography sculptures, auto-theme 7-act theatrical editorial loops, 12-world desktop/vector-atlas/living-broadsheet films, or 35mm darkroom noir halation real-cinema lyric films).
2. **Preset Edit (`preset-edit`)** — Portrait, footage & viral editorial montage presets (phone/social-UI multi-app montages, Y2K Cobalt Paper-Pop & 3D Polaroid gallery edits, or 16:9 3D punk-zine scrapbook voyage one-take travel-story presets with bundled default soundtrack).
3. **Product Launch (`product-launch`)** — Commercial SaaS, app, and startup launch films (minimalist editorial 9-scene launch commercials with interactive UI, tactile browser tabs, 3D phone showcase, and signature brand lockup).

#### Question 1B — Pick the Visual Style / Skill
- **If Category = `Motion Text` (`motion-text`):**
  1. **`#01 motion-text`** — *3D VSCode Kinetic Code-Poetry* (`1080×1920`, `60 fps` CPU): crimson block cursor + ghost trail, 3D pinhole swoop arcs, IntelliSense popup, glass reflection, 3D echo tunnel & bokeh orb.
  2. **`#02 vscode-oled-lyric`** — *Authentic Macro-OLED VS Code Coding* (`1080×1920`, `60/120 fps` CPU): vertical RGB OLED sub-pixel phosphor grid, mirror floor reflection, red squiggles, 3-item IntelliSense, Integrated Terminal outro (Rust / TS / Python / Go).
  3. **`#03 poetic-spotlight-lyric`** — *One-Take Poetic Literary Serif* (`1080×1920`, `60 fps` CPU, zero coding UI): Garamond Regular + Italic, sweeping golden candlelight spotlight, filigree ember hairline, and **21 procedural A24 dark-luxury atmospheric worlds** switching dynamically (`2.5–5.0 s`) to match every lyric shift.
  4. **`#04 os-world-lyric`** — *Interactive 10-Scene 3D OS World* (`1080×1080` or custom, `60 fps` OpenGL 3.3 GPU): 6× full-shutter motion blur flowing across VS Code Dark+, iMessage, Apple Pages + 3D petals, Notes, Spinning Vinyl + 40-bar EQ, Calendar, Control Center dual sliders, Symbolic Poster & Lock Screen.
  5. **`#06 kinetic-3d-sculpture`** — *Zero-Pause One-Take 3D Kinetic Typography Sculpture* (`1920×1080` or custom, `60 fps` OpenGL 3.3 GPU): true SDF + solid triangular extruded 3D text monument, overlapping C² quintic camera across 18 moves (90° rolls, floor-tilt, 180° backside orbit, 3-row echo stacks & Z-fly-through climax), anticipation-overlapped wave reveal, 3D bokeh dust, Cobalt-Blue optical flares & 6× shutter blur.
  6. **`#09 editorial-loop-lyric`** — *Auto-Theme 7-Act Theatrical Editorial Loop* (`1440×1080` 4:3 or custom, `60 fps` OpenGL 3.3 Float16 HDR GPU): seamless Act 1↔Act 7 orbital loop featuring dark-to-light card flip inversion, 6 code-only procedural corridors, 3 portal facades + 6 animated emblems, `-10°` GPU shutter, stacked monument + organic film burn, 3D Z-woven ribbons with snap zoom-out, and 38 DoF 3D props — automatically matching 1 of 6 code-only worlds strictly from lyrics with zero AI image generation.
  7. **`#10 desktop-atlas-lyric`** — *12-World Desktop OS, Vector Atlas & Living Broadsheet* (`1080×1080` 1:1 or custom, `60 fps` OpenGL 3.3 `4× MSAA` + `4×–6×` Float16 shutter GPU): seamless 12-scene Windows desktop, Google pill tracking, 3D folder vortex + VLC, VS Code IDE, procedural vector atlas + shadowed circular medallions & dark-outlined arc text, night GPS pin trail + luminous horizon mirror split morphing straight into Quick Settings `>`, Maps Place Card + theme-reactive monument ring, 2-column broadsheet, Dark Social Feed, Spotify Lyrics, and 6 chiaroscuro beat photos pulling back onto a rustic dark-oak desk — 24 pure PIL vector icons & optional custom media slots.
  8. **`#11 noir-halation-lyric`** — *35mm Darkroom Noir Halation Hybrid 2D/3D Lyric (v2)* (`1440×1080` 4:3 or custom, `60 fps` OpenGL 3.3 `4× MSAA` + `4×–12×` Float16 shutter GPU): alternates glow-in-the-dark sculptural 3D empty voids (`>= 65%` — 24-slice brushed gunmetal-silver bevels, dark brushed-titanium monoliths & giant hollow `"O"` portal fly-throughs, cyan-mint + champagne-rose halation, continuous `C¹` PCHIP camera) with strictly flat orthographic 2D negative-space prints (`<= 35%`, `G == 0.0`) on real cinema footage (`.mp4`/`.webm`) & real photography (`.jpg`/`.png`) graded into 35mm panchromatic monochrome, plus cross-segment 35mm film burns, 17 segment types & 15 offline fallback plates.

- **If Category = `Preset Edit` (`preset-edit`):**
  1. **`#05 social-ui-edit`** — *Viral Phone/Social-UI & Portrait Montage* (`1440×1080` 4:3 or custom, `60 fps` OpenGL 3.3 GPU): 11 social/editorial templates driven by 38 frame-sampled curves (`T01–T38`), 2-stage cinema letterbox CD-R, GL-scissored 1-tile Library column reels, GLSL page-peel/iris/warmGrade, native JPG/MP4/WebM support & 4× shutter blur.
  2. **`#07 cobalt-paper-pop`** — *Cobalt Paper-Pop & 3D Polaroid Preset Edit* (`1088×1344` portrait or custom, `60 fps` OpenGL 3.3 GPU): fluid damped-extrema PCHIP camera across 5 seamless acts — circular iris + 3D tilted Spotify lyrics card, kinetic cobalt band + crossing double-helix + calligraphy pill, persistent 3D floating Polaroid gallery + multi-card zoom-out showcase, S-curve spline + 3-layer flicker headline, and giant dual-line pan + halo-free white-on-cobalt rewind inversion (`4× MSAA` + `6×` tent shutter).
  3. **`#12 scrapbook-voyage-edit`** — *3D Punk-Zine Scrapbook Voyage One-Take Preset Edit* (`1920×1080` 16:9, `60 fps` OpenGL 3.3 GPU + `4× MSAA` + adaptive `3×–7×` Float16 shutter, **pre-bundled default soundtrack locked**): 100% continuous one-take journey across 5 contrasting tactile collage worlds (Desk live-ink love letter + origami airplane → Cobalt Sky cloud dive → Deep Indigo Ocean sailboat & lighthouse → Terracotta Sunset pop-up city, balloon & `OH! OH! OH! NOW!` burst → Golden Velvet 3D cutout stage, hinged `DELIVERED` envelope & `7×` hyper-whip Grand Crane Pull-Out with camera-locked foreground ending lyrics) with `8/16` non-photo story beats + `6` portrait cards + optional RGBA cutout.

- **If Category = `Product Launch` (`product-launch`):**
  1. **`#08 saas-product-launch`** — *Minimalist SaaS & App Product Launch Film* (`1920×1080` 16:9, `60 fps` OpenGL 3.3 GPU + 4× MSAA): minimalist 9-scene launch commercial — opening word reveal → sonar radar iris into procedural vector city map → 3 tactile app cards on a live Bezier ribbon → 6 scattered browser tabs → kinetic scale-zoom typography → dark CRT phosphor scanline interlude → 3D-tilted smartphone mockup + 5 orbiting app badges → 3 stacked pastel benefit cards + headline → tactile brand icon & 2-word tagline lockup.

---

### Step 2 — Choose Audio / Narrative Source (Before Visual Mood or Assets!)

#### Path A — For `Motion Text` (`#01`–`#04`, `#06`, `#09`, `#10`, `#11`) & `Preset Edit` (`#05`, `#07`, `#12`): Choose Song Source
- **Special Default-Track Rule for `#12 scrapbook-voyage-edit`:** Offer **Keep Bundled Default Song (*The Vamps ft. Demi Lovato — Somebody To You*, `44.50 s`, pre-choreographed 16 beats)** as **(Recommended)** first so the exact fast-tempo whips, live-ink writing, `OH! OH! OH! NOW!` burst, and camera-locked finale remain 100% synced out of the box. Only override audio if the user explicitly asks for an advanced custom re-timing.
- For all other `Motion Text` and `Preset Edit` skills, do **not** ask about visual mood, background worlds, or media assets until the song is decided. Ask the user how they want to pick the music:

1. **Use my own song** *(Recommended)* — User provides a local audio file path, a YouTube/TikTok link, or a song title & artist (plus optional timestamp range such as `2:13–end` or `chorus`).
2. **Let AI choose a fitting song** — Ask if they want a specific mood/genre/language (or let AI propose 2–3 tracks best suited to the chosen skill's visual rhythm and emotional showcase), then wait for the user's pick before downloading or extracting audio.

**Mandatory Song Analysis Gate (Right After Song Selection):**
- Verify the audio source, trim cleanly around musical/breath boundaries (zero abrupt mid-word cuts and zero trailing digital silence), extract 60 fps RMS + verified word timestamps, and study the **actual lyrics, narrative imagery, emotional shifts, and musical climaxes**.
- Every downstream visual decision in Step 3 MUST be anchored to this song's real meaning and mood.

#### Path B — For `Product Launch` (`#08+`): Choose Product Story & Voiceover/Audio Source
Do **not** reuse sample brand copy (e.g., Obsidian or Notion) for a different product. Ask the user for:

1. **Product Identity & Core Pitch** — Product name, what problem it solves, and the signature launch promise (the 9-scene script adapts seamlessly to their product).
2. **Voiceover & Music Source:**
   - **Use my own voiceover / music track** *(provide local `.wav`/`.mp3` path)*
   - **Generate narration + clean ambient/SFX bed** *(AI writes a tight 19.2 s ~45–55 word launch script synced to the 9 scenes and prepares/guides TTS + royalty-free audio mix)*

---

### Step 3 — Adaptive Visual Direction & Asset Selection

> **Universal Adaptation Law (All Skills `#01`–`#12+`):**
> Every Gainmotion skill MUST adapt its backgrounds, props, color mood, code metaphors, UI copy, icons, symbols, and scene pacing strictly to the **requested song's lyrics/emotion** (for `Motion Text` / `Preset Edit`) or **requested product's identity/value proposition** (for `Product Launch`). Never blindly reuse legacy showcase themes, brands, or static scenes.

Present **one focused intake pass** tailored to the chosen skill **and** the chosen song/product to confirm the **assets to use** and creative options:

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

#### If `#08 saas-product-launch` was selected:
- **Brand Assets, Palette & Copy (choice):**
  1. **Brand Logo Asset:**
     - **My own transparent PNG/SVG-rendered logo (`logo_image_path`)** *(Recommended for real brand launches — automatically matted inside the Scene 9 tactile rounded card)*
     - **Procedural Brand Mark (`logo_type`)** — `monogram` *(auto-generated rounded brand tile from brand name & accent color)*, `obsidian_crystal`, or `notion_cube`
  2. **Color Palette Direction:**
     - **High-Key Editorial Studio + Custom Brand Accent** *(Recommended — soft studio neutral canvas + custom brand hex for radar/map/ribbon/accent word + harmonious pastel Scene 8 benefit cards)*
     - **Classic Editorial Showcase Palette** *(soft studio violet/obsidian or cobalt editorial tones + dark `#06050A` CRT scanline interlude)*
  3. **Scene Copy Adaptation:** Confirm the opening phrase (Scene 1), map headline & POI labels (Scene 2), 3 app trail icons (Scene 3), 6 browser-tab pain points (Scene 4), 3-word kinetic zoom phrase (Scene 5), dark CRT interlude phrase (Scene 6), 3D phone wallpaper & 5 orbiting badges (Scene 7), 3 stacked pastel benefit cards + headline (Scene 8), and final brand icon + 2-word tagline lockup (Scene 9).

#### If `#09 editorial-loop-lyric` was selected:
- **Auto-Theme Code-Only World & Canvas Options (choice):**
  1. **Concept World Resolution (`theme_mode`):**
     - **Automatic Lyric-Driven Concept World (`"theme_mode": "auto"`)** *(Recommended — automatically chooses 1 of 6 100% code-drawn worlds: `golden_romance_youth`, `haunted_noir_winter`, `celestial_midnight_dream`, `nostalgic_analog_memory`, `heartbreak_crimson_rain`, or `neon_cyber_pulse`, matching palette, Act 3A corridor, Act 3B portal/emblem, and Act 6 3D props with zero AI image generation; supply English `mood_hint` for non-English songs)*
     - **Pin a Specific Code-Only World** *(plus optional `theme_overrides` for custom HEX accent or 3D prop label)*
  2. **Canvas & Motion Cadence:** `4:3` (`1440×1080`, `60 fps` native 4×–8× shutter blur) *(Recommended)*, `16:9` (`1920×1080`), `1:1` (`1080×1080`), or `9:16` (`1080×1920`); optional `posterize_fps: 15` for stylized stop-motion cadence.

#### If `#10 desktop-atlas-lyric` was selected:
- **Theme, Media Assets & Canvas Options (choice):**
  1. **Visual Theme & Procedural Monument (`procedural_theme` + 34-token `palette`):**
     - **Adapt Palette & Monument Procedurally to the Song's Mood** *(Recommended — e.g. `blood_moon_ember` fiery crimson/gold + Blood Moon Obsidian Spire, `darkside_walker` twilight cobalt/emerald + Brutalist Winged Monument, or custom 34-token HEX palette; zero external images needed)*
     - **Supply Custom Local Media Overrides** *(optional relative paths for `avatar_path`, `album_cover_path`, `monument_path`, `wallpaper_path`, and/or up to 6 `news_photos[]`)*
  2. **Canvas Aspect Ratio:** `1:1` (`1080×1080`, `60 fps` default square reel) *(Recommended)*, `9:16` (`1080×1920`), or `16:9` (`1920×1080`).

#### If `#11 noir-halation-lyric` was selected:
- **Hybrid 2D/3D Mode, Real Media, Halation Mood & Canvas Options (choice):**
  1. **Visual Architecture Mode:**
     - **Hybrid 2D-on-Footage / Sculptural 3D-in-Void (`v2` Default, Recommended)** — Alternates glow-in-the-dark 3D monoliths, hollow `"O"` portal fly-throughs & continuous PCHIP orbits in empty obsidian void (`>= 65%`) with strictly flat orthographic 2D negative-space prints on sparing real cinema footage (`<= 35%`, `0` consecutive footage blocks).
     - **Classic 2D Tripod Darkroom (`camera_mode: "2d_classic"`)** — Flat 2D kinetic darkroom typography across all segments.
  2. **Background Visual Source:**
     - **Sparing Real Cinema Footage & Real Photography (`footage_path`, Recommended)** — Supply 3–5 local `.mp4`/`.webm` B-roll clips and/or `.jpg`/`.png` photos (e.g., silhouettes, macro blinking eye, dark corridor, moonlit lake) or let AI curate matching real media graded via `plate == 99` panchromatic 35mm darkroom optics.
     - **Zero-Asset Built-In Fallback Plates (`plate`)** — Offline mode using the 15 built-in darkroom matte/procedural plates when no local footage is supplied.
  3. **Darkroom Halation Mood:** Luminous Cyan-Mint Void (`#7CE6F5`) + Champagne-Rose Shift (`warmth: +0.64`) *(Recommended)*, Classic Cyan-Mint Only, or Icy Winter Slate (`warmth: -0.28`).
  4. **Canvas Aspect Ratio:** `4:3` Cinema Academy (`1440×1080`, `60 fps` default) *(Recommended)*, `16:9` (`1920×1080`), `9:16` (`1080×1920`), or `1:1` (`1080×1080`).

#### If `#12 scrapbook-voyage-edit` was selected:
- **Subject Photos, Optional 3D Cutout & Text Personalization (choice):**
  1. **Subject Photo Assets (`--photos-dir`):**
     - **My own 1–6+ Portrait Photos + Optional Transparent Cutout PNG (`*cutout*.png`)** *(Recommended — automatic upper-center portrait cover crop `focus_y=0.25`; transparent cutout pops in 3D in front of giant gold `WANNA BE` at B13 and beside the `DELIVERED` envelope at B16)*
     - **Built-In Procedural Travel-Poster Fallback (`photos_dir: null`)** *(Zero external photos needed for fast template preview/testing)*
  2. **Soundtrack Lock:** Keep bundled `engine/audio/somebody_to_you_44p5s.flac` (`44.50 s`, pre-synced 16 beats) *(Recommended — Default Lock)* vs advanced custom audio override.
  3. **Personalization & Export Preset:** Optional `recipient_label` (`"Dear You,"`), `envelope_to_label` (`"To: Somebody Special"`), `letter_lines`, and `photo_cards` captions; Studio Master (`1920×1080`, `--crf 18`) vs Compact Web (`--crf 23 --maxrate 6000k --bufsize 12000k`).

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

See [`references/CATALOG_MAP.md`](references/CATALOG_MAP.md) for the complete self-contained capability matrix of every Gainmotion skill across all three categories (`Motion Text`, `Preset Edit`, and `Product Launch`).
