<!-- [Modified by Gemini - 2026-12-05] Gainmotion Skill #11 (noir-halation-lyric) — Frame-by-Frame Darkroom Visual & Motion Analysis -->
# Frame-by-Frame Analysis — Skill #11 (`noir-halation-lyric`)

## 1. Visual Grammar & Darkroom Aesthetic Signature

Skill `#11` translates the **35mm darkroom monochrome halation lyric film** aesthetic into a deterministic, data-driven OpenGL 3.3 GPU studio:

| Visual Dimension | Measured Target / Implementation |
| :--- | :--- |
| **Canvas Aspect & Frame Rate** | `1440 × 1080` (`4:3` academy cinema default, supports any even dimensions), constant `60/1 fps` CFR (`yuv420p` full `BT.709`) |
| **Obsidian Emulsion Floor (`bg_hex`)** | `#0D0E10` (`#0D0E0E` default fallback) — subtle organic silver-halide grain (`grain_amount: 0.022–0.024`) keeps `min_luma >= 13.0` (`dark_lt10_frames == 0`) |
| **Warm Ivory Ink (`text_hex`)** | `#FDFCFA` crisp antialiased glyphs packed into a `4096×4096` GPU atlas |
| **Dual-Tier Halation (`halation_hex`)** | `#7ADCF0` (`#7DE3CC` default) composited via separable `1/4`-res near Gaussian (`0.0039·H`) + `1/12`-res far Gaussian (`0.0135·H`) |
| **Complementary Negative Inversion** | Exact `1.0 - RGB` flip in `optics.frag` (`inverse: 1..6`): converts `#0D0E10` darkroom ground into luminous off-white negative stock and `#7ADCF0` cyan halation into **warm peach-salmon bleed** |
| **35mm Film Burn (`burn_warm_hex`)** | `#CEB6A9` directional emulsion flare (`right_to_left` or `left_to_right`, `0.38–0.50 s`) welding adjacent typographic acts |
| **Real-Cinema Grading (`plate == 99`)** | Real `.mp4`/`.webm` clips & `.jpg`/`.png` photos converted via panchromatic luminance weighting, S-curve darkroom contrast, silver-cyan (`#566E76`) or neutral eye-slate (`#B2B2B8`) toning, and `warmth` (`-1.0` winter slate to `+1.0` rose ember) |
| **Inline Calligraphic Swash Typography** | Mixes ornate script swash glyphs (`swash_indices[]`, `1.32×` scale, `0.86×` x-condense) inline inside Baskerville/Garamond serif or bold sans display words (`Pain`, `it's kiLLing`, `BaLLroom`, `Doors`, `PaSSed Out`, `DeCeMBer`) |

---

## 2. Motion Cadence & Camera Philosophy

Unlike continuous 3D orbital camera skills (`#06`, `#10`), darkroom noir halation relies on **disciplined tripod-steady calm punctuated by razor-sharp kinetic impulses**:

- **Controlled Darkroom Calm (`pct_slow_flow < 1.5 = 82.84%`):** Holds the viewer's focus squarely on typography, grain breathing, and subtle real-cinema background movement (`flow p50 = 0.322 px/frame`) with **zero gratuitous shake**.
- **High-Contrast Kinetic Punctuation (`flow p90 = 3.505`, `diff_cv = 3.178`, `mean_jerk_30fps = 1.336`):** Energy erupts at exact vocal boundaries through:
  - 2-frame white exposure flashes (`0.034 s`) + 2-frame full or split-half negative inversions (`left_then_right` / `right_then_left` / top-half `invert_mode: 4`).
  - High-speed horizontal `whip_pan` (`blur_px: 96–125`) and vertical 35mm film-gate `projector_roll` (`blur_y: 118–132`, `wrap_tile: true`, subtle `gate_weave: 0.35`).
  - Smooth organic `exit_burn` sweeps (`0.38–0.50 s`) and seeded character scrambles (`eye_scramble`, `scattered_finale`, reverse evaporation `silver_coda`).
- **Zero Static Dead Frames (`near_static_10fps_pct = 0.00%`, `video_qa longest_still_s = 0.0 s`):** Living 35mm stock noise, micro zoom pushes (`1.00× → 1.045×`), and moving real-cinema B-roll guarantee every 100 ms window remains alive.

---

## 3. Complete 35.0 s Showcase Choreography Breakdown (`december_noir_halation_sample.mp4`)

