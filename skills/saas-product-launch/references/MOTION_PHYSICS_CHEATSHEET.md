<!-- [Modified by Gemini - 2026-12-05] Self-Contained Motion Physics & Shader Cheatsheet for Gainmotion Skill #08 (saas-product-launch) -->
# Motion Physics & Shader Cheatsheet — Skill #08 (`saas-product-launch`)

> Standalone reference bundled directly inside `skills/saas-product-launch/references/` so agents using `npx skills add` retain all studio motion rules without external dependencies.

---

## 1. Punctuated Studio Motion Curves (`engine/easing.py`)

Minimalist SaaS commercials alternate between crisp, legible **studio read holds** and decisive, buttery **whip/zoom transitions**:

- **Settle / Landing (`ease_settle`):** Fast launch with a long, calm deceleration tail (`cubic-bezier(0.22, 1.0, 0.36, 1.0)`) — ideal for word blur-ins, card arrivals, and pull-backs.
- **Whip / Pan / Zoom (`ease_whip`):** Symmetric S-curve acceleration (`cubic-bezier(0.76, 0.0, 0.24, 1.0)`) — used for Bezier canvas pans, 6-tab left whip-pan, and 3D phone right whip-pan.
- **Micro-Pop (`ease_pop_micro`, overshoot `<= 0.026`):** Subtle `2.6%` tactile settle reserved exclusively for squircle icons and the final glossy logo tile — never cartoon bounce.
- **Zero Gratuitous Shake:** Never add random camera jitter, audio RMS zoom-pumping, or multi-harmonic bobbing to readable UI text or cards.

---

## 2. Adaptive `12×` Float16 Tent Shutter Accumulation (`engine/render.py`)

- Fast motion windows (iris reveal, Bezier diagonal pans, 6-tab whip-pan, slow-creep crash-zoom, 3D phone burst/vacuum/whip, stacked card moves, radial burst) automatically trigger **12 sub-frame samples** across `0.52–0.72` frame shutter span accumulated into an `RGBA16F` buffer with a tent weight `w(off) = 1.0 - 0.72 * |2 * off|`.
- Calm read holds use `1×` sampling for high GPU throughput (`~73 s` for `1,150` frames @ `1920×1080 60 fps`), keeping `30 fps FULL mean_jerk` around `2.80–2.83` (far below the `4.20` ceiling).

---

## 3. Critical Spatial & Shader Invariants

1. **Zero-Mean Local Drift in Persistent 2D Worlds (Scene 3):**
   - Never accumulate unidirectional `drift_y` across sequential camera hops — cumulative drift shifts downstream icons off vertical center.
   - Instead, weight zero-mean local glides `lerp(-A, +A, hold_u)` by each icon's active window (`w0`, `w1`, `w2`) so every squircle passes cleanly through `(cx, cy)` while keeping continuous diagonal motion alive.
2. **Progressive Sonar Iris Curve (Scene 2):**
   - Use `iris_u = clamp01(remap(t, t_iris0, t_iris1)) ** 1.55` scaling radius `64 → 1220 px` with a pulsing glowing ring width (`56 → 74 px`). This reveals the procedural map smoothly across frames `f031–f037` instead of snapping open in 1 frame.
3. **Soft Studio Cloud-Fog Bounds (Zero White Clipping):**
   - Keep `palette.studio_bg_top / mid / cloud` between `#E1` and `#F8` (`white_gt242_frames == 0`).
4. **GPU SDF `overflow: hidden` Pill Clipping (Scene 8):**
   - Every pastel card passes `clip_rect = (scx, scy, sw * 0.5, sh * 0.5, sr)` into the sprite fragment shader so oversized bottom-right vector icons clip cleanly along the exact rounded pill boundary with sub-pixel anti-aliasing.
5. **Lockup Timing Separation (Scene 9):**
   - Start sliding the brand logo tile left `60 ms` before `tagline_words[0].start` and keep total lockup width around `~817 px` (`tile_outer_locked = 198 px`, `font_size = 82 px`, `gap = 34 px`) so the tile clears the first word cleanly and centers symmetrically.

---

## 4. Numeric QA Targets (`engine/qa_tools.py` + `shared/tools/video_qa.py`)

| Gate | Requirement |
| :--- | :--- |
| **Broadcast Spec (`ffprobe`)** | Even resolution (`1920×1080`), `60/1` CFR, `yuv420p`, full `bt709` (`tv` range), `aac` `44.1 kHz` stereo `~192k`, `av_drift_ms <= 2.0 ms` |
| **Photometry & Full-Bleed** | `mean_luma` `198–228`, `dark_lt10_frames <= 6` (Scene 6 only), `white_gt242_frames == 0`, top/bot border luma `> 200` on studio scenes |
| **Punctuated Motion** | `pct_slow_flow_lt1_5` `38%–68%`, `flow_p50` `0.4–2.8`, `flow_p90` `6.5–16.0`, `mean_jerk_30fps_full <= 4.20` |
| **Continuity (`video_qa.py`)** | `failed: []` (`peak_db <= -0.5 dB`, `longest_silence_s <= 1.0`, `longest_still_s <= 2.0`, `longest_shot_s <= 12.0`) |
| **Audio Honesty** | Always report numeric audio metrics and note that AI agents do not listen to audio physically |
