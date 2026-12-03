#!/usr/bin/env python3
# [Modified by Gemini - 2026-12-03] Portable OpenGL 3.3 CLI renderer for Gainmotion Skill #04 (os-world-lyric)
"""Render a JSON song manifest with an OpenGL 3.3 perspective compositor."""
import argparse
import bisect
import json
import math
import os
import subprocess
import sys
from pathlib import Path

_ENGINE_DIR = Path(__file__).resolve().parent
if str(_ENGINE_DIR) not in sys.path:
    sys.path.insert(0, str(_ENGINE_DIR))

from PIL import Image, ImageDraw, ImageOps

from art import PAPER, album, rgba, glow, heart, vinyl, pair, sitter, petal, spark
from materials import register, orbit, stars_icon
from compositor import Canvas, clip, ease, gl
from scenes import Scene

TYPES = (
    "title_card", "vscode_3d", "imessage_chat", "pages_document", "apple_notes",
    "vinyl_player", "calendar_card", "control_center_bento", "symbolic_poster", "lock_screen_outro",
)
DEFAULT_BG = ["#201c25", "#573a42", "#453039"]


def read_json(src):
    return json.loads(Path(src).read_text(encoding="utf-8-sig"))


def load_song(path):
    path = Path(path).resolve()
    song = read_json(path)
    root = path.parent

    def data(key):
        value = song[key]
        return read_json(root / value) if isinstance(value, str) else value

    lyrics = data("lyrics")
    song["lyrics"] = lyrics["lines"] if isinstance(lyrics, dict) else lyrics
    if "rms" in song:
        envelope = data("rms")
        values = envelope["rms_norm"]
        rate = envelope["fps"]
        if not values or rate <= 0:
            raise ValueError("RMS must have samples and a positive rate")

        def amplitude(t):
            idx = max(0, min(len(values) - 1, t * rate))
            lo = int(idx)
            return values[lo] + (values[min(lo + 1, len(values) - 1)] - values[lo]) * (idx - lo)

        song["amplitude"] = amplitude
    else:
        raise ValueError("Provide an RMS envelope with fps and rms_norm")

    for key in ["audio", "cover"]:
        if song.get(key):
            song[key] = str((root / song[key]).resolve())
    song["materials"] = {key: str((root / value).resolve()) for key, value in song.get("materials", {}).items()}
    if song.get("audio") and not Path(song["audio"]).is_file():
        raise FileNotFoundError(song["audio"])

    scenes = song["scenes"]
    if not scenes or scenes[0]["start"] != 0:
        raise ValueError("Timeline must start at zero")
    for i, s in enumerate(scenes):
        if s["type"] not in TYPES:
            raise ValueError("Unknown scene type " + s["type"])
        if s["end"] <= s["start"] or (i and abs(scenes[i - 1]["end"] - s["start"]) > 1e-7):
            raise ValueError("Scenes must be contiguous and have positive duration")
        s.setdefault("background", DEFAULT_BG)
    if abs(scenes[-1]["end"] - song["duration"]) > 1e-7:
        raise ValueError("Last scene must reach duration")
    return song


