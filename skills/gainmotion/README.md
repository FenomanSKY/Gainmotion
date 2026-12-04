<!-- [Modified by Gemini - 2026-12-04] Human Overview for Gainmotion Interactive Studio Launcher (/gainmotion) — 3-Step Song-First Creation Flow -->
# Skill #00 — Gainmotion Interactive Launcher (`gainmotion`)

> **One shortcut (`/gainmotion` or `$gainmotion`) for Gainmotion's 3-step song-first creation workflow: (1) pick your category & skill (`#01`–`#07`), (2) pick your song source (your own song vs AI-selected song), and (3) adapt visuals to the song's lyrics/mood and pick the assets to use — then launch the matching rendering engine automatically.**

---

## How the 3-Step Song-First Flow Works

```text
User invokes:  /gainmotion  (or $gainmotion in Codex)
      │
      ├─► Step 1 · Pick Category & Skill First
      │     ├── Category 1: Motion Text -> #01 motion-text | #02 vscode-oled-lyric | #03 poetic-spotlight-lyric | #04 os-world-lyric | #06 kinetic-3d-sculpture
      │     └── Category 2: Preset Edit -> #05 social-ui-edit | #07 cobalt-paper-pop (and any future #08+ presets)
      │
      ├─► Step 2 · Choose Song Source (Before Visual Mood or Assets!)
      │     ├── Option A: Use your own song (local file, YouTube/TikTok link, or song title + optional timestamp)
      │     └── Option B: Let AI choose a fitting song (AI proposes 2-3 tracks for approval)
      │           └─► Analyzes lyrics, emotional arc, imagery, tempo & vocal peaks
      │
      ├─► Step 3 · Song-Adaptive Visual Direction & Asset Selection
      │     ├── Adapts backgrounds, props, color mood, symbols, code/UI copy & pacing strictly to the song
      │     └── Confirms skill-specific assets (coding language / dynamic worlds / custom sprites / 3D palette & canvas / photos+clips & cutout / Polaroid portraits & palette)
      │
      └─► Step 4 · Automatic Handoff & Verified Production
            └── Loads skills/<chosen-slug>/SKILL.md -> Previews -> Visual Inspection -> 60 fps BT.709 MP4 -> Full QA
```

---

## Shortcuts by AI Agent

| AI Agent | Master Interactive Launcher | Direct Skill Shortcuts |
| :--- | :--- | :--- |
| **Claude Code** *(local junction)* | **`/gainmotion`** | `/motion-text`, `/vscode-oled-lyric`, `/poetic-spotlight-lyric`, `/os-world-lyric`, `/kinetic-3d-sculpture`, `/social-ui-edit`, `/cobalt-paper-pop` |
| **Claude Code** *(Plugin Marketplace)* | **`/gainmotion:gainmotion`** | `/gainmotion:motion-text`, ..., `/gainmotion:social-ui-edit`, `/gainmotion:cobalt-paper-pop` |
| **Codex** *(CLI / App)* | **`$gainmotion`** | `$motion-text`, ..., `$social-ui-edit`, `$cobalt-paper-pop` |
| **Cursor** | **`/gainmotion`** | `/motion-text`, ..., `/social-ui-edit`, `/cobalt-paper-pop` |
| **Antigravity / Gemini CLI** | **`/gainmotion`** *(restart `agy` or `/skills reload`)* | `/motion-text`, ..., `/social-ui-edit`, `/cobalt-paper-pop` |
| **Hermes / OpenCode** | Mention **`gainmotion`** in prompt | Mention any skill slug directly |

---

## Install Just the Launcher or Everything Together

```bash
# Install the entire Gainmotion suite (launcher #00 + Motion Text #01-#04, #06 + Preset Edit #05, #07)
python scripts/install.py --agent all

# Or install only the interactive launcher
python scripts/install.py --agent all --skill gainmotion

# Via universal Agent Skills CLI
npx skills add FenomanSKY/Gainmotion --skill gainmotion
```

---

## Contents

- **[`SKILL.md`](SKILL.md)** — Interactive launcher & 3-step song-first routing contract (`name: gainmotion`, `category: router`).
- **[`references/CATALOG_MAP.md`](references/CATALOG_MAP.md)** — Self-contained capability, song-adaptation & asset-intake map for all Gainmotion skills (`#01`–`#07`).
