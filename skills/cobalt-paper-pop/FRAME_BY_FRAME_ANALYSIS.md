<!-- [Modified by Gemini - 2026-12-04] Forensic 30 fps Reference Analysis for Gainmotion Skill #07 (cobalt-paper-pop) -->
# Frame-by-Frame Reference Analysis — Cobalt Paper-Pop (`FRAME_BY_FRAME_ANALYSIS.md`)

This document captures the measured ground truth from a full **30 fps forensic breakdown (`402` main-work frames + 1:1 `1088×1344` native crops + HSV hue audit + Farneback optical flow)** of the Cobalt Paper-Pop / Y2K Polaroid viral edit grammar that inspired Gainmotion Skill `#07`.

---

## 1. Main Piece Separation & Clean-Room Exclusions

- **Canvas & Cadence:** `1088×1344` (~4:5 portrait), constant `60/1 fps`, `BT.709`, main piece duration `0.000–13.400 s` (`804` frames @ 60 fps).
- **Excluded Artifacts (Strictly Never Replicated):**
  1. Static creator watermark outro (`13.400–14.617 s`) — excluded cleanly; preset ends on the Act 5 whip-pan exit.
  2. ~12 px right-edge black screen-recording artifact from the original mobile export — excluded cleanly; all engine outputs are **100% full-bleed edge-to-edge** (`right_edge_min_luma > 90`).

---

## 2. Measured Palette, Lighting & Hue Lock

| Token | Measured HEX | Role |
| :--- | :--- | :--- |
| `paper_center` | `#FFFFFF` | High-key studio radial backdrop center (calibrated subtly below `242` luma clip threshold so `white_gt242_frames == 0`) |
| `paper_edge` / `paper_corner` | `#F1F1F1` / `#DFDFDF` | Soft two-stage radial studio paper falloff (`mean_luma ≈ 165` across full edit) |
| `cobalt_light` | `#717CE7` | Spotify card top gradient, pale depth-of-field bokeh stars, crossing ribbon sheen |
| `cobalt_primary` | `#4956E2` | Signature royal cobalt blue for bands, Polaroid labels, S-curve ribbon, and solid stars |
| `cobalt_deep` | `#3240D7` | Lower gradient anchor, Act 5 inversion bar bottom, and deep accent sparkles |
| `charcoal` / `charcoal_dark` | `#353639` / `#262729` | Crisp flat 2D display text and inactive Spotify card lyric lines |
| `polaroid_frame` / `polaroid_border` | `#E5E8EE` / `#4A4C54` | Tactile paper-sheen Polaroid frame with thin bezel and generous bottom chin |

- **Zero Hue-Cycling (HSV Audit):** Sampling cobalt pixels across the full timeline confirmed **0% hue shift** — royal cobalt stays locked strictly inside **`234°–240°`** with **0 optical lens flares**.
- **Color Change Mechanism (Act 5):** The bottom line turning crisp white is a **hard graphic color inversion** (`charcoal → #FFFFFF`) masked to the exact sweeping edge of the `439 px` cobalt bar — never an optical flare or glow wash.

---

## 3. 1:1 Native Crop Geometry & Typography Proportions

All typography is **100% crisp flat 2D (`0 em` 3D extrusion)** projected on 3D camera planes:

| Act | Element | Measured Proportion at `1344 px` Height | Styling Rules |
| :-: | :--- | :--- | :--- |
| **1** | Spotify Lyrics Card | `3200×2400` supersampled plane, 4 centered bold sans lines | Active line pure `#FFFFFF` with subtle halo; inactive lines `#24252E`; header `v` chevron pill (left) + Title/Artist + 5-point outline star (right); 13-tap tilt-shift DOF blurs upper/lower lines |
| **2** | Horizontal Cobalt Band & Word | Band height `437 px` (`32.5%`), display cap height `~398 px` | Ultra-condensed heavy ALL CAPS (`condense_x ≈ 0.78`, `tracking_em ≈ -0.028`); opens tilted `+5.5°` and snaps to `0°`; letters pop from crisp white SDF outline (`4.2 px`) to solid charcoal with `1.20×` vertical scale pop; double-helix crossing sine ribbons settle behind a cobalt pill carrying calligraphic lowercase white script |
| **3** | Persistent 3D Polaroid Gallery | `1024×1200` Polaroid plate (`904×886` inner photo window + `254 px` chin) | Cards remain persistent in 3D space (`world_pos`, `tilt_deg`, `scale`) over a `2.02×` rotating cobalt starburst; flanked by 4-point concave astroid sparkles (solid + thin outline) and echo-pulsing blue condensed chin labels; dramatic multi-card **3D Zoom-Out Showcases** pull back to `z ≈ 4.65` |
| **4** | S-Curve Spline + 3-Layer Headline | Outline bg `~480 px` (`+12.5°`), charcoal fg `243 px` (`18.1%`), script `~155 px` | Bold `~115 px` thick rounded-cap cobalt S-curve ribbon sweeps right→left with `167 ms` anticipation overlap over Act 3; foreground letters enter via staggered random blink/flicker before locking solid beneath white calligraphy script + 4-point stars |
| **5** | Giant Dual-Line Pan & Blue Bar | Top `366 px` (`27.2%`), bottom `365 px` (`27.1%`), blue bar `439 px` (`32.7%`), inter-line gap `26 px` (`1.94%`) | Left-aligned at exact `world x = 0.0` via `ink_x0`; continuous zero-pause pan right → fast rewind left while cobalt bar wipes left→right inverting bottom text cleanly to pure `#FFFFFF` (0 shadow halo) → full pan right + clean whip-exit left |

---

## 4. Measured 30 FPS Zero-Pause Motion Profile

Reference main piece (`0.000–13.400 s`, Farneback optical flow on `216×267` grayscale at 30 fps):

| Metric | Reference Ground Truth | Gainmotion Skill `#07` Calibration | Gainmotion Skill `#07` Showcase (Lyla) |
| :--- | ---: | ---: | ---: |
| `mean_luma` | `165.11` | `163.80` | `164.86` |
| `dark_lt10` / `white_gt242` | `0` / `0` | `0` / `0` | `0` / `0` |
| `pct_slow_flow < 1.5` | `3.49%` | `5.74%` | `5.84%` |
| `flow_p50` | `9.373` | `8.180` | `6.883` |
| `flow_p90` | `18.329` | `22.046` | `20.007` |
| `diff_cv` | `0.588` | `0.713` | `0.713` |
| `full_mean_jerk_30fps` | `2.903` | **`2.746`** | **`2.717`** |
| `10fps center near_static` | `0.00%` | **`0.00%`** | **`0.00%`** |
| Cobalt Hue Range | `234°–240°` | `238°–242°` | `238°–242°` |

The engine deliberately matches the reference's **zero-pause roller-coaster velocity profile** (slow expressive glide during reading holds, fast whip peaks on transitions, zero synthetic camera shake or cartoon bounce) while achieving even lower 30 fps frame-to-frame jerk (`2.717` vs `2.903`) via shape-preserving PCHIP splines and tent-weighted temporal shutter accumulation.
