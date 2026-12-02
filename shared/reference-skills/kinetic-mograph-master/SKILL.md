---
name: kinetic-mograph-master
description: Master playbook and reference kit for dissecting reference videos, applying Additive Keyframe Overlapping physics (Alight Motion Ping-Pong Null relay rigs), and building commercial-grade kinetic motion graphics without stiff slideshow pacing. Use whenever creating, reverse-engineering, auditing, or fixing motion graphics, kinetic typography, UI motion, lyric videos, or camera choreography.
metadata:
  author: FenomanSKY
  version: "1.0.0"
  category: motion-physics
---

<!-- [Modified by Gemini - 2026-12-02] Global English Translation of Kinetic Mograph Master Playbook -->
# Kinetic Mograph Master Skill (Camera Physics & Motion QA)

This reference skill combines two core production pillars so any AI agent immediately understands commercial kinetic motion-design standards without re-learning them from scratch:

1. **Motion Dissection Playbook (`references/claude-thought-playbook.md`):** 2 fps & 6 fps reference breakdown, codifiable motion grammar, reusable component architecture, anti-PowerPoint rules, and measurable QA.
2. **Alight Motion Additive Keyframe Overlapping Physics (`references/keyframe-overlapping-physics.md`):** Relay camera rigs (*Ping-Pong Null chains*) that keep camera velocity continuously above zero and carve natural inertia arcs on direction changes.

> **Bundled Files:**
> - `references/claude-thought-playbook.md` — Complete reference-dissection & motion architecture playbook.
> - `references/keyframe-overlapping-physics.md` — Deep dive into Additive Keyframe Overlapping, velocity vector summation, and overlap vs. hold rules.
> - `references/remotion-pitfalls-and-pipeline.md` — Render + audio muxing patterns, anti-black-flash transition fixes, and anti-cheat QA standards.
> - `scripts/mograph_kit.tsx` — Reusable TypeScript/Remotion reference kit (`EZ`, `add`, `evalCamChain`, `useF`, `measureTextWidth`, `Row`, `Tile`, `Trans`, `LiveWaveform`).
> - `scripts/qa_and_audio_tools.py` — Automated Python utility for 2/6 fps contact sheets, RMS JSON extraction, and explicit-FPS `near_static %` & `mean_jerk` measurement on both full-frame and center-crop regions.

---

## 1. Core Principles (Read Before Writing Any Animation Code)

1. **Motion graphics are motion systems, not collections of elements.** A slideshow answers *"what element appears?"*. Motion graphics answer *"what moves on every frame, how does velocity carry across moves, and what bridges into the next scene?"*
2. **Storyboards define content; design the motion system first.**
3. **Translate references into codifiable rules** (frame durations, cubic-bezier curves, overlap %, transforms) — never vague adjectives like "smooth" or "clean."
4. **Zero dead stops on moving cameras.** Whenever a camera moves across beats, consecutive camera moves almost always **overlap**, except at intentional dramatic freezes.
5. **Zero dead frames — verified quantitatively.** Always audit with contact sheets AND inter-frame pixel deltas on the **`CENTER (50%×50%)`** crop at a matching sampling FPS.

---

## 2. Mandatory End-to-End Pipeline

### Phase A — Reference & Audio Dissection
1. Inspect the reference video (`ffprobe` for resolution, fps, duration) and extract the audio + RMS amplitude envelope (`scripts/qa_and_audio_tools.py audio`).
2. **Pass 1 (`2 fps` contact sheet):** Map global structure — scene count, sequence, pacing, color palette, and contrast beats.
3. **Pass 2 (`6–12 fps` contact sheet on key transitions/morphs):** Log per-moment mechanics:
   - Moving subject & transform type (position, scale, rotation, blur, path draw)
   - Duration in frames & easing curve
   - Overlap percentage against the preceding move
   - Visual bridge carried into the next scene
4. **Distill into 8–12 codifiable motion rules** before writing engine or scene code.

