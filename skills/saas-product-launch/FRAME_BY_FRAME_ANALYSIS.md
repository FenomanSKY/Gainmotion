<!-- [Modified by Gemini - 2026-12-05] Forensic 30 FPS Reference Analysis for Gainmotion Skill #08 (saas-product-launch) -->
# Frame-by-Frame Analysis — Skill #08 (`saas-product-launch`)

This document captures the measured 30 fps visual, photometric, and kinematic ground truth behind Skill `#08`'s minimalist SaaS product launch commercial grammar (main commercial segment: `19.1667 s`, `575` frames @ 30 fps = `1,150` frames @ 60 fps, excluding any third-party studio outro or watermark).

---

## 1. Photometric Profile & Full-Bleed Discipline

- **Studio Ambient Cloud-Fog Canvas (Scenes 1, 3, 4, 5, 7, 8, 9):** Rather than sterile flat `#FFFFFF` (which clips highlights and reads cheap), minimalist SaaS commercials use a subtle cloud-fog studio gradient (`p5/p50/p95 ≈ #E5–#EF–#F8`, mean luma `~236–239`, **`white_gt242_frames == 0`**).
- **High-Contrast Dark CRT Cut (Scene 6):** Drops luminance cleanly into deep obsidian (`#030303–#06050A`) with horizontal CRT scanlines (`~10 px` period) and focused central white halation behind bold `108 px` white copy, producing `1–2` dark frames (`< 10` luma) solely at the Scene 6 exit while keeping overall commercial `mean_luma` in **`198–228`** (measured reference: `214.68`; Obsidian showcase: `211.92`).
- **100% Full-Bleed (`0` Letterbox):** Top and bottom 6 px border medians stay bright (`~235–240` luma on studio scenes) with zero cinema black bars or edge gaps.

---

## 2. Punctuated Studio Motion Kinematics (30 FPS Farneback Optical Flow, `320×180`)

Unlike continuous music-video orbit edits (`pct_slow_flow < 8%`), product launch commercials follow **Punctuated Studio Motion** — crisp, tripod-steady reading holds interleaved with high-velocity whip-pans, diagonal canvas glides, orbital icon bursts, and radial zoom cuts:

| Kinematic Metric | Reference Ground Truth | Engine Contract Target | Obsidian Showcase (Gemini GPU) |
| :--- | :---: | :---: | :---: |
| **`mean_luma`** | `214.68` | `198 – 228` | **`211.92`** |
| **`dark_lt10_frames`** | `2` | `<= 6` | **`1`** |
| **`white_gt242_frames`** | `0` | `0` | **`0`** |
| **`pct_slow_flow < 1.5`** | `59.06%` | `38% – 68%` | **`64.98%`** |
| **`flow_p50`** (median px/f) | `0.988` | `0.40 – 2.80` | **`0.821`** |
| **`flow_p90`** (burst peaks) | `9.710` | `6.50 – 16.00` | **`8.390`** |
| **`30 fps FULL mean_jerk`** | `3.268` | `<= 4.20` | **`2.831`** *(smoother than ref)* |
| **`10 fps near_static` (FULL / CTR)** | `3.66% / 2.62%` | Diagnostic | **`7.85% / 6.81%`** |

**Hard Kinematic Rules:**
- **Zero Fake Shake:** No RMS zoom-pumping, no sinusoidal card bobbing, and no overshoot bounce (`<= 1.026×` micro-pop reserved solely for squircle icon entrances).
- **Adaptive `12×` Tent Shutter Blur:** Fast transitions (iris reveal, Bezier diagonal pans, 6-card left whip-pan, 3D phone icon burst/vacuum, phone right whip-pan, card radial burst) accumulate 12 sub-frame samples weighted by a tent kernel in float16, keeping `30 fps FULL mean_jerk` ultra-low (`2.80–2.83`).

---

## 3. Scene-by-Scene Craft & Micro-Details

1. **Scene 1 (`0.00–0.78 s`):** Staggered `100–140 ms` word blur-in (`sigma 14 → 0 px`), tight tracking `-0.032 em`, subtle living scale breath (`0.975 → 1.028×`).
2. **Scene 2 (`0.71–2.40 s`):** Glossy radar squircle enters with `67 ms` anticipation overlap before Scene 1 clears → progressive glowing sonar iris (`iris_lin ** 1.55`) expands symmetrically across `1.03–1.26 s` keeping the central beacon pinned behind the headline → 3-beat glitch smash (`1.25–1.36 s`) → barrel-lens curvature (`0.24`), fine scanlines, and vignette over detailed procedural vector roads/parks/waterways/labels during smooth `0.98 → 1.66×` push-in → crash-zoom hard cut.
3. **Scene 3 (`2.40–5.33 s`):** Persistent 2D canvas coordinates (`p0 = (0, 0)`, `p1 = (1640, -960)`, `p2 = (20, -1920)`). Two 20 px anti-aliased S-curve Bezier ribbons grow ahead of diagonal camera pans (`140–160 ms` anticipation). **Zero-mean local drift** keeps every icon vertically centered at arrival without accumulating Y offset across hops.
4. **Scene 4 (`5.30–6.67 s`):** Icon 3 anchors at `0.235×` center while 6 procedurally drawn SaaS web cards settle around it (`r ≈ 40 px`, soft contact shadow, foreground DoF blur `2.2 px` on `top_right`), gliding monotonically left across parallax depths (`0.94–1.08×`) straight into a directional-blurred whip-pan exit.
5. **Scene 5 (`6.93–9.24 s`):** 3-word blur-in with highlighted brand accent word → fast zoom (`1.06 → 2.52×`) transitioning seamlessly into a sticky viscous slow-creep (`2.52 → 3.06×`) anchored near the accent word → quick pull-back.
6. **Scene 6 (`9.23–10.22 s`):** Rapid dark smash into `#06050A` with `10 px` CRT scanlines, tight white halation, and bold `108 px` copy drifting softly upward (`+12 → -34 px`) before exiting upward with a subtle accent ghost trail.
7. **Scene 7 (`10.23–13.56 s`):** True 3D perspective titanium smartphone mesh (`tx, ty, tz, yaw, pitch, roll`) with beveled metallic rails, specular diagonal glass sheen, Dynamic Island, 24-app grid, and red notification pills. 5 productivity icons burst radially from behind the bezel, orbit gently with guaranteed bezel clearance (`|rx_n| >= 0.48`), vacuum back inside with a subtle `4.8%` absorption pulse, and exit via a smooth right whip-pan.
8. **Scene 8 (`13.68–16.39 s`):** 3 rounded pastel pills (`640×172 px`, `r = 56 px`) enter sequentially as the vertical camera tracks downward, each clipping its bottom-right vector icon via an exact **GPU SDF `overflow: hidden` mask** → camera pulls back (`1.28 → 0.85×`) to reveal all 3 cards beneath the bold headline → 16-tap radial zoom burst exit.
9. **Scene 9 (`16.47–19.17 s`):** Raised glossy brand logo squircle (`198 px` locked) pops in dead-center, slides cleanly left (`~817 px` balanced total lockup width) `60 ms` ahead of the two staggered tagline words so the logo and first word never overlap.
