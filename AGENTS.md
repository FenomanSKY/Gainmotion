<!-- [Modified by Gemini - 2026-12-08] Universal Multi-Agent Instructions for Gainmotion (Motion Text #01–#04, #06, #09, #10, #11 | Preset Edit #05, #07, #12 | Product Launch #08) -->
# AGENTS.md — Universal AI Agent Guide for Gainmotion

This repository follows the **Agent Skills open standard** (`agentskills.io`) and ships native plugin manifests for **Claude Code**, **OpenAI Codex**, **Cursor**, **Gemini CLI**, **Antigravity**, **OpenCode**, **Hermes**, and `npx skills`.

## Repository Rules

1. **Global English Only:** All documentation, code, comments, JSON keys, CLI output, and QA reports in this repository must be in English.
2. **Interactive 3-Step Source-First Flow, Three Top-Level Categories & Flat Skill Layout:** Every installable skill resides in `skills/<slug>/SKILL.md` where the folder name exactly matches the YAML frontmatter `name` field. Every skill follows a **Source-First Creation Flow**: **(1) Pick Skill → (2) Choose Audio/Narrative Source (Song Source for Motion Text/Preset Edit, or Product Story + Voiceover/Audio for Product Launch) → (3) Adapt Visuals/Brand & Choose Assets**. Numbering (`#00`, `#01`, `#02`, ...) is recorded in `metadata.skill_id`, and category assignment is recorded in `metadata.category`:
   - **`router`** — Interactive studio launcher (`#00 gainmotion` — `/gainmotion` / `$gainmotion` 3-step picker).
   - **`motion-text`** — Text- & lyric-driven kinetic video engines (`#01 motion-text`, `#02 vscode-oled-lyric`, `#03 poetic-spotlight-lyric`, `#04 os-world-lyric`, `#06 kinetic-3d-sculpture`, `#09 editorial-loop-lyric`, `#10 desktop-atlas-lyric`, `#11 noir-halation-lyric`).
   - **`preset-edit`** — Portrait, footage, scrapbook voyage & social-UI video edit presets (`#05 social-ui-edit`, `#07 cobalt-paper-pop`, `#12 scrapbook-voyage-edit`).
   - **`product-launch`** — Minimalist SaaS, app & startup product launch commercial engines (`#08 saas-product-launch`).
3. **Portability:** Zero absolute local paths, zero hardcoded OS-only font paths, and zero credentials or tokens anywhere in the repository.
4. **License Hygiene:** Repository code is governed by the **Gainmotion Source-Available Non-Resale License v1.0** (`LICENSE` — free for creating videos; strictly no resale, paid bundling, or paid SaaS). Do not copy GPL/AGPL code into this repo. Track third-party attributions and media copyright notices in `THIRD_PARTY_NOTICES.md`.

## Reading Order

1. `HOW_TO_READ_SKILLS.md` — How all three categories, skill contracts, shared physics playbooks, and showcase proofs fit together.
2. `skills/<slug>/SKILL.md` — Execution contract for the active skill:
   - *Motion Text:* `#01` `skills/motion-text/SKILL.md`, `#02` `skills/vscode-oled-lyric/SKILL.md`, `#03` `skills/poetic-spotlight-lyric/SKILL.md`, `#04` `skills/os-world-lyric/SKILL.md`, `#06` `skills/kinetic-3d-sculpture/SKILL.md`, `#09` `skills/editorial-loop-lyric/SKILL.md`, `#10` `skills/desktop-atlas-lyric/SKILL.md`, `#11` `skills/noir-halation-lyric/SKILL.md`
   - *Preset Edit:* `#05` `skills/social-ui-edit/SKILL.md`, `#07` `skills/cobalt-paper-pop/SKILL.md`, `#12` `skills/scrapbook-voyage-edit/SKILL.md`
   - *Product Launch:* `#08` `skills/saas-product-launch/SKILL.md`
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
python -I -B skills/editorial-loop-lyric/engine/test_engine.py
python -I -B skills/desktop-atlas-lyric/engine/test_engine.py
python -I -B skills/noir-halation-lyric/engine/test_engine.py

# Category 2 — Preset Edit unit tests
python -I -B skills/social-ui-edit/engine/test_engine.py
python -I -B skills/cobalt-paper-pop/engine/test_engine.py
python -I -B skills/scrapbook-voyage-edit/engine/test_engine.py

# Category 3 — Product Launch unit tests
python -I -B skills/saas-product-launch/engine/test_engine.py

# List categories or preview cross-agent install
python scripts/install.py --list
python scripts/install.py --agent all --dry-run
```

For Claude Code specific guidance, see `CLAUDE.md`. For adding new numbered skills (`#13`, ...), follow `CONTRIBUTING_SKILLS.md`.
