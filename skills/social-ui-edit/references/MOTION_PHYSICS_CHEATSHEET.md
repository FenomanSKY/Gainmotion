<!-- [Modified by Gemini - 2026-12-04] Self-Contained Motion Physics & Craft Cheatsheet for Gainmotion Skill #05 (social-ui-edit) -->
# Motion Physics & Preset Craft Cheatsheet — Skill #05 (`social-ui-edit`)

> Self-contained engineering reference for standalone installations (`npx skills add`). Summarizes the core kinematics, shader formulas, and craft/QA rules that make Skill `#05` feel like a hand-crafted 60 fps social-UI edit instead of a flat slideshow.

---

## 1. Frame-Sampled Curve Interpolation (`T01–T38`)

Instead of relying solely on crude cubic-bezier approximations, `design: "ref4-film"` stores the measured 30 fps normalized progress arrays (`curve30`) in `motion_events` and evaluates them linearly at 60 fps (and at every 4× shutter sub-sample):

```python
pos = max(0.0, min(event["end30"] - event["start30"], t * 30.0 - event["start30"]))
lo = int(pos)
curve = event["curve30"]
progress = lerp(curve[lo], curve[min(lo + 1, len(curve) - 1)], pos - lo)
```

- **Why it feels cinematic ("roller-coaster" pacing):** Notice the acceleration-to-deceleration phase ratios in `T04/T21` (`11:6` slow wind-up into high-speed iris snap), `T06/T23` (`9:16` fast swipe into velvety settle), and `T13/T30` (`5:18` brisk launch into long friction glide). Never replace these with uniform linear ramps or rushed `80 ms` pops.

---

## 2. Steady-UI Stability vs. Expressive Transitions (Zero Gratuitous Shake)

A key discovery from side-by-side user testing:
- **Never apply synthetic high-frequency camera shake** (`sin(t * 20)` jitter) on steady UI cards (`feed`, `status`, `library`) or close-up portraits (`portrait`, `editorial`). Viewers immediately notice micro-trembling on clean typography and faces.
- Restrict high-velocity motion to **deliberate transition windows** (`T01–T38`), **spinning physical props** (`CD-R` at `−118.97°/s`), **live video clip motion** (`8` slots), and **gentle continuous drift** (`1.035 → 1.082` zoom across editorial portraits).

---

## 3. Two-Stage Cinema Letterbox Aperture (`cinema_bars`)

During both CD-R scenes (`S03` and `S11`), top/bottom black cinema bars animate smoothly across two plateaus scaled proportionally to output height (`height / 1080`):
1. **Stage 1 (`50 px` @ 1080p):** Ramps from `0 → 50 px` as the iris lands on the spinning disc.
2. **Stage 2 (`116 px` @ 1080p):** Tightens to an `848 px` cinematic aperture during the `artist-` / circular live video climax, then opens smoothly back to `0 px` on the `disc_zoom` punch-out.
3. **Readable-margin pinning:** When `cinema_bars` is active, `ReferenceScene.draw_disc` resets the camera matrix for the `Lyrics` and `artist-` columns so they stay pinned cleanly inside the `848 px` vertical window with zero clipping during the disc punch-out.

---

## 4. GL Scissor Isolated 1-Tile Library Column Reels (`reel_starts30`)

To reproduce the iconic iOS Photos 3×3 micro-scroll without bleeding outside the grid or disturbing neighboring columns:

```python
# Screen-space scissor matching the scaled 3x3 grid viewport (y = 143..620 in 960x720 design units)
y0 = round((360 + (143 - 360) * z) * h / 720)
y1 = round((360 + (620 - 360) * z) * h / 720)
c.ctx.scissor = (0, y0, w, max(1, y1 - y0))
```

- Scroll curve: `ease_out_expo(p) = (1 - 2**(-10*p)) / (1 - 2**-10)` over `6` frames at `30 fps` (`12` frames / `200 ms` at `60 fps`).
- **Beat 1:** Column 2 shifts `-160` design units (exact 1 tile pitch up) while Columns 0 and 1 stay at `0.00 px` displacement.
- **Beat 2:** Column 0 shifts `+160` design units (exact 1 tile pitch down) while Columns 1 and 2 stay at `0.00 px` displacement.
- Always wrap scissor usage in `try ... finally: c.ctx.scissor = None` so subsequent text/description layers are never clipped.

---

## 5. GLSL Stage-Lighting `warmGrade` Shader

Real concert/stage video clips frequently carry heavy cool violet/blue spotlight spill that clashes with warm daylight portrait photos. The fragment shader neutralizes blue excess cleanly on GPU without flattening skin separation:

```glsl
float spill = smoothstep(0.015, 0.46, rgb.b - min(rgb.r, rgb.g));
float light = dot(rgb, vec3(0.2126, 0.7152, 0.0722));
vec3 neutral = mix(rgb, vec3(light), 0.38 * spill);
vec3 warm = neutral * vec3(1.045, 1.018, 0.885) + vec3(0.024, 0.010, 0.001);
warm += spill * vec3(0.078, 0.030, -0.060);
rgb = mix(rgb, clamp(warm, 0.0, 1.0), warmGrade);
```

Set `"warm_grade": 0.25` to `1.0` per media entry in the manifest; omit it for neutral photos.

---

## 6. Adaptive 4× Shutter Motion Blur (`Film.frame`)

- **Real video clips** already carry natural camera shutter blur, so `manual` / `ref4-film` mode applies 4× subframe blending (`shutter = 0.16` frame) specifically during designed transitions (`dt < transition_sec`) and kinetic UI templates (`disc`, `sms`, `collage`, `story`, `feed`), while keeping steady portrait video razor-sharp at 1× (`count = 1`).
- **Hard-cut clamping:** Subframe timestamps are clamped to `[s.start, s.end - 1e-8]` so consecutive scenes never ghost across hard cut boundaries.

---

## 7. Anti-Blank & Anti-Checkerboard QA Discipline

1. **Frame `0` rule:** Never start on a pure black frame (`mean luma < 10`). Open directly on an active, populated UI frame.
2. **Full-bleed editorial rule:** `portrait` and `editorial` scenes must cover `100%` of the canvas (`960×720`) with `0 px` exposed checkerboard or letterboxing gaps.
3. **Final frame rule:** Keep live motion or a crisp closing graphic visible through the final frame (`last_luma > 30`) instead of fading prematurely to dead black.
4. **Always run `test_engine.py`, `qa_tools.py`, and `video_qa.py`** and visually inspect `qa_sheet_2fps.jpg` before shipping any rendered MP4.
