<!-- [Modified by Gemini - 2026-12-05] Gainmotion Skill #11 (noir-halation-lyric) — Self-Contained Darkroom Optics & Motion Physics Cheatsheet -->
# Darkroom Optics & Motion Physics Cheatsheet (`noir-halation-lyric`)

## 1. Darkroom Aesthetic Law (Controlled Stillness vs. Kinetic Snap)
Unlike continuous zero-pause 3D camera-orbit engines (`#06`, `#10`), **35mm Darkroom Noir Halation** derives its visual power from **sharp editorial contrast**:
- **80%+ tripod-steady darkroom calm (`pct_slow_flow < 1.5` in `50%–88%`):** Letters breathe smoothly on a matte-obsidian `#0D0E10` negative field with subtle organic silver-halide stock noise (`grain_amount: 0.022–0.024`) and slow micro-push (`1.00× → 1.045×`), punctuated by razor-sharp kinetic bursts (`whip_pan`, `projector_roll`, `split_glide`, `exit_burn`, `step_push`, and 2-frame complementary inversions).
- **Zero Gratuitous Camera Shake:** Never inject high-frequency jitter onto darkroom typography. Only slow organic 35mm projector gate weave (`gate_weave <= 0.65`, `< 1.2 px` drift) is permitted during film-gate sequences (`projector_roll`, `darkroom_interlude`, `silver_coda`).
- **Protected Black Floor (`min_luma >= 10.5`, `dark_lt10_frames == 0`):** Even during `dark_breath` or `silver_coda` tail fade-outs, `optics.frag` maintains subtle darkroom silver density (`#0D0E10` + ambient stock grain + soft coda floor) so frames never crush into dead digital `#000000` black.

## 2. Real-Cinema Darkroom Grading (`plate == 99` in `plate.frag`)
- **Use Real Footage & Real Photography First:** For production reels, bind real moving cinema clips (`.mp4`/`.webm`) and real photography (`.jpg`/`.png`) via `footage_path` rather than relying on synthetic drawings.
- **Panchromatic Film Curve:** `plate.frag` converts real RGB footage using panchromatic weights, applies gentle S-curve darkroom shadow separation + highlight roll-off, maps into silver-cyan (`clip_tint_hex`, e.g. `#566E76`) or neutral monochrome eye-slate (`eye_tint_hex`, e.g. `#B2B2B8` via `use_eye_tint: true`), and modulates subtly with `warmth` (`-1.0` winter slate → `0.0` classic cyan → `+1.0` rose-champagne ember).
- **Framing & Exposure Controls:** Tune per-clip `footage_crop: [cx, cy, zoom]`, `footage_offset_s`, `footage_speed`, and `footage_gain` (`0.60–1.35`) so every shot frames eyes/silhouettes cleanly behind centered typography without fighting text legibility.
- **Seamless Ping-Pong Loop:** `gpu.py:external()` mirrors frame indices smoothly (`period = (total - 1) * 2`) so short cinema B-roll clips never hard-jump when held longer than their raw duration.

## 3. Complementary Halation & 6-Mode Optical Inversion (`optics.frag`)
- **Dual-Tier Separable Halation:** `gpu.py` blurs the glyph FBO through two separable 5-tap Gaussian passes (`1/4` resolution near radius `0.0039·H` + `1/12` resolution far radius `0.0135·H`), tinted by `halation_hex` (`#7ADCF0` or `#7DE3CC`) and composited over `#0D0E10` with warm-white `#FDFCFA` ink.
- **Authentic Negative-Print Flip (`1.0 - RGB`):** Setting `inverse` (`1` full frame, `2` left half, `3` right half, `4` top half, `5` bottom half, `6` radial iris) performs true darkroom negative inversion — flipping `#0D0E10` obsidian to luminous off-white paper and cyan-mint `#7ADCF0` halation naturally into **warm peach-salmon complementary bleed**!
- **Split-Invert Micro-Timing:** Keep `flash_white_s` and `invert_s` crisp (`0.034 s` = 2 frames @ 60 fps, up to `0.085 s` = 5 frames for climax hits); longer holds lose their film-flash snap.

## 4. 2D Directional Motion Blur & 35mm Film Burn
- **Horizontal Whip-Pan (`whip_pan`) & Vertical Projector Roll (`projector_roll`):** `optics.frag` evaluates multi-tap directional blur along `blurVec = (blur_x, blur_y)` paired with seamless UV wrapping (`wrapText: 1` horizontal, `2` vertical) so words streak cleanly across the frame boundary with authentic film-gate drag.
- **35mm Organic Film Burn (`exit_burn`):** Any segment can close with an organic directional emulsion burn (`right_to_left` or `left_to_right`, `0.38–0.50 s` total with `peak_s` mid-way) tinted by `burn_warm_hex` (`#CEB6A9`) to weld two typographic acts together seamlessly.

## 5. Typography Fit & Margin Guardrails
- **Stacked Waterfall Zoom Ceiling:** Keep `stacked_waterfall` `zoom_end <= 1.38` and long-line `size_rel <= 0.114` so wide 2-word lines (e.g. `"it's kiLLing"`) stay comfortably inside `4%` horizontal margins at peak zoom.
- **Auto-Fit Wide Lines:** Extended segments (`duet_echo`, `crescendo_strobe`) apply `max_w_frac` (`0.82–0.92`) automatically, while `scattered_finale` caps `climax_invert` punch zoom at `0.94 * width / widest`.
- **Calligraphic Swash Discipline:** Place `swash_indices[]` on 1–2 focal letters per phrase (typically initial capital or interior double-letter peak such as `kiLLing`, `BaLLroom`, `reMemBer`, `DeCeMBer`) — over-swashing every letter reduces legibility.

## 6. Direct GPU YUV420P Pack, Audio Headroom & QA Gates
- **GPU BT.709 Packer (`PACK`):** Converts final sRGB output directly to limited-range (`tv`) BT.709 YUV420P on GPU and pipes raw planar bytes to FFmpeg (`--encoder auto|x264|amf`, default `--crf 18`, `-fps_mode cfr`, explicit `bt709/bt709/bt709` tags).
- **Iterative Post-Encode AAC Peak Calibration (`render.py:master_audio`):** Encodes AAC `192k 44.1 kHz` stereo, decodes BOTH stereo float32 and `22.05 kHz` mono int16 (matching `video_qa.py`), and binary-searches gain so the actual decoded AAC peak lands squarely inside `-3.5 dB .. -1.5 dB` (target `-2.5 dB`) with exact sample trimming (`0.0 ms` drift).
- **Hard Automated QA Gates (`qa_tools.py` + `video_qa.py`):**
  - Resolution: even integers (`1440×1080` default 4:3) · `60/1` CFR · `yuv420p` · `bt709 × 3` (`tv` range)
  - Audio: AAC `44.1 kHz` stereo · `drift_ms <= 15.0 ms` · `audio_peak_db` in `[-3.5, -1.5] dB` · `video_qa.py failed == []`
  - Darkroom Exposure & Motion: `mean_luma` in `[30.0, 68.0]` · `min_luma >= 10.5` & `dark_lt10_frames == 0` · `pct_slow_flow_lt1_5` in `[50.0%, 88.0%]` · `mean_jerk_30fps_full <= 2.60` · `near_static_10fps_pct <= 3.0%`
  - Visual Proof: Always inspect `preview_hero.jpg`, `qa_sheet_2fps.jpg`, and all 3 `qa_strip_10fps_*.jpg` strips before finishing.
