# [Modified by Gemini - 2026-12-05] Hybrid procedural art & cross-OS typography/vector icons: Gemini's rich vector cartography, Blood-Moon / Brutalist monument art, 6 dramatic chiaroscuro living photos, pure PIL vector UI icons, & Codex's tactile materials/engraved portrait
"""Procedural cartography, theme-reactive monuments, chiaroscuro living photos, pure vector UI icons & materials."""
from __future__ import annotations

import hashlib
import math
import os
from functools import lru_cache
from pathlib import Path
from typing import Any

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps


def mix(a: tuple[int, int, int], b: tuple[int, int, int], f: float) -> tuple[int, int, int]:
    f = max(0.0, min(1.0, float(f)))
    return tuple(round(x + (y - x) * f) for x, y in zip(a, b))


FONTS: dict[str, tuple[str, ...]] = {
    "ui": ("segoeui.ttf", "DejaVuSans.ttf", "LiberationSans-Regular.ttf", "Arial.ttf", "Helvetica.ttc"),
    "bold": ("segoeuib.ttf", "DejaVuSans-Bold.ttf", "LiberationSans-Bold.ttf", "Arial Bold.ttf"),
    "black": ("seguibl.ttf", "arialbd.ttf", "DejaVuSans-Bold.ttf", "Arial Black.ttf"),
    "mono": ("consola.ttf", "DejaVuSansMono.ttf", "LiberationMono-Regular.ttf", "Menlo.ttc"),
    "serif": ("georgia.ttf", "DejaVuSerif.ttf", "LiberationSerif-Regular.ttf", "Times New Roman.ttf"),
    "mast": ("BOD_BI.TTF", "georgiaz.ttf", "DejaVuSerif-BoldItalic.ttf", "Georgia Bold Italic.ttf"),
    "headline": ("BOD_CB.TTF", "georgiab.ttf", "DejaVuSerif-Bold.ttf", "Times New Roman Bold.ttf"),
    "cond": ("impact.ttf", "arialbd.ttf", "DejaVuSansCondensed-Bold.ttf", "Arial Narrow Bold.ttf"),
}


@lru_cache(maxsize=512)
def font(kind: str, size: int) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    roots = [
        Path(os.environ.get("WINDIR", "C:/Windows")) / "Fonts",
        Path("/usr/share/fonts/truetype/dejavu"),
        Path("/usr/share/fonts/truetype/liberation"),
        Path("/usr/share/fonts"),
        Path("/System/Library/Fonts/Supplemental"),
        Path("/System/Library/Fonts"),
        Path("/Library/Fonts"),
    ]
    candidates = FONTS.get(kind, FONTS["ui"])
    for name in candidates:
        for root in roots:
            p = root / name
            if p.is_file():
                try:
                    return ImageFont.truetype(str(p), max(1, int(size)))
                except OSError:
                    continue
        try:
            return ImageFont.truetype(name, max(1, int(size)))
        except OSError:
            continue
    return ImageFont.load_default(size=max(1, int(size)))


def seed(label: Any) -> int:
    return int.from_bytes(hashlib.blake2s(str(label).encode("utf-8"), digest_size=4).digest(), "little")


def noise(rng: np.random.Generator, w: int, h: int, nx: int, ny: int) -> np.ndarray:
    a = rng.normal(0.0, 1.0, (ny, nx)).astype("f4")
    return cv2.resize(a, (w, h), interpolation=cv2.INTER_CUBIC)


def graded(field: np.ndarray, low: tuple[int, int, int], high: tuple[int, int, int]) -> Image.Image:
    a = np.clip(field, 0.0, 1.0)[..., None]
    lo = np.asarray(low, dtype=np.float32)
    hi = np.asarray(high, dtype=np.float32)
    return Image.fromarray(np.uint8(np.clip(lo + a * (hi - lo), 0, 255)))