| Time Window | Segment Type | Real Media Layer (`plate == 99`) | Typography & Optical Signature |
| :--- | :--- | :--- | :--- |
| **`00.00–02.45 s`** | `beat_flash` | Pure obsidian darkroom (`#0D0E10`) | `"Pain"` / `"is"` / `"never"` / `"permanent"` with 2-frame white flash + 2-frame complementary negative invert on every vocal onset |
| **`02.45–05.55 s`** | `stacked_waterfall` | Pure obsidian darkroom | 4-line vertical accumulation (`"but"` / `"tonight"` / `"it's kiLLing"` / `"me"`), smooth zoom `0.86× → 1.36×` (margin-safe), exiting via right-to-left 35mm `exit_burn` |
| **`05.55–09.10 s`** | `split_glide` | Pure obsidian darkroom | Large swash serif (`"I hope"` / `"you get"` / `"BaLLroom"`) with left/right split-half negative flips (`left_then_right` & `right_then_left`), closing on `exit_burn` (`08.66–09.14 s`) |
| **`09.06–13.15 s`** | `hero_flashback` | **4 real moving cinema clips** (couple on winter ice, mist valley, rain-streaked window, rain-lit doorway) | Monumental `"Doors"` centerpiece + uppercase/justified satellites (`YOUR PERFECT`, `house with rose red doors`), rapid beat-synced real-cinema cutaways (`0.62 s` each), ending in negative invert + white flash climax |
| **`13.15–15.32 s`** | `whip_pan` | Pure obsidian darkroom | High-speed horizontal whip-pan (`"I'm"` / `"the LaSt"` / `"reMemBer"`) with `98–125 px` horizontal optical blur & seamless wrap-tiling |
| **`15.32–17.36 s`** | `step_push` | Pure obsidian darkroom | Escalating bold uppercase cuts (`"IT'S"` → `"IT'S BEEN"` → `"A LONG"` → `"LONELY"`) with zoom punches + snap blur into `exit_burn` |
| **`17.32–18.92 s`** | `eye_scramble` | **Real 4K macro blinking eye clip** (`use_eye_tint: true`) | Deterministic seeded letter scramble (`"A LONG LONELY DECEMBER"`) resolving cleanly across the iris with 2 micro exposure flickers and soft fade-out |
| **`18.92–19.52 s`** | `dark_breath` | Breathing darkroom silver grain | `0.60 s` dramatic inhale pause (stays safely at `luma >= 13.39`, zero crushed black) |
| **`19.52–22.35 s`** | `scattered_finale` | Pure obsidian darkroom | 2-line bridge scramble (`"I WISH I'D KNOWN"` / `"THAT LeSS IS MORE"`) with flicker dips and auto-fitted negative-invert punch (`22.02 s`) |
| **`22.35–25.48 s`** | `projector_roll` | **Real dark tiled corridor clip** (`warmth: -0.15`) | Vertical 35mm film-gate slip roll (`"but I waS"` / `"PaSSed Out"` with top-half `invert_mode: 4` / `"on the FLoor"`), `118–132 px` vertical blur & subtle gate weave |
| **`25.48–28.74 s`** | `whip_pan` | **Real rain-ripples water clip** | Horizontal whip-pan (`"That's"` / `"the LaSt thing"` / `"I reMemBer"`) gliding over panchromatic raindrop ripples |
| **`28.74–32.55 s`** | `stacked_waterfall` | **Real stormy night harbor waves clip** (`warmth: -0.28`) | 4-line winter reprise (`"it's been"` / `"a Long"` / `"LoneLy"` / `"DeCeMBer"`), slow zoom `0.88× → 1.24×`, closing via left-to-right `exit_burn` |
| **`32.55–35.00 s`** | `silver_coda` | **Real moonlit pine lake photograph** (`warmth: -0.30`) | Closing `"DeCeMBer"` with animated anamorphic letterbox (`0.0 → 0.115`), `iris_vignette`, reverse letter-by-letter evaporation (`33.15–34.75 s`), and whispered `"NECK DEEP // DECEMBER"` epilogue |

---

## 4. Verified Benchmark Telemetry Comparison

| Metric | Darkroom Reference Calibration | Showcase (`december_noir_halation_sample.mp4`) | Gate |
| :--- | :---: | :---: | :---: |
| `mean_luma` (0–255) | `45.23` | **`44.69`** | `30.0–68.0` (**PASS**) |
| `min_luma` / `dark_lt10_frames` | `12.8` / `0` | **`13.39`** / **`0`** | `>= 10.5` & `0` (**PASS**) |
| `pct_slow_flow < 1.5` | `83.9%` | **`82.84%`** | `50%–88%` (**PASS**) |
| `mean_jerk_30fps_full` | `1.41` | **`1.336`** | `<= 2.60` (**PASS**) |
| `10 fps near_static` | `0.00%` | **`0.00%`** | `<= 3.0%` (**PASS**) |
| A/V Sync Drift / `video_qa.py` | `0.0 ms` / `failed: []` | **`0.0 ms`** / **`failed: []`** | `<= 15.0 ms` / `[]` (**PASS**) |
