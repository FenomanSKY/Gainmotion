<!-- [Modified by Gemini - 2026-12-03] Third-Party Licenses and Open-Source Readiness Checklist (Skill #01, #02, #03 & #04) -->
# Third-Party Notices & Media Copyright Checklist

All original code, engines, scripts, and documentation authored in **Gainmotion** are licensed under the **[MIT License](LICENSE)**.

This file tracks external libraries, referenced methodologies, and showcase media notes to keep Gainmotion legally clean when transitioning from a **private** repository to a **public** open-source release.

---

## 1. Runtime Dependencies (Not Vendored — Installed via Package Managers)

| Dependency | License | Usage |
| :--- | :--- | :--- |
| **Python 3** | PSF License | Core runtime for Skill `#01` (`motion-text`), Skill `#02` (`vscode-oled-lyric`), Skill `#03` (`poetic-spotlight-lyric`), Skill `#04` (`os-world-lyric`), installer, and QA scripts |
| **ModernGL (`moderngl`)** | MIT | Hardware-accelerated OpenGL 3.3 Core standalone perspective compositor, transition shaders, and 6× subframe shutter resolve for Skill `#04` (`os-world-lyric`) |
| **NumPy** | BSD-3-Clause | Optical bloom, procedural bokeh worlds, affine/homography transforms, OLED sub-pixel modulation, print gradients, vinyl specular fields, and audio RMS envelopes |
| **OpenCV (`opencv-python`)** | Apache-2.0 | 3D perspective warping (`warpPerspective`), analytical DOF (`blendLinear`), Gaussian blur, directional motion blur, and QA contact-sheet / smoothness auditing |
| **Pillow (`PIL`)** | HPND (MIT-style) | HiDPI FreeType monospace, literary serif (Garamond Regular/Italic), native macOS/iOS app chrome plates, procedural artwork, and labeled QA contact sheets |
| **FFmpeg** | LGPL / GPL (invoked as external CLI binary only) | Video encoding (`libx264` BT.709), audio limiting/muxing (`aac`), and frame extraction |
| **Faster-Whisper** *(optional)* | MIT | Optional local word-level vocal timestamp extraction in `shared/tools/extract_audio_features.py` |

---

## 2. Shared Reference Skills & Methodologies

| Component | Location / Status | License / Attribution |
| :--- | :--- | :--- |
| **Kinetic Mograph Master** | Bundled in `shared/reference-skills/kinetic-mograph-master/` | MIT (authored internally for Gainmotion; Alight Motion cubic-bezier curve analysis derived from original user XML study) |
| **Video QA & Audio Feature Tools** | Bundled in `shared/tools/` | MIT (authored internally for Gainmotion) |
| **Reference Dissection Workflows (`rea-video`, `reverse-any-video`)** | **Referenced only** (documented in `shared/reference-skills/READING_GUIDE.md`; no source code vendored) | Apache-2.0 — compatible reference methodologies for frame-by-frame motion dissection |

*Hard License Policy:* No GPL or AGPL source code is copied into this MIT repository.

---

## 3. Mandatory Pre-Public Media Copyright Notice

> **IMPORTANT — Showcase Audio Notice (Before Distributing as Public Open-Source)**
>
> The following showcase videos currently contain short excerpts of commercial copyrighted music used strictly for R&D benchmarking and reference fidelity testing:
> 1. [`skills/motion-text/showcase/about_you_sample.mp4`](skills/motion-text/showcase/about_you_sample.mp4) — 29.0 s excerpt (*The 1975 — About You*).
> 2. [`skills/vscode-oled-lyric/showcase/shape_of_my_heart_sample.mp4`](skills/vscode-oled-lyric/showcase/shape_of_my_heart_sample.mp4) — 40.95 s excerpt (*Backstreet Boys — Shape of My Heart*).
> 3. [`skills/poetic-spotlight-lyric/showcase/merry_christmas_poetic_sample.mp4`](skills/poetic-spotlight-lyric/showcase/merry_christmas_poetic_sample.mp4) — 33.50 s excerpt (*Bleachers — Merry Christmas, Please Don't Call*).
> 4. [`skills/os-world-lyric/showcase/perfection_sample.mp4`](skills/os-world-lyric/showcase/perfection_sample.mp4) — 53.60 s excerpt (*BBIBEEB — Perfection | Sempurna English Version*).
>
> **Before distributing this repository publicly as open-source showcase media:**
> 1. Replace all four showcase MP4s with new showcases rendered using **100% royalty-free / CC0 / original audio** (and update the corresponding manifests in `skills/*/engine/songs/`).
> 2. Rewrite Git history (e.g., fresh orphan commit or `git filter-repo`) if you want to ensure no copyrighted audio binary remains in public Git history.
