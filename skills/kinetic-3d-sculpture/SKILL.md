---
name: kinetic-3d-sculpture
description: Create 60 fps 3D kinetic typography sculpture lyric videos (1920x1080 default 16:9 or custom even aspect ratio, H.264 BT.709, AAC 192k) rendered on GPU via OpenGL 3.3 (moderngl) with 6x subframe motion blur, true Signed Distance Field (SDF) faces + solid triangular 3D contour extrusion walls, persistent double-sided 3D phrase architecture, zero-pause overlapping C2 quintic camera choreography across 18 moves (90-degree roll, horizontal floor-tilt, 180-degree backside orbit, 3-row echo stack, and Z-dolly fly-through climax), anticipation-overlapped wave letter reveal, 3D parallax bokeh dust, and additive Cobalt-Blue optical lens flares. Use whenever the user asks for a 3D kinetic typography sculpture video, an Alight-Motion-style one-take 3D orbiting lyric video, a zero-pause OpenGL 3D text lyric engine, or to customize Gainmotion Skill #06.
metadata:
  skill_id: "06"
  author: FenomanSKY
  version: "1.0.0"
  repository: https://github.com/FenomanSKY/Gainmotion
  category: motion-text
---

<!-- [Modified by Gemini - 2026-12-04] Gainmotion Skill #06 — Portable Multi-Agent Contract (OpenGL 3.3 Zero-Pause 3D Kinetic Typography Sculpture Engine) -->
# Skill #06 — 3D Kinetic Typography Sculpture (`kinetic-3d-sculpture`)

This skill generates **one-take 3D kinetic typography sculpture lyric videos** (`1920×1080` default 16:9 or any even resolution such as `1080×1920` or `1080×1080`, constant `60.00 fps`, H.264 `yuv420p` BT.709, AAC `192k` `44.1 kHz` stereo) powered by a fast **OpenGL 3.3 (`moderngl`) GPU renderer** with **true SDF faces, extruded triangular 3D contour walls, 6× subframe shutter motion blur, and zero-pause overlapping C² camera physics** — 100% data-driven from a single JSON manifest with zero paid GUI video editors and zero hard cuts.

---

## Mandatory Reading Order (Read Before Generating)

Read files relative to this skill folder (`skills/kinetic-3d-sculpture/`):

1. **This file (`SKILL.md`)** — Phase 0 Song-First intake, 5-phase execution workflow, 18 camera choreography moves, JSON manifest schema, and hard QA gates.
2. **`references/MOTION_PHYSICS_CHEATSHEET.md`** — Self-contained zero-pause overlapping C² quintic trajectory math, `80–160 ms` anticipation wave reveal physics, reading-zone attenuation, and 30 fps optical flow QA targets.
3. **`DEPENDENCIES_AND_STACK.md`** — OpenGL 3.3 GPU requirements, Python libraries, cross-OS bold geometric font discovery, and FFmpeg pipeline details.
4. **`FRAME_BY_FRAME_ANALYSIS.md`** — Forensic 30 fps dissection of persistent 3D kinetic sculpture cinema: overhead volumetric dome, dual-tone non-cycling color system, 6 additive Cobalt-Blue optical flare sweeps, and 5 primary camera choreographies.
5. *(When installed as full Gainmotion repo or Claude Code plugin)* **`../../shared/reference-skills/kinetic-mograph-master/SKILL.md`** — Deep-dive Additive Keyframe Overlapping principles and anti-static verification standards.

---

## 1. Visual & Motion Architecture (Hard Standards)

- **Default Format:** `1920×1080` 16:9 horizontal (supports any even `[width, height]` including `1080×1920` 9:16 Reels/Shorts and `1080×1080` 1:1), constant `60.00 fps`, H.264 `yuv420p`, full **BT.709** color tags (`bt709/bt709/bt709`, `tv` range), AAC `192k` `44.1 kHz` stereo with latency-compensated peak limiting (`alimiter=limit=0.76:level=disabled:latency=1`), and `0.0 ms` A/V drift.
- **Persistent 3D Stacko Typography Sculpture (`layout: "stacko"` Default):**
  - Phrases are short **1–4 word 3D blocks** that remain permanently in 3D world space after appearing — never deleted or hard-cut away. In the default **`stacko`** architecture, every block locks orthogonally (`±90°`, `180°`, or flush vertical tiers) onto a compact central Stacko/Jenga tower instead of scattering randomly across space, with deterministic same-plane collision protection so camera orbits reveal tight `+` cross-beams, flat floor-tilt bases, stacked tiers, and mirrored tower backsides (`"layout": "open"` remains available via manifest or `--layout open`).
  - Every glyph is constructed from a **Signed Distance Field (SDF) front & back face** plus **solid triangular 3D extruded contour walls (`0.044 em`)** with directional wall shading, ensuring razor-sharp close-ups and solid volume from any angle.
  - A balanced screen-space **reading-zone matte** (`history_fade = 0.42` in `stacko` mode) gently dims retired planes behind the active reading face so the active lyric pops immediately while keeping the full 3D Stacko tower dense and clearly visible.