class Film:
    def __init__(self, song, w, h):
        self.s = song
        self.c = c = Canvas(w, h)
        print("OpenGL:", c.ctx.info["GL_RENDERER"], flush=True)
        for key, file in song["materials"].items():
            with Image.open(file) as img:
                c.add(key, img.convert("RGBA"))
        cover = album(song["title"], song["artist"], song["seed"], song.get("cover"))
        c.add("cover", cover)
        c.add("disc", vinyl(cover))
        c.add("heart", heart())
        c.add("sitter", sitter())
        c.add("sitterDark", sitter("#583d43"))
        c.add("pair", pair())
        c.add("petal", petal())
        c.add("aura", glow(208))
        c.add("shadow", glow(144, "#000000"))
        c.add("starbutton", stars_icon())
        c.add("orbit", orbit())
        star = rgba((96, 96))
        spark(ImageDraw.Draw(star), 48, 48, 45, "#ffe8b6")
        c.add("spark", star)
        circ = rgba((100, 100))
        ImageDraw.Draw(circ).ellipse((2, 2, 97, 97), fill="#f5c58a")
        c.add("round", circ)
        play = circ.copy()
        ImageDraw.Draw(play).polygon([(40, 29), (40, 69), (70, 49)], fill="#492e32")
        c.add("play", play)
        self.scenes = []
        self.starts = []
        for i, s in enumerate(song["scenes"]):
            register(c, s, song, i)
            self.scenes.append(Scene(c, s, song, i))
            self.starts.append(s["start"])
        self.pairs = set()
        for i in range(len(self.scenes) - 1):
            if self.scenes[i].s["type"] == "calendar_card" and self.scenes[i + 1].s["type"] == "control_center_bento":
                self.pairs.update((i, i + 1))

    def boundary(self, t):
        idx = max(0, bisect.bisect_right(self.starts, t) - 1)
        for k in [idx, idx + 1]:
            if k <= 0 or k >= len(self.starts):
                continue
            s = self.scenes[k]
            prev = self.scenes[k - 1]
            cut = self.starts[k]
            half = min(s.s.get("transition_s", 0.50) / 2, (prev.b - prev.a) * 0.31, (s.b - s.a) * 0.31)
            if half > 0 and cut - half <= t < cut + half:
                return idx, k, (t - cut + half) / (2 * half)
        return idx, None, 0

    def render_sample(self, t, target):
        c = self.c
        idx, k, p = self.boundary(t)

        def draw(fb, i_scene, offset=(0, 0), enter=False):
            fb.use()
            fb.clear(0, 0, 0, 1)
            c.ctx.enable(gl.BLEND)
            self.scenes[i_scene].paint(t, offset, enter, i_scene in self.pairs)

        if k is None:
            draw(target, idx)
            return
        effect = self.scenes[k].s.get("transition", "swipe")
        opts = {
            "swipe": (1, 0, 0),
            "slash": (-1, 0.17, 1),
            "lift": (0, -1, 2),
            "flash": (-1, 0, 3),
            "match": (0, 0, 4),
            "dissolve": (0.08, -0.04, 4),
            "iris": (0.13, -0.24, 5),
        }
        dx, dy, fx = opts[effect]
        q = ease(p)
        travel = 440 if fx != 1 else 745
        draw(c.scenes[0], k - 1, (dx * travel * q, dy * travel * q))
        draw(c.scenes[1], k, (-dx * travel * (1 - q), -dy * travel * (1 - q)), True)
        c.composite(target, p, fx)

    def fast(self, t):
        idx, k, _ = self.boundary(t)
        if k is not None:
            return True
        scene = self.scenes[idx]
        s = scene.s
        typ = s["type"]
        if typ in {"title_card", "vscode_3d", "pages_document"}:
            return True
        if typ == "imessage_chat":
            for ln, a, _ in s["groups"]:
                if abs(t - self.s["lyrics"][ln]["words"][a]["start"]) < 0.46:
                    return True
        if typ == "calendar_card":
            return t < scene.a + 1.05 or t > scene.b - 1.4
        if typ == "control_center_bento":
            return t < scene.a + 1.15
        return False

    def frame(self, t, fps, always=False):
        n = 6 if always or self.fast(t) else 1
        for i in range(n):
            dt = (((i + 0.5) / n) - 0.5) * 0.5 / fps
            tm = max(0, min(self.s["duration"] - 1e-8, t + dt))
            self.render_sample(tm, self.c.sub[i])
        return self.c.finish(n)

    def previews(self, folder, fps):
        folder.mkdir(parents=True, exist_ok=True)
        thumb = 262
        cols = min(5, len(self.scenes))
        sheet = Image.new("RGB", (cols * thumb, math.ceil(len(self.scenes) / cols) * (thumb + 33)), "#201b20")
        d = ImageDraw.Draw(sheet)
        for i, scene in enumerate(self.scenes):
            t = scene.s.get("preview", 0.5 * (scene.a + scene.b))
            im = Image.frombytes("RGB", (self.c.w, self.c.h), self.frame(t, fps))
            im.save(folder / (scene.s["type"] + f"_{i:02d}.jpg"), quality=95)
            pos = (i % cols * thumb, i // cols * (thumb + 33))
            sheet.paste(ImageOps.fit(im, (thumb, thumb)), pos)
            d.text((pos[0] + 7, pos[1] + thumb + 7), f"{t:.2f} s   {scene.s['type']}", fill=PAPER)
        sheet.save(folder / "preview_sheet.jpg", quality=94)

    def export(self, path, fps, always):
        c = self.c
        s = self.s
        n = round(s["duration"] * fps)
        if not math.isclose(n / fps, s["duration"], abs_tol=0.00001):
            raise ValueError("Duration must be representable at the specified fps")
        if not s.get("audio"):
            raise ValueError("Audio source (WAV or MP4) required for final render")
        path = Path(path)
        path.parent.mkdir(parents=True, exist_ok=True)
        tmp = path.with_name(path.stem + ".rendering.mp4")
        filters = ["aresample=44100"]
        if "tail_gain_db" in s:
            g = 10 ** (float(s["tail_gain_db"]) / 20) - 1
            start = s["duration"] - s["tail_gain_s"]
            phase = f"clip((t-{start})/{s['tail_gain_s']},0,1)"
            filters.append(f"volume='1+{g}*({phase})^2*(3-2*({phase}))':eval=frame")
        filters += ["alimiter=limit=0.76:attack=2:release=40:level=disabled:latency=1", "apad"]
        args = [
            "ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-f", "rawvideo", "-pixel_format", "rgb24",
            "-video_size", f"{c.w}x{c.h}", "-framerate", str(fps), "-i", "pipe:0", "-i", s["audio"],
            "-map", "0:v:0", "-map", "1:a:0",
            "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p,setparams=range=limited:color_primaries=bt709:color_trc=bt709:colorspace=bt709",
            "-c:v", "libx264", "-preset", "veryfast", "-crf", "16", "-threads:v", "4",
            "-color_range", "tv", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
            "-x264-params", "colorprim=bt709:transfer=bt709:colormatrix=bt709",
            "-af", ",".join(filters),
            "-ac", "2", "-ar", "44100", "-c:a", "aac", "-b:a", "192k", "-t", f"{s['duration']:.9f}",
            "-movflags", "+faststart", str(tmp),
        ]
        with subprocess.Popen(args, stdin=subprocess.PIPE) as ff:
            try:
                for i in range(n):
                    ff.stdin.write(self.frame(i / fps, fps, always))
                    if i % (fps * 2) == 0:
                        print(f"{i}/{n}", flush=True)
            finally:
                ff.stdin.close()
            if ff.wait():
                raise RuntimeError("FFmpeg render failed")
        os.replace(tmp, path)
        print("Saved", path, flush=True)


def main():
    p = argparse.ArgumentParser(description="Render a 10-scene interactive 3D OS lyric video with OpenGL 3.3.")
    p.add_argument("manifest", type=Path, help="Path to song manifest JSON.")
    g = p.add_mutually_exclusive_group(required=True)
    g.add_argument("--output", type=Path, help="Destination MP4 file path.")
    g.add_argument("--previews", type=Path, help="Destination folder for 10-scene preview stills and contact sheet.")
    p.add_argument("--width", type=int, default=1080, help="Output width (even integer, default 1080).")
    p.add_argument("--height", type=int, default=1080, help="Output height (even integer, default 1080).")
    p.add_argument("--fps", type=int, default=60, help="Output frame rate (default 60).")
    p.add_argument("--full-shutter", action="store_true", help="Use 6x subframe shutter integration across every frame.")
    args = p.parse_args()
    if min(args.width, args.height, args.fps) <= 0 or args.width % 2 or args.height % 2:
        p.error("positive fps and even dimensions required")
    film = Film(load_song(args.manifest), args.width, args.height)
    if args.previews:
        film.previews(args.previews, args.fps)
    else:
        film.export(args.output, args.fps, args.full_shutter)


if __name__ == "__main__":
    main()
