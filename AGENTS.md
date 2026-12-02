<!-- [Modified by Gemini - 2026-12-02] Universal Multi-Agent Instructions for Gainmotion -->
# AGENTS.md — Universal AI Agent Guide for Gainmotion

This repository follows the **Agent Skills open standard** (`agentskills.io`) and ships native plugin manifests for **Claude Code**, **OpenAI Codex**, **Cursor**, **Gemini CLI**, **Antigravity**, **OpenCode**, **Hermes**, and `npx skills`.

## Repository Rules

1. **Global English Only:** All documentation, code, comments, JSON keys, CLI output, and QA reports in this repository must be in English.
2. **Skill Naming Convention:** Every installable skill resides in `skills/<slug>/SKILL.md` where the folder name exactly matches the YAML frontmatter `name` field. Numbering (`#01`, `#02`, ...) is recorded in `metadata.skill_id`, the skill's `README.md`, and the root `README.md` catalog.
3. **Portability:** Zero absolute local paths, zero hardcoded OS-only font paths, and zero credentials or tokens anywhere in the repository.
4. **License Hygiene:** Repository code is MIT-licensed. Do not copy GPL/AGPL code into this repo. Track third-party attributions and media copyright notices in `THIRD_PARTY_NOTICES.md`.

## Reading Order

1. `HOW_TO_READ_SKILLS.md` — How the catalog, skill contracts, shared physics playbooks, and showcase proofs fit together.
2. `skills/<slug>/SKILL.md` — Execution contract for the active skill (currently `#01`: `skills/motion-text/SKILL.md`).
3. `skills/<slug>/DEPENDENCIES_AND_STACK.md` — Exact rendering stack, runtime requirements, and supporting skills.
4. `shared/reference-skills/READING_GUIDE.md` — Cross-skill camera physics (`kinetic-mograph-master`) and video QA utilities (`shared/tools/`).

## Quick Verification Commands

```bash
# Run Skill #01 unit tests
python skills/motion-text/engine/test_engine.py

# Install skills to your preferred agent(s)
python scripts/install.py --agent all --dry-run
```

For Claude Code specific guidance, see `CLAUDE.md`. For adding new numbered skills (`#02`, `#03`, ...), follow `CONTRIBUTING_SKILLS.md`.
