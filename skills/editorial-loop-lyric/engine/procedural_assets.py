# [Modified by Gemini - 2026-12-05] 100% Code-Only Procedural Vector 3D Prop Library (Zero AI Image Generation): 7 Distinct 3D Vortex Props x 3 DoF Levels
from __future__ import annotations

import math
from pathlib import Path
from typing import Dict, List, Tuple

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

from textures import TextureAsset, hex_to_rgba255, premultiply_rgba


def _draw_heart_poly(cx: float, cy: float, scale: float, n: int = 44) -> List[Tuple[float, float]]:
    pts: List[Tuple[float, float]] = []
    for i in range(n):
        a = (2.0 * math.pi * i) / n
        hx = 16.0 * (math.sin(a) ** 3)
        hy = -(13.0 * math.cos(a) - 5.0 * math.cos(2 * a) - 2.0 * math.cos(3 * a) - math.cos(4 * a))
        pts.append((cx + hx * scale, cy + hy * scale))
    return pts


def _draw_star_poly(cx: float, cy: float, r_out: float, r_in: float, points: int = 4) -> List[Tuple[float, float]]:
    pts: List[Tuple[float, float]] = []
    for i in range(points * 2):
        ang = -math.pi * 0.5 + (math.pi * i) / points
        r = r_out if i % 2 == 0 else r_in
        pts.append((cx + r * math.cos(ang), cy + r * math.sin(ang)))
    return pts


def _finish_prop(img: Image.Image, blur_radius: float) -> TextureAsset:
    glow = img.filter(ImageFilter.GaussianBlur(radius=8.5))
    garr = np.asarray(glow).astype(np.float32)
    garr[:, :, 3] *= 0.42
    comp = Image.fromarray(np.clip(garr, 0, 255).astype(np.uint8), "RGBA")
    comp.alpha_composite(img)
    if blur_radius > 0.1:
        comp = comp.filter(ImageFilter.GaussianBlur(radius=blur_radius * 2.0))
    arr = premultiply_rgba(np.asarray(comp))
    return TextureAsset(rgba=arr, width=comp.width * 0.5, height=comp.height * 0.5)


