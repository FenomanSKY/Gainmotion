"""A packed glyph atlas. All reveal orders operate on final, ink-bounded slots.
[Modified by Gemini - 2026-12-06] Added opacity multiplier, extra tracking, reverse evaporation reveal, and high-res 512px monumental face for sculptural 3D portals/monoliths."""
from dataclasses import dataclass
from functools import lru_cache
import os
from pathlib import Path
import random

import numpy as np
from PIL import Image, ImageDraw, ImageFont


FACES = {
    "script": (
        "ITCEDSCR.TTF", "VLADIMIR.TTF", "PALSCRI.TTF", "VIVALDII.TTF",
        "SnellRoundhand.ttc", "Zapfino.ttf",
        "URWChanceryL-MediItal.otf", "LiberationSerif-Italic.ttf",
        "DejaVuSerif-Italic.ttf", "Times New Roman Italic.ttf",
    ),
    "serif": (
        "BASKVILL.TTF", "GARA.TTF", "times.ttf", "georgia.ttf",
        "Georgia.ttf", "Times.ttc",
        "LiberationSerif-Regular.ttf", "DejaVuSerif.ttf",
    ),
    "monumental": (
        "BOD_B.TTF", "georgiab.ttf", "BASKVILL.TTF", "timesbd.ttf",
        "Georgia Bold.ttf", "Times.ttc",
        "LiberationSerif-Bold.ttf", "DejaVuSerif-Bold.ttf",
    ),
    "sans": (
        "arialbd.ttf", "segoeuib.ttf", "bahnschrift.ttf",
        "Arial Bold.ttf", "Helvetica.ttc",
        "LiberationSans-Bold.ttf", "DejaVuSans-Bold.ttf",
    ),
    "hero": (
        "arial.ttf", "segoeuib.ttf", "Arial.ttf", "Helvetica.ttc",
        "LiberationSans-Regular.ttf", "DejaVuSans.ttf",
    ),
}


@lru_cache
def font_files():
    roots = [Path(os.environ.get("WINDIR", "C:/Windows")) / "Fonts",
             Path.home() / "AppData/Local/Microsoft/Windows/Fonts", Path("/usr/share/fonts"),
             Path("/usr/local/share/fonts"), Path.home() / ".local/share/fonts",
             Path("/System/Library/Fonts"), Path("/Library/Fonts")]
    found = {}
    for root in roots:
        if root.is_dir():
            for file in root.rglob("*"):
                if file.suffix.lower() in {".ttf", ".otf", ".ttc"}:
                    found.setdefault(file.name.lower(), str(file))
    result = {}
    for role, options in FACES.items():
        for name in options:
            if name.lower() in found:
                result[role] = found[name.lower()]
                break
        else:
            raise FileNotFoundError(f"Install a {role} font: {', '.join(options)}")
    return result


@dataclass
class Word:
    glyphs: list
    width: float
    height: float


