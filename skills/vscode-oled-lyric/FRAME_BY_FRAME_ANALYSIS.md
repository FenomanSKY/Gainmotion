<!-- [Modified by Gemini - 2026-12-03] Motion-Editor Frame-by-Frame Dissection of the 120 fps Authentic VS Code 3D OLED Reference -->
# Frame-by-Frame Reference Analysis — Authentic VS Code 3D OLED Lyric Video

- **Reference Profile:** `1080×1920` (9:16 vertical), `120.0 fps` (`3,871` frames), `32.26 s`, H.264 `yuv420p`, AAC stereo — 19 lines of Rust code (`december.rs`) inside an authentic 3D-tilted VS Code window filmed/rendered with macro OLED optics.
- **Dissection Method:** Multi-rate frame extraction (`2 fps` full contact sheet + five `10 fps` micro-strips + `26` full-resolution keyframes), direct 85th-percentile pixel HEX calibration, horizontal FFT periodicity analysis for the OLED sub-pixel matrix, and `10 fps` / `30 fps` full + `CENTER (50%×50%)` optical-flow and motion-smoothness baselines.

---

## 1. Measured Motion Baseline (Reference Ground Truth)

| Tool / Sampling | Full `mean_diff` | Full `near_static` | Full `mean_jerk` | Center 50%×50% `mean_diff` | Center 50%×50% `near_static` | Center 50%×50% `mean_jerk` |
|---|---:|---:|---:|---:|---:|---:|
| `10 fps · center 0.5` | `6.347` | `0.62%` | `1.030` | `12.299` | `0.62%` | `2.708` |
| `30 fps · center 0.5` | `4.821` | `0.83%` | `1.103` | `9.604` | `0.72%` | `2.386` |

- **Continuous One-Take Motion:** `98.8%` of sampled frames exhibit active bright-text optical flow (`median 555 px/s` at 1080p scale, `90th percentile 904 px/s`, carriage-return / pull-back whip peaks `~1,260 px/s`). Longest frozen duration is `0.17 s` (only during the final fade to black).

---

## 2. Authentic VS Code Chrome & Macro-OLED Optical Surface

1. **Title Bar & Command Center (`0.20 s – 0.35 s`):** Dark chrome bar with centered rounded Command Center pill (`<filename> — <WORKSPACE>`, cool slate `#6E7B8F`, subtle `#151D2B` border).
2. **Tab Bar & Language Identity (`0.20 s – 0.50 s`):** Active tab features a `2–4 px` crimson top accent bar (`#A82036`), language badge (`RS`), bright active filename, and warm gold unsaved/dirty indicator dot (`●` `#E8B848`), next to a dimmed inactive secondary tab.
3. **Breadcrumbs Bar (`0.20 s – 1.20 s`):** Authentic path chain `WORKSPACE › src › file.rs › [fn badge] fn name` with warm amber active function name (`#C99218`).
4. **Gutter, Git Diff Bar & Vertical Indent Guides:** Right-aligned cool-gray line numbers (`#3E4B5E`, brightened on the active line), a neon-green vertical Git added-line strip (`#2BA84A`, `3–5 px` wide), and `1–2 px` vertical indent guides (`#1B2332`).
5. **Active-Line Glass Band:** Dark slate-blue translucent band (`#040E14` → `#0B1520`) bounded top and bottom by crisp `1 px` hairlines (`#1D2E42`–`#24384E`).
6. **Vertical Mirror Floor Reflection:** Directly beneath the active-line bottom border, the active line reflects vertically (`scaleY(-1)`), compressed to `~0.72×` height, softly Gaussian-blurred (`sigma ~1.7 px`), starting at `24%–38%` peak luminance and decaying exponentially to `#000000`. Inactive lines do *not* reflect, keeping focus locked on the sung line.
7. **Surface-Bound OLED Sub-Pixel RGB Matrix:** Horizontal FFT on macro close-ups (`~200 px` glyph height) detects vertical RGB triad periodicity (`7.54 px` primary harmonic). Modulating RGB sub-pixel stripes in editor texture space *before* 3D homography warp ensures authentic macro screen detail that naturally attenuates during wide pull-backs without moire.
8. **Analytical Tilted-Plane Shallow DOF & Two-Scale Bloom:** Outer backdrop is pure OLED black (`#000000`). Because the editor plane tilts in 3D (pitch + yaw), only the depth band near the caret stays razor-sharp (`CoC = 0`); lines above/below and distant angled edges fall smoothly into optical bokeh, enhanced by tight + wide neon halation.

---

## 3. Calibrated VS Code Syntax Highlighting Palette

Measured from 85th-percentile bright glyph pixels across 9 reference keyframes:

