# [Modified by Gemini - 2026-12-04] Standalone unit & genericity test suite for Poetic One-Take Cinema Lyric Engine (21 worlds).
"""Verify Poetic One-Take Cinema Lyric Engine works generically across arbitrary manifests and all 21 worlds."""
import json
import os
import sys
import tempfile
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

from engine.poetic_bg_extended import ExtendedPoeticWorlds
from engine.poetic_renderer import PoeticLyricRenderer
from engine.schema import load_poetic_manifest


def run_tests() -> None:
    print("[1/5] Testing synthetic 2.0s poetic manifest compilation & rendering...")
    synthetic = {
        "title": "Winter Letter",
        "artist": "Test Ensemble",
        "duration": 2.0,
        "fps": 60,
        "width": 540,
        "height": 960,
        "epigraph": "A Distant Glow",
        "epigraph_end": 1.2,
        "layout": {"font_size": 48, "supersample": 2.0},
        "lines": [
            {
                "start": 0.1,
                "end": 1.1,
                "hold_until": 1.2,
                "reflection": True,
                "words": [
                    {"text": "Soft", "start": 0.1, "end": 0.4, "role": "base"},
                    {"text": "winter", "start": 0.4, "end": 0.8, "role": "emphasis", "italic": True},
                    {"text": "light.", "start": 0.8, "end": 1.1, "role": "whisper", "italic": True},
                ],
            },
            {
                "start": 1.2,
                "end": 1.9,
                "hold_until": 2.0,
                "is_finale": True,
                "words": [
                    {"text": "Still", "start": 1.2, "end": 1.5, "role": "base"},
                    {"text": "apart.", "start": 1.5, "end": 1.9, "role": "heartache", "italic": True},
                ],
            },
        ],
        "bg_scenes": [
            {"type": "iron_gate_lovers", "start": 0.0, "end": 1.3, "fade_in": 0.2, "fade_out": 0.3},
            {"type": "estate_christmas_courtyard", "start": 1.0, "end": 2.0, "fade_in": 0.3, "fade_out": 0.1},
            {"type": "winter_snowfall", "start": 0.0, "end": 2.0, "fade_in": 0.2, "fade_out": 0.1},
        ],
    }

    with tempfile.TemporaryDirectory(prefix="poetic_test_") as td:
        mp = Path(td) / "synthetic.json"
        mp.write_text(json.dumps(synthetic), encoding="utf-8")
        manifest = load_poetic_manifest(str(mp))
        assert Path(manifest.font_regular).is_file()
        assert Path(manifest.font_italic).is_file()

        renderer = PoeticLyricRenderer(manifest)
        f_a = renderer.render_frame(30)
        f_b = renderer.render_frame(45)
        f_c = renderer.render_frame(95)
        assert f_a.shape == (960, 540, 3) and f_a.dtype == np.uint8
        assert float(f_a.max()) > 120.0, "Rendered poetic frame too dark!"
        assert float(np.mean(np.abs(f_b.astype(np.float32) - f_a.astype(np.float32)))) > 0.2, "Frames look static!"
        assert float(f_c.max()) > 120.0

    print("[2/5] Verifying starter template_song.json manifest...")
    tpl_path = ROOT / "songs" / "template_song.json"
    tpl = load_poetic_manifest(str(tpl_path))
    assert len(tpl.lines) == 3 and len(tpl.bg_scenes) >= 3
    r_tpl = PoeticLyricRenderer(tpl)
    f_tpl = r_tpl.render_frame(120)
    assert f_tpl.shape == (1920, 1080, 3) and float(f_tpl.max()) > 100.0

    print("[3/5] Verifying Merry Christmas showcase manifest & 52-word integrity...")
    mc_path = ROOT / "songs" / "merry_christmas_poetic.json"
    mc = load_poetic_manifest(str(mc_path))
    total_words = sum(len(ln.words) for ln in mc.lines)
    assert total_words == 52, f"Expected 52 words, got {total_words}"
    assert Path(mc.audio_path).is_file(), f"Missing audio source: {mc.audio_path}"
    assert len(mc.rms) > 1000, f"Expected 60fps RMS, got {len(mc.rms)}"

    print("[4/5] Verifying continuous one-take camera momentum...")
    r_mc = PoeticLyricRenderer(mc)
    xs = [p.cx for p in r_mc.camera.poses]
    ys = [p.cy for p in r_mc.camera.poses]
    deltas = [abs(xs[i + 1] - xs[i]) + abs(ys[i + 1] - ys[i]) for i in range(len(xs) - 1)]
    assert min(deltas) > 0.01, f"Camera stalled: min delta={min(deltas)}"
    print(f"      Camera motion verified across {len(xs)} frames (min_delta={min(deltas):.4f}, max_delta={max(deltas):.2f}).")

    print("[5/5] Verifying all 13 extended lyric-reactive A24 worlds (poetic_bg_extended.py)...")
    ext_types = sorted(ExtendedPoeticWorlds.SUPPORTED_TYPES)
    assert len(ext_types) == 13, f"Expected 13 extended worlds, got {len(ext_types)}"
    ext_scenes = [
        {"type": st, "start": i * 0.5, "end": (i + 1) * 0.5 + 0.1, "fade_in": 0.1, "fade_out": 0.1}
        for i, st in enumerate(ext_types)
    ]
    ext_manifest_dict = {
        "title": "Horizon Test",
        "artist": "Test Ensemble",
        "duration": len(ext_types) * 0.5 + 0.2,
        "fps": 30,
        "width": 540,
        "height": 960,
        "layout": {"font_size": 44, "supersample": 1.8},
        "lines": [
            {
                "start": 0.1,
                "end": len(ext_types) * 0.5,
                "hold_until": len(ext_types) * 0.5 + 0.2,
                "is_finale": True,
                "words": [
                    {"text": "Every", "start": 0.1, "end": 2.0, "role": "base"},
                    {"text": "world", "start": 2.0, "end": 4.0, "role": "emphasis", "italic": True},
                    {"text": "shines.", "start": 4.0, "end": len(ext_types) * 0.5, "role": "whisper", "italic": True},
                ],
            }
        ],
        "bg_scenes": ext_scenes,
    }
    with tempfile.TemporaryDirectory(prefix="poetic_ext_test_") as td:
        mp = Path(td) / "ext.json"
        mp.write_text(json.dumps(ext_manifest_dict), encoding="utf-8")
        ext_m = load_poetic_manifest(str(mp))
        r_ext = PoeticLyricRenderer(ext_m)
        for i, st in enumerate(ext_types):
            fi = int(round((i * 0.5 + 0.25) * ext_m.fps))
            frame = r_ext.render_frame(fi)
            assert frame.shape == (960, 540, 3) and frame.dtype == np.uint8
            assert float(frame.max()) > 90.0, f"Extended world '{st}' rendered too dark!"
    print(f"      All {len(ext_types)} extended lyric-reactive worlds rendered cleanly.")
    print("ALL POETIC ENGINE TESTS PASSED!")


if __name__ == "__main__":
    run_tests()
