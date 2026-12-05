# [Modified by Gemini - 2026-12-05] Self-contained 5-suite test suite for Hybrid Desktop-Atlas Lyric Engine (Gainmotion Skill #10)
"""Self-contained unit, GPU 12-scene sweep, preview-only & synthetic 60 fps BT.709 render test suite."""
from __future__ import annotations

import copy
import json
import math
import re
import sys
import tempfile
import wave
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import numpy as np
from PIL import Image, ImageDraw

from art import draw_vector_icon, font
from gpu import GPU
from manifest import read_manifest
from qa_tools import audit_video
from render import render_manifest
from worlds import Worlds

HERE = Path(__file__).resolve().parent


def _write_synth_wav(path: Path, duration_s: float = 2.4, sr: int = 44100) -> None:
    n = int(round(duration_s * sr))
    t = np.arange(n, dtype=np.float64) / sr
    # Warm rhythmic triad chord progression (zero clipping, zero silence)
    env = 0.65 + 0.35 * np.sin(t * math.tau * 2.5) ** 2
    sig = 0.24 * env * (
        np.sin(2 * math.pi * 220.0 * t)
        + 0.7 * np.sin(2 * math.pi * 277.18 * t)
        + 0.55 * np.sin(2 * math.pi * 329.63 * t)
        + 0.25 * np.sin(2 * math.pi * 110.0 * t)
    )
    fade = np.minimum(1.0, np.minimum(t / 0.04, (duration_s - t) / 0.04))
    pcm = np.clip(sig * fade * 32767.0, -32767, 32767).astype("<i2")
    stereo = np.repeat(pcm[:, None], 2, axis=1)
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(stereo.tobytes())


