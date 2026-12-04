# [Modified by Gemini - 2026-12-05] Cross-OS typography loader, tight-tracked studio word sprite baker, and baseline layout engine
from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable

from PIL import Image, ImageDraw, ImageFont


_WINDOWS_FONTS = Path(os.environ.get("WINDIR", r"C:\Windows")) / "Fonts"

_SANS_VAR_CANDIDATES = [
    _WINDOWS_FONTS / "SegUIVar.ttf",
    Path("/System/Library/Fonts/SFNS.ttf"),
    Path("/Library/Fonts/Inter-VariableFont_opsz,wght.ttf"),
]

_SANS_BOLD_CANDIDATES = [
    Path("/Library/Fonts/Inter-Bold.ttf"),
    Path("/System/Library/Fonts/SFNSDisplay-Bold.otf"),
    _WINDOWS_FONTS / "arialbd.ttf",
    _WINDOWS_FONTS / "segoeuib.ttf",
    Path("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"),
    Path("/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"),
]

_SANS_SEMIBOLD_CANDIDATES = [
    Path("/Library/Fonts/Inter-SemiBold.ttf"),
    Path("/System/Library/Fonts/SFNSDisplay-Semibold.otf"),
    _WINDOWS_FONTS / "seguisb.ttf",
    _WINDOWS_FONTS / "arialbd.ttf",
    Path("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"),
]

_SANS_REG_CANDIDATES = [
    Path("/Library/Fonts/Inter-Regular.ttf"),
    Path("/System/Library/Fonts/SFNSDisplay-Regular.otf"),
    _WINDOWS_FONTS / "arial.ttf",
    _WINDOWS_FONTS / "segoeui.ttf",
    Path("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"),
    Path("/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"),
]

_SERIF_BOLD_CANDIDATES = [
    _WINDOWS_FONTS / "georgiab.ttf",
    _WINDOWS_FONTS / "timesbd.ttf",
    Path("/System/Library/Fonts/Supplemental/Georgia Bold.ttf"),
    Path("/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"),
]


def _first_existing(paths: Iterable[Path]) -> Path | None:
    for p in paths:
        if p.exists():
            return p
    return None


def load_font(size: int, weight: str = "semibold", family: str = "sans") -> ImageFont.FreeTypeFont:
    """Load clean neo-grotesque studio font with variable-axis support when available."""
    size = max(8, int(round(size)))
    if family == "serif":
        p = _first_existing(_SERIF_BOLD_CANDIDATES)
        if p is not None:
            return ImageFont.truetype(str(p), size)

    # Prefer Arial Bold/Regular for ultra-clean neo-grotesque Helvetica/Inter geometry,
    # or Segoe UI Variable Display (opsz=36) for refined medium/semibold weights.
    if family == "grotesk":
        if weight in ("bold", "heavy", "black", "semibold"):
            p = _first_existing([_WINDOWS_FONTS / "arialbd.ttf"] + _SANS_BOLD_CANDIDATES)
        else:
            p = _first_existing([_WINDOWS_FONTS / "arial.ttf"] + _SANS_REG_CANDIDATES)
        if p is not None:
            return ImageFont.truetype(str(p), size)

    var_p = _first_existing(_SANS_VAR_CANDIDATES)
    if var_p is not None and var_p.name.lower() == "seguivar.ttf":
        try:
            f = ImageFont.truetype(str(var_p), size)
            wght_map = {
                "light": 350,
                "regular": 430,
                "medium": 520,
                "semibold": 600,
                "bold": 680,
                "heavy": 700,
            }
            w = wght_map.get(weight, 600)
            f.set_variation_by_axes([w, 36])  # Optical size 36 = Display geometry
            return f
        except Exception:
            pass

    if weight in ("bold", "heavy", "black"):
        p = _first_existing(_SANS_BOLD_CANDIDATES)
    elif weight in ("semibold", "medium"):
        p = _first_existing(_SANS_SEMIBOLD_CANDIDATES)
    else:
        p = _first_existing(_SANS_REG_CANDIDATES)

    if p is not None:
        return ImageFont.truetype(str(p), size)
    return ImageFont.load_default()


def measure_tracked_text(
    text: str,
    font: ImageFont.FreeTypeFont,
    tracking_em: float = -0.03,
) -> tuple[float, int, int]:
    """Return (advance_width_px, ascent, descent) for tightly tracked studio text."""
    ascent, descent = font.getmetrics()
    if not text:
        return 0.0, ascent, descent
    step_extra = tracking_em * font.size
    total = 0.0
    for idx, ch in enumerate(text):
        adv = float(font.getlength(ch))
        total += adv
        if idx < len(text) - 1:
            total += step_extra
    return total, ascent, descent


