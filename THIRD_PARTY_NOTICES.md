<!-- [Modified by Gemini - 2026-12-02] Third-Party Licenses and Open-Source Readiness Checklist -->
# Third-Party Notices & Media Copyright Checklist

All original code, engines, scripts, and documentation authored in **Gainmotion** are licensed under the **[MIT License](LICENSE)**.

This file tracks external libraries, referenced methodologies, and showcase media notes to keep Gainmotion legally clean when transitioning from a **private** repository to a **public** open-source release.

---

## 1. Runtime Dependencies (Not Vendored — Installed via Package Managers)

| Dependency | License | Usage |
| :--- | :--- | :--- |
| **Python 3** | PSF License | Core runtime for Skill `#01` (`motion-text`) engine, installer, and QA scripts |
| **NumPy** | BSD-3-Clause | Float32 optical bloom, affine/homography transforms, and audio RMS envelopes |
| **OpenCV (`opencv-python`)** | Apache-2.0 | 3D perspective warping (`warpPerspective`), Gaussian blur, directional motion blur, and image I/O |
| **Pillow (`PIL`)** | HPND (MIT-style) | High-DPI FreeType monospace glyph rendering and labeled QA contact sheets |
| **FFmpeg** | LGPL / GPL (invoked as external CLI binary only) | Video encoding (`libx264` BT.709), audio muxing, and frame extraction |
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

> **IMPORTANT — Showcase Audio Notice (Before Switching Repo from `PRIVATE` to `PUBLIC`)**
>
> The showcase video [`skills/motion-text/showcase/about_you_sample.mp4`](skills/motion-text/showcase/about_you_sample.mp4) currently contains a 29-second excerpt of commercial copyrighted music (*The 1975 — About You*) used strictly for private R&D benchmarking and reference fidelity testing.
>
> **Before changing this repository's GitHub visibility from `PRIVATE` to `PUBLIC`:**
> 1. Replace `skills/motion-text/showcase/about_you_sample.mp4` with a new showcase rendered using **100% royalty-free / CC0 / original audio** (update `skills/motion-text/engine/songs/about_you.json` or replace it with a CC0 showcase manifest).
> 2. Rewrite Git history (e.g., fresh orphan commit or `git filter-repo`) if you want to ensure no copyrighted audio binary remains in public Git history.
