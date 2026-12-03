<!-- [Modified by Gemini - 2026-12-03] Forensic 10-Scene Reference Dissection & Semantic Adaptation Blueprint for Gainmotion Skill #04 (os-world-lyric) -->
# Frame-by-Frame Reference Analysis & Blueprint (`os-world-lyric` — Skill #04)

This document records the motion-editor dissection behind Skill `#04` (`os-world-lyric`), derived from decoding all **877 frames** (`34.656 s`, variable-interval `~24 fps` HEVC capture of a square `1:1` programmatic Python render featuring `Full 6x subframe MV render`) and translating every camera cue, UI surface, transition shader, and symbolic element into a 100% generic OpenGL 3.3 engine.

---

## 1. Anatomy of the Ten 3D OS Surfaces

| # | Scene `type` | Reference Observation (Frame-by-Frame) | Coded Architecture in `os-world-lyric` |
| :-: | :--- | :--- | :--- |
| 1 | `title_card` | Square album sleeve paired with glowing sparkle glint above wide all-caps title baseline; dissolves/sweeps directly into the code editor. | Procedural etched solar-mountain print sleeve (`art.album()`, overridable via `"cover"`), orbital rings (`materials.orbit()`), sweeping diagonal glint, centered bold title + gold hairlines + artist + italic edition line. |
| 2 | `vscode_3d` | Dark+ macOS window (`● ● ●`, tab, gutter `1..4`) tilted in 3D perspective. Characters appear per vocal cue with authentic Dark+ syntax classes while the camera tracks the caret continuously and glides down on line breaks. Exits with a **diagonal bright light-slash** (`F115–F126`) + 3D card shear. | `materials.editor()` + `scenes.vscode_3d()`. Authentic VS Code Dark+ palette (`keyword #569CD6`, `function #DCDCAA`, `type #4EC9B0`, `string #CE9178`, `control #C586C0`, `accent #F44747`, `plain #D4D4D4`). Discrete glyph visibility paired with continuous overlapping caret/baseline camera ramps (`scenes.camera()`). Exits via GPU `slash` shader (`effect == 1`) combining bright gold slash core + soft bloom + `745 px` 3D horizontal shear. |
| 3 | `imessage_chat` | Dark chat card; incoming grey bubble appears on the left, then camera whips horizontally right to track the glowing outgoing reply bubble (`F169–F181`), followed by a vertical lift into bright paper (`F207–F218`). | `materials.chat()` + `bubble(outgoing=False/True)` with directional tails, 3-dot animated typing indicator before cue 0, elastic bubble entry, delivery receipt (`Delivered`), dedicated reply pan (`x: -93 -> +85`, `y: -47 -> +57`), and `lift` transition out. |
| 4 | `pages_document` | Bright warm cream paper creates crisp tonal contrast after dark chat. Editorial serif text types per word; key phrases turn colored italic with growing underline while multi-depth rose petals drift in foreground parallax (`F309–F323`). | `materials.document()` with macOS toolbar, section header, copperplate botanical corner sketch, and signature. Underlines grow dynamically with typed phrase width; 22 depth-sorted drifting 3D petals (`art.petal()`) and sparkles (`z = 48..158`) flutter across foreground depth. |
| 5 | `apple_notes` | Dark charcoal Notes UI with status bar clock, golden `< Notes` / `Done`, high-contrast bold lines, and glowing golden vertical caret (`|`). In the *Perfection* showcase, Notes is placed right after Pages so the intimate confession *"Oh my darling, you are"* lands in a personal note. | `materials.notes()` with ruled dark paper and bottom formatting icons; bold character-by-character typing with pulsing golden caret (`#ffc789`) jumping cleanly between lyric groups + italic personal sign-off. |
| 6 | `vinyl_player` | Frosted deck on left with rotating vinyl disc, live vertical equalizer bars, and progress line; right column shows dimmed context lines and bright word-synced active lyrics; exits via warm exposure flash (`F388–F393`). | `art.vinyl(cover)` specular-grooved disc spinning continuously (`rot = 0.77 * u`) using the song's cover on its center label; **40 vertical equalizer bars** sampling lagged `song["amplitude"](t)` history; right-column karaoke highlight (`#ffc789` active → `#fff0d9` sung); exits via GPU `flash` shader (`effect == 3`). |
| 7 | `calendar_card` | Light-mode macOS Calendar grid; event popup rises onto the grid with a minimalist stick figure perched on the top rim of the card; glowing circular icon appears and zooms to lock screen-space coordinates before cut (`F467–F490`). | `materials.calendar_grid()` dynamically builds any `[year, month, day]` grid; `materials.event()` slides upward with `sitterDark` anchored cleanly on the card rim (`hip contact = (51, 88)`); shared `starbutton` icon blooms at `(789, 525)` while camera zooms to `3.75×` and flattens tilt to zero. |
| 8 | `control_center_bento` | Seamless circular-icon match-cut (`F494–F499`) expands from the locked glowing icon into a frosted dark Bento dashboard containing Focus pill, mini Now Playing card, and **2 animated vertical percentage sliders**. | Auto-paired with preceding `calendar_card` (`Film.pairs`): starts at `zoom = 3.75×` locked on `(233, 357)` with zero tilt so the star icon preserves exact screen center and diameter across the `match` cross-blend, then pulls back into the full Bento grid while dual sliders animate from `from%` to `target%` on exact word cues with automatic dark/light contrast text switching. |
| 9 | `symbolic_poster` | Multi-depth typographic poster with giant dimmed background letters, glowing central emblem, stick figures on a horizon rule, and bottom lyric line. | Giant condensed 2-line backdrop (`z = -102 / -92`), rotating orbital rings (`z = -13`), breathing central `heart` (or custom PNG via `"materials"`), optional 9 animated golden *kintsugi* stitches (`"stitches": true/false`), hand-holding `pair` figure, horizon line, and centered italic karaoke lyric. |
| 10 | `lock_screen_outro` | Oversized clock above glowing lyric line, translucent Now Playing pill at bottom with golden circular play button and perched sitting figure; gentle breathing zoom-out holds life until audio tail. | Slender `11:11` clock, giant tilted orbital rings, glowing italic climax word blooming on exact cue (`49.68 s` in *Perfection*), frosted Now Playing card with album art, golden play icon, `sitter` perched on card top with bobbing miniature heart, and GPU `iris` starburst entry (`effect == 5`). |

