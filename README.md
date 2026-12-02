<!-- [Modified by Gemini - 2026-12-03] Gainmotion Global Root README & Numbered Skill Catalog (Skill #01, #02 & #03) -->
# Gainmotion

> **A numbered collection of portable, code-driven motion-graphics skills, rendering engines, camera-physics playbooks, and verified visual showcases for Claude Code and multi-agent AI workflows.**

![Gainmotion Skill #01 — Motion Text Preview](skills/motion-text/showcase/preview_hero.jpg)

![Gainmotion Skill #02 — VS Code OLED Lyric Preview](skills/vscode-oled-lyric/showcase/preview_hero.jpg)

![Gainmotion Skill #03 — Poetic Spotlight Lyric Preview](skills/poetic-spotlight-lyric/showcase/preview_hero.jpg)

**Gainmotion** packages real production motion-design workflows so any AI agent (**Claude Code**, **OpenAI Codex**, **Cursor**, **Gemini CLI**, **Antigravity**, **OpenCode**, **Hermes**, or any [Agent Skills](https://agentskills.io)-compatible harness) can reproduce commercial-grade, 60 fps motion graphics straight from code — without paid GUI video editors or manual keyframe scrubbing.

---

## Numbered Skill Catalog

Every flagship skill in Gainmotion is assigned a sequential catalog ID (`#01`, `#02`, `#03`, ...) while its folder slug strictly matches the `name` field in `SKILL.md` (`skills/<slug>/SKILL.md`) for full compatibility with **Claude Code plugins** and **`npx skills add`**.

| # | Skill | Contents | Output | Purpose | Engine / Platform |
| :-: | :--- | :--- | :--- | :--- | :--- |
| **`01`** | [**`motion-text`**](skills/motion-text/README.md) | Code-poetry lyric grammar, 3D pinhole camera physics (spring tracking + diagonal carriage-return swoop arc), crimson block cursor + ghost trail, 6 lyric-reactive visual effects (IntelliSense popup, glass reflection, 3D echo tunnel + RMS bokeh orb, dramatic snap blackout, grand pull-back outro), and automated motion QA. | Vertical **`1080×1920` · `60 fps` · BT.709** MP4 ([showcase video](skills/motion-text/showcase/about_you_sample.mp4), 29.0s), [hero preview](skills/motion-text/showcase/preview_hero.jpg), 2 fps contact sheet, 10 fps micro-strips, and [QA report](skills/motion-text/showcase/QA_REPORT.md) (`CENTER near_static: 0.00%`, `30fps jerk: 0.704`). | Generate cinematic 3D VSCode-style kinetic lyric videos for Reels, TikTok, and Shorts from any song manifest (JSON) — fully automated and reproducible. | **100% code-driven (zero paid GUI):** Python 3 + 3D Pinhole Projection + OpenCV + NumPy Float32 Optical Bloom + Pillow/FreeType + FFmpeg. |
| **`02`** | [**`vscode-oled-lyric`**](skills/vscode-oled-lyric/README.md) | Authentic HiDPI VS Code chrome (title bar, language tabs, breadcrumbs, gutter, Git diff bar, indent guides), surface-bound vertical RGB OLED sub-pixel grid, real-time vertical mirror floor reflection, color-reactive vertical caret + white-hot glyph flash, analytical tilted-plane shallow DOF, 6 micro-IDE lyric-reactive events (auto-close, red squiggles, 3-item IntelliSense, symbol highlight, inlay hints, Integrated Terminal outro), and Additive Keyframe Overlapping 3D camera rig. | Vertical **`1080×1920` · `60 / 120 fps` · BT.709** MP4 ([showcase video](skills/vscode-oled-lyric/showcase/shape_of_my_heart_sample.mp4), 40.95s), [hero preview](skills/vscode-oled-lyric/showcase/preview_hero.jpg), 2 fps contact sheet, 10 fps micro-strips, and [QA report](skills/vscode-oled-lyric/showcase/QA_REPORT.md) (`video_qa: failed []`, `CENTER near_static: 0.00%`, `0 ms` drift). | Recreate viral macro-filmed VS Code OLED coding lyric videos in Rust, TypeScript, Python, or Go from a portable JSON manifest with zero paid editors or C++/GPU driver builds. | **100% code-driven (zero paid GUI):** Python 3 + Pillow/FreeType + OpenCV C++ AVX2 3D Homography & Analytical DOF + NumPy + FFmpeg. |
| **`03`** | [**`poetic-spotlight-lyric`**](skills/poetic-spotlight-lyric/README.md) | Zero coding UI — supersampled literary serif typography (Garamond Regular + Italic with italic overhang kerning), 4 emotional ink roles, seamless Hermite-feathered moving golden spotlight sweeping left-to-right per word, tapered filigree hairline + ember tip, frosted glass reflection, 5-layer 3D receding poetic echo, continuous one-take 3D steadicam rig, and 8 procedural A24 dark-luxury atmospheric worlds (chandelier embers, gothic halls, iron-gate lovers, streetlamp snow, 12-tier pine + 62 bokeh lights + manor window, winter aurora, longing ripples, 3-layer snowfall). | Vertical **`1080×1920` · `60 fps` · BT.709** MP4 ([showcase video](skills/poetic-spotlight-lyric/showcase/merry_christmas_poetic_sample.mp4), 33.50s), [hero preview](skills/poetic-spotlight-lyric/showcase/preview_hero.jpg), 2 fps contact sheet, 10 fps micro-strips, and [QA report](skills/poetic-spotlight-lyric/showcase/QA_REPORT.md) (`CENTER near_static: 0.00%`, `30fps jerk: 0.738`, `0 ms` drift, peak `-2.4 dB`). | Generate romantic, film-grade one-take poetic lyric reels without IDE/coding chrome — ideal for ballads, forbidden-love storytelling, and winter cinema edits driven entirely by JSON. | **100% code-driven (zero paid GUI):** Python 3 + 3D Pinhole Homography (`OpenCV`) + `NumPy` Float32 Optical Bloom & Procedural Bokeh + `Pillow`/FreeType + `FFmpeg`. |
| `04` | *Reserved* | *Future skill — follow [`CONTRIBUTING_SKILLS.md`](CONTRIBUTING_SKILLS.md).* | — | — | — |

---

## Install & Use with Claude Code and Other AI Agents

Gainmotion ships native manifests for **Claude Code**, **Codex**, **Cursor**, **Gemini CLI**, **Antigravity**, **OpenCode**, and **Hermes**.

### Option 1 — Claude Code Plugin Marketplace *(Recommended for Claude Code)*

Inside Claude Code, add this repository as a plugin marketplace and install the Gainmotion plugin (this installs all numbered skills, engines, shared physics playbooks, and QA utilities together):

```text
/plugin marketplace add FenomanSKY/Gainmotion
/plugin install gainmotion@gainmotion
```

Once installed, invoke Skill `#01` with `/gainmotion:motion-text`, Skill `#02` with `/gainmotion:vscode-oled-lyric`, or Skill `#03` with `/gainmotion:poetic-spotlight-lyric`, or simply ask Claude to create a kinetic or poetic one-take lyric video.

### Option 2 — Universal Agent Skills CLI (`npx skills`)

Works across Claude Code, Cursor, Codex, Windsurf, OpenCode, Gemini CLI, Cline, and other `agentskills.io`-compliant agents:

```bash
npx skills add FenomanSKY/Gainmotion --skill motion-text
npx skills add FenomanSKY/Gainmotion --skill vscode-oled-lyric
npx skills add FenomanSKY/Gainmotion --skill poetic-spotlight-lyric
```

### Option 3 — Clone + Built-In Cross-Platform Installer (`scripts/install.py`)

Works on Windows, macOS, and Linux with Python 3 standard library only (supports directory symlinks/junctions or full file copies):

```bash
git clone https://github.com/FenomanSKY/Gainmotion.git
cd Gainmotion

# Install into Claude Code (~/.claude/skills/)
python scripts/install.py --agent claude

# Or install into a specific project's .claude/skills/
python scripts/install.py --agent claude --project /path/to/your-project

# Or install across Claude, Codex/OpenCode, Cursor, Gemini, and Hermes at once
python scripts/install.py --agent all --include-shared
```

---

## Skill Reading Reference (Start Here)

To get the best output quality from Gainmotion skills — whether you are a human creator or an AI agent — read the documentation in this order:

1. **[`HOW_TO_READ_SKILLS.md`](HOW_TO_READ_SKILLS.md)** — Complete reading guide explaining how numbered skills, reference playbooks, rendering engines, and QA proofs connect (includes prompt examples for Claude Code & other agents).
2. **Target Skill Overview:** [`skills/motion-text/README.md`](skills/motion-text/README.md) (`#01`), [`skills/vscode-oled-lyric/README.md`](skills/vscode-oled-lyric/README.md) (`#02`), or [`skills/poetic-spotlight-lyric/README.md`](skills/poetic-spotlight-lyric/README.md) (`#03`) — Human-friendly overview, showcase gallery, and quick-start commands.
3. **Executable AI Agent Contract:** [`skills/motion-text/SKILL.md`](skills/motion-text/SKILL.md) (`#01`), [`skills/vscode-oled-lyric/SKILL.md`](skills/vscode-oled-lyric/SKILL.md) (`#02`), or [`skills/poetic-spotlight-lyric/SKILL.md`](skills/poetic-spotlight-lyric/SKILL.md) (`#03`) — 5-phase workflow, grammar, effects, and hard QA gates.
4. **Platform & Stack Inventory:** `skills/<slug>/DEPENDENCIES_AND_STACK.md` — Full inventory of rendering engines, libraries, cross-platform fonts, and supporting skills.
5. **Reference Dissection:** `skills/<slug>/FRAME_BY_FRAME_ANALYSIS.md` — Measured HEX palettes, camera kinematics, and optical specs.
6. **[`shared/reference-skills/READING_GUIDE.md`](shared/reference-skills/READING_GUIDE.md)** — Deep-dive reading map for shared cross-skill playbooks (`kinetic-mograph-master`) and audit utilities (`video_qa.py`, `extract_audio_features.py`).

---

## Repository Structure

```text
Gainmotion/
├── README.md                                  # Numbered skill catalog & quick install
├── CLAUDE.md                                  # Claude Code root instructions (auto-loaded)
├── AGENTS.md                                  # Universal AI agent root instructions
├── GEMINI.md                                  # Gemini CLI extension context entry
├── gemini-extension.json                      # Gemini CLI extension manifest
├── HOW_TO_READ_SKILLS.md                      # Master reading guide for humans & AI agents
├── CONTRIBUTING_SKILLS.md                     # Standard packaging guide for Skill #02, #03, ...
├── THIRD_PARTY_NOTICES.md                     # Third-party licenses & open-source release checklist
├── LICENSE                                    # MIT License
├── .claude-plugin/
│   ├── marketplace.json                       # Claude Code marketplace catalog
│   └── plugin.json                            # Claude Code plugin manifest
├── .codex-plugin/plugin.json                  # OpenAI Codex plugin manifest
├── .cursor-plugin/plugin.json                 # Cursor plugin manifest
├── .antigravity-plugin/plugin.json            # Antigravity plugin manifest
├── .agents/plugins/marketplace.json           # Universal .agents marketplace manifest
├── scripts/
│   └── install.py                             # Cross-platform multi-agent skill installer
├── shared/
│   ├── reference-skills/
│   │   ├── READING_GUIDE.md                   # Reading map for supporting skills
│   │   └── kinetic-mograph-master/            # Additive Keyframe Overlapping & QA playbook
│   └── tools/
│       ├── extract_audio_features.py          # 60 fps RMS + optional Whisper word timestamps
│       └── video_qa.py                        # Automated loudness, silence & stillness auditor
└── skills/
    ├── motion-text/                           # Skill #01 — VSCode 3D Kinetic Lyric Video
    │   ├── README.md                          # Human overview, metrics & quick start
    │   ├── SKILL.md                           # Agent Skills standard contract (name: motion-text)
    │   ├── DEPENDENCIES_AND_STACK.md          # Full stack & supporting skills inventory
    │   ├── FRAME_BY_FRAME_ANALYSIS.md         # Motion-editor reference dissection
    │   ├── references/
    │   │   └── MOTION_PHYSICS_CHEATSHEET.md   # Self-contained camera physics & QA summary
    │   ├── engine/                            # Portable Python 3D rendering engine + unit tests
    │   └── showcase/                          # Rendered 60 fps MP4, hero preview & QA strips
    ├── vscode-oled-lyric/                     # Skill #02 — Authentic 3D Macro-OLED VS Code Lyric
    │   ├── README.md                          # Human overview, metrics & quick start
    │   ├── SKILL.md                           # Agent Skills standard contract (name: vscode-oled-lyric)
    │   ├── DEPENDENCIES_AND_STACK.md          # Full stack & cross-platform font inventory
    │   ├── FRAME_BY_FRAME_ANALYSIS.md         # 120 fps macro-OLED reference dissection
    │   ├── references/
    │   │   └── MOTION_PHYSICS_CHEATSHEET.md   # Self-contained camera physics & OLED rules
    │   ├── engine/                            # Portable Python + OpenCV AVX2 engine + unit tests
    │   └── showcase/                          # Rendered 60 fps MP4, hero preview & QA strips
    └── poetic-spotlight-lyric/                # Skill #03 — One-Take Poetic Spotlight Cinema Lyric
        ├── README.md                          # Human overview, metrics & quick start
        ├── SKILL.md                           # Agent Skills standard contract (name: poetic-spotlight-lyric)
        ├── DEPENDENCIES_AND_STACK.md          # Full stack & cross-OS literary serif font matrix
        ├── FRAME_BY_FRAME_ANALYSIS.md         # Optical palette, spotlight math & 8-world spec
        ├── references/
        │   └── MOTION_PHYSICS_CHEATSHEET.md   # Self-contained steadicam & spotlight rules
        ├── engine/                            # Portable Python + OpenCV + NumPy engine + unit tests
        └── showcase/                          # Rendered 60 fps MP4, hero preview & QA strips
```

---

## Quick Verification

```bash
# Verify Skill #01 (motion-text)
pip install -r skills/motion-text/engine/requirements.txt
python skills/motion-text/engine/test_engine.py

# Verify Skill #02 (vscode-oled-lyric)
pip install -r skills/vscode-oled-lyric/engine/requirements.txt
python skills/vscode-oled-lyric/engine/test_engine.py

# Verify Skill #03 (poetic-spotlight-lyric)
pip install -r skills/poetic-spotlight-lyric/engine/requirements.txt
python skills/poetic-spotlight-lyric/engine/test_engine.py
```

Expected outputs: `ALL ENGINE GENERICITY TESTS PASSED!`, `ALL ENGINE UNIT & SMOKE TESTS PASSED!`, and `ALL POETIC ENGINE TESTS PASSED!`

---

## License & Attribution

All original source code and documentation in **Gainmotion** are released under the **[MIT License](LICENSE)**. See **[`THIRD_PARTY_NOTICES.md`](THIRD_PARTY_NOTICES.md)** for third-party library licenses and mandatory media copyright checks before switching this repository from private to public.
