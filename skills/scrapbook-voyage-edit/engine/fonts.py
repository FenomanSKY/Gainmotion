# [Modified by Gemini - 2026-12-08] Cross-OS Font Discovery & High-DPI Pillow/GL Texture Helpers for Scrapbook Voyage Edit
from __future__ import annotations

import importlib.util
import os
from functools import lru_cache
from pathlib import Path
from typing import Dict, List, Optional, Union

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont


def _discover_font_dirs() -> List[Path]:
    dirs: List[Path] = [
        Path(r"C:\Windows\Fonts"),
        Path("/System/Library/Fonts"),
        Path("/System/Library/Fonts/Supplemental"),
        Path("/Library/Fonts"),
        Path.home() / "Library" / "Fonts",
        Path("/usr/share/fonts"),
        Path("/usr/local/share/fonts"),
        Path.home() / ".local" / "share" / "fonts",
    ]
    spec = importlib.util.find_spec("matplotlib")
    if spec and spec.origin:
        mpl_fonts = Path(spec.origin).resolve().parent / "mpl-data" / "fonts" / "ttf"
        if mpl_fonts.is_dir():
            dirs.append(mpl_fonts)
    return dirs


FONT_PRESETS: Dict[str, List[str]] = {
    "impact": [
        "impact.ttf", "Impact.ttf", "Anton-Regular.ttf", "Oswald-Bold.ttf",
        "ARIALNB.TTF", "arialbd.ttf", "DejaVuSans-Bold.ttf", "LiberationSans-Bold.ttf",
    ],
    "sans_bold": [
        "segoeuib.ttf", "arialbd.ttf", "bahnschrift.ttf", "SFNSDisplay-Bold.otf",
        "HelveticaNeue.ttc", "DejaVuSans-Bold.ttf", "LiberationSans-Bold.ttf", "NotoSans-Bold.ttf",
    ],
    "sans": [
        "segoeui.ttf", "arial.ttf", "SFNSDisplay-Regular.otf", "HelveticaNeue.ttc",
        "DejaVuSans.ttf", "LiberationSans-Regular.ttf", "NotoSans-Regular.ttf",
    ],
    "condensed": [
        "ARIALNB.TTF", "bahnschrift.ttf", "impact.ttf", "Impact.ttf",
        "DejaVuSansCondensed-Bold.ttf", "LiberationSansNarrow-Bold.ttf", "DejaVuSans-Bold.ttf",
    ],
    "serif_bold": [
        "georgiab.ttf", "Georgia Bold.ttf", "timesbd.ttf",
        "DejaVuSerif-Bold.ttf", "LiberationSerif-Bold.ttf",
    ],
    "serif_italic": [
        "georgiai.ttf", "georgiaz.ttf", "Georgia Italic.ttf",
        "DejaVuSerif-BoldItalic.ttf", "LiberationSerif-Italic.ttf",
    ],
    "serif": [
        "georgia.ttf", "Georgia.ttf", "times.ttf", "DejaVuSerif.ttf", "LiberationSerif-Regular.ttf",
    ],
    "mono_bold": [
        "consolab.ttf", "Consolas Bold.ttf", "Menlo.ttc",
        "DejaVuSansMono-Bold.ttf", "LiberationMono-Bold.ttf",
    ],
    "mono": [
        "consola.ttf", "Consolas.ttf", "Menlo.ttc",
        "DejaVuSansMono.ttf", "LiberationMono-Regular.ttf",
    ],
    "script": [
        "segoeprb.ttf", "segoescb.ttf", "segoesc.ttf", "comicbd.ttf",
        "SnellRoundhand.ttc", "MarkerFelt.ttc", "URWChanceryL-MediItal.ttf",
        "georgiai.ttf", "DejaVuSerif-BoldItalic.ttf",
    ],
    "gothic_bold": [
        "GOTHICB.TTF", "bahnschrift.ttf", "segoeuib.ttf",
        "DejaVuSans-Bold.ttf", "LiberationSans-Bold.ttf",
    ],
}

_FONT_INDEX: Optional[Dict[str, str]] = None