def _render_ticket_stub(theme: dict, fonts: Dict[str, Path], blur_radius: float) -> TextureAsset:
    """Notched neon-wireframe TICKET stub for haunted/carousel/concert lyrics."""
    W, H, pad = 540, 920, 84
    img = Image.new("RGBA", (W + pad * 2, H + pad * 2), (0, 0, 0, 0))
    dr = ImageDraw.Draw(img)
    out_c = hex_to_rgba255(theme.get("vortex_outline", "#E8E8E8"), 255)
    acc_c = hex_to_rgba255(theme.get("vortex_accent", "#E188A1"), 255)
    dk_c = hex_to_rgba255(theme.get("vortex_stripe_dark", "#8F2238"), 235)
    label = str(theme.get("vortex_label", "TICKET")).strip()
    sublabel = str(theme.get("vortex_sublabel", "")).strip()
    x0, y0, x1, y1 = pad, pad, pad + W, pad + H

    pts: List[Tuple[float, float]] = []
    rc, nr = 24.0, 28.0
    ny1, ny2 = y0 + H * 0.24, y0 + H * 0.78
    pts.extend([(x0 + rc, y0), (x1 - rc, y0), (x1, y0 + rc), (x1, ny1 - nr)])
    for k in range(11):
        a = -math.pi * 0.5 + math.pi * (k / 10.0)
        pts.append((x1 - math.cos(a) * nr * 0.75, ny1 + math.sin(a) * nr))
    pts.append((x1, ny2 - nr))
    for k in range(11):
        a = -math.pi * 0.5 + math.pi * (k / 10.0)
        pts.append((x1 - math.cos(a) * nr * 0.75, ny2 + math.sin(a) * nr))
    pts.extend([(x1, y1 - rc), (x1 - rc, y1), (x0 + rc, y1), (x0, y1 - rc), (x0, ny2 + nr)])
    for k in range(11):
        a = math.pi * 0.5 - math.pi * (k / 10.0)
        pts.append((x0 + math.cos(a) * nr * 0.75, ny2 + math.sin(a) * nr))
    pts.append((x0, ny1 + nr))
    for k in range(11):
        a = math.pi * 0.5 - math.pi * (k / 10.0)
        pts.append((x0 + math.cos(a) * nr * 0.75, ny1 + math.sin(a) * nr))
    pts.append((x0, y0 + rc))

    dr.polygon(pts, fill=(6, 5, 10, 195))
    hy0, hy1 = y0 + int(H * 0.085), y0 + int(H * 0.215)
    dr.rectangle([x0 + 10, hy0, x1 - 10, hy1], fill=(dk_c[0], dk_c[1], dk_c[2], 145))
    dr.line([(x0 + 8, hy0), (x1 - 8, hy0)], fill=acc_c, width=7)
    dr.line([(x0 + 8, hy1), (x1 - 8, hy1)], fill=acc_c, width=7)
    dr.line([(x0 + 18, y0 + int(H * 0.042)), (x1 - 18, y0 + int(H * 0.042))], fill=out_c, width=5)

    wx0, wy0, wx1, wy1 = x0 + 30, y0 + int(H * 0.30), x1 - 30, y0 + int(H * 0.71)
    dr.rounded_rectangle([wx0, wy0, wx1, wy1], radius=14, outline=out_c, width=6)

    fy_base = y0 + int(H * 0.815)
    for k in range(3):
        yy = fy_base + k * 34
        dr.rectangle([x0 + 10, yy - 8, x1 - 10, yy + 8], fill=(dk_c[0], dk_c[1], dk_c[2], 160))
        dr.line([(x0 + 8, yy), (x1 - 8, yy)], fill=acc_c, width=8)
    dr.line([(x0 + 14, y1 - 24), (x1 - 14, y1 - 24)], fill=out_c, width=5)
    for i in range(len(pts)):
        dr.line([pts[i], pts[(i + 1) % len(pts)]], fill=out_c, width=9)

    if label:
        sz = 102 if len(label) <= 6 else int(102 * 6 / len(label))
        f = ImageFont.truetype(str(fonts["condensed_bold"]), sz)
        bb = dr.textbbox((0, 0), label, font=f)
        tx = x0 + (W - (bb[2] - bb[0])) * 0.5 - bb[0]
        ty = hy0 + ((hy1 - hy0) - (bb[3] - bb[1])) * 0.5 - bb[1]
        dr.text((tx, ty), label, font=f, fill=out_c, stroke_width=4, stroke_fill=acc_c)
        dr.text((tx, ty), label, font=f, fill=out_c)
    if sublabel:
        f2 = ImageFont.truetype(str(fonts["serif_editorial"]), 86)
        bb = dr.textbbox((0, 0), sublabel, font=f2)
        tx = x0 + (W - (bb[2] - bb[0])) * 0.5 - bb[0]
        ty = wy0 + ((wy1 - wy0) - (bb[3] - bb[1])) * 0.5 - bb[1]
        dr.text((tx, ty), sublabel, font=f2, fill=out_c)
    return _finish_prop(img, blur_radius)


