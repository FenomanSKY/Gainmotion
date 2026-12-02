<!-- [Modified by Gemini - 2026-12-02] Frame-by-Frame Motion Editor Dissection Report -->
# Frame-by-Frame Analysis (Motion Editor Breakdown): Code-Lyric Reference

- **Reference Target**: `<reference_video.mp4>` (Vertical 60 fps VSCode-style kinetic lyric video reference)
- **Measured Technical Specs (`ffprobe`)**: `1080×1920` (9:16 vertical), `60.00 fps` (`1,684` frames), duration `28.07 s`, H.265/HEVC `yuv420p` BT.709, AAC LC `44.1 kHz` stereo (`128 kbps`).
- **Offline Classification**: `100% code / procedural template render`, `2` primary acts (`0.000s–17.633s` and `17.633s–28.067s`) separated by a dramatic *snap blackout* immediately after the 3D echo tunnel climax.
- **Visual Audit Method**:
  - Full `2 fps` contact sheet (global pacing & scene architecture)
  - `12 fps` micro-strips across 5 key transition segments (intro typing, diagonal swoop + autocomplete popup, glass mirror reflection, 3D echo tunnel + bokeh orb, grand pull-back outro)
  - Full-resolution `1080×1920` pixel measurements for exact HEX colors and typographic scale ratios

---

## 1. Quantitative Reference Benchmarks (Target Bar)

Measured directly using `qa_and_audio_tools.py metrics`:

| Sampling FPS | Measured Region | `mean_diff` | `near_static (%)` | `mean_jerk` | Motion-Editor Interpretation |
| :--- | :--- | :---: | :---: | :---: | :--- |
| **10 fps** (`281` frames) | Full Frame | `2.804` | `1.43%` | `0.555` | Dense, controlled visual flow |
| **10 fps** (`281` frames) | **Center 50%×50%** | **`4.935`** | **`0.00%`** | **`1.279`** | **Focal subject never freezes across all 28 seconds** |
| **30 fps** (`842` frames) | Full Frame | `1.924` | `3.33%` | `0.257` | Smooth 30/60 fps delivery without harsh jitter |
| **30 fps** (`842` frames) | **Center 50%×50%** | `3.273` | `1.43%` | `0.753` | Sub-second camera continuity preserved throughout |

*(Note from `video_qa.py` on the reference: `longest_still_s = 0.17 s` — well under 2.0 s; `peak_db = -3.2 dB`; `longest_shot_s = 17.3 s` due to the intentional one-take 3D camera rig prior to the 17.63 s drop.)*

---

## 2. Cinematic Dark Aesthetic, Optical Bloom/Halation, DOF & Syntax Palette (Measured HEX)

The reference is **not** a raw VSCode screen recording — it is a **cinematic IDE simulation inside 3D camera space** built on *dark void + phosphor halation* lighting, where near-total darkness makes glowing syntax tokens and the crimson block cursor read like light projected in a dark room.

### 2.1 Syntax Color Palette (Sampled Directly from Full-Res `1080×1920` Frames)

