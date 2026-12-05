# [Modified by Gemini - 2026-12-05] Hybrid 12-scene choreography: Codex's PCHIP spline + cue retargeting + exact screen-space mask transitions fused with Gemini's zero-pause fluidity, bold white-bordered medallions & dark-outlined arc text, luminous horizon mirror split, & pure vector icons
"""Twelve linked GPU camera worlds with shape-preserving PCHIP splines and seamless mask transitions."""
from __future__ import annotations

import bisect
import json
import math
from pathlib import Path
from typing import Any

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from art import draw_vector_icon, font, mix
from gpu import GPU, IDENTITY, NORMAL, transform, translate
from plates import Plates, wrap


def sat(v: float) -> float:
    return max(0.0, min(1.0, float(v)))


def phase(t: float, a: float, b: float) -> float:
    return sat((t - a) / max(1e-5, b - a))


def ease(t: float, a: float, b: float) -> float:
    x = phase(t, a, b)
    return x * x * (3.0 - 2.0 * x)


def typed(text: str, t: float, a: float, b: float) -> int:
    ts = round(t * 60.0) / 60.0
    return min(len(text), int(phase(ts, a, b) * len(text) + 0.35))


def interp(a: float, b: float, q: float) -> float:
    return a + (b - a) * q


class CameraSpline:
    """Shape-preserving cubic PCHIP interpolation with independent tangents per camera axis."""

    def __init__(self, keys: list[tuple[float, ...]]) -> None:
        a = np.asarray(keys, float)
        self.x = a[:, 0]
        self.y = a[:, 1:]
        self.h = np.diff(self.x)
        delta = np.diff(self.y, axis=0) / self.h[:, None]
        self.tan = np.zeros_like(self.y)
        self.tan[0] = delta[0]
        self.tan[-1] = delta[-1]
        for i in range(1, len(a) - 1):
            prev, nxt = delta[i - 1], delta[i]
            moving = prev * nxt > 0
            w1 = 2.0 * self.h[i] + self.h[i - 1]
            w2 = self.h[i] + 2.0 * self.h[i - 1]
            self.tan[i, moving] = (w1 + w2) / (w1 / prev[moving] + w2 / nxt[moving])

    def __call__(self, t: float) -> np.ndarray:
        i = max(0, min(len(self.h) - 1, bisect.bisect_right(self.x, t) - 1))
        u = sat((t - self.x[i]) / self.h[i])
        v = 1.0 - u
        return (
            (1.0 + 2.0 * u) * v * v * self.y[i]
            + u * v * v * self.h[i] * self.tan[i]
            + u * u * (3.0 - 2.0 * u) * self.y[i + 1]
            - u * u * v * self.h[i] * self.tan[i + 1]
        )