def _render_love_letter(theme: dict, fonts: Dict[str, Path], blur_radius: float) -> TextureAsset:
    """Code-drawn wax-sealed editorial Love Letter envelope for romantic/youth songs."""
    W, H, pad = 820, 560, 84
    img = Image.new("RGBA", (W + pad * 2, H + pad * 2), (0, 0, 0, 0))
    dr = ImageDraw.Draw(img)
    out_c = hex_to_rgba255(theme.get("vortex_outline", "#FFF3DC"), 255)
    acc_c = hex_to_rgba255(theme.get("vortex_accent", "#EC5B78"), 255)
    dk_c = hex_to_rgba255(theme.get("vortex_stripe_dark", "#8F2B46"), 220)
    gold_c = hex_to_rgba255(theme.get("arc_color", "#E8B858"), 255)
    label = str(theme.get("vortex_label", "18")).strip()
    sublabel = str(theme.get("vortex_sublabel", "LOVE")).strip()
    x0, y0, x1, y1 = pad, pad, pad + W, pad + H

    dr.rounded_rectangle([x0, y0, x1, y1], radius=22, fill=(14, 9, 20, 210), outline=out_c, width=8)
    dr.rounded_rectangle([x0 + 18, y0 + 18, x1 - 18, y1 - 18], radius=14, outline=(gold_c[0], gold_c[1], gold_c[2], 150), width=4)

    flap_tip = (x0 + W * 0.50, y0 + H * 0.54)
    dr.polygon([(x0 + 10, y0 + 10), (x1 - 10, y0 + 10), flap_tip], fill=(dk_c[0], dk_c[1], dk_c[2], 65))
    dr.line([(x0 + 12, y0 + 12), flap_tip, (x1 - 12, y0 + 12)], fill=out_c, width=7)
    dr.line([(x0 + 16, y1 - 16), (x0 + W * 0.36, y0 + H * 0.48)], fill=(out_c[0], out_c[1], out_c[2], 125), width=4)
    dr.line([(x1 - 16, y1 - 16), (x0 + W * 0.64, y0 + H * 0.48)], fill=(out_c[0], out_c[1], out_c[2], 125), width=4)

    sx0, sy0, sx1, sy1 = x1 - 138, y0 + 38, x1 - 40, y0 + 148
    dr.rectangle([sx0, sy0, sx1, sy1], fill=(dk_c[0], dk_c[1], dk_c[2], 140), outline=gold_c, width=4)
    dr.polygon(_draw_heart_poly((sx0 + sx1) * 0.5, (sy0 + sy1) * 0.52, 1.55), fill=acc_c)
    for k in range(3):
        py = sy0 + 26 + k * 24
        pts_w = [(sx0 - 95 + j * 14, py + math.sin(j * 1.1) * 6.0) for j in range(7)]
        dr.line(pts_w, fill=(gold_c[0], gold_c[1], gold_c[2], 145), width=3)

    seal_cx, seal_cy, seal_r = flap_tip[0], flap_tip[1], 74.0
    dr.ellipse([seal_cx - seal_r, seal_cy - seal_r, seal_cx + seal_r, seal_cy + seal_r], fill=(dk_c[0], dk_c[1], dk_c[2], 235), outline=acc_c, width=6)
    dr.ellipse([seal_cx - seal_r + 12, seal_cy - seal_r + 12, seal_cx + seal_r - 12, seal_cy + seal_r - 12], outline=gold_c, width=3)
    dr.polygon(_draw_heart_poly(seal_cx, seal_cy + 4, 2.35), fill=acc_c, outline=out_c)

    if label:
        f_lbl = ImageFont.truetype(str(fonts["serif_editorial"]), 78)
        dr.text((x0 + 48, y0 + 42), label, font=f_lbl, fill=gold_c)
    if sublabel:
        f_sub = ImageFont.truetype(str(fonts["formal_script"]), 92)
        bb = dr.textbbox((0, 0), sublabel, font=f_sub)
        tx = x0 + (W - (bb[2] - bb[0])) * 0.5 - bb[0]
        ty = y1 - 128 - bb[1] * 0.3
        dr.text((tx, ty), sublabel, font=f_sub, fill=out_c)
        dr.line([(x0 + 82, y1 - 68), (x0 + W * 0.34, y1 - 68)], fill=gold_c, width=4)
        dr.line([(x0 + W * 0.66, y1 - 68), (x1 - 82, y1 - 68)], fill=gold_c, width=4)

    return _finish_prop(img, blur_radius)


