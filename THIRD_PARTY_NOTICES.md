<!-- [Modified by Gemini - 2026-12-04] Third-Party Licenses and Media Copyright Notices (Gainmotion Source-Available Non-Resale License v1.0) -->
# Third-Party Notices & Media Copyright Checklist

All original code, skills, engines, scripts, and documentation authored in **Gainmotion** are governed by the **[Gainmotion Source-Available Non-Resale License (v1.0)](LICENSE)** (`LicenseRef-Gainmotion-Non-Resale` — free to use for creating videos, strictly **no resale, no paid bundling, and no paid SaaS/hosted service** without written permission from **FenomanSKY**).

This file tracks external libraries, referenced methodologies, and showcase media notes to keep Gainmotion legally transparent.

---

## 1. Runtime Dependencies (Not Vendored — Installed via Package Managers)

| Dependency | License | Usage |
| :--- | :--- | :--- |
| **Python 3** | PSF License | Core runtime for all `Motion Text` skills (`#01–#04`, `#06 kinetic-3d-sculpture`), `Preset Edit` skills (`#05 social-ui-edit`, `#07 cobalt-paper-pop`), installer, and QA scripts |
| **ModernGL (`moderngl`) & `glcontext`** | MIT | Hardware-accelerated OpenGL 3.3 Core standalone perspective compositor, SDF + extruded 3D typography, transition shaders (`page-peel`, `iris-spin`, `warmGrade`), analytical SDF stars/ribbons, GL screen-space scissoring, 4× MSAA, and 4×–6× subframe shutter resolve for `#04 os-world-lyric`, `#05 social-ui-edit`, `#06 kinetic-3d-sculpture`, and `#07 cobalt-paper-pop` |
| **NumPy** | BSD-3-Clause | Optical bloom, procedural bokeh worlds, diffraction rainbow CD-R textures, affine/homography transforms, OLED sub-pixel modulation, vinyl specular fields, and audio RMS envelopes |
| **OpenCV (`opencv-python`)** | Apache-2.0 | 3D perspective warping (`warpPerspective`), analytical DOF (`blendLinear`), frame-addressed MP4/WebM video decoding (`media.py`), Gaussian/motion blur, and QA contact-sheet / smoothness auditing |
| **Pillow (`PIL`)** | HPND (MIT-style) | HiDPI FreeType monospace, literary serif, native macOS/iOS app chrome plates, 3D beveled glass lettering, UI icons, procedural CD-R artwork, and labeled QA contact sheets |
| **FFmpeg** | LGPL / GPL (invoked as external CLI binary only) | Video encoding (`libx264` BT.709), audio limiting/muxing (`aac`), duration probing, and frame extraction |
| **Faster-Whisper** *(optional)* | MIT | Optional local word-level vocal timestamp extraction in `shared/tools/extract_audio_features.py` |

---

## 2. Shared Reference Skills & Methodologies

| Component | Location / Status | License / Attribution |
| :--- | :--- | :--- |
| **Kinetic Mograph Master** | Bundled in `shared/reference-skills/kinetic-mograph-master/` | Gainmotion Source-Available Non-Resale License (see `LICENSE`; authored internally for Gainmotion; Alight Motion cubic-bezier curve analysis derived from original user XML study) |
| **Video QA & Audio Feature Tools** | Bundled in `shared/tools/` | Gainmotion Source-Available Non-Resale License (see `LICENSE`; authored internally for Gainmotion) |
| **Reference Dissection Workflows (`rea-video`, `reverse-any-video`)** | **Referenced only** (documented in `shared/reference-skills/READING_GUIDE.md`; no source code vendored) | Apache-2.0 — compatible reference methodologies for frame-by-frame motion dissection |

*Hard License Policy:* No GPL or AGPL source code is copied into this repository. All Gainmotion-authored files are strictly non-resale (`LICENSE`).

---

## 3. Mandatory Showcase Media Copyright & Attribution Notice

> **IMPORTANT — Showcase Media Notice (Commercial Audio Excerpts & CC-BY Visuals)**
>
> The following showcase videos currently contain short excerpts of commercial copyrighted music used strictly for R&D benchmarking and reference fidelity testing:
> 1. [`skills/motion-text/showcase/about_you_sample.mp4`](skills/motion-text/showcase/about_you_sample.mp4) — 29.0 s excerpt (*The 1975 — About You*).
> 2. [`skills/vscode-oled-lyric/showcase/shape_of_my_heart_sample.mp4`](skills/vscode-oled-lyric/showcase/shape_of_my_heart_sample.mp4) — 40.95 s excerpt (*Backstreet Boys — Shape of My Heart*).
> 3. [`skills/poetic-spotlight-lyric/showcase/merry_christmas_poetic_sample.mp4`](skills/poetic-spotlight-lyric/showcase/merry_christmas_poetic_sample.mp4) — 33.50 s excerpt (*Bleachers — Merry Christmas, Please Don't Call*).
> 4. [`skills/os-world-lyric/showcase/perfection_sample.mp4`](skills/os-world-lyric/showcase/perfection_sample.mp4) — 53.60 s excerpt (*BBIBEEB — Perfection | Sempurna English Version*).
> 5. [`skills/social-ui-edit/showcase/somebody_to_you_sample.mp4`](skills/social-ui-edit/showcase/somebody_to_you_sample.mp4) — 30.20 s excerpt (*The Vamps feat. Demi Lovato — Somebody To You*); portrait photographs and short public appearance video clips of **Jang Won-young** used inside the showcase render are sourced from **Wikimedia Commons under Creative Commons Attribution (`CC-BY`) licenses** (raw source portraits/clips are not redistributed in this repository).
> 6. [`skills/kinetic-3d-sculpture/showcase/somebody_to_you_3d_stacko.mp4`](skills/kinetic-3d-sculpture/showcase/somebody_to_you_3d_stacko.mp4) and [`skills/kinetic-3d-sculpture/showcase/somebody_to_you_3d_open.mp4`](skills/kinetic-3d-sculpture/showcase/somebody_to_you_3d_open.mp4) — 22.90 s excerpts (*The Vamps feat. Demi Lovato — Somebody To You*) showcasing both the structured `stacko` and free-flow `open` 3D layout modes; all 3D extruded typography, volumetric dome, bokeh particles, and optical lens flares are 100% procedurally generated in Python/OpenGL with zero external media assets.
> 7. [`skills/cobalt-paper-pop/showcase/lyla_cobalt_pop_sample.mp4`](skills/cobalt-paper-pop/showcase/lyla_cobalt_pop_sample.mp4) — 14.30 s excerpt (*Lyla — Kamu Cantik Kamu Baik [Speed Up]*); the 5 portrait photographs rendered inside Act 3's persistent 3D Polaroid gallery are public photographs of **Jang Won-young** sourced from **Wikimedia Commons under Creative Commons Attribution (`CC-BY`) licenses** (raw source portraits are not redistributed in this repository; zero third-party creator watermarks are included).
>
> **For unrestricted public open-source distribution of showcase media:**
> 1. Replace the showcase MP4s above with showcases rendered using **100% royalty-free / CC0 / original audio** (and update the corresponding manifests in `skills/*/engine/songs/`).
> 2. Rewrite Git history (e.g., fresh orphan commit or `git filter-repo`) if you want to ensure no copyrighted audio binary remains in public Git history.