---

## 2. Motion Physics & 6× Subframe Shutter Integration

- **Continuous 3-Arc Camera Overlapping (`scenes.py`):** Every scene overlays three smoothstepped arcs `A = ramp(q, -0.22, 0.42)`, `B = ramp(q, 0.24, 0.76)`, and `C = ramp(q, 0.61, 1.17)` on top of multi-frequency sinusoidal breathing (`x`, `y`, `zoom`, `roll`, `yaw`, `pitch`). Because each arc engages around ~72% of the previous arc's travel, velocity never drops to zero (`10 fps FULL/CENTER near_static = 0.00%`).
- **6× Subframe `180°` Shutter Motion Blur (`render.py` + `compositor.py`):** On fast beats (or every single frame when `--full-shutter` is enabled), the compositor evaluates **6 sub-timestamps** evenly distributed across `[t - 0.25/fps, t + 0.25/fps]` into 6 GPU framebuffers (`self.sub[0..5]`), re-evaluating camera pose, particles, sliders, and transition shaders at each sub-sample before averaging in the `RESOLVE` fragment shader. This produces physically smooth motion blur and drives **30 fps `mean_jerk` down to `0.230` (FULL) / `0.449` (CENTER)**.

---

## 3. Semantic Emotional Alignment Case Study (*Perfection* — BBIBEEB)

Rather than blindly cloning the reference song's heartbreak tropes (broken red heart, rain, collapsed stickman), Skill `#04` demonstrates how the same 10-scene grammar adapts 100% to a warm, devoted love song (`53.60 s`, 12 lines / 63 words):

| Reference Motif (Heartbreak) | *Perfection* Showcase Adaptation (Devotion & Healing) |
| :--- | :--- |
| `pain.isNever(permanent)` / `killing(me)` | `function perfection(you) { const letter = "my song"; return mySong.playsFor(you); } // ♥` |
| Cold blue/grey winter chat | Warm twilight-plum & amber-gold chat (`Darling`, `Today 11:11`, `"All the poems"` → `"you never knew"`) |
| Cold lonely calendar & blue icon | Warm cream `December 11` calendar (`Written in the stars`), golden star icon match-cut |
| Sad slider percentages | `In my stars → 92%` and `Heals my scars → 100%` |
| Broken red heart + rain + collapsed figure | **Intact glowing enamel heart with golden *kintsugi* suture stitches** + **two joyful figures holding hands** under starlight |
| `12:00` lonely midnight lock screen | Romantic **`11:11`** lock screen with orbital starlight rings, glowing **`Perfection`**, and sitting figure with floating miniature heart |
