<!-- [Modified by Gemini - 2026-12-04] Gainmotion Skill #06 — Forensic 30 fps Reference Dissection -->
# Frame-by-Frame Reference Analysis (`kinetic-3d-sculpture`)

This document captures the measured visual, kinematic, and optical ground truth extracted from a full 30 fps dissection (`705` active frames + `10` full-resolution `1080p` hero crops + 30 fps Farneback optical flow telemetry) of classic 3D kinetic typography sculpture cinema.

---

## 1. Volumetric Stage & Persistent 3D Monument

- **Not Pure Flat Black:** The space features an overhead volumetric graphite mist dome (**`#50565B`** at upper-center) decaying smoothly to deep obsidian-slate corners (**`#0C1318`**), keeping scene brightness around **`mean_luma ~42–49`** with zero crushed black frames.
- **Persistent Double-Sided Sculpture:** Lyrics are broken into compact **1–4 word 3D cards** placed across orthogonal & oblique planes (`0°`, `±45°`, `±90°`, `180°`). Retired phrases **never disappear** — as the camera banks and orbits, older text remains visible edge-on, lying flat as a floor plane, or mirrored from behind.
- **Solid 3D Extrusion vs Flat Stickers:** Close-up 1080p inspection confirms crisp bold geometric sans-serif glyphs (alternating impactful `ALL CAPS` and conversational `lowercase`) backed by slim solid 3D extrusion walls (`~0.044 em`) so oblique angles feel dense and sculptural.

---

## 2. Why Colors Appear to Shift (Optical Proof — Zero Hue-Cycling)

HSV Hue tracking across all active frames proves **mathematically that text colors do NOT hue-cycle**:
- **Primary narrative text:** Pure white (`#FFFFFF`).
- **Accent emotional hooks & echo stacks:** Stable crimson red (`#E41026`, Hue `352°–354°`).
- **Source of the "color-shifting" sensation:**
  1. Continuous 3D camera orbits alternate white and crimson planes between foreground and background.
  2. **6 additive Cobalt-Blue Optical Lens Flare sweeps (`#4F6FFF`)** cross the frame on major beat surges — adding blue light onto crimson shifts perceived hue `~8°–10°` toward glowing magenta-pink while tinting white text icy blue.
- **Optical Flare Anatomy:** White-hot pinpoint core (`#FFFFFF`) + electric blue multi-tier halo (`#4F6FFF`) + concentric sharp blue halo rings + full-width thin horizontal anamorphic streak + 3 opposing chromatic circular lens ghosts (`#9A4A35` warm rust & `#3D687A` cool teal) reflected across the screen center.

---

## 3. Five Signature Camera Choreographies & Zero-Pause Flow Metrics

Measured 30 fps Farneback optical flow (`320×180`, 90th-percentile magnitude) on the reference established the hard smoothness baseline:

| Flow Metric | Reference Baseline | Skill #06 Showcase (`Somebody To You`) | Skill #06 Calibration (Reference Song) |
| :--- |---:|---:|---:|
| **`pct_slow_flow < 1.5`** *(camera pauses)* | `4.1%–6.1%` | **`3.1%`** | **`4.28%`** |
| **`pct_slow_diff < 3.0`** | `4.7%–6.6%` | `17.1%` | **`7.13%`** |
| **`flow p10 / p25 / p50 / p90`** | `3.13 / 4.65 / 6.61 / 10.67` | `2.22 / 3.49 / 5.48 / 9.57` | **`2.75 / 4.33 / 5.76 / 10.24`** |
| **`diff_cv`** *(stop-burst volatility)* | `0.467–0.489` | **`0.621`** | **`0.574`** |
| **`30 fps FULL mean_jerk`** | `0.621–0.622` | **`0.542`** *(smoother than ref!)* | **`0.709`** |

**Five core move families rotated musically (~1 move every `0.85 s`):**
1. **90° Z-Roll Snap-Orbit (`roll_90_cw/ccw`, `dramatic_roll`):** Camera rolls `±90°` while banking onto the orthogonal incoming phrase.
2. **90° X-Pitch Floor-Tilt (`pitch_floor`):** Previous phrase lays flat like a perspective floor while the new phrase rises cleanly above it.
3. **135°–180° Spiral / Backside Whip-Orbit (`spiral_whip`, `orbit_180`):** Sweeps around the persistent sculpture, revealing earlier lines mirrored behind the active lyric or stacked 3-row echo chants (`stack_echo: 3`).
4. **Lateral Tracking Glide (`track_glide`, `glide_right`):** Smooth conversational glide reading contiguous phrases in sequence.
5. **Z-Dolly Fly-Through Climax (`pullback_setup` → `z_flythrough_climax`):** Camera accelerates forward straight past the penultimate phrase into the final crimson accent monument behind it.

---

## 4. Micro-Timing: Anticipation Wave Reveal vs Camera Swing

- **Why naive pop-ins feel jerky:** Finishing letter reveals in `~0.25 s` while parking the camera at `t = 1.0` creates ~`40%+` frozen-looking frames.
- **Measured solution implemented in `geometry.py` & `shaders.py`:**
  - Letters begin emerging **`80–160 ms` before vocal onset** while the incoming camera swing is still in motion.
  - Letter stagger stretches across `72%–84%` of each word's vocal span so the final glyph settles right as the outgoing camera ramp accelerates into the next phrase.
  - Each glyph scales monotonically `k = u(2−u)` from `0 → 1` with `opacity = smoothstep(0, 0.72, u)` and subtle Z-forward lift (`0.06 em`) — organic, crisp, and completely free of cartoonish elastic overshoot.
