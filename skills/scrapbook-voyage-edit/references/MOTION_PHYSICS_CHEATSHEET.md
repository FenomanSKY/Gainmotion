<!-- [Modified by Gemini - 2026-12-08] Self-Contained Motion Physics & Camera-Locked Ending Cheatsheet for Gainmotion Skill #12 (scrapbook-voyage-edit) -->
# Motion Physics & Craft Cheatsheet — Skill #12 (`scrapbook-voyage-edit`)

> Self-contained engineering rules bundled inside `skills/scrapbook-voyage-edit/` so standalone installs (`npx skills add`) preserve 100% visual and motion quality.

---

## 1. Continuous One-Take `C¹` PCHIP Camera Law (Zero Hard Cuts, Zero Shake)

- Every camera pose `[eye_x, eye_y, eye_z, tgt_x, tgt_y, tgt_z, roll_deg, fov_deg]` is interpolated through a single shape-preserving Fritsch-Carlson **`PchipTrack`** from `0.00 s` to `44.50 s`.
- **Zero overshoot / zero jitter:** Unlike cubic Catmull-Rom splines, monotonic PCHIP never rings backward around sharp beat transitions, eliminating artificial camera shake on readable photo cards and love-letter handwriting.
- **Fast-tempo whip cadence:** Each beat drifts alive for `~1.8–2.6 s`, then crosses `5.5–9.0` world units in `0.38–0.52 s` (FOV flares gently `46° → 50.5°–51.8°`), driving `flow30_p90 ≈ 13.9` while keeping `mean_jerk_30fps ≈ 0.54` and `10 fps center near_static = 0.0%`.

## 2. Velocity-Adaptive Float16 Shutter Accumulation (`3× / 5× / 7×`)

Compute instantaneous 3D camera velocity `vel = ||d(eye)/dt|| + 0.65 * ||d(tgt)/dt||`:
- `vel > 12.0` (blazing whips & B15 hyper-whip recap): **`7` tent-weighted sub-frames** over `0.60 / fps` shutter span — produces authentic directional streaks across the scrapbook wall without ghosting.
- `vel > 4.5` (medium sweeps): **`5` sub-frames** over `0.60 / fps`.
- `vel <= 4.5` (reading & portrait glides): **`3` sub-frames** over `0.36 / fps` for razor-sharp faces and handwriting.
- Radial chromatic aberration scales smoothly with velocity (`0.0012 .. 0.0072`) so static/slow moments stay optically crisp.

## 3. Layer 7 Camera-Locked Foreground Lyrics + Spotlight Dimming (`38.82–44.50 s`)

- **Core Law:** Never pin active lyrics to fixed 3D world coordinates during a `7×` motion-blur hyper-whip recap or long crane pull-out — fast world travel blurs and flings words off-screen.
- **Solution:**
  1. Dim the 5-world persistent background smoothly (`bg_dim = 1.0 - 0.42 * smoothstep(38.75, 39.25, t) - 0.10 * smoothstep(41.45, 42.35, t)`) so old wall typography recedes naturally while the whip motion remains vibrant.
  2. Render active ending plaques in **camera projection space (`mvp = P @ M_cam`)** with `DEPTH_TEST` disabled and `depth_mask = False` so they remain 100% sharp and centered while the 5 worlds whip behind.
  3. **Zero-overlap hero handoff:** Exit B15 Burst B (`YEAH ALL I / EVER WANNA BE!`) with a clean lift-fade ending at `42.06 s` right as the B16 Hero Envelope + 3D Cutout rises (`41.72 s`), then lock `IS SOMEBODY` in the upper safe band (`y = +1.56..+1.58`) and `TO YOU!` in the lower safe band (`y = -1.56`).

## 4. Hinged 3D Flap Z-Transition Anti-Clipping (Beat 14)

When rotating a hinged 3D plane (like the Air-Mail envelope top flap opening `0° → 176°`) directly in front of a rising portrait card:
- Angle rotation alone can allow the flap tip to intersect the subject's forehead in perspective projection.
- Always transition the hinge's `Z` depth smoothly behind the rising portrait (`ez + 0.18 → ez + 0.02`) across the mid-swing window (`flap_u ∈ [0.35, 0.65]`) so the open flap rests cleanly behind the photo.

## 5. Portrait Safety & Anti-Slideshow Rules

- **Portrait-Safe Crop (`focus_y = 0.25–0.26`):** Always bias vertical cover crops toward the upper quarter so faces and eyes are never clipped in Polaroid, postage-stamp, or magazine-torn frames.
- **Face-Safe Vehicle Lanes:** Keep flying vehicles (origami airplane, hot-air balloon) in dedicated upper/left corridors during photo beats (B04, B05, B11) and only bring them center-stage during pure non-photo narrative beats (B02, B06, B07, B10).
- **Default Soundtrack Lock:** Keep the bundled `engine/audio/somebody_to_you_44p5s.flac` + `voyage_audio_features_60fps.json` unless intentionally re-timing all 16 beats; swapping audio without re-choreographing desynchronizes whips, live-ink timing, and chorus explosions.

## 6. Hard QA Thresholds

- `1920×1080` (or custom even resolution), `60/1` CFR, `yuv420p`, `bt709` (`space/primaries/transfer`), AAC `192k 44.1 kHz` stereo, `av_drift_ms <= 20.0 ms` (`0.0 ms` target).
- `video_qa.py`: `failed: []` (`peak_db <= -0.5`, `longest_silence_s <= 1.0`, `longest_still_s <= 2.0`, `longest_shot_s <= 12.0`).
- `qa_tools.py`: `dark_lt10 == 0`, `white_gt242 == 0`, `center_near_static_10fps_pct <= 5.0%`, `pct_active_gt0_5 >= 55.0%`.
