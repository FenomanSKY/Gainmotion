"""[Modified by Gemini - 2026-12-06] Portable unit & integration tests for Gainmotion Skill #11 (noir-halation-lyric v2 Hybrid 2D/3D GPU Engine)."""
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
from score import load_score
from typography import font_files


CLI = ENGINE_DIR / "render.py"


class NoirHalation3DOneTakeTest(unittest.TestCase):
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
        for mutation in ("width", "type", "swash", "time", "color", "camera_mode"):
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
            elif mutation == "camera_mode":
                data["camera_mode"] = "invalid_cam"
            self.save(data)
            with self.subTest(mutation=mutation), self.assertRaises(ValueError):
                load_score(self.score, True)

    def test_02_portability_and_cross_os_fonts(self):
        self.assertTrue(all(Path(p).is_file() for p in font_files().values()))
        private_pat = re.compile(r'["\'][A-Za-z]:[/\\](?:Users|Project)|["\']/Users/|["\']/home/')
        for fpath in list(ENGINE_DIR.glob("*.py")) + list(ENGINE_DIR.glob("*.frag")):
            text = fpath.read_text(encoding="utf-8")
            self.assertIsNone(private_pat.search(text), f"Personal absolute path leaked in {fpath.name}")

    def test_03_3d_extrusion_bevel_and_continuous_camera(self):
        cfg = load_score(self.score, True)
        studio = Studio(cfg)
        try:
            # Verify camera moves continuously across frames (non-zero 3D speed, zero abrupt teleports)
            speeds = [studio.world.rig.sample(t).speed for t in np.linspace(0.05, 0.75, 15)]
            self.assertGreater(max(speeds), 0.15, "3D camera should continuously glide/dolly")
            self.assertTrue(all(s > 0.01 for s in speeds), f"Camera stalled: {speeds}")

            # Verify 14-slice 3D geometry emits both front (sliceFrac==0) and bevel side (sliceFrac>0) vertices
            cam, items = studio.world.evaluate_3d(0.25)
            self.assertGreaterEqual(len(items), 1)
            verts = studio._build_3d_vertices(cam, items)
            self.assertGreater(len(verts), 60)
            front_count = int(np.sum(verts[:, 6] < 0.001))
            side_count = int(np.sum(verts[:, 6] >= 0.001))
            self.assertGreater(front_count, 0)
            self.assertGreater(side_count, front_count * 5, "Expected multi-slice 3D extruded bevel walls")
        finally:
            studio.close()

    def test_04_preview_without_audio(self):
        preview = self.root / "key frames"
        self.call("--previews-only", "--qa-dir", str(preview))
        pics = sorted(preview.glob("*.png"))
        self.assertGreaterEqual(len(pics), 2)
        self.assertFalse((self.root / "film.mp4").exists())
        images = [np.asarray(Image.open(p)) for p in pics]
        self.assertEqual(images[0].shape, (242, 322, 3))
        self.assertGreater(max(im.max() for im in images), 220)
        self.assertTrue(all(im.mean() >= 11.0 for im in images))

    def test_05_encode_bt709_sync_and_video_qa(self):
        with wave.open(str(self.project / "tone sample.wav"), "wb") as f:
            f.setparams((2, 2, 44100, 0, "NONE", ""))
            t = np.arange(35280) / 44100
            f.writeframes(
                np.int16(10000 * np.stack((np.sin(2 * np.pi * 330 * t), np.sin(2 * np.pi * 331 * t)), axis=1)).tobytes()
            )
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

    def test_06_real_video_and_still_photo_parallax_fullbleed(self):
        vid = self.project / "moving test.mp4"
        subprocess.run(
            [
                "ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "testsrc2=size=160x120:rate=30:duration=0.8",
                "-c:v", "libx264", "-pix_fmt", "yuv420p", str(vid),
            ],
            check=True,
        )
        photo = self.project / "still moon.jpg"
        img = Image.new("RGB", (320, 240), (36, 44, 58))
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
            self.assertGreater(float(np.std(arr)), 14.0, f"Low detail on real media frame {pic.name}")
            # Corners must stay full-bleed (no pure 0 black triangles from 3D camera roll/parallax)
            for cy, cx in ((4, 4), (4, arr.shape[1] - 5), (arr.shape[0] - 5, 4), (arr.shape[0] - 5, arr.shape[1] - 5)):
                self.assertGreaterEqual(float(arr[cy, cx].mean()), 10.0, f"Corner black leak at ({cx},{cy}) in {pic.name}")

    def test_07_final_invert_preserves_long_line_in_3d_frustum(self):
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
            look = studio.world.evaluate_look(0.67)
            self.assertEqual(look.inverse, 1)
            cam, items = studio.world.evaluate_3d(0.67)
            verts = studio._build_3d_vertices(cam, items)
            pts = np.concatenate([verts[:, 0:3], np.ones((len(verts), 1), dtype=np.float32)], axis=1)
            clip = (cam.vp @ pts.T).T
            ndc_x = clip[:, 0] / np.maximum(1e-5, clip[:, 3])
            self.assertTrue(np.all((ndc_x >= -0.96) & (ndc_x <= 0.96)), f"3D text clipped: [{ndc_x.min():.2f}, {ndc_x.max():.2f}]")
        finally:
            studio.close()

    def test_08_all_extended_segment_types_and_fallback_plates(self):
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

    def test_09_hybrid_2d_on_footage_and_3d_in_void(self):
        """Prove mathematically: footage frame has ZERO 3D bevel (G==0), void frame has bold 3D silver bevel (G>0)."""
        photo = self.project / "still scene.jpg"
        Image.new("RGB", (320, 240), (42, 48, 56)).save(photo, quality=92)
        self.data["duration_s"] = 1.6
        self.data["segments"] = [
            {
                "type": "beat_flash",
                "start_s": 0.0,
                "end_s": 0.8,
                "words": [{"text": "Void", "swash_indices": [0], "size_rel": 0.14, "start_s": 0.05, "end_s": 0.8}],
            },
            {
                "type": "eye_scramble",
                "start_s": 0.8,
                "end_s": 1.6,
                "text": "FOOTAGE",
                "size_rel": 0.06,
                "footage_path": photo.name,
                "footage_gain": 0.9,
            },
        ]
        self.save(self.data)
        cfg = load_score(self.score, True)
        studio = Studio(cfg)
        try:
            # 1. Void frame at t = 0.25s (frame 15): MUST have 3D bevel pixels in G channel!
            studio.render(15, preview=True)
            void_buf = np.frombuffer(studio.letters_accum.read(components=4, dtype="f2"), dtype=np.float16).reshape(cfg["height"], cfg["width"], 4)
            void_bevel_px = int(np.sum(void_buf[:, :, 1] > 0.06))
            self.assertGreater(void_bevel_px, 40, f"Expected 3D bevel pixels in void, got {void_bevel_px}")

            # 2. Footage frame at t = 1.30s (frame 78): MUST have STRICTLY ZERO 3D bevel pixels in G channel!
            studio.render(78, preview=True)
            foot_buf = np.frombuffer(studio.letters_accum.read(components=4, dtype="f2"), dtype=np.float16).reshape(cfg["height"], cfg["width"], 4)
            self.assertGreater(float(foot_buf[:, :, 0].max()), 0.5, "Expected crisp 2D text in R channel on footage")
            self.assertEqual(float(foot_buf[:, :, 1].max()), 0.0, "Forbidden 3D bevel pixels leaked onto footage frame!")
        finally:
            studio.close()

    def test_10_r2_sculptural_3d_portal_and_tidy_2d_print(self):
        """Verify R2 sculptural 3D monolith/portal in void + strictly flat 2D negative-space print on real footage."""
        photo = self.project / "negative_space_plate.jpg"
        Image.new("RGB", (320, 240), (38, 44, 52)).save(photo, quality=92)
        self.data["duration_s"] = 2.0
        self.data["segments"] = [
            {
                "type": "sculpture_3d",
                "start_s": 0.0,
                "end_s": 1.0,
                "monoliths": [{
                    "text": "O", "font_style": "monumental", "size_rel": 0.44, "scale": 2.4,
                    "pos_offset": [0.0, 0.0, 1.2], "depth": 0.20, "face_gain": 0.40,
                    "start_s": 0.0, "end_s": 1.0,
                }],
                "lines": [{
                    "text": "BaLLroom", "swash_indices": [0, 3], "font_style": "serif_swash",
                    "size_rel": 0.09, "align": "center", "x_rel": 0.5, "y_rel": 0.5,
                    "start_s": 0.0, "end_s": 1.0,
                }],
                "camera_keys": [
                    {"t_s": 0.0, "yaw_deg": -12.0, "dist": 3.2},
                    {"t_s": 1.0, "yaw_deg": 6.0, "dist": 1.6},
                ],
            },
            {
                "type": "editorial_2d_print",
                "start_s": 1.0,
                "end_s": 2.0,
                "footage_path": photo.name,
                "footage_gain": 0.95,
                "lines": [{
                    "text": "tonight", "swash_indices": [0], "font_style": "serif_swash",
                    "size_rel": 0.08, "align": "left", "x_rel": 0.08, "y_rel": 0.78,
                    "start_s": 1.0, "end_s": 2.0,
                }],
            },
        ]
        self.save(self.data)
        cfg = load_score(self.score, True)
        studio = Studio(cfg)
        try:
            # Void portal frame: strong metallic bevel & monumental ring coverage
            studio.render(18, preview=True)
            vbuf = np.frombuffer(studio.letters_accum.read(components=4, dtype="f2"), dtype=np.float16).reshape(cfg["height"], cfg["width"], 4)
            self.assertGreater(int(np.sum(vbuf[:, :, 1] > 0.08)), 250, "Expected strong 3D portal metallic bevel")
            self.assertGreater(float(vbuf[:, :, 0].max()), 0.7, "Expected glowing swash core inside portal")

            # Tidy negative-space 2D footage frame: strictly zero 3D bevel, text stays in lower-left quadrant
            studio.render(96, preview=True)
            fbuf = np.frombuffer(studio.letters_accum.read(components=4, dtype="f2"), dtype=np.float16).reshape(cfg["height"], cfg["width"], 4)
            self.assertEqual(float(fbuf[:, :, 1].max()), 0.0, "3D bevel leaked into editorial_2d_print!")
            h, w = cfg["height"], cfg["width"]
            # Engine uses top-down FBO rows (row 0 = top of screen, row h-1 = bottom of screen)
            lower_left_ink = float(fbuf[int(h * 0.55):, : int(w * 0.65), 0].max())
            upper_right_ink = float(fbuf[: int(h * 0.45), int(w * 0.55):, 0].max())
            self.assertGreater(lower_left_ink, 0.5, "Expected crisp 2D negative-space ink in lower-left")
            self.assertLess(upper_right_ink, 0.02, "Negative-space 2D ink should not cover upper-right subject!")
        finally:
            studio.close()


if __name__ == "__main__":
    unittest.main(verbosity=2)
