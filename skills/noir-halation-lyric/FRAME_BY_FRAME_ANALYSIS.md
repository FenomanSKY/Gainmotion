<!-- [Modified by Gemini - 2026-12-06] Gainmotion Skill #11 v2.0.0 (noir-halation-lyric) — Frame-by-Frame Hybrid 2D/3D Darkroom Analysis -->
# Frame-by-Frame Analysis — Skill #11 (`noir-halation-lyric` v2)

## 1. Visual Grammar & Hybrid 2D/3D Darkroom Signature

Skill `#11` v2 (*Luminous Counterform*) pairs **glow-in-the-dark sculptural 3D typography in empty obsidian voids** with **strictly flat orthographic 2D negative-space typography on sparing real-cinema footage**:

| Visual Dimension | Measured Target / Implementation |
| :--- | :--- |
| **Canvas Aspect & Frame Rate** | `1440 × 1080` (`4:3` academy cinema default, supports any even dimensions), constant `60/1 fps` CFR (`yuv420p` full `BT.709`) |
| **Alternating 3D-Void / 2D-Footage Ratio** | **`71.48%` Empty 3D Void** (`1,501 / 2,100` frames) alternating rhythmically with **`28.52%` Real-Media Flat 2D** (`599 / 2,100` frames across 4 non-consecutive scenes; 0 procedural plates, 0 AI images) |
| **Obsidian Emulsion Floor (`bg_hex`)** | `#0D0E10` with organic 35mm stock grain (`grain_amount: 0.024`) keeping `min_luma = 13.56` (`dark_lt10_frames == 0`) |
| **Glow-in-the-Dark Ink & Halation** | Warm ivory `#FDFCFA` lyrics wrapped in dual-tier separable cyan-mint halation (`#7CE6F5`, `halation_strength: 1.18`, `voidGlow = 1.18×` in empty dark void vs restrained `0.86×` on footage) |
| **Mood Color Shifts (`warmth`)** | Adaptive darkroom temperature per chapter: classic cold cyan-mint (`0.0`) → **warm champagne-rose (`+0.64`)** in `"house with rose red / Doors"` → **icy winter cyan (`-0.26..-0.28`)** in the climax and moonlit coda |
| **Sculptural 3D Monoliths & Portals** | High-res `480 px` `monumental` glyphs (`P`, `O`, `D`, `S`, `R`) extruded across **24 slices** (`depth: 0.24`), rendered with dark brushed-titanium front faces (`face_gain: 0.16..0.22`) and gleaming cyan-silver metallic side bevels (`gpu.py` + `optics.frag`) so foreground ivory lyrics pop effortlessly |
| **Strictly Flat 2D Footage Print** | When real footage or photography is active (`editorial_2d_print`), rendering routes through `layout2d.py` → `GLYPH2D` (`G == 0.0` strictly, `hasBevel == 0`) aligned cleanly in lower-left negative space (`x_rel: 0.065–0.09`, `y_rel: 0.65–0.88`), keeping faces, eyes, and silhouettes 100% open |
| **Cross-Segment 35mm Film Burns & Inversions** | Organic directional emulsion flares (`#CEB6A9`, `exit_burn` evaluated across adjacent segments around `peak_s`) plus crisp 2-frame white flashes and `1.0 - RGB` complementary negative inversions |

---

## 2. Motion Cadence & Camera Philosophy (`v2.0.0`)

- **Continuous Zero-Pause 3D Choreography in Void:** Every `sculpture_3d` act drives a `C¹` Fritsch-Carlson `PchipTrack` camera across smooth oblique yaw sweeps (`-22° → +22°`), diagonal rolls (`±4°`), forward Z-dollies, and a true **fly-through inside a giant hollow 3D `"O"` portal** (`dist 3.18 → 1.24`). `4× MSAA` + adaptive `4×/8×/12×` Float16 shutter accumulation keeps fast pans silky without ghosting (`mean_jerk_30fps_full = 0.898`, down from `1.336` in v1!).
- **Tripod-Calm Flat Print on Real Footage:** As soon as real cinema footage enters, the camera calms to organic 35mm gate weave (`0.18–0.28`) and crisp orthographic 2D ink so the viewer absorbs the human performance (ice couple, blinking 4K eye, corridor silhouette, moonlit lake) without competing 3D typography tilt.
- **Zero Static Dead Frames (`near_static_10fps_pct = 0.29%`, `video_qa longest_still_s = 0.0 s`):** Living 35mm film grain, 64 3D bokeh dust motes, continuous void orbits, and moving cinema clips keep every moment alive.

---

## 3. Complete 35.0 s Showcase Breakdown (`december_noir_halation_sample.mp4`)

