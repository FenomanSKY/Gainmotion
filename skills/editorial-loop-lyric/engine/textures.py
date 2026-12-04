# [Modified by Gemini - 2026-12-05] Cross-OS 7-Role Font Discovery & 2x Supersampled Typography Generator (Zero Swash Clipping + Auto-Fit Span Measurement)
from __future__ import annotations

import math
import os
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List, Optional, Sequence, Tuple

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont


FONT_ROLES: Dict[str, List[str]] = {
    "sans_heavy": [
        "arialbd.ttf", "segoeuib.ttf", "HelveticaNeue-Bold.otf", "Arial Bold.ttf",
        "LiberationSans-Bold.ttf", "DejaVuSans-Bold.ttf", "NotoSans-Bold.ttf",
    ],
    "sans_heavy_italic": [
        "arialbi.ttf", "segoeuiz.ttf", "Arial Bold Italic.ttf",
        "LiberationSans-BoldItalic.ttf", "DejaVuSans-BoldOblique.ttf", "NotoSans-BoldItalic.ttf",
    ],
    "serif_editorial": [
        "BASKVILL.TTF", "Baskerville.ttc", "times.ttf", "georgia.ttf", "Georgia.ttf",
        "LiberationSerif-Regular.ttf", "DejaVuSerif.ttf", "NotoSerif-Regular.ttf",
    ],
    "condensed_bold": [
        "ARIALNB.TTF", "impact.ttf", "Impact.ttf", "bahnschrift.ttf", "DIN Condensed Bold.ttf",
        "LiberationSansNarrow-Bold.ttf", "DejaVuSans-Bold.ttf", "NotoSans-Bold.ttf",
    ],
    "calligraphy_brush": [
        "PRISTINA.TTF", "FRSCRIPT.TTF", "MISTRAL.TTF", "SnellRoundhand.ttc", "Apple Chancery.ttf",
        "segoesc.ttf", "LiberationSerif-Italic.ttf", "DejaVuSerif-Italic.ttf",
    ],
    "formal_script": [
        "VLADIMIR.TTF", "VIVALDII.TTF", "KUNSTLER.TTF", "BRUSHSCI.TTF", "Zapfino.ttf",
        "SnellRoundhand.ttc", "Gabriola.ttf", "LiberationSerif-Italic.ttf", "DejaVuSerif-Italic.ttf",
    ],
    "thin_italic": [
        "calibrili.ttf", "segoeuil.ttf", "Candarali.ttf", "HelveticaNeue.ttc",
        "LiberationSans-Italic.ttf", "DejaVuSans-Oblique.ttf", "NotoSans-Italic.ttf",
    ],
}


def _font_search_dirs() -> List[Path]:
    dirs: List[Path] = []
    win_dir = os.environ.get("WINDIR")
    if win_dir:
        dirs.append(Path(win_dir) / "Fonts")
    dirs.extend([
        Path("/System/Library/Fonts"),
        Path("/System/Library/Fonts/Supplemental"),
        Path("/Library/Fonts"),
        Path.home() / "Library" / "Fonts",
        Path("/usr/share/fonts/truetype/dejavu"),
        Path("/usr/share/fonts/truetype/liberation"),
        Path("/usr/share/fonts/truetype/noto"),
        Path("/usr/share/fonts/TTF"),
        Path("/usr/share/fonts"),
        Path("/usr/local/share/fonts"),
        Path.home() / ".local" / "share" / "fonts",
    ])
    return [d for d in dirs if d.exists()]


def hex_to_rgb01(hex_str: str) -> Tuple[float, float, float]:
    s = hex_str.strip().lstrip("#")
    if len(s) == 3:
        s = "".join(c * 2 for c in s)
    r = int(s[0:2], 16) / 255.0
    g = int(s[2:4], 16) / 255.0
    b = int(s[4:6], 16) / 255.0
    return (r, g, b)


def hex_to_rgba255(hex_str: str, alpha: int = 255) -> Tuple[int, int, int, int]:
    r, g, b = hex_to_rgb01(hex_str)
    return (int(round(r * 255)), int(round(g * 255)), int(round(b * 255)), int(alpha))


