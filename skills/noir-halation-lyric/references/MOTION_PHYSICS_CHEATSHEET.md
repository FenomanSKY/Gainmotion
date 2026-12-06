<!-- [Modified by Gemini - 2026-12-06] Gainmotion Skill #11 v2.0.0 (noir-halation-lyric) — Self-Contained Hybrid 2D/3D Darkroom Optics & Motion Physics Cheatsheet -->
# Hybrid 2D/3D Darkroom Optics & Motion Physics Cheatsheet (`noir-halation-lyric` v2)

## 1. The Hybrid 2D-on-Footage / Sculptural 3D-in-Void Law
Skill `#11` v2 separates empty darkroom voids and real cinema footage into **two distinct visual languages** so they create maximum rhythmic contrast:
- **Empty Obsidian Void (`>= 65%` of runtime, `sculpture_3d`):** True 24-slice extruded 3D typography (`extrude_depth: 0.108`), dark brushed-titanium monumental backdrop letters & hollow `"O"` portal fly-throughs (`monoliths[]`), 64 3D parallax bokeh dust motes, continuous `C¹` PCHIP camera motion, and boosted glow-in-the-dark halation (`voidGlow = 1.18×`).
- **Real Cinema Footage & Photography (`<= 35%` of runtime, `editorial_2d_print`):** Strictly flat orthographic 2D ink (`G == 0.0`, `hasBevel == 0` in `optics.frag` — zero 3D bevel, zero tilt), left-aligned cleanly in lower-left negative space (`x_rel: 0.065–0.09`, `y_rel: 0.65–0.88`, `max_w_frac: 0.30–0.48`), leaving faces, eyes, and silhouettes 100% open. Never place two footage segments back-to-back.
- **Protected Black Floor (`min_luma >= 10.5`, `dark_lt10_frames == 0`):** Subtle `#0D0E10` obsidian silver grain (`grain_amount: 0.024`) and soft coda floor prevent dead digital `#000000` crush even during `dark_breath` or closing fade-outs.

## 2. Sculptural 3D Monoliths & Hollow Portal Framing (`sculpture_3d`)
- **Dark Brushed-Titanium Faces (`face_gain: 0.16..0.22`):** Keep giant margin monoliths (`P`, `D`, `S`, `R`) dark on their front face (`face_gain: 0.16`) and tucked near outer margins (`pos_offset: [±1.34..1.38, y, -0.38]`, `yaw_deg: ±28°`) so their gleaming 24-slice cyan-silver bevel rim frames the shot while foreground glowing ivory lyrics (`face_gain: 1.0`) command 100% attention.
- **Giant Hollow `"O"` Portal Fly-Through:** Use `"font_style": "monumental"`, `"scale": 2.88`, `"pos_offset": [0.0, 0.0, 1.15]`, `"face_gain": 0.22`, `"near_fade_min": 0.05`, `"near_fade_span": 0.15`, and subtle initial camera yaw (`-4° → +6°`, `dist: 3.18 → 1.24`) so centered swash lyrics sit 100% unobstructed inside the portal opening from frame 1.
- **Zero-Pinch `C¹` PCHIP Camera + `4×/8×/12×` Adaptive Shutter:** Spread `camera_keys` smoothly across each segment (never pin keyframes tightly on adjacent 30 ms frames) so `gpu.py` accumulates silky `4×/8×/12×` Float16 shutter samples with zero ghosting (`mean_jerk_30fps_full <= 2.40`).

## 3. Glow-in-the-Dark Halation, Mood Shifts & `1.0 - RGB` Inversions (`optics.frag`)
- **Context-Aware Dual-Tier Halation:** `gpu.py` blurs glyphs through two separable 5-tap Gaussian passes (`1/4` near + `1/12` far). `optics.frag` automatically boosts bloom to `1.18×` in empty darkroom voids (`hasPlate == 0`) for rich glow-in-the-dark presence while dialing back to `0.86×` over real footage (`hasPlate == 1`) for crisp legibility.
- **Chapter Mood Warmth:** Shift `"warmth"` per segment (`0.0` classic cyan-mint `#7CE6F5`, `+0.64` warm champagne-rose for emotional highlights like `"Doors"`, `-0.26..-0.28` icy winter cyan for climaxes/codas).
- **True Complementary Negative Inversions (`1.0 - RGB`):** Setting `inversions[]` (`mode: 1..6`) flips obsidian darkroom stock to luminous off-white and cyan halation naturally into **warm peach-salmon bleed**. Keep `dur_s` crisp (`0.034–0.075 s`).

## 4. Real-Cinema Grading (`plate == 99`) & Cross-Segment 35mm Film Burns
- **Panchromatic Film Curve:** `plate.frag` converts real RGB footage using panchromatic weights, gentle S-curve shadow separation, and silver-cyan (`clip_tint_hex`) or neutral eye-slate (`eye_tint_hex`, `use_eye_tint: true`) toning with seamless ping-pong looping (`period = (total - 1) * 2`).
- **Cross-Segment 35mm Film Burns (`exit_burn`):** Place `peak_s` exactly on the seam timestamp between a Void 3D act and a Footage 2D act (`start_s = seam - 0.30`, `peak_s = seam`, `end_s = seam + 0.30`); `score.py` evaluates burns continuously across both adjacent segments so emulsion light melts one world directly into the next with zero hard cuts.

## 5. Calligraphic Swash & Negative-Space Legibility Guardrails
- **Capital-Only Focal Swashes:** Apply `swash_indices[]` to 1–2 focal capitals per phrase (`Pain`, `kiLLing`, `BaLLroom`, `Doors`, `LoneLy`, `DeCeMBer`). Avoid wispy lowercase swashes on 2D footage prints (`tonight`, `floor`) to keep readability effortless on mobile screens.
- **Negative-Space Bounding:** Always set `max_w_frac` (`0.30–0.48`) on `editorial_2d_print` lines so dark-wall prints (such as a narrow corridor wall) never spill onto bright floor tiles or central subjects.

## 6. Direct GPU YUV420P Pack, Audio Headroom & QA Gates
- **GPU BT.709 Packer (`PACK`):** Converts final sRGB directly to limited-range (`tv`) BT.709 YUV420P on GPU and pipes raw planar bytes to FFmpeg (`--encoder x264 --crf 19`, `-fps_mode cfr`, explicit `bt709/bt709/bt709` tags).
- **Iterative Post-Encode AAC Peak Calibration (`render.py:master_audio`):** Binary-searches gain so actual decoded AAC stereo float32 and `video_qa.py` mono-downmix peaks land inside `-3.5 dB .. -1.5 dB` (target `-2.5 dB`) with exact sample trimming (`0.0 ms` drift).
- **Hard Automated QA Gates (`qa_tools.py --mode 3d_onetake` + `video_qa.py`):**
  - Even resolution (`1440×1080` default) · `60/1` CFR · `yuv420p` · `bt709 × 3` (`tv`)
  - Audio: AAC `44.1 kHz` stereo · `drift_ms <= 15.0 ms` · `audio_peak_db` in `[-3.5, -1.5] dB` · `video_qa.py failed == []`
  - Exposure & Flow: `mean_luma` in `[30.0, 68.0]` · `min_luma >= 10.5` & `dark_lt10_frames == 0` · `subject_pct_active_gt0_8 >= 55.0%` · `mean_jerk_30fps_full <= 2.40` · `near_static_10fps_pct <= 1.0%`
  - Visual Proof: Always inspect `preview_hero.jpg`, `qa_sheet_2fps.jpg`, and all 3 `qa_strip_10fps_*.jpg` strips before finishing.
