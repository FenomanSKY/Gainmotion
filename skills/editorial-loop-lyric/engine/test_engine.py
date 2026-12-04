# [Modified by Gemini - 2026-12-05] Gainmotion Skill #09 (editorial-loop-lyric) — Self-Contained Automated Verification Suite
from __future__ import annotations

import json
import math
import re
import sys
import tempfile
import wave
from pathlib import Path

_ROOT = str(Path(__file__).resolve().parent)
if _ROOT not in sys.path:
    sys.path.insert(0, _ROOT)

import numpy as np

from auto_theme import CONCEPT_WORLDS, resolve_manifest_theme
from gl_core import GLRenderer
from procedural_assets import build_vortex_prop_variants
from qa_tools import probe_video, run_video_qa
from render import render_previews_only, render_video
from scenes import EditorialSceneEngine
from textures import discover_fonts


def _write_test_wav(path: Path, dur_s: float = 2.0, sr: int = 44100) -> None:
    n = int(round(dur_s * sr))
    t = np.arange(n, dtype=np.float32) / float(sr)
    sig = 0.28 * np.sin(2.0 * math.pi * 220.0 * t) + 0.14 * np.sin(2.0 * math.pi * 440.0 * t)
    pcm = np.clip(sig * 32767.0, -32767, 32767).astype(np.int16)
    stereo = np.stack([pcm, pcm], axis=1).reshape(-1)
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(stereo.tobytes())


def test_1_auto_theme_all_6_worlds() -> None:
    """Verify auto_theme.py detects all 6 distinct concept worlds from raw English lyrics with ZERO manual theme."""
    cases = [
        ("golden_romance_youth", "18", "So kiss me where I lay down my hands pressed to your cheeks playground love eighteen holding you"),
        ("haunted_noir_winter", "Merry Christmas", "haunted halls of your haunted home died slow runnin ticket carousel christmas"),
        ("celestial_midnight_dream", "Starlight", "stars moon sky midnight dream galaxy constellation orbit cosmos"),
        ("nostalgic_analog_memory", "Rewind", "remember memory rewind cassette tape vinyl radio sunset vintage photograph"),
        ("heartbreak_crimson_rain", "Rainy Goodbye", "cry tears broken rain goodbye alone lonely pain leaving scars fade"),
        ("neon_cyber_pulse", "Electric City", "city neon drive fast electric fire highway chase lights pulse thunder"),
    ]
    seen_corridors = set()
    seen_props = set()
    for expected_world, title, lyrics in cases:
        m = {
            "title": title,
            "theme_mode": "auto",
            "acts": [{"id": "a1", "type": "orbital_opener", "start": 0.0, "end": 2.0, "headline": title, "subline": lyrics}],
        }
        resolved, rep = resolve_manifest_theme(m)
        assert rep["detected_concept_world"] == expected_world, (
            f"Expected {expected_world} for '{title}', got {rep['detected_concept_world']} ({rep})"
        )
        th = resolved["theme"]
        seen_corridors.add(th["corridor_style"])
        seen_props.add(th["vortex_prop_style"])

    assert len(seen_corridors) == 6, f"Expected 6 distinct corridors, got {seen_corridors}"
    assert len(seen_props) == 6, f"Expected 6 distinct 3D prop styles, got {seen_props}"
    print(
        f"[PASS] Test 1: Auto-theme detected all 6 concept worlds -> "
        f"{len(seen_corridors)} distinct corridors & {len(seen_props)} distinct 3D props."
    )


def test_2_procedural_code_only_assets() -> None:
    """Verify all 6 concept worlds produce crisp 100% code-only 3D prop variants across 3 optical DoF levels."""
    fonts = discover_fonts()
    total_assets = 0
    for wid, spec in CONCEPT_WORLDS.items():
        variants = build_vortex_prop_variants(spec["theme"], fonts)
        assert len(variants) >= 1, f"No variants returned for {wid}"
        for sharp, mid, bokeh in variants:
            for asset in (sharp, mid, bokeh):
                assert asset.rgba.ndim == 3 and asset.rgba.shape[2] == 4
                assert int(asset.rgba[:, :, 3].max()) > 120, f"Empty prop alpha for {wid}"
                assert asset.width > 100 and asset.height > 100
                total_assets += 1
    print(f"[PASS] Test 2: Generated {total_assets} 100% code-only procedural 3D prop textures across all 6 worlds.")


