<!-- [Modified by Gemini - 2026-12-04] Universal Multi-Agent Instructions for Gainmotion (Motion Text #01–#04, #06 & Preset Edit #05, #07) -->
# AGENTS.md — Universal AI Agent Guide for Gainmotion

This repository follows the **Agent Skills open standard** (`agentskills.io`) and ships native plugin manifests for **Claude Code**, **OpenAI Codex**, **Cursor**, **Gemini CLI**, **Antigravity**, **OpenCode**, **Hermes**, and `npx skills`.

## Repository Rules

1. **Global English Only:** All documentation, code, comments, JSON keys, CLI output, and QA reports in this repository must be in English.
2. **Interactive 3-Step Song-First Flow, Two Top-Level Categories & Flat Skill Layout:** Every installable skill resides in `skills/<slug>/SKILL.md` where the folder name exactly matches the YAML frontmatter `name` field. Every skill follows the **Song-First Creation Flow**: **(1) Pick Skill → (2) Choose Song Source (User's Own Song vs AI-Selected Song) → (3) Adapt Visuals to the Requested Song's Lyrics/Mood & Choose Assets**. Numbering (`#00`, `#01`, `#02`, ...) is recorded in `metadata.skill_id`, and category assignment is recorded in `metadata.category`:
   - **`router`** — Interactive studio launcher (`#00 gainmotion` — `/gainmotion` / `$gainmotion` 3-step song-first picker).
   - **`motion-text`** — Text- & lyric-driven kinetic video engines (`#01 motion-text`, `#02 vscode-oled-lyric`, `#03 poetic-spotlight-lyric`, `#04 os-world-lyric`, `#06 kinetic-3d-sculpture`).
   - **`preset-edit`** — Portrait, footage & social-UI video edit presets (`#05 social-ui-edit`, `#07 cobalt-paper-pop`).
3. **Portability:** Zero absolute local paths, zero hardcoded OS-only font paths, and zero credentials or tokens anywhere in the repository.
4. **License Hygiene:** Repository code is governed by the **Gainmotion Source-Available Non-Resale License v1.0** (`LICENSE` — free for creating videos; strictly no resale, paid bundling, or paid SaaS). Do not copy GPL/AGPL code into this repo. Track third-party attributions and media copyright notices in `THIRD_PARTY_NOTICES.md`.

## Reading Order

1. `HOW_TO_READ_SKILLS.md` — How both categories, skill contracts, shared physics playbooks, and showcase proofs fit together.
2. `skills/<slug>/SKILL.md` — Execution contract for the active skill:
   - *Motion Text:* `#01` `skills/motion-text/SKILL.md`, `#02` `skills/vscode-oled-lyric/SKILL.md`, `#03` `skills/poetic-spotlight-lyric/SKILL.md`, `#04` `skills/os-world-lyric/SKILL.md`, `#06` `skills/kinetic-3d-sculpture/SKILL.md`
   - *Preset Edit:* `#05` `skills/social-ui-edit/SKILL.md`, `#07` `skills/cobalt-paper-pop/SKILL.md`
3. `skills/<slug>/DEPENDENCIES_AND_STACK.md` — Exact rendering stack, runtime requirements, and supporting skills.
4. `shared/reference-skills/READING_GUIDE.md` — Cross-skill camera physics (`kinetic-mograph-master`) and video QA utilities (`shared/tools/`).

## Quick Verification Commands

```bash
# Category 1 — Motion Text unit tests
python skills/motion-text/engine/test_engine.py
python skills/vscode-oled-lyric/engine/test_engine.py
python skills/poetic-spotlight-lyric/engine/test_engine.py
python skills/os-world-lyric/engine/test_engine.py
python -I -B skills/kinetic-3d-sculpture/engine/test_engine.py

# Category 2 — Preset Edit unit tests
python -I -B skills/social-ui-edit/engine/test_engine.py
python -I -B skills/cobalt-paper-pop/engine/test_engine.py

# List categories or preview cross-agent install
python scripts/install.py --list
python scripts/install.py --agent all --dry-run
```

For Claude Code specific guidance, see `CLAUDE.md`. For adding new numbered skills (`#08`, ...), follow `CONTRIBUTING_SKILLS.md`.