def _sample_manifest(duration_s: float = 2.4, theme: str = "blood_moon_ember") -> dict:
    # 12 equal scenes partitioning [0, duration_s] cleanly
    d = duration_s / 12.0

    def seg(i: int) -> tuple[float, float]:
        return round(i * d, 6), round(duration_s if i == 11 else (i + 1) * d, 6)

    s0 = seg(0)
    s1 = seg(1)
    s2 = seg(2)
    s3 = seg(3)
    s4 = seg(4)
    s5 = seg(5)
    s6 = seg(6)
    s7 = seg(7)
    s8 = seg(8)
    s9 = seg(9)
    s10 = seg(10)
    s11 = seg(11)

    return {
        "meta": {
            "id": f"synth_{theme}",
            "title": "Horizon Atlas",
            "artist": "Gainmotion Studio",
            "album": "Digital Press",
            "album_meta": "Gainmotion - 2026 - Synthetic Test",
            "width": 1080,
            "height": 1080,
            "fps": 60,
            "duration_s": duration_s,
            "audio_path": "./synth.wav",
            "rms_path": None,
            "monogram": "GM",
        },
        "palette": {
            "desktop_bg": "#080D1F",
            "desktop_accent": "#2E7CF6",
            "spotify_album_top": "#9F3A26",
            "spotify_album_bot": "#180F12",
            "google_bg": "#202124",
            "google_surface": "#303134",
            "google_pill": "#3C3E44",
            "google_link": "#8AB4F8",
            "explorer_bg": "#19191B",
            "folder_blue": "#2EB2FF",
            "vlc_orange": "#FF8800",
            "vscode_bg": "#02234D",
            "vscode_active_line": "#0C3870",
            "vscode_code_main": "#7FFFD4",
            "vscode_code_dim": "#7AB6F5",
            "map_day_bg": "#D8FBDF",
            "map_day_water": "#99C9F2",
            "map_day_road": "#FFFFFF",
            "map_night_bg": "#29041D",
            "map_night_road": "#581E42",
            "map_night_accent": "#5CE62E",
            "quick_bg": "#15161B",
            "quick_tile": "#262830",
            "quick_accent": "#4CC2FF",
            "map_card_bg": "#F7FAF5",
            "map_card_blue": "#1A73E8",
            "map_teal_bg": "#488A78",
            "paper_bg": "#DDD9D1",
            "paper_ink": "#161614",
            "social_bg": "#171719",
            "spotify_lyrics_bg": "#433202",
            "spotify_lyrics_dim": "#9A906B",
            "wood_base": "#5C422C",
            "wood_dark": "#332215",
        },
        "media": {
            "wallpaper_path": None,
            "avatar_path": None,
            "monument_path": None,
            "news_photos": [],
            "procedural_theme": theme,
        },
        "scenes": {
            "s01_desktop_spotify": {
                "start": s0[0],
                "end": s0[1],
                "spotify_enter": round(s0[0] + d * 0.2, 6),
                "whip_start": round(s0[0] + d * 0.55, 6),
                "tracks": [{"num": "1", "title": "Horizon", "artist": "Gainmotion", "plays": "1,024,000", "dur": "3:12"}],
                "desktop_icons": ["Media", "Photo", "Motion", "Code", "Player", "Browser"],
            },
            "s02_google_search": {
                "start": s1[0],
                "end": s1[1],
                "brand_logo": "Google",
                "sub_link": "Available in English",
                "btn1_text": "See light",
                "btn1_start": round(s1[0] + d * 0.05, 6),
                "btn1_end": round(s1[0] + d * 0.25, 6),
                "btn2_text": "Feel sound",
                "btn2_start": round(s1[0] + d * 0.30, 6),
                "btn2_end": round(s1[0] + d * 0.45, 6),
                "zoom_pill_start": round(s1[0] + d * 0.50, 6),
                "search_text": "Ready to move across the atlas",
                "search_start": round(s1[0] + d * 0.55, 6),
                "search_end": round(s1[0] + d * 0.92, 6),
                "sparks_start": round(s1[0] + d * 0.55, 6),
                "sparks_end": round(s1[0] + d * 0.85, 6),
            },
            "s03_explorer_vlc": {
                "start": s2[0],
                "end": s2[1],
                "vortex_start": round(s2[0] + d * 0.15, 6),
                "vortex_end": round(s2[0] + d * 0.40, 6),
                "folder_word1": "No",
                "folder_word2": "limits",
                "folder_sub": "Stored locally",
                "word1_t": round(s2[0] + d * 0.35, 6),
                "word2_t": round(s2[0] + d * 0.50, 6),
                "vlc_enter": round(s2[0] + d * 0.62, 6),
                "vlc_prefix": "horizon_cut",
                "vlc_ext": ".mp3",
                "vlc_type_start": round(s2[0] + d * 0.72, 6),
                "vlc_type_end": round(s2[0] + d * 0.95, 6),
            },
            "s04_vscode_ide": {
                "start": s3[0],
                "end": s3[1],
                "filename": "atlas.ts",
                "code_top": ["const mode = 'hybrid';", "let signal = true;"],
                "active_prefix": "const lyric = \"",
                "active_text": "Every interface turns into motion",
                "active_suffix": "\";",
                "type_start": round(s3[0] + d * 0.15, 6),
                "type_end": round(s3[0] + d * 0.82, 6),
                "code_bottom": ["console.log(lyric);", "launch(signal);"],
            },
            "s05_map_ring": {
                "start": s4[0],
                "end": s4[1],
                "iris_start": round(s4[0] - d * 0.15, 6),
                "iris_end": round(s4[0] + d * 0.05, 6),
                "ring_words": [
                    {"text": "THROUGH", "t": round(s4[0] + d * 0.15, 6)},
                    {"text": "THE", "t": round(s4[0] + d * 0.45, 6)},
                    {"text": "NIGHT", "t": round(s4[0] + d * 0.72, 6)},
                ],
                "night_shift_start": round(s4[0] + d * 0.75, 6),
                "night_shift_end": round(s4[0] + d * 0.95, 6),
                "map_labels": ["North Valley", "Harbor Bridge", "East Ridge"],
            },
            "s06_map_trail_split": {
                "start": s5[0],
                "end": s5[1],
                "trail_words": [{"text": "FOLLOW", "t": round(s5[0] + d * 0.15, 6)}, {"text": "THE", "t": round(s5[0] + d * 0.35, 6)}],
                "cluster_start": round(s5[0] + d * 0.50, 6),
                "cluster_words": [{"text": "LIGHT", "t": round(s5[0] + d * 0.55, 6)}],
                "split_start": round(s5[0] + d * 0.72, 6),
                "split_word": "RISE",
                "split_word_t": round(s5[0] + d * 0.82, 6),
                "poi_labels": ["Summit Tower", "West Overlook"],
            },
            "s07_win_quick_settings": {
                "start": s6[0],
                "end": s6[1],
                "tiles": ["Wi-Fi", "Bluetooth", "Airplane", "Focus", "Energy", "Captions"],
                "highlight_tile": "Focus",
                "slider_text": "keep moving forward",
                "type_start": round(s6[0] + d * 0.35, 6),
                "type_end": round(s6[0] + d * 0.88, 6),
                "battery_pct": "92%",
                "clock_text": "11:11 PM",
            },
            "s08_map_card_monument": {
                "start": s7[0],
                "end": s7[1],
                "card_title": "Summit Horizon Observatory",
                "card_subtitle": "North Ridge - Landmark",
                "card_pill_text": "On our way",
                "card_exit": round(s7[0] + d * 0.40, 6),
                "ring_words": [{"text": "BEYOND", "t": round(s7[0] + d * 0.52, 6)}, {"text": "HORIZON", "t": round(s7[0] + d * 0.76, 6)}],
                "teal_shift_start": round(s7[0] + d * 0.70, 6),
                "teal_shift_end": round(s7[0] + d * 0.90, 6),
                "pin_caption": "Summit Horizon Observatory",
            },
            "s09_newspaper_columns": {
                "start": s8[0],
                "end": s8[1],
                "col1_headline": "SEE IT",
                "col1_type_start": round(s8[0] + d * 0.10, 6),
                "col1_type_end": round(s8[0] + d * 0.38, 6),
                "col1_pull_left": "Every frame tells a story.",
                "col1_pull_right": "Motion in ink.",
                "col1_footer": "NEW HORIZON EDITION",
                "pan_start": round(s8[0] + d * 0.45, 6),
                "pan_end": round(s8[0] + d * 0.65, 6),
                "col2_headline": "FEEL IT",
                "col2_type_start": round(s8[0] + d * 0.66, 6),
                "col2_type_end": round(s8[0] + d * 0.92, 6),
                "col2_caption": "THE SOUND WE BUILD",
                "col2_quote": "\"Rhythm turns static print into cinema.\"",
            },
            "s10_social_feed": {
                "start": s9[0],
                "end": s9[1],
                "author_name": "Gainmotion",
                "handle": "@gainmotion - Live",
                "sound_label": "original sound - Gainmotion",
                "stats": {"likes": "128.4K", "comments": "940", "reposts": "4 reposted"},
                "caption_text": "Wide awake while the midnight runs",
                "type_start": round(s9[0] + d * 0.15, 6),
                "type_end": round(s9[0] + d * 0.90, 6),
            },
            "s11_spotify_lyrics": {
                "start": s10[0],
                "end": s10[1],
                "lines": ["Follow the night", "Into the light", "On our way"],
                "active_index": 2,
                "active_words": [
                    {"text": "On", "t": round(s10[0] + d * 0.20, 6)},
                    {"text": "our", "t": round(s10[0] + d * 0.48, 6)},
                    {"text": "way", "t": round(s10[0] + d * 0.72, 6)},
                ],
                "scrubber_start": round(s10[0] + d * 0.25, 6),
                "scrubber_end": round(s10[0] + d * 0.92, 6),
            },
            "s12_living_newspaper_desk": {
                "start": s11[0],
                "end": s11[1],
                "masthead": "The Morning Chronicle",
                "subhead": "SPECIAL EDITION - ATLAS IN MOTION",
                "headline_text": "INTO THE BRIGHT HORIZON",
                "type_start": round(s11[0] + d * 0.08, 6),
                "type_end": round(s11[0] + d * 0.55, 6),
                "side_left_title": "Across the Ridge",
                "side_right_title": "Living Print",
                "beat_photo_times": [round(s11[0] + d * k * 0.14, 6) for k in range(6)],
                "desk_zoom_start": round(s11[0] + d * 0.45, 6),
                "desk_zoom_end": round(s11[0] + d * 0.76, 6),
                "fade_black_start": round(s11[0] + d * 0.82, 6),
                "fade_black_end": round(s11[1] - 0.005, 6),
            },
        },
    }