# ---------------- Pure PIL Vector UI Icons (Zero Cross-OS Missing-Glyph Boxes!) ----------------
def draw_vector_icon(
    d: ImageDraw.ImageDraw,
    name: str,
    cx: float,
    cy: float,
    sz: float,
    color: tuple[int, int, int] | tuple[int, int, int, int],
    *,
    accent: tuple[int, int, int] | None = None,
    w: float | None = None,
) -> None:
    """Draw crisp cross-OS vector UI icons strictly via Pillow primitives."""
    lw = max(1, round(w if w is not None else sz * 0.13))
    r = sz * 0.44
    if name == "spotify":
        d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=accent or color)
        ink = (18, 18, 20)
        for dy, span in ((-0.18, 0.56), (0.04, 0.46), (0.24, 0.34)):
            box = (cx - r * span, cy + r * (dy - 0.18), cx + r * span, cy + r * (dy + 0.52))
            d.arc(box, 215, 325, fill=ink, width=max(2, round(lw * 1.0)))
    elif name == "search":
        rr = r * 0.68
        d.ellipse((cx - r * 0.85, cy - r * 0.85, cx - r * 0.85 + rr * 2, cy - r * 0.85 + rr * 2), outline=color, width=lw)
        d.line((cx + r * 0.18, cy + r * 0.18, cx + r * 0.86, cy + r * 0.86), fill=color, width=max(2, round(lw * 1.15)))
    elif name == "pause":
        bw = r * 0.30
        bh = r * 0.95
        gap = r * 0.20
        d.rounded_rectangle((cx - gap - bw, cy - bh * 0.5, cx - gap, cy + bh * 0.5), radius=max(1, round(bw * 0.3)), fill=color)
        d.rounded_rectangle((cx + gap, cy - bh * 0.5, cx + gap + bw, cy + bh * 0.5), radius=max(1, round(bw * 0.3)), fill=color)
    elif name == "play":
        d.polygon([(cx - r * 0.45, cy - r * 0.65), (cx - r * 0.45, cy + r * 0.65), (cx + r * 0.68, cy)], fill=color)
    elif name == "prev":
        d.rectangle((cx - r * 0.68, cy - r * 0.52, cx - r * 0.46, cy + r * 0.52), fill=color)
        d.polygon([(cx + r * 0.58, cy - r * 0.55), (cx + r * 0.58, cy + r * 0.55), (cx - r * 0.35, cy)], fill=color)
    elif name == "next":
        d.rectangle((cx + r * 0.46, cy - r * 0.52, cx + r * 0.68, cy + r * 0.52), fill=color)
        d.polygon([(cx - r * 0.58, cy - r * 0.55), (cx - r * 0.58, cy + r * 0.55), (cx + r * 0.35, cy)], fill=color)
    elif name == "shuffle":
        d.line((cx - r * 0.78, cy + r * 0.36, cx - r * 0.15, cy + r * 0.36, cx + r * 0.25, cy - r * 0.36, cx + r * 0.72, cy - r * 0.36), fill=color, width=lw)
        d.line((cx - r * 0.78, cy - r * 0.36, cx - r * 0.15, cy - r * 0.36, cx + r * 0.25, cy + r * 0.36, cx + r * 0.72, cy + r * 0.36), fill=color, width=lw)
    elif name == "plus_circle":
        d.ellipse((cx - r * 0.78, cy - r * 0.78, cx + r * 0.78, cy + r * 0.78), outline=color, width=lw)
        d.line((cx - r * 0.38, cy, cx + r * 0.38, cy), fill=color, width=lw)
        d.line((cx, cy - r * 0.38, cx, cy + r * 0.38), fill=color, width=lw)
    elif name == "download":
        d.ellipse((cx - r * 0.78, cy - r * 0.78, cx + r * 0.78, cy + r * 0.78), outline=color, width=lw)
        d.line((cx, cy - r * 0.40, cx, cy + r * 0.32), fill=color, width=lw)
        d.line((cx - r * 0.28, cy + r * 0.06, cx, cy + r * 0.36, cx + r * 0.28, cy + r * 0.06), fill=color, width=lw)
    elif name == "dots":
        dr = max(2, round(r * 0.17))
        for dx in (-r * 0.52, 0.0, r * 0.52):
            d.ellipse((cx + dx - dr, cy - dr, cx + dx + dr, cy + dr), fill=color)
    elif name == "home":
        d.polygon([(cx, cy - r * 0.78), (cx - r * 0.80, cy - r * 0.05), (cx + r * 0.80, cy - r * 0.05)], outline=color, width=lw)
        d.rectangle((cx - r * 0.55, cy - r * 0.05, cx + r * 0.55, cy + r * 0.72), outline=color, width=lw)
    elif name == "chevron_right":
        d.line((cx - r * 0.28, cy - r * 0.55, cx + r * 0.34, cy, cx - r * 0.28, cy + r * 0.55), fill=color, width=max(2, round(lw * 1.15)))
    elif name == "chevron_down":
        d.line((cx - r * 0.52, cy - r * 0.22, cx, cy + r * 0.32, cx + r * 0.52, cy - r * 0.22), fill=color, width=max(2, round(lw * 1.1)))
    elif name == "folder_mini":
        d.rounded_rectangle((cx - r * 0.82, cy - r * 0.55, cx - r * 0.10, cy - r * 0.10), radius=max(1, round(r * 0.14)), fill=color)
        d.rounded_rectangle((cx - r * 0.82, cy - r * 0.32, cx + r * 0.82, cy + r * 0.64), radius=max(1, round(r * 0.18)), fill=color)
    elif name == "code_file":
        d.line((cx - r * 0.32, cy - r * 0.42, cx - r * 0.72, cy, cx - r * 0.32, cy + r * 0.42), fill=color, width=lw)
        d.line((cx + r * 0.32, cy - r * 0.42, cx + r * 0.72, cy, cx + r * 0.32, cy + r * 0.42), fill=color, width=lw)
    elif name == "share":
        d.line((cx - r * 0.55, cy + r * 0.45, cx + r * 0.52, cy - r * 0.52), fill=color, width=lw)
        d.line((cx + r * 0.02, cy - r * 0.52, cx + r * 0.55, cy - r * 0.52, cx + r * 0.55, cy + r * 0.02), fill=color, width=lw)
    elif name == "wifi":
        for frac in (0.34, 0.62, 0.90):
            rr = r * frac
            d.arc((cx - rr, cy + r * 0.45 - rr * 1.45, cx + rr, cy + r * 0.45 + rr * 0.55), 222, 318, fill=color, width=lw)
        dr = max(2, round(r * 0.15))
        d.ellipse((cx - dr, cy + r * 0.32 - dr, cx + dr, cy + r * 0.32 + dr), fill=color)
    elif name == "bluetooth":
        d.line(
            (
                cx - r * 0.42, cy - r * 0.38,
                cx + r * 0.42, cy + r * 0.38,
                cx, cy + r * 0.76,
                cx, cy - r * 0.76,
                cx + r * 0.42, cy - r * 0.38,
                cx - r * 0.42, cy + r * 0.38,
            ),
            fill=color,
            width=lw,
        )
    elif name == "airplane":
        d.line((cx, cy - r * 0.78, cx, cy + r * 0.75), fill=color, width=max(2, round(lw * 1.2)))
        d.line((cx - r * 0.76, cy + r * 0.08, cx, cy - r * 0.24, cx + r * 0.76, cy + r * 0.08), fill=color, width=max(2, round(lw * 1.15)))
        d.line((cx - r * 0.34, cy + r * 0.62, cx + r * 0.34, cy + r * 0.62), fill=color, width=lw)
    elif name == "shield":
        d.polygon(
            [
                (cx, cy - r * 0.80),
                (cx + r * 0.68, cy - r * 0.45),
                (cx + r * 0.56, cy + r * 0.28),
                (cx, cy + r * 0.80),
                (cx - r * 0.56, cy + r * 0.28),
                (cx - r * 0.68, cy - r * 0.45),
            ],
            outline=color,
            width=lw,
        )
    elif name == "sun":
        cr = r * 0.38
        d.ellipse((cx - cr, cy - cr, cx + cr, cy + cr), outline=color, width=lw)
        for k in range(8):
            ang = k * math.pi / 4.0
            d.line(
                (cx + math.cos(ang) * r * 0.58, cy + math.sin(ang) * r * 0.58, cx + math.cos(ang) * r * 0.88, cy + math.sin(ang) * r * 0.88),
                fill=color,
                width=lw,
            )
    elif name == "captions":
        d.rounded_rectangle((cx - r * 0.82, cy - r * 0.55, cx + r * 0.82, cy + r * 0.55), radius=max(2, round(r * 0.18)), outline=color, width=lw)
        d.line((cx - r * 0.48, cy - r * 0.12, cx + r * 0.48, cy - r * 0.12), fill=color, width=lw)
        d.line((cx - r * 0.48, cy + r * 0.20, cx + r * 0.22, cy + r * 0.20), fill=color, width=lw)
    elif name == "volume":
        d.polygon(
            [(cx - r * 0.72, cy - r * 0.25), (cx - r * 0.34, cy - r * 0.25), (cx + r * 0.08, cy - r * 0.62),
             (cx + r * 0.08, cy + r * 0.62), (cx - r * 0.34, cy + r * 0.25), (cx - r * 0.72, cy + r * 0.25)],
            fill=color,
        )
        d.arc((cx - r * 0.05, cy - r * 0.45, cx + r * 0.55, cy + r * 0.45), 310, 50, fill=color, width=lw)
        d.arc((cx + r * 0.08, cy - r * 0.68, cx + r * 0.82, cy + r * 0.68), 315, 45, fill=color, width=lw)
    elif name == "battery":
        d.rounded_rectangle((cx - r * 0.82, cy - r * 0.42, cx + r * 0.62, cy + r * 0.42), radius=max(1, round(r * 0.12)), outline=color, width=lw)
        d.rectangle((cx - r * 0.66, cy - r * 0.25, cx + r * 0.30, cy + r * 0.25), fill=color)
        d.rectangle((cx + r * 0.66, cy - r * 0.18, cx + r * 0.84, cy + r * 0.18), fill=color)
    elif name == "arrow_right":
        d.line((cx - r * 0.68, cy, cx + r * 0.62, cy), fill=color, width=lw)
        d.line((cx + r * 0.18, cy - r * 0.42, cx + r * 0.65, cy, cx + r * 0.18, cy + r * 0.42), fill=color, width=lw)
    elif name == "star":
        pts = []
        for vi in range(10):
            ang = -math.pi * 0.5 + vi * math.pi / 5.0
            rad = r * (0.95 if vi % 2 == 0 else 0.42)
            pts.append((cx + math.cos(ang) * rad, cy + math.sin(ang) * rad))
        d.polygon(pts, fill=color)
    elif name == "heart":
        hr = r * 0.42
        d.ellipse((cx - hr * 1.45, cy - hr * 1.10, cx + hr * 0.15, cy + hr * 0.50), fill=color)
        d.ellipse((cx - hr * 0.15, cy - hr * 1.10, cx + hr * 1.45, cy + hr * 0.50), fill=color)
        d.polygon([(cx - hr * 1.38, cy - hr * 0.15), (cx + hr * 1.38, cy - hr * 0.15), (cx, cy + r * 0.86)], fill=color)
    elif name == "comment":
        d.rounded_rectangle((cx - r * 0.72, cy - r * 0.60, cx + r * 0.72, cy + r * 0.36), radius=max(2, round(r * 0.28)), outline=color, width=lw)
        d.polygon([(cx - r * 0.34, cy + r * 0.34), (cx - r * 0.42, cy + r * 0.76), (cx + r * 0.04, cy + r * 0.34)], fill=color)
    elif name == "repost":
        d.arc((cx - r * 0.68, cy - r * 0.62, cx + r * 0.68, cy + r * 0.62), 20, 320, fill=color, width=lw)
        d.polygon([(cx + r * 0.48, cy - r * 0.48), (cx + r * 0.82, cy - r * 0.20), (cx + r * 0.36, cy - r * 0.12)], fill=color)
    elif name == "music":
        d.line((cx - r * 0.20, cy + r * 0.46, cx - r * 0.20, cy - r * 0.60, cx + r * 0.58, cy - r * 0.76, cx + r * 0.58, cy + r * 0.28), fill=color, width=lw)
        d.ellipse((cx - r * 0.62, cy + r * 0.22, cx - r * 0.10, cy + r * 0.72), fill=color)
        d.ellipse((cx + r * 0.16, cy + r * 0.04, cx + r * 0.68, cy + r * 0.54), fill=color)
    elif name == "win_logo":
        gap = max(1, round(r * 0.14))
        s = r * 0.72
        d.rectangle((cx - s, cy - s, cx - gap, cy - gap), fill=color)
        d.rectangle((cx + gap, cy - s, cx + s, cy - gap), fill=color)
        d.rectangle((cx - s, cy + gap, cx - gap, cy + s), fill=color)
        d.rectangle((cx + gap, cy + gap, cx + s, cy + s), fill=color)
    elif name == "browser":
        d.ellipse((cx - r * 0.82, cy - r * 0.82, cx + r * 0.82, cy + r * 0.82), outline=color, width=lw)
        d.ellipse((cx - r * 0.34, cy - r * 0.34, cx + r * 0.34, cy + r * 0.34), fill=accent or color)
    elif name == "terminal":
        d.rounded_rectangle((cx - r * 0.82, cy - r * 0.66, cx + r * 0.82, cy + r * 0.66), radius=max(2, round(r * 0.16)), outline=color, width=lw)
        d.line((cx - r * 0.42, cy - r * 0.24, cx - r * 0.10, cy, cx - r * 0.42, cy + r * 0.24), fill=color, width=lw)
        d.line((cx + r * 0.06, cy + r * 0.24, cx + r * 0.46, cy + r * 0.24), fill=color, width=lw)