def discover_fonts() -> Dict[str, Path]:
    """Auto-discover all 7 typography roles across Windows, macOS, and Linux."""
    roots = _font_search_dirs()
    # Build lowercase filename map across root dirs (1-level deep + direct files) for reliable case-insensitive lookup
    file_index: Dict[str, Path] = {}
    for root in roots:
        try:
            for item in root.iterdir():
                if item.is_file() and item.suffix.lower() in (".ttf", ".otf", ".ttc"):
                    file_index.setdefault(item.name.lower(), item)
        except OSError:
            continue

    resolved: Dict[str, Path] = {}
    fallback_any = next(iter(file_index.values()), None)
    for role, candidates in FONT_ROLES.items():
        found: Optional[Path] = None
        for cand in candidates:
            hit = file_index.get(cand.lower())
            if hit is not None:
                found = hit
                break
        if found is None:
            found = fallback_any
        if found is None:
            raise FileNotFoundError(f"Cannot resolve system font for role '{role}' from {candidates}")
        resolved[role] = found
    return resolved


@dataclass
class TextureAsset:
    rgba: np.ndarray  # uint8 H x W x 4, premultiplied alpha
    width: float      # logical display width (1x pixels)
    height: float     # logical display height (1x pixels)
    baseline_y: float = 0.5


@dataclass
class GlyphItem:
    char: str
    asset: TextureAsset
    cx: float
    cy: float
    width: float
    height: float


def premultiply_rgba(rgba: np.ndarray) -> np.ndarray:
    out = rgba.astype(np.float32)
    a = out[:, :, 3:4] / 255.0
    out[:, :, :3] *= a
    return np.clip(np.round(out), 0, 255).astype(np.uint8)


def _tight_crop_rgba(img: Image.Image, margin: int = 16) -> Tuple[Image.Image, Tuple[int, int, int, int]]:
    arr = np.asarray(img)
    alpha = arr[:, :, 3]
    ys, xs = np.nonzero(alpha > 2)
    if len(xs) == 0:
        return img.crop((0, 0, max(4, margin * 2), max(4, margin * 2))), (0, 0, max(4, margin * 2), max(4, margin * 2))
    # ALWAYS use min/max (never [0]/[-1]) so calligraphic swashes never clip!
    x0 = max(0, int(xs.min()) - margin)
    y0 = max(0, int(ys.min()) - margin)
    x1 = min(arr.shape[1], int(xs.max()) + 1 + margin)
    y1 = min(arr.shape[0], int(ys.max()) + 1 + margin)
    return img.crop((x0, y0, x1, y1)), (x0, y0, x1, y1)