def test_3_all_6_worlds_gpu_render_smoke() -> None:
    """Render Act 3A, Act 3B, and Act 6 frames on OpenGL 3.3 GPU for ALL 6 concept worlds."""
    renderer = GLRenderer(width=480, height=360)
    try:
        for wid, spec in CONCEPT_WORLDS.items():
            m = {
                "title": wid,
                "mood_hint": " ".join(spec["keywords"][:4]),
                "theme_mode": "auto",
                "width": 480,
                "height": 360,
                "fps": 60,
                "duration_s": 6.0,
                "acts": [
                    {"id": "a1", "type": "orbital_opener", "start": 0.0, "end": 0.5, "headline": "HELLO", "subline": "world"},
                    {"id": "a2", "type": "serif_card_flip", "start": 0.5, "end": 1.0, "script_lead": "my", "serif_main": "world", "serif_accent": "glow", "card_flip_word": "spin", "bars_word": "into"},
                    {
                        "id": "a3",
                        "type": "corridor_portal",
                        "start": 1.0,
                        "end": 3.5,
                        "corridor_start": 1.0,
                        "corridor_end": 2.2,
                        "corridor_script": "the",
                        "corridor_serif": "Stage",
                        "portal_start": 2.2,
                        "portal_end": 3.3,
                        "portal_script": "in the",
                        "portal_serif_top": "Light",
                        "portal_serif_bottom": "Now",
                        "shutter_start": 3.3,
                        "shutter_close": 3.45,
                        "breath_end": 3.5,
                    },
                    {"id": "a4", "type": "stacked_monument", "start": 3.5, "end": 4.0, "lines": [{"text": "EVERY", "start": 3.5, "end": 3.9}], "reveal_word": "beat"},
                    {"id": "a5", "type": "ribbon_calligraphy", "start": 4.0, "end": 4.5, "upper_script": "flowing", "lower_script": "always", "hero_script": "Alive"},
                    {"id": "a6", "type": "vortex_3d_props", "start": 4.5, "end": 5.8, "prop_count": 20, "zoom_pulses": [5.0], "subtitles": [{"text": "concept check", "start": 4.5, "end": 5.7}]},
                    {"id": "a7", "type": "loop_outro", "start": 5.8, "end": 6.0},
                ],
            }
            eng = EditorialSceneEngine(renderer, m)
            assert eng.theme_report["detected_concept_world"] == wid
            for ts in (1.6, 2.7, 5.1):
                pp = eng.get_post_params(ts)
                renderer.begin_accum()
                renderer.begin_subsample(pp.bg_rgb)
                eng.render_subsample(ts)
                renderer.end_subsample_into_accum(1.0)
                rgb = renderer.finish_post_and_read_rgb(
                    t=ts,
                    bg_void=eng.c_bg_void,
                    bloom_strength=pp.bloom_strength,
                    atmo_strength=pp.atmo_strength,
                    atmo_color=pp.atmo_color,
                    atmo_vel=pp.atmo_vel,
                )
                arr = np.frombuffer(rgb, dtype=np.uint8)
                assert arr.size == 480 * 360 * 3
                assert float(arr.mean()) > 1.0, f"Blank frame in world {wid} at t={ts}"
    finally:
        renderer.release()
    print("[PASS] Test 3: All 6 concept worlds rendered cleanly on OpenGL 3.3 GPU (Corridor + Portal + 3D Props).")


