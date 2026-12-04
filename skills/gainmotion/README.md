<!-- [Modified by Gemini - 2026-12-04] Human Overview for Gainmotion Interactive Studio Launcher (/gainmotion) -->
# Skill #00 — Gainmotion Interactive Launcher (`gainmotion`)

> **One shortcut (`/gainmotion` or `$gainmotion`) to browse both Gainmotion categories (`Motion Text` & `Preset Edit`), pick a visual style (`#01`–`#05`), customize edit options via interactive choices, and launch the matching rendering engine automatically.**

---

## How the Interactive Flow Works

```text
User invokes:  /gainmotion  (or $gainmotion in Codex)
      │
      ├─► Step 1 · Pick Category
      │     ├── Category 1: Motion Text (text & lyric-focused kinetic videos)
      │     └── Category 2: Preset Edit (portrait, footage & social-UI montage presets)
      │
      ├─► Step 2 · Pick Visual Style / Preset
      │     ├── Motion Text -> #01 motion-text | #02 vscode-oled-lyric | #03 poetic-spotlight-lyric | #04 os-world-lyric
      │     └── Preset Edit -> #05 social-ui-edit (and any future #06+ presets)
      │
      ├─► Step 3 · Quick Customization Intake (1 concise pass)
      │     └── Preset length, media mix (photos vs photos+clips), cutout option, aspect ratio, mood/language
      │
      └─► Step 4 · Automatic Handoff
            └── Loads skills/<chosen-slug>/SKILL.md -> Previews -> Visual QA -> 60 fps BT.709 MP4
```

---

## Shortcuts by AI Agent

| AI Agent | Master Interactive Launcher | Direct Skill Shortcuts |
| :--- | :--- | :--- |
| **Claude Code** *(local junction)* | **`/gainmotion`** | `/motion-text`, `/vscode-oled-lyric`, `/poetic-spotlight-lyric`, `/os-world-lyric`, `/social-ui-edit` |
| **Claude Code** *(Plugin Marketplace)* | **`/gainmotion:gainmotion`** | `/gainmotion:motion-text`, ..., `/gainmotion:social-ui-edit` |
| **Codex** *(CLI / App)* | **`$gainmotion`** | `$motion-text`, ..., `$social-ui-edit` |
| **Cursor** | **`/gainmotion`** | `/motion-text`, ..., `/social-ui-edit` |
| **Antigravity / Gemini CLI** | **`/gainmotion`** *(restart `agy` or `/skills reload`)* | `/motion-text`, ..., `/social-ui-edit` |
| **Hermes / OpenCode** | Mention **`gainmotion`** in prompt | Mention any skill slug directly |

---

## Install Just the Launcher or Everything Together

```bash
# Install the entire Gainmotion suite (launcher #00 + Motion Text #01-#04 + Preset Edit #05)
python scripts/install.py --agent all

# Or install only the interactive launcher
python scripts/install.py --agent all --skill gainmotion

# Via universal Agent Skills CLI
npx skills add FenomanSKY/Gainmotion --skill gainmotion
```

---

## Contents

- **[`SKILL.md`](SKILL.md)** — Interactive launcher & routing contract (`name: gainmotion`, `category: router`).
- **[`references/CATALOG_MAP.md`](references/CATALOG_MAP.md)** — Self-contained capability & intake map for all Gainmotion skills (`#01`–`#05`).
