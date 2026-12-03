<!-- [Modified by Gemini - 2026-12-03] Self-contained motion physics, 6x shutter blur, match-cut & QA cheatsheet for Skill #04 (os-world-lyric) -->
# Motion Physics & QA Cheatsheet (`os-world-lyric` — Skill #04)

Use this self-contained cheatsheet whenever designing, customizing, or auditing a 10-scene interactive 3D OS lyric video with `os-world-lyric` (even when installed standalone via `npx skills add`).

---

## 1. Three-Arc Overlapping Camera Formula (Zero `V = 0` Stops)

Every scene in `engine/scenes.py` layers **three overlapping smoothstepped camera arcs** plus gentle continuous breathing:

```python
A = ramp(q, -0.22, 0.42)
B = ramp(q,  0.24, 0.76)   # engages while A is still moving (~72% progress)
C = ramp(q,  0.61, 1.17)   # engages while B is still moving and carries momentum past cut
```

- **Why it works:** Velocity vectors sum smoothly across phase overlaps ($V_{\text{total}} = \sum V_i$), eliminating robotic starts/stops and keeping `10 fps FULL` and `CENTER (50%×50%)` `near_static` at **`0.00%`**.
- **Caret vs. Glyph Decoupling (`vscode_3d`):** Character visibility snaps cleanly on exact vocal beats (`code_progress(t)`), while camera `x` and `y` track smooth continuous ramps (`caret`, `baseline`) so line breaks never cause jarring camera pops.

---

## 2. 6× Subframe `180°` Shutter Motion Blur

When `--full-shutter` is passed to `engine/render.py` (or automatically during transitions, whip pans, petals, and fast typing in default mode), each output frame averages **6 full GPU scene evaluations** within a `180°` shutter window:

```python
dt = (((i + 0.5) / 6) - 0.5) * 0.5 / fps   # i = 0..5
```

- Re-evaluates camera pose, 3D tilt, transition shader `progress`, spinning vinyl, petals, and sparkles at every sub-sample.
- Eliminates strobing on fast horizontal whip pans, diagonal light-slash shears, and Calendar → Control Center zooms.
- Achieves ultra-silky **`30 fps FULL mean_jerk = 0.230`** and **`CENTER mean_jerk = 0.449`** on the showcase render.

---

## 3. Screen-Space Locked Icon Match-Cut (`calendar_card` → `control_center_bento`)

To trigger the automatic zero-jump circular star-icon match-cut:
1. Place a `control_center_bento` scene **immediately after** a `calendar_card` scene in `scenes[]`.
2. Set `"transition": "match"` on the `control_center_bento` entry.
3. `Film.__init__()` automatically pairs both scenes (`self.pairs`):
   - `calendar_card` zooms smoothly to **`3.75×`** centered on `(832, 568)` (star icon center) while zeroing `roll`, `yaw`, and `pitch` over the final `1.07 s`.
   - `control_center_bento` enters at exact **`3.75×`** centered on `(233, 357)` (top-left tile star icon center) with zero tilt, sharing the exact same `starbutton` texture and `86`-unit diameter, then pulls smoothly back to reveal the full Bento dashboard and dual sliders.

---

## 4. Seven GPU Transition Shaders (`compositor.py`)

| `transition` Value | Visual Behavior | Best Scene Pair |
| :--- | :--- | :--- |
| `swipe` | Horizontal 3D push + soft edge blend | General app-to-app switch (`pages_document` → `apple_notes`) |
| `slash` | **Diagonal golden light-slash + `745 px` 3D card shear** | Signature exit out of `vscode_3d` |
| `lift` | Vertical elevator slide upward | `imessage_chat` → `pages_document`, `apple_notes` → `vinyl_player`, `control_center_bento` → `symbolic_poster` |
| `flash` | Warm golden exposure wipe + bloom | `vinyl_player` → `calendar_card` |
| `match` | Zero-offset cross-blend for locked star-icon zoom | `calendar_card` → `control_center_bento` |
| `dissolve` | Gentle drifting cross-dissolve | `title_card` → `vscode_3d` |
| `iris` | Radiant circular golden starburst expansion from emblem center | `symbolic_poster` → `lock_screen_outro` |

---

## 5. Audio Tail & Hard QA Checklist

- **Optional Tail Envelope (`tail_gain_s`, `tail_gain_db`):** Smoothly cushions an abrupt fade-out at the end of a trimmed clip before the latency-compensated limiter (`alimiter=limit=0.76:attack=2:release=40:level=disabled:latency=1`), preventing `video_qa.py` end-of-clip silence flags while capping true peak safely around `-2.6 dB`.
- **Mandatory Gates:**
  - `10 fps FULL` & `CENTER (50%×50%)` `near_static < 1.0%` (`qa_tools.py`)
  - `video_qa.py` returns `failed: []` (0 clipping, silence `<= 1.0 s`, freeze `<= 2.0 s`, max shot `<= 12.0 s`)
  - `ffprobe` confirms H.264 `yuv420p`, all three `bt709` color tags, AAC `44.1 kHz` stereo, and `0 ms` A/V duration drift
  - Visual inspection of `preview_sheet.jpg` + `qa_sheet_2fps.jpg` + 10 fps micro-strips
  - Explicit numeric-only audio verification disclosure (AI agents cannot hear audio)