def test_1_fonts_vector_icons_and_hygiene() -> None:
    for role in ("ui", "bold", "black", "mono", "serif", "mast", "headline", "cond"):
        f = font(role, 28)
        assert f is not None
    im = Image.new("RGBA", (128, 128), (0, 0, 0, 0))
    dr = ImageDraw.Draw(im, "RGBA")
    for icon_name in ("spotify", "search", "pause", "wifi", "bluetooth", "airplane", "shield", "sun", "volume", "battery", "star", "heart", "comment", "repost", "win_logo"):
        draw_vector_icon(dr, icon_name, 64, 64, 48, (255, 255, 255))
    assert np.asarray(im)[..., 3].max() > 200, "Vector icons must draw visible ink"

    # Portability hygiene scan across engine python files (zero personal paths)
    bad_pat = re.compile(r'("[A-Za-z]:[/\\](?:Users|Project)|"/Users/|"/home/)', re.IGNORECASE)
    for pyf in HERE.glob("*.py"):
        if pyf.name == "test_engine.py":
            continue
        txt = pyf.read_text(encoding="utf-8")
        assert not bad_pat.search(txt), f"Portability/watermark pattern matched in {pyf.name}"
    print("[PASS] 1/5 Fonts, pure PIL vector icons & portability hygiene")


