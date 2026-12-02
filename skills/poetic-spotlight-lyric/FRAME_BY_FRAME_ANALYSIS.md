<!-- [Modified by Gemini - 2026-12-03] Visual Architecture, Optical Specs & Frame-by-Frame Choreography for Skill #03 -->
# Visual Architecture & Frame-by-Frame Choreography Spec — Skill #03 (`poetic-spotlight-lyric`)

Unlike Skill `#01` (`motion-text`) and Skill `#02` (`vscode-oled-lyric`), Skill `#03` removes all IDE/coding chrome and translates the continuous **one-take 3D steadicam + A24 dark-luxury bokeh** grammar into **single-line literary poetry illuminated by a sweeping golden spotlight**.

---

## 1. Color Palette & Literary Ink Roles

| Role / Element | Hex | Style | Narrative Function |
| :--- | :---: | :--- | :--- |
| **Deep Obsidian Base** | `#030306` | Canvas floor | Velvet nocturnal cinema black preserving luminous highlights |
| **Gilded Aristocracy Wash** | `#FFCA68` / `#C45B2A` | Right-side bokeh & glows | Warm palace chandelier luxury / unattainable world |
| **Midnight Solitude Wash** | `#182442` / `#3E5C8A` | Left-side shadows & arches | Cold outside winter street / emotional distance |
| **`base` Ink** | `#F4EFE6` | Garamond Regular | Warm ivory parchment for conversational bridge words |
| **`emphasis` Ink** | `#F6CF82` | Garamond Italic | Champagne gold for emotional anchors & holiday refrains |
| **`heartache` Ink** | `#FF6A74` | Garamond Italic | Velvet rose-crimson for longing, pain, and separation |
| **`whisper` Ink** | `#B9D0E8` | Garamond Italic | Moonlight silver-blue for vulnerable whispered words |
| **Spotlight Halo** | `#FFE0A3` | Moving Gaussian + trail | Dynamic candlelight shifting subtly toward rose/blue on active role |
| **Filigree Hairline** | `#E8BD70` | `1.6×ss` tapered line | Delicate horizontal quill trace + luminous pearl ember tip |

---

## 2. Typography & Supersampled Stage Geometry (`poetic_renderer.py`)

- **Supersampling:** `ss = 2.6` at nominal `font_size = 86 px` (`224 px` FreeType render height), preserving crisp serif hairlines under 3D projective warping (`cv2.warpPerspective`, `INTER_LINEAR`).
- **Word Spacing & Italic Clearance:**
  - Nominal space advance: `space_hi = font_reg_hi.getlength(" ") * 1.52` (~`0.38 em` book typography).
  - Italic overhang clearance: `+0.16 * font_size * ss` added after every `italic: true` word so slanted terminals (`f`, `y`, `t`, `w`) never visually collide with the next word.
- **Zero-Seam Spotlight Canvas:**
  - Stage margins: `pad_x = 260 * ss`, `pad_top = 110 * ss`, `pad_bot = 230 * ss`.
  - Moving spotlight (`spot_q`) combines a radial Gaussian core (`sigma_x = 230*ss`, `sigma_y = 78*ss`) with a trailing candlelight wash (`trail_q`) bounded by **smooth cubic Hermite transitions** (`130*ss` width on both right lead and left start) multiplied by a **2D outer border feather** (`fw_x = 135*ss`, `fw_y = 72*ss`).
  - Result: glow intensity smoothly reaches `0.000` well inside the stage canvas so `warpPerspective` never shows a vertical seam or rectangular box boundary.
- **Word Reveal & Micro-Motion:**
  - Each word begins blooming `50–60 ms` before vocal onset (`amOut` curve), rising gently `15 base px -> 0 px` behind a feathered horizontal light-reveal curtain (`58*ss` feather width) with a `220 ms` golden ignition shimmer.
  - Active spotlight proximity boosts word luminance (`0.85 -> 1.16`), keeping already-revealed words softly glowing in candlelight while focusing the eye on the sung syllable.

---

## 3. One-Take 3D Steadicam Camera Kinematics (`poetic_camera.py`)

