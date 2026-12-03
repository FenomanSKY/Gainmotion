# [Modified by Gemini - 2026-12-03] Portable cross-OS font discovery and print artwork generator for Gainmotion Skill #04 (os-world-lyric)
"""Original print artwork and reusable raster materials for the 10-scene 3D OS set."""
import math
import os
import platform
import random
from functools import lru_cache
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageOps

PAPER = "#fff0d9"
INK = "#241c22"
GOLD = "#ffc789"
ROSE = "#eb967e"
MUTED = "#bdaaa7"

# Cross-platform font candidates ordered by OS fidelity (Windows preserved verbatim,
# followed by native macOS and standard Linux/DejaVu/Liberation equivalents).
FONT_CANDIDATES = {
    "ui": [
        "segoeui.ttf", "SFNS.ttf", "HelveticaNeue.ttc", "Arial.ttf",
        "LiberationSans-Regular.ttf", "NotoSans-Regular.ttf", "DejaVuSans.ttf",
    ],
    "bold": [
        "segoeuib.ttf", "SFNSDisplay-Bold.otf", "Arial Bold.ttf", "arialbd.ttf",
        "LiberationSans-Bold.ttf", "NotoSans-Bold.ttf", "DejaVuSans-Bold.ttf",
    ],
    "light": [
        "segoeuil.ttf", "HelveticaNeue-Thin.otf", "SFNSDisplay-Thin.otf",
        "LiberationSans-Regular.ttf", "NotoSans-Light.ttf", "DejaVuSans-ExtraLight.ttf", "DejaVuSans.ttf",
    ],
    "mono": [
        "consola.ttf", "Menlo.ttc", "SFNSMono.ttf", "JetBrainsMono-Regular.ttf",
        "LiberationMono-Regular.ttf", "DejaVuSansMono.ttf",
    ],
    "monob": [
        "consolab.ttf", "Menlo.ttc", "JetBrainsMono-Bold.ttf",
        "LiberationMono-Bold.ttf", "DejaVuSansMono-Bold.ttf", "DejaVuSansMono.ttf",
    ],
    "serif": [
        "georgia.ttf", "Georgia.ttf", "Palatino.ttc", "Times.ttc",
        "LiberationSerif-Regular.ttf", "NotoSerif-Regular.ttf", "DejaVuSerif.ttf",
    ],
    "italic": [
        "georgiai.ttf", "Georgia Italic.ttf", "Times Italic.ttf",
        "LiberationSerif-Italic.ttf", "NotoSerif-Italic.ttf", "DejaVuSerif-Italic.ttf",
    ],
    "display": [
        "BOD_B.TTF", "Didot.ttc", "Georgia Bold.ttf", "georgiab.ttf",
        "LiberationSerif-Bold.ttf", "NotoSerif-Bold.ttf", "DejaVuSerif-Bold.ttf",
    ],
    "cond": [
        "ARIALNB.TTF", "HelveticaNeue-CondensedBold.ttf", "Impact.ttf", "segoeuib.ttf",
        "LiberationSansNarrow-Bold.ttf", "DejaVuSansCondensed-Bold.ttf", "DejaVuSans-Bold.ttf",
    ],
    "caps": [
        "bahnschrift.ttf", "Futura.ttc", "AvenirNext.ttc", "segoeuib.ttf",
        "LiberationSans-Bold.ttf", "NotoSans-SemiBold.ttf", "DejaVuSans-Bold.ttf",
    ],
    "symbol": [
        "seguisym.ttf", "Apple Symbols.ttf", "Symbola.ttf",
        "DejaVuSans.ttf", "NotoSansSymbols2-Regular.ttf",
    ],
}


@lru_cache(None)
def _font_search_dirs():
    system = platform.system()
    roots = []
    if system == "Windows":
        windir = Path(os.environ.get("WINDIR", "C:/Windows"))
        roots.extend([windir / "Fonts", Path.home() / "AppData/Local/Microsoft/Windows/Fonts"])
    elif system == "Darwin":
        roots.extend([
            Path("/System/Library/Fonts"),
            Path("/System/Library/Fonts/Supplemental"),
            Path("/Library/Fonts"),
            Path.home() / "Library/Fonts",
        ])
    else:
        roots.extend([
            Path("/usr/share/fonts"),
            Path("/usr/local/share/fonts"),
            Path.home() / ".local/share/fonts",
            Path.home() / ".fonts",
        ])
    return [r for r in roots if r.is_dir()]