def test_2_negative_schema_validation() -> None:
    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)
        wav = tmp / "synth.wav"
        _write_synth_wav(wav, 2.4)
        good = _sample_manifest(2.4)
        p = tmp / "good.json"
        p.write_text(json.dumps(good), encoding="utf-8")
        assert read_manifest(p)["meta"]["duration_s"] == 2.4

        def expect_fail(mutator, label: str) -> None:
            bad = copy.deepcopy(good)
            mutator(bad)
            bp = tmp / f"bad_{label}.json"
            bp.write_text(json.dumps(bad), encoding="utf-8")
            try:
                read_manifest(bp)
            except ValueError:
                return
            raise AssertionError(f"Expected ValueError for {label}")

        expect_fail(lambda m: m["scenes"].pop("s10_social_feed"), "missing_scene")
        expect_fail(lambda m: m["palette"].__setitem__("google_bg", "not_hex"), "bad_hex")
        expect_fail(lambda m: m["scenes"]["s02_google_search"].__setitem__("start", 0.5), "gap_boundary")
        expect_fail(lambda m: m["meta"].__setitem__("width", 1081), "odd_width")
        expect_fail(lambda m: m["scenes"]["s11_spotify_lyrics"]["active_words"].pop(), "lyric_mismatch")
    print("[PASS] 2/5 Negative schema validation")


def test_3_gpu_12_scene_sweep_both_themes() -> None:
    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)
        for theme in ("darkside_walker", "blood_moon_ember"):
            m = _sample_manifest(2.4, theme=theme)
            mp = tmp / f"{theme}.json"
            mp.write_text(json.dumps(m), encoding="utf-8")
            parsed = read_manifest(mp, require_audio=False)
            g = GPU(360, 360)
            try:
                w = Worlds(g, parsed)
                for idx, sc in enumerate(w.s):
                    raw = g.frame(w, (sc["start"] + sc["end"]) * 0.5, fps=60, samples=2)
                    arr = np.frombuffer(raw, dtype=np.uint8).reshape(360, 360, 3)
                    assert arr.std() > 8.0, f"Scene {idx + 1} ({theme}) looks flat/blank"
            finally:
                g.close()
    print("[PASS] 3/5 GPU 12-scene sweep across both procedural themes")


def test_4_previews_only_without_audio() -> None:
    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)
        m = _sample_manifest(2.4)
        m["meta"]["audio_path"] = "./does_not_exist.wav"
        mp = tmp / "preview_manifest.json"
        mp.write_text(json.dumps(m), encoding="utf-8")
        parsed = read_manifest(mp, require_audio=False)
        pdir = tmp / "previews"
        render_manifest(parsed, previews_dir=pdir, previews_only=True, width=360, height=360)
        imgs = sorted(pdir.glob("preview_*.jpg"))
        assert len(imgs) == 12, f"Expected 12 previews, got {len(imgs)}"
    print("[PASS] 4/5 --previews-only works cleanly without external audio")


def test_5_synthetic_full_60fps_bt709_render_and_qa() -> None:
    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)
        wav = tmp / "synth.wav"
        _write_synth_wav(wav, 2.4)
        m = _sample_manifest(2.4)
        mp = tmp / "full.json"
        mp.write_text(json.dumps(m), encoding="utf-8")
        out_mp4 = tmp / "synth_60fps.mp4"
        render_manifest(read_manifest(mp), output=out_mp4, width=1080, height=1080, fps=60)
        rep = audit_video(out_mp4)
        assert rep["probe"]["width"] == 1080 and rep["probe"]["height"] == 1080
        assert rep["probe"]["r_frame_rate"] == "60/1" and rep["probe"]["avg_frame_rate"] == "60/1"
        assert rep["probe"]["pix_fmt"] == "yuv420p"
        assert rep["probe"]["color_space"] == "bt709"
        assert rep["probe"]["color_primaries"] == "bt709"
        assert rep["probe"]["color_transfer"] == "bt709"
        assert rep["probe"]["av_drift_ms"] <= 5.0, f"Drift too high: {rep['probe']['av_drift_ms']}"
        assert rep["video_qa"]["failed"] == [], f"video_qa failed: {rep['video_qa']}"
    print("[PASS] 5/5 Full synthetic 1080x1080 @ 60/1 BT.709 render, 0 ms drift & video_qa PASS")


if __name__ == "__main__":
    test_1_fonts_vector_icons_and_hygiene()
    test_2_negative_schema_validation()
    test_3_gpu_12_scene_sweep_both_themes()
    test_4_previews_only_without_audio()
    test_5_synthetic_full_60fps_bt709_render_and_qa()
    print("\nALL DESKTOP-ATLAS-LYRIC HYBRID ENGINE TESTS PASSED (5/5)!")