| Time Window | Mode / Segment | Visual Layer | Typography, 3D Architecture & Optical Signature |
| :--- | :--- | :--- | :--- |
| **`00.00–02.65 s`** | **VOID 3D** (`sculpture_3d`) | Obsidian `#0D0E10` + 64 dust motes | Towering left brushed-titanium `"P"` monolith (`face_gain: 0.16`) framing left-aligned 3-tier `"Pain / IS NEVER / Permanent"` diagonal 3D sweep |
| **`02.65–05.15 s`** | **FOOTAGE 2D** (`editorial_2d_print`) | Real frozen-lake couple clip (`plate == 99`) | Strictly flat 2D lower-left print (`"BUT / tonight / it's kiLLing me"`), couple 100% open; exits via right-to-left cross-segment 35mm `exit_burn` (`peak_s: 5.15 s`) |
| **`05.15–07.43 s`** | **VOID 3D** (`sculpture_3d`) | Obsidian `#0D0E10` | Diagonal 3D terrace (`"I hope / YOU GET YOUR"`) with left-half `1.0 - RGB` negative inversion (`6.38 s`) |
| **`07.43–09.35 s`** | **VOID 3D** (`sculpture_3d`) | Obsidian `#0D0E10` | **Giant Hollow 3D `"O"` Portal Fly-Through** (`scale: 2.88`, `dist 3.18 -> 1.24`) cleanly framing centered glowing swash `"BaLLroom / fLoor"` inside the aperture |
| **`09.35–13.15 s`** | **VOID 3D** (`sculpture_3d`) | Obsidian + **champagne-rose** (`warmth: +0.64`) | Towering right `"D"` monolith framing left-aligned `"YOUR PERFECT / house with rose red / Doors"`, closing on crisp negative invert + white flash (`13.05–13.15 s`) |
| **`13.15–17.32 s`** | **VOID 3D** (`sculpture_3d`) | Obsidian `#0D0E10` | Two-stage Z-gallery (`"I'm / THE LAST THING / you'd reMemBer"` → flying ahead into `"IT'S BEEN / a Long / LONELY"`), welded by right-to-left 35mm `exit_burn` (`peak_s: 17.32 s`) |
| **`17.32–19.12 s`** | **FOOTAGE 2D** (`editorial_2d_print`) | Real 4K macro blinking eye (`use_eye_tint: true`) | Strictly flat 2D lower-left cheek print (`"A LONG / LoneLy / DECEMBER"`), keeping the iris and blinking lid 100% clear |
| **`19.12–19.52 s`** | **VOID** (`dark_breath`) | Living darkroom silver grain | `0.40 s` darkroom inhale pause (safely above `luma >= 13.56`) |
| **`19.52–22.35 s`** | **VOID 3D** (`sculpture_3d`) | Obsidian `#0D0E10` | Curving left `"S"` monolith + left-aligned `"I WISH I'D KNOWN"` (seeded scramble) / `"that LeSS / IS MORE"` + crisp invert (`22.25 s`) |
| **`22.35–25.48 s`** | **FOOTAGE 2D** (`editorial_2d_print`) | Real dark tiled corridor (`warmth: -0.15`) | Strictly flat 2D print hugging the dark left wall (`max_w_frac: 0.34`: `"but I waS / PaSSed Out / on the FLoor"`), leaving the central hallway & walking silhouettes unobstructed |
| **`25.48–28.74 s`** | **VOID 3D** (`sculpture_3d`) | Obsidian `#0D0E10` | Opening flash + towering right `"R"` monolith framing left-aligned `"That's / THE LAST THING / I reMemBer"` |
| **`28.74–32.45 s`** | **VOID 3D** (`sculpture_3d`) | Obsidian + **icy cyan** (`warmth: -0.26`) | Dramatic 4-plane Z-cascade climax (`"IT'S BEEN / a Long / LoneLy / DeCeMBer"`), welded seamlessly by left-to-right cross-segment 35mm `exit_burn` (`peak_s: 32.45 s`) |
| **`32.45–35.00 s`** | **FOOTAGE 2D** (`editorial_2d_print`) | Real moonlit pine lake photo (`warmth: -0.28`) | Animated letterbox (`0.0 -> 0.095`), lower-left `"DeCeMBer"` undergoing gentle reverse letter evaporation (`33.30–34.85 s`), and whispered `"NECK DEEP // DECEMBER"` epilogue |

---

## 4. Verified v1 vs. v2 Benchmark Telemetry

| Metric | Skill `#11` v1 (2D Classic) | Skill `#11` v2 (*Luminous Counterform* Hybrid) | Gate |
| :--- | :---: | :---: | :---: |
| Real-Media Ratio (2D Footage / 3D Void) | `~55%` footage / `0%` 3D | **`28.52%` flat 2D footage / `71.48%` sculptural 3D void** | `<= 35%` footage (**PASS**) |
| `mean_luma` / `min_luma` (`dark_lt10`) | `44.69` / `13.39` (`0`) | **`40.94`** / **`13.56`** (`0`) | `30–68` / `>= 10.5` (**PASS**) |
| Active Subject Flow (`p98` / `> 0.8`) | `0.778` / `49.48%` | **`1.162 px/f`** / **`62.73%`** | `>= 55.0%` (**PASS**) |
| Smoothness (`mean_jerk_30fps_full`) | `1.336` | **`0.898`** *(33% smoother!)* | `<= 2.40` (**PASS**) |
| `10 fps near_static` | `0.00%` | **`0.29%`** | `<= 2.5%` (**PASS**) |
| Unit Tests / A/V Drift / `video_qa.py` | `7/7` · `0.0 ms` · `failed: []` | **`10/10`** · **`0.0 ms`** · **`failed: []`** | All Pass (**PASS**) |
