<!-- [Modified by Gemini - 2026-12-02] Skill Reading Reference Guide for Humans and AI Agents -->
# How to Read Gainmotion Skills (`HOW_TO_READ_SKILLS.md`)

This guide explains **how to read, combine, and execute** every skill inside **Gainmotion** so both human creators and AI agents (**Claude Code**, **Codex**, **Cursor**, **Gemini**, **OpenCode**, **Hermes**) consistently produce studio-grade motion graphics rather than stiff, slide-like animations.

---

## 1. Anatomy of a Gainmotion Skill

Every numbered skill in `skills/<slug>/` separates **creative grammar**, **motion physics**, **code execution**, and **measurable visual proof** into predictable files:

| File | Primary Reader | What It Gives You |
| :--- | :--- | :--- |
| **`README.md`** | Human | High-level summary: Skill ID (`#01`), Contents, Output specs, Purpose, Showcase gallery, and Quick Start. |
| **`SKILL.md`** | AI Agent | The executable contract (`agentskills.io` standard): trigger description, step-by-step workflow, parameter rules, and hard QA gates. |
| **`references/MOTION_PHYSICS_CHEATSHEET.md`** | AI Agent (standalone) | Concise camera overlapping & anti-static rules bundled directly inside the skill folder so `npx skills add` installs work self-contained. |
| **`DEPENDENCIES_AND_STACK.md`** | Human & Agent | Exact rendering platform/editor, Python/CLI dependencies, font discovery rules, and supporting skills used to build the skill. |
| **`FRAME_BY_FRAME_ANALYSIS.md`** | Motion Designer & Agent | Measured ground truth from reference dissection: exact HEX palettes, typographic ratios, camera kinematics, and optical bloom specs. |
| **`engine/`** | Agent & Runtime | Generic, data-driven code engine + starter template JSON + `requirements.txt` + self-contained unit test (`test_engine.py`). |
| **`showcase/`** | Human & Reviewer | Real rendered output (`.mp4`), labeled `preview_hero.jpg`, 2 fps contact sheet, 10 fps micro-strips, and `QA_REPORT.md`. |

---

## 2. Recommended Reading Order

### For Humans (Understanding & Customizing a Skill in 5 Minutes)
1. Start with the **Numbered Skill Catalog** in root [`README.md`](README.md).
2. Open the skill's [`README.md`](skills/motion-text/README.md) and inspect [`showcase/preview_hero.jpg`](skills/motion-text/showcase/preview_hero.jpg) + [`showcase/about_you_sample.mp4`](skills/motion-text/showcase/about_you_sample.mp4).
3. Skim [`DEPENDENCIES_AND_STACK.md`](skills/motion-text/DEPENDENCIES_AND_STACK.md) to see what platform/runtime is required (for Skill `#01`: zero paid editors — Python + FFmpeg only).
4. Read [`FRAME_BY_FRAME_ANALYSIS.md`](skills/motion-text/FRAME_BY_FRAME_ANALYSIS.md) if you want to understand *why* the lighting, color palette, cursor trail, and camera arcs feel cinematic.
5. Copy [`engine/songs/template_song.json`](skills/motion-text/engine/songs/template_song.json) to build your own video.

### For AI Agents (Claude Code, Codex, Cursor, Gemini, Hermes)
1. **Load the Skill Contract First:** Read `skills/<slug>/SKILL.md` completely before touching any JSON or code.
2. **Load the Physics & Anti-Static Rules:** Read `skills/<slug>/references/MOTION_PHYSICS_CHEATSHEET.md` (and if working inside the full repo or Claude Code plugin, read `shared/reference-skills/kinetic-mograph-master/SKILL.md` + `references/keyframe-overlapping-physics.md`).
3. **Inspect Reference Ground Truth:** Read `FRAME_BY_FRAME_ANALYSIS.md` when tuning typography, colors, glow intensity, or camera angles.
4. **Verify Runtime Portability:** Run `python skills/motion-text/engine/test_engine.py` before generating a new song manifest.
5. **Follow the Preview → Full Render → QA Loop:** Always render preview stills first (`--preview`), inspect them visually, then render the full 60 fps MP4, then run `qa_tools.py` + `shared/tools/video_qa.py` and inspect the 2 fps contact sheet & 10 fps transition strips.

---

## 3. How Supporting Skills Shape the Final Visual Output

Each skill in Gainmotion combines specialized reference playbooks in `shared/reference-skills/`. Understanding which playbook governs which visual layer prevents accidental quality regressions:

```text
Reference Video / Creative Concept
   │
   ├─► [Reference Dissection]  rea-video / reverse-any-video (documented in READING_GUIDE.md)
   │        └─ Produces: FRAME_BY_FRAME_ANALYSIS.md (measured HEX palette, timing, effects map)
   │
   ├─► [Motion & Camera Physics]  shared/reference-skills/kinetic-mograph-master/
   │        └─ Enforces: Additive Keyframe Overlapping (65%–84% overlap, zero V=0 dead stops,
   │                     organic inertia arcs, CENTER near_static < 1.0%)
   │
   ├─► [Code Engine Execution]  skills/motion-text/engine/
   │        └─ Renders: 3D Pinhole camera + 3.5x supersampled FreeType + Float32 optical bloom
   │                    + 6 lyric-reactive effects → 1080×1920 60 fps BT.709 MP4
   │
   └─► [Automated & Visual QA]  engine/qa_tools.py + shared/tools/video_qa.py
            └─ Verifies: Contact sheet (2 fps), micro-strips (10 fps), CENTER near_static,
                         30 fps jerk, audio peak headroom, and zero unintended black flashes
```

See [`shared/reference-skills/READING_GUIDE.md`](shared/reference-skills/READING_GUIDE.md) for section-by-section reading pointers into each supporting skill.

---

## 4. Effective Prompt Patterns (Claude Code & Other Agents)

### Claude Code (Plugin Installed)
```text
/gainmotion:motion-text

Create a 25-second 1080x1920 60fps VSCode 3D kinetic lyric video using ./my_song.mp3
from 0:42 to 1:07. Use the obsidian_crimson theme, map the chorus peak to echo_tunnel
+ bokeh_orb, render preview stills first for inspection, and run full motion + audio QA.
```

```text
/gainmotion:vscode-oled-lyric

Create a 35-second 1080x1920 60fps authentic macro-OLED VS Code coding lyric video in Rust
using ./my_song.wav. Include red squiggly underlines on the tension line, a 3-item IntelliSense
dropdown at the chorus pivot, a stanza pull-back, and an Integrated Terminal outro.
```

```text
/gainmotion:poetic-spotlight-lyric

Create a 33-second 1080x1920 60fps one-take poetic spotlight lyric video (zero coding UI) using
./my_ballad.wav. Use Garamond serif/italic typography with a sweeping golden spotlight, layer
gilded_divide_embers -> iron_gate_lovers -> estate_christmas_courtyard + winter_snowfall across
the story arc, render preview stills first, and run full visual + numeric QA.
```

```text
/gainmotion:os-world-lyric

Create a 53-second 1080x1080 60fps interactive 10-scene 3D OS world lyric video with OpenGL 3.3
and 6x full-shutter motion blur using ./my_song.wav. Align all 10 surfaces (VS Code Dark+ ->
iMessage -> Pages + 3D petals -> Notes -> Vinyl + 40-bar EQ -> Calendar + match-cut -> Control
Center sliders -> Kintsugi Poster -> 11:11 Lock Screen) with the true emotional meaning of the
lyrics, inspect preview stills first, and run full visual + numeric QA.
```

### Claude Code / Codex / Cursor / Gemini (Working Inside a Cloned Repo)
```text
Read HOW_TO_READ_SKILLS.md and skills/motion-text/SKILL.md.
1. Extract 60 fps RMS and word timestamps from ./track.wav using shared/tools/extract_audio_features.py.
2. Convert the lyrics into poetic JavaScript/TypeScript code following Section 2 of SKILL.md.
3. Render preview stills first, check framing, then render the full 60 fps MP4 and run QA.
```

---

## 5. Common Mistakes That Ruin Motion Quality

- **Skipping `SKILL.md` and writing raw animation code from scratch:** Leads to linear or disconnected stops (`V = 0`) that feel like a slideshow.
- **Skipping preview stills (`--preview`):** Rendering 1,700+ frames at 60 fps before checking popup margins or reflection spacing wastes minutes per fix.
- **Checking only full-frame `near_static`:** Subtle background grain or ambient gradients can hide a frozen focal subject. Always inspect **`CENTER (50%×50%) near_static`** at the same sampling FPS (`10 fps` and `30 fps`).
- **Comparing metrics across mismatched sampling FPS:** Never compare a 10 fps metric against a 30 fps metric.
- **Claiming audio sounds good without listening:** AI agents cannot hear audio — always report exact numeric metrics (`peak_db`, `mean_db`, `longest_silence_s`) and clearly note that human listening verification is recommended.