@lru_cache(None)
def _resolve_font_path(face):
    candidates = FONT_CANDIDATES.get(face, FONT_CANDIDATES["ui"])
    dirs = _font_search_dirs()
    # Fast direct lookup first (O(1) on Windows/macOS flat font directories)
    for name in candidates:
        for d in dirs:
            direct = d / name
            if direct.is_file():
                return str(direct)
    # Recursive case-insensitive lookup for nested Linux/macOS font trees
    lower_index = {}
    for d in dirs:
        for p in d.rglob("*"):
            if p.is_file() and p.suffix.lower() in {".ttf", ".otf", ".ttc"}:
                lower_index.setdefault(p.name.lower(), str(p))
    for name in candidates:
        hit = lower_index.get(name.lower())
        if hit:
            return hit
    return None


@lru_cache(None)
def font(face, size):
    px = max(1, round(size))
    resolved = _resolve_font_path(face)
    if resolved:
        try:
            return ImageFont.truetype(resolved, px)
        except OSError:
            pass
    fallback = "DejaVuSansMono.ttf" if face.startswith("mono") else "DejaVuSans.ttf"
    try:
        return ImageFont.truetype(fallback, px)
    except OSError:
        return ImageFont.load_default()


def rgba(size):
    return Image.new("RGBA", tuple(map(int, size)), (0, 0, 0, 0))


def label(d, pos, text, size=20, fill=PAPER, face="ui", anchor="lt"):
    d.text(pos, str(text), font=font(face, size), fill=fill, anchor=anchor)


def text_image(text, size, face="ui", fill=PAPER):
    f = font(face, size)
    box = f.getbbox(text or " ", anchor="ls")
    h = int(size * 1.42)
    im = rgba((max(2, math.ceil(max(f.getlength(text), box[2]) - min(0, box[0])) + 6), h))
    ImageDraw.Draw(im).text((3 - min(0, box[0]), int(size * 1.03)), text, fill=fill, font=f, anchor="ls")
    return im


def rgb(c):
    return np.array(tuple(bytes.fromhex(c.lstrip("#"))), dtype=np.float32)


def gradient(size, colors, seed=17, strength=1.6):
    w, h = size
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    x /= w
    y /= h
    a = np.exp(-((x - 0.19) ** 2 / 0.15 + (y - 0.26) ** 2 / 0.29))
    b = np.exp(-((x - 0.84) ** 2 / 0.22 + (y - 0.87) ** 2 / 0.19))
    color = rgb(colors[0]) + (rgb(colors[1]) - rgb(colors[0])) * a[..., None]
    color += (rgb(colors[2]) - rgb(colors[0])) * b[..., None]
    color += np.random.default_rng(seed).normal(0, strength, (h, w, 1))
    return Image.fromarray(np.uint8(np.clip(color, 0, 255))).convert("RGBA")


def plate(size, colors, radius=30, edge="#80605a"):
    im = gradient(size, colors)
    mask = Image.new("L", size)
    d = ImageDraw.Draw(mask)
    d.rounded_rectangle((1, 1, size[0] - 2, size[1] - 2), radius, fill=255)
    im.putalpha(mask)
    ImageDraw.Draw(im).rounded_rectangle((1, 1, size[0] - 2, size[1] - 2), radius, outline=edge, width=2)
    return im


def spark(d, x, y, r, color):
    d.polygon(
        [
            (x, y - r), (x + 0.16 * r, y - 0.18 * r), (x + r * 0.72, y), (x + 0.16 * r, y + 0.18 * r),
            (x, y + r), (x - 0.16 * r, y + 0.18 * r), (x - 0.72 * r, y), (x - 0.16 * r, y - 0.18 * r),
        ],
        fill=color,
    )


def glow(size, color=GOLD):
    n = size
    y, x = np.mgrid[-1:1:complex(n), -1:1:complex(n)]
    alpha = np.uint8(np.clip(np.exp(-5.3 * (x * x + y * y)) * (1 - np.minimum(1, x * x + y * y)) * 200, 0, 255))
    im = Image.new("RGBA", (n, n), color)
    im.putalpha(Image.fromarray(alpha))
    return im