| Token / UI Role | Reference Example | Core HEX (Active) | Peak HEX (p95) | Dimmed HEX (Inactive Lines) |
| :--- | :--- | :---: | :---: | :---: |
| **Primary Void Backdrop** | Frame corners | `#010101` | `#020202` | — |
| **Ambient Warm Vignette** | Behind code block (climax/outro) | `#28130F` | `#5C2412` | `#010101` at edges |
| **Crimson Block Cursor** | Active cursor | `#FF2420` | `#FF2724` | Outer glow `rgba(255,36,32,0.75)` |
| **Keywords / Operators / Critical Actions** | `if`, `===`, `break` | `#FF2420` | `#FF2624` | `#9C1B16` |
| **Strings / Function Calls / Warm Words** | `"I love you"`, `promise`, `tell`, `youKnow`, `dontWannaBe`, `"anymore"` | `#EEBA6B` | `#F2C58B` | `#9E6734` – `#A56B32` |
| **Reflective Properties / Comments** | `areHonest`, `mirror`, `// she's heard before` | `#8BB2D7` – `#90B1D1` | `#A1C0DF` | `#7192B4` – `#749CC3` |
| **Base Identifiers & Punctuation** | `wouldYou`, `you`, `it`, `what`, `I`, `()`, `{}`, `;`, `.` | `#CED1D7` | `#D1D3D9` | `#7A7D85` – `#818188` |
| **Line Numbers (Gutter)** | `01`, `02`, `03`, `05`, `06`, `07`, `09`, `11` | `#555862` | `#6C6E74` | Shown only on non-empty code lines |
| **Autocomplete Popup (Selected Row)** | `areHonest` | `#171C27` (bg) | `#90B1D1` (text) | — |
| **Autocomplete Popup (Unselected Row)** | `areReady` | `#080910` (bg) | `#5A6070` (text) | — |
| **Climax Bokeh Orb** | Core light disc (`15.50s`) | `#FFCA65` (core) | `#FFC86C` | Halo `#8E3314` → `#5C2412` |

### 2.2 Typography Ratios, Gutter & Camera Scale
- **Typeface**: Modern geometric monospace with gently curved terminals (`l`, `t`, `r`, `y` — matched closely by `CascadiaMono`, `JetBrainsMono`, or `FiraCode`).
- **Overview Base Scale (`scale = 1.0`, measured at `27.20s`)**:
  - Total code block `773 × 760 px` inside `1080 × 1920 px` (`left margin ~102 px`, `y = 551..1311`).
  - Overview cursor `16 × 34 px` (`W:H = 1 : 2.125`), equivalent to `fontSize ≈ 31–32 px`, `lineHeight ≈ 68–72 px` (`~2.2× fontSize`), 4-space block indent (`~76 px`), gutter numerals `~38%` of `fontSize` (`~12–13 px`) offset `~32 px` left of the code column.
- **Macro Typing Scale (`01.50s–21.00s`)**:
  - Measured cursor `45..54 × 99..112 px` → camera zoom factor **`3.1× – 3.3×`** relative to overview.
  - Active typing line stays centered around the optical sweet spot (`y ≈ 860–960 px`).
