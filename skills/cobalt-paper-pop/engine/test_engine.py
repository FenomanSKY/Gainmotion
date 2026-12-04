#!/usr/bin/env python3
# [Modified by Gemini - 2026-12-04] Self-contained regression & genericity test suite for Gainmotion Skill #07 (cobalt-paper-pop)
"""Self-contained regression & genericity test suite for Gainmotion Skill #07 (cobalt-paper-pop).

Zero external media assets required. Verifies:
  1. Cross-OS font discovery across all 5 typography roles
  2. JSON validity & schema integrity of bundled starter manifests (songs/*.json)
  3. End-to-end 5-act GPU CLI render covering real portrait photo, procedural cobalt fallback, and template slot modes
  4. Broadcast ffprobe contract (1088x1344, 60/1 CFR, yuv420p, full BT.709, AAC 44.1 kHz stereo, <= 25 ms drift)
  5. Automated video_qa.py continuity pass (failed: [])
  6. 30 fps optical flow, zero dark/clipped frames, full-bleed right edge, and locked cobalt hue
"""

from __future__ import annotations

import json
import math
import re
import subprocess
import sys
import tempfile
import wave
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

_THIS_DIR = Path(__file__).resolve().parent
if str(_THIS_DIR) not in sys.path:
    sys.path.insert(0, str(_THIS_DIR))

from fonts import discover_all_roles
from qa_tools import measure_30fps_metrics, probe_video, run_video_qa


