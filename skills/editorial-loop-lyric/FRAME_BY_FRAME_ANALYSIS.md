<!-- [Modified by Gemini - 2026-12-05] Gainmotion Skill #09 (editorial-loop-lyric) — Visual Grammar, 7-Act Choreography & 6 Concept Worlds Analysis -->
# Frame-by-Frame Visual Grammar & 6 Concept Worlds — Skill #09 (`editorial-loop-lyric`)

This document captures the measured theatrical grammar behind **Gainmotion Skill `#09` (`editorial-loop-lyric`)** — explaining why the 7-act rhythm, optical shutter/film-burn transitions, and lyric-driven concept world switching feel alive across both 30-second dark editorial loops and 45-second romantic pop choruses without stiffness or theme clashes.

---

## 1. Seven-Act Theatrical Loop Grammar

Every video is structured into **7 continuous acts** whose transitions share physical visual bridges and mathematically close back to the opening frame:

| Act | `type` | Core Visual Event | Camera & Transition Bridge |
| :---: | :--- | :--- | :--- |
| **1** | `orbital_opener` | Minimalist curved orbital arc (`phase = 0.0`) sweeps in; centered bold display `headline` + glowing accent `subline` emerge letter-by-letter while dual silk light ribbons flow on longer openers (`act_dur > 3.2 s`). | Continuous arc-pan + dolly zoom + RMS breathing (`+2.8%`) → subtle anticipation pullback (`-4.5% W`) → **high-velocity horizontal whip-pan (`+148% W`)** with bridging accent ribbon into Act 2. |
| **2** | `serif_card_flip` | **2A–2B (Dark Editorial):** Brush `script_lead` sweeps into high-contrast editorial `serif_main` (staggered vertical baseline offsets) + accent `serif_accent` with delicate cinema dust & dual silk ribbons.<br>**2C (Light Inversion):** Entire dark stage shrinks & rotates `-106°` as a tumbling card over a bright parchment/white void while diagonal perspective `card_flip_word` glides across.<br>**2D (Kinetic Bars):** 6 perimeter striped shards burst outward around a tilted hero bar carrying `bars_word`, as an architectural monolith rises from bottom-center. | Overlapping S-curve pan + crane-down tilt → continuous rotational card collapse (zero hard cut) → rising monolith & floor wipe directly into Act 3's vanishing point. |
| **3** | `corridor_portal` | **3A (Architectural Corridor):** Depth-looping 100% code-built corridor tailored to the song's concept world (6 distinct architectures) framing `corridor_script` + `corridor_serif`.<br>**3B (Portal & Emblem):** Vertical crane-down handoff into one of 3 architectural facades topped by an animated concept-matched emblem (`sunburst_heart`, `cross_window`, `crescent_star`, `vinyl_sun`, `broken_prism`, `diamond_core`) + 3-tier stacked typography.<br>**3C (Slanted Shutter):** Screen-space `-10°` twin black shutter blades close smoothly; if the breath window exceeds `0.90 s`, soft atmospheric light-veil + silk ribbon + drifting ghost echoes keep the beat alive with zero dead black freeze. | Vertical crane handoff (`offset_y`) → living micro-sway zoom on long portals → GPU `gl_FragCoord` `-10°` shutter close. |
| **4** | `stacked_monument` | Up to 6 tall condensed monument lines stack vertically (auto-fitted inside `[10%..90%] H` & `[8%..92%] W`) surrounded by drifting blurred `ghost_echoes` (`3.2×` parallax on long acts), ambient guide ribbon, and twin diagonal ribbon slashes (accent behind, crisp white across center). | Sweeping diagonal arc-push (`zoom 0.72 → 1.16`, roll `-2.8° → +2.4°`) → **organic GPU film burn** (warm midtone bloom → brief hot white flash plateau `0.20 s`) revealing handwritten `reveal_word`. |
| **5** | `ribbon_calligraphy` | **5A (Pen-Follower Calligraphy):** Smooth left-to-right write-on of `upper_script` + accent `lower_script`, escorted by an early calligraphic guide ribbon before **3 luminous RMS-reactive 3D Z-woven ribbons** enter.<br>**5B (Hero & Snap Zoom-Out):** Sweeping pen pan arrives at `hero_script` woven behind ribbon 2 and in front of ribbons 0 & 1 → razor-sharp `55 ms` **snap zoom-out (`1.13 → 0.43`)** exposing the full triple-ribbon tapestry + quiet `corner_text` whisper. | Multi-axis pen-follower camera (`cam_x`, `cam_y`, `cam_rot`) + RMS-driven ribbon wave amplitude → crisp snap zoom-out + gentle fade into Act 6. |
| **6** | `vortex_3d_props` | True 3D OpenGL perspective vortex (`FOV 46°`) of **38 concept-matched code-only 3D props** sorted back-to-front across 3 pre-baked optical DoF tiers (`sharp` heroes, `mid-blur` orbits, `bokeh` foreground/deep rings) with quiet bottom-center italic `subtitles`. | Sweeping orbital 3D camera (`cam_x/y/z/roll`) + smooth C² depth surges at `zoom_pulses[]` + RMS-accelerated orbital phase (`_music_phase`). |
| **7** | `loop_outro` | Act 6 vortex dissolves gently as the exact Act 1 orbital arc eases smoothly into `arc_phase == 0.0` at `t == duration_s`. | Mathematically continuous frame parity between `t = duration_s` and `t = 0.00 s` for seamless infinite social looping. |

