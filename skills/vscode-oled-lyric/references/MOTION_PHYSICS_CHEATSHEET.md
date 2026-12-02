<!-- [Modified by Gemini - 2026-12-03] Self-Contained Motion Physics & QA Cheatsheet for Standalone Skill #02 Installs -->
# Motion Physics & Anti-Static QA Cheatsheet (`vscode-oled-lyric`)

This concise cheatsheet bundles the core physics rules from Gainmotion's `kinetic-mograph-master` playbook directly inside `skills/vscode-oled-lyric/` so standalone installations (e.g., via `npx skills add FenomanSKY/Gainmotion --skill vscode-oled-lyric`) remain 100% self-contained.

---

## 1. Core Principle: Additive Keyframe Overlapping

High-end 3D macro IDE lyric videos never collapse to zero camera velocity (`V = 0`) between consecutive words or lines. Instead of piecewise sequential stops, camera segments **overlap by 65%–82%** so the braking tail of Move `N` blends smoothly into the launch ramp of Move `N+1`:

$$P_{\text{total}}(t) = P_0 + \sum_i \Delta P_i(t) \implies V_{\text{total}}(t) = \sum_i V_i(t)$$

**Resulting Kinematics:**
1. **Continuous Momentum:** Combined with subtle sinusoidal gimbal breathing and RMS-linked micro-zoom, camera velocity never hits `0`.
2. **Curved Carriage-Return Whip-Glides:** When transitioning from the end of one line to the start of the next, a brief `+18%` zoom-out pulse + opposing Dutch roll kick + directional 5-tap blur (`<= 1.5 px` tap spacing) carves an organic diagonal arc without double-vision ghosting.

---

## 2. Standard Cubic-Bezier Easing Curves (`engine/camera.py`)

| Function | Cubic Bezier `(x1, y1, x2, y2)` | Ideal Role |
| :--- | :--- | :--- |
| `ez_am_tail` | `(0.42, 0.0, 0.356, 1.0)` | Opening dive-in from VS Code tabs, IntelliSense lift, Terminal outro pull-back |
| `ez_am_mid` | `(0.42, 0.0, 0.439, 1.0)` | Default word-to-word horizontal relay tracking |
| `ez_am_sym` | `(0.42, 0.0, 0.580, 1.0)` | Balanced symmetric settles and alternate tracking steps |
| `ez_am_smooth` | `(0.42, 0.0, 0.498, 1.0)` | Final slow continuous drift during Integrated Terminal outro |
| `ez_am_out` | `(0.42, 0.0, 0.000, 1.0)` | Crisp depth kick at carriage-return launch |
| `ez_whip` | `(0.68, 0.0, 0.280, 1.0)` | Rapid carriage-return sweep & stanza pull-back launch |

---

## 3. Macro-OLED Visual Discipline

- **Bind OLED Sub-Pixel Stripes to Texture Space:** Always apply the RGB vertical triad modulation *before* `cv2.warpPerspective` (weighted by `macro_factor`) so sub-pixels magnify naturally on close-ups and vanish cleanly during wide pull-backs with zero screen-space moire.
- **Keep Active-Line Reflection Exclusive:** Only mirror the currently active code line directly beneath its bottom hairline (`scaleY(-1)`, `0.72×` height, `sigma 1.7` blur, `0.38` decaying alpha) so completed lines stay crisp and uncluttered.
- **Let `terminal_outro` Own the Closing Pull-Back:** If the final closing `}` line starts inside `terminal_outro`, hand camera ownership to the outro move so carriage-return logic never fights the terminal centering.

---

## 4. Honest Anti-Cheat Motion QA Rules

1. **Always Measure `CENTER (50%×50%)` Alongside Full Frame:** Verify `10 fps CENTER near_static < 1.0%` (target `0.00%`) so background noise cannot mask a frozen editor viewport.
2. **Match Sampling FPS Strictly:** Compare `10 fps` metrics only against `10 fps` baselines, and `30 fps` against `30 fps`.
3. **Always Visually Inspect Previews & Contact Sheets:** Run `--preview-times` first to catch IntelliSense clipping or terminal framing offsets before committing to a full 60 fps or 120 fps render.
4. **Never Claim Audio Was Heard:** AI agents verify audio numerically (`peak_db <= -0.5`, `longest_silence_s <= 1.0`, exact duration match) and must state that clearly.
