<!-- [Modified by Gemini - 2026-12-08] Standard Packaging Guide for Adding New Skills & Categories to Gainmotion (3 Categories: motion-text, preset-edit, product-launch) -->
# Contributing New Skills to Gainmotion (`CONTRIBUTING_SKILLS.md`)

To keep **Gainmotion** clean, global, Claude-Code-ready, and distribution-ready as the numbered skill collection grows (`#01`, `#02`, `#03`, ...), every new skill must follow this packaging standard.

---

## 1. Categories, Directory & Naming Rules (`agentskills.io` + Claude Code Compatible)

1. **Assign One Top-Level Category (`metadata.category`):** Every flagship skill belongs to one of Gainmotion's three primary categories:
   - **`motion-text`** — Text- & lyric-driven kinetic video engines (code-poetry, OLED coding, literary spotlight cinema, interactive OS lyric worlds, 3D extruded kinetic typography sculptures).
   - **`preset-edit`** — Portrait, footage & social-UI video edit presets where swapping photos, short video clips, handle, and audio produces a finished 60 fps montage.
   - **`product-launch`** — Commercial SaaS, app, and startup launch film engines driven by a portable brand JSON manifest, custom UI copy, optional logo PNG, and voiceover/ambient audio.
2. **Flat Folder Slug == Frontmatter `name`:** Always place every flagship skill directly inside `skills/<skill-slug>/` (do **not** nest under category subdirectories, which would break Claude Code plugins and `npx skills add`). `<skill-slug>` must use lowercase letters, digits, and hyphens only (`^[a-z0-9]+(-[a-z0-9]+)*$`) and **exactly match** the `name:` field in `SKILL.md` YAML frontmatter.
3. **Sequential Catalog Numbering (`#01`, `#02`, `#03`, ...):** Assign the next sequential two-digit ID inside:
   - `SKILL.md` YAML frontmatter (`metadata.skill_id: "13"`, `metadata.category: "motion-text" | "preset-edit" | "product-launch"`)
   - `skills/<skill-slug>/README.md` (`# Skill #13 — <Title>`)
   - Root [`README.md`](README.md) under the matching category table (**Category 1 — Motion Text**, **Category 2 — Preset Edit**, or **Category 3 — Product Launch**)
   - Root [`CLAUDE.md`](CLAUDE.md) Skill Discovery table under the matching category
4. **100% English Everywhere:** All documentation, code comments, JSON keys, CLI messages, test assertions, and QA reports must be written in clear English.

```text
skills/
├── gainmotion/               # Skill #00 [router]
├── motion-text/              # Skill #01 [motion-text]
├── vscode-oled-lyric/        # Skill #02 [motion-text]
├── poetic-spotlight-lyric/   # Skill #03 [motion-text]
├── os-world-lyric/           # Skill #04 [motion-text]
├── social-ui-edit/           # Skill #05 [preset-edit]
├── kinetic-3d-sculpture/     # Skill #06 [motion-text]
├── cobalt-paper-pop/         # Skill #07 [preset-edit]
├── saas-product-launch/      # Skill #08 [product-launch]
├── editorial-loop-lyric/     # Skill #09 [motion-text]
├── desktop-atlas-lyric/      # Skill #10 [motion-text]
├── noir-halation-lyric/      # Skill #11 [motion-text]
├── scrapbook-voyage-edit/    # Skill #12 [preset-edit]
└── <next-skill-slug>/        # Skill #13 [motion-text | preset-edit | product-launch]
```

---

## 2. Required Files Inside Every Skill Folder

Every `skills/<skill-slug>/` directory **must** include:

1. **`README.md`** — Human overview containing:
   - Skill number (`#09`, ...), category (`Motion Text`, `Preset Edit`, or `Product Launch`), and name
   - **Contents** (techniques, templates, visual layers)
   - **Output** (format, FPS, resolution, measured metrics, hero preview)
   - **Purpose** (creative/production problem solved)
   - **Reading Order**
   - **Quick Start** (reproducible commands on a fresh machine)