### Phase B — Relay Camera System (Additive Keyframe Overlapping)
Key physics rule derived from Alight Motion multi-Null camera rigs:
- **NEVER** chain sequential camera keyframes that decelerate to a complete halt (`V = 0`) between moves (produces robotic, stop-start motion).
- **ALWAYS** apply **Additive Keyframe Overlapping**:
  - Every subsequent camera move **must begin accelerating at 65%–84% progress of the preceding move** (overlapping 240–500 ms on the deceleration tail of the previous move).
  - In layer-based editors (Alight Motion / After Effects), this uses a **Ping-Pong Null Rig** where alternating parent Nulls hand off momentum.
  - In code (Python, Remotion, WebGL, GSAP), the exact mathematical equivalent is **additive delta summation**:
    $$P_{\text{total}}(t) = P_0 + \sum_{i} \Delta P_i(t) \implies V_{\text{total}}(t) = \sum_{i} V_i(t)$$
  - **Physical Result:**
    1. Total velocity never collapses to zero at transitions (*continuous momentum*).
    2. Whenever movement changes direction (e.g., right → down-left diagonal), residual velocity blends with the new acceleration vector to trace a **natural curved inertia arc** instead of a sharp 90° corner.

**Standard Mograph Cubic-Bezier Presets:**
- `amTail`: `cubicBezier(0.42, 0.0, 0.356, 1.0)` — assertive launch, long braking tail (Move 1 / pull-backs)
- `amMid`: `cubicBezier(0.42, 0.0, 0.439, 1.0)` — default relay camera tracking (Move 2 & 4)
- `amSym`: `cubicBezier(0.42, 0.0, 0.580, 1.0)` — balanced S-curve ease-in-out (Move 3)
- `amSmooth`: `cubicBezier(0.42, 0.0, 0.498, 1.0)` — gentle settles & continuous drift (Move 5)
- `amOut`: `cubicBezier(0.42, 0.0, 0.000, 1.0)` — snappy pop-in with long deceleration
- `whip`: `cubicBezier(0.68, 0.0, 0.280, 1.0)` — fast whip-pan / scene transition

**When Overlap Is Mandatory vs. Forbidden:**

| Category | Mandatory Overlap | Hold / Do Not Overlap |
| :--- | :--- | :--- |
| **Camera** | All pans across lyrics/cards, zoom → pan → tilt chains, whip transitions | Intentional dramatic freeze or blackout on a vocal drop |
| **Direction Changes** | Every corner or heading shift to create organic inertia arcs | Intentional robotic/digital snap steps |
| **Elements & UI** | Incoming scene pulls in before outgoing scene finishes exiting; card follow-through | Mechanical clock ticks, vocal-locked character typing slots, or dense small text reads (apply gentle micro-drift instead) |

### Phase C — Code Architecture & Anti-PowerPoint Rules
- Build reusable primitives (`evalCamChain`, measured-width `Row`, `Tile`, anti-black-flash `Trans`, `useF()`, `LiveWaveform`).
- **Every visual element needs 3 phases:** Enter (blur-in / spring / draw) → Live (drift / camera glide / ambient motion) → Exit (whip / blur-out / match-cut).
- **Hard Rules:**
  - Never exceed ~6 consecutive frames without visible focal motion.
  - Zero unintended blank screens or crossfade black flashes (outgoing scene stays opaque `opacity = inP` during crossfade while incoming scene fades in over it).
  - Never apply negative `inset` on `<AbsoluteFill>` for camera shake (use centered `scale` overscan).
  - When rendering headless video without reliable audio server access, render silent H.264 first and mux audio cleanly with `ffmpeg -c:v copy -c:a aac -b:a 192k -shortest`.

### Phase D — Mandatory Honest QA (Never Skip)
1. Run `scripts/qa_and_audio_tools.py sheet` (`2 fps`) and `scripts/qa_and_audio_tools.py metrics <video.mp4> --fps 10 --center 0.5` (plus `--fps 30` when benchmarking 30/60 fps smoothness).
2. **Never compare metrics across different sampling FPS** (`10 fps` vs. `30 fps` are not equivalent), and **always inspect `CENTER (50%×50%)`** so slow background gradients or bottom waveforms cannot disguise a frozen main subject.
3. Visually inspect the contact sheet for black frames, edge clipping, ghost text, or stalled scenes.
4. Fix every measured defect and re-render before delivery.