class Typesetter:
    def __init__(self, ctx, width, height):
        self.width, self.height = width, height
        self.ctx = ctx
        self.em = 224
        self.em_mono = 480
        self.fonts = {
            key: ImageFont.truetype(path, self.em_mono if key == "monumental" else self.em)
            for key, path in font_files().items()
        }
        self.side = min(4096, ctx.info["GL_MAX_TEXTURE_SIZE"])
        self.atlas = ctx.texture((self.side, self.side), 1)
        self.x = self.y = self.row_height = 0
        self.cache = {}

    def glyph(self, face, char):
        key = face, char
        if key not in self.cache:
            font = self.fonts[face]
            if not char.isascii():
                for candidate in (font, self.fonts["serif"], self.fonts["sans"]):
                    mask = candidate.getmask(char)
                    missing = candidate.getmask(chr(0xffff))
                    if mask.size != missing.size or bytes(mask) != bytes(missing):
                        font = candidate
                        break
                else:
                    raise ValueError(f"No installed face covers U+{ord(char):04X} ({char})")
            left, top, right, bottom = font.getbbox(char, anchor="ls")
            w, h = max(1, right - left) + 4, max(1, bottom - top) + 4
            if self.x + w > self.side:
                self.x, self.y, self.row_height = 0, self.y + self.row_height, 0
            if self.y + h > self.side:
                raise ValueError("Glyph atlas capacity exceeded")
            tile = Image.new("L", (w, h))
            ImageDraw.Draw(tile).text((2 - left, 2 - top), char, font=font, fill=255, anchor="ls")
            self.atlas.write(tile.tobytes(), viewport=(self.x, self.y, w, h), alignment=1)
            uv = tuple(v / self.side for v in (self.x, self.y, self.x + w, self.y + h))
            self.cache[key] = ((left - 2, top - 2, right + 2, bottom + 2), uv, font.getlength(char))
            self.x += w
            self.row_height = max(self.row_height, h)
        return self.cache[key]

    @lru_cache(maxsize=1024)
    def word(self, text, swashes, style, size, tracking_extra=0.0):
        if style == "monumental":
            face = "monumental"
        else:
            face = "hero" if "hero" in style else ("sans" if "sans" in style else "serif")
        nominal = size * self.height * (1.36 if face == "sans" else 1.55)
        pen, glyphs = 0., []
        for i, ch in enumerate(text):
            role = "script" if i in swashes else face
            base_em = self.em_mono if role == "monumental" else self.em
            scale = nominal / base_em * (1.32 if role == "script" else 1.)
            rect, uv, adv = self.glyph(role, ch)
            xscale = scale * (.86 if role == "script" else 1.)
            if role == "script" and i and not text[i - 1].isspace():
                pen -= nominal * .047
            if not ch.isspace():
                x0, y0, x1, y1 = rect[0] * xscale, rect[1] * scale, rect[2] * xscale, rect[3] * scale
                glyphs.append(((pen + x0, y0, pen + x1, y1), uv, i))
            tracking = (.096 if role == "script" else (.05 if face != "sans" else .039)) - tracking_extra
            pen += adv * xscale - tracking * nominal
        if not glyphs:
            return Word([], 0, 0)
        coords = np.array([g[0] for g in glyphs])
        left, top = coords[:, :2].min(0)
        right, bottom = coords[:, 2:].max(0)
        center = np.array([(left + right) / 2, (top + bottom) / 2] * 2)
        return Word([(tuple(np.array(box) - center), uv, i) for box, uv, i in glyphs], right - left, bottom - top)


@lru_cache(maxsize=512)
def random_ranks(n, seed):
    order = list(range(n))
    random.Random(seed).shuffle(order)
    return order


def add_word(vertices, word, xy, scale, progress=1., rank=None, rank_count=None, softness=.3, opacity=1.0, reverse_reveal=False):
    if opacity <= 1e-4:
        return
    n = rank_count or len(word.glyphs)
    for index, (box, uv, _) in enumerate(word.glyphs):
        k = rank[index] if rank is not None else index
        if reverse_reveal:
            # progress=0 -> all visible; progress=1 -> all evaporated by random rank
            a = 1.0 - min(1., max(0., (progress * (n - 1 + softness) - k) / softness))
        else:
            a = min(1., max(0., (progress * (n - 1 + softness) - k) / softness))
        alpha = a * opacity
        if alpha <= 0.:
            continue
        x0, y0, x1, y1 = box
        x0, x1 = xy[0] + x0 * scale[0], xy[0] + x1 * scale[0]
        y0, y1 = xy[1] + y0 * scale[1], xy[1] + y1 * scale[1]
        u0, v0, u1, v1 = uv
        p0, p1, p2, p3 = (x0, y0, u0, v0, alpha), (x1, y0, u1, v0, alpha), (x1, y1, u1, v1, alpha), (x0, y1, u0, v1, alpha)
        vertices.extend((p0, p1, p2, p0, p2, p3))
