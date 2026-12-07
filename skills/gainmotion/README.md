<!-- [Modified by Gemini - 2026-12-08] Human Overview for Gainmotion Interactive Studio Launcher (/gainmotion) — 3 Categories & 3-Step Creation Flow (#01–#12) -->
# Skill #00 — Gainmotion Interactive Launcher (`gainmotion`)

> **One shortcut (`/gainmotion` or `$gainmotion`) for Gainmotion's 3-step creation workflow across 3 categories (`Motion Text`, `Preset Edit`, `Product Launch`): (1) pick your category & skill (`#01`–`#12`), (2) choose your audio/narrative source (keep bundled default song for `#12 scrapbook-voyage-edit`, song source for lyric/preset edits, or product story + voiceover for product launches), and (3) adapt visuals/brand/assets — then launch the matching rendering engine automatically.**

---

## How the 3-Step Creation Flow Works

```text
User invokes:  /gainmotion  (or $gainmotion in Codex)
      │
      ├─► Step 1 · Pick Category & Skill First
      │     ├── Category 1: Motion Text    -> #01 motion-text | #02 vscode-oled-lyric | #03 poetic-spotlight-lyric | #04 os-world-lyric | #06 kinetic-3d-sculpture | #09 editorial-loop-lyric | #10 desktop-atlas-lyric | #11 noir-halation-lyric
      │     ├── Category 2: Preset Edit    -> #05 social-ui-edit | #07 cobalt-paper-pop | #12 scrapbook-voyage-edit
      │     └── Category 3: Product Launch -> #08 saas-product-launch (and any future #13+ skills)
      │
      ├─► Step 2 · Choose Source (Before Visual Mood or Assets!)
      │     ├── Motion Text & Preset Edit (Song-First):
      │     │     ├── Option A: Use your own song (local file, YouTube/TikTok link, or song title + optional timestamp)
      │     │     └── Option B: Let AI choose a fitting song (AI proposes 2-3 tracks for approval)
      │     └── Product Launch (Product-First):
      │           ├── Product identity, core pitch & 9-scene value story
      │           └── Voiceover/music source (user's own VO/track vs AI script + TTS/ambient bed)
      │
      ├─► Step 3 · Adaptive Visual Direction & Asset Selection
      │     ├── Adapts backgrounds, props, color mood, symbols, code/UI copy & pacing strictly to the song or product
      │     └── Confirms skill-specific assets (coding language / dynamic worlds / custom sprites / 3D palette & canvas / photos+clips & cutout / Polaroid portraits / brand logo PNG & palette)
      │
      └─► Step 4 · Automatic Handoff & Verified Production
            └── Loads skills/<chosen-slug>/SKILL.md -> Previews -> Visual Inspection -> 60 fps BT.709 MP4 -> Full QA
```

---

## Shortcuts by AI Agent

| AI Agent | Master Interactive Launcher | Direct Skill Shortcuts |
| :--- | :--- | :--- |
| **Claude Code** *(local junction)* | **`/gainmotion`** | `/motion-text`, `/vscode-oled-lyric`, `/poetic-spotlight-lyric`, `/os-world-lyric`, `/kinetic-3d-sculpture`, `/editorial-loop-lyric`, `/desktop-atlas-lyric`, `/noir-halation-lyric`, `/social-ui-edit`, `/cobalt-paper-pop`, `/scrapbook-voyage-edit`, `/saas-product-launch` |
| **Claude Code** *(Plugin Marketplace)* | **`/gainmotion:gainmotion`** | `/gainmotion:motion-text`, ..., `/gainmotion:noir-halation-lyric`, `/gainmotion:scrapbook-voyage-edit` |
| **Codex** *(CLI / App)* | **`$gainmotion`** | `$motion-text`, ..., `$noir-halation-lyric`, `$scrapbook-voyage-edit` |
| **Cursor** | **`/gainmotion`** | `/motion-text`, ..., `/noir-halation-lyric`, `/scrapbook-voyage-edit` |
| **Antigravity / Gemini CLI** | **`/gainmotion`** *(restart `agy` or `/skills reload`)* | `/motion-text`, ..., `/noir-halation-lyric`, `/scrapbook-voyage-edit` |
| **Hermes / OpenCode** | Mention **`gainmotion`** in prompt | Mention any skill slug directly |

---

## Install Just the Launcher or Everything Together

```bash
# Install the entire Gainmotion suite (launcher #00 + Motion Text #01-#04, #06, #09, #10, #11 + Preset Edit #05, #07, #12 + Product Launch #08)
python scripts/install.py --agent all

# Or install only one category
python scripts/install.py --agent all --category product-launch

# Or install only the interactive launcher
python scripts/install.py --agent all --skill gainmotion

# Via universal Agent Skills CLI
npx skills add FenomanSKY/Gainmotion --skill gainmotion
```

---

## Contents

- **[`SKILL.md`](SKILL.md)** — Interactive launcher & 3-step routing contract (`name: gainmotion`, `category: router`).
- **[`references/CATALOG_MAP.md`](references/CATALOG_MAP.md)** — Self-contained capability, adaptation & asset-intake map for all Gainmotion skills (`#01`–`#12`).
