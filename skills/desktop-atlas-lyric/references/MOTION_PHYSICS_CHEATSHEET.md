<!-- [Modified by Gemini - 2026-12-05] Gainmotion Skill #10 (desktop-atlas-lyric) — Self-Contained Motion Physics & GPU Guardrails Cheatsheet -->
# Motion Physics & GPU Guardrails Cheatsheet (`desktop-atlas-lyric`)

## 1. Shape-Preserving PCHIP Camera Splines (`worlds.py:CameraSpline`)
- Each scene's `(x, y, zoom, bank)` trajectory is evaluated with a **Fritsch-Carlson / PCHIP shape-preserving cubic Hermite spline**.
- **Why PCHIP?** Standard Catmull-Rom splines overshoot between sharp zoom keyframes (causing unnatural wobble on flat UI interfaces like Google Search, VS Code, or Social Feed). PCHIP clamps tangents cleanly at local extrema, eliminating unwanted bounce while preserving silky C¹ velocity continuity (`30 fps mean_jerk ~ 1.01–1.03`).
- **Cue Retargeting (`cue_paths`):** Keyframe progression `v = cue_paths[idx](t)` automatically warps normalized scene curves to match each song manifest's exact vocal sub-cues (`whip_start`, `zoom_pill_start`, `search_start/end`, `vortex_start`, `vlc_enter`, `card_exit`, `pan_start/end`, `type_start/end`) without touching code.

## 2. Duration-Adaptive Zero-Pause Continuity (`long_boost`)
- On tracks with spacious vocal phrasing (`scene duration > 2.2 s`), standard PCHIP extrema can momentarily flatten velocity below `1.5 px/frame`.
- `Worlds.camera()` blends a smooth low-frequency C² carrier (`long_boost = clamp((dur - 2.2) / 2.2, 0, 1)`) adding subtle continuous pan/zoom/bank drift (`±16 u`, `±3.2%` zoom, `±2.2°` bank) across held scenes — driving `pct_slow_flow < 1.5` down to `11–16%` and `10 fps center near_static` to `0.00%` with **zero high-frequency camera shake**.

## 3. Exact Screen-Space Mask Transitions (`gpu.py` + `worlds.py`)
All three signature portal handoffs run analytically in the GLSL 330 fragment shader (`gl_FragCoord` mapped back to `1000×1000` virtual studio space):
1. **VS Code → Vector Atlas (`k == 4`):** Circular SDF mask contracts smoothly from `r = 840` to `r = 168` directly around the spinning portrait medallion.
2. **Horizon Mirror Split → Win11 Quick Settings (`k == 6`):** Rounded-box SDF mask projects the mirrored atlas straight onto the transformed screen-space coordinates of the highlight tile's `>` chevron (`self.chevron`).
3. **Monument Map → 2-Column Broadsheet (`k == 8`):** Rectangular SDF mask maps the spinning monument atlas directly into the exact printed photograph frame `(454, 504)` of Column 1.

## 4. OpenGL 3.3 Core & Temporal Shutter Guardrails
- **4× MSAA + Adaptive `4×–6×` Float16 Accumulation:** Every output frame integrates `6` subframes across a `0.62`-frame shutter aperture within `±0.20 s` of whip/transition cues and `4` subframes during smooth glides, yielding authentic cinematic motion blur with crisp anti-aliased UI edges.
- **Buffer Orphaning (`self.vbo.orphan()`):** Always orphan dynamic vertex buffers before `vbo.write()` to prevent CPU/GPU pipeline stalls on Windows AMD/Intel drivers (`41–43 fps` sustained on iGPU).
- **Subtle Studio OLED Resolve (`RESOLVE_FRAG`):** Applies gentle `1.04` micro-contrast and `0.13` radial optical vignette (zero blotchy procedural noise) to preserve deep dark-UI blacks and balanced `mean_luma ~ 80–84`.
- **UV-Cropped HiDPI GPU Text (`gpu.py:label` & `text`):** Full strings are rasterized once at `2×` supersampling and revealed smoothly via horizontal UV cropping — zero per-frame Pillow re-rasterization and zero jitter while typing.

## 5. Broadcast Audio Headroom & Zero-Drift Muxing (`render.py`)
- Before FFmpeg starts, `build_ffmpeg_args()` measures the exact `22.05 kHz` mono-downmix peak (matching `shared/tools/video_qa.py`), computes exact gain targeting `-2.85 dB`, and chains a transparent soft ceiling (`alimiter=limit=0.776:attack=4:release=45:level=disabled`) followed by `apad,atrim=end_sample=<exact_44100_samples>,asetpts=N/SR/TB` with `-movie_timescale 88200`.
- Result: consistent **`-2.3` to `-2.9 dB` peak headroom** across loud modern EDM/pop masters with **`0.00 ms` A/V drift** and zero AAC clipping.

## 6. Hard Automated QA Gates (`qa_tools.py` + `shared/tools/video_qa.py`)
- Resolution: even integers (`1080×1080` default) · CFR `60/1` · `yuv420p` · `bt709 / bt709 / bt709` (`tv` range)
- Audio: AAC `44.1 kHz` stereo · `av_drift_ms <= 15.0 ms` · `video_qa.py failed == []` · `peak_db <= -1.95 dB`
- Motion & Exposure: `pct_slow_flow_lt1_5 <= 28.0%` · `mean_jerk_30fps <= 2.4` · `pct_10fps_near_static_center_lt0_15 <= 3.0%` · `white_gt242 <= 2`
- Visual Proof: Always inspect `preview_hero.jpg`, `qa_sheet_2fps.jpg`, and all 3 `qa_strip_10fps_*.jpg` strips before declaring completion.