def render_text_rgba(
    text: str,
    font_path: Path,
    font_px: float,
    color_hex: str = "#FFFFFF",
    supersample: int = 2,
    tracking_px: float = 0.0,
    stroke_px: float = 0.0,
    shadow_alpha: float = 0.0,
    shadow_blur: float = 10.0,
    shadow_offset: Tuple[float, float] = (3.0, 5.0),
    blur_px: float = 0.0,
    glow_hex: Optional[str] = None,
    glow_radius: float = 0.0,
    glow_alpha: float = 0.0,
    stretch_x: float = 1.0,
    italic_shear: float = 0.0,
) -> TextureAsset:
    """Render high-res 2x supersampled text with generous padding & zero swash clipping."""
    ss = max(1, int(supersample))
    px = max(8, int(round(font_px * ss)))
    font = ImageFont.truetype(str(font_path), px)
    tr = tracking_px * ss
    pad = max(int(px * 1.15), 110)

    total_w = 0.0
    for i, ch in enumerate(text):
        total_w += font.getlength(ch)
        if i + 1 < len(text):
            total_w += tr
    cw = max(128, int(math.ceil(total_w)) + pad * 2)
    ch_h = max(128, int(math.ceil(px * 2.6)) + pad * 2)

    mask_img = Image.new("RGBA", (cw, ch_h), (0, 0, 0, 0))
    dr = ImageDraw.Draw(mask_img)
    col = hex_to_rgba255(color_hex, 255)
    ox = float(pad)
    oy = float(pad + int(px * 0.45))

    if abs(tr) < 1e-4:
        dr.text(
            (ox, oy),
            text,
            font=font,
            fill=col,
            stroke_width=int(round(stroke_px * ss)) if stroke_px > 0 else 0,
            stroke_fill=col if stroke_px > 0 else None,
        )
    else:
        xcur = ox
        for ch in text:
            dr.text(
                (xcur, oy),
                ch,
                font=font,
                fill=col,
                stroke_width=int(round(stroke_px * ss)) if stroke_px > 0 else 0,
                stroke_fill=col if stroke_px > 0 else None,
            )
            xcur += font.getlength(ch) + tr

    if abs(italic_shear) > 1e-4:
        mask_img = mask_img.transform(
            mask_img.size,
            Image.Transform.AFFINE,
            (1.0, italic_shear, -italic_shear * oy, 0.0, 1.0, 0.0),
            resample=Image.Resampling.BICUBIC,
        )

    if abs(stretch_x - 1.0) > 1e-3:
        new_w = max(8, int(round(mask_img.width * stretch_x)))
        mask_img = mask_img.resize((new_w, mask_img.height), Image.Resampling.LANCZOS)

    comp = Image.new("RGBA", mask_img.size, (0, 0, 0, 0))

    if shadow_alpha > 0.01:
        a_ch = mask_img.split()[3]
        sh_a = a_ch.point(lambda v: int(min(255, round(v * shadow_alpha))))
        sh_layer = Image.new("RGBA", mask_img.size, (0, 0, 0, 0))
        sh_solid = Image.new("RGBA", mask_img.size, (0, 0, 0, 255))
        sh_solid.putalpha(sh_a)
        sh_solid = sh_solid.filter(ImageFilter.GaussianBlur(radius=shadow_blur * ss))
        dx, dy = int(round(shadow_offset[0] * ss)), int(round(shadow_offset[1] * ss))
        sh_layer.alpha_composite(sh_solid, (dx, dy))
        comp.alpha_composite(sh_layer)

    if glow_hex and glow_radius > 0.1 and glow_alpha > 0.01:
        gr, gg, gb, _ = hex_to_rgba255(glow_hex, 255)
        a_ch = mask_img.split()[3]
        gl_a = a_ch.point(lambda v: int(min(255, round(v * glow_alpha))))
        gl_layer = Image.new("RGBA", mask_img.size, (gr, gg, gb, 255))
        gl_layer.putalpha(gl_a)
        gl_layer = gl_layer.filter(ImageFilter.GaussianBlur(radius=glow_radius * ss))
        comp.alpha_composite(gl_layer)

    comp.alpha_composite(mask_img)

    if blur_px > 0.05:
        comp = comp.filter(ImageFilter.GaussianBlur(radius=blur_px * ss))

    cropped, (x0, y0, x1, y1) = _tight_crop_rgba(comp, margin=max(14, int(12 * ss)))
    arr = premultiply_rgba(np.asarray(cropped))
    logical_w = cropped.width / float(ss)
    logical_h = cropped.height / float(ss)
    ascent = float(px) * 0.85
    baseline_norm = ((oy + ascent) - y0) / max(1.0, float(y1 - y0))
    return TextureAsset(rgba=arr, width=logical_w, height=logical_h, baseline_y=baseline_norm)


