# [Modified by Gemini - 2026-12-08] Self-Contained Regression & Portability Test Suite for Gainmotion Skill #12 (scrapbook-voyage-edit)
from __future__ import annotations

import json
import pathlib
import re
import subprocess
import sys
import tempfile

import numpy as np
from PIL import Image, ImageDraw

ENGINE_DIR = pathlib.Path(__file__).resolve().parent
if str(ENGINE_DIR) not in sys.path:
    sys.path.insert(0, str(ENGINE_DIR))

from fonts import FONT_PRESETS, get_font, resolve_font_path
from qa_tools import probe_video, run_video_qa
from render import DEFAULT_AUDIO, DEFAULT_CONFIG, DEFAULT_FEATURES, ScrapbookVoyageFastEngine


def _make_synthetic_photos(photo_dir: pathlib.Path) -> None:
    photo_dir.mkdir(parents=True, exist_ok=True)
    palettes = [
        (214, 72, 82),
        (56, 134, 198),
        (46, 152, 126),
        (234, 152, 64),
        (146, 78, 174),
        (206, 86, 118),
    ]
    for idx, col in enumerate(palettes, start=1):
        im = Image.new("RGB", (600, 800), col)
        d = ImageDraw.Draw(im)
        d.ellipse((150, 120, 450, 420), fill=(252, 232, 206), outline=(28, 22, 24), width=8)
        d.rectangle((120, 460, 480, 760), fill=(36, 44, 62), outline=(250, 244, 232), width=6)
        im.save(photo_dir / f"sample_{idx:02d}.jpg", quality=90)

    # Synthetic transparent RGBA subject cutout
    cut = Image.new("RGBA", (500, 760), (0, 0, 0, 0))
    cd = ImageDraw.Draw(cut)
    cd.ellipse((140, 40, 360, 260), fill=(252, 224, 198, 255), outline=(28, 22, 24, 255), width=6)
    cd.rounded_rectangle((100, 265, 400, 720), radius=36, fill=(214, 48, 64, 255), outline=(252, 244, 232, 255), width=6)
    cut.save(photo_dir / "subject_cutout.png")


def test_01_cross_os_fonts() -> None:
    for role in FONT_PRESETS:
        f = get_font(role, 40)
        assert f is not None, f"Failed to load font role: {role}"
    hit = resolve_font_path("sans_bold")
    assert hit is not None and pathlib.Path(hit).is_file(), "Could not resolve any system TrueType/OpenType font"
    print(f"[PASS] test_01_cross_os_fonts ({len(FONT_PRESETS)} roles resolved)")


def test_02_bundled_default_song_and_portability() -> None:
    assert DEFAULT_CONFIG.is_file(), f"Missing default config: {DEFAULT_CONFIG}"
    assert DEFAULT_AUDIO.is_file(), f"Missing bundled default soundtrack: {DEFAULT_AUDIO}"
    assert DEFAULT_FEATURES.is_file(), f"Missing bundled 60fps audio features: {DEFAULT_FEATURES}"

    cfg = json.loads(DEFAULT_CONFIG.read_text(encoding="utf-8"))
    assert cfg["project"]["default_song_locked"] is True
    assert cfg["project"]["fps"] == 60
    assert cfg["project"]["num_frames"] == 2670
    assert cfg["photos_dir"] is None

    af = json.loads(DEFAULT_FEATURES.read_text(encoding="utf-8"))
    assert len(af.get("rms_60fps", [])) >= 2670, "Expected at least 2670 RMS samples for 44.50 s @ 60 fps"

    dur_txt = subprocess.check_output([
        "ffprobe", "-v", "error", "-show_entries", "format=duration",
        "-of", "default=nw=1:nk=1", str(DEFAULT_AUDIO),
    ], text=True).strip()
    dur = float(dur_txt)
    assert abs(dur - 44.5) <= 0.05, f"Unexpected bundled audio duration: {dur}"

    # Portability scan: zero absolute personal paths across engine source & manifests
    leak_re = re.compile(r'([A-Za-z]:[/\\]Users[/\\]|/Users/|/home/|\\Users\\)')
    for fp in list(ENGINE_DIR.glob("*.py")) + list((ENGINE_DIR / "songs").glob("*.json")):
        if fp.name == pathlib.Path(__file__).name:
            continue
        txt = fp.read_text(encoding="utf-8", errors="ignore")
        m = leak_re.search(txt)
        assert m is None, f"Portability leak '{m.group(0)}' found in {fp.name}"

    print(f"[PASS] test_02_bundled_default_song_and_portability (audio={dur:.3f}s, rms={len(af['rms_60fps'])}, 0 leaks)")