def _get_font_index() -> Dict[str, str]:
    global _FONT_INDEX
    if _FONT_INDEX is not None:
        return _FONT_INDEX
    idx: Dict[str, str] = {}
    for root in _discover_font_dirs():
        if not root.exists():
            continue
        try:
            for dirpath, _dirnames, filenames in os.walk(root):
                for fn in filenames:
                    low = fn.lower()
                    if low.endswith((".ttf", ".otf", ".ttc")) and low not in idx:
                        idx[low] = os.path.join(dirpath, fn)
        except OSError:
            continue
    _FONT_INDEX = idx
    return idx


def resolve_font_path(style: str = "sans_bold") -> Optional[str]:
    idx = _get_font_index()
    candidates = FONT_PRESETS.get(style, [style] + FONT_PRESETS["sans_bold"])
    for fname in candidates:
        hit = idx.get(fname.lower())
        if hit and os.path.isfile(hit):
            return hit
    for fallback in ("arialbd.ttf", "arial.ttf", "dejavusans-bold.ttf", "dejavusans.ttf", "liberationsans-bold.ttf"):
        hit = idx.get(fallback)
        if hit and os.path.isfile(hit):
            return hit
    return None


@lru_cache(maxsize=256)
def get_font(style: str = "sans_bold", size: int = 48) -> ImageFont.FreeTypeFont:
    fp = resolve_font_path(style)
    if fp:
        try:
            return ImageFont.truetype(fp, int(size))
        except Exception:
            pass
    return ImageFont.load_default()


def hex_to_rgba(hex_str: str, alpha: int = 255):
    h = hex_str.strip().lstrip("#")
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    r = int(h[0:2], 16)
    g = int(h[2:4], 16)
    b = int(h[4:6], 16)
    return (r, g, b, alpha)


def load_photo_cover(
    source: Union[Path, str, Image.Image],
    target_w: int,
    target_h: int,
    focus_y: float = 0.26,
) -> Image.Image:
    """
    Portrait-safe cover crop: defaults focus_y=0.26 so faces and heads are never clipped
    across landscape, square, or vertical scrapbook frames.
    """
    if isinstance(source, Image.Image):
        im = source.convert("RGBA")
    else:
        with Image.open(source) as opened:
            im = opened.convert("RGBA")
    src_w, src_h = im.size
    src_aspect = src_w / max(src_h, 1)
    dst_aspect = target_w / max(target_h, 1)
    if src_aspect > dst_aspect:
        new_h = target_h
        new_w = int(round(target_h * src_aspect))
    else:
        new_w = target_w
        new_h = int(round(target_w / src_aspect))
    im = im.resize((max(1, new_w), max(1, new_h)), Image.Resampling.LANCZOS)
    x0 = max(0, (new_w - target_w) // 2)
    y0 = int(round((new_h - target_h) * focus_y))
    y0 = max(0, min(y0, new_h - target_h))
    return im.crop((x0, y0, x0 + target_w, y0 + target_h))


def fit_font_size(text: str, style: str, max_w: int, max_size: int, min_size: int = 18) -> ImageFont.FreeTypeFont:
    dummy = ImageDraw.Draw(Image.new("RGBA", (16, 16)))
    sz = max_size
    while sz > min_size:
        f = get_font(style, sz)
        bbox = dummy.textbbox((0, 0), text, font=f)
        if (bbox[2] - bbox[0]) <= max_w:
            return f
        sz -= 2
    return get_font(style, min_size)


def pil_to_gl_texture(ctx, im: Image.Image, flip_y: bool = True, mipmaps: bool = True):
    im = im.convert("RGBA")
    if flip_y:
        im = im.transpose(Image.Transpose.FLIP_TOP_BOTTOM)
    tex = ctx.texture(im.size, 4, im.tobytes())
    tex.filter = (ctx.LINEAR_MIPMAP_LINEAR if mipmaps else ctx.LINEAR, ctx.LINEAR)
    tex.anisotropy = 8.0
    if mipmaps:
        tex.build_mipmaps()
    return tex
