<!-- [Modified by Gemini - 2026-12-04] Gainmotion Skill #06 — Self-Contained Motion Physics Cheatsheet -->
# Motion Physics Cheatsheet (`kinetic-3d-sculpture`)

> Self-contained camera kinematics, wave reveal timing, and QA thresholds for standalone installations of Skill `#06`.

---

## 1. Zero-Pause Overlapping C² Camera Trajectory (`scene.py`)

Never park the camera at `progress = 1.0` between lyric phrases. In `Scene.make_trajectory()`:
- Each main phrase defines a frontal `ReadingPose` placed at `73%` (`81%` for 3-row echo stacks) of its readable vocal span.
- Every consecutive pair `(prev, dest)` spans an extended leg `[prev.time − 0.43·gap, dest.time + 0.43·gap]` blended via the **C² quintic smoothstep**:
  $$\text{ease}(x) = x^3(10 + x(6x - 15))$$
- Because adjacent legs overlap by `43%` across every reading pose, **angular and linear velocity never drop to zero** — creating the continuous flowing camera feel of Alight Motion parent-null relays (*Additive Keyframe Overlapping*).
- **Lead-in & Tail-out Continuity:** Synthetic `lead` (`t = -0.20 s`) and `tail` (`t = duration + 0.18 s`) poses keep the camera smoothly moving on frame `0` through the final frame.
- **Active-Ink Safe-Frame B-Spline (`Scene.frame_ink`):** Samples visible glyph ink bounds at `30 Hz`, solves minimal dolly/lateral offsets to prevent active words from clipping frame edges during wide turns, and filters them with a Gaussian kernel + uniform cubic B-spline so shutter subframes remain strictly C².

---

## 2. Anticipation-Overlapped Wave Letter Reveal (`geometry.py` + `shaders.py`)

- **Lead-in Anticipation:** `lead = clamp(0.07 + 0.13 * word_span, 0.08, 0.16)` seconds before vocal `start`.
- **Stretched Word Spread:** `spread` occupies `72%–84%` of `word_span`, with per-glyph rise duration capped at `0.44 s`.
- **Monotonic Bloom (Zero Overshoot):**
  - `u = clamp((t - onset) / rise, 0, 1)`
  - `k = u * (2 - u)` (monotone ease-out scale from `0.0 → 1.0`)
  - `opacity = smoothstep(0.0, 0.72, u)`
  - Slight forward travel along plane normal: `-normal * (1 - k) * 0.06 * em`

---

## 3. Reading-Zone Matte & 6× Shutter Motion Blur (`shaders.py` + `render.py`)

- **6× Subframe Accumulation:** Every output frame renders `6` independent 3D exposures across a `0.73`-frame shutter window (`~263°`), naturally streaking fast whip-turns, Z-fly-throughs, and bokeh dust without artificial 2D post-blur smears.
- **Active Reading-Zone Matte:** Projects screen coordinates back into the active plane's local space via an inverse 3×3 homography (`read_zone`) and softly attenuates retired planes (`up to 88%`) only inside the active lyric's bounding box — keeping the active lyric crystal-clear while preserving the full 3D sculpture around the periphery.

---

## 4. Automated Motion QA Thresholds (`qa_tools.py` + `video_qa.py`)

| Metric | Hard Gate | Showcase Measured (`layout: "stacko"`) |
| :--- | :--- | :--- |
| `pct_slow_flow_lt_1_5` (30 fps Farneback) | `<= 8.0%` | **`6.27%`** *(diff `< 3.0`: `11.08%`)* |
| `10 fps FULL / CENTER near_static (<0.15)` | `< 1.0%` | **`0.00% / 0.00%`** |
| `30 fps FULL mean_jerk` | `<= 1.0` | **`0.442`** |
| `dark_lt10_frames_30fps` | `0` | **`0`** |
| `av_drift_ms` | `<= 5.0 ms` | **`0.02 ms`** |
| `video_qa.py` (`failed` / `gagal`) | `[]` | **`[]`** *(peak `-2.0 dB`, silence `0.0 s`, freeze `0.0 s`)* |