---

## 2. Six Auto-Theme Code-Only Concept Worlds (`auto_theme.py`)

When `"theme_mode": "auto"` is active (the default), the engine scores the song title, `mood_hint`, and all act lyrics to select one of **6 cohesive, non-clashing visual worlds** — changing the palette, Act 3A corridor geometry, Act 3B portal facade + animated emblem, and Act 6 3D props simultaneously:

| # | World ID | `bg_void` / `bg_invert` | `text_accent` / `arc_color` | Act 3A Corridor (`corridor_style`) | Act 3B Portal & Emblem | Act 6 3D Props (`vortex_prop_style`) |
| :-: | :--- | :---: | :---: | :--- | :--- | :--- |
| **1** | `golden_romance_youth` | `#07050B` / `#FFF9F0` | `#EC5B78` / `#E8B858` | `playground_arches` *(sunlit golden arches + volumetric rays + swaying swing)* | `sunburst_pavilion` + `sunburst_heart` | `love_letter_polaroid` *(2 variants: Wax-Sealed Love Letter + Framed Polaroid)* |
| **2** | `haunted_noir_winter` | `#000000` / `#FFFFFF` | `#B60D1C` / `#CCCCCC` | `nested_halls` *(4 nested olive-gold rectangular gallery frames)* | `gothic_colonnade` + `cross_window` | `ticket_stub` *(perforated vintage diagonal-striped ticket)* |
| **3** | `celestial_midnight_dream` | `#040611` / `#F2F7FF` | `#5A9BFF` / `#B8D0FF` | `astrolabe_rings` *(concentric counter-rotating celestial rings + compass ticks)* | `lunar_observatory` + `crescent_star` | `celestial_card` *(midnight constellation tarot card)* |
| **4** | `nostalgic_analog_memory` | `#090604` / `#FFF7EB` | `#E57A3C` / `#E6C17A` | `cinema_aperture` *(depth-looping 35mm film-gate sprocket frames)* | `sunburst_pavilion` + `vinyl_sun` | `cassette_tape` *(analog audio cassette with twin spools & Side A label)* |
| **5** | `heartbreak_crimson_rain` | `#05060A` / `#F5F7FA` | `#D42648` / `#A6B5C9` | `rain_blinds` *(receding window mullions + falling diagonal rain streaks)* | `gothic_colonnade` + `broken_prism` | `hourglass_prism` *(geometric glass hourglass & crimson crystal prism)* |
| **6** | `neon_cyber_pulse` | `#04050B` / `#F7FBFF` | `#FF2E7E` / `#5CE6FF` | `prism_tunnel` *(counter-rotating octagonal neon prism tunnel)* | `lunar_observatory` + `diamond_core` | `neon_pass` *(glowing neon waveform VIP access card)* |

---

## 3. Anti-Stiffness & Optical Craft Findings

1. **Duration-Adaptive Choreography (`is_long`):** Short 30-second edits stay razor-tight, while longer 40–50-second songs automatically engage wider camera sweeps (`sway_amp = 1.0`), counter-sweeping silk guide ribbons, stronger Act 4 ghost parallax (`3.2×`), an early Act 5A calligraphic guide trail, and brighter deep Act 6 props (`dim: 1.0 → 0.68`) — keeping 30 fps optical flow active (`pct_slow_flow_lt_1_5 ~ 31%`, far below the `38%` ceiling) while preserving silky low jerk (`0.74–1.04`).
2. **Zero-Bokeh-Clutter Rule:** Atmospheric depth comes from a **smooth GLSL directional light-veil** (`atmo_strength: 0.044–0.066`) rather than noisy glowing dust circles, keeping typography razor-sharp and editorial.
3. **Zero-Clip Auto-Fit Framing:** Every multi-glyph and single-quad headline calls `_safe_fit_scale(span_w, max_zoom, margin_frac)` using exact measured pixel bounds (`measure_glyph_span`) so long lyrics on non-reference songs never clip horizontal or vertical edges even at peak dolly zoom.
4. **Proportional Resolution Scaling (`self.res_s = H / 1080.0`):** Every font size, blur radius, and portal emblem radius (`H * 0.042`) scales cleanly with canvas height so lower-resolution previews (`720×540`) and full renders (`1440×1080`, `1920×1080`, `1080×1920`) maintain identical visual balance with zero emblem/text overlap.