def _write_synthetic_wav(wav_path: Path, duration_s: float = 4.5, sr: int = 44100):
    """Generate clean stereo pop-chord pulse audio (~ -3 dB peak, zero silence)."""
    n = int(round(duration_s * sr))
    t = np.linspace(0.0, duration_s, n, endpoint=False, dtype=np.float64)
    beat = 0.72 + 0.28 * np.sin(2.0 * math.pi * (128.0 / 60.0) * t)
    sig_l = beat * (
        0.38 * np.sin(2.0 * math.pi * 261.63 * t)
        + 0.28 * np.sin(2.0 * math.pi * 329.63 * t)
        + 0.22 * np.sin(2.0 * math.pi * 392.00 * t)
        + 0.12 * np.sin(2.0 * math.pi * 523.25 * t)
    )
    sig_r = beat * (
        0.36 * np.sin(2.0 * math.pi * 261.63 * t + 0.15)
        + 0.29 * np.sin(2.0 * math.pi * 329.63 * t + 0.30)
        + 0.23 * np.sin(2.0 * math.pi * 392.00 * t + 0.45)
        + 0.12 * np.sin(2.0 * math.pi * 659.25 * t)
    )
    peak = max(float(np.max(np.abs(sig_l))), float(np.max(np.abs(sig_r))), 1e-6)
    scale = 0.70 / peak
    stereo = np.stack([sig_l * scale, sig_r * scale], axis=1)
    pcm16 = np.clip(np.round(stereo * 32767.0), -32768, 32767).astype(np.int16)
    with wave.open(str(wav_path), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(pcm16.tobytes())


def _write_synthetic_photo(img_path: Path):
    """Create a rich non-square portrait test photo (900x1200) to verify full-bleed cover cropping."""
    w, h = 900, 1200
    yy = np.linspace(0.0, 1.0, h, dtype=np.float32)[:, None]
    xx = np.linspace(0.0, 1.0, w, dtype=np.float32)[None, :]
    r = np.clip(235 - 120 * yy + 30 * xx, 0, 255)
    g = np.clip(140 + 70 * xx - 50 * yy, 0, 255)
    b = np.clip(175 + 75 * yy + 0.0 * xx, 0, 255)
    arr = np.stack([r, g, b], axis=-1).astype(np.uint8)
    im = Image.fromarray(arr, mode="RGB")
    draw = ImageDraw.Draw(im)
    draw.ellipse([260, 220, 640, 600], fill=(255, 225, 195), outline=(90, 60, 80), width=6)
    draw.rectangle([200, 620, 700, 1180], fill=(70, 95, 220), outline=(255, 255, 255), width=6)
    im.save(img_path, quality=94)


def _check_bundled_manifests():
    songs_dir = _THIS_DIR / "songs"
    expected_acts = {
        "spotify_iris_card",
        "kinetic_ribbon_band",
        "polaroid_3d_gallery",
        "spline_ribbon_glitch_word",
        "giant_dual_pan_invert",
    }
    json_files = sorted(songs_dir.glob("*.json"))
    assert len(json_files) >= 2, f"Expected starter + showcase manifests in {songs_dir}"
    for jf in json_files:
        data = json.loads(jf.read_text(encoding="utf-8"))
        act_types = {a.get("type") for a in data.get("acts", [])}
        assert expected_acts.issubset(act_types), f"{jf.name} missing acts: {expected_acts - act_types}"
        raw = jf.read_text(encoding="utf-8")
        assert not re.search(r'"[A-Za-z]:[/\\]|"/Users/|"/home/', raw), (
            f"Hardcoded absolute local path found in {jf.name}"
        )


def run_tests():
    # 1. Font discovery & bundled manifest checks
    roles = discover_all_roles()
    assert len(roles) == 5, f"Expected 5 font roles, got {roles}"
    _check_bundled_manifests()

    # 2. Full 5-act synthetic CLI render test (relative paths!)
    with tempfile.TemporaryDirectory(prefix="cobalt_paper_pop_test_") as tmp:
        td = Path(tmp)
        photos_dir = td / "photos"
        photos_dir.mkdir(parents=True, exist_ok=True)
        wav_path = td / "synth_track.wav"
        photo_path = photos_dir / "portrait_01.jpg"
        manifest_path = td / "synth_manifest.json"
        out_mp4 = td / "synth_out.mp4"
        previews_dir = td / "previews"

        _write_synthetic_wav(wav_path, duration_s=4.5)
        _write_synthetic_photo(photo_path)

        manifest = {
            "schema_version": "1.0",
            "project_id": "synthetic_cobalt_paper_pop_test",
            "title": "Neon Paper Pulse",
            "artist": "Synth Studio Collective",
            "audio_path": "./synth_track.wav",
            "duration_s": 4.5,
            "fps": 60,
            "width": 1088,
            "height": 1344,
            "palette": {
                "paper_center": "#FFFFFF",
                "paper_edge": "#F1F1F1",
                "paper_corner": "#DFDFDF",
                "cobalt_light": "#717CE7",
                "cobalt_primary": "#4956E2",
                "cobalt_deep": "#3240D7",
                "charcoal": "#353639",
                "charcoal_dark": "#262729",
                "white": "#FFFFFF",
                "polaroid_frame": "#E5E8EE",
                "polaroid_border": "#4A4C54",
                "polaroid_slot_bg": "#3A3A3A",
            },
            "acts": [
                {
                    "id": "s_act1",
                    "type": "spotify_iris_card",
                    "start_s": 0.0,
                    "end_s": 1.15,
                    "iris_open_start_s": 0.05,
                    "iris_open_end_s": 0.35,
                    "iris_close_start_s": 0.92,
                    "iris_close_end_s": 1.15,
                    "header_title": "Neon Paper Pulse",
                    "header_artist": "Synth Studio Collective",
                    "active_line_index": 0,
                    "lines": [
                        "Bright morning light across the glass",
                        "moving fast without a pause tonight",
                        "colors snapping clean in frame",
                        "every word lands right on time",
                    ],
                    "camera_waypoints": [
                        {"t": 0.00, "x": -0.30, "y": -0.08, "zoom": 1.65, "roll_deg": -6.0, "pitch_deg": 11.0},
                        {"t": 0.55, "x": 0.22, "y": 0.00, "zoom": 1.45, "roll_deg": 5.0, "pitch_deg": 9.0},
                        {"t": 1.15, "x": -0.08, "y": 0.08, "zoom": 1.04, "roll_deg": 0.0, "pitch_deg": 4.0},
                    ],
                },
                {
                    "id": "s_act2",
                    "type": "kinetic_ribbon_band",
                    "start_s": 1.15,
                    "end_s": 1.95,
                    "word": "VELOCITY",
                    "script_overlay": "rising",
                    "band_open_s": 1.15,
                    "band_open_end_s": 1.28,
                    "letter_flash_start_s": 1.17,
                    "letter_flash_end_s": 1.55,
                    "helix_start_s": 1.58,
                    "helix_end_s": 1.74,
                    "script_start_s": 1.62,
                    "slit_close_start_s": 1.84,
                    "slit_close_end_s": 1.95,
                },
                {
                    "id": "s_act3",
                    "type": "polaroid_3d_gallery",
                    "start_s": 1.95,
                    "end_s": 2.95,
                    "polaroid_mode": "photo",
                    "cards": [
                        {
                            "id": "sp1",
                            "label": "BRIGHT",
                            "start_s": 1.95,
                            "end_s": 2.45,
                            "world_pos": [0.0, 0.0, 0.0],
                            "tilt_deg": 9.0,
                            "scale": 1.0,
                            "media_path": "./photos/portrait_01.jpg",
                            "echo_pulse": True,
                        },
                        {
                            "id": "sp2",
                            "label": "FALLBACK",
                            "start_s": 2.45,
                            "end_s": 2.95,
                            "zoom_out_showcase_start_s": 2.40,
                            "zoom_out_showcase_end_s": 2.62,
                            "world_pos": [1.35, -0.18, -0.22],
                            "tilt_deg": -11.0,
                            "scale": 1.08,
                            "media_path": None,
                            "echo_pulse": True,
                        },
                    ],
                },
                {
                    "id": "s_act4",
                    "type": "spline_ribbon_glitch_word",
                    "start_s": 2.83,
                    "end_s": 3.55,
                    "ribbon_start_s": 2.83,
                    "ribbon_end_s": 3.25,
                    "word": "SPARK",
                    "bg_outline_word": "ELECTRIC",
                    "script_overlay": "motion",
                    "flicker_start_s": 2.95,
                    "flicker_lock_s": 3.28,
                    "script_start_s": 3.10,
                    "whip_out_start_s": 3.45,
                    "whip_out_end_s": 3.55,
                },
                {
                    "id": "s_act5",
                    "type": "giant_dual_pan_invert",
                    "start_s": 3.55,
                    "end_s": 4.50,
                    "top_line": "ZERO PAUSE FLOW",
                    "bottom_line": "PURE COBALT MOTION",
                    "whip_in_end_s": 3.68,
                    "pass1_pause_s": 3.82,
                    "pass1_right_end_s": 4.00,
                    "rewind_start_s": 4.00,
                    "rewind_end_s": 4.18,
                    "blue_bar_wipe_start_s": 4.02,
                    "blue_bar_wipe_end_s": 4.16,
                    "pass2_hold_end_s": 4.24,
                    "pass2_exit_start_s": 4.40,
                    "pass2_exit_end_s": 4.50,
                },
            ],
        }
        manifest_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")

        cmd = [
            sys.executable, "-I", "-B", "-X", "utf8",
            str(_THIS_DIR / "render.py"),
            "--manifest", str(manifest_path),
            "--output", str(out_mp4),
            "--previews", str(previews_dir),
            "--subframes", "4",
        ]
        res = subprocess.run(cmd, capture_output=True, text=True)
        assert res.returncode == 0, f"render.py failed:\nSTDOUT:\n{res.stdout}\nSTDERR:\n{res.stderr}"
        assert out_mp4.is_file() and out_mp4.stat().st_size > 100_000, "Output MP4 missing or too small"
        prev_imgs = list(previews_dir.glob("*.jpg"))
        assert len(prev_imgs) >= 6, f"Expected >=6 preview stills, got {len(prev_imgs)}"

        p = probe_video(out_mp4)
        assert (p["width"], p["height"]) == (1088, 1344), f"Wrong resolution: {p}"
        assert p["r_frame_rate"] == "60/1" and p["avg_frame_rate"] == "60/1", f"Not 60/1 CFR: {p}"
        assert p["nb_frames"] == 270, f"Expected 270 frames for 4.5s@60fps, got {p['nb_frames']}"
        assert p["pix_fmt"] == "yuv420p", f"Wrong pix_fmt: {p}"
        assert (p["color_space"], p["color_primaries"], p["color_transfer"]) == ("bt709", "bt709", "bt709"), f"Not BT.709: {p}"
        assert p["audio_codec"] == "aac" and p["audio_sample_rate"] == 44100 and p["audio_channels"] == 2, f"Bad audio: {p}"
        assert p["av_drift_ms"] <= 25.0, f"Excessive A/V drift: {p['av_drift_ms']} ms"

        qa = run_video_qa(out_mp4)
        assert qa.get("failed", qa.get("gagal", [])) == [], f"video_qa failed: {qa}"

        m = measure_30fps_metrics(out_mp4)
        assert m["dark_lt10_frames"] == 0, f"Unexpected dark frames: {m}"
        assert m["white_gt242_frames"] == 0, f"Overexposed white paper frames: {m}"
        assert m["right_edge_min_luma"] > 45.0, f"Black right-edge strip detected: {m['right_edge_min_luma']}"
        assert m["flow_p50"] >= 3.5, f"Motion too static: flow_p50={m['flow_p50']}"
        assert m["near_static_10fps_center_lt0_15_pct"] <= 5.0, f"Static center frames: {m}"
        assert 225.0 <= m["blue_hue_deg_med"] <= 245.0, f"Blue hue drifted: {m['blue_hue_deg_med']}"

        print(json.dumps({
            "ffprobe": {k: p[k] for k in ("width", "height", "r_frame_rate", "nb_frames", "color_space", "audio_codec", "av_drift_ms", "size_mb")},
            "video_qa_failed": qa.get("failed", []),
            "metrics_30fps": {k: m[k] for k in ("mean_luma", "dark_lt10_frames", "right_edge_min_luma", "pct_slow_flow_lt1_5", "flow_p50", "full_mean_jerk_30fps", "blue_hue_deg_med")},
            "previews_count": len(prev_imgs),
        }, indent=2))
        print("ALL COBALT-PAPER-POP ENGINE TESTS PASSED!")


if __name__ == "__main__":
    run_tests()