def test_03_procedural_fallback_and_ending_layers() -> None:
    eng = ScrapbookVoyageFastEngine(config_path=DEFAULT_CONFIG, photos_dir=None, width=960, height=540)
    try:
        assert eng.audio_path.resolve() == DEFAULT_AUDIO.resolve()
        # Sample across desk, sky, ocean, sunset, stage, and camera-locked ending beats
        f_desk = eng.render_frame(int(round(2.20 * 60)))
        f_sea = eng.render_frame(int(round(18.55 * 60)))
        f_end_a = eng.render_frame(int(round(39.40 * 60)))
        f_end_b = eng.render_frame(int(round(40.95 * 60)))
        f_end_c = eng.render_frame(int(round(43.55 * 60)))

        for name, arr in [("desk", f_desk), ("sea", f_sea), ("end_a", f_end_a), ("end_b", f_end_b), ("end_c", f_end_c)]:
            assert arr.shape == (540, 960, 3) and arr.dtype == np.uint8
            luma = float(arr.mean())
            assert 40.0 <= luma <= 220.0, f"Unexpected luma {luma:.1f} on {name}"

        mad_worlds = float(np.mean(np.abs(f_desk.astype(np.float32) - f_sea.astype(np.float32))))
        mad_ending = float(np.mean(np.abs(f_end_a.astype(np.float32) - f_end_c.astype(np.float32))))
        assert mad_worlds > 35.0, f"Zones look too similar (MAD={mad_worlds:.1f})"
        assert mad_ending > 25.0, f"Ending camera-locked beats look too similar (MAD={mad_ending:.1f})"
        print(f"[PASS] test_03_procedural_fallback_and_ending_layers (MAD_worlds={mad_worlds:.1f}, MAD_ending={mad_ending:.1f})")
    finally:
        eng.release()


def test_04_cli_custom_photos_and_bt709_encode() -> None:
    with tempfile.TemporaryDirectory(prefix="scrapbook_voyage_test_") as td:
        tmp = pathlib.Path(td)
        pdir = tmp / "photos"
        out_mp4 = tmp / "smoke_60fps.mp4"
        _make_synthetic_photos(pdir)

        proc = subprocess.run(
            [
                sys.executable, "-I", "-B", str(ENGINE_DIR / "render.py"),
                "--config", str(DEFAULT_CONFIG),
                "--photos-dir", str(pdir),
                "--out", str(out_mp4),
                "--width", "1280", "--height", "720",
                "--max-frames", "120",
                "--crf", "22", "--preset", "fast",
            ],
            capture_output=True, text=True,
        )
        assert proc.returncode == 0, f"CLI render failed:\nSTDOUT:\n{proc.stdout}\nSTDERR:\n{proc.stderr}"
        assert out_mp4.is_file() and out_mp4.stat().st_size > 100_000

        probe = probe_video(out_mp4)
        assert probe["width"] == 1280 and probe["height"] == 720
        assert probe["r_frame_rate"] == "60/1" and probe["avg_frame_rate"] == "60/1"
        assert probe["nb_frames"] == 120
        assert probe["pix_fmt"] == "yuv420p"
        assert probe["color_space"] == "bt709"
        assert probe["color_primaries"] == "bt709"
        assert probe["color_transfer"] == "bt709"
        assert probe["audio_codec"] == "aac" and probe["audio_sr"] == 44100
        assert probe["av_drift_ms"] <= 25.0, f"A/V drift too high: {probe['av_drift_ms']} ms"

        vqa = run_video_qa(out_mp4)
        failed = vqa.get("failed", vqa.get("gagal", []))
        assert len(failed) == 0, f"video_qa failed: {failed}"
        print(f"[PASS] test_04_cli_custom_photos_and_bt709_encode (1280x720 60/1 CFR bt709x3, drift={probe['av_drift_ms']}ms, vqa_failed=[])")


if __name__ == "__main__":
    test_01_cross_os_fonts()
    test_02_bundled_default_song_and_portability()
    test_03_procedural_fallback_and_ending_layers()
    test_04_cli_custom_photos_and_bt709_encode()
    print("ALL SCRAPBOOK-VOYAGE-EDIT ENGINE TESTS PASSED!")