def _render_polaroid_memory(theme: dict, fonts: Dict[str, Path], blur_radius: float) -> TextureAsset:
    """Code-drawn Polaroid Memory Frame with vector sunset-horizon & heart motif inside window."""
    W, H, pad = 620, 760, 84
    img = Image.new("RGBA", (W + pad * 2, H + pad * 2), (0, 0, 0, 0))
    dr = ImageDraw.Draw(img)
    out_c = hex_to_rgba255(theme.get("vortex_outline", "#FFF3DC"), 255)
    acc_c = hex_to_rgba255(theme.get("vortex_accent", "#EC5B78"), 255)
    dk_c = hex_to_rgba255(theme.get("vortex_stripe_dark", "#8F2B46"), 215)
    gold_c = hex_to_rgba255(theme.get("arc_color", "#E8B858"), 255)
    label = str(theme.get("vortex_label", "18")).strip()
    sublabel = str(theme.get("vortex_sublabel", "LOVE")).strip()
    x0, y0, x1, y1 = pad, pad, pad + W, pad + H

    dr.rounded_rectangle([x0, y0, x1, y1], radius=16, fill=(13, 9, 18, 212), outline=out_c, width=9)
    wx0, wy0, wx1, wy1 = x0 + 42, y0 + 44, x1 - 42, y0 + 530
    dr.rectangle([wx0, wy0, wx1, wy1], fill=(22, 14, 30, 210), outline=gold_c, width=5)

    wcx = (wx0 + wx1) * 0.5
    hor_y = wy0 + (wy1 - wy0) * 0.68
    dr.line([(wx0 + 18, hor_y), (wx1 - 18, hor_y)], fill=gold_c, width=4)
    sr = 98
    dr.pieslice([wcx - sr, hor_y - sr, wcx + sr, hor_y + sr], 180, 360, fill=(dk_c[0], dk_c[1], dk_c[2], 180), outline=gold_c, width=5)
    for k in range(7):
        ang = math.radians(200 + k * 23.3)
        dr.line([
            (wcx + math.cos(ang) * (sr + 14), hor_y + math.sin(ang) * (sr + 14)),
            (wcx + math.cos(ang) * (sr + 56), hor_y + math.sin(ang) * (sr + 56)),
        ], fill=gold_c, width=4)
    for k in range(4):
        ry = hor_y + 24 + k * 24
        rw = 140 - k * 26
        dr.line([(wcx - rw, ry), (wcx + rw, ry)], fill=(acc_c[0], acc_c[1], acc_c[2], 190 - k * 30), width=4)
    dr.polygon(_draw_heart_poly(wcx, hor_y - 36, 1.9), fill=acc_c, outline=out_c)
    dr.polygon(_draw_star_poly(wx0 + 86, wy0 + 88, 22, 6, 4), fill=out_c)
    dr.polygon(_draw_star_poly(wx1 - 82, wy0 + 114, 16, 4, 4), fill=gold_c)

    cap = f"{label} - {sublabel}".strip(" -") if (label or sublabel) else "MEMORY"
    f_cap = ImageFont.truetype(str(fonts["formal_script"]), 86)
    bb = dr.textbbox((0, 0), cap, font=f_cap)
    tx = x0 + (W - (bb[2] - bb[0])) * 0.5 - bb[0]
    ty = wy1 + ((y1 - wy1) - (bb[3] - bb[1])) * 0.5 - bb[1]
    dr.text((tx, ty), cap, font=f_cap, fill=out_c)

    return _finish_prop(img, blur_radius)


def _render_celestial_card(theme: dict, fonts: Dict[str, Path], blur_radius: float) -> TextureAsset:
    """Code-drawn Celestial Constellation Tarot Card for starry/midnight/dream lyrics."""
    W, H, pad = 540, 880, 84
    img = Image.new("RGBA", (W + pad * 2, H + pad * 2), (0, 0, 0, 0))
    dr = ImageDraw.Draw(img)
    out_c = hex_to_rgba255(theme.get("vortex_outline", "#E4F0FF"), 255)
    acc_c = hex_to_rgba255(theme.get("vortex_accent", "#7CB8FF"), 255)
    label = str(theme.get("vortex_label", "ORBIT")).strip()
    x0, y0, x1, y1 = pad, pad, pad + W, pad + H
    cx, cy = x0 + W * 0.5, y0 + H * 0.48

    dr.rounded_rectangle([x0, y0, x1, y1], radius=24, fill=(7, 10, 24, 210), outline=out_c, width=8)
    dr.rounded_rectangle([x0 + 24, y0 + 24, x1 - 24, y1 - 24], radius=16, outline=acc_c, width=4)
    for r in (190, 145, 92):
        dr.ellipse([cx - r, cy - r, cx + r, cy + r], outline=(acc_c[0], acc_c[1], acc_c[2], 185), width=4)
    dr.ellipse([cx - 210, cy - 66, cx + 210, cy + 66], outline=out_c, width=4)
    dr.polygon(_draw_star_poly(cx, cy, 88, 22, 4), fill=out_c, outline=acc_c)
    dr.ellipse([cx - 28, y0 + 68, cx + 28, y0 + 124], fill=acc_c, outline=out_c, width=4)
    dr.ellipse([cx - 12, y0 + 68, cx + 34, y0 + 120], fill=(7, 10, 24, 255))
    f = ImageFont.truetype(str(fonts["serif_editorial"]), 70)
    bb = dr.textbbox((0, 0), label, font=f)
    dr.text((x0 + (W - (bb[2] - bb[0])) * 0.5 - bb[0], y1 - 125 - bb[1] * 0.3), label, font=f, fill=out_c)
    return _finish_prop(img, blur_radius)