class Worlds:
    """Choreographs all 12 contiguous OS, vector atlas & editorial broadsheet scenes."""

    def __init__(self, g: GPU, m: dict[str, Any]) -> None:
        self.g = g
        self.m = m
        self.s = list(m["scenes"].values())
        self.starts = [s["start"] for s in self.s]
        self.ends = [s["end"] for s in self.s]
        self.a = a = Plates(m)
        self.p = p = a.p
        self.w = a.white
        self.ink = a.ink
        self.meta = m["meta"]

        self.tex: dict[Any, Any] = {k: g.upload(k, v) for k, v in a.built.items()}
        for k, img in {
            "land": a.land,
            "cover": a.cover,
            "avatar": a.avatar,
            "wood": a.wood,
            **a.maps,
            **{f"photo{j}": im for j, im in enumerate(a.photos)},
        }.items():
            self.tex[k] = g.upload(k, img)
        self.nphotos = len(a.photos)

        # Pure vector procedural sprites (zero missing-glyph boxes!)
        for style in ("folder", "file", "video", "cone", "pin", "spark", "shadow", "bar", "med_shadow", "horizon_glow", "sun_icon"):
            im = Image.new("RGBA", (192, 192), (0, 0, 0, 0))
            d = ImageDraw.Draw(im, "RGBA")
            if style == "folder":
                c = p["folder_blue"]
                d.rounded_rectangle((15, 43, 98, 95), 9, fill=mix(c, self.ink, 0.28))
                d.rounded_rectangle((15, 57, 178, 158), 10, fill=mix(c, self.ink, 0.26))
                d.rounded_rectangle((15, 70, 178, 160), 10, fill=c)
                for y in range(79, 151):
                    d.line((20, y, 173, y), fill=mix(c, self.w, 0.20 * (1.0 - (y - 79) / 72.0)), width=1)
            elif style == "file":
                d.polygon([(47, 18), (111, 18), (150, 57), (150, 174), (47, 174)], fill=mix(self.w, p["folder_blue"], 0.18))
                d.polygon([(111, 18), (111, 57), (150, 57)], fill=p["folder_blue"])
                for y in range(86, 143, 17):
                    d.line((64, y, 132, y), fill=p["vscode_active_line"], width=4)
            elif style == "video":
                d.rounded_rectangle((14, 43, 178, 147), 12, fill=p["vscode_code_dim"])
                d.polygon([(83, 70), (83, 123), (123, 96)], fill=self.w)
                for x in range(25, 171, 21):
                    for y in (49, 132):
                        d.rectangle((x, y, x + 10, y + 8), fill=self.ink)
            elif style == "cone":
                for y in range(21, 149):
                    r = 8.0 + (y - 21) * 0.35
                    d.line((96 - r, y, 96 + r, y), fill=self.w if 48 < y < 68 or 94 < y < 118 else p["vlc_orange"], width=2)
                d.rounded_rectangle((29, 145, 163, 165), 7, fill=mix(p["vlc_orange"], self.ink, 0.14))
            elif style == "pin":
                d.ellipse((6, 6, 186, 186), fill=self.ink, outline=self.w, width=8)
                d.ellipse((18, 18, 174, 174), outline=mix(self.w, p["map_night_accent"], 0.35), width=2)
                mono = self.meta["monogram"]
                f = font("black", min(78, int(215 / max(1, len(mono)))))
                d.text((96, 96), mono, font=f, fill=self.w, anchor="mm")
            elif style == "spark":
                d.line([(13, 155), (64, 71), (59, 131), (125, 28), (105, 112), (177, 46)], fill=self.w, width=6, joint="curve")
            elif style == "shadow":
                for k in range(30):
                    d.rounded_rectangle((k, k, 191 - k, 191 - k), 6, fill=(*self.ink, round(3 + 108 * (k / 30.0) ** 1.6)))
            elif style == "med_shadow":
                d.ellipse((24, 24, 168, 168), fill=(0, 0, 0, 150))
                im = im.filter(ImageFilter.GaussianBlur(radius=14))
            elif style == "horizon_glow":
                # Luminous horizontal seam glow for Scene 6 mirror split (Gemini visual polish!)
                for y in range(192):
                    dist = abs(y - 96.0) / 96.0
                    a_val = int(round(225.0 * math.exp(-((dist / 0.24) ** 2))))
                    if a_val > 1:
                        col = mix(p["map_night_accent"], (255, 255, 255), math.exp(-((dist / 0.08) ** 2)))
                        d.line((0, y, 192, y), fill=(*col, a_val))
            elif style == "sun_icon":
                draw_vector_icon(d, "sun", 96, 96, 128, self.w, w=12)
            else:
                d.rounded_rectangle((1, 1, 190, 190), 28, fill=p["quick_bg"], outline=p["google_pill"], width=2)
            self.tex[style] = g.upload(style, im)

        self.arc: dict[tuple[int, int], Any] = {}
        self.arc_segments: dict[tuple[int, int], tuple[float, float]] = {}
        for idx in (4, 7):
            self.make_arc(idx)
        self.make_paths()

        self.drawers = [
            self.desktop,
            self.google,
            self.explorer,
            self.ide,
            self.ring,
            self.trail,
            self.quick,
            self.monument,
            self.columns,
            self.social,
            self.lyrics,
            self.desk,
        ]
        self.parent = IDENTITY
        env_path = m["meta"].get("rms_path")
        if env_path and Path(env_path).is_file():
            envelope = json.loads(Path(env_path).read_text(encoding="utf-8-sig"))
            self.rms = np.asarray(envelope.get("rms", [0.35]), float)
            self.rms_fps = float(envelope.get("fps", 60))
        else:
            # Smooth synthetic beat pulse when rms_path is omitted
            n_pts = max(60, int(round(float(m["meta"]["duration_s"]) * 60)))
            tt = np.linspace(0.0, float(m["meta"]["duration_s"]), n_pts)
            self.rms = 0.28 + 0.36 * (0.5 + 0.5 * np.sin(tt * math.tau * 2.0)) ** 2
            self.rms_fps = 60.0

        self.whips = self.starts[1:] + [
            self.s[0]["whip_start"],
            self.s[1]["zoom_pill_start"],
            self.s[2]["vlc_enter"],
            self.s[7]["card_exit"],
            self.s[8]["pan_start"],
        ]

    def shutter_samples(self, t: float) -> int:
        return 6 if any(abs(t - cue) < 0.20 for cue in self.whips) else 4

    def make_arc(self, idx: int) -> None:
        """Build bold dark-outlined radial arc word textures (popping cleanly over both day & night maps!)."""
        words = self.s[idx]["ring_words"]
        rad = 204.0
        size = 54
        f = font("black", size * 2)
        texts = [v["text"].upper() for v in words]
        lengths = [f.getlength(x) / 2.0 + 3.0 * len(x) for x in texts]
        space = 20.0
        total = (sum(lengths) + space * max(0, len(words) - 1)) / rad
        fit = min(1.0, math.radians(300.0) / max(0.001, total))
        ang = -math.pi / 2.0 - total * fit / 2.0
        for j, w in enumerate(texts):
            im = Image.new("RGBA", (1024, 1024), (0, 0, 0, 0))
            unit = 2.0
            start = ang
            for ch in w:
                step = (f.getlength(ch) / 2.0 + 3.0) / rad * fit
                theta = ang + step / 2.0
                tile = Image.new("RGBA", (148, 160), (0, 0, 0, 0))
                dr = ImageDraw.Draw(tile, "RGBA")
                dr.text(
                    (74, 80),
                    ch,
                    font=f,
                    fill=(255, 255, 255, 255),
                    anchor="mm",
                    stroke_width=8,
                    stroke_fill=(18, 20, 26, 235),
                )
                tile = tile.rotate(-math.degrees(theta + math.pi / 2.0), Image.Resampling.BICUBIC)
                x = 512.0 + rad * unit * math.cos(theta)
                y = 512.0 + rad * unit * math.sin(theta)
                im.alpha_composite(tile, (round(x - 74), round(y - 80)))
                ang += step
            self.arc[idx, j] = self.g.upload(("arc", idx, j), im)
            self.arc_segments[idx, j] = (start, ang)
            ang += space / rad * fit

    def make_paths(self) -> None:
        self.paths: dict[int, CameraSpline] = {}

        def path(i: int, keys: list[tuple[float, ...]]) -> None:
            self.paths[i] = CameraSpline(keys)

        # Codex's Ref-faithful 1:1 camera choreography with upgraded continuous kinetic flow across longer scenes!
        path(0, [(0, 535, 525, 1.04, -2), (0.17, 528, 475, 1.24, 1), (0.39, 488, 438, 1.46, 3), (0.65, 622, 486, 1.06, -5), (0.82, 654, 518, 1.26, 4), (1, 574, 487, 1.13, 0)])
        path(1, [(0, 581, 480, 1.16, 1), (0.13, 449, 598, 2.03, -2), (0.32, 555, 597, 2.27, 2), (0.44, 645, 531, 1.13, -1), (0.57, 289, 493, 4.08, 2), (0.79, 504, 493, 4.50, -1), (0.92, 641, 491, 3.42, 1), (1, 605, 533, 1.25, -2)])
        path(2, [(0, 498, 415, 1.15, -3), (0.17, 577, 454, 1.28, 2), (0.36, 569, 471, 1.58, 5), (0.52, 521, 451, 2.15, -3), (0.62, 712, 479, 1.48, -5), (0.74, 1311, 504, 1.41, 3), (0.89, 1374, 515, 1.68, -2), (1, 1384, 460, 1.27, 1)])
        path(3, [(0, 698, 438, 1.00, 3), (0.18, 505, 389, 1.45, -2), (0.38, 547, 374, 2.25, 1), (0.69, 792, 371, 2.44, -1), (0.83, 936, 378, 1.68, 2), (1, 730, 451, 1.00, -1)])
        path(4, [(0, 496, 512, 1.06, -24), (0.30, 458, 470, 1.32, -2), (0.72, 528, 520, 1.52, 34), (1, 572, 550, 1.04, 64)])
        path(5, [(0, -332, 360, 1.14, 4), (0.26, -186, 397, 1.44, 13), (0.52, 7, 481, 1.54, 25), (0.72, 259, 536, 1.25, 39), (0.86, 405, 501, 1.35, 18), (1, 453, 480, 1.10, -5)])
        tile = self.s[6]["tiles"].index(self.s[6]["highlight_tile"])
        self.chevron = (104 + 40 + 244 * (tile % 3) + 184, 113 + 48 + 167 * (tile // 3) + 43)
        path(6, [(0, *self.chevron, 2.75, 2), (0.23, 496, 432, 1.32, -3.5), (0.46, 458, 484, 1.16, 1.5), (0.72, 498, 558, 1.56, 3.5), (0.93, 546, 566, 1.66, -2.5), (1, 566, 532, 1.35, 0)])
        path(7, [(0, -415, 487, 1.05, 1), (0.17, -445, 500, 1.52, -2.5), (0.31, -345, 558, 1.36, 3.5), (0.46, 226, 476, 0.97, -8), (0.62, 487, 475, 1.14, 4), (0.83, 514, 504, 1.46, 30), (1, 487, 534, 1.06, 58)])
        path(8, [(0, 461, 500, 1.65, 0), (0.28, 441, 361, 1.22, -2), (0.45, 520, 387, 1.05, 1), (0.61, 985, 372, 0.99, -3), (0.77, 1359, 360, 1.12, 1), (1, 1426, 414, 1.27, -1)])
        path(9, [(0, 606, 448, 1.04, 3), (0.20, 702, 342, 1.48, -3), (0.44, 678, 344, 1.97, 1), (0.75, 816, 339, 2.24, -1), (1, 886, 350, 1.73, 2)])
        path(10, [(0, 627, 473, 1.02, -2), (0.25, 396, 492, 1.44, 2.5), (0.52, 424, 486, 1.88, -2.5), (0.77, 502, 502, 2.06, 1.5), (1, 622, 546, 1.43, -3)])

        self.cue_paths: dict[int, CameraSpline] = {}
        anchors_map = {
            0: [("whip_start", 0.40)],
            1: [("zoom_pill_start", 0.47), ("search_start", 0.57), ("search_end", 0.94)],
            2: [("vortex_start", 0.17), ("word2_t", 0.48), ("vlc_enter", 0.59), ("vlc_type_start", 0.73)],
            3: [("type_start", 0.23), ("type_end", 0.84)],
            7: [("card_exit", 0.35)],
            8: [("pan_start", 0.47), ("pan_end", 0.74)],
            9: [("type_start", 0.17), ("type_end", 0.91)],
        }
        for i, anchors in anchors_map.items():
            sc = self.s[i]
            keys: list[tuple[float, float]] = [(sc["start"], 0.0)]
            for cue, pos in anchors:
                stamp = sc[cue]
                if keys[-1][0] < stamp < sc["end"]:
                    keys.append((stamp, pos))
            keys.append((sc["end"], 1.0))
            self.cue_paths[i] = CameraSpline(keys)

    def camera(self, idx: int, t: float) -> np.ndarray:
        sc = self.s[idx]
        dur = max(0.5, float(sc["end"] - sc["start"]))
        u = phase(t, sc["start"], sc["end"])
        v = float(self.cue_paths[idx](t)[0]) if idx in self.cue_paths else u
        x, y, z, bank = self.paths[idx](v)
        # Duration-adaptive smooth C2 kinetic carrier: eliminates flat PCHIP pauses on longer tracks (e.g. Stage 2!) with zero jitter
        long_boost = max(0.0, min(1.0, (dur - 2.2) / 2.2))
        if long_boost > 0.01 and idx in (1, 4, 6, 7, 8, 9, 10):
            drift_phase = u * math.pi * 2.0 + idx * 0.7
            x += 16.0 * long_boost * math.sin(drift_phase)
            y += 12.0 * long_boost * math.cos(drift_phase * 0.85)
            z *= 1.0 + 0.032 * long_boost * math.sin(u * math.pi * 2.0)
            bank += 2.2 * long_boost * math.sin(u * math.pi * 1.5)
        if idx == 3:
            y += self.a.ide_y - 354.0
        if idx == 10:
            y += self.a.lyric_y - 453.0
        return transform(
            500.0,
            500.0,
            z,
            angle=bank,
            pitch=5.5 * math.sin(u * math.pi * 1.3 + idx),
            yaw=3.8 * math.cos(u * math.pi + idx),
        ) @ translate(-x, -y)

    def sprite(self, key: Any, *args: Any, **kw: Any) -> None:
        self.g.draw(self.tex[key], *args, **kw)

    def bg(self, col: tuple[int, int, int]) -> None:
        old = self.g.base
        self.g.base = IDENTITY
        self.g.rect(-400, -400, 1800, 1800, col)
        self.g.base = old

    def scene(self, i: int, t: float, outer: np.ndarray = IDENTITY) -> None:
        self.parent = outer
        self.g.base = outer @ (self.camera(i, t) if i < 11 else IDENTITY)
        self.drawers[i](t)

    def __call__(self, t: float) -> None:
        end = self.s[11]
        if t >= end["fade_black_end"]:
            self.bg((0, 0, 0))
            return
        i = max(0, bisect.bisect_right(self.starts, t) - 1)
        for k in range(max(1, i), min(11, i + 1) + 1):
            b = self.starts[k]
            if k == 4:
                a, h = self.s[k]["iris_start"], self.s[k]["iris_end"]
            else:
                span = min(0.50, (b - self.starts[k - 1]) * 0.24, (self.ends[k] - b) * 0.27)
                a, h = b - span * 0.53, b + span * 0.47
            if not a <= t < h:
                continue
            q = ease(t, a, h)
            if k == 5:
                self.g.base = self.camera(4, t) * (1.0 - q) + self.camera(5, t) * q
                self.bg(self.p["map_night_bg"])
                self.map_image("night")
                self.medallion(4, t, "avatar", -32.0 * (t - self.s[4]["start"]), 1.0 - q)
                self.trail(t, background=False, opacity=q)
            elif k in (4, 6, 8):
                self.scene(k, t)
                if k == 4:
                    r = interp(840.0, 168.0, q)
                    center = (500.0, 500.0)
                    self.g.mask = (*center, r, r, r)
                    mat = transform(*center, interp(1.0, 0.38, q)) @ translate(-500.0, -500.0)
                elif k == 6:
                    target = self.camera(6, t) @ np.array([*self.chevron, 1.0])
                    mx = interp(500.0, float(target[0] / target[2]), q)
                    my = interp(500.0, float(target[1] / target[2]), q)
                    w = interp(690.0, 23.0, q)
                    hgt = interp(650.0, 31.0, q)
                    self.g.mask = (mx, my, w, hgt, 16.0 * q)
                    mat = transform(mx, my, interp(1.0, 0.20, q)) @ translate(-500.0, -500.0)
                else:
                    cm = self.camera(8, t)
                    c = cm @ np.array([454.0, 504.0, 1.0])
                    cx, cy = float(c[0] / c[2]), float(c[1] / c[2])
                    dest = (interp(500.0, cx, q), interp(500.0, cy, q))
                    z = float(self.paths[8](phase(t, b, self.ends[k]))[2])
                    w = interp(710.0, 216.0 * z, q)
                    hgt = interp(710.0, 221.0 * z, q)
                    self.g.mask = (*dest, w, hgt, 0.0)
                    mat = transform(*dest, interp(1.0, 0.432 * z, q)) @ translate(-500.0, -500.0)
                self.scene(k - 1, t, mat)
                self.g.mask = NORMAL
            else:
                vertical = k in (2, 11)
                sign = -1.0 if k == 10 else 1.0
                offset = 1000.0 * (1.0 - q) * sign
                pm = translate(0.0, -q * 220.0) if vertical else translate(-q * 220.0 * sign, 0.0)
                self.scene(k - 1, t, pm)
                if vertical:
                    self.g.mask = (500.0, 500.0 + offset, 501.0, 501.0, 0.0)
                    incoming = translate(0.0, offset)
                else:
                    self.g.mask = (500.0 + offset, 500.0, 501.0, 501.0, 0.0)
                    incoming = translate(offset, 0.0)
                self.scene(k, t, incoming)
                self.g.mask = NORMAL
            return
        self.scene(i, t)

    def taskbar(self) -> None:
        old = self.g.base
        self.g.base = self.parent
        self.sprite("taskbar", 0, 949, 1000, 51)
        self.g.base = old

    def desktop(self, t: float) -> None:
        s = self.s[0]
        self.bg(self.p["desktop_bg"])
        self.sprite("desktop", -130, -110, 1320, 1272)
        pop = ease(t, s["spotify_enter"] - 0.17, s["spotify_enter"] + 0.31)
        whip = ease(t, s["whip_start"], s["end"] - 0.13)
        if pop:
            mat = transform(521 - 440 * whip, interp(1030, 475, pop) - 55 * whip, 0.36 + 0.64 * pop, angle=-3 + 9 * whip, yaw=-11 * whip) @ translate(-470, -342)
            self.sprite("album", 0, 0, 940, 685, matrix=mat)
            level = float(self.rms[min(len(self.rms) - 1, int(t * self.rms_fps))])
            for j, factor in enumerate((0.55, 1.0, 0.73, 0.40)):
                h = 4.0 + level * factor * 17.0
                self.g.rect(872 + 5 * j, 660 - h, 3, h, self.p["map_night_accent"], matrix=mat)
        if whip:
            mat = transform(994 - 540 * whip, 1100 - 620 * whip, 0.64 + 0.25 * whip, angle=7 - 12 * whip, yaw=-12 + 6 * whip) @ translate(-480, -335)
            self.sprite("editor", 0, 0, 960, 670, matrix=mat)
        self.taskbar()

    def google(self, t: float) -> None:
        s = self.s[1]
        self.bg(self.p["google_bg"])
        self.sprite("google", 0, 0, 1200, 990)
        for j, x in [(1, 471), (2, 726)]:
            pre = f"btn{j}_"
            st, en, word = s[pre + "start"], s[pre + "end"], s[pre + "text"]
            self.g.text(x, 591, word, 34, self.w, "ui", "center", typed(word, t, st, en), st <= t < en, width=213)
        word = s["search_text"]
        self.g.text(
            238,
            474,
            word,
            39,
            self.w,
            "ui",
            reveal=typed(word, t, s["search_start"], s["search_end"]),
            caret=s["search_start"] <= t < s["end"],
            width=735,
        )
        f = phase(t, s["sparks_start"], s["sparks_end"])
        if 0.0 < f < 1.0:
            x = 257.0 + f * 443.0
            y = 452.0 + 8.0 * math.sin(f * 13.0)
            self.sprite("spark", x, y, 57, 50, alpha=math.sin(f * math.pi) ** 0.5)
        self.taskbar()

    def explorer(self, t: float) -> None:
        s = self.s[2]
        self.bg(self.p["explorer_bg"])
        self.sprite("explorer", 0, 0, 1100, 940)
        v = phase(t, s["vortex_start"], s["vortex_end"])
        icons = self.a.u["directories"]
        if v < 1.0:
            positions = [(718, 326), (344, 566), (715, 565), (348, 735), (718, 731), (873, 455), (924, 680)]
            for j, (px, py) in enumerate(positions):
                angle = math.atan2(py - 460, px - 530) + v * (1.6 + j * 0.14)
                r = math.hypot(py - 460, px - 530) * (1.0 + v * v * 4.0)
                x = 530.0 + r * math.cos(angle)
                y = 460.0 + r * math.sin(angle)
                mat = transform(x, y, 1.0 + v * 0.55, angle=v * (65.0 + j * 13.0), yaw=math.sin(v * 4.0 + j) * 51.0 * v)
                self.sprite(("folder", "file", "video")[j % 3], -39, -36, 78, 78, matrix=mat, alpha=1.0 - v * v)
                self.g.text(51, 0, icons[(j + 2) % len(icons)], 20, self.w, matrix=mat, alpha=1.0 - v * v)
        self.sprite("folder", 334, 390, 122, 122)
        word = " ".join(s[k] for k, when in (("folder_word1", "word1_t"), ("folder_word2", "word2_t")) if t >= s[when])
        self.g.text(474, 414, word, 36, self.w, "bold", width=398)
        self.g.text(474, 473, s["folder_sub"], 22, mix(self.w, self.ink, 0.33))
        incoming = 1.0 - ease(t, s["vlc_enter"] - 0.2, s["vlc_enter"] + 0.25)
        x = 1030.0 + incoming * 168.0
        self.sprite("vlc", x, 127, 620, 650)
        self.sprite("cone", x + 37, 543, 85, 85)
        word = s["vlc_prefix"]
        q = typed(word, t, s["vlc_type_start"], s["vlc_type_end"])
        self.g.text(x + 140, 572, word[:q] + s["vlc_ext"], 35, self.w, "bold", width=446)

    def ide(self, t: float) -> None:
        s = self.s[3]
        self.bg(self.p["vscode_bg"])
        self.sprite("ide", 0, 0, 1490, 1040)
        txt = s["active_prefix"] + s["active_text"] + s["active_suffix"]
        count = len(s["active_prefix"]) + typed(s["active_text"], t, s["type_start"], s["type_end"])
        if t >= s["type_end"]:
            count = len(txt)
        self.g.text(281, self.a.ide_y, txt, 33, self.p["vscode_code_main"], "mono", reveal=count, caret=True, width=1170)

    def map_image(self, mode: str, alpha: float = 1.0) -> None:
        self.sprite(mode, -1110, -940, 3050, 3050, alpha=alpha)

    def medallion(self, idx: int, t: float, tex: str, angle: float, opacity: float = 1.0) -> None:
        """Bold white-bordered circular medallion with soft shadow & dark-outlined arc text."""
        s = self.s[idx]
        mat = transform(500.0, 500.0, angle=angle)
        self.sprite("med_shadow", -196, -188, 392, 392, alpha=0.72 * opacity, matrix=mat)
        self.g.draw(self.g.white, -166, -166, 332, 332, tint=self.w, circle=True, matrix=mat, alpha=opacity)
        self.sprite(tex, -154, -154, 308, 308, circle=True, matrix=mat, alpha=opacity)
        left, end = self.arc_segments[idx, 0]
        for j, cue in enumerate(s["ring_words"][1:], 1):
            end = interp(end, self.arc_segments[idx, j][1], ease(t, cue["t"] - 0.1, cue["t"] + 0.24))
        ring = transform(500.0, 500.0, angle=angle + math.degrees(-math.pi / 2.0 - (left + end) / 2.0))
        for j, cue in enumerate(s["ring_words"]):
            q = ease(t, cue["t"] - 0.045, cue["t"] + 0.12)
            if q:
                self.g.draw(self.arc[idx, j], -256, -256, 512, 512, tint=(255, 255, 255), alpha=q * opacity, matrix=ring)

    def ring(self, t: float) -> None:
        s = self.s[4]
        q = ease(t, s["night_shift_start"], s["night_shift_end"])
        self.bg(self.p["map_day_bg"])
        self.map_image("day")
        if q:
            self.map_image("night", q)
        self.medallion(4, t, "avatar", -32.0 * (t - s["start"]))

    def route_y(self, x: float) -> float:
        return 450.0 + 0.16 * x + 62.0 * math.sin(x / 187.0)

    def trail(self, t: float, background: bool = True, opacity: float = 1.0) -> None:
        s = self.s[5]
        if background:
            self.bg(self.p["map_night_bg"])
            self.map_image("night")
        split = ease(t, s["split_start"], s["split_word_t"] + 0.29)
        for j in range(14):
            x = -690 + j * 118
            y = self.route_y(x)
            self.sprite("pin", x - 45, y - 45, 90, 90, alpha=opacity)
        cluster = ease(t, s["cluster_start"] - 0.18, s["cluster_start"] + 0.20)
        if cluster:
            for j in range(5):
                a = math.tau * j / 5.0 + 0.37
                self.sprite("pin", 260 + 96 * math.cos(a) - 32, 528 + 96 * math.sin(a) - 32, 64, 64, alpha=cluster)
        for key, x, y in (("trail_words", -156, 549), ("cluster_words", 323, 393)):
            txt = " ".join(w["text"] for w in s[key] if t >= w["t"])
            self.g.text(x, y, txt, 65, self.ink, "black", "center", stroke=5)
            self.g.text(x, y, txt, 65, self.p["map_night_accent"], "black", "center")
        if split:
            g = self.g
            old = g.mask
            edge = interp(1050.0, 481.0, split)
            lo = max(edge, old[1] - old[3])
            hi = min(1001.0, old[1] + old[3])
            if hi > lo:
                g.mask = (old[0], (lo + hi) / 2.0, old[2], (hi - lo) / 2.0, 0.0)
                prior = g.base
                g.base = translate(0.0, 2.0 * edge) @ transform(0.0, 0.0, 1.0, -1.0) @ prior
                self.map_image("day")
                for j in range(14):
                    x = -690 + j * 118
                    self.sprite("pin", x - 45, self.route_y(x) - 45, 90, 90)
                g.base = prior
                g.mask = old
            # Luminous horizon mirror seam glow + bold dark-outlined split hero word (Gemini upgrade!)
            prior = g.base
            g.base = self.parent
            self.sprite("horizon_glow", -120, edge - 68, 1240, 136, alpha=0.88 * split)
            if t >= s["split_word_t"]:
                w_u = ease(t, s["split_word_t"], s["split_word_t"] + 0.22)
                sw = s["split_word"].upper()
                f_sz = interp(56.0, 74.0, w_u)
                self.g.text(500, edge - f_sz * 0.56, sw, f_sz, self.ink, "black", "center", stroke=6, alpha=w_u)
                self.g.text(500, edge - f_sz * 0.56, sw, f_sz, self.w, "black", "center", alpha=w_u)
            g.base = prior

    def quick(self, t: float) -> None:
        p = self.p
        s = self.s[6]
        self.bg(p["desktop_bg"])
        self.sprite("desktop", -165, -115, 1300, 1252)
        self.sprite("quick", 104, 113, 790, 775)
        f = phase(t, s["type_start"], s["type_end"])
        x = 214.0 + f * 520.0
        word = s["slider_text"]
        self.g.rect(214, 600, x - 214 + 15, 8, p["quick_accent"])
        self.g.draw(self.g.white, x, 589, 28, 28, tint=p["quick_accent"], circle=True)
        self.g.rect(214, 711, 81, 8, p["quick_accent"])
        if t >= s["type_start"]:
            n = typed(word, t, s["type_start"], s["type_end"])
            pos = interp(322.0, 499.0, f)
            self.g.text(pos - 6, 556, word, 29, p["quick_accent"], "ui", "center", reveal=max(0, n - 1), alpha=0.21, width=530)
            self.g.text(pos, 552, word, 29, self.w, "bold", "center", reveal=n, caret=True, width=530)
        self.taskbar()

    def monument(self, t: float) -> None:
        s = self.s[7]
        q = ease(t, s["teal_shift_start"], s["teal_shift_end"])
        self.bg(self.p["map_day_bg"])
        self.map_image("day")
        if q:
            self.map_image("teal", q)
        self.medallion(7, t, "land", -32.0 * (t - s["card_exit"]))
        for j, line in enumerate(wrap(s["pin_caption"], 355, 24, "bold")):
            self.g.text(500, 748 + j * 28, line, 24, mix(self.ink, self.w, q), "bold", "center")
        self.sprite("place", -760 - 220 * ease(t, s["card_exit"] - 0.22, s["card_exit"] + 0.42), 58, 695, 875)

    def columns(self, t: float) -> None:
        s = self.s[8]
        self.bg(self.p["paper_bg"])
        self.sprite("columns", 0, 0, 1900, 1060)
        f = 1.0 - ease(t, s["start"], s["col1_type_start"] + 0.2)
        if f:
            self.sprite("teal", 238, 283, 432, 442, alpha=f)
            mat = transform(454, 504, 0.48, angle=6)
            self.g.draw(self.g.white, -162, -162, 324, 324, tint=self.w, circle=True, matrix=mat, alpha=f)
            self.sprite("land", -150, -150, 300, 300, circle=True, matrix=mat, alpha=f)
            for j, _ in enumerate(self.s[7]["ring_words"]):
                self.g.draw(self.arc[7, j], -256, -256, 512, 512, tint=(255, 255, 255), matrix=mat, alpha=f)
        for i, x in [(1, 470), (2, 1420)]:
            k = f"col{i}_"
            w = s[k + "headline"]
            self.g.text(x, 117, w, 105, self.ink, "cond", "center", reveal=typed(w, t, s[k + "type_start"], s[k + "type_end"]), width=846)

    def social(self, t: float) -> None:
        s = self.s[9]
        self.bg(self.p["social_bg"])
        self.sprite("social", 0, 0, 1130, 1020)
        word = s["caption_text"]
        n = typed(word, t, s["type_start"], s["type_end"])
        self.g.text(496, 301, word, 36, self.w, "bold", width=562, reveal=n, caret=t >= s["type_start"])

    def lyrics(self, t: float) -> None:
        s = self.s[10]
        p = self.p
        self.bg(p["spotify_lyrics_bg"])
        self.sprite("lyrics", 0, 0, 1480, 1050)
        txt = s["lines"][s["active_index"]]
        cue = [w["text"] for w in s["active_words"] if t >= w["t"]]
        self.g.text(126, self.a.lyric_y, txt, 66, self.w, "black", reveal=len(" ".join(cue)), width=1250)
        f = phase(t, s["scrubber_start"], s["scrubber_end"])
        if t >= s["scrubber_start"] - 0.16:
            old = self.g.base
            self.g.base = self.parent
            y = 831.0 + (1.0 - ease(t, s["scrubber_start"] - 0.16, s["scrubber_start"] + 0.15)) * 161.0
            self.sprite("bar", 234, y, 532, 86)
            self.sprite("sun_icon", 264, y + 21, 44, 44)
            self.g.rect(332, y + 40, 389, 7, p["google_pill"])
            self.g.rect(332, y + 40, 389 * (1.0 - f * 0.83), 7, p["quick_accent"])
            self.g.base = old

    def desk(self, t: float) -> None:
        s = self.s[11]
        u = phase(t, s["start"], s["end"])
        d = ease(t, s["desk_zoom_start"] - 0.15, s["desk_zoom_end"] + 0.24)
        bank = interp(-1.0, -15.0, d)
        self.bg(self.p["wood_dark"])
        old = self.g.base
        self.g.base = old @ transform(500.0, 500.0, 1.2 + 0.34 * (1.0 - d), angle=-4.0 + 6.5 * d) @ translate(-500.0, -500.0)
        self.sprite("wood", -285 + 58 * u, -300 + 78 * u, 1620, 1620)
        self.g.base = old
        z = interp(1.58, 0.54, d) * (1.12 - 0.15 * u)
        px = 485.0 + 41.0 * math.sin(u * 4.0)
        py = interp(429.0, 500.0, d) + 44.0 * math.cos(u * 5.0)
        focus = interp(462.0, 333.0, ease(t, s["start"], s["type_start"] + 0.22))
        mat = transform(px, py, z, angle=bank, pitch=interp(5.0, 17.0, d), yaw=interp(-3.0, 8.0, d)) @ translate(-380.0, -interp(focus, 510.0, d))
        self.sprite("shadow", -52, -28, 875, 1141, matrix=mat)
        self.sprite("broadsheet", 0, 0, 760, 1030, matrix=mat)
        idx = max(0, bisect.bisect_right(s["beat_photo_times"], t) - 1) % self.nphotos
        self.sprite(f"photo{idx}", 199, 345, 352, 389, matrix=mat)
        word = s["headline_text"]
        n = typed(word, t, s["type_start"], s["type_end"])
        for j, row in enumerate(wrap(word, 636, 64, "headline")):
            self.g.text(380, 181 + j * 65, row, 64, self.ink, "headline", "center", reveal=max(0, n), caret=0 <= n < len(row), matrix=mat, width=680)
            n -= len(row) + 1
        f = ease(t, s["fade_black_start"], s["fade_black_end"])
        if f:
            self.g.base = IDENTITY
            self.g.rect(-400, -400, 1800, 1800, (0, 0, 0), alpha=f)
            self.g.base = old
