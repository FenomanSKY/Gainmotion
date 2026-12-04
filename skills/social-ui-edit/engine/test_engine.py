# [Modified by Gemini - 2026-12-04] Self-contained 4-suite verification for Gainmotion Skill #05 (social-ui-edit)
"""End-to-end self-contained smoke & regression tests (zero external media required)."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import wave

import numpy as np
from PIL import Image, ImageDraw

ENGINE = Path(__file__).with_name("render.py")
sys.path.insert(0, str(ENGINE.parent))
from graphics import FONT_CANDIDATES, font, lettering
from media import Clip
from render import Film, load_project


def test_fonts():
    for role in FONT_CANDIDATES:
        ft = font(role, 28)
        assert ft is not None, f"Failed to load font role: {role}"
        im = lettering("23:05", 24, role, glass=(role == "clock"))
        assert im.width >= 2 and im.height >= 2
    print(f"PASS: all {len(FONT_CANDIDATES)} cross-OS font roles resolved and rendered.")


def test_video_slots(root):
    folder = root / "motion"
    folder.mkdir()
    im = Image.new("RGB", (192, 144), "#C99670")
    ImageDraw.Draw(im).ellipse((54, 19, 133, 96), fill="#573E40")
    im.save(folder / "poster.jpg")
    for suffix, codec in [("mp4", "libx264"), ("webm", "libvpx-vp9")]:
        dest = folder / ("clip." + suffix)
        subprocess.run(
            ["ffmpeg", "-v", "error", "-f", "lavfi", "-i",
             "testsrc2=size=192x144:rate=60:duration=1", "-c:v", codec,
             "-threads", "2", "-pix_fmt", "yuv420p", str(dest)],
            check=True,
        )
        source = Clip(dest)
        first = source.sample(source.indices({}, 0))
        other = source.sample(source.indices({}, .42))
        assert np.abs(first.astype(float) - other).mean() > 6
        assert source.indices({"start_sec": .2, "speed": .5}, .4)[0] == 24
        assert source.indices({"loop": True}, 1.1)[0] == 6
        assert source.indices({"pingpong": True}, 65 / 60)[0] == 53
        assert source.indices({}, 4)[0] == 59
        np.testing.assert_array_equal(source.frame(0), first)
        source.capture.release()
    slot = {"id": "movie", "start_sec": .1, "speed": .88, "pingpong": True}
    kinds = ["sms", "clock", "disc", "portrait", "collage", "feed", "status", "story", "library", "editorial"]
    scenes = [{"type": kind, "start": i * .3, "end": (i + 1) * .3, "media": [slot, "still"]} for i, kind in enumerate(kinds)]
    scenes[2]["desk_cues"] = [0, .03, .07]
    scenes[7].update(entry="status_zoom", transition_sec=.1, media=["still", {"id": "web", "loop": True}])
    scenes[8]["backdrop"] = {"id": "web", "start_sec": .3}
    doc = {
        "title": "Tide", "artist": "Quartet", "duration": 3, "choreography": "manual", "audio": "tide.wav",
        "identity": {"name": "Mira", "handle": "mira", "avatar": slot}, "media_dir": "motion",
        "media": {"movie": "clip.mp4", "web": "clip.webm", "still": "poster.jpg"}, "lyrics": "cue.json", "scenes": scenes,
    }
    manifest = root / "motion.json"
    manifest.write_text(json.dumps(doc), encoding="utf-8")
    film = Film(load_project(manifest), 192, 144, 60)
    for n in range(180):
        frame = np.frombuffer(film.frame(n), np.uint8)
        assert frame.std() > 7 and 10 < frame.mean() < 242, (n, frame.mean())
    early = np.frombuffer(film.frame(55), np.uint8).astype(float)
    later = np.frombuffer(film.frame(68), np.uint8)
    assert np.abs(early - later).mean() > 4, "Full-bleed clip did not advance"
    for clip in film.art.clips.values():
        clip.capture.release()
    print("PASS: JPG, H.264, VP9, every manual layout, independent slot clocks, reverse reads, loop and pingpong.")


def exercise(root):
    photos = root / "stills"
    photos.mkdir()
    names = []
    for i in range(9):
        name = f"tidal_{i}"
        names.append(name)
        im = Image.new("RGB", (190 + i * 3, 280), (20 + i * 17, 65 + i * 13, 115 + i * 8))
        d = ImageDraw.Draw(im)
        d.ellipse((30, 30 + i * 3, 146, 142 + i * 3), fill=(242, 203 - i * 15, 129))
        d.polygon([(0, 209), (70, 116 + i * 3), (180, 195), (200, 280), (0, 280)], fill=(33, 42, 79 + i * 8))
        im.save(photos / (name + ".png"))
    with wave.open(str(root / "tide.wav"), "wb") as wav:
        sr = 44100
        wav.setparams((1, 2, sr, 0, "NONE", ""))
        samples = np.arange(5 * sr) / sr
        wav.writeframes(np.int16(11000 * np.sin(2 * np.pi * 330 * samples)).tobytes())
    types = ["library", "sms", "clock", "disc", "story", "status", "feed", "collage", "editorial", "outro"]
    scenes = []
    words = []
    for i, kind in enumerate(types):
        start = i * .4
        scenes.append({"type": kind, "start": round(start, 4), "end": round(start + .4, 4)})
        words.append({"start": round(start + .03, 4), "end": round(start + .32, 4), "word": "tide"})
    scenes[2]["photos"] = [names[6], names[1]]
    scenes[3].update(label="Silver water", sent="incoming tide", reply="ebb", entry="spin_disc")
    scenes[5]["entry"] = "black"
    scenes[8].update(entry="white", monochrome=True)
    cues = root / "cue.json"
    cues.write_text(json.dumps({"words": words}), encoding="utf-8")
    scenes[-1]["end"] = 3.975
    doc = {
        "title": "Saltwater", "artist": "Marina Quartet", "duration": 3.975,
        "identity": {
            "name": "Mira", "handle": "mira.lab", "date": "8 June",
            "bio": "Field recordings on the tidal flats.",
            "meaning": "The tide brings news from the islands.",
            "copyright": "Mira Laboratory",
        },
        "photo_dir": "stills", "audio": "tide.wav", "lyrics": "cue.json", "scenes": scenes,
    }
    manifest = root / "alternate.json"
    manifest.write_text(json.dumps(doc), encoding="utf-8")
    video = root / "alternate.mp4"
    cli = [sys.executable, "-I", "-B", str(ENGINE), str(manifest), "--width", "360", "--height", "240", "--fps", "25"]
    subprocess.run(cli + ["--output", str(video)], check=True)
    probe = json.loads(subprocess.check_output(["ffprobe", "-v", "error", "-show_streams", "-of", "json", str(video)]))
    v, a = probe["streams"]
    assert (v["codec_name"], v["width"], v["height"], v["r_frame_rate"], v["nb_frames"]) == ("h264", 360, 240, "25/1", "100")
    assert [v[k] for k in ("color_space", "color_transfer", "color_primaries")] == ["bt709"] * 3
    assert (a["codec_name"], a["sample_rate"], a["channels"]) == ("aac", "44100", 2)
    assert float(v["start_time"]) == float(a["start_time"]) == 0
    assert float(v["duration"]) == float(a["duration"]) == 4
    data = subprocess.check_output([
        "ffmpeg", "-v", "error", "-i", str(video), "-an", "-vf", "scale=90:60",
        "-pix_fmt", "rgb24", "-f", "rawvideo", "-",
    ])
    frames = np.frombuffer(data, np.uint8).reshape(100, 60, 90, 3)
    assert frames[50].max() < 8 and frames[51].max() > 60, "One black frame at status entrance"
    assert frames[80:82, :, 6:-6].mean() > 245 and frames[82].mean() < 190, "Two white shutter frames"
    for j in range(10):
        diff = np.abs(frames[j * 10 + 2].astype(float) - frames[j * 10 + 8])
        assert diff.mean() > .12, f"Template {types[j]} did not move"
    subprocess.run(cli + ["--only-frames", "0.1", "2.04", "--frames-dir", str(root / "preview")], check=True)
    assert len(list((root / "preview").glob("*.jpg"))) == 2
    print("PASS: 10 templates, alternate timeline, 9 synthetic images, no cutout, synthetic mono WAV, 100 frames, zero stream drift.")


def test_ref4_film_v4(root):
    """Self-contained synthetic verification of ref4-film v4: 2-stage cinema letterbox,
    isolated 1-tile Library column reels, progressive description reveal, and full-bleed editorial."""
    folder = root / "ref4_synth"
    folder.mkdir()
    palettes = [
        ("#D44B4B", "#F6D365"), ("#3B7AD9", "#9BE1FB"), ("#2E9F6B", "#C5F2A7"),
        ("#9B51E0", "#F2C6FF"), ("#E67E22", "#FFE0B2"), ("#16A085", "#B2F7EF"),
        ("#C0392B", "#FADBD8"), ("#2980B9", "#D6EAF8"), ("#8E44AD", "#E8DAEF"),
        ("#D35400", "#FDEBD0"), ("#27AE60", "#D4EFDF"),
    ]
    media_map = {}
    for i, (bg, fg) in enumerate(palettes):
        im = Image.new("RGB", (240, 240), bg)
        d = ImageDraw.Draw(im)
        d.rectangle((28, 28, 212, 212), outline=fg, width=10)
        d.ellipse((62 + (i % 3) * 14, 54 + (i // 3) * 10, 152 + (i % 3) * 14, 144 + (i // 3) * 10), fill=fg)
        fname = f"tile_{i:02d}.jpg"
        im.save(folder / fname)
        media_map[f"p{i:02d}"] = {"file": fname, "focus": [0.5, 0.5]}

    def linear_event(s30, e30, **extra):
        n = e30 - s30
        ev = {"start30": s30, "end30": e30, "peak30": s30 + max(1, n // 2),
              "curve30": [round(i / max(1, n), 6) for i in range(n + 1)]}
        ev.update(extra)
        return ev

    # 3.6 s synthetic ref4-film timeline (108 frames @ 30fps, 216 frames @ 60fps):
    # - disc:      0.0 -> 1.2s (f30 0..36) with 2-stage cinema_bars (50px at f30 6..12, 116px at f30 18..34)
    # - library:   1.2 -> 2.6s (f30 36..78) with 2 isolated column reels at f30 50 (col 2 up) & 62 (col 0 down)
    # - editorial: 2.6 -> 3.6s (f30 78..108) full-bleed monochrome outro with parameterized badge & credit
    events = {
        "E_IRIS": linear_event(0, 6, rotation_deg=-240.0),
        "E_LYR": linear_event(6, 14, travel720_px=120.0),
        "E_ART": linear_event(14, 24, travel720_px=340.0),
        "E_CIR": linear_event(24, 32),
        "E_PUNCH": linear_event(34, 38),
        "E_GRID": linear_event(36, 44, travel720_px=304.0),
        "E_T1": linear_event(50, 56),
        "E_T2": linear_event(62, 68),
        "E_CLOSING": linear_event(84, 96),
        "E_EXIT": linear_event(100, 108),
    }
    doc = {
        "title": "Harbor Light",
        "artist": "North Coast",
        "duration": 3.6,
        "width": 320,
        "height": 240,
        "fps": 60,
        "choreography": "manual",
        "design": "ref4-film",
        "audio": "tide.wav",
        "lyrics": "cue.json",
        "media_dir": "ref4_synth",
        "media": media_map,
        "identity": {
            "name": "Sora Lin",
            "handle": "sora.studio",
            "avatar": "p00",
            "date": "10 May 2026",
            "badge": "COAST",
            "bio": "Synthetic verification set.",
            "meaning": "Every column scrolls one exact tile while the rest stay locked in place.",
            "outro_credit": "SORA LIN    /    HARBOR LIGHT",
        },
        "motion_events": events,
        "cinema_bars": [
            [[2, 0], [6, 50], [12, 50], [18, 116], [34, 116], [36, 0]],
        ],
        "scenes": [
            {
                "type": "disc", "start": 0.0, "end": 1.2,
                "media": ["p00", "p01"], "media_origin": 0.9,
                "label": "Harbor Light", "sent": "harbor", "reply": "light",
                "transition_sec": 0.2, "spin_deg_s": -118.0,
                "disc_exit_event": "E_PUNCH",
                "motion": {"iris": "E_IRIS", "lyrics": "E_LYR", "artist": "E_ART", "circle": "E_CIR"},
            },
            {
                "type": "library", "start": 1.2, "end": 2.6,
                "media": [f"p{i:02d}" for i in range(11)],
                "backdrop": "p09",
                "reel_starts30": [50, 62],
                "motion": {"grid": "E_GRID", "tile1": "E_T1", "tile2": "E_T2"},
            },
            {
                "type": "editorial", "start": 2.6, "end": 3.6,
                "media": ["p02"], "monochrome": True, "closing_title": "harbor light.",
                "motion": {"closing": "E_CLOSING", "credit_exit": "E_EXIT"},
            },
        ],
    }
    manifest = root / "ref4_synth.json"
    manifest.write_text(json.dumps(doc), encoding="utf-8")
    film = Film(load_project(manifest), 320, 240, 60)

    # 1. Verify 2-stage cinema letterbox plateaus (50 px & 116 px scaled to 240p)
    for frame60, expected_h1080 in [(18, 50), (48, 116)]:
        img = np.frombuffer(film.frame(frame60), np.uint8).reshape(240, 320, 3)
        dark = img.mean(axis=(1, 2)) < 10
        expected_px = expected_h1080 * 240 / 1080
        for edge in (dark, dark[::-1]):
            assert abs(int(np.argmin(edge)) - expected_px) <= 1, (frame60, expected_h1080)

    # 2. Verify isolated 1-tile column reels (col 2 up at f60=100, col 0 down at f60=124)
    for idx, start60 in enumerate([100, 124]):
        before = np.frombuffer(film.frame(start60), np.uint8).reshape(240, 320, 3).astype(float)
        after = np.frombuffer(film.frame(start60 + 12), np.uint8).reshape(240, 320, 3).astype(float)
        target_col = 2 if idx == 0 else 0
        for col, x in enumerate((109, 160, 211)):
            patch = before[115:139, x - 12:x + 12]
            change = np.abs(patch - after[115:139, x - 12:x + 12]).mean()
            if col != target_col:
                assert change < 0.1, f"Non-target column {col} moved ({change})"
            else:
                dy = -51 if col == 2 else 51
                shifted = np.abs(patch - after[115 + dy:139 + dy, x - 12:x + 12]).mean()
                assert change > 10 and shifted < change * 0.35, (start60, col, change, shifted)

    # 3. Verify progressive word-by-word Library description reveal
    early_lib = np.frombuffer(film.frame(88), np.uint8).reshape(240, 320, 3)[205:232, 70:250].astype(float)
    late_lib = np.frombuffer(film.frame(148), np.uint8).reshape(240, 320, 3)[205:232, 70:250].astype(float)
    assert np.abs(late_lib - early_lib).mean() > 1.5, "Library description did not progressively reveal"

    # 4. Verify 100% full-bleed monochrome editorial (no dark borders, non-zero contrast)
    ed = np.frombuffer(film.frame(196), np.uint8).reshape(240, 320, 3)
    assert ed[:, :8].mean() > 25 and ed[:, -8:].mean() > 25, "Editorial edges must be 100% full-bleed"
    assert ed.std() > 15, "Editorial frame lacks visual contrast"
    print("PASS: ref4-film v4 synthetic verification (2-stage cinema bars, isolated 1-tile column reels, word reveal, full-bleed editorial).")


if __name__ == "__main__":
    test_fonts()
    with tempfile.TemporaryDirectory(prefix=".test-", dir=ENGINE.parent) as temp:
        exercise(Path(temp))
        test_video_slots(Path(temp))
        test_ref4_film_v4(Path(temp))
    print("ALL SOCIAL-UI-EDIT ENGINE TESTS PASSED!")
