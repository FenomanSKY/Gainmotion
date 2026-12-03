#!/usr/bin/env python3
# [Modified by Gemini - 2026-12-03] Standalone unit & genericity test suite for Gainmotion Skill #04 (os-world-lyric)
"""Exercise all 10 OS scenes, cross-OS font resolution, showcase manifest portability, and a synthetic second-song AAC/BT.709 render."""
import json
import subprocess
import sys
import tempfile
import unittest
import wave
from pathlib import Path

ROOT = Path(__file__).resolve().parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import numpy as np
from PIL import Image, ImageDraw

from art import FONT_CANDIDATES, font
from render import Film, TYPES, load_song


class OsWorldLyricEngineTests(unittest.TestCase):
    def test_font_roles_and_10_scene_registry(self):
        self.assertEqual(len(TYPES), 10)
        for face in FONT_CANDIDATES:
            f = font(face, 24)
            self.assertIsNotNone(f, f"Font face '{face}' failed to load")

    def test_showcase_manifest_portability(self):
        manifest = ROOT / "songs" / "perfection.json"
        self.assertTrue(manifest.is_file(), "Missing showcase manifest songs/perfection.json")
        song = load_song(manifest)
        self.assertEqual(song["title"], "Perfection")
        self.assertEqual(len(song["scenes"]), 10)
        self.assertEqual({s["type"] for s in song["scenes"]}, set(TYPES))
        self.assertEqual(len(song["lyrics"]), 12)
        self.assertAlmostEqual(song["duration"], 53.6, places=4)
        self.assertTrue(Path(song["audio"]).is_file(), "Relative showcase audio source missing")

    def test_synthetic_second_song_all_10_scenes_and_mp4(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            data = json.loads((ROOT / "songs" / "northern_tide.json").read_text(encoding="utf-8"))
            data["audio"] = "demo.wav"
            symbol = Image.new("RGBA", (200, 200))
            d = ImageDraw.Draw(symbol)
            d.polygon([(100, 12), (133, 103), (172, 167), (100, 139), (31, 169), (69, 101)], fill="#93c5e2")
            symbol.save(root / "compass.png")
            data["materials"] = {"heart": "compass.png"}
            manifest = root / "manifest.json"
            manifest.write_text(json.dumps(data), encoding="utf-8")
            with wave.open(str(root / "demo.wav"), "wb") as w:
                w.setparams((2, 2, 44100, 0, "NONE", "not compressed"))
                t = np.arange(441000) / 44100.0
                mono = np.int16(4800 * np.sin(2 * np.pi * 220 * t))
                w.writeframes(np.column_stack((mono, mono)).tobytes())
            song = load_song(manifest)
            film = Film(song, 320, 180)
            self.assertEqual({s.s["type"] for s in film.scenes}, set(TYPES))
            self.assertEqual(film.c.assets["heart"][1:], (200, 200))
            self.assertEqual(song["lyrics"][11]["text"], "Landfall")
            self.assertNotEqual(song["amplitude"](0.1), song["amplitude"](0.6))
            means = []
            for i in range(10):
                a = np.frombuffer(film.frame(i + 0.44, 24), np.uint8).astype(float)
                b = np.frombuffer(film.frame(i + 0.66, 24), np.uint8).astype(float)
                self.assertGreater(a.std(), 8, film.scenes[i].s["type"])
                self.assertGreater(np.abs(a - b).mean(), 0.12, film.scenes[i].s["type"])
                means.append(a.mean())
            self.assertGreater(max(means) - min(means), 18)
            out = root / "test.mp4"
            film.export(out, 24, False)
            info = json.loads(subprocess.check_output(["ffprobe", "-v", "error", "-show_streams", "-of", "json", str(out)]))
            v, a = info["streams"]
            self.assertEqual((v["width"], v["height"], v["nb_frames"]), (320, 180, "240"))
            self.assertEqual((v["codec_name"], v["avg_frame_rate"], v["color_space"]), ("h264", "24/1", "bt709"))
            self.assertEqual((v["color_transfer"], v["color_primaries"]), ("bt709", "bt709"))
            self.assertEqual((a["codec_name"], a["channels"], a["sample_rate"]), ("aac", 2, "44100"))
            self.assertEqual(float(v["duration"]), float(a["duration"]))


if __name__ == "__main__":
    suite = unittest.defaultTestLoader.loadTestsFromTestCase(OsWorldLyricEngineTests)
    result = unittest.TextTestRunner(verbosity=2).run(suite)
    if result.wasSuccessful():
        print("\nALL OS-WORLD-LYRIC ENGINE TESTS PASSED!")
    raise SystemExit(0 if result.wasSuccessful() else 1)
