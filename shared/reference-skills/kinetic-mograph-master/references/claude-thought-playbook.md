<!-- [Modified by Gemini - 2026-12-02] Global English Translation of Reference Dissection & Mograph Playbook -->
# Playbook: Dissecting References & Building Kinetic Motion Graphics

A systematic workflow for converting reference videos into codifiable motion rules and building commercial-grade kinetic motion graphics without stiff slideshow pacing.

---

## 0. Core Principles

1. **Motion graphics are motion systems, not layouts.** Slides ask *"what element appears?"* Motion graphics ask *"what moves on every frame, and what carries forward from the previous scene?"*
2. **Storyboards determine content; motion must be designed separately.** A 100% accurate storyboard without motion choreography still looks like a deck.
3. **Convert observations into codifiable rules** — never vague impressions ("clean", "smooth").
4. **No frame should feel dead.** Measure it quantitatively instead of guessing.

---

## 1. Dissecting a Reference Video

### 1a. Multi-Rate Observation
- **Pass 1 — Global Map (`2 fps` contact sheet):** Count scenes, map order, pacing rhythm, and mood/contrast shifts.
- **Pass 2 — Micro-Mechanics (`6–12 fps` contact sheet on transitions/morphs):** Inspect exactly what changes from frame to frame.
- **Never judge motion from a single still frame.** Motion lives only in frame-to-frame deltas.

### 1b. Questions to Answer for Every Visual Event

| Question | Concrete Reference Answer |
| :--- | :--- |
| What moves? | Text, logo tile, path line, 3D camera, background |
| Which transform? | Position, scale, blur, opacity, rotation, stroke path |
| How many frames? | ~14 frames for word blur-in |
| What curve? | Fast launch with long braking tail (ease-out), overshoot, or symmetric S-curve |
| What stagger? | Word 1, +7 frame delay, Word 2 |
| What bridges to the next scene? | Logo zooms exponentially until its fill becomes the next background |
| What happens on secondary layers? | Ambient gradient drifts gently; shadows shift with depth |

### 1c. Checklist of Details to Capture
- **Transitions:** Blur-whip, zoom-through, match-cut, wipe — exact type and frame span.
- **Typography reveal:** Per-character, per-word, per-line, masked slide, or blur-in.
- **Layout behavior:** Does a line smoothly re-center as words enter? Does an icon push text aside?
- **Camera rig:** Pan, zoom, 3D perspective tilt, speed, and exact overlap points.
- **Depth cues:** Depth-of-field blur, multi-layer shadows, parallax layers.
- **Rhythm:** Fast bursts, controlled holds, and high-contrast beats (e.g., a dark beat between bright scenes).
- **Palette & type:** Color count, font weights, and text scale relative to canvas width.
- **What is intentionally absent:** Great references omit clutter and focus all craftsmanship on one hero motion.

---

## 2. Turning Observations into Codifiable Motion Vocabulary

Translate notes into executable specs:
- Word enter: `opacity 0→1`, `blur 14px→0`, `translateY 18→0`, `scale 0.94→1` over ~16 frames (`ease-out`).
- New words smoothly shift and re-center the active row.
- Logo emerges from blur and zooms exponentially until its solid fill covers the frame (match-cut).
- Progressive SVG stroke draw with camera tracking the tip and blur proportional to camera velocity.
- Adjacent scenes overlap by ~8 frames with a blur crossfade.
- One dark scanline beat breaks visual monotony.

Rules like these compile directly into code; "make it feel fluid" does not.

---

## 3. Designing the System Before Coding

1. **Lock duration and FPS** in exact frames (e.g., `15 s × 30 fps = 450 frames` or `29 s × 60 fps = 1,740 frames`).
2. **Break into purposeful beats/scenes** (hook, reveal, build, contrast, climax, resolution) with explicit frame budgets.
3. **Design scene bridges first** — decide what visual anchor carries over before filling scene copy.
4. **Constrain palette** (4–5 purposeful colors) and **typography** (1 family, 2–3 weights).
5. **One hero focal point per beat.** Keep supporting elements quiet.
6. **Inject storyboard copy/data last** into the already-working motion rig.

---

## 4. Reusable Code Architecture (Remotion / Code Engines)

- **Build shared primitives instead of copy-pasting per scene:**
  - `Row`: per-word blur-in with automatic measured re-centering
  - `Tile`: layered depth-shadow card/icon container
  - `LightBG` / `BlueBG` / `DarkBG`: subtly drifting radial backdrops
  - `Trans`: anti-black-flash overlapping transition wrapper