def album(title, artist, seed, external=None):
    n = 620
    if external:
        with Image.open(external) as src:
            return ImageOps.fit(src.convert("RGBA"), (n, n), method=Image.Resampling.LANCZOS)
    rng = random.Random(seed)
    im = gradient((n, n), ["#19232a", "#8c514a", "#38212d"], seed, 3)
    d = ImageDraw.Draw(im)
    cx, cy = 366, 229
    # Etched solar disc, latitude rings, and horizon mountains drawn into the sleeve.
    for r in (139, 147, 158):
        d.ellipse((cx - r, cy - r, cx + r, cy + r), outline="#d49e77", width=1)
    for dy in range(-128, 129, 3):
        dx = math.sqrt(128 ** 2 - dy ** 2)
        d.line((cx - dx, cy + dy, cx + dx, cy + dy), fill=("#f6c08a" if dy < 16 else "#d18a71"), width=2)
    for j in range(185):
        x = rng.randrange(19, 601)
        y = rng.randrange(26, 397)
        if (x - cx) ** 2 + (y - cy) ** 2 > 150 ** 2:
            if j % 17 == 0:
                spark(d, x, y, rng.randint(4, 10), "#ffe6bd")
            else:
                d.point((x, y), fill="#ffe1ac")
    for band, (base, amp, clr, hilite) in enumerate(
        [
            (349, 80, "#a3635b", "#ffc193"),
            (392, 66, "#61434b", "#d88f76"),
            (442, 65, "#30323c", "#b97c69"),
            (492, 44, "#222932", "#947463"),
        ]
    ):
        peaks = [(rng.uniform(0, n), rng.uniform(21, 87), rng.uniform(30, 85)) for _ in range(6)]
        pts = []
        for x in range(-2, n + 3, 2):
            peak = sum(height * math.exp(-((x - pos) / spread) ** 2) for pos, height, spread in peaks)
            y = base - 0.64 * peak + amp * 0.3 * math.sin(x * 0.018 + band) + 4 * math.sin(x * 0.075 + band)
            pts.append((x, y))
        d.polygon(pts + [(n, n), (0, n)], fill=clr)
        d.line(pts, fill=hilite, width=2)
        for j in range(11):
            d.line([(x + 2 * j, y + (j + 1) * 3 + 2 * math.sin(x * 0.035 + j * 0.27)) for x, y in pts], fill=hilite, width=1)
    d.rectangle((17, 17, n - 18, n - 18), outline="#d6ab88", width=1)
    label(d, (34, 35), artist.upper(), 16, "#ffdfba", "caps")
    txt = title.upper()
    size = min(64, int(545 / max(0.01, font("display", 1).getlength(txt))))
    label(d, (32, 529), txt, max(13, size), "#ffe9c9", "display")
    return im


def background(colors, seed, celestial=False):
    n = 1200
    im = gradient((n, n), colors, seed, 2.2)
    d = ImageDraw.Draw(im, "RGBA")
    rr = random.Random(seed)
    for j in range(11):
        cx, cy = 1015, 158
        r = 230 + j * 21
        d.arc(
            (cx - r * 1.62, cy - r, cx + r * 1.62, cy + r),
            32, 149,
            fill=tuple((rgb(colors[1]) * 0.58 + rgb(colors[2]) * 0.42).astype(int)),
            width=1,
        )
    if celestial:
        for i in range(230):
            x, y = rr.randrange(n), rr.randrange(n)
            tone = rr.choice(["#6f5553", "#826756", "#b38c71", "#d5a57c"])
            if i % 17 == 0:
                spark(d, x, y, rr.uniform(3, 8), tone)
            else:
                d.ellipse((x, y, x + 1.5, y + 1.5), fill=tone)
    return im