| Token Role | Reference Peak HEX | Engine Target HEX (`vscode_neon_dark`) | Visual Character |
|---|---|---|---|
| **Void Backdrop** | `#000000` | `#000000` | Pure OLED black |
| **Editor Canvas** | `#000406`–`#04080E` | `#04070C` | Deep dark slate for neon contrast |
| **Active-Line Band** | `#040E11` (border `#1C2C3E`) | `#0B1520` (border `#24384E`) | Dark glass strip + hairlines |
| **Keyword / Verb / Modifier** | `#8E64E9`–`#926AE8` | `#9C6CFF` | Vivid neon violet |
| **Type / Parameter / Subject** | `#32CFB6`–`#13CEB0` | `#20DEBC` | Electric mint-teal |
| **Function / String / Accent** | `#4EBDF0`–`#22C7DB` | `#36C6F8` / `#2CD4F6` | Luminous sky-cyan |
| **Object / Property / Noun** | `#E0A41A`–`#D69914` | `#E8921E` | Warm tangerine-amber |
| **Method / Emphasis / Bracket L1** | `#E9BB09`–`#DEB30B` | `#F2C416` | Radiant amber-gold |
| **Error / Danger / Emotional Peak** | `#E83044` | `#F4344A` + squiggle `#EC283E` | Crimson neon glow |
| **Operator / Punctuation** | `#6E74D8` / `#D8A820` | `#7A84E8` / `#DAAA22` | Periwinkle dots/arrows, gold `;` |
| **Bracket-Pair Colorizer** | L1 `#E8B810`, L2 `#9868F0`, L3 `#32C4F4` | 3-level color cycle | Nested structural clarity |
| **IntelliSense Card** | BG `#050A0E` / Sel `#04386C` | BG `#080E16` / Sel `#0E4C8E` | Dark card + VS Code blue selection |

---

## 4. Text Emergence, Color-Reactive Caret & Micro-Animations

1. **Vocal-Synced Character Typing:** Characters distribute across each word's `[start, end]` window (`~84%` fill with subtle front-loaded human cadence) so viewers read the complete word while the sung vowel sustains.
2. **Luminous Vertical Caret (`|`):** Solid rounded vertical bar (`~17%` of character width, `~1.12×` glyph height) whose core and radial halo shift smoothly to match the active token's semantic color (icy cyan on strings/functions, gold on methods, **neon crimson `#FF5C76` / `#FF2A4A`** on emotional danger tokens).
3. **White-Hot Glyph Ignition Flash:** Each newly typed character emits a `160 ms` white-hot brightness spike (`(1 - age/0.16)^1.4`) creating tactile keystroke impact.
4. **Auto-Close Ghost Preview & Bracket Match:** Opening `(` or `"` spawns a dimmed (`44%` opacity) closing delimiter right of the caret; once reached, an amber translucent highlight box flashes briefly across the closed bracket.

---

## 5. 3D Camera Choreography & 6 Narrative Micro-IDE Events

1. **Continuous Organic 3D Perspective:** Never flat `0°, 0°, 0°` — `yaw` sweeps `-14.5°..+14.5°`, `pitch` tilts `+4.4°..+7.5°`, and Dutch `roll` breathes `-6.5°..+6.2°`, layered with continuous sinusoidal gimbal drift and RMS-reactive micro-zoom.
2. **Additive Word-to-Word Relay:** Each token relay starts at `68%–78%` of the preceding move so momentum never drops to zero. Emotional `error` tokens punch `~8%` closer for visceral tension.
3. **Diagonal Carriage-Return Whip-Glide (`360–420 ms`):** On line wrap, camera pulls back `+18%` with an opposing roll counter-kick and tight 5-tap directional whip blur (`<= 1.5 px` spacing) while sweeping diagonally left-down to the next line.
4. **Stanza Pull-Back Overview & Dive-In:** Between major stanzas, camera zooms out `2.2×–2.6×` on a dramatic hero angle showing 6–9 lines + gutter + indent guides before diving smoothly back into macro typing.
5. **6 Narrative Micro-IDE Effects:**
   - **Red Squiggly Underline:** Zigzag crimson wave under painful/conflicted tokens.
   - **3-Item IntelliSense Dropdown:** Pops beneath `.` with 3 narrative choices (`[■]`, red `[■]`, `[f]`), animates selection hover from candidate 2 to candidate 1, displays right-aligned type hints, then cleanly accepts.
   - **Auto-Close Bracket / Quote Match:** Dimmed preview right of caret + amber close flash.
   - **Symbol Occurrence Highlight:** Translucent cyan rounded box linking repeated motif keywords across lines.
   - **Inlay Hint Ghost Pill:** Muted inline badge revealing emotional subtext at line end.
   - **Integrated Terminal Panel Outro:** Permanent smooth pull-back revealing closing `}`, green git bar, `PROBLEMS OUTPUT TERMINAL DEBUG CONSOLE` tabs, and 3–5 poetic execution log lines before fading cleanly to black.
