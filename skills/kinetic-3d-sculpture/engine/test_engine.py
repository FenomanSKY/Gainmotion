#!/usr/bin/env python3
# [Modified by Gemini - 2026-12-04] Gainmotion Skill #06 (kinetic-3d-sculpture) — Self-Contained Cross-OS Unit & Genericity Test Suite
"""End-to-end self-contained tests: cross-OS font discovery, preview sheet, synthetic second-song BT.709 render, and manifest validation."""
from fractions import Fraction
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import wave

_ENGINE_DIR = str(Path(__file__).resolve().parent)
if _ENGINE_DIR not in sys.path:
    sys.path.insert(0, _ENGINE_DIR)

import cv2
import numpy as np

from geometry import reveal_times
from scene import Scene, discover_bold_font, load_manifest


def test_font_discovery():
    font = discover_bold_font()
    assert font.is_file(), f"Discovered font does not exist: {font}"
    print(f"[1/3] PASS cross-OS bold font discovery -> {font.name}")


def test_synthetic_second_song_render():
    fps, nframes, sr = 30, 96, 44100
    with tempfile.TemporaryDirectory(prefix="kinetic3d-test-") as tmp:
        root = Path(tmp)
        t = np.arange(nframes * sr // fps) / sr
        score = (0.22 * np.sin(2 * np.pi * 196 * t) + 0.10 * np.sin(2 * np.pi * 293.66 * t)) * (
            0.7 + 0.3 * np.cos(2 * np.pi * 2 * t)
        )
        with wave.open(str(root / "tide.wav"), "wb") as wav:
            wav.setparams((1, 2, sr, 0, "NONE", "not compressed"))
            wav.writeframes(np.int16(score * 32767).tobytes())
        cfg = dict(
            duration=nframes / fps,
            fps=fps,
            resolution=[288, 512],
            audio="tide.wav",
            theme=dict(primary="#B7FFE1", accent="#FFB84B", dome="#294C47", dark="#08151C"),
            phrases=[
                dict(text="tidal glass", start=0.0, end=0.92),
                dict(
                    text="EMBER",
                    role="accent",
                    start=0.96,
                    end=1.78,
                    stack_echo=2,
                    rot_deg=[0, 45, -45],
                    pos=[1, 0.6, 0.4],
                    flare_burst=True,
                ),
                dict(
                    text="turns in silver",
                    start=1.82,
                    end=3.08,
                    words=[
                        dict(word="turns", start=1.82, end=2.2),
                        dict(word="in", start=2.2, end=2.45),
                        dict(word="silver", start=2.45, end=3.08),
                    ],
                ),
            ],
        )
        path, video, prev_dir = root / "score.json", root / "test.mp4", root / "previews"
        path.write_text(json.dumps(cfg), encoding="utf-8")

        scene = Scene(load_manifest(path))
        word = scene.planes[1]
        glyph_times = reveal_times(word)
        onset, end = word.data["start"], word.data["end"]
        assert 0.08 - 1e-8 <= onset - glyph_times[0][0] <= 0.16 + 1e-8
        assert 0.72 - 1e-8 <= (glyph_times[-1][0] - glyph_times[0][0]) / (end - onset) <= 0.84 + 1e-8
        assert 0.82 <= (sum(glyph_times[-1]) - onset) / (end - onset) <= 0.95
        eyes = np.array([scene.camera(i / fps)[2] for i in range(nframes)])
        assert np.linalg.norm(np.diff(eyes, axis=0), axis=1).min() > 1e-4

        subprocess.run(
            [
                sys.executable, "-I", "-B",
                str(Path(__file__).with_name("render.py")),
                "--manifest", str(path),
                "--previews", str(prev_dir),
                "--output", str(video),
            ],
            check=True,
        )
        assert (prev_dir / "preview_sheet.jpg").is_file(), "preview_sheet.jpg missing"

        streams = json.loads(
            subprocess.check_output(["ffprobe", "-v", "error", "-show_streams", "-of", "json", str(video)])
        )["streams"]
        v, a = streams
        assert (v["width"], v["height"], v["codec_name"], v["pix_fmt"]) == (288, 512, "h264", "yuv420p")
        assert all(v[key] == "bt709" for key in ["color_space", "color_primaries", "color_transfer"])
        assert int(v["nb_frames"]) == nframes and Fraction(v["avg_frame_rate"]) == fps
        assert a["codec_name"] == "aac" and a["sample_rate"] == "44100" and a["channels"] == 2
        durations = [Fraction(s["time_base"]) * s["duration_ts"] for s in streams]
        assert durations == [Fraction(nframes, fps)] * 2 and all(Fraction(s["start_time"]) == 0 for s in streams)

        cap = cv2.VideoCapture(str(video))
        frames = []
        while True:
            ok, img = cap.read()
            if not ok:
                break
            frames.append(cv2.resize(img, (72, 128), interpolation=cv2.INTER_AREA))
        cap.release()
        frames = np.array(frames, dtype=np.float32)
        diffs = np.abs(np.diff(frames, axis=0)).mean(axis=(1, 2, 3))
        assert len(frames) == nframes and np.mean(diffs > 0.22) > 0.92
        blue, green, red = frames.transpose(3, 0, 1, 2)
        assert np.count_nonzero((green > 180) & (green - red > 28) & (blue > 145)) > 150
        assert np.count_nonzero((red > 180) & (green > 100) & (red - blue > 65)) > 150
        print(
            f"[2/3] PASS synthetic portrait + previews, {nframes} active CFR frames, 6 exposures, BT.709, "
            f"A/V drift 0.0 ms, mean pixel delta {diffs.mean():.3f}"
        )


def test_bundled_manifests():
    songs_dir = Path(__file__).resolve().parent / "songs"
    checks = [
        ("template_song.json", False, "stacko"),
        ("somebody_to_you.json", True, "stacko"),
        ("somebody_to_you_stacko.json", True, "stacko"),
        ("somebody_to_you_open.json", True, "open"),
    ]
    for name, req_audio, expected_layout in checks:
        p = songs_dir / name
        assert p.is_file(), f"Missing bundled manifest: {p}"
        cfg = load_manifest(p, require_audio=req_audio)
        sc = Scene(cfg)
        assert sc.layout == expected_layout, f"Expected {expected_layout} layout in {name}, got {sc.layout}"
        assert len(sc.planes) >= 4, f"Expected >= 4 planes in {name}"
        if expected_layout == "stacko":
            # Verify strict 90-degree cube-group orthogonality and compact Stacko tower core
            for pl in sc.planes:
                assert np.allclose(pl.axes, np.round(pl.axes), atol=1e-6), f"Non-orthogonal Stacko plane in {name}"
            core_centers = np.array([pl.center for pl in sc.planes[:-2]])
            if len(core_centers):
                assert np.linalg.norm(core_centers, axis=1).max() < 4.0, f"Stacko tower spread too wide in {name}"
    print("[3/3] PASS all 4 bundled manifests (stacko 90-deg tower + open free-flow)")


def main():
    test_font_discovery()
    test_synthetic_second_song_render()
    test_bundled_manifests()
    print("ALL KINETIC-3D-SCULPTURE ENGINE TESTS PASSED!")


if __name__ == "__main__":
    main()