# ---------------- Theme-Reactive Monument Artwork (Gemini 4 Neon Craft!) ----------------
def monument_art(
    n: int,
    p: dict[str, tuple[int, int, int]],
    theme: str,
    monochrome: bool = False,
) -> Image.Image:
    """High-craft procedural architectural monument adapting automatically to theme & palette."""
    yy, xx = np.mgrid[0:n, 0:n].astype(np.float32) / float(n)
    tlow = str(theme).lower()
    is_ember = any(k in tlow for k in ("blood", "ember", "crimson", "fire", "moon", "flame", "ruby"))

    if is_ember:
        top_c = np.array([28.0, 14.0, 22.0], dtype=np.float32)
        mid_c = np.array([152.0, 48.0, 38.0], dtype=np.float32)
        bot_c = np.array([32.0, 20.0, 18.0], dtype=np.float32)
    else:
        top_c = np.array([134.0, 172.0, 205.0], dtype=np.float32)
        mid_c = np.array([216.0, 232.0, 240.0], dtype=np.float32)
        bot_c = np.array([68.0, 104.0, 72.0], dtype=np.float32)

    sky_t = np.clip(yy / 0.68, 0.0, 1.0)[..., None]
    arr = top_c * (1.0 - sky_t) + mid_c * sky_t
    cloud = (np.sin(xx * 11.0 + yy * 4.0) * 0.5 + 0.5) * np.exp(-((yy - 0.34) / 0.22) ** 2)
    arr = np.clip(arr + cloud[..., None] * 26.0, 0.0, 255.0)
    hill_y = 0.68 + 0.045 * np.sin(xx * 5.2 + 0.8)
    hill_mask = (yy > hill_y)[..., None].astype(np.float32)
    arr = arr * (1.0 - hill_mask) + (bot_c * (0.74 + 0.26 * (1.0 - yy[..., None]))) * hill_mask
    im = Image.fromarray(np.uint8(np.clip(arr, 0, 255)), "RGB")
    dr = ImageDraw.Draw(im, "RGBA")

    cx, cy = n * 0.5, n * 0.48
    if is_ember:
        # Glowing blood moon behind angular obsidian monolith wings
        r_m = int(n * 0.23)
        dr.ellipse((cx - r_m - 10, cy - r_m - n * 0.06 - 10, cx + r_m + 10, cy + r_m - n * 0.06 + 10), fill=(242, 92, 60, 95))
        dr.ellipse((cx - r_m, cy - r_m - n * 0.06, cx + r_m, cy + r_m - n * 0.06), fill=(228, 66, 50, 245))
        dr.polygon([(cx, n * 0.14), (cx + n * 0.092, n * 0.72), (cx - n * 0.092, n * 0.72)], fill=(24, 18, 26, 255), outline=(248, 200, 96, 210))
        dr.polygon(
            [(cx - n * 0.29, n * 0.52), (cx - n * 0.05, n * 0.37), (cx - n * 0.06, n * 0.72), (cx - n * 0.23, n * 0.72)],
            fill=(38, 28, 36, 255),
        )
        dr.polygon(
            [(cx + n * 0.29, n * 0.52), (cx + n * 0.05, n * 0.37), (cx + n * 0.06, n * 0.72), (cx + n * 0.23, n * 0.72)],
            fill=(18, 14, 20, 255),
        )
    else:
        # Brutalist Podgaric-style concrete wing monument with brushed-steel circular core
        wing_l = [(cx - n * 0.36, cy - n * 0.18), (cx - n * 0.06, cy - n * 0.08), (cx - n * 0.07, cy + n * 0.22), (cx - n * 0.30, cy + n * 0.14)]
        wing_r = [(cx + n * 0.36, cy - n * 0.18), (cx + n * 0.06, cy - n * 0.08), (cx + n * 0.07, cy + n * 0.22), (cx + n * 0.30, cy + n * 0.14)]
        dr.polygon(wing_l, fill=(214, 218, 222, 255), outline=(110, 116, 124, 255))
        dr.polygon(wing_r, fill=(184, 190, 196, 255), outline=(96, 102, 110, 255))
        for i in range(1, 5):
            u = i / 5.0
            dr.line(
                [(cx - n * (0.08 + u * 0.26), cy - n * 0.12 + u * n * 0.05), (cx - n * (0.08 + u * 0.20), cy + n * 0.16 - u * n * 0.02)],
                fill=(136, 142, 148, 205),
                width=max(2, n // 180),
            )
            dr.line(
                [(cx + n * (0.08 + u * 0.26), cy - n * 0.12 + u * n * 0.05), (cx + n * (0.08 + u * 0.20), cy + n * 0.16 - u * n * 0.02)],
                fill=(118, 124, 132, 205),
                width=max(2, n // 180),
            )
        dr.polygon([(cx - n * 0.09, cy + n * 0.30), (cx - n * 0.06, cy - n * 0.16), (cx + n * 0.06, cy - n * 0.16), (cx + n * 0.09, cy + n * 0.30)], fill=(172, 178, 184, 255))
        er = int(n * 0.095)
        dr.ellipse((cx - er, cy - er - n * 0.02, cx + er, cy + er - n * 0.02), fill=(72, 80, 90, 255), outline=(238, 242, 246, 255), width=max(3, n // 140))
        dr.ellipse((cx - er * 0.54, cy - er * 0.54 - n * 0.02, cx + er * 0.54, cy + er * 0.54 - n * 0.02), fill=(200, 210, 220, 255))

    dr.polygon([(cx - n * 0.18, n), (cx - n * 0.06, n * 0.72), (cx + n * 0.06, n * 0.72), (cx + n * 0.18, n)], fill=(156, 158, 154, 210))

    if monochrome:
        g = np.array(im.convert("L"), dtype=np.float32)
        g = np.clip((g - 128.0) * 1.28 + 128.0, 0, 255).astype(np.uint8)
        im = Image.fromarray(g, "L").convert("RGB")
    return im


def album_cover_art(n: int, p: dict[str, tuple[int, int, int]], theme: str, monogram: str) -> Image.Image:
    """Dramatic atmospheric album cover matching the manifest palette & theme."""
    rng = np.random.default_rng(seed((theme, "album_cover")))
    yy, xx = np.mgrid[0:n, 0:n].astype(np.float32) / float(n)
    rad = np.sqrt((xx - 0.5) ** 2 + (yy - 0.38) ** 2)
    field = np.clip(0.86 - rad * 1.05 + 0.05 * noise(rng, n, n, 8, 8), 0.0, 1.0)
    im = graded(field, p["spotify_album_bot"], mix(p["spotify_album_top"], (255, 255, 255), 0.25))
    dr = ImageDraw.Draw(im, "RGBA")
    # Volumetric diagonal light beams
    dr.polygon([(0, 0), (n * 0.28, 0), (n * 0.76, n), (n * 0.44, n)], fill=(255, 255, 255, 36))
    dr.polygon([(n, 0), (n * 0.76, 0), (n * 0.22, n), (n * 0.50, n)], fill=(255, 255, 255, 24))
    # Subtle hooded/horizon silhouette + crisp monogram emblem
    dr.polygon([(n * 0.20, n), (n * 0.36, n * 0.54), (n * 0.50, n * 0.42), (n * 0.64, n * 0.54), (n * 0.80, n)], fill=(14, 14, 18, 225))
    dr.ellipse((n * 0.41, n * 0.24, n * 0.59, n * 0.44), fill=(16, 16, 20, 235), outline=(*p["desktop_accent"], 190), width=max(2, n // 180))
    f_m = font("black", int(n * 0.16))
    dr.text((n * 0.5, n * 0.72), monogram, font=f_m, fill=(255, 255, 255, 225), anchor="mm")
    return im


def wallpaper(n: int, p: dict[str, tuple[int, int, int]], theme: str) -> Image.Image:
    """Flowing sculpted Windows 11-inspired glass ribbon wallpaper."""
    y, x = np.mgrid[-1:1 : n * 1j, -1:1 : n * 1j]
    im = graded(0.06 + 0.24 * (1.0 - np.clip(np.hypot(x + 0.18, y + 0.20) / 1.65, 0.0, 1.0)), p["desktop_bg"], p["desktop_accent"])
    d = ImageDraw.Draw(im)
    for j in range(210):
        t = j / 209.0
        a = np.linspace(-2.6, 2.35, 320)
        radius = 0.22 + 0.38 * t + 0.145 * np.sin(2.8 * a - t * 3.2) + 0.075 * np.cos(4.0 * a + t * 4.0)
        px = 0.53 + radius * np.cos(a + 0.35)
        py = 0.47 + radius * 0.77 * np.sin(a + 0.35) + 0.14 * t
        v = 0.16 + 0.70 * (0.5 + 0.5 * math.sin(t * 15.0 - 0.8)) ** 2
        tone = mix(p["desktop_bg"], p["desktop_accent"], v)
        if t > 0.94:
            tone = mix(tone, p["map_day_road"], (t - 0.94) * 4.0)
        d.line(list(zip(n * px, n * py)), fill=tone, width=max(2, n // 220))
    return im


def portrait(n: int, p: dict[str, tuple[int, int, int]], theme: str) -> Image.Image:
    """Engraved side-lit three-quarter profile designed to pop inside circular map medallions."""
    low = mix(p["desktop_bg"], p["paper_ink"], 0.22)
    high = mix(p["map_day_road"], p["desktop_accent"], 0.28)
    rng = np.random.default_rng(seed((theme, "portrait")))
    yy, xx = np.mgrid[0:n, 0:n] / float(n)
    im = graded(0.28 + 0.36 * (1.0 - xx) + 0.05 * noise(rng, n, n, 8, 8), low, high)
    dr = ImageDraw.Draw(im)

    def poly(pts, f):
        dr.polygon([(round(x * n), round(y * n)) for x, y in pts], fill=mix(low, high, f))

    def line(pts, f, width):
        dr.line([(round(x * n), round(y * n)) for x, y in pts], fill=mix(low, high, f), width=max(1, round(n * width)), joint="curve")

    for j in range(0, n, 7):
        dr.line((j, 0, j + n // 3, n), fill=mix(low, high, 0.48), width=1)
    poly([(-0.08, 1), (0.10, 0.82), (0.32, 0.71), (0.33, 0.38), (0.44, 0.15), (0.61, 0.097), (0.74, 0.17), (0.79, 0.34), (0.75, 0.66), (0.94, 0.83), (1.14, 1)], 0.13)
    poly([(0.21, 0.8), (0.35, 0.46), (0.39, 0.25), (0.50, 0.16), (0.65, 0.14), (0.52, 0.24), (0.47, 0.44), (0.47, 0.74), (0.36, 0.89)], 0.27)
    poly([(0.43, 0.38), (0.49, 0.26), (0.61, 0.21), (0.71, 0.24), (0.75, 0.35), (0.75, 0.42), (0.82, 0.51), (0.77, 0.54), (0.74, 0.68), (0.65, 0.76), (0.49, 0.66), (0.42, 0.51)], 0.73)
    poly([(0.41, 0.37), (0.45, 0.24), (0.56, 0.175), (0.67, 0.18), (0.75, 0.25), (0.77, 0.33), (0.68, 0.29), (0.59, 0.32), (0.49, 0.43)], 0.10)
    poly([(0.49, 0.39), (0.59, 0.33), (0.68, 0.34), (0.71, 0.39), (0.65, 0.42), (0.58, 0.43)], 0.56)
    poly([(0.56, 0.46), (0.64, 0.404), (0.716, 0.403), (0.696, 0.429), (0.632, 0.438)], 0.18)
    line([(0.617, 0.455), (0.651, 0.442), (0.698, 0.444)], 0.17, 0.009)
    dr.ellipse((int(0.652 * n), int(0.436 * n), int(0.668 * n), int(0.453 * n)), fill=low)
    poly([(0.435, 0.474), (0.548, 0.508), (0.682, 0.506), (0.764, 0.478), (0.79, 0.536), (0.758, 0.634), (0.686, 0.728), (0.574, 0.733), (0.478, 0.658)], 0.18)
    for j in range(28):
        u = j / 27.0
        line([(0.457 + 0.024 * u, 0.504 + 0.10 * u), (0.541 + 0.035 * u, 0.552 + 0.14 * u), (0.68, 0.546 + 0.14 * u), (0.767 - 0.049 * u, 0.502 + 0.14 * u)], 0.30 + 0.08 * math.cos(j * 1.14), 0.0016)
    poly([(0.36, 0.76), (0.48, 0.66), (0.604, 0.77), (0.677, 0.77), (0.78, 0.658), (0.81, 0.746), (0.67, 0.891), (0.53, 0.9)], 0.23)
    line([(0.30, 0.72), (0.32, 0.4), (0.395, 0.23), (0.50, 0.14), (0.615, 0.11)], 0.52, 0.003)
    rgb = np.asarray(im).astype(np.int16) + rng.normal(0, 2.2, (n, n, 1))
    return Image.fromarray(np.uint8(np.clip(rgb, 0, 255)))


# ---------------- Rich Vector Cartography Maps (Gemini 4 Neon Upgrade!) ----------------
def map_plate(
    p: dict[str, tuple[int, int, int]],
    mode: str,
    labels: list[str],
    theme: str,
    n: int = 1600,
) -> Image.Image:
    """Google Maps-style procedural vector atlas ('day' | 'night' | 'teal') with rivers, parks, contours & route pills."""
    rng = np.random.default_rng(seed((theme, "hybrid_atlas", mode)))
    if mode == "night":
        bg = p["map_night_bg"]
        park = mix(bg, (16, 48, 32), 0.34)
        water = mix(bg, (14, 30, 74), 0.55)
        road_main = p["map_night_road"]
        road_case = mix(bg, (0, 0, 0), 0.45)
        road_sec = mix(road_main, bg, 0.36)
        lbl_col = (218, 186, 210)
        hwy_col = mix(road_main, (226, 128, 186), 0.28)
        pin_c = p["map_night_accent"]
    elif mode == "teal":
        bg = p["map_teal_bg"]
        park = mix(bg, (24, 78, 58), 0.40)
        water = mix(bg, (48, 122, 162), 0.55)
        road_main = (232, 245, 240)
        road_case = mix(bg, (16, 38, 32), 0.45)
        road_sec = mix(bg, (216, 238, 230), 0.40)
        lbl_col = (242, 250, 246)
        hwy_col = (246, 224, 148)
        pin_c = (245, 224, 130)
    else:
        bg = p["map_day_bg"]
        park = mix(bg, (140, 226, 160), 0.55)
        water = p["map_day_water"]
        road_main = p["map_day_road"]
        road_case = mix(bg, (124, 152, 138), 0.52)
        road_sec = mix(bg, (255, 255, 255), 0.72)
        lbl_col = (52, 72, 64)
        hwy_col = (255, 224, 130)
        pin_c = (44, 162, 88)

    im = Image.new("RGB", (n, n), bg)
    dr = ImageDraw.Draw(im, "RGBA")

    # Multi-zone park polygons
    park_polys = [
        [(0, 0), (n * 0.42, 0), (n * 0.34, n * 0.36), (0, n * 0.48)],
        [(n * 0.62, n * 0.10), (n, n * 0.04), (n, n * 0.54), (n * 0.70, n * 0.46)],
        [(n * 0.08, n * 0.62), (n * 0.48, n * 0.58), (n * 0.44, n), (0, n)],
        [(n * 0.58, n * 0.72), (n * 0.96, n * 0.68), (n, n), (n * 0.62, n)],
    ]
    for poly in park_polys:
        dr.polygon(poly, fill=(*park, 235))

    # Quantised topographic contour lines
    terrain = noise(rng, n // 2, n // 2, 8, 8) * 0.65 + noise(rng, n // 2, n // 2, 22, 22) * 0.18
    for lvl in np.arange(-1.2, 1.3, 0.22):
        cs, _ = cv2.findContours(np.uint8(terrain > lvl), cv2.RETR_LIST, cv2.CHAIN_APPROX_SIMPLE)
        for cnt in cs:
            if len(cnt) > 18:
                pts = [(int(pt[0][0] * 2), int(pt[0][1] * 2)) for pt in cnt]
                dr.line(pts, fill=(*road_case, 58), width=2)

    # Winding dual-branch river
    river_pts = [
        (n * (0.04 + 0.92 * (i / 43.0)), n * (0.78 - 0.58 * (i / 43.0) + 0.075 * math.sin((i / 43.0) * math.pi * 3.1 + 0.4)))
        for i in range(44)
    ]
    dr.line(river_pts, fill=(*water, 255), width=max(8, int(n * 0.028)), joint="curve")
    branch_pts = [(n * 0.46, n * 0.52), (n * 0.41, n * 0.34), (n * 0.34, n * 0.18), (n * 0.25, 0.0)]
    dr.line(branch_pts, fill=(*water, 245), width=max(5, int(n * 0.016)), joint="curve")

    # Secondary urban street grid
    for _ in range(72):
        x0 = float(rng.uniform(-0.08, 1.08) * n)
        y0 = float(rng.uniform(-0.08, 1.08) * n)
        ang = float(rng.choice([0.0, 0.32, -0.28, 1.57, 1.24, -1.32, 0.78, -0.78]))
        ln = float(rng.uniform(0.16, 0.58) * n)
        dr.line([(x0, y0), (x0 + math.cos(ang) * ln, y0 + math.sin(ang) * ln)], fill=(*road_sec, 200), width=max(3, n // 300))

    # Major curved arterial highways (casing + bright core)
    highways = [
        [(0, n * 0.26), (n * 0.32, n * 0.30), (n * 0.54, n * 0.46), (n * 0.78, n * 0.58), (n, n * 0.64)],
        [(n * 0.18, 0), (n * 0.28, n * 0.32), (n * 0.48, n * 0.54), (n * 0.58, n * 0.80), (n * 0.52, n)],
        [(n * 0.86, 0), (n * 0.74, n * 0.28), (n * 0.52, n * 0.48), (n * 0.28, n * 0.74), (n * 0.10, n)],
    ]
    w_case = max(10, n // 125)
    w_core = max(6, n // 185)
    for idx, pts in enumerate(highways):
        dr.line(pts, fill=(*road_case, 235), width=w_case, joint="curve")
        dr.line(pts, fill=(*(hwy_col if idx == 0 else road_main), 255), width=w_core, joint="curve")

    # Cartographic POI labels + route shield pills (M20, E76, R44)
    coords = [
        (0.22, 0.22), (0.70, 0.20), (0.26, 0.68), (0.74, 0.68),
        (0.50, 0.16), (0.16, 0.46), (0.82, 0.44), (0.50, 0.84),
        (0.36, 0.38), (0.64, 0.54), (0.34, 0.82), (0.68, 0.86),
    ]
    f_lbl = font("bold", int(n * 0.0155))
    f_badge = font("bold", int(n * 0.0125))
    lbls = labels or ["North Ridge", "Central Basin", "Harbor View", "Summit Pass"]
    for i, (cx_n, cy_n) in enumerate(coords):
        lbl = lbls[i % len(lbls)]
        px, py = int(cx_n * n), int(cy_n * n)
        dr.ellipse((px - 8, py - 8, px + 8, py + 8), fill=(*pin_c, 240), outline=(255, 255, 255, 235), width=2)
        dr.text((px + 14, py - 11), lbl, font=f_lbl, fill=(*lbl_col, 230), stroke_width=2, stroke_fill=(*bg, 220))

    badges = [(0.34, 0.30, "M20"), (0.72, 0.56, "E76"), (0.48, 0.55, "R44")]
    pill_fill = (248, 250, 252, 238) if mode != "night" else (62, 26, 52, 242)
    pill_txt = (44, 52, 60, 255) if mode != "night" else (240, 218, 234, 255)
    for bx, by, code in badges:
        px, py = int(bx * n), int(by * n)
        dr.rounded_rectangle((px - 24, py - 12, px + 24, py + 12), radius=5, fill=pill_fill, outline=(*road_case, 230), width=2)
        dr.text((px, py), code, font=f_badge, fill=pill_txt, anchor="mm")

    return im


# ---------------- 6 Dramatic Chiaroscuro Monochrome Living Photos (Scene 12!) ----------------
def living_photo(
    idx: int,
    p: dict[str, tuple[int, int, int]],
    theme: str,
    monogram: str,
    size: tuple[int, int] = (720, 720),
) -> Image.Image:
    """6 genuinely distinct high-contrast monochrome editorial photo plates for Scene 12."""
    w, h = size
    k = idx % 6
    if k == 0:
        im = album_cover_art(max(w, h), p, theme, monogram).resize((w, h), Image.Resampling.LANCZOS).convert("L").convert("RGB")
        dr = ImageDraw.Draw(im, "RGBA")
        dr.polygon([(0, 0), (w * 0.25, 0), (w * 0.72, h), (w * 0.45, h)], fill=(255, 255, 255, 62))
    elif k == 1:
        im = monument_art(max(w, h), p, theme, monochrome=True).resize((w, h), Image.Resampling.LANCZOS)
    elif k == 2:
        # Rain-slick midnight avenue with converging streetlamps & lone silhouette
        im = Image.new("RGB", (w, h), (22, 22, 24))
        dr = ImageDraw.Draw(im, "RGBA")
        for y in range(int(h * 0.62)):
            v = int(24 + 92 * (y / (h * 0.62)) ** 1.8)
            dr.line([(0, y), (w, y)], fill=(v, v, v, 255))
        dr.polygon([(0, 0), (w * 0.34, h * 0.46), (w * 0.34, h * 0.64), (0, h * 0.80)], fill=(18, 18, 20, 255))
        dr.polygon([(w, 0), (w * 0.66, h * 0.46), (w * 0.66, h * 0.64), (w, h * 0.80)], fill=(16, 16, 18, 255))
        dr.polygon([(w * 0.44, h * 0.60), (w * 0.56, h * 0.60), (w * 0.78, h), (w * 0.22, h)], fill=(102, 102, 104, 255))
        for u in (0.18, 0.36, 0.58, 0.82):
            lx, rx = int(w * (0.5 - 0.36 * u)), int(w * (0.5 + 0.36 * u))
            ly, r = int(h * (0.56 - 0.38 * u)), int(6 + 18 * u)
            dr.ellipse((lx - r, ly - r, lx + r, ly + r), fill=(248, 248, 250, 230))
            dr.ellipse((rx - r, ly - r, rx + r, ly + r), fill=(248, 248, 250, 230))
        dr.ellipse((w * 0.475, h * 0.46, w * 0.525, h * 0.54), fill=(10, 10, 12, 255))
        dr.polygon([(w * 0.44, h * 0.82), (w * 0.465, h * 0.54), (w * 0.535, h * 0.54), (w * 0.56, h * 0.82)], fill=(10, 10, 12, 255))
    elif k == 3:
        # Dramatic solar/lunar eclipse ring over jagged mountain ridges
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
        dist = np.sqrt(((xx - w * 0.5) / (h * 0.34)) ** 2 + ((yy - h * 0.42) / (h * 0.34)) ** 2)
        ring = np.exp(-((dist - 0.72) / 0.09) ** 2) * 238.0 + np.exp(-dist * dist * 1.4) * 58.0
        core_blk = (dist < 0.66).astype(np.float32)
        val = np.clip(ring * (1.0 - core_blk * 0.92) + 18.0, 0, 255).astype(np.uint8)
        im = Image.fromarray(val, "L").convert("RGB")
        dr = ImageDraw.Draw(im, "RGBA")
        dr.polygon([(0, h), (0, h * 0.72), (w * 0.22, h * 0.58), (w * 0.42, h * 0.70), (w * 0.64, h * 0.54), (w * 0.84, h * 0.68), (w, h * 0.62), (w, h)], fill=(12, 12, 14, 255))
    elif k == 4:
        # Chiaroscuro diagonal light bars & bold monogram emblem
        im = Image.new("RGB", (w, h), (28, 28, 30))
        dr = ImageDraw.Draw(im, "RGBA")
        for i in range(9):
            x0 = -120 + i * 120
            dr.polygon([(x0, 0), (x0 + 52, 0), (x0 + 280, h), (x0 + 210, h)], fill=(230, 230, 234, 34 if i % 2 else 74))
        cx, cy = w * 0.5, h * 0.5
        rr = int(min(w, h) * 0.24)
        dr.ellipse((cx - rr, cy - rr, cx + rr, cy + rr), fill=(18, 18, 20, 240), outline=(245, 245, 248, 245), width=8)
        dr.text((cx, cy), monogram, font=font("black", int(min(w, h) * 0.17)), fill=(248, 248, 250, 255), anchor="mm")
    else:
        # Arena concert spotlights & crowd silhouette wave
        im = Image.new("RGB", (w, h), (18, 18, 20))
        dr = ImageDraw.Draw(im, "RGBA")
        for sx in (0.14, 0.38, 0.62, 0.86):
            dr.polygon(
                [(w * sx, 0), (w * sx + 30, 0), (w * (0.5 + (sx - 0.5) * 0.4) + 120, h * 0.82), (w * (0.5 + (sx - 0.5) * 0.4) - 120, h * 0.82)],
                fill=(242, 242, 246, 60),
            )
        dr.rectangle((0, int(h * 0.74), w, h), fill=(14, 14, 16, 255))
        for cx_u in np.linspace(0.04, 0.96, 26):
            rx = int(cx_u * w)
            rh = int(h * (0.14 + 0.08 * math.sin(cx_u * 19.0)))
            dr.ellipse((rx - 22, h - rh - 36, rx + 22, h - rh + 8), fill=(10, 10, 12, 255))
            dr.rectangle((rx - 18, h - rh, rx + 18, h), fill=(10, 10, 12, 255))

    # Warm archival newsprint colorization + subtle photographic halftone grain
    rng = np.random.default_rng(seed((theme, "photo_grain", k)))
    gray = ImageOps.grayscale(im)
    tinted = ImageOps.colorize(gray, p["paper_ink"], mix(p["paper_bg"], (255, 255, 255), 0.38))
    arr = np.asarray(tinted, dtype=np.float32) + rng.normal(0.0, 6.5, (h, w, 1))
    return Image.fromarray(np.uint8(np.clip(arr, 0, 255)))


def material(n: int, p: dict[str, tuple[int, int, int]], wood: bool, theme: str) -> Image.Image:
    """Tactile aged newsprint or warm rustic dark-oak tabletop planks."""
    rng = np.random.default_rng(seed((theme, "mat", wood)))
    y, x = np.mgrid[0:n, 0:n] / float(n)
    if wood:
        long_g = noise(rng, n, n, 7, 92)
        warp = noise(rng, n, n, 5, 6)
        growth = y * 108.0 + x * 4.5 + warp * 1.7 + np.sin(x * 7.0 + y * 17.0) * 1.2
        knots = np.sin(64.0 * np.sqrt((x * 0.64 - 0.30) ** 2 + (y * 2.0 - 0.78) ** 2) + warp)
        v = 0.52 + long_g * 0.12 + 0.10 * np.sin(growth * math.tau) + 0.055 * knots + 0.042 * noise(rng, n, n, 70, 280)
        # Plank bevel seams + gentle warm overhead studio lighting falloff
        v -= 0.34 * np.exp(-((np.mod(y + x * 0.032, 0.168) - 0.003) / 0.0026) ** 2)
        v *= 1.0 - 0.24 * ((x - 0.5) ** 2 + (y - 0.5) ** 2) * 2.0
        return graded(v, p["wood_dark"], mix(p["wood_base"], p["paper_bg"], 0.24))
    v = 0.90 + 0.029 * noise(rng, n, n, 8, 8) + rng.normal(0.0, 0.022, (n, n)) + 0.016 * np.sin((x * 0.9 + y) * 32.0)
    return graded(v, mix(p["paper_bg"], p["paper_ink"], 0.42), p["paper_bg"])


def fitted(path: str, size: tuple[int, int]) -> Image.Image:
    with Image.open(path) as src:
        return ImageOps.fit(ImageOps.exif_transpose(src).convert("RGB"), size, method=Image.Resampling.LANCZOS)
