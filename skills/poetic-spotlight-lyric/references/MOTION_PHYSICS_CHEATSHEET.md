<!-- [Modified by Gemini - 2026-12-03] Self-Contained Motion Physics & Spotlight Cheatsheet for Skill #03 -->
# Motion Physics & Optical Hygiene Cheatsheet (`poetic-spotlight-lyric`)

*Self-contained reference bundled directly inside Skill `#03` so standalone `npx skills add` installations retain every hard rule.*

---

## 1. Continuous One-Take Momentum (Zero `V = 0` Stalls)

- **Spring-Damped Steadicam:** Drive `(cx, cy, zoom, rx, ry, rz)` through a critically damped second-order spring (`zeta = 0.96–0.98`) rather than disconnected per-line linear tweens.
- **Living Telephoto Breath:** Always preserve subtle multi-frequency sinusoidal micro-sway (`~3–5 px` translation, `~0.008` zoom) so even held emotional pauses never freeze (`10 fps CENTER near_static = 0.00%`).
- **Overlapping Ethereal Line Handoff:** Hand off camera tracking `0.16 s` before the next phrase's onset while keeping the previous phrase drifting upward (`-76 px`) and back in depth (`+190 px` Z) over `0.65 s` — never hard-cut text off screen.

---

## 2. Spotlight & Optical Compositing Rules (Critical Pitfalls)

1. **No Binary Masks on Warped Glows:** Never use hard boolean masks (`x <= sx_hi`) for spotlight trails. Always use smooth cubic Hermite falloffs (`u*u*(3 - 2*u)`) over `>= 100*ss` width plus a **2D outer border feather** inside generous stage margins (`pad_x >= 240*ss`), or `cv2.warpPerspective` will expose harsh vertical seams or rectangular edges.
2. **In-Place NumPy Buffer Discipline:** Every `_render_*` background compositor receives `buf` by reference. **Never write `buf = buf * ...`** inside a layer method — Python rebinds the local variable and silently discards the entire layer! Always mutate in-place (`buf *= ...; buf += ...`).
3. **Literary Italic Kerning:** Serif italic fonts lean ~12–15° rightward. Always add extra horizontal spacing (`space * 1.52`) plus `+0.16 * font_size * ss` clearance after italic words so slanted letters never touch regular words.
4. **Central Readability Scrim:** Maintain a subtle Gaussian dark-luxury band scrim across `gy = 0.50` so thin serif strokes remain effortless to read over bright bokeh fairy lights or aurora ribbons.
5. **Early Finale Pull-Back Accounting for Spring Lag:** Because a critically damped spring lags ~`0.30 s` behind its raw target, start `overview_mix` at `lines[-1].end - 0.32 s` (duration `~0.95 s`) with `fit_zoom = min(0.86, 850.0 / total_width)` so the full final phrase settles symmetrically before fade-out.

---

## 3. Honest Anti-Cheat QA Protocol

- **Preview Stills First:** Always inspect `6–9` preview stills (`render.py --preview`) before committing to a 2,000-frame 60 fps render.
- **Measure Both `FULL` and `CENTER (50%×50%)`:** Ambient snow or grain can mask a frozen center subject; verify `CENTER near_static < 1.0%` at `10 fps` and `FULL mean_jerk < 1.2` at `30 fps`.
- **Inspect Contact Sheets Visually:** Open `qa_sheet_2fps.jpg` and `qa_strip_10fps_*.jpg` directly before shipping.
- **Audio Honesty:** AI agents cannot hear audio — verify `peak_dB <= -0.5 dB`, `mean_dB`, `longest_silence_s`, and exact A/V duration match numerically, and recommend human listening review.