- **Local scene frame offset (`useF()`):** Subtract scene start frame so every scene authors cleanly from local frame `0`.
- **Overlapping scenes:** Start scene `N+1` several frames before scene `N` finishes. Scene `N+1` fades in from blur on top while scene `N` blurs and scales subtly beneath without dropping opacity.
- **Choose the right interpolator:** `spring()` for organic pops/overshoot; `interpolate()` + cubic-bezier for choreographed camera curves, wipes, and progress bars. Guard negative frames with `Math.max(0, frame - delay)`.
- **Measure text widths — never guess.** Use Canvas 2D / FreeType glyph measurement for accurate centering and cursor alignment.
- **Derive secondary effects from motion data.** Bind directional blur magnitude directly to camera speed `|v_cam|` so effects feel physically grounded.

---

## 5. Motion Technique Recipes

| Effect | Implementation Recipe |
| :--- | :--- |
| Word blur-in | `opacity 0→1`, `blur(14px→0)`, `translateY 18→0`, `scale 0.94→1`, ~16 frames, ease-out |
| Live row re-centering | Sum `wordWidth * progress` across active words; start cursor at `(W - totalW) / 2` |
| Hero text pull-back | `scale 7→1`, strong ease-out, centered origin, optional accent sweep |
| Logo zoom-through | Exponential scale `60^t` with ease-in; shift transform origin onto a solid brand color patch |
| World camera | Single wrapper `translate(center) scale(z) translate(-cam)` driven by **Additive Keyframe Overlapping** |
| Drawn stroke | SVG path with `pathLength=1`, animated `strokeDashoffset` |
| Parallax grid | Subtle dot/grid pattern living inside world space moving naturally with the camera |
| Progress ring | SVG circle `strokeDashoffset` morphing cleanly into a checkmark at completion |
| RGB glitch | Three channels (red/cyan/white) with `screen` blend, decaying offset over ~16 frames |
| Scanlines | Subtle `repeating-linear-gradient` + edge vignette |
| Living backdrop | Radial gradients whose center coordinates drift smoothly via `sin`/`cos` |

---

## 6. Anti-PowerPoint Checklist

Every visual element must have three phases:
1. **Enter** (blur-in, spring, stroke draw, ignition pop)
2. **Live** (camera push-in, gentle drift, ambient float, cursor breathing)
3. **Exit** (blur-out, whip-pan, match-cut, overview pull-back)

Hard limits:
- Never exceed ~6 consecutive frames without visible motion on the primary subject.
- No unintended empty screens or abrupt hard cuts between continuous beats.
- Every scene carries at least one visual or kinetic bridge from the prior beat.
- Never use "fade in, then freeze."
- Vary motion vocabulary and pacing rhythm (fast bursts, deliberate holds, one high-contrast climax beat).

---

## 7. QA: The Step Agents Most Often Skip

1. **Render and visually inspect** a `2 fps` contact sheet of your own output.
2. **Measure motion quantitatively:** Compute inter-frame pixel deltas (`near_static %` near `0%` on the `CENTER 50%×50%` crop).
3. **Compare side-by-side with the reference** at identical moments (opening, transitions, climax).
4. **Inspect frame edges:** Check for clipped text, off-screen popups, or font-fallback overflow.
5. **Iterate from measured defects**, never vague guesses.

---

## 8. Prompt Template for Fresh Agent Context Windows

> You are building commercial kinetic motion graphics in code. Before writing scene code:
> 1. Dissect the reference into a per-moment table (subject, transform, frame duration, easing curve, overlap %, scene bridge).
> 2. Distill 8–12 codifiable motion rules.
> 3. Plan beats, frame budgets, and inter-scene bridges.
> 4. Build reusable motion primitives (measured text layout, living backdrop, transition wrapper, and `evalCamChain` for additive overlapping camera moves).
>
> Hard rules: no >6 static frames on the focal subject; all camera chains use Additive Keyframe Overlapping (`65%–85%` overlap with `cubicBezier(0.42, 0, 0.36..0.58, 1)`); every element has Enter, Live, and Exit motion.
>
> After rendering: generate a 2 fps contact sheet, measure `near_static %` and `mean_jerk` on both full frame and `CENTER (50%×50%)`, fix any stiff or static segments, and re-verify.

---

## 9. Common Mistakes That Produce Slideshows

- Laying out static slides and slapping fade-in opacity on top.
- Skimming a reference visually without writing down explicit numeric motion rules.
- Reusing one fade transition everywhere.
- Placing all elements flat on one plane with no camera space or depth of field.
- Using piecewise sequential camera keyframes that hit `V = 0` at every stop.
- Never inspecting the rendered output frames.
- Making random ad-hoc tweaks in a long context instead of fixing the underlying motion rules.
- Giving every element equal visual weight so the viewer has no focal anchor.
