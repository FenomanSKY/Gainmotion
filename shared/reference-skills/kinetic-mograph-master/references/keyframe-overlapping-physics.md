<!-- [Modified by Gemini - 2026-12-02] Global English Translation of Additive Keyframe Overlapping Physics -->
# Additive Keyframe Overlapping Physics (Alight Motion Rig Analysis)

This document breaks down the single most important camera-kinematics pattern extracted from three Alight Motion reference projects (`New Project 21.xml`, `New Project 22.xml`, and `New Project 23.xml`).

---

## 1. Sequential vs. Overlapping Motion (Project 21 vs. Project 22)

### Project 21 — Non-Overlapping Sequential Keyframes (WRONG / ROBOTIC)
- All 4 keyframes live on a **single layer**:
  - Keyframe 1 → 2 (`0 ms → 1089 ms`): Move 1.
  - Keyframe 2 → 3 (`1089 ms → 1323 ms`): **234 ms dead pause (`V = 0`)**.
  - Keyframe 3 → 4 (`1323 ms → 1996 ms`): Move 2.
- **Visual result:** The camera travels, hits a wall, pauses stiffly, then restarts — immediately reading as amateur or automated.

### Project 22 — Overlapping via Parent Null (CORRECT / ORGANIC)
- Move 1 lives on the **Child layer**: `0 ms → 1152 ms`, curve `cubicBezier(0.42, 0.0, 0.0, 1.0)`.
- Move 2 lives on **Parent `Null 1`**: starts at `521 ms` (`522 ms → 1702 ms`), curve `cubicBezier(0.42, 0.0, 0.36..0.40, 1.0)`.
- **Visual result:** Before Move 1 finishes decelerating, `Null 1` is already accelerating. Because final position equals `Child + Null`, motion flows continuously with zero dead pause.

---

## 2. Deep Dive: Ping-Pong Null Relay Camera Rig (Project 23)

In `New Project 23.xml` (`totalTime = 9580 ms`), 4 static objects at distinct coordinates are parented to a **3-tier Null relay chain**:
`4 Shapes` → `Null 1` → `Null 1 Copy` → `Null 1 Copy 2`

To drive 5 consecutive camera moves without stacking 5 separate Null layers, `Null 1 Copy` and `Null 1 Copy 2` alternate in a **Ping-Pong relay**:

| Move | Null Layer | Start → End Time | Duration | Overlap With Prior Move | `cubicBezier` Curve |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Move 1** | `Null 1` | `0 ms → 1500 ms` | 1500 ms | — (opening) | `(0.42, 0, 0.356, 1)` |
| **Move 2** | `Null 1 Copy` (seg. 1) | `1039 ms → 2455 ms` | 1416 ms | **461 ms** (starts at **69%** of Move 1) | `(0.42, 0, 0.439, 1)` |
| **Move 3** | `Null 1 Copy 2` (seg. 1) | `1955 ms → 3512 ms` | 1557 ms | **500 ms** (starts at **65%** of Move 2) | `(0.42, 0, 0.580, 1)` |
| **Move 4** | `Null 1 Copy` (seg. 2) | `3270 ms → 4612 ms` | 1342 ms | **242 ms** (starts at **84%** of Move 3) | `(0.42, 0, 0.403, 1)` |
| **Move 5** | `Null 1 Copy 2` (seg. 2) | `4296 ms → 5623 ms` | 1327 ms | **316 ms** (starts at **76%** of Move 4) | `(0.42, 0, 0.498, 1)` |

**Relay Insight:**
- While `Null 1 Copy` rests (`2455 → 3270 ms`), `Null 1 Copy 2` actively drives Move 3.
- Before Move 3 stops, `Null 1 Copy` re-engages at `3270 ms` (84% progress of Move 3).
- Result: **0 ms of camera dead air** across the entire 5,623 ms sequence.

---

## 3. Physics Behind Overlapping

Each `cubicBezier(0.42, 0, ~0.40..0.58, 1)` segment produces a bell-shaped velocity curve: starts at `0` → peaks near mid-move → decays smoothly back toward `0` along its braking tail.

1. **Velocity Vector Summation ($V_{\text{total}} = V_{\text{prev}} + V_{\text{next}}$):**
   When Move `N` enters the final 20%–35% of its deceleration tail, Move `N+1` is already ramping up. The deceleration tail is caught seamlessly by the new acceleration, so camera speed never touches zero.
2. **Organic Curved Turns (*Inertia Arcs*):**
   When heading shifts (e.g., down-left `(-1000, +194)` → down-right `(+1334, +346)` → up-right `(+1271, -1084)`), the residual vector of Move `N` adds directly to the incoming vector of Move `N+1`. The resultant path naturally curves like physical camera inertia — eliminating harsh 90° corners.

---

## 4. Practical Implementation in Code (Python / Remotion / JS)

Never use piecewise sequential keyframes (`interpolate(f, [0, 30, 60, 90], [v0, v1, v2, v3])`) for cameras because each knot forces `V = 0`. Sum independent additive deltas (`evalCamChain`), starting each segment at **65%–84%** of the previous segment's progress:

```ts
const moves = [
  {s: 0,  e: 24, dx: -300, dy:  20, ds:  0.06, dr: -1.0, ez: EZ.amTail},
  {s: 16, e: 42, dx: -300, dy: -24, ds: -0.02, dr:  1.4, ez: EZ.amMid}, // (16 - 0) / 24 = 66.7% of Move 1
  {s: 34, e: 60, dx: -300, dy:  18, ds:  0.04, dr: -1.2, ez: EZ.amSym}, // (34 - 16) / (42 - 16) = 69.2% of Move 2
];
```

**Mandatory vs. Intentional Hold Checklist:**
- **Always Overlap:** Continuous camera chains (pans, zooms, tilts, carriage-return sweeps), direction changes, and scene-to-scene transitions.
- **Hold Deliberately:** Dramatic vocal-drop blackouts/freezes, mechanical rhythms (clock ticks, vocal-locked character slots), and dense micro-text reading holds (use subtle continuous micro-drift instead of full freezes).
