"""[Modified by Gemini - 2026-12-05] Portable unit & integration tests for Gainmotion Skill #11 (noir-halation-lyric)."""
import copy
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import unittest
import wave

import numpy as np
from PIL import Image, ImageDraw

ENGINE_DIR = Path(__file__).resolve().parent
if str(ENGINE_DIR) not in sys.path:
    sys.path.insert(0, str(ENGINE_DIR))

from gpu import Studio
from qa_tools import default_video_qa, measure, probe
from score import evaluate, load_score
from typography import font_files


CLI = ENGINE_DIR / "render.py"


class NoirHalationEngineTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.project = self.root / "portable score"
        self.project.mkdir()
        self.score = self.project / "score.json"
        self.data = {
            "duration_s": 0.8,
            "width": 322,
            "height": 242,
            "fps": 60,
            "audio_path": "tone sample.wav",
            "segments": [
                {
                    "type": "beat_flash",
                    "start_s": 0.0,
                    "end_s": 0.53,
                    "words": [
                        {
                            "text": "Velvet",
                            "swash_indices": [0],
                            "size_rel": 0.13,
                            "start_s": 0.03,
                            "end_s": 0.53,
                            "flash_white_s": 0.034,
                            "invert_s": 0.034,
                        }
                    ],
                },
                {"type": "dark_breath", "start_s": 0.53, "end_s": 0.8},
            ],
        }
        self.save(self.data)

    def save(self, value):
        self.score.write_text(json.dumps(value), encoding="utf-8")

    def call(self, *args):
        return subprocess.run(
            [sys.executable, "-I", "-B", str(CLI), "--manifest", str(self.score), "--out", str(self.root / "film.mp4"), *args],
            check=True,
            cwd=self.root,
            capture_output=True,
        )

    def test_01_manifest_validation(self):
        for mutation in ("width", "type", "swash", "time", "color"):
            data = copy.deepcopy(self.data)
            if mutation == "width":
                data["width"] = 321
            elif mutation == "type":
                data["segments"][0]["type"] = "misspelled"
            elif mutation == "swash":
                data["segments"][0]["words"][0]["swash_indices"] = [22]
            elif mutation == "time":
                data["segments"][0]["end_s"] = 9.0
            elif mutation == "color":
                data["theme"] = {"bg_hex": "broken"}
            self.save(data)
            with self.subTest(mutation=mutation), self.assertRaises(ValueError):
                load_score(self.score, True)

    def test_02_portability_and_cross_os_fonts(self):
        self.assertTrue(all(Path(p).is_file() for p in font_files().values()))
        private_pat = re.compile(r'["\'][A-Za-z]:[/\\](?:Users|Project)|["\']/Users/|["\']/home/')
        for fpath in list(ENGINE_DIR.glob("*.py")) + list(ENGINE_DIR.glob("*.frag")) + list((ENGINE_DIR / "songs").glob("*.json")):
            text = fpath.read_text(encoding="utf-8")
            self.assertIsNone(private_pat.search(text), f"Personal absolute path leaked in {fpath.name}")

    def test_03_preview_without_audio(self):
        preview = self.root / "key frames"
        self.call("--previews-only", "--qa-dir", str(preview))
        pics = sorted(preview.glob("*.png"))
        self.assertGreaterEqual(len(pics), 2)
        self.assertFalse((self.root / "film.mp4").exists())
        images = [np.asarray(Image.open(p)) for p in pics]
        self.assertEqual(images[0].shape, (242, 322, 3))
        self.assertGreater(max(im.max() for im in images), 230)
        self.assertTrue(all(im.mean() >= 11.0 for im in images))

    def test_04_encode_bt709_sync_and_video_qa(self):
        with wave.open(str(self.project / "tone sample.wav"), "wb") as f:
            f.setparams((2, 2, 44100, 0, "NONE", ""))
            t = np.arange(35280) / 44100
            f.writeframes(np.int16(10000 * np.stack((np.sin(2 * np.pi * 330 * t), np.sin(2 * np.pi * 331 * t)), axis=1)).tobytes())
        self.call("--encoder", "x264")
        out = self.root / "film.mp4"
        p, m = probe(out), measure(out)
        self.assertEqual((p["frames"], p["width"], p["height"], p["drift_ms"]), (48, 322, 242, 0.0))
        self.assertEqual(p["colors"], ["bt709"] * 3)
        self.assertGreaterEqual(m["min_luma"], 11.0)
        self.assertEqual(m["dark_lt10_frames"], 0)
        self.assertTrue(-3.5 <= p["audio_peak_db"] <= -1.5)
        vqa = default_video_qa()
        if vqa and vqa.is_file():
            res = json.loads(subprocess.check_output([sys.executable, "-I", "-B", str(vqa), str(out)], text=True))
            self.assertEqual(res.get("failed", []), [])

    def test_05_real_video_and_still_photo_playback(self):
        vid = self.project / "moving test.mp4"
        subprocess.run(
            ["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "testsrc2=size=160x120:rate=30:duration=0.8",
             "-c:v", "libx264", "-pix_fmt", "yuv420p", str(vid)],
            check=True,
        )
        photo = self.project / "still moon.jpg"
        img = Image.new("RGB", (320, 240), (24, 30, 42))
        dr = ImageDraw.Draw(img)
        dr.ellipse([110, 40, 210, 140], fill=(220, 224, 232))
        img.save(photo, quality=92)

        self.data["duration_s"] = 1.6
        self.data["segments"] = [
            {
                "type": "eye_scramble",
                "start_s": 0.0,
                "end_s": 0.8,
                "text": "DECEMBER",
                "size_rel": 0.05,
                "footage_path": vid.name,
                "footage_offset_s": 0.1,
                "footage_crop": [0.5, 0.5, 1.1],
                "footage_gain": 0.95,
                "use_eye_tint": True,
            },
            {
                "type": "silver_coda",
                "start_s": 0.8,
                "end_s": 1.6,
                "text": "WINTER",
                "size_rel": 0.08,
                "footage_path": photo.name,
                "footage_crop": [0.5, 0.48, 1.06],
                "footage_gain": 0.75,
                "epilogue": "ARCHIVE",
            },
        ]
        self.save(self.data)
        preview = self.root / "real_media_frames"
        self.call("--previews-only", "--qa-dir", str(preview))
        pics = sorted(preview.glob("*.png"))
        self.assertGreaterEqual(len(pics), 2)
        for pic in pics:
            arr = np.asarray(Image.open(pic))
            self.assertGreater(float(np.std(arr)), 15.0, f"Low detail on real media frame {pic.name}")

    def test_06_final_invert_preserves_long_line(self):
        self.data["segments"] = [
            {
                "type": "scattered_finale",
                "start_s": 0.0,
                "end_s": 0.8,
                "scramble_start_s": 0.02,
                "scramble_dur_s": 0.2,
                "climax_invert": {"start_s": 0.6, "dur_s": 0.12},
                "lines": [{"text": "THROUGH THE WINTER", "size_rel": 0.058, "y_rel": 0.53, "font_style": "sans_bold"}],
            }
        ]
        self.save(self.data)
        cfg = load_score(self.score, True)
        studio = Studio(cfg)
        try:
            vertices, look = evaluate(cfg, studio.types, 0.67)
            self.assertEqual(look.inverse, 1)
            x = np.array(vertices)[:, 0]
            self.assertTrue(np.all((x >= 0.025 * cfg["width"]) & (x <= 0.975 * cfg["width"])))
        finally:
            studio.close()

    def test_07_all_extended_segment_types_and_fallback_plates(self):
        self.data["duration_s"] = 2.4
        self.data["segments"] = [
            {
                "type": "projector_roll",
                "start_s": 0.0,
                "end_s": 0.4,
                "plate": "empty_hallway_floor",
                "words": [{"text": "Floor", "swash_indices": [0], "start_s": 0.0, "end_s": 0.4, "size_rel": 0.13, "blur_px": 90.0}],
            },
            {
                "type": "darkroom_interlude",
                "start_s": 0.4,
                "end_s": 0.8,
                "clips": [{"start_s": 0.4, "end_s": 0.8, "plate": "contact_sheet_memories"}],
                "captions": [{"text": "REEL 02", "start_s": 0.45, "end_s": 0.78, "size_rel": 0.03}],
            },
            {
                "type": "duet_echo",
                "start_s": 0.8,
                "end_s": 1.2,
                "plate": "macro_eye_winter",
                "lines": [{"text": "Miss Your Face", "swash_indices": [0], "start_s": 0.8, "end_s": 1.2, "size_rel": 0.09, "sub_text": "IN MY HEAD"}],
            },
            {
                "type": "crescendo_strobe",
                "start_s": 1.2,
                "end_s": 1.6,
                "beats": [{"text": "LEARNED", "start_s": 1.2, "end_s": 1.6, "size_rel": 0.11, "plate": "ballroom_chandelier", "invert_mode": 4, "invert_s": 0.05}],
            },
            {
                "type": "editorial_spread",
                "start_s": 1.6,
                "end_s": 2.0,
                "hero_text": "Rose",
                "hero_swash_indices": [0],
                "hero_size_rel": 0.16,
                "warmth": 0.85,
                "clips": [{"start_s": 1.6, "end_s": 2.0, "plate": "rose_doorway"}],
                "ribbons": [{"text": "PERFECT HOUSE", "start_s": 1.6, "end_s": 2.0, "size_rel": 0.03, "y_rel": 0.24}],
            },
            {
                "type": "silver_coda",
                "start_s": 2.0,
                "end_s": 2.4,
                "text": "DECEMBER",
                "size_rel": 0.07,
                "plate": "frozen_lake_moon",
                "epilogue": "WINTER ARCHIVE",
            },
        ]
        self.save(self.data)
        preview = self.root / "ext_frames"
        self.call("--previews-only", "--qa-dir", str(preview))
        pics = sorted(preview.glob("*.png"))
        self.assertGreaterEqual(len(pics), 6)
        for p in pics:
            im = np.asarray(Image.open(p))
            self.assertGreaterEqual(im.mean(), 11.0, f"Frame {p.name} too dark: {im.mean():.2f}")


if __name__ == "__main__":
    unittest.main(verbosity=2)
