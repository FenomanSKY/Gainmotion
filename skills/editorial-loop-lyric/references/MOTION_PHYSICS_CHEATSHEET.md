<!-- [Modified by Gemini - 2026-12-05] Gainmotion Skill #09 (editorial-loop-lyric) — Self-Contained Motion Physics & OpenGL Shader Cheatsheet -->
# Motion Physics & GPU Craft Cheatsheet — Skill #09 (`editorial-loop-lyric`)

Self-contained engineering reference bundled directly inside `skills/editorial-loop-lyric/references/` so standalone installs (`npx skills add`) preserve all motion smoothness, optical quality, and OpenGL stability rules.

---

## 1. C² Quintic Easing & Overlapping Velocity (Anti-Stiffness Law)

Never use linear interpolation (`t`) for camera glides or transitions, and never allow a camera to sit motionless (`V = 0`) across a 3–5 second vocal hold:

- **Primary Smooth Curve (`smootherstep`):**
  $$\text{smootherstep}(x) = x^3 \big(x (6x - 15) + 10\big)$$
  Zero first and second derivatives at endpoints keep `mean_jerk30_full <= 2.2` (measured `0.740–1.043` across 30 s and 45 s tracks).
- **Duration-Adaptive Motion (`is_long`):**
  - Act 1 (`act_dur > 3.2 s`): widen arc-pan (`sway_amp = 1.0`), activate top-left + bottom-right counter-sweeping silk trails, and add a travelling luminous comet shimmer (`glint_u`) along the orbital arc.
  - Act 2A (`dark_dur > 2.2 s`): widen S-curve horizontal sweep (`0.36 W → 0.94 W`), add dual additive silk ribbons beneath `serif_main → serif_accent`.
  - Act 3C Breath Bridge (`breath_dur > 0.90 s`): after a brief `0.20 s` shutter beat, wake a gentle atmospheric silk ribbon + drifting ghost echoes so long instrumental gaps never stall into dead black frames.
  - Act 4 (`fb_p - t0 > 4.2 s`): pull zoom wider (`0.72 → 1.16`), amplify ghost echo parallax (`3.2×`), and run an ambient flowing guide ribbon behind the 6-line stack.
  - Act 5A (`hero_s - t0 > 4.8 s`): extend pen-follower sweep (`0.30 W → 1.44 W`) and launch a single calligraphic guide ribbon ahead of the 3-ribbon weave.

---

## 2. Zero-Shake Musical RMS Breathing

Audio RMS (`rms_60fps.json`) must drive **organic swell**, never high-frequency tremor:

1. Convolve raw 60 fps RMS with a **33-tap Gaussian kernel (`sigma = 7.0 frames ≈ 0.12 s`)**, then normalize by the 95th percentile (`clip [0.0, 1.25]`).
2. Integrate `_music_phase(t) = cumsum((1.0 + 0.34 * rms) * dt)` to subtly accelerate ribbon waves and Act 6 orbital prop rotation during choruses without phase snaps.
3. Keep RMS zoom modulation gentle (`1.0 + 0.022..0.028 * rms`) and bloom lift subtle (`+0.05..0.08 * rms`). **Forbidden:** raw unsmoothed audio jitter or screen-shake on editorial typography.

---

## 3. Guaranteed Zero-Clip Typography & Tight Glyph Bounds

- **`textures.py` Tight Alpha Crop:** Compute bounding boxes from `xs.min()` / `xs.max()` on the rasterized alpha channel (with symmetric `pad = 12 px` + glow margin) rather than `ImageDraw.textbbox()` alone, which can clip sweeping italic/calligraphy swashes (`f`, `g`, `y`, `S`).
- **Auto-Fit Safety Guard (`_safe_fit_scale`):**
  $$\text{scale} = \min\!\left(1.0,\; \max\!\left(0.42,\; \frac{W \cdot \text{margin\_frac}}{\text{width\_px} \cdot \text{max\_zoom}}\right)\right)$$
  Guarantees zero horizontal clipping even when a song has long phrases and the camera zooms to `1.18×–1.24×`.
- **Resolution Scaling (`self.res_s = H / 1080.0`):** Scale every font size, shadow blur, and portal emblem radius (`H * 0.042`) proportionally to canvas height.

---

## 4. OpenGL 3.3 GPU Implementation Guardrails (`gl_core.py` & `scenes.py`)

1. **Zero GPU Pipeline Stalls:** Always call `vbo.orphan(len(data))` before `vbo.write(data)` on per-frame dynamic ribbon/polygon buffers.
2. **Upright 3D Quads in Perspective:** Because texture `v=0` maps top-of-image while OpenGL perspective is Y-up, always negate Y scale (`mat4_scale(w3d, -h3d, 1.0)`) on Act 6 3D props so wax-sealed letters, Polaroids, cassettes, and tickets render 100% upright.
3. **Balanced 3D Aspect Weight:** Normalize Act 6 prop diagonals via `diag_norm = 1.48 / max(0.72, sqrt(1 + aspect^2) * 0.72)` so landscape Love Letters / Cassettes and portrait Polaroids / Tickets carry balanced screen presence.
4. **Screen-Space Slanted Shutter (`gl_FragCoord`):** Compute the `-10°` Act 3C shutter mask in `POST_FRAG` directly from `gl_FragCoord.xy` so twin black blades close cleanly across the full viewport independent of camera zoom/roll.
5. **Subframe Temporal Shutter Accumulation:** Blend `4×–8×` Gaussian-weighted subframes inside a Float16 HDR accumulation FBO (`8×` during Act 1 whip-pan, Act 2D kinetic bars, and Act 5 snap zoom-out) before quarter-res bloom and tonemapping.
6. **FFmpeg 9+ CFR + BT.709 Pipeline:** Always use `-fps_mode cfr` (never deprecated `-vsync`), convert full-range RGB → TV-range BT.709 (`scale=in_range=full:out_color_matrix=bt709:out_range=tv,format=yuv420p`), tag `colorprim=bt709:transfer=bt709:colormatrix=bt709`, and lock audio length with `-af apad=whole_dur=<exact_dur>`.
7. **ASCII-Only Pillow Labels:** Use pure ASCII `-` (never Unicode em-dash `—` or middle dot `·`) inside Pillow-rendered labels (`procedural_assets.py` Polaroid chin captions and `qa_tools.py` headers) to prevent `□` missing-glyph boxes on fallback fonts.

---

## 5. Hard Automated QA Gates (`qa_tools.py` + `video_qa.py`)

| Gate | Threshold | Why It Matters |
| :--- | :---: | :--- |
| Resolution & CFR | `1440×1080` (or target even dims), `r_frame_rate == "60/1"` | Zero dropped/variable frames on YouTube/Reels/TikTok |
| Color & Pixel Format | `yuv420p`, `bt709` × 3 (`space`, `primaries`, `transfer`) | Accurate contrast & warm gold/crimson color fidelity |
| Audio & A/V Drift | AAC `44.1 kHz` stereo, `av_drift_ms <= 15.0 ms` | Exact vocal/visual lock through final frame |
| `shared/tools/video_qa.py` | `failed == []` (peak `<= -0.5 dB`, silence `<= 1.0 s`, still `<= 2.0 s`) | Zero clipping, dead air, or frozen holds |
| `mean_jerk30_full` | `<= 2.2` | Confirms silky C² camera motion (zero jitter/chatter) |
| `pct_10fps_near_static_full_lt_0_15` | `<= 6.0%` | Guarantees no frozen slideshow pauses |
| `pct_slow_flow_lt_1_5` | `<= 38.0%` | Confirms lively continuous motion across both 30 s & 45 s tracks |