- **Optical Bloom / Halation & Depth-of-Field (DOF)**:
  - Illuminated tokens carry **2 bloom passes**: a *tight core bloom* (radius ~8–12 px in the token's own hue) + a *wide warm phosphor halation* (radius ~35–70 px, subtle warm amber-red scatter into the void).
  - **Line-Distance DOF**: The active line (`distance = 0`) is 100% sharp and luminous; 1 line away dims to `opacity ~0.58` + `blur ~1.2–1.8 px`; 2+ lines away dims to `opacity ~0.28–0.38` + `blur ~2.8–4.0 px`. During the *Grand Pull-Back* outro, DOF opens completely (`blur → 0`, `opacity → 1.0`) so the entire poem glows in crisp focus.

---

## 3. Character Reveal Mechanics, Crimson Block Cursor & Motion Trail

Observed across `12 fps` micro-strips:
1. **Vocal-Synced Character Typing**:
   - Characters never type at a mechanical fixed rate. Timing locks strictly to each sung word's `[word.start, word.end]` interval.
   - Short words appear at ~30–50 ms/char; sustained melodic words stretch smoothly across their vocal hold; syntax punctuation (`(`, `)`, `===`, `{`, `}`, `;`, `.`, `//`) types rapidly during breath gaps.
   - Newly typed glyphs perform a subtle 2–3 frame *ignition pop* (`opacity 0→1` with a brief brightness flare).
2. **Crimson Block Cursor (`#FF2420`) + Motion Trail**:
   - Solid vertical block immediately right of the active glyph (`width ≈ 0.52–0.56 × charWidth`, `height ≈ 1.12 × fontSize`, `~2 px` corner radius) radiating an intense crimson-orange halo.
   - **Ghost Afterimage Smear**: Whenever the cursor jumps from `x_{t-1}` to `x_t`, 4–6 exponentially decaying crimson ghosts trail horizontally behind it across 4–6 frames, accompanied by subtle horizontal velocity stretch.
   - **Breathing Hold**: During 1–1.5 s vocal pauses, the cursor never harshly disappears; it softly breathes (`opacity 0.72 ↔ 1.0` + halo pulse) to keep visual energy alive.

---

## 4. 3D Camera Physics: Word Tracking & Carriage-Return Swoop Arc

### 4.1 Word-to-Word Tracking (Continuous Overlapping Momentum)
- The camera is never rigidly pinned (`camX = cursorX`). It tracks via a **critical-damped spring + additive overlapping chain** so the cursor glides organically within the `48%–78%` horizontal zone with subtle lead/lag.
- **Living 3D Perspective Tilt**: The editor canvas sits in true 3D perspective (`perspective ~1100 px`). Throughout typing, `rotateX` (`+2°..+7°`), `rotateY` (`-8°..+8°`, leaning opposite pan velocity so the camera peeks cinematically from the side), and `rotateZ` (`-4.5°..+4.5°`, alternating roll polarity across lines) flow continuously.
- **Zero Static Frames**: Even across vocal pauses, subtle slow push-in + sinusoidal floating sway guarantees `CENTER near_static = 0.00%`.

### 4.2 Line-to-Line Transition (Carriage-Return Diagonal Swoop Arc)
1. **Phase 1 — Zoom-Out Breath (`~0.25–0.35 s` at line end)**: As the line's final punctuation (`{`, `;`, `)`) completes, the camera pulls slightly back (`3.2× → 2.45×`) for ~15–20 frames so the viewer absorbs the complete line.
2. **Phase 2 — Carriage-Return Diagonal Swoop Arc (`~0.35–0.50 s`, overlapping 65%–80% with Phase 1)**:
   - Camera sweeps diagonally **down-left** toward the start of the next line along a **curved inertia arc** (staggered X/Y easing phases using `amMid` / `amTail` — never an L-shaped corner).
   - Paired with **velocity-driven directional motion blur** (only active above high camera velocity) and a smooth `rotateY` / `rotateZ` tilt polarity flip.
3. **Phase 3 — Block Close Mini-Overview (`}` Breath)**: Closing a code block pulls briefly back to `~1.85×` so all 3 lines of the block read together before diving into the next stanza.

---

## 5. Catalog of 4 Core Lyric-Reactive Special Effects

| # | Effect Name | Reference Timing | Lyric / Code Trigger | Visual Mechanism |
| :-: | :--- | :---: | :--- | :--- |
| **1** | **VSCode IntelliSense Autocomplete Popup** | `06.93s–07.27s` | `if (you.areH...` → `areHonest` | Dark IDE card (`#080910`, subtle `#1E2433` border) anchored on the **same 3D plane** beneath the active property (`500×257 px` at macro scale). Row 1 highlighted (`#171C27` bg, `#90B1D1` text); Row 2 dimmed poetic alternative (`#5A6070`). Eases in (`amOut`) and vanishes once the word completes. |
| **2** | **Mirror / Glass Reflection** | `09.37s–10.87s` | `tell(mirror, ...)` | Directly below the active baseline sits a fine horizontal glass horizon line (`rgba(140,175,220,0.28)`, `~1.5 px`, feathered at both ends) above a **real-time vertically inverted reflection (`scaleY(-1)`)** fading downward (`opacity ~0.30 → 0.0`, `blur ~1.35–1.5 px`). Fades smoothly once the phrase passes. |
| **3** | **3D Infinite Echo Stack / Tunnel + Pulsing Golden Bokeh Orb** | `13.53s–17.62s` | `// she's heard before` (vocal climax) | Key line replicates `12–26` layers receding upward into 3D Z-depth (`rotateX ~26°–38°`, progressive DOF blur + depth fade). A **golden bokeh orb** (`#FFCA65` core) blooms at center, pulsing to the music's RMS amplitude with a volumetric orange-red glow (`#8E3314` → `#5C2412`) and horizontal anamorphic light streak (`screen` blend). Ends in a crisp **snap collapse to black** for dramatic contrast. |
| **4** | **Grand Pull-Back Overview + Warm Crimson Wash + Fade Out** | `26.47s–28.05s` | Final statement completion | Sweeping camera pull-back (`3.2× → 1.0×` over `~0.75 s`, `amTail`), 3D angles level near `0°` (keeping ~`1°` living float), all dimmed lines illuminate to 100% clarity over a warm radial `#28130F` backdrop, holding `~0.6–0.9 s` with slow drift before fading cleanly to black. |

---

## 6. Code-Poetry Grammar (Turning Song Lyrics into Code)

Reference example:
```js
01  if ("I love you" === promise) {
02      wouldYou.break(it);
03  }
04
05  if (you.areHonest) {
06      tell(mirror, what.youKnow);
07  }
08  // she's heard before
09
10
11  I.dontWannaBe(you, "anymore");
```

**Four Golden Rules:**
1. **Syntactically Authentic JS/TS**: Use real blocks (`if`, `while`, `const`, `return`, `// comment`, `obj.method(arg)`), 4-space indents, and blank lines as emotional rests.
2. **One Lyric Phrase = One Compact Statement (`22–44` chars)**: Wide enough for graceful horizontal tracking, compact enough to fit the `1080×1920` overview frame with ~10% margins.
3. **Emotional Syntax Coloring**: Crimson (`#FF2420`) for keywords & tension; Amber-Gold (`#EEBA6B`) for poetic strings & primary verbs; Ice Blue (`#8BB2D7`) for memory/introspection & comments; Silver-White (`#CED1D7`) for subjects & punctuation.
4. **Semantic Effect Triggers**: Attach `autocomplete` to doubt/memory lookups, `reflection` to longing/nostalgia, `echo_tunnel` + `bokeh_orb` to vocal climaxes/echoes, and `overview_outro` to the closing resolution.

---

## 7. Ten Codified Engine Rules

1. **Output Contract**: `1080×1920`, constant `60.00 fps`, H.264 `yuv420p` BT.709.
2. **Continuous Camera Velocity**: Additive Keyframe Overlapping (`65%–82%` overlap, `amTail`/`amMid`/`amSym`) + spring damping + breathing drift (`CENTER near_static < 1%`, target `0.00%`).
3. **True 3D Perspective Plane**: Full 3D pinhole camera (`perspective 1050–1200 px`, `x, y, z, rotateX, rotateY, rotateZ`) with velocity-linked tilt polarity.
4. **Word-Synced Character Typing**: Exact `[word.start, word.end]` mapping + 2–3 frame glyph ignition pop.
5. **Crimson Block Cursor + Ghost Trail**: `#FF2420` block cursor with 4–6 decaying afterimage trails, bloom halo, and soft breathing pulse during pauses.
6. **Multi-Pass Float32 Optical Bloom & Halation**: Tight token bloom + wide warm phosphor halation + radial ambient vignette.
7. **Depth-of-Field Line Dimming**: Progressive opacity/blur falloff by line distance from active line, lifting to 100% clarity in overview.
8. **Velocity-Driven Directional Motion Blur**: Engaged strictly during high-velocity carriage-return swoops (`> 920 px/s`) so typing stays razor-crisp.
9. **Modular Data-Driven Effects**: All 6 effects (`autocomplete`, `reflection`, `echo_tunnel`, `bokeh_orb`, `dramatic_snap`, `overview_outro`) triggered purely from JSON manifests.
10. **Zero Unintended Black Flashes & Clean Audio Headroom**: Original audio muxed 1:1 at 44.1 kHz AAC 192 kbps with safe peak headroom (`peak_db <= -0.8 dB`).