def render_glyphs_layout(
    text: str,
    font_path: Path,
    font_px: float,
    color_hex: str = "#FFFFFF",
    supersample: int = 2,
    tracking_px: float = 0.0,
    glow_hex: Optional[str] = None,
    glow_radius: float = 0.0,
    glow_alpha: float = 0.0,
    shadow_alpha: float = 0.0,
    shadow_blur: float = 8.0,
    baseline_offsets_px: Optional[Sequence[float]] = None,
    stretch_x: float = 1.0,
) -> List[GlyphItem]:
    """Render each non-space character cleanly with accurate horizontal advance for per-letter reveal."""
    ss = max(1, int(supersample))
    px = max(8, int(round(font_px * ss)))
    font = ImageFont.truetype(str(font_path), px)
    tr = tracking_px

    advances: List[Tuple[str, float, float]] = []
    cur_x = 0.0
    for i, ch in enumerate(text):
        adv = (font.getlength(ch) / float(ss)) * stretch_x
        advances.append((ch, cur_x, adv))
        cur_x += adv + (tr if i + 1 < len(text) else 0.0)
    total_w = cur_x

    pad = max(int(px * 0.9), 80)
    ref_oy = float(pad + int(px * 0.40))
    ascent, _descent = font.getmetrics()
    ref_baseline = ref_oy + float(ascent)

    items: List[GlyphItem] = []
    non_space_idx = 0
    for ch, x0_1x, adv_1x in advances:
        if ch.isspace():
            continue
        cw = max(96, int(math.ceil(font.getlength(ch) * 1.4)) + pad * 2)
        ch_h = max(128, int(math.ceil(px * 2.5)) + pad * 2)
        base_img = Image.new("RGBA", (cw, ch_h), (0, 0, 0, 0))
        dr = ImageDraw.Draw(base_img)
        col = hex_to_rgba255(color_hex, 255)
        dr.text((pad, ref_oy), ch, font=font, fill=col)

        if abs(stretch_x - 1.0) > 1e-3:
            nw = max(8, int(round(base_img.width * stretch_x)))
            base_img = base_img.resize((nw, base_img.height), Image.Resampling.LANCZOS)

        comp = Image.new("RGBA", base_img.size, (0, 0, 0, 0))
        if shadow_alpha > 0.01:
            a_ch = base_img.split()[3]
            sh_a = a_ch.point(lambda v: int(min(255, round(v * shadow_alpha))))
            sh_solid = Image.new("RGBA", base_img.size, (0, 0, 0, 255))
            sh_solid.putalpha(sh_a)
            sh_solid = sh_solid.filter(ImageFilter.GaussianBlur(radius=shadow_blur * ss))
            comp.alpha_composite(sh_solid, (int(3 * ss), int(5 * ss)))

        if glow_hex and glow_radius > 0.1 and glow_alpha > 0.01:
            gr, gg, gb, _ = hex_to_rgba255(glow_hex, 255)
            a_ch = base_img.split()[3]
            gl_a = a_ch.point(lambda v: int(min(255, round(v * glow_alpha))))
            gl_layer = Image.new("RGBA", base_img.size, (gr, gg, gb, 255))
            gl_layer.putalpha(gl_a)
            gl_layer = gl_layer.filter(ImageFilter.GaussianBlur(radius=glow_radius * ss))
            comp.alpha_composite(gl_layer)

        comp.alpha_composite(base_img)
        cropped, (bx0, by0, bx1, by1) = _tight_crop_rgba(comp, margin=max(10, int(8 * ss)))
        arr = premultiply_rgba(np.asarray(cropped))
        lw = cropped.width / float(ss)
        lh = cropped.height / float(ss)

        glyph_cx_local = ((bx0 + bx1) * 0.5 - pad * stretch_x) / float(ss)
        cx = (x0_1x + glyph_cx_local) - total_w * 0.5
        cy = (((by0 + by1) * 0.5) - ref_baseline) / float(ss)
        if baseline_offsets_px and len(baseline_offsets_px) > 0:
            cy += float(baseline_offsets_px[non_space_idx % len(baseline_offsets_px)])
        non_space_idx += 1

        items.append(
            GlyphItem(
                char=ch,
                asset=TextureAsset(rgba=arr, width=lw, height=lh),
                cx=cx,
                cy=cy,
                width=lw,
                height=lh,
            )
        )
    return items


def measure_glyph_span(items: Sequence[GlyphItem]) -> Tuple[float, float]:
    """Compute exact logical bounding (width, height) of a GlyphItem list for guaranteed zero-clip auto-fitting."""
    if not items:
        return (1.0, 1.0)
    min_x = min(g.cx - g.width * 0.5 for g in items)
    max_x = max(g.cx + g.width * 0.5 for g in items)
    min_y = min(g.cy - g.height * 0.5 for g in items)
    max_y = max(g.cy + g.height * 0.5 for g in items)
    return (max(1.0, max_x - min_x), max(1.0, max_y - min_y))
