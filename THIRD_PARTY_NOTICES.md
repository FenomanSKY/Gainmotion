<!-- [Modified by Gemini - 2026-12-08] Third-Party Licenses and Media Copyright Notices (Gainmotion Source-Available Non-Resale License v1.0, Skills #01–#12) -->
# Third-Party Notices & Media Copyright Checklist

All original code, skills, engines, scripts, and documentation authored in **Gainmotion** are governed by the **[Gainmotion Source-Available Non-Resale License (v1.0)](LICENSE)** (`LicenseRef-Gainmotion-Non-Resale` — free to use for creating videos, strictly **no resale, no paid bundling, and no paid SaaS/hosted service** without written permission from **FenomanSKY**).

This file tracks external libraries, referenced methodologies, and showcase media notes to keep Gainmotion legally transparent.

---

## 1. Runtime Dependencies (Not Vendored — Installed via Package Managers)

| Dependency | License | Usage |
| :--- | :--- | :--- |
| **Python 3** | PSF License | Core runtime for all `Motion Text` skills (`#01–#04`, `#06 kinetic-3d-sculpture`, `#09 editorial-loop-lyric`, `#10 desktop-atlas-lyric`, `#11 noir-halation-lyric`), `Preset Edit` skills (`#05 social-ui-edit`, `#07 cobalt-paper-pop`, `#12 scrapbook-voyage-edit`), `Product Launch` skills (`#08 saas-product-launch`), installer, and QA scripts |
| **ModernGL (`moderngl`) & `glcontext`** | MIT | Hardware-accelerated OpenGL 3.3 Core standalone perspective compositor, Float16 HDR bloom/film-burn/shutter shaders, 35mm darkroom halation & panchromatic grading (`plate.frag`/`optics.frag`) + direct GPU BT.709 YUV420P packing, SDF + extruded 3D typography, transition shaders (`page-peel`, `iris-spin`, `warmGrade`, radar iris, CRT scanline/halation, screen-space SDF mask transitions), analytical SDF stars/ribbons, GL screen-space scissoring, 4× MSAA, and 3×–12× subframe shutter resolve for `#04 os-world-lyric`, `#05 social-ui-edit`, `#06 kinetic-3d-sculpture`, `#07 cobalt-paper-pop`, `#08 saas-product-launch`, `#09 editorial-loop-lyric`, `#10 desktop-atlas-lyric`, `#11 noir-halation-lyric`, and `#12 scrapbook-voyage-edit` |
| **NumPy** | BSD-3-Clause | Optical bloom, procedural bokeh worlds, diffraction rainbow CD-R textures, affine/homography transforms, OLED sub-pixel modulation, vinyl specular fields, procedural city maps, and audio RMS envelopes |
| **OpenCV (`opencv-python`)** | Apache-2.0 | 3D perspective warping (`warpPerspective`), analytical DOF (`blendLinear`), frame-addressed MP4/WebM video decoding (`media.py`), Gaussian/motion blur, Farneback optical flow, and QA contact-sheet / smoothness auditing |
| **Pillow (`PIL`)** | HPND (MIT-style) | HiDPI FreeType monospace, literary serif, geometric sans-serif typography, native macOS/iOS app chrome plates, 3D beveled glass lettering, UI icons, tactile smartphone & browser cards, procedural CD-R artwork, and labeled QA contact sheets |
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

> **IMPORTANT — Showcase Media Notice (Commercial Audio Excerpts, CC-BY Visuals & Original Procedural Showcases)**
>
> **A. Commercial Audio / CC-BY Benchmark Showcases (`#01`–`#07`, `#09`–`#12`):**
> The following showcase videos currently contain short excerpts of commercial copyrighted music used strictly for R&D benchmarking and reference fidelity testing:
> 1. [`skills/motion-text/showcase/about_you_sample.mp4`](skills/motion-text/showcase/about_you_sample.mp4) — 29.0 s excerpt (*The 1975 — About You*).
> 2. [`skills/vscode-oled-lyric/showcase/shape_of_my_heart_sample.mp4`](skills/vscode-oled-lyric/showcase/shape_of_my_heart_sample.mp4) — 40.95 s excerpt (*Backstreet Boys — Shape of My Heart*).
> 3. [`skills/poetic-spotlight-lyric/showcase/merry_christmas_poetic_sample.mp4`](skills/poetic-spotlight-lyric/showcase/merry_christmas_poetic_sample.mp4) — 33.50 s excerpt (*Bleachers — Merry Christmas, Please Don't Call*).
> 4. [`skills/os-world-lyric/showcase/perfection_sample.mp4`](skills/os-world-lyric/showcase/perfection_sample.mp4) — 53.60 s excerpt (*BBIBEEB — Perfection | Sempurna English Version*).
> 5. [`skills/social-ui-edit/showcase/somebody_to_you_sample.mp4`](skills/social-ui-edit/showcase/somebody_to_you_sample.mp4) — 30.20 s excerpt (*The Vamps feat. Demi Lovato — Somebody To You*); portrait photographs and short public appearance video clips of **Jang Won-young** used inside the showcase render are sourced from **Wikimedia Commons under Creative Commons Attribution (`CC-BY`) licenses** (raw source portraits/clips are not redistributed in this repository).
> 6. [`skills/kinetic-3d-sculpture/showcase/somebody_to_you_3d_stacko.mp4`](skills/kinetic-3d-sculpture/showcase/somebody_to_you_3d_stacko.mp4) and [`skills/kinetic-3d-sculpture/showcase/somebody_to_you_3d_open.mp4`](skills/kinetic-3d-sculpture/showcase/somebody_to_you_3d_open.mp4) — 22.90 s excerpts (*The Vamps feat. Demi Lovato — Somebody To You*) showcasing both the structured `stacko` and free-flow `open` 3D layout modes; all 3D extruded typography, volumetric dome, bokeh particles, and optical lens flares are 100% procedurally generated in Python/OpenGL with zero external media assets.
> 7. [`skills/cobalt-paper-pop/showcase/lyla_cobalt_pop_sample.mp4`](skills/cobalt-paper-pop/showcase/lyla_cobalt_pop_sample.mp4) — 14.30 s excerpt (*Lyla — Kamu Cantik Kamu Baik [Speed Up]*); the 5 portrait photographs rendered inside Act 3's persistent 3D Polaroid gallery are public photographs of **Jang Won-young** sourced from **Wikimedia Commons under Creative Commons Attribution (`CC-BY`) licenses** (raw source portraits are not redistributed in this repository; zero third-party creator watermarks are included).
> 8. [`skills/editorial-loop-lyric/showcase/eighteen_editorial_loop_sample.mp4`](skills/editorial-loop-lyric/showcase/eighteen_editorial_loop_sample.mp4) — 45.00 s excerpt (*One Direction — 18*) demonstrating automatic lyric-driven theme & concept resolution (`golden_romance_youth`); all visuals — orbital arcs, card-flip geometry, sunlit playground arches, swaying swing, sunburst pavilion, animated heart emblem, Z-woven silk ribbons, and 38 3D love letters & Polaroid frames — are 100% procedurally generated in Python/OpenGL with zero external images or AI-generated assets.
> 9. [`skills/desktop-atlas-lyric/showcase/on_my_way_atlas_sample.mp4`](skills/desktop-atlas-lyric/showcase/on_my_way_atlas_sample.mp4) — 37.20 s excerpt (*Alan Walker, Sabrina Carpenter & Farruko — On My Way*) demonstrating the 12-world hybrid desktop OS, procedural vector atlas, and living broadsheet engine (`blood_moon_ember` theme); all visuals — sculpted ribbon wallpaper, 24 pure PIL vector UI icons, procedural vector maps, Blood Moon & obsidian spire monument, 6 chiaroscuro living editorial photographs, and rustic dark-oak planks — are 100% procedurally generated in Python/OpenGL with zero external images or third-party watermarks.
> 10. [`skills/noir-halation-lyric/showcase/december_noir_halation_sample.mp4`](skills/noir-halation-lyric/showcase/december_noir_halation_sample.mp4) — 35.00 s excerpt (*Neck Deep ft. Chris Carrabba — December (again)*) demonstrating the **v2 Hybrid 2D-on-Footage / Sculptural 3D-in-Void** 35mm darkroom noir halation GPU engine (`71.48%` procedural 3D obsidian void with 24-slice metallic monoliths & hollow `"O"` portal fly-through alternating with `28.52%` strictly flat 2D real-media scenes graded via `plate == 99`); the closing moonlit lake photograph is sourced from **Wikimedia Commons** (*Moonlight Over Finland*, open-licensed photograph), and the 3 brief moving B-roll background excerpts rendered inside the pre-encoded showcase MP4 are monochrome-graded cinema study clips (no raw source video clips, copyrighted audio files, or third-party creator watermarks are redistributed in this repository; starter manifests in `skills/noir-halation-lyric/engine/songs/` default to built-in offline fallback plates).
> 11. [`skills/scrapbook-voyage-edit/showcase/scrapbook_voyage_sample.mp4`](skills/scrapbook-voyage-edit/showcase/scrapbook_voyage_sample.mp4) and pre-bundled template soundtrack [`skills/scrapbook-voyage-edit/engine/audio/somebody_to_you_44p5s.flac`](skills/scrapbook-voyage-edit/engine/audio/somebody_to_you_44p5s.flac) — 44.50 s excerpt (*The Vamps feat. Demi Lovato — Somebody To You*) bundled per template choreography lock so all 16 fast-tempo beats, live-ink strokes, whip sweeps, and camera-locked ending lyrics stay beat-synced out of the box; the 6 portrait photographs and 1 subject cutout rendered inside the pre-encoded showcase MP4 are public photographs of **Jang Won-young** sourced from **Wikimedia Commons under Creative Commons Attribution (`CC-BY`) licenses** (raw source portraits are not redistributed in this repository; `engine/songs/default_voyage.json` defaults to `photos_dir: null` procedural travel-poster fallbacks until the user supplies `--photos-dir`).
>
> **B. 100% Original / Royalty-Free Showcase (`#08`):**
> 12. [`skills/saas-product-launch/showcase/obsidian_launch_sample.mp4`](skills/saas-product-launch/showcase/obsidian_launch_sample.mp4) — 19.17 s original SaaS product launch demonstration showcasing **Obsidian** (all visuals — studio canvas, radar iris, procedural vector map, Bezier app tiles, 6 browser cards, kinetic zoom typography, CRT scanline interlude, 3D smartphone mockup, pastel feature cards, and crystal icon lockup — are 100% procedurally generated in Python/OpenGL; the soundtrack consists of original TTS narration and procedural ambient/SFX synthesis with **zero** third-party copyrighted audio or video excerpts). *"Obsidian"* is a trademark of its respective owner and is used here strictly as an illustrative demonstration concept with no affiliation or endorsement implied.
>
> **For unrestricted public open-source distribution of `#01`–`#07` and `#09`–`#12` showcase/template media:**
> 1. Replace the commercial-excerpt showcase MP4s (and `skills/scrapbook-voyage-edit/engine/audio/somebody_to_you_44p5s.flac`) above with **100% royalty-free / CC0 / original audio** (and update the corresponding manifests in `skills/*/engine/songs/`).
> 2. Rewrite Git history (e.g., fresh orphan commit or `git filter-repo`) if you want to ensure no copyrighted audio binary remains in public Git history.
