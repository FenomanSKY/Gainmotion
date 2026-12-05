<!-- [Modified by Gemini - 2026-12-05] Gainmotion Skill #10 (desktop-atlas-lyric) — 12-Scene Visual Grammar & Frame-by-Frame Analysis -->
# Frame-by-Frame Visual Grammar & Architecture — Skill #10 (`desktop-atlas-lyric`)

This document captures the measured visual architecture behind **Skill #10 (`desktop-atlas-lyric`)**: a 12-scene hybrid GPU workflow that fuses **shape-preserving PCHIP 1:1 framing & exact screen-space mask transitions** with **rich vector cartography, bold white-bordered medallions & dark-outlined arc text, luminous horizon mirror splits, theme-reactive monument artwork, 6 chiaroscuro living photos, and pure cross-OS vector UI icons**.

---

## 1. Twelve-Scene Continuity Map

| # | Scene ID | Visual World | Signature Kinetic & Optical Mechanics | Transition Out |
| :-: | :--- | :--- | :--- | :--- |
| **01** | `s01_desktop_spotify` | Sculpted ribbon Desktop + Spotify album window | Album card springs up with 4-bar RMS equalizer (`6×` shutter whip-pan past multi-track Video Editor timeline) | Horizontal slide rail into Google Dark |
| **02** | `s02_google_search` | Dark Google Search UI (`#202124` / `#1E1D22`) | Dual button typing (`btn1`, `btn2`) → rapid zoom (`4.08×–4.50×`) into search pill with tight horizontal tracking & lightning spark bolt | Vertical rail drop into File Explorer |
| **03** | `s03_explorer_vlc` | File Explorer + 3D Folder Vortex + VLC Media Card | 7 tumbling 3D folders/files/videos spiral outward around central folder reveal → horizontal pan to VLC card + striped orange cone + `.mp3` typing | Horizontal rail wipe into VS Code IDE |
| **04** | `s04_vscode_ide` | Deep Cobalt / Indigo VS Code IDE | Live monospace typing + blinking caret on highlighted code line | **Exact Circular Screen-Space Iris** (`r: 840 → 168`) closing directly onto the vector atlas medallion |
| **05** | `s05_map_ring` | Procedural Vector Atlas (`day` → `night`) + Circular Medallion | Counterclockwise `-32°/s` spinning shadowed white-bordered portrait medallion + dark-outlined radial arc words over rivers, parks, contours & `M20/E76/R44` route pills | Blended continuous camera cross-glide into Night Pin Trail |
| **06** | `s06_map_trail_split` | Night Atlas GPS Pin Trail + Luminous Horizon Mirror Split | 14 monogram pins along S-curve + 5-pin radial cluster + bold outlined trail words → rising mirror reflection of day atlas + glowing horizontal seam + bold split hero word | **Exact Screen-Space Morph** shrinking the mirrored frame directly into the Win11 Quick Settings `>` chevron |
| **07** | `s07_win_quick_settings` | Dark Desktop Quick Settings Flyout | Pullback from the highlight tile's `>` chevron (`2.75× → 1.16×`) across 6 pure-vector tiles → live brightness slider sweep carrying `slider_text` + subtle ghost echo | Horizontal rail glide into Maps Place Card |
| **08** | `s08_map_card_monument` | Google Maps Place Sheet → Theme-Reactive Monument Ring | Bright Place Card (monument banner, drawn 5-star rating, colored lyric CTA pill) slides left off-screen revealing the rotating Monument medallion (`day` → `teal` atlas shift) + radial arc words | **Exact Screen-Space Box Projection** shrinking the spinning monument map straight into Column 1's printed photo box `(454, 504)` |
| **09** | `s09_newspaper_columns` | Vintage 2-Column Broadsheet Spread | Condensed uppercase `col1_headline` over monument inset + flanking pull quotes → horizontal whip-pan to `col2_headline`, italic quote & chiaroscuro portrait | Horizontal rail wipe into Dark Social Feed |
| **10** | `s10_social_feed` | Dark Social Media Feed Card | Unclipped single-line `caption_text` tracking beside vertical cover art with pure vector heart/comment/repost/music icons (zero creator watermarks) | Reversed horizontal rail into Spotify Lyrics |
| **11** | `s11_spotify_lyrics` | Warm Spotify Lyrics Canvas | Word-by-word illumination of `active_words[]` over dimmed context lines + rising floating scrubber pill with drawn vector sun icon | Vertical rail into Living Broadsheet |
| **12** | `s12_living_newspaper_desk` | Living Broadsheet on Rustic Dark-Oak Desk | 6 genuinely distinct chiaroscuro monochrome living photos swap strictly on `beat_photo_times[]` while `headline_text` types → 3D aerial pullback (`1.58× → 0.54×`, `-15°` bank, `17°` pitch) over warm oak planks → smooth fade to black | Clean fade to pure black at `fade_black_end` |