- **Spotlight Framing Direction:**
  - Relative to phrase center (`x_spot = sx_local - line_center`), the horizontal camera target tracks:
    ```text
    target_x = x_spot * 0.90 + (65.0 - 140.0 * prog)
    ```
  - At `prog = 0.0` (opening word), the spotlight sits slightly left of center so incoming words unfold naturally into the right two-thirds of the 9:16 frame.
  - At `prog = 1.0` (closing word), the spotlight lands slightly right of center so the viewer retains maximum context of the phrase already illuminated to the left.
- **Second-Order Spring Steadicam:**
  - Natural frequencies `wn_xy = 5.4`, `wn_z = 4.2`, `wn_rot = 4.0` with damping ratios `zeta = 0.96–0.98` eliminate abrupt stops while allowing silky organic inertia arcs between phrases.
  - Continuous telephoto breathing (`sway_x = 4.5 sin(1.15t) + 2.2 cos(2.05t)`, `sway_y = 3.2 cos(0.95t) + 1.5 sin(1.85t)`, `sway_z = 0.008 sin(0.80t)`) guarantees **`0.00%` static center frames**.
- **Ethereal Line Handoff (`0.65 s` overlap):**
  - `0.16 s` before the next line's first syllable, the outgoing phrase floats upward (`-76 px`, `amOut`) and recedes in depth (`+190 px` Z) while dissolving (`(1 - amSmooth)^1.35`) — zero hard cuts.
- **Symmetric Finale Pull-Back:**
  - Triggers at `lines[-1].end - 0.32 s` over a `0.95 s` `amTail` transition, recentering `target_x -> 0.0` and scaling to `fit_zoom = min(0.86, 850.0 / total_width)` so the entire closing phrase sits cleanly inside `~115 px` side margins beneath the golden crown star and above the `— Artist · Title —` footer.

---

## 4. Eight-World Storyboard Breakdown (Showcase: *Merry Christmas, Please Don't Call*)

| Time Span | Active Poetic Lines | Layered `bg_scenes` Worlds | Visual / Emotional Beat |
| :---: | :--- | :--- | :--- |
| `00.00–05.78 s` | *"But you should know that"* / *"I died slow."* | `gilded_divide_embers` | Epigraph `◆ Two Worlds · One Winter Midnight ◆`, warm palace gold right vs. midnight indigo left, crimson ECG heartbeat pulse. |
| `05.84–09.96 s` | *"Running through the halls"* / *"of your haunted home."* | `palace_ballroom_halls` | Deep receding gothic palace arches drifting forward through blue fog toward warm distant chandeliers. |
| `10.02–13.92 s` | *"And the toughest part is that we both know."* | `iron_gate_lovers` (+ `reflection: true`) | Wrought-iron manor gate dividing two rim-lit lover silhouettes (indigo left vs. gold right) reaching across the class divide, mirrored in frosted glass. |
| `14.00–18.96 s` | *"What happened to you,"* / *"why you're out on your own."* | `lonely_streetlamp_snow` + `winter_snowfall` | Volumetric sodium streetlamp cone cutting through falling winter snow as a lone coat silhouette walks slowly away. |
| `19.16–23.16 s` | *"Merry Christmas, please don't call."* | `estate_christmas_courtyard` + `longing_ring_pulse` + `winter_snowfall` | Glowing arched manor window with silhouette gazing out + 12-tier Nordic pine + 62 fairy bokeh lights + golden crown star + crimson unanswered-call ripples. |
| `23.34–26.96 s` | *"Merry Christmas, I'm not yours at all."* | `estate_christmas_courtyard` + `winter_aurora_parting` + `winter_snowfall` (+ `reflection: true`) | Glacial teal & midnight violet northern aurora ribbons rising behind the pine tree + frosted glass reflection. |
| `26.88–33.50 s` | *"Merry Christmas, please don't call."* (`is_finale: true`) | `estate_christmas_courtyard` + `longing_ring_pulse` + `winter_snowfall` (+ 5-layer 3D echo + bokeh orb) | Climax 3D receding poetic echo, then symmetric finale pull-back framing the full closing whisper beneath the blazing crown star and artist footer before velvety fade-out (`32.72–33.48 s`). |