def _render_cassette_tape(theme: dict, fonts: Dict[str, Path], blur_radius: float) -> TextureAsset:
    """Code-drawn Retro Analog Cassette Tape wireframe for nostalgic/tape/radio lyrics."""
    W, H, pad = 840, 540, 84
    img = Image.new("RGBA", (W + pad * 2, H + pad * 2), (0, 0, 0, 0))
    dr = ImageDraw.Draw(img)
    out_c = hex_to_rgba255(theme.get("vortex_outline", "#FFF0D8"), 255)
    acc_c = hex_to_rgba255(theme.get("vortex_accent", "#E88B4D"), 255)
    dk_c = hex_to_rgba255(theme.get("vortex_stripe_dark", "#7A3A18"), 210)
    label = str(theme.get("vortex_label", "SIDE A")).strip()
    x0, y0, x1, y1 = pad, pad, pad + W, pad + H

    dr.rounded_rectangle([x0, y0, x1, y1], radius=28, fill=(16, 10, 7, 212), outline=out_c, width=8)
    dr.rounded_rectangle([x0 + 44, y0 + 42, x1 - 44, y1 - 128], radius=14, fill=(dk_c[0], dk_c[1], dk_c[2], 95), outline=acc_c, width=5)
    for rcx in (x0 + W * 0.31, x0 + W * 0.69):
        rcy = y0 + H * 0.44
        dr.ellipse([rcx - 68, rcy - 68, rcx + 68, rcy + 68], outline=out_c, width=6)
        dr.ellipse([rcx - 32, rcy - 32, rcx + 32, rcy + 32], outline=acc_c, width=5)
        for k in range(6):
            a = k * (math.pi / 3.0)
            dr.line([(rcx + math.cos(a) * 32, rcy + math.sin(a) * 32), (rcx + math.cos(a) * 62, rcy + math.sin(a) * 62)], fill=out_c, width=4)
    dr.rounded_rectangle([x0 + W * 0.41, y0 + H * 0.37, x0 + W * 0.59, y0 + H * 0.51], radius=8, outline=out_c, width=4)
    dr.polygon([(x0 + 150, y1 - 6), (x0 + 190, y1 - 102), (x1 - 190, y1 - 102), (x1 - 150, y1 - 6)], outline=out_c, width=6)
    f = ImageFont.truetype(str(fonts["condensed_bold"]), 64)
    bb = dr.textbbox((0, 0), label, font=f)
    dr.text((x0 + (W - (bb[2] - bb[0])) * 0.5 - bb[0], y0 + 58), label, font=f, fill=out_c)
    return _finish_prop(img, blur_radius)


def _render_hourglass_prism(theme: dict, fonts: Dict[str, Path], blur_radius: float) -> TextureAsset:
    """Code-drawn Glass Hourglass / Crystal Prism wireframe for heartbreak/time/rain lyrics."""
    W, H, pad = 540, 880, 84
    img = Image.new("RGBA", (W + pad * 2, H + pad * 2), (0, 0, 0, 0))
    dr = ImageDraw.Draw(img)
    out_c = hex_to_rgba255(theme.get("vortex_outline", "#E4ECF5"), 255)
    acc_c = hex_to_rgba255(theme.get("vortex_accent", "#E05A76"), 255)
    dk_c = hex_to_rgba255(theme.get("vortex_stripe_dark", "#6E182D"), 190)
    label = str(theme.get("vortex_label", "TIME")).strip()
    x0, y0, x1, y1 = pad, pad, pad + W, pad + H
    cx, cy = x0 + W * 0.5, y0 + H * 0.5

    diamond = [(cx, y0 + 18), (x1 - 24, cy), (cx, y1 - 18), (x0 + 24, cy)]
    dr.polygon(diamond, fill=(8, 10, 18, 200), outline=out_c, width=8)
    top_tri = [(x0 + 100, y0 + 180), (x1 - 100, y0 + 180), (cx, cy)]
    bot_tri = [(cx, cy), (x1 - 100, y1 - 180), (x0 + 100, y1 - 180)]
    dr.polygon(top_tri, fill=(dk_c[0], dk_c[1], dk_c[2], 140), outline=acc_c, width=6)
    dr.polygon(bot_tri, fill=(dk_c[0], dk_c[1], dk_c[2], 95), outline=out_c, width=6)
    dr.line([(cx, cy), (cx, y1 - 220)], fill=acc_c, width=5)
    f = ImageFont.truetype(str(fonts["serif_editorial"]), 66)
    bb = dr.textbbox((0, 0), label, font=f)
    dr.text((x0 + (W - (bb[2] - bb[0])) * 0.5 - bb[0], y0 + 84), label, font=f, fill=out_c)
    return _finish_prop(img, blur_radius)


