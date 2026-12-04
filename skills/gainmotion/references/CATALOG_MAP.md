<!-- [Modified by Gemini - 2026-12-04] Self-Contained Catalog Routing Matrix for Gainmotion Launcher (/gainmotion) -->
# Gainmotion Catalog & Routing Map (`CATALOG_MAP.md`)

> Self-contained quick-reference matrix used by `skills/gainmotion/SKILL.md` so AI agents can accurately recommend the best Gainmotion skill during the interactive picker, even when installed standalone.

---

## Category 1 — `Motion Text` (`motion-text`)

| ID | Slug | Best Used When User Wants... | Default Format | Engine | Key Intake Questions |
| :-: | :--- | :--- | :--- | :--- | :--- |
| **`#01`** | `motion-text` | Stylish 3D VSCode kinetic code-poetry with crimson block cursor, swoop arcs, IntelliSense popup, and 3D echo tunnel | `1080×1920` · `60 fps` | CPU (Python + OpenCV + NumPy Float32 Bloom) | Audio + segment, code language/theme, climax effect preference |
| **`#02`** | `vscode-oled-lyric` | Authentic macro-filmed OLED VS Code screen with RGB sub-pixels, mirror reflection, red squiggles, and Integrated Terminal outro | `1080×1920` · `60/120 fps` | CPU (Python + OpenCV AVX2 Homography + DOF) | Audio + segment, language (`Rust`/`TS`/`Python`/`Go`), target FPS (`60` or `120`) |
| **`#03`** | `poetic-spotlight-lyric` | Romantic/literary one-take serif lyric video with **zero coding UI**, sweeping golden spotlight, and A24 atmospheric bokeh worlds | `1080×1920` · `60 fps` | CPU (Python + OpenCV + NumPy Float32 Bokeh) | Audio + segment, atmospheric mood/worlds, serif palette |
| **`#04`** | `os-world-lyric` | World-building multi-app 3D macOS/iOS journey across 10 interactive surfaces (VS Code, iMessage, Pages, Notes, Vinyl EQ, Calendar, Control Center sliders, Kintsugi Poster, `11:11` Lock Screen) | `1080×1080` (any even dims) · `60 fps` | **OpenGL 3.3 GPU** (`ModernGL`, 6× full-shutter) | Audio + segment, emotional theme, optional custom cover/poster PNG swaps, aspect ratio |

---

## Category 2 — `Preset Edit` (`preset-edit`)

| ID | Slug | Best Used When User Wants... | Default Format | Engine | Key Intake Questions |
| :-: | :--- | :--- | :--- | :--- | :--- |
| **`#05`** | `social-ui-edit` | Viral phone/social-UI portrait montage (iOS SMS, 3D Glass Clock behind cutout, 2-stage Cinema Letterbox CD-R, 4-strip collage, IG 2-up carousel, WhatsApp Dark Status, IG Stories, 3×3 Library isolated 1-tile column reels, full-bleed Color & B&W editorial climax) | `1440×1080` 4:3 (any even dims) · `60 fps` | **OpenGL 3.3 GPU** (`ModernGL`, 38 curves, 4× shutter, JPG/MP4/WebM) | Preset length (Full 2-Cycle 30s / Single-Cycle 15s / Custom), media mix (Photos+Clips vs Photos Only), 3D Clock cutout (Yes/No), aspect ratio, media/audio folder & `@handle` |

---

## Dynamic Discovery for Future Skills (`#06+`)

Whenever running inside a cloned Gainmotion repository or full plugin installation, also check `skills/*/SKILL.md` for any newer skills beyond `#05` and group them automatically under their `metadata.category` (`motion-text` or `preset-edit`) before displaying the picker.
