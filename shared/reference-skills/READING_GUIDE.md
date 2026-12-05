<!-- [Modified by Gemini - 2026-12-05] Reading Map for Shared Supporting Skills & Tools (Skills #01–#11 across Motion Text, Preset Edit & Product Launch) -->
# Supporting Skills & Tools Reading Guide (`READING_GUIDE.md`)

Gainmotion skills share a common foundation of motion-physics playbooks, reference-dissection methodologies, and automated QA scripts under `shared/`. This map explains **what to read, when to read it, and how each piece affects final render quality**.

---

## 1. Bundled Shared Reference Skills

### A. `kinetic-mograph-master` (`shared/reference-skills/kinetic-mograph-master/`)
**Purpose:** Prevents stiff, slideshow-like motion graphics by encoding Alight Motion-style **Additive Keyframe Overlapping** physics, organic inertia arcs, reusable component design, and anti-cheat visual QA.

**Reading Order inside `kinetic-mograph-master/`:**
1. **[`SKILL.md`](kinetic-mograph-master/SKILL.md)** — Core principles, 4-phase pipeline (Dissect → Relay Camera Design → Code Architecture → Honest QA), cubic-bezier curve presets, and when overlap is required vs. forbidden.
2. **[`references/keyframe-overlapping-physics.md`](kinetic-mograph-master/references/keyframe-overlapping-physics.md)** — Deep dive into velocity vector addition ($V_{\text{total}} = \sum V_i$), Ping-Pong Null rigs, and why overlapping moves by **65%–84%** eliminates dead stops (`V = 0`).
3. **[`references/claude-thought-playbook.md`](kinetic-mograph-master/references/claude-thought-playbook.md)** — Translating visual observations into codifiable motion rules (frame counts, bezier curves, bridges, anti-PowerPoint rules).
4. **[`references/remotion-pitfalls-and-pipeline.md`](kinetic-mograph-master/references/remotion-pitfalls-and-pipeline.md)** — Transition anti-black-flash fixes, audio muxing patterns, and why QA must measure `CENTER (50%×50%)` at matching sampling FPS.
5. **Reusable Scripts:**
   - [`scripts/mograph_kit.tsx`](kinetic-mograph-master/scripts/mograph_kit.tsx) — TypeScript/Remotion reference kit (`EZ`, `add`, `evalCamChain`, `Row`, `Tile`, `Trans`, `LiveWaveform`).
   - [`scripts/qa_and_audio_tools.py`](kinetic-mograph-master/scripts/qa_and_audio_tools.py) — Python CLI for 30 fps RMS extraction, 2/6 fps contact sheets, and `FULL` + `CENTER` smoothness metrics.

---

## 2. External Reference-Dissection Methodologies (Referenced Only — Apache-2.0)

During the original R&D phases of **Category 1 (`Motion Text`)** skills (`#01 motion-text`, `#02 vscode-oled-lyric`, `#03 poetic-spotlight-lyric`, `#04 os-world-lyric`, `#06 kinetic-3d-sculpture`, `#09 editorial-loop-lyric`, `#10 desktop-atlas-lyric`, `#11 noir-halation-lyric`), **Category 2 (`Preset Edit`)** skills (`#05 social-ui-edit`, `#07 cobalt-paper-pop`), and **Category 3 (`Product Launch`)** skills (`#08 saas-product-launch`), two external reverse-engineering workflows guided the frame-by-frame reference breakdowns (`skills/*/FRAME_BY_FRAME_ANALYSIS.md`). They are **referenced by methodology only** (zero source code vendored):

| Methodology | License | Contribution to Gainmotion |
| :--- | :---: | :--- |
| **`rea-video`** | Apache-2.0 | Shot classification (`code/template render` vs. live action/3D/AI), overlay layering audit, and audio-event alignment. |
| **`reverse-any-video`** | Apache-2.0 | Multi-rate frame extraction (`2 fps` global sheet + `10–30 fps` transition micro-strips) and frame-by-frame visual parity verification against the reference. |

---

## 3. Bundled Shared CLI Tools (`shared/tools/`)

| Script | Purpose | Example Usage |
| :--- | :--- | :--- |
| **[`extract_audio_features.py`](../tools/extract_audio_features.py)** | Extracts normalized `60 fps` (or custom FPS) audio RMS envelopes to JSON and optionally runs local `faster-whisper` via direct FFmpeg 16 kHz PCM → NumPy (avoids PyAV codec issues). | `python shared/tools/extract_audio_features.py --audio clip.wav --out-rms rms_60fps.json --out-words words.json` |
| **[`video_qa.py`](../tools/video_qa.py)** | Audits any rendered MP4 for duration, peak dB headroom, mean loudness, longest silence, silence %, longest frozen segment, and shot count/length. | `python shared/tools/video_qa.py skills/saas-product-launch/showcase/obsidian_launch_sample.mp4` |