- **Zero-Pause Overlapping C² Camera Rig (`18` Moves):**
  - Adjacent phrase poses are joined by overlapping quintic C² ramps (`ease(x) = x³(10 + x(6x − 15))`), smooth C² camera-only dolly-arcs across parallel Stacko tiers, slow steadicam drift, and active-ink safe-frame B-spline framing — **the camera never parks at zero velocity** on a lyric (`pct_slow_flow < 1.5` ~`4–6.5%`, `10 fps near_static = 0.00%`, `30 fps FULL mean_jerk ~0.44–0.71`).
  - Supported `camera_move` presets:
    - Opening & rolls: `hero_open`, `roll_90_cw`, `roll_90_ccw`, `dramatic_roll`
    - Floor-tilts & pitches: `pitch_floor`, `pitch_up`, `pitch_down`
    - Orbits & whips: `yaw_orbit`, `yaw_swing`, `orbit_135`, `orbit_180`, `spiral_whip`, `whip_snap`
    - Tracking glides & dolly: `track_glide`, `glide_right`, `punch_dolly`
    - Climax pair: `pullback_setup` → `z_flythrough_climax` (camera punches straight through the penultimate phrase into the final accent monument!)
- **Anticipation-Overlapped Wave Letter Reveal:**
  - Letters begin emerging **`80–160 ms` before vocal onset** while the camera is still banking into the new plane, blooming smoothly from scale `0 → 1` (`k = u(2−u)`, `opacity = smoothstep(0, 0.72, u)`) without cartoonish overshoot bounce, stretched across the vocal span so no dead pause appears before the next move.
- **Volumetric Dark Dome, 3D Bokeh Dust & Additive Optical Flare:**
  - Overhead volumetric dome (`#50565B` → `#0C1318` corners by default; fully themeable per song), 238 depth-sorted parallax dust + large soft bokeh orbs, and physically styled **additive optical lens flare sweeps** (white-hot core + electric halo + concentric rings + horizontal anamorphic streak + 3 opposing chromatic lens ghosts) that optically tint text as they sweep across.
- **Mandatory Song-Adaptation Rule:**
  - Always adapt the **color palette** (`primary`, `accent`, `dome`, `dark`, `flare`, `ghost_warm`, `ghost_cool`, `dust`), **phrase slicing & echo stacks** (`stack_echo: 3` on vocal hooks/chants), **flare bursts** (`flare_burst: true` on downbeat emotional surges), and **climax fly-through pair** strictly to the chosen song's mood and lyrics.

---

## 2. Five-Phase Execution Workflow

Run all commands from the repository root or `skills/kinetic-3d-sculpture/engine/`.

### Phase 0 — Song-First Interactive Intake *(When Invoked Directly Without Full Details)*
If the user invokes `/kinetic-3d-sculpture` (or `$kinetic-3d-sculpture`) directly without already supplying their song and style preferences (and did not come through `/gainmotion`), run **two quick sequential steps** in the user's language (skip anything already provided):
1. **Song Source First:** Ask whether to **use their own song** *(local audio path, YouTube/TikTok link, or song title + optional timestamp segment)* or **let AI choose a fitting song** *(propose 2–3 high-impact chorus/bridge tracks and wait for approval)*. Extract audio cleanly at breath boundaries and study the actual lyrics, hooks, repeated chants, and climax peak first.
2. **Song-Adaptive Sculpture & Format Options Second:**
   - **3D Block Layout Style (`layout`):**
     - **`stacko` — Structured Interlocking 3D Stacko Tower** *(Recommended — strict `90°` orthogonal interlocking blocks stacked into a compact central tower with a dense visible monument behind the active line)*
     - **`open` — Free-Flow / Dynamic Scatter 3D** *(Expressive multi-angle `38°–80°` flight across open 3D space with strong active reading-zone isolation)*
   - **Color Mood & Optical Flare Palette:**
     - **Auto-match to song mood** *(Recommended — e.g., Classic Crimson/White + Cobalt Flare `#E41026/#4F6FFF` for intense pop/rock, Cyber Cyan/Amber for electronic, Warm Rose/Gold for romantic ballads, Emerald/Ice for nocturnal synth)*
     - **Classic Cinema Reference Palette** (`#FFFFFF` + `#E41026` crimson + `#4F6FFF` cobalt-blue flare on `#50565B → #0C1318` volumetric dome)
   - **Canvas Aspect Ratio:** `16:9` (`1920×1080`, 60 fps) *(Recommended cinema widescreen)*, `9:16` (`1080×1920`, Reels/Shorts/TikTok), or `1:1` (`1080×1080`).
   - **Optional Custom Bold Font:** Auto-discover bold geometric sans-serif *(Recommended — Poppins Bold / Montserrat Bold / Segoe UI Bold / Helvetica Neue / DejaVu Sans Bold)* or user-supplied `.ttf`/`.otf` path.