def draw_tracked_text(
    draw: ImageDraw.ImageDraw,
    x: float,
    y_top: float,
    text: str,
    font: ImageFont.FreeTypeFont,
    fill: tuple[int, int, int, int],
    tracking_em: float = -0.03,
) -> float:
    """Draw tightly tracked text cleanly onto a Pillow canvas. Returns total width drawn."""
    step_extra = tracking_em * font.size
    cursor = float(x)
    for idx, ch in enumerate(text):
        draw.text((cursor, y_top), ch, font=font, fill=fill)
        cursor += float(font.getlength(ch))
        if idx < len(text) - 1:
            cursor += step_extra
    return cursor - float(x)


@dataclass
class WordSprite:
    text: str
    image: Image.Image  # RGBA crisp sprite with blur safety padding
    cx_offset: float    # center X offset relative to the full phrase center (screen px)
    cy_offset: float    # center Y offset relative to phrase baseline center (screen px)
    width_px: float     # final draw width in screen pixels
    height_px: float    # final draw height in screen pixels
    raw_width_px: float # tight glyph advance width


def bake_phrase_word_sprites(
    words: list[tuple[str, tuple[int, int, int, int]]],
    font_size_px: int,
    weight: str = "semibold",
    family: str = "grotesk",
    tracking_em: float = -0.032,
    space_scale: float = 0.92,
    supersample: int = 2,
    pad_px: int = 44,
) -> tuple[list[WordSprite], float, float]:
    """Bake aligned per-word RGBA sprites so each word animates independently on one exact baseline.

    Returns (sprites, total_phrase_width_px, line_height_px).
    """
    ss = max(1, int(supersample))
    font = load_font(font_size_px * ss, weight=weight, family=family)
    ascent, descent = font.getmetrics()
    line_h_ss = ascent + descent
    space_w_ss = float(font.getlength(" ")) * space_scale

    word_widths_ss: list[float] = []
    for text, _ in words:
        w_ss, _, _ = measure_tracked_text(text, font, tracking_em=tracking_em)
        word_widths_ss.append(w_ss)

    total_w_ss = sum(word_widths_ss) + space_w_ss * max(0, len(words) - 1)
    pad_ss = pad_px * ss
    # Consistent canvas height for every word -> guaranteed exact baseline alignment!
    canvas_h_ss = line_h_ss + 2 * pad_ss
    sprites: list[WordSprite] = []

    cursor_ss = -0.5 * total_w_ss
    for (text, color), w_ss in zip(words, word_widths_ss):
        canvas_w_ss = max(int(round(w_ss)) + 2 * pad_ss, 2 * pad_ss + 4)
        img_ss = Image.new("RGBA", (canvas_w_ss, canvas_h_ss), (0, 0, 0, 0))
        draw = ImageDraw.Draw(img_ss)
        draw_tracked_text(
            draw,
            pad_ss,
            pad_ss,
            text,
            font=font,
            fill=color,
            tracking_em=tracking_em,
        )
        out_w = max(2, int(round(canvas_w_ss / ss)))
        out_h = max(2, int(round(canvas_h_ss / ss)))
        img = img_ss.resize((out_w, out_h), Image.Resampling.LANCZOS) if ss > 1 else img_ss

        word_center_ss = cursor_ss + 0.5 * w_ss
        # Visual center bias: slightly shift up by 0.08 * descent so cap-height centers optically
        sprites.append(
            WordSprite(
                text=text,
                image=img,
                cx_offset=word_center_ss / ss,
                cy_offset=0.0,
                width_px=float(out_w),
                height_px=float(out_h),
                raw_width_px=w_ss / ss,
            )
        )
        cursor_ss += w_ss + space_w_ss

    return sprites, total_w_ss / ss, line_h_ss / ss


def bake_single_text_sprite(
    text: str,
    color: tuple[int, int, int, int],
    font_size_px: int,
    weight: str = "bold",
    family: str = "grotesk",
    tracking_em: float = -0.032,
    supersample: int = 2,
    pad_px: int = 48,
) -> WordSprite:
    sprites, _, _ = bake_phrase_word_sprites(
        [(text, color)],
        font_size_px=font_size_px,
        weight=weight,
        family=family,
        tracking_em=tracking_em,
        supersample=supersample,
        pad_px=pad_px,
    )
    return sprites[0]
