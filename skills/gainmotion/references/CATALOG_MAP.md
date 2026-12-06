<!-- [Modified by Gemini - 2026-12-05] Self-Contained Catalog Routing Matrix for Gainmotion Launcher (/gainmotion) — 3 Categories (#01–#11) -->
# Gainmotion Catalog & Routing Map (`CATALOG_MAP.md`)

> Self-contained quick-reference matrix used by `skills/gainmotion/SKILL.md` so AI agents can run the **3-Step Creation Workflow** (`Pick Skill → Pick Audio/Narrative Source → Adapt Visuals & Pick Assets`) accurately across all three categories, even when installed standalone.

---

## Universal Workflow Order (All Skills)

1. **Skill First:** Choose Category (`Motion Text`, `Preset Edit`, or `Product Launch`) and Skill (`#01`–`#11+`).
2. **Source Second:**
   - *Motion Text & Preset Edit:* Choose **User's Own Song** (local file, link, or title + segment) vs **AI-Selected Song** (AI suggests 2–3 fitting tracks for approval), then analyze the lyrics, emotion, imagery, and dynamics.
   - *Product Launch:* Define the **Product Identity & Core Pitch** plus **Voiceover/Music Source** (user's own audio vs AI script + TTS/ambient bed).
3. **Adaptive Visuals & Assets Third:** Every skill adapts its backgrounds, colors, props, code metaphors, UI text, icons, and scene pacing to the requested song or product, then confirms the assets to use before rendering.

---

## Category 1 — `Motion Text` (`motion-text`)

| ID | Slug | Best Used When User Wants... | Default Format | Engine | Song-Adaptive Visuals & Asset Intake (Step 3) |
| :-: | :--- | :--- | :--- | :--- | :--- |
| **`#01`** | `motion-text` | Stylish 3D VSCode kinetic code-poetry with crimson block cursor, swoop arcs, IntelliSense popup, glass reflection, and 3D echo tunnel | `1080×1920` · `60 fps` | CPU (Python + OpenCV + NumPy Float32 Bloom) | Coding language (`TS/JS`, `Python`, `Rust`, `Go`), song-matched color theme, code-poetry metaphors & climax timing adapted to lyrics |
| **`#02`** | `vscode-oled-lyric` | Authentic macro-filmed OLED VS Code screen with RGB sub-pixels, mirror reflection, red squiggles, and Integrated Terminal outro | `1080×1920` · `60/120 fps` | CPU (Python + OpenCV AVX2 Homography + DOF) | Coding language (`Rust`, `TS`, `Python`, `Go`), target FPS (`60`/`120`), song-adapted filename/workspace, conflict squiggles, IntelliSense choices & Terminal outro |
| **`#03`** | `poetic-spotlight-lyric` | Romantic/literary one-take serif lyric video with **zero coding UI**, sweeping golden spotlight, and **21 A24 atmospheric bokeh worlds** switching rapidly (`2.5–5.0 s`) to match each lyric | `1080×1920` · `60 fps` | CPU (Python + OpenCV + NumPy Float32 Bokeh) | Dynamic lyric-reactive world choreography across 21 built-in A24 worlds (13 universal + 8 classic, or custom worlds), song-matched serif ink roles & highlight length |
| **`#04`** | `os-world-lyric` | World-building multi-app 3D macOS/iOS journey across 10 interactive surfaces (VS Code, iMessage, Pages, Notes, Vinyl EQ, Calendar, Control Center sliders, Symbolic Poster, Lock Screen) | `1080×1080` (any even dims) · `60 fps` | **OpenGL 3.3 GPU** (`ModernGL`, 6× full-shutter) | Procedural song-matched sprites vs user-supplied album cover / custom PNG icon overrides, aspect ratio (`1:1`/`9:16`/`16:9`), and semantic adaptation across all 10 OS apps |
| **`#06`** | `kinetic-3d-sculpture` | Zero-pause one-take 3D extruded kinetic typography sculpture in **2 built-in modes**: **`stacko`** (structured `90°` interlocking tower) & **`open`** (free-flow multi-angle scatter), with SDF + triangular 3D walls, 18 C² camera moves, floor-tilt, 3-row echo stacks, Z-fly-through climax & Cobalt-Blue flares | `1920×1080` 16:9 (any even dims) · `60 fps` | **OpenGL 3.3 GPU** (`ModernGL`, 6× shutter blur) | 3D layout mode (`stacko` structured tower vs `open` free-flow scatter), song-matched dual-tone ink/dome/flare palette vs classic crimson+cobalt, canvas aspect ratio (`16:9`/`9:16`/`1:1`), and optional custom bold geometric font |
| **`#09`** | `editorial-loop-lyric` | Auto-theme 7-act theatrical seamless editorial lyric loop: orbital opener + whip-pan, serif → `-106°` light card flip + flying bars, 6 code-only procedural corridors + 3 portals/6 emblems + `-10°` GPU shutter, 6-line stacked monument + warm film burn, 3D Z-woven calligraphy ribbons + snap zoom-out, 38 DoF 3D vortex props, and mathematically closed Act 1↔Act 7 loop | `1440×1080` 4:3 (any even dims) · `60 fps` | **OpenGL 3.3 Float16 HDR GPU** (`ModernGL`, `4×–8×` shutter blur, 100% code-only assets) | Automatic lyric-driven world (`theme_mode: "auto"` across 6 code-only worlds; English `mood_hint` for non-English songs) vs pinned world + `theme_overrides`, aspect ratio (`4:3`/`16:9`/`1:1`/`9:16`), and optional `posterize_fps` |
| **`#10`** | `desktop-atlas-lyric` | 12-world desktop OS, vector cartographic atlas & living broadsheet lyric film: sculpted Desktop + Spotify, Google dark pill tracking, 3D Explorer folder vortex + VLC, VS Code IDE → circular atlas iris, procedural vector maps (rivers, parks, contours, `M20/E76/R44` pills) + shadowed medallions & dark-outlined arc text, night GPS pin trail + luminous horizon mirror split morphing straight into Win11 Quick Settings `>`, Maps Place Card + theme-reactive monument ring → projected 2-column broadsheet, Dark Social Feed, Spotify Lyrics + vector scrubber, and 6 chiaroscuro beat photos pulling back onto a rustic dark-oak desk | `1080×1080` 1:1 (any even dims) · `60 fps` | **OpenGL 3.3 GPU** (`ModernGL`, `4× MSAA`, `4×–6×` Float16 shutter, PCHIP splines, 24 pure PIL vector icons) | Procedural visual theme & 34-token palette (`blood_moon_ember` / `darkside_walker` / custom) vs optional relative image overrides (`avatar`, `album_cover`, `monument`, `wallpaper`, `news_photos[]`), and canvas aspect ratio (`1:1`/`9:16`/`16:9`) |
| **`#11`** | `noir-halation-lyric` | Hybrid 2D-on-footage / sculptural 3D-in-void 35mm darkroom noir halation lyric film (`v2.0`): alternates glow-in-the-dark 24-slice metallic 3D monoliths (`P/D/S/R`), giant hollow `"O"` portal fly-throughs, continuous `C¹` PCHIP camera orbits, cyan-mint + champagne-rose halation, and cross-segment 35mm film burns in empty obsidian void (`>= 65%`) with strictly flat orthographic 2D negative-space prints (`G == 0.0`) on sparing real cinema footage (`.mp4`/`.webm`) & real photography (`.jpg`/`.png`) graded into 35mm panchromatic monochrome (`<= 35%`, `0` consecutive footage blocks), plus 17 segment types & 15 offline fallback plates | `1440×1080` 4:3 (any even dims) · `60 fps` | **OpenGL 3.3 GPU** (`ModernGL`, `4× MSAA`, `4×–12×` Float16 shutter, 24-slice 3D bevel + orthographic flat `GLYPH2D`, direct GPU BT.709 YUV420P pack) | Mode (**Hybrid 2D-on-Footage / 3D-in-Void v2, Recommended** vs Classic 2D), sparing real media (`footage_path` vs 15 built-in `plate` fallbacks), halation mood (`#7CE6F5` cyan-mint + champagne-rose / winter slate), and canvas aspect (`4:3`/`16:9`/`9:16`/`1:1`) |

---

## Category 2 — `Preset Edit` (`preset-edit`)

| ID | Slug | Best Used When User Wants... | Default Format | Engine | Song-Adaptive Visuals & Asset Intake (Step 3) |
| :-: | :--- | :--- | :--- | :--- | :--- |
| **`#05`** | `social-ui-edit` | Viral phone/social-UI portrait montage (iOS SMS, 3D Glass Clock behind cutout, 2-stage Cinema Letterbox CD-R, 4-strip collage, IG 2-up carousel, WhatsApp Dark Status, IG Stories, 3×3 Library isolated 1-tile column reels, full-bleed Color & B&W editorial climax) | `1440×1080` 4:3 (any even dims) · `60 fps` | **OpenGL 3.3 GPU** (`ModernGL`, 38 curves, 4× shutter, JPG/MP4/WebM) | Media asset source (User Photos+Clips / User Photos Only / AI CC-BY solo media), 3D Clock cutout (Yes/No), preset length (Full 2-Cycle 30s / Single-Cycle 15s / Custom), aspect ratio (`4:3`/`1:1`/`9:16`), subject identity & in-app text synced to chosen song |
| **`#07`** | `cobalt-paper-pop` | Fluid high-key studio paper & royal cobalt Y2K Polaroid preset edit (circular iris + 3D tilted Spotify lyrics card, kinetic cobalt band + crossing double-helix + calligraphy script pill, persistent 3D floating Polaroid gallery + multi-card zoom-out showcase, S-curve spline + 3-layer flicker headline, giant dual-line pan + halo-free white-on-cobalt rewind inversion) | `1088×1344` portrait (any even dims) · `60 fps` | **OpenGL 3.3 GPU** (`ModernGL`, `4× MSAA`, `6×` tent shutter, SDF shaders) | Polaroid mode (4–6 User Portraits full-bleed cover crop / Procedural Cobalt Posters / Template `?` slots), signature cobalt vs song-matched custom accent palette, canvas aspect (`1088×1344`/`9:16`/`1:1`), and 5-act lyric splits synced to chosen song |

---

## Category 3 — `Product Launch` (`product-launch`)

| ID | Slug | Best Used When User Wants... | Default Format | Engine | Product-Adaptive Visuals & Asset Intake (Step 3) |
| :-: | :--- | :--- | :--- | :--- | :--- |
| **`#08`** | `saas-product-launch` | Minimalist 9-scene SaaS/app launch commercial: 2-word opening reveal → sonar radar iris into procedural vector city map → 3 tactile app tiles on a live Bezier ribbon → 6 scattered browser tabs → kinetic scale-zoom typography → dark CRT phosphor scanline interlude → 3D-tilted smartphone mockup + 5 orbiting badges → 3 stacked pastel value cards + headline → tactile brand icon & 2-word tagline lockup | `1920×1080` 16:9 · `60 fps` | **OpenGL 3.3 GPU** (`ModernGL`, `4× MSAA`, procedural radar iris/CRT/3D perspective shaders) | Brand logo (`logo_image_path` PNG vs procedural `monogram`/`obsidian_crystal`/`notion_cube`), brand accent & pastel card palette, voiceover/music track (`audio_path`), and custom 9-scene UI/feature copy tailored to the launched product |

---

## Dynamic Discovery for Future Skills (`#12+`)

Whenever running inside a cloned Gainmotion repository or full plugin installation, also check `skills/*/SKILL.md` for any newer skills beyond `#11` and group them automatically under their `metadata.category` (`motion-text`, `preset-edit`, or `product-launch`) before displaying Step 1 of the picker.
