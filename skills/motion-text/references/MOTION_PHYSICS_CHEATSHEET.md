<!-- [Modified by Gemini - 2026-12-02] Self-Contained Motion Physics & QA Cheatsheet for Standalone Skill Installs -->
# Motion Physics & Anti-Static QA Cheatsheet

This concise cheatsheet bundles the essential physics rules from Gainmotion's `kinetic-mograph-master` playbook directly inside `skills/motion-text/` so standalone installations (e.g., via `npx skills add`) stay 100% self-contained.

---

## 1. Core Principle: Additive Keyframe Overlapping

Commercial motion graphics never stop dead (`V = 0`) between consecutive camera moves. Instead of piecewise sequential keyframes, camera segments **overlap by 65%–84%** so the deceleration tail of Move `N` merges seamlessly into the acceleration ramp of Move `N+1`:

$$P_{\text{total}}(t) = P_0 + \sum_i \Delta P_i(t) \implies V_{\text{total}}(t) = \sum_i V_i(t)$$

**Resulting Kinematics:**
1. **Continuous Momentum:** Camera velocity never collapses to zero at move boundaries.
2. **Organic Inertia Arcs:** When direction shifts (e.g., horizontal right tracking → diagonal carriage-return left-down), residual velocity blends with the new vector to carve a smooth curve instead of a robotic 90° corner.

---

## 2. Standard Cubic-Bezier Easing Curves (`engine/engine/easing.py`)

| Curve Name | Cubic Bezier `(x1, y1, x2, y2)` | Ideal Role |
| :--- | :--- | :--- |
| `amTail` | `(0.42, 0.0, 0.356, 1.0)` | Strong launch with long braking tail (opening move, grand pull-back) |
| `amMid` | `(0.42, 0.0, 0.439, 1.0)` | Default relay camera tracking & carriage-return sweeps |
| `amSym` | `(0.42, 0.0, 0.580, 1.0)` | Balanced symmetric S-curve ease-in-out |
| `amSmooth` | `(0.42, 0.0, 0.498, 1.0)` | Gentle settles and micro-drift adjustments |
| `amOut` | `(0.42, 0.0, 0.000, 1.0)` | Fast pop-in for popups, glyph ignition, and UI cards |
| `whip` | `(0.68, 0.0, 0.280, 1.0)` | High-velocity whip transitions |

---

## 3. When to Overlap vs. When to Hold

- **ALWAYS Overlap:** Word-to-word tracking, carriage-return line sweeps, zoom-out breath into next line, 3D tilt polarity shifts, and transition into overview outro.
- **Intentional Hold / Minimal Motion:**
  - Deliberate `dramatic_snap` blackout timed to a vocal drop.
  - Individual character typing slots (synced strictly to vocal word timestamps, while the camera still performs gentle continuous micro-drift so the center frame stays alive).

---

## 4. Honest Anti-Cheat Motion QA Rules

1. **Always Measure `CENTER (50%×50%)` Alongside Full Frame:** Background grain or ambient vignettes can fake a 0% full-frame `near_static` score even when the focal lyrics are completely frozen.
2. **Match Sampling FPS Strictly:** Never compare a `10 fps` metric against a `30 fps` metric. Always audit both `10 fps` (`CENTER near_static < 1.0%`) and `30 fps` (`CENTER mean_jerk <= 1.0`).
3. **Always Visually Inspect Contact Sheets:** Numbers catch dead air and frozen motion, but visual inspection of `qa_sheet_2fps.jpg` and 10 fps strips catches clipped popups, descender collisions, and color banding.
