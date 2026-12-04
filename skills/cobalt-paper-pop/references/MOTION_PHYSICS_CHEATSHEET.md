<!-- [Modified by Gemini - 2026-12-04] Self-Contained Motion Physics & GPU Shader Cheatsheet for Gainmotion Skill #07 (cobalt-paper-pop) -->
# Motion Physics & GPU Craft Cheatsheet (`cobalt-paper-pop`)

> Self-contained engineering cheatsheet bundled directly inside `skills/cobalt-paper-pop/references/` so standalone installs (`npx skills add`) preserve all motion smoothness and GPU precision rules.

---

## 1. Zero-Pause Fluid Camera Philosophy (Why It Feels Smooth, Not Stiff)

1. **Damped-Extrema PCHIP Splines (`motion.py: eval_pchip_1d`):**
   - Standard cubic Hermite splines clamp slopes to `0.0` at every local extremum, causing noticeable robotic "parking" pauses whenever the camera changes direction between Polaroid cards.
   - This engine preserves slight continuous flow through extrema (`m[i] = 0.22 * (d[i - 1] + d[i])`) so 3D swoops between Polaroids glide effortlessly without overshoot or dead stops (`10fps center near_static == 0.00%`).
2. **Alight Motion Roller-Coaster Cubic-Beziers:**
   - Iris open: `cubic_bezier(u, 0.56, 0.0, 0.32, 1.0)` — lingering dot reveal accelerating smoothly into full screen.
   - Iris / slit close: `cubic_bezier(u, 0.32, 0.0, 0.78, 1.0)` — crisp pull-in into clean paper canvas.
   - Rewind & whip-pan: `ease_whip` (`0.68, 0.0, 0.28, 1.0`) and `ease_whip_out` (`0.72, 0.0, 0.88, 0.22`) blended with linear carry-through (`0.55 / 0.45`) so exits never stall at the end of a clip.
3. **Zero Synthetic Shake:**
   - Never add RMS zoom-pumping, high-frequency jitter, or cartoon elastic bounce to the Spotify card, Polaroids, or Act 5 giant pan. Energy comes strictly from clean velocity contrast (`diff_cv ≈ 0.65–0.75`) and real temporal motion blur.
4. **4× MSAA + Tent-Weighted Temporal Shutter (`gl_core.py` & `render.py`):**
   - Every 60 fps frame accumulates `6` subframes (or `12` via `--subframes 12`) across a `210°` shutter window in a float16 FBO using tent weights (`1.0 - 0.45 * |2u - 1|`), producing organic motion blur without double-edge ringing.

---

## 2. Critical GPU & Typography Precision Invariants

These 4 hard-won invariants prevent visual defects discovered during 30 fps frame-by-frame self-audits:

1. **Screen-Space Masking Must Use `gl_FragCoord`, Never `clip.xy / clip.w`:**
   - On 3D tilted planes (like the pitched Spotify lyrics card), interpolating `clip.xy / clip.w` warps circular iris masks and horizontal slits into skewed ovals.
   - Always compute exact screen NDC inside fragment shaders: `vec2 screen_ndc = (gl_FragCoord.xy / max(u_resolution, vec2(1.0))) * 2.0 - 1.0;`.
2. **Exact Ink Bounding Boxes (`xs.min()` / `xs.max()`, Never `xs[0]` / `xs[-1]`):**
   - `np.where(alpha > thresh)` sorts coordinates by row `y`, not column `x`. Taking `xs[0]` / `xs[-1]` slices off slanted cursive strokes and corrupts multi-word horizontal widths.
   - Always use `int(xs.min())`, `int(xs.max())`, and store `ink_x0` so Act 5's giant top/bottom lines align to exact `world x = 0.0` (`tx = w * 0.5 - ink_x0_w`).
3. **Halo-Free GPU White-on-Blue Inversion (Act 5):**
   - Because `QUAD_3D_FS` replaces RGB with pure white `(1, 1, 1)` left of `u_wipe_u_cut`, any drop shadow baked into the bottom line's alpha channel would invert into a fuzzy white fringe on cobalt blue.
   - Keep `shadow_alpha = 0.0` on Act 5's `bot_asset` so inverted white letters stay razor-sharp against `#3240D7/#4956E2`.
4. **Uniform SDF Outlines on Condensed Type:**
   - Scaling a stroked font horizontally makes vertical stems thinner than horizontal bars.
   - Render solid condensed glyphs first, then run `cv2.distanceTransform` (`textures.py`) to synthesize uniform-width vector outlines at any condensation factor (`0.76–0.80×`).

---

## 3. Hard Numeric QA Targets (`qa_tools.py` + `video_qa.py`)

| Gate | Requirement |
| :--- | :--- |
| Broadcast Stream | Even dims (`1088×1344` default), `60/1` CFR, `yuv420p`, full `bt709` (`space/primaries/trc`), `aac` `44.1 kHz` stereo `~192k`, `av_drift_ms <= 2.0 ms` |
| Exposure & Full-Bleed | `mean_luma` `150–185`, `dark_lt10 == 0`, `white_gt242 == 0`, `right_edge_min_luma > 45.0` |
| Zero-Pause Flow | `pct_slow_flow < 1.5 <= 8.0%`, `flow_p50` `6.0–13.0`, `full_mean_jerk_30fps <= 3.80`, `10fps center near_static <= 1.0%` |
| Continuity (`video_qa.py`) | `"failed": []` (`peak_db <= -0.5`, `longest_silence_s <= 1.0`, `longest_still_s <= 2.0`, `longest_shot_s <= 12.0`) |
| Visual Inspection | Inspect preview stills before full render + `qa_sheet_2fps.jpg` & three 10 fps micro-strips after render (check zero clipped letters, crisp upper-center portrait crops, centered iris, clean white-on-blue wipe) |