2. **`SKILL.md`** — Valid `agentskills.io` & Claude Code contract starting with `---` on line 1, YAML frontmatter (`name`, `description`, `metadata.skill_id`, `metadata.category`, `metadata.version`), mandatory reading order, **Phase 0 Source-First Interactive Intake** (`Song-First` for `motion-text`/`preset-edit`, or `Product-First` for `product-launch`), step-by-step workflow, hard aesthetic/motion constraints, and QA gates.
3. **`DEPENDENCIES_AND_STACK.md`** — Transparent inventory of:
   - Exact rendering platform/engine (e.g., Python + OpenCV + FFmpeg, OpenGL 3.3 ModernGL, Remotion + WebGL2, Three.js)
   - Supporting reference skills from `shared/reference-skills/` or external references
   - Libraries, runtimes, and cross-platform font requirements
4. **`references/`** — Concise self-contained reference cheatsheet(s) so users installing only one skill via `npx skills add` still receive core rules without broken external links.
5. **`FRAME_BY_FRAME_ANALYSIS.md`** *(when derived from reference dissection)* — Measured HEX colors, camera kinematics, transition curves, and effect triggers.
6. **`engine/`** — Generic, data-driven engine + starter manifest template + `requirements.txt` / `package.json` + standalone self-contained unit test (`test_engine.py` / `npm test`) that runs with zero external media.
   - **Zero leaks:** 0 personal local paths (`C:\Users\<name>\...`, `/Users/<name>/...`), 0 credentials, 0 API keys.
7. **`showcase/`** — Real visual proof rendered by the skill:
   - Rendered sample video (`.mp4`, ideally `< 30 MB` to keep Git clones fast)
   - `preview_hero.jpg` (4–8 labeled keyframes for GitHub README rendering, visually inspected)
   - Contact sheet & transition micro-strips (`qa_sheet_2fps.jpg`, `qa_strip_10fps_*.jpg`)
   - `QA_REPORT.md` documenting `ffprobe`, motion metrics, `video_qa.py`, and explicit numeric audio verification honesty.

---

## 3. Pre-Commit Verification Checklist

- [ ] Added a numbered row under the correct category (**Motion Text**, **Preset Edit**, or **Product Launch**) in root [`README.md`](README.md) and [`CLAUDE.md`](CLAUDE.md).
- [ ] Confirmed `skills/<slug>/SKILL.md` starts with `---` on line 1, `name:` exactly matches `<slug>`, and `metadata.category` is `motion-text`, `preset-edit`, or `product-launch`.
- [ ] Confirmed **100% English** across all markdown, code, comments, and CLI output.
- [ ] Updated all multi-agent manifests (`.claude-plugin/`, `.codex-plugin/`, `.cursor-plugin/`, `.antigravity-plugin/`, `gemini-extension.json`, `AGENTS.md`, `GEMINI.md`, `skills/gainmotion/`).
- [ ] Verified cross-agent & category discovery (`python scripts/install.py --list` and `python scripts/install.py --agent all --dry-run`).
- [ ] Placed any reusable cross-skill playbook or script in `shared/` and documented it in [`shared/reference-skills/READING_GUIDE.md`](shared/reference-skills/READING_GUIDE.md) and [`THIRD_PARTY_NOTICES.md`](THIRD_PARTY_NOTICES.md).
- [ ] Verified license hygiene (no GPL/AGPL source code copied into this source-available non-resale repo).
- [ ] Ran clean leak scan: **0 secrets, 0 tokens, 0 personal paths, 0 temporary artifacts (`__pycache__`, `.runtime/`, `tmp/`, `.venv/`)**.
- [ ] Executed the engine's standalone unit test suite and verified 100% pass from inside the repository.
- [ ] Logged any showcase media & third-party attribution notes in [`THIRD_PARTY_NOTICES.md`](THIRD_PARTY_NOTICES.md).