def test_4_synthetic_auto_theme_mp4_60fps_bt709() -> None:
    """Render a full 2.0s 1440x1080@60/1 BT.709 MP4 with ZERO manual theme + verify video_qa, posterize_fps & previews-only."""
    with tempfile.TemporaryDirectory(prefix="editorial_loop_test_") as tmp:
        td = Path(tmp)
        wav = td / "tone.wav"
        _write_test_wav(wav, dur_s=2.0)

        manifest = {
            "title": "Eighteen Love",
            "theme_mode": "auto",
            "audio_path": "./tone.wav",
            "width": 1440,
            "height": 1080,
            "fps": 60,
            "posterize_fps": None,
            "duration_s": 2.0,
            "acts": [
                {"id": "a1", "type": "orbital_opener", "start": 0.00, "end": 0.30, "headline": "SO KISS ME", "headline_start": 0.04, "headline_settle": 0.14, "subline": "Where I Lay", "subline_start": 0.10, "subline_end": 0.22, "whip_out_start": 0.24},
                {"id": "a2", "type": "serif_card_flip", "start": 0.30, "end": 0.65, "script_lead": "hands", "serif_main": "pressed to", "serif_main_start": 0.34, "serif_center_time": 0.42, "serif_accent": "Cheeks", "serif_accent_start": 0.43, "card_flip_start": 0.49, "card_flip_word": "long way", "card_flip_word_start": 0.52, "bars_start": 0.57, "bars_word": "from", "monolith_rise_start": 0.61},
                {"id": "a3", "type": "corridor_portal", "start": 0.65, "end": 1.00, "corridor_start": 0.65, "corridor_end": 0.78, "corridor_script": "the", "corridor_serif": "Playground", "portal_start": 0.78, "portal_end": 0.90, "portal_script": "loved you", "portal_serif_top": "Eighteen", "portal_serif_bottom": "1 8", "shutter_start": 0.90, "shutter_close": 0.96, "shutter_angle_deg": -10.0, "breath_end": 1.00},
                {"id": "a4", "type": "stacked_monument", "start": 1.00, "end": 1.32, "lines": [{"text": "LONG", "start": 1.01, "end": 1.06}, {"text": "BEFORE", "start": 1.06, "end": 1.12}], "ghost_echoes": ["long before"], "ribbon_slash_white_start": 1.08, "ribbon_slash_accent_start": 1.12, "film_burn_start": 1.18, "film_burn_peak": 1.24, "film_burn_end": 1.30, "reveal_word": "to be", "reveal_word_start": 1.25},
                {"id": "a5", "type": "ribbon_calligraphy", "start": 1.32, "end": 1.65, "upper_script": "to be loved", "upper_start": 1.32, "upper_end": 1.42, "lower_script": "all I can say", "lower_start": 1.40, "lower_end": 1.50, "ribbons_enter": 1.38, "hero_script": "holding you", "hero_enter": 1.48, "snap_zoomout_time": 1.56, "corner_text": "these arms-", "corner_start": 1.58, "fade_out_start": 1.62},
                {"id": "a6", "type": "vortex_3d_props", "start": 1.65, "end": 1.90, "prop_count": 18, "zoom_pulses": [1.75], "subtitles": [{"text": "eighteen forever", "start": 1.66, "end": 1.88}]},
                {"id": "a7", "type": "loop_outro", "start": 1.90, "end": 2.00},
            ],
        }
        mp = td / "auto_test.json"
        mp.write_text(json.dumps(manifest), encoding="utf-8")

        # 4A) Previews-only fast check
        prev_res = render_previews_only(mp, td / "previews", preview_times=[0.20, 0.85, 1.75])
        assert len(prev_res["saved"]) == 3
        for sp in prev_res["saved"]:
            assert Path(sp).exists() and Path(sp).stat().st_size > 1000

        # 4B) Full 60fps BT.709 render with relative ./tone.wav
        out_mp4 = td / "auto_test.mp4"
        res = render_video(mp, out_mp4, preset="veryfast")
        assert res["has_audio"] is True
        assert res["theme_report"]["detected_concept_world"] == "golden_romance_youth"
        assert res["theme_report"]["selected_corridor_style"] == "playground_arches"
        assert res["theme_report"]["selected_vortex_prop_style"] == "love_letter_polaroid"

        info = probe_video(out_mp4)
        assert info["width"] == 1440 and info["height"] == 1080
        assert info["r_frame_rate"] == "60/1"
        assert info["pix_fmt"] == "yuv420p"
        assert info["color_space"] == "bt709" and info["color_primaries"] == "bt709" and info["color_transfer"] == "bt709"
        assert info["audio_codec"] == "aac" and info["audio_sample_rate"] == 44100 and info["audio_channels"] == 2
        assert info["av_drift_ms"] <= 15.0

        vqa = run_video_qa(out_mp4)
        assert vqa.get("failed") == [], f"shared/tools/video_qa.py reported failures: {vqa}"

        # 4C) posterize_fps=15 check
        manifest["posterize_fps"] = 15
        manifest["duration_s"] = 0.4
        mp2 = td / "auto_post15.json"
        mp2.write_text(json.dumps(manifest), encoding="utf-8")
        out2 = td / "auto_post15.mp4"
        render_video(mp2, out2, preset="ultrafast")
        info2 = probe_video(out2)
        assert info2["r_frame_rate"] == "60/1"

    print(
        f"[PASS] Test 4: Auto-theme 1440x1080@60/1 BT.709 MP4 verified "
        f"(drift={info['av_drift_ms']}ms, video_qa failed=[], render={res['render_fps']} fps) + previews-only + posterize_fps=15 OK."
    )


def test_5_portability_and_bundled_manifests() -> None:
    """Verify zero watermark leaks, zero personal paths in bundled JSONs, and valid bundled manifests."""
    root = Path(_ROOT)
    forbidden_wm = "@" + "driosz"
    for pyf in root.glob("*.py"):
        if pyf.name == "test_engine.py":
            continue
        txt = pyf.read_text(encoding="utf-8")
        assert forbidden_wm not in txt.lower(), f"Forbidden watermark found in {pyf.name}"

    songs_dir = root / "songs"
    bundled = sorted(songs_dir.glob("*.json"))
    assert len(bundled) >= 2, f"Expected >= 2 bundled song manifests in {songs_dir}"
    abs_path_re = re.compile(r'"[A-Za-z]:[/\\]|"/Users/|"/home/')
    for fp in bundled:
        raw = fp.read_text(encoding="utf-8")
        assert not abs_path_re.search(raw), f"Non-portable absolute path found in {fp.name}"
        data = json.loads(raw)
        resolved, rep = resolve_manifest_theme(data)
        assert rep["detected_concept_world"] in CONCEPT_WORLDS
        assert len(resolved["acts"]) == 7, f"{fp.name} must define all 7 acts"
    print(f"[PASS] Test 5: Portability, zero watermark, and {len(bundled)} bundled song manifests verified.")


if __name__ == "__main__":
    test_1_auto_theme_all_6_worlds()
    test_2_procedural_code_only_assets()
    test_3_all_6_worlds_gpu_render_smoke()
    test_4_synthetic_auto_theme_mp4_60fps_bt709()
    test_5_portability_and_bundled_manifests()
    print("\nALL EDITORIAL-LOOP-LYRIC ENGINE TESTS PASSED!")