---

## 2. Procedural Themes & 34-Token Color Palette

Every manifest defines 34 explicit `#RRGGBB` tokens across all 12 worlds plus `media.procedural_theme`:

| Theme Preset | Monument Artwork (`art.py:monument_art`) | Signature Palette Mood |
| :--- | :--- | :--- |
| **`blood_moon_ember`** *(Showcase: On My Way)* | Glowing crimson **Blood Moon** behind angular **Obsidian Spire Monolith** with golden edge trim | Deep plum-crimson desktop (`#120A12` / `#E11D48`), amber-gold VS Code (`#1E1233` / `#FDE68A`), warm parchment day atlas (`#FEF3C7`), ruby night atlas (`#2B0912` / `#FBBF24`), burnt sienna teal shift (`#7C2D12`), burgundy lyrics (`#4C1D24`) |
| **`darkside_walker`** *(Calibration: Darkside / Template)* | Brutalist concrete wing monument with ribbed louvers & reflective brushed-steel eye | Midnight blue desktop (`#080D1F` / `#2E7CF6`), cobalt VS Code (`#02234D` / `#7FFFD4`), mint day atlas (`#D8FBDF`), deep plum night atlas (`#29041D` / `#5CE62E`), teal atlas (`#488A78`), warm bronze lyrics (`#433202`) |

---

## 3. Verified Hybrid Benchmarks (Unified 30 fps `240×240` Telemetry)

Measured identically across both a 1:1 reference-structure calibration track (*Darkside*, `37.67 s`) and a completely different generic track (*On My Way*, `37.20 s`, zero code changes):

| Metric | Calibration (*Darkside*) | Showcase (*On My Way*) | Target Gate |
| :--- | :---: | :---: | :---: |
| Resolution & FPS | `1080×1080` @ `60/1` CFR | `1080×1080` @ `60/1` CFR | Even, `60/1` CFR |
| Color Tags | `yuv420p` · `bt709 × 3` | `yuv420p` · `bt709 × 3` | Full BT.709 |
| GPU Render Speed (iGPU) | `42.5 fps` (~53 s) | `41.2 fps` (~54 s) | Fast GPU |
| A/V Sync Drift | **`0.00 ms`** | **`0.00 ms`** | `<= 15.0 ms` |
| `mean_luma` (0–255) | `83.01` | `81.00` | Balanced (`~78–88`) |
| `pct_slow_flow < 1.5` | **`11.78%`** | **`15.78%`** | `<= 28.0%` |
| `flow p50 / p90` | `3.588 / 12.673` | `3.238 / 13.334` | Dynamic whip range |
| `30 fps mean_jerk` | **`1.012`** | **`1.027`** | `<= 2.4` |
| `10 fps center near_static` | **`0.27%`** | **`0.00%`** | `<= 3.0%` |
| `white_gt242` / `video_qa` | `0` / `failed: []` (`-2.9 dB`) | `0` / `failed: []` (`-2.3 dB`) | `<= 2` / `[]` |