def vinyl(cover):
    n = 520
    y, x = np.mgrid[:n, :n]
    a = np.arctan2(y - n / 2, x - n / 2)
    r = np.hypot(x - n / 2, y - n / 2)
    lum = 14 + 12 * (0.5 + 0.5 * np.cos(2 * a - 0.56)) ** 6 + 7 * (0.5 + 0.5 * np.cos(2 * a + 0.43)) ** 16
    lum += 3 * np.sin(r * 2.15) + 2 * np.sin(r * 0.62)
    v = np.stack([lum * 1.25 + 6, lum * 0.99 + 3, lum * 1.02 + 6], axis=2)
    im = Image.fromarray(np.uint8(np.clip(v, 0, 255))).convert("RGBA")
    mask = Image.new("L", (n, n))
    md = ImageDraw.Draw(mask)
    md.ellipse((2, 2, n - 3, n - 3), fill=255)
    im.putalpha(mask)
    d = ImageDraw.Draw(im)
    for radius in [250, 241, 180, 147, 108, 99]:
        d.ellipse((260 - radius, 260 - radius, 260 + radius, 260 + radius), outline="#665653", width=1)
    lab = cover.resize((190, 190), Image.Resampling.LANCZOS)
    m = Image.new("L", lab.size)
    ImageDraw.Draw(m).ellipse((0, 0, 189, 189), fill=255)
    im.paste(lab, (165, 165), m)
    d.ellipse((253, 253, 267, 267), fill="#170f17", outline="#e2b997", width=2)
    return im


def heart(size=420):
    t = np.linspace(0, 2 * np.pi, 640)
    x = 16 * np.sin(t) ** 3
    y = -(13 * np.cos(t) - 5 * np.cos(2 * t) - 2 * np.cos(3 * t) - np.cos(4 * t))
    x = x / 36 * size + size * 0.5
    y = (y + 15) / 36 * size + size * 0.04
    pts = list(zip(x, y))
    mask = Image.new("L", (size, size))
    ImageDraw.Draw(mask).polygon(pts, fill=255)
    im = gradient((size, size), ["#a05051", "#ffe2a1", "#b46060"], strength=2.6)
    im.putalpha(mask)
    d = ImageDraw.Draw(im)
    d.line(pts, fill="#ffe1a4", width=4)
    for scale in (0.96, 0.87, 0.61):
        p = [((xx - size / 2) * scale + size / 2, (yy - size * 0.45) * scale + size * 0.45) for xx, yy in pts]
        d.line(p, fill="#e9a582", width=1)
    return im


def sitter(color=PAPER):
    # The contact point of the hip is (51, 88); the second leg hangs below the card.
    im = rgba((120, 142))
    d = ImageDraw.Draw(im)
    d.ellipse((34, 12, 66, 44), outline=color, width=5)
    d.line([(51, 44), (42, 63), (40, 83), (51, 88), (75, 85), (87, 106), (96, 108)], fill=color, width=6, joint="curve")
    d.line([(50, 87), (70, 95), (68, 119), (78, 121)], fill=color, width=5, joint="curve")
    d.line([(47, 54), (58, 70), (74, 77)], fill=color, width=5, joint="curve")
    d.line([(43, 62), (31, 82), (26, 86)], fill=color, width=4)
    return im


def pair():
    im = rgba((226, 154))
    d = ImageDraw.Draw(im)
    for x, y, s, c in [(62, 12, 1, PAPER), (151, 26, 0.89, "#f7b89c")]:
        def pt(a, b):
            return (x + a * s, y + b * s)

        d.ellipse((*pt(-13, 0), *pt(13, 26)), outline=c, width=4)
        for joints in [
            [(0, 27), (-3, 56), (0, 82)],
            [(-3, 44), (-17, 62), (-25, 72)],
            [(0, 82), (-11, 107), (-15, 127), (-23, 128)],
            [(0, 82), (9, 105), (16, 126), (22, 127)],
        ]:
            d.line([pt(a, b) for a, b in joints], fill=c, width=5, joint="curve")
    d.line([(60, 55), (82, 77), (100, 76), (121, 68), (147, 65)], fill=GOLD, width=5, joint="curve")
    return im


def petal():
    n = 78
    im = rgba((n, n))
    d = ImageDraw.Draw(im)
    pts = [(7, 53), (12, 34), (25, 19), (43, 11), (65, 10), (66, 29), (54, 50), (38, 62), (18, 62)]
    d.polygon(pts, fill="#e69c8b")
    d.line(pts[2:6], fill="#ffdfad", width=3)
    d.arc((4, 6, 70, 65), 19, 111, fill="#a75e64", width=2)
    return im