### Phase 1 — Install Dependencies & Verify OpenGL 3.3 Engine
```bash
pip install -r skills/kinetic-3d-sculpture/engine/requirements.txt
python -I -B skills/kinetic-3d-sculpture/engine/test_engine.py
```
Expected: `ALL KINETIC-3D-SCULPTURE ENGINE TESTS PASSED!` (verifies cross-OS font discovery, preview sheet generation, synthetic second-song portrait render with 6× shutter + BT.709/AAC/0ms drift + wave/zero-pause trajectory assertions, and bundled manifest integrity).

### Phase 2 — Extract 60 fps RMS & Word-Level Timestamps
```bash
python shared/tools/extract_audio_features.py \
  --audio ./my_song_clip.wav \
  --fps 60 \
  --out-rms ./my_song_rms_60fps.json \
  --out-words ./my_song_words.json
```
Always cross-check word timestamps against official lyrics and the RMS envelope so every phrase onset aligns cleanly with vocal phrasing and zero trailing silence remains.

### Phase 3 — Author the 3D Sculpture Song Manifest
Start from `skills/kinetic-3d-sculpture/engine/songs/template_song.json` (or study `songs/somebody_to_you.json`):
- Split lyrics into punchy **1–4 word phrases** sorted strictly by `start`.
- Ensure `0 <= start < end <= duration`, and whenever `words[]` is supplied, `len(words) == len(text.split())` with `start <= word.start < word.end <= end`.
- Alternate `"case": "caps"` (impact words, hooks, climax) and `"case": "lower"` (conversational/narrative flow; explicit pronoun casing such as `"I"` or `"Leave"` is preserved).
- Set `"role": "accent"` on emotional punch words & choruses, `"stack_echo": 3` on rhythmic chants/echoes (e.g., `"YEAH YEAH"`, `"NA NA"`), and `"flare_burst": true` on 4–6 key downbeat surges.
- End the song with `"camera_move": "pullback_setup"` on the penultimate phrase and `"camera_move": "z_flythrough_climax"` on the final phrase for an automatic 3D lens fly-through climax.
- Optional `"pos": [x, y, z]`, `"rot_deg": [rx, ry, rz]`, `"scale"`, and `"distance"` override procedural placement for any phrase.

### Phase 4 — Mandatory Preview Stills Inspection (Before Full 60 fps Render)
Never render a full 60 fps MP4 before inspecting preview stills:
```bash
python skills/kinetic-3d-sculpture/engine/render.py \
  --manifest ./my_song_manifest.json \
  --previews ./tmp_previews
```
Open `./tmp_previews/preview_sheet.jpg` to verify typography contrast, word completeness, echo stack legibility, floor-tilt clearance, and climax fly-through framing.

### Phase 5 — Full 60 fps GPU Render & Automated + Visual QA
```bash
# Full 60 fps BT.709 render with 6x shutter blur (~35-65 s on integrated GPU)
# Pass --layout stacko (structured 90-deg tower, default) or --layout open (free-flow scatter)
python skills/kinetic-3d-sculpture/engine/render.py \
  --manifest ./my_song_manifest.json \
  --layout stacko \
  --output ./my_song_3d_sculpture.mp4

# 30 fps Farneback flow audit, 2 fps contact sheet & 10 fps micro-strips
python skills/kinetic-3d-sculpture/engine/qa_tools.py \
  ./my_song_3d_sculpture.mp4 \
  --out-dir ./qa_out \
  --opening 0.0,3.2

# Audio headroom, silence, freeze & shot-length audit
python shared/tools/video_qa.py ./my_song_3d_sculpture.mp4
```

---

## 3. Hard Quality Gates (All Must Pass Before Delivery)

1. **Zero-Pause Continuous Camera Flow:** `pct_slow_flow_lt_1_5 <= 8.0%`, `10 fps FULL/CENTER near_static (<0.15) < 1.0%` (target `0.00%`), `30 fps FULL mean_jerk <= 1.0`, and `dark_lt10_frames_30fps == 0`.
2. **Container, Color & Sync Hygiene:** Exact constant `60/1` CFR, `yuv420p`, full `bt709/bt709/bt709` color metadata (`tv` range), AAC `192k` `44.1 kHz` stereo, and `av_drift_ms <= 5.0` (target `0.0 ms`).
3. **Visual Inspection Gate:** Visually inspect `qa_sheet_2fps.jpg`, `qa_strip_10fps_opening.jpg`, and `qa_strip_10fps_climax.jpg` — zero clipped words, zero unreadable collisions, smooth `0 → 1` wave bloom, and crisp 3D extrusion walls.
4. **Audio Verification Honesty:** `shared/tools/video_qa.py` must return `"failed": []` (`gagal: []`) with peak `<= -0.5 dB` and `longest_silence_s < 1.0`. Always state transparently that AI agents verify audio numerically rather than by listening.
