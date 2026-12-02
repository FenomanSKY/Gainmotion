<!-- [Modified by Gemini - 2026-12-02] Standard Packaging Guide for Adding New Skills to Gainmotion -->
# Contributing New Skills to Gainmotion (`CONTRIBUTING_SKILLS.md`)

To keep **Gainmotion** clean, global, Claude-Code-ready, and open-source ready as the numbered skill collection grows (`#01`, `#02`, `#03`, ...), every new skill must follow this packaging standard.

---

## 1. Directory & Naming Rules (`agentskills.io` + Claude Code Compatible)

1. **Folder Slug == Frontmatter `name`:** Place every flagship skill inside `skills/<skill-slug>/` where `<skill-slug>` uses lowercase letters, digits, and hyphens only (`^[a-z0-9]+(-[a-z0-9]+)*$`) and **exactly matches** the `name:` field in `SKILL.md` YAML frontmatter.
2. **Sequential Catalog Numbering (`#01`, `#02`, `#03`...):** Assign the next sequential two-digit ID inside:
   - `SKILL.md` YAML frontmatter (`metadata.skill_id: "02"`)
   - `skills/<skill-slug>/README.md` (`# Skill #02 — <Title>`)
   - Root [`README.md`](README.md) Numbered Skill Catalog table
   - Root [`CLAUDE.md`](CLAUDE.md) Skill Discovery table
3. **100% English Everywhere:** All documentation, code comments, JSON keys, CLI messages, test assertions, and QA reports must be written in clear English.

```text
skills/
├── motion-text/           # Skill #01
├── <next-skill-slug>/     # Skill #02
└── <another-skill-slug>/  # Skill #03
```

---

## 2. Required Files Inside Every Skill Folder

Every `skills/<skill-slug>/` directory **must** include:

1. **`README.md`** — Human overview containing:
   - Skill number (`#02`, ...) & name
   - **Contents** (techniques, grammar, visual layers)
   - **Output** (format, FPS, resolution, measured metrics, hero preview)
   - **Purpose** (creative/production problem solved)
   - **Reading Order**
   - **Quick Start** (reproducible commands on a fresh machine)
2. **`SKILL.md`** — Valid `agentskills.io` & Claude Code contract with YAML frontmatter (`name`, `description`, `metadata.skill_id`, `metadata.version`), mandatory reading order, step-by-step workflow, hard aesthetic/motion constraints, and QA gates.
3. **`DEPENDENCIES_AND_STACK.md`** — Transparent inventory of:
   - Exact rendering platform/editor (e.g., Python + OpenCV + FFmpeg, Remotion + WebGL2, Three.js, HyperFrames/GSAP)
   - Supporting reference skills from `shared/reference-skills/` or external references
   - Libraries, runtimes, and cross-platform font requirements
4. **`references/`** — Concise self-contained reference cheatsheet(s) so users installing only one skill via `npx skills add` still receive core rules without broken external links.
5. **`FRAME_BY_FRAME_ANALYSIS.md`** *(when derived from reference dissection)* — Measured HEX colors, camera kinematics, timings, and effect triggers.
6. **`engine/`** — Generic, data-driven engine + starter manifest template + `requirements.txt` / `package.json` + standalone unit test (`test_engine.py` / `npm test`).
   - **Zero leaks:** 0 personal local paths (`C:\Users\<name>\...`, `/Users/<name>/...`), 0 credentials, 0 API keys.
7. **`showcase/`** — Real visual proof rendered by the skill:
   - Rendered sample video (`.mp4`, ideally `< 30 MB` to keep Git clones fast)
   - `preview_hero.jpg` (4–6 labeled keyframes for GitHub README rendering)
   - Contact sheet & transition micro-strips (`qa_sheet_2fps.jpg`, `qa_strip_10fps_*.jpg`)
   - `QA_REPORT.md` documenting `ffprobe`, motion metrics, `video_qa.py`, and iterative fixes.

---

## 3. Pre-Commit Verification Checklist

- [ ] Added a numbered row to the **Numbered Skill Catalog** in root [`README.md`](README.md) and [`CLAUDE.md`](CLAUDE.md).
- [ ] Confirmed `skills/<slug>/SKILL.md` frontmatter `name:` exactly matches the folder `<slug>`.
- [ ] Confirmed **100% English** across all markdown, code, comments, and CLI output.
- [ ] Verified cross-agent compatibility (`python scripts/install.py --agent all --dry-run` discovers the new skill cleanly).
- [ ] Placed any reusable cross-skill playbook or script in `shared/` and documented it in [`shared/reference-skills/READING_GUIDE.md`](shared/reference-skills/READING_GUIDE.md) and [`THIRD_PARTY_NOTICES.md`](THIRD_PARTY_NOTICES.md).
- [ ] Verified license hygiene (no GPL/AGPL source code copied into this MIT repo).
- [ ] Ran clean leak scan: **0 secrets, 0 tokens, 0 personal paths, 0 temporary artifacts (`__pycache__`, `tmp/`, `.venv/`)**.
- [ ] Executed the engine's standalone unit test suite and verified 100% pass from inside the repository.
- [ ] Logged any copyrighted showcase media in [`THIRD_PARTY_NOTICES.md`](THIRD_PARTY_NOTICES.md) so it is replaced with royalty-free audio before making the repository public.
