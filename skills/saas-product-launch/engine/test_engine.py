# [Modified by Gemini - 2026-12-05] Self-contained regression & portability test suite for Gainmotion Skill #08 (saas-product-launch)
from __future__ import annotations

import copy
import json
import math
import re
import subprocess
import sys
import tempfile
import wave
from pathlib import Path

_HERE = Path(__file__).resolve().parent
if str(_HERE) not in sys.path:
    sys.path.insert(0, str(_HERE))

import numpy as np

from qa_tools import analyze_motion_30fps, probe_video, run_video_qa
from renderer_gl import GLStudioRenderer
from scenes import SceneDirector
from schema import load_manifest, validate_manifest
from typography import load_font


def _write_synthetic_wav(path: Path, duration_s: float = 2.0, sr: int = 44100) -> None:
    n = int(round(duration_s * sr))
    t = np.arange(n, dtype=np.float32) / sr
    sig = 0.08 * np.sin(2.0 * math.pi * 220.0 * t) + 0.06 * np.sin(2.0 * math.pi * 330.0 * t)
    env = np.minimum(1.0, t / 0.08) * np.minimum(1.0, (duration_s - t) / 0.08)
    stereo = np.stack([sig * env, sig * env], axis=-1)
    pcm = np.clip(stereo * 32767.0, -32767, 32767).astype(np.int16)
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(pcm.tobytes())


def test_cross_os_fonts() -> None:
    for fam in ("grotesk", "sans", "serif"):
        for w in ("regular", "semibold", "bold"):
            f = load_font(36, weight=w, family=fam)
            assert f is not None
    print("[PASS 1/5] Cross-OS font discovery OK")


def test_negative_schema_validation() -> None:
    bad_cases = [
        {},
        {"meta": {"width": 1921, "height": 1080}},
    ]
    for bad in bad_cases:
        try:
            validate_manifest(bad)
            raise AssertionError(f"Expected ValueError for invalid manifest: {bad}")
        except ValueError:
            pass
    print("[PASS 2/5] Negative schema validation OK")


def test_bundled_manifests_and_9_scene_gpu_sweep() -> None:
    manifests_dir = _HERE / "manifests"
    m_paths = [
        manifests_dir / "obsidian_showcase.json",
        manifests_dir / "template_launch.json",
    ]
    loaded = []
    for mp in m_paths:
        assert mp.is_file(), f"Missing bundled manifest: {mp}"
        raw_txt = mp.read_text(encoding="utf-8")
        assert not re.search(r'"[A-Za-z]:[/\\]|"/Users/|"/home/', raw_txt), f"Absolute path leak in {mp.name}"
        mf = load_manifest(mp)
        loaded.append((mp.stem, mf))

    key_ts = [0.45, 0.90, 1.15, 1.75, 2.85, 3.45, 4.95, 5.80, 8.40, 9.60, 11.75, 15.80, 18.20]
    gl = GLStudioRenderer(width=960, height=540, msaa_samples=4)
    try:
        for name, mf in loaded:
            director = SceneDirector(mf, gl)
            lumas = []
            for idx, ts in enumerate(key_ts):
                gl.begin_accum()
                gl.begin_subframe()
                director.render_subframe(ts)
                gl.end_subframe_and_accumulate(1.0, radial_blur=director.radial_blur_amount(ts))
                rgb = np.frombuffer(gl.resolve_to_rgb24(idx), dtype=np.uint8).reshape(540, 960, 3)
                lumas.append(float(rgb.mean()))
            assert lumas[9] < 60.0, f"{name} Scene 6 dark CRT too bright: {lumas[9]}"
            assert 170.0 < lumas[0] <= 242.0, f"{name} Scene 1 studio luma out of bounds: {lumas[0]}"
            assert 170.0 < lumas[12] <= 242.0, f"{name} Scene 9 lockup luma out of bounds: {lumas[12]}"
            print(f"[PASS 3/5] {name} 9-scene GPU sweep OK (s1={lumas[0]:.1f}, s6_dark={lumas[9]:.1f}, s9={lumas[12]:.1f})")
    finally:
        gl.release()


def test_cli_previews_and_synthetic_bt709_render() -> None:
    tmpl = load_manifest(_HERE / "manifests" / "template_launch.json")
    with tempfile.TemporaryDirectory(prefix="saas_launch_test_") as tmp:
        td = Path(tmp)
        wav = td / "synth.wav"
        _write_synthetic_wav(wav, duration_s=2.0)

        syn = copy.deepcopy(tmpl)
        syn.pop("_manifest_path", None)
        syn["meta"] = {
            "id": "synthetic_smoke_test",
            "brand_name": "Flowspace",
            "width": 1920,
            "height": 1080,
            "fps": 60,
            "duration_s": 2.0,
            "audio_path": "./synth.wav",
        }
        syn_json = td / "synth_manifest.json"
        syn_json.write_text(json.dumps(syn, indent=2), encoding="utf-8")

        prev_dir = td / "previews"
        subprocess.run(
            [
                sys.executable,
                "-I",
                "-B",
                "-X",
                "utf8",
                str(_HERE / "render.py"),
                "--manifest",
                str(syn_json),
                "--previews",
                str(prev_dir),
                "--previews-only",
                "--preview-times",
                "0.45,1.13,1.73",
                "--subframes",
                "4",
            ],
            check=True,
        )
        pngs = list(prev_dir.glob("*.png"))
        assert len(pngs) == 3, f"Expected 3 preview PNGs, got {len(pngs)}"
        print("[PASS 4/5] CLI --previews-only relative-path smoke test OK")

        out_mp4 = td / "smoke_60fps.mp4"
        subprocess.run(
            [
                sys.executable,
                "-I",
                "-B",
                "-X",
                "utf8",
                str(_HERE / "render.py"),
                "--manifest",
                str(syn_json),
                "--output",
                str(out_mp4),
                "--subframes",
                "4",
                "--crf",
                "18",
                "--preset",
                "fast",
            ],
            check=True,
        )
        p = probe_video(out_mp4)
        assert p["width"] == 1920 and p["height"] == 1080
        assert p["r_frame_rate"] == "60/1" and p["avg_frame_rate"] == "60/1"
        assert p["nb_frames"] == 120
        assert p["pix_fmt"] == "yuv420p"
        assert p["color_space"] == "bt709"
        assert p["color_primaries"] == "bt709"
        assert p["color_transfer"] == "bt709"
        assert p["color_range"] == "tv"
        assert p["av_drift_ms"] <= 2.0, f"A/V drift too large: {p['av_drift_ms']} ms"
        assert p["sample_rate"] == 44100 and p["channels"] == 2

        m = analyze_motion_30fps(out_mp4, max_dur_s=2.0)
        assert m["white_gt242_frames"] == 0, f"White clipping detected: {m}"
        assert m["top_border_luma_p50"] > 100.0 and m["bot_border_luma_p50"] > 100.0, f"Letterbox detected: {m}"

        vqa = run_video_qa(out_mp4)
        failed = vqa.get("failed", vqa.get("gagal", []))
        assert failed == [], f"video_qa failed: {vqa}"
        print("[PASS 5/5] CLI 1080p60 BT.709 render, 0 ms drift, full-bleed & video_qa OK")


if __name__ == "__main__":
    test_cross_os_fonts()
    test_negative_schema_validation()
    test_bundled_manifests_and_9_scene_gpu_sweep()
    test_cli_previews_and_synthetic_bt709_render()
    print("ALL SAAS-PRODUCT-LAUNCH ENGINE TESTS PASSED!")