def _render_neon_pass(theme: dict, fonts: Dict[str, Path], blur_radius: float) -> TextureAsset:
    """Code-drawn Holographic Waveform Neon Pass for electric/city/pulse lyrics."""
    W, H, pad = 580, 880, 84
    img = Image.new("RGBA", (W + pad * 2, H + pad * 2), (0, 0, 0, 0))
    dr = ImageDraw.Draw(img)
    out_c = hex_to_rgba255(theme.get("vortex_outline", "#E6FBFF"), 255)
    acc_c = hex_to_rgba255(theme.get("vortex_accent", "#FF4F96"), 255)
    cy_c = hex_to_rgba255(theme.get("arc_color", "#5CE6FF"), 255)
    label = str(theme.get("vortex_label", "PULSE")).strip()
    x0, y0, x1, y1 = pad, pad, pad + W, pad + H

    ch = 58
    poly = [(x0 + ch, y0), (x1 - ch, y0), (x1, y0 + ch), (x1, y1 - ch), (x1 - ch, y1), (x0 + ch, y1), (x0, y1 - ch), (x0, y0 + ch)]
    dr.polygon(poly, fill=(6, 8, 18, 212), outline=out_c, width=8)
    cy = y0 + H * 0.52
    for i in range(15):
        bx = x0 + 68 + i * 31
        bh = int(34 + 135 * abs(math.sin(i * 0.62 + 0.4)))
        col = acc_c if i % 2 == 0 else cy_c
        dr.rounded_rectangle([bx, cy - bh, bx + 16, cy + bh], radius=6, fill=col)
    f = ImageFont.truetype(str(fonts["condensed_bold"]), 92)
    bb = dr.textbbox((0, 0), label, font=f)
    dr.text((x0 + (W - (bb[2] - bb[0])) * 0.5 - bb[0], y0 + 82), label, font=f, fill=out_c)
    return _finish_prop(img, blur_radius)


def build_vortex_prop_variants(theme: dict, fonts: Dict[str, Path]) -> List[Tuple[TextureAsset, TextureAsset, TextureAsset]]:
    """
    Return 1 or 2 concept-matched procedural 3D prop variants, each across 3 DoF levels (sharp, mid, bokeh).
    100% code-generated with zero AI image generation or external raster files.
    """
    style = str(theme.get("vortex_prop_style", "ticket_stub")).lower()

    def trio(fn) -> Tuple[TextureAsset, TextureAsset, TextureAsset]:
        return (fn(theme, fonts, 0.0), fn(theme, fonts, 3.2), fn(theme, fonts, 9.5))

    if style == "love_letter_polaroid":
        return [trio(_render_love_letter), trio(_render_polaroid_memory)]
    if style == "love_letter":
        return [trio(_render_love_letter)]
    if style == "polaroid_memory":
        return [trio(_render_polaroid_memory)]
    if style == "celestial_card":
        return [trio(_render_celestial_card)]
    if style == "cassette_tape":
        return [trio(_render_cassette_tape), trio(_render_polaroid_memory)]
    if style == "hourglass_prism":
        return [trio(_render_hourglass_prism)]
    if style == "neon_pass":
        return [trio(_render_neon_pass)]
    return [trio(_render_ticket_stub)]
