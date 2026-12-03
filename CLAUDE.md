<!-- [Modified by Gemini - 2026-12-03] Root Claude Code Instructions for Gainmotion (Skill #01, #02, #03 & #04) -->
# CLAUDE.md — Gainmotion Repository Guide

This file is automatically loaded by **Claude Code** when working inside the `Gainmotion` repository.

## Repository Purpose

**Gainmotion** is a numbered collection of **code-driven motion-graphics skills**, **portable rendering engines**, **camera physics playbooks**, and **verified visual showcases** designed for Claude Code and other AI coding agents.

- **Language Policy:** Everything in this repository — code, comments, documentation, manifests, and QA reports — must be written in **English**.
- **License Policy:** This repository is MIT-licensed. Never copy GPL/AGPL source code into it. Keep all engine code portable with zero personal paths, credentials, or API keys.

## Skill Discovery & Numbered Catalog

All first-class skills live under `skills/<skill-slug>/` following the [Agent Skills open standard](https://agentskills.io) (`directory name == SKILL.md frontmatter name`):

| # | Skill Slug | Slash Command (Plugin) | Path | Summary |
| :-: | :--- | :--- | :--- | :--- |
| **`01`** | `motion-text` | `/gainmotion:motion-text` | `skills/motion-text/SKILL.md` | 60 fps 3D VSCode-style kinetic lyric video engine (Python + OpenCV + NumPy Float32 + Pillow + FFmpeg) |
| **`02`** | `vscode-oled-lyric` | `/gainmotion:vscode-oled-lyric` | `skills/vscode-oled-lyric/SKILL.md` | 60/120 fps authentic 3D macro-OLED VS Code lyric engine with RGB sub-pixels, mirror reflection, IntelliSense & Integrated Terminal outro |
| **`03`** | `poetic-spotlight-lyric` | `/gainmotion:poetic-spotlight-lyric` | `skills/poetic-spotlight-lyric/SKILL.md` | 60 fps one-take literary serif poetic spotlight lyric engine (zero coding UI, moving golden spotlight, filigree + ember, 8 A24 dark-luxury atmospheric worlds) |
| **`04`** | `os-world-lyric` | `/gainmotion:os-world-lyric` | `skills/os-world-lyric/SKILL.md` | 60 fps GPU-accelerated OpenGL 3.3 multi-app 3D OS world lyric engine (10 interactive macOS/iOS surfaces, 6× full-shutter motion blur, screen-space icon match-cut, dual live sliders, kintsugi poster & 11:11 Lock Screen) |

Supporting cross-skill playbooks and utilities live in `shared/`:
- `shared/reference-skills/READING_GUIDE.md` — Reading map for shared reference skills.
- `shared/reference-skills/kinetic-mograph-master/` — Additive Keyframe Overlapping camera physics & anti-static QA playbook.
- `shared/tools/extract_audio_features.py` — 60 fps RMS envelope + optional Faster-Whisper word timestamp extractor.
- `shared/tools/video_qa.py` — Automated video/audio continuity & loudness auditor.

## Mandatory Reading Order for Claude Code

Before generating a video or modifying a skill:
1. Read `HOW_TO_READ_SKILLS.md` (repo-wide reading flow & cross-agent guide).
2. Read the target skill's `SKILL.md` (e.g., `skills/motion-text/SKILL.md`).
3. Read its `references/MOTION_PHYSICS_CHEATSHEET.md` (or `shared/reference-skills/kinetic-mograph-master/SKILL.md` for full physics theory).
4. Inspect `DEPENDENCIES_AND_STACK.md` and `FRAME_BY_FRAME_ANALYSIS.md` before changing visual styling or camera parameters.

## Essential Commands

```bash
# Install Python dependencies for Skill #01, #02, #03, or #04
pip install -r skills/motion-text/engine/requirements.txt
pip install -r skills/vscode-oled-lyric/engine/requirements.txt
pip install -r skills/poetic-spotlight-lyric/engine/requirements.txt
pip install -r skills/os-world-lyric/engine/requirements.txt

# Run the self-contained unit & genericity test suites
python skills/motion-text/engine/test_engine.py
python skills/vscode-oled-lyric/engine/test_engine.py
python skills/poetic-spotlight-lyric/engine/test_engine.py
python skills/os-world-lyric/engine/test_engine.py

# Render quick preview stills for Skill #01 (motion-text)
python skills/motion-text/engine/render.py \
  --song skills/motion-text/engine/songs/about_you.json \
  --preview 4.9 12.6 22.8 \
  --out ./tmp_previews

# Render quick preview stills for Skill #02 (vscode-oled-lyric)
python skills/vscode-oled-lyric/engine/renderer.py \
  --config skills/vscode-oled-lyric/engine/songs/shape_of_my_heart.json \
  --preview-times 2.4,14.8,17.95,20.88,40.5 \
  --preview-dir ./tmp_previews_oled

# Render quick preview stills for Skill #03 (poetic-spotlight-lyric)
python skills/poetic-spotlight-lyric/engine/render.py \
  --song skills/poetic-spotlight-lyric/engine/songs/merry_christmas_poetic.json \
  --preview 2.4 8.4 11.8 17.2 25.6 32.1 \
  --preview-dir ./tmp_previews_poetic

# Render 10-scene preview stills for Skill #04 (os-world-lyric, OpenGL 3.3 GPU)
python skills/os-world-lyric/engine/render.py \
  skills/os-world-lyric/engine/songs/perfection.json \
  --previews ./tmp_previews_os

# Render a full 60 fps BT.709 MP4 (Skill #01, #02, #03, or #04)
python skills/motion-text/engine/render.py \
  --song skills/motion-text/engine/songs/about_you.json \
  --out ./output.mp4
python skills/vscode-oled-lyric/engine/renderer.py \
  --config skills/vscode-oled-lyric/engine/songs/shape_of_my_heart.json \
  --output ./output_oled.mp4 --fps 60 --workers 4
python skills/poetic-spotlight-lyric/engine/render.py \
  --song skills/poetic-spotlight-lyric/engine/songs/merry_christmas_poetic.json \
  --out ./output_poetic.mp4 --workers 6
python skills/os-world-lyric/engine/render.py \
  skills/os-world-lyric/engine/songs/perfection.json \
  --output ./output_os_world.mp4 --width 1080 --height 1080 --fps 60 --full-shutter

# Run visual + motion smoothness QA
python skills/motion-text/engine/qa_tools.py ./output.mp4 --outdir ./qa_out
python shared/tools/video_qa.py ./output.mp4

# Install Gainmotion skills locally into Claude Code or other agents
python scripts/install.py --agent claude --dry-run
```

## Hard Quality Gates Before Finishing Any Task

1. **Zero Static Center Frames:** Verify `CENTER near_static < 1.0%` at 10 fps (`qa_tools.py` or `qa_and_audio_tools.py metrics --fps 10 --center 0.5`).
2. **Always Visually Inspect Contact Sheets:** Never declare a render finished without inspecting preview frames and the 2 fps contact sheet.
3. **Never Claim Audio Was Heard:** AI agents verify audio numerically (peak dB, silence %, duration match) and must state that clearly.
4. **Adding a New Skill (`#02`, `#03`, ...):** Strictly follow `CONTRIBUTING_SKILLS.md` and keep all manifests (`.claude-plugin/`, `.codex-plugin/`, `.cursor-plugin/`, `README.md`, `CLAUDE.md`, `AGENTS.md`) updated.
