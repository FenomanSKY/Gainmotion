# [Modified by Gemini - 2026-12-05] High-DPI procedural vector generators: glossy squircles, radar, vector maps, trail icons, Scene 8 icons, and brand lockup tiles
from __future__ import annotations

import math
from pathlib import Path
from typing import Any

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from schema import hex_to_rgb_u8, hex_to_rgba_u8
from typography import draw_tracked_text, load_font, measure_tracked_text


def _lerp_rgb(c0: tuple[int, int, int], c1: tuple[int, int, int], u: float) -> tuple[int, int, int]:
    u = max(0.0, min(1.0, float(u)))
    return (
        int(round(c0[0] + (c1[0] - c0[0]) * u)),
        int(round(c0[1] + (c1[1] - c0[1]) * u)),
        int(round(c0[2] + (c1[2] - c0[2]) * u)),
    )


def _squircle_mask(size: int, pad: int, radius_ratio: float = 0.225) -> Image.Image:
    """Super-sampled Apple/macOS-style superellipse squircle mask."""
    ss = 2
    s = size * ss
    p = pad * ss
    inner = s - 2 * p
    yy, xx = np.mgrid[0:s, 0:s].astype(np.float32)
    cx = (s - 1) * 0.5
    cy = (s - 1) * 0.5
    half = inner * 0.5
    # Superellipse exponent n=4.6 closely matches Apple continuous-curvature squircle
    nx = np.abs(xx - cx) / max(half, 1.0)
    ny = np.abs(yy - cy) / max(half, 1.0)
    n = 4.6 if radius_ratio >= 0.18 else 6.0
    d = (nx ** n + ny ** n) ** (1.0 / n) - 1.0
    # Smooth 1.5-pixel AA edge
    aa = np.clip(0.5 - d * (half / 1.5), 0.0, 1.0)
    mask_ss = Image.fromarray((aa * 255.0).astype(np.uint8), mode="L")
    return mask_ss.resize((size, size), Image.Resampling.LANCZOS)


def make_squircle_base(
    size: int = 640,
    pad: int = 72,
    top_hex: str = "#FAFAFC",
    bot_hex: str = "#EAEAEF",
    shadow_alpha: int = 58,
    shadow_offset_y: int = 18,
    shadow_blur: int = 24,
    bevel: bool = True,
) -> tuple[Image.Image, Image.Image, tuple[int, int, int, int]]:
    """Create a glossy raised squircle tile with studio drop shadow and subtle 3D pillow bevel.

    Returns (rgba_tile_with_shadow, inner_mask, (x0, y0, x1, y1)).
    """
    mask = _squircle_mask(size, pad, 0.225)
    c_top = np.array(hex_to_rgb_u8(top_hex), dtype=np.float32)
    c_bot = np.array(hex_to_rgb_u8(bot_hex), dtype=np.float32)

    # Vertical gradient fill
    y_norm = np.linspace(0.0, 1.0, size, dtype=np.float32)[:, None, None]
    y_grad = np.clip((y_norm * size - pad) / max(size - 2 * pad, 1), 0.0, 1.0)
    rgb = c_top[None, None, :] * (1.0 - y_grad) + c_bot[None, None, :] * y_grad

    if bevel:
        # Subtle top-left gloss & inner bottom shading for tactile physical tile feel
        yy, xx = np.mgrid[0:size, 0:size].astype(np.float32)
        u = np.clip((xx - pad) / max(size - 2 * pad, 1), 0.0, 1.0)
        v = np.clip((yy - pad) / max(size - 2 * pad, 1), 0.0, 1.0)
        top_sheen = np.exp(-((v * 5.2) ** 2)) * 10.0
        bot_shade = np.exp(-(((1.0 - v) * 6.5) ** 2)) * -7.0
        edge_rim = (
            np.exp(-((u * 14.0) ** 2))
            + np.exp(-(((1.0 - u) * 14.0) ** 2))
            + np.exp(-((v * 14.0) ** 2))
        ) * 5.0
        rgb = np.clip(rgb + (top_sheen + bot_shade + edge_rim)[:, :, None], 0.0, 255.0)

    tile = Image.fromarray(rgb.astype(np.uint8), mode="RGB").convert("RGBA")
    tile.putalpha(mask)

    # Soft studio contact + ambient shadow
    canvas = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    if shadow_alpha > 0:
        sh_mask = Image.new("L", (size, size), 0)
        sh_mask.paste(mask, (0, shadow_offset_y))
        sh_blur = sh_mask.filter(ImageFilter.GaussianBlur(radius=shadow_blur))
        sh_arr = (np.asarray(sh_blur, dtype=np.float32) * (shadow_alpha / 255.0)).astype(np.uint8)
        sh_img = Image.new("RGBA", (size, size), (24, 28, 38, 0))
        sh_img.putalpha(Image.fromarray(sh_arr, mode="L"))
        canvas.alpha_composite(sh_img)

        # Tighter contact shadow right under base
        sh2_mask = Image.new("L", (size, size), 0)
        sh2_mask.paste(mask, (0, max(4, shadow_offset_y // 3)))
        sh2_blur = sh2_mask.filter(ImageFilter.GaussianBlur(radius=max(6, shadow_blur // 3)))
        sh2_arr = (np.asarray(sh2_blur, dtype=np.float32) * (shadow_alpha * 0.45 / 255.0)).astype(np.uint8)
        sh2_img = Image.new("RGBA", (size, size), (16, 20, 30, 0))
        sh2_img.putalpha(Image.fromarray(sh2_arr, mode="L"))
        canvas.alpha_composite(sh2_img)

    canvas.alpha_composite(tile)
    return canvas, mask, (pad, pad, size - pad, size - pad)


def build_radar_assets(scene2_cfg: dict[str, Any]) -> dict[str, Image.Image]:
    """Generate Scene 2 Find-My / Radar squircle base, rotating sweep cone, and center map pin."""
    outer_hex = scene2_cfg.get("radar_outer_hex", "#56E666")
    ring_hex = scene2_cfg.get("radar_ring_hex", "#4DA6FF")
    dot_hex = scene2_cfg.get("radar_dot_hex", "#0B85F7")

    size = 560
    pad = 64
    base, mask, (x0, y0, x1, y1) = make_squircle_base(
        size=size,
        pad=pad,
        top_hex="#EFEFF2",
        bot_hex="#DFDFE4",
        shadow_alpha=68,
        shadow_offset_y=16,
        shadow_blur=24,
        bevel=True,
    )

    inner_w = x1 - x0
    cx = size * 0.5
    cy = size * 0.5
    r_outer = inner_w * 0.435

    c_outer = np.array(hex_to_rgb_u8(outer_hex), dtype=np.float32)
    c_mid = np.clip(c_outer * 1.12 + 12.0, 0, 255)
    c_dark = np.clip(c_outer * 0.86, 0, 255)

    # Concentric radar circles drawn at high precision via NumPy SDF
    yy, xx = np.mgrid[0:size, 0:size].astype(np.float32)
    dist = np.hypot(xx - cx, yy - cy)

    radar = np.zeros((size, size, 4), dtype=np.float32)
    # Outer ring
    a_out = np.clip((r_outer - dist) * 0.9 + 0.5, 0.0, 1.0)
    # Radial subtle gradient inside outer green disc
    rad_u = np.clip(dist / max(r_outer, 1.0), 0.0, 1.0)
    disc_col = c_mid[None, None, :] * (1.0 - rad_u[:, :, None] * 0.35) + c_dark[None, None, :] * (rad_u[:, :, None] * 0.35)
    # Inner concentric lighter green ring at 0.65 R
    r_mid = r_outer * 0.65
    a_mid = np.clip((r_mid - dist) * 0.9 + 0.5, 0.0, 1.0)
    disc_col = disc_col * (1.0 - a_mid[:, :, None] * 0.16) + np.clip(c_outer * 1.25 + 22, 0, 255)[None, None, :] * (a_mid[:, :, None] * 0.16)
    # Crisp subtle ring edge
    rim = np.exp(-((dist - r_mid) ** 2) / 3.5) * 0.14
    disc_col = np.clip(disc_col + rim[:, :, None] * 255.0, 0, 255)

    radar[:, :, :3] = disc_col
    radar[:, :, 3] = a_out * 255.0
    base.alpha_composite(Image.fromarray(radar.astype(np.uint8), mode="RGBA"))

    # Separate rotating sweep cone layer (rotates smoothly in shader/timeline!)
    cone = np.zeros((size, size, 4), dtype=np.float32)
    ang = np.arctan2(yy - cy, xx - cx)  # 0 = +X, pi/2 = +Y (down)
    # Cone centered downwards (+pi/2) with half-width ~26 deg
    d_ang = np.abs(np.arctan2(np.sin(ang - math.pi * 0.5), np.cos(ang - math.pi * 0.5)))
    half_w = math.radians(24.0)
    a_cone_ang = np.clip((half_w - d_ang) / math.radians(8.0) + 0.5, 0.0, 1.0)
    a_cone_rad = np.clip((r_outer * 0.99 - dist) * 0.8 + 0.5, 0.0, 1.0) * np.clip((dist - r_outer * 0.22) * 0.25, 0.0, 1.0)
    radial_fade = np.clip(1.0 - (dist / r_outer) * 0.62, 0.25, 1.0)
    c_cone = np.array(hex_to_rgb_u8(dot_hex), dtype=np.float32) * 0.65 + np.array(hex_to_rgb_u8(ring_hex), dtype=np.float32) * 0.35
    cone[:, :, :3] = c_cone[None, None, :]
    cone[:, :, 3] = a_cone_ang * a_cone_rad * radial_fade * 215.0
    cone_img = Image.fromarray(cone.astype(np.uint8), mode="RGBA").filter(ImageFilter.GaussianBlur(radius=3.5))

    # Center white ring + vivid blue/violet center dot (drawn ON TOP of sweep cone)
    center_cap = np.zeros((size, size, 4), dtype=np.float32)
    r_white = r_outer * 0.30
    r_dot = r_outer * 0.205
    # Subtle drop shadow behind white cap
    a_cap_sh = np.exp(-((np.maximum(dist - r_white, 0.0)) ** 2) / 55.0) * 0.22
    a_white = np.clip((r_white - dist) * 1.1 + 0.5, 0.0, 1.0)
    a_dot = np.clip((r_dot - dist) * 1.1 + 0.5, 0.0, 1.0)
    c_dot = np.array(hex_to_rgb_u8(dot_hex), dtype=np.float32)
    cap_rgb = np.full((size, size, 3), 255.0, dtype=np.float32)
    cap_rgb = cap_rgb * (1.0 - a_dot[:, :, None]) + c_dot[None, None, :] * a_dot[:, :, None]
    # Composite shadow + white cap
    sh_layer = np.zeros((size, size, 4), dtype=np.float32)
    sh_layer[:, :, :3] = 20.0
    sh_layer[:, :, 3] = a_cap_sh * 255.0
    cap_img = Image.fromarray(sh_layer.astype(np.uint8), mode="RGBA")
    fg_cap = np.zeros((size, size, 4), dtype=np.float32)
    fg_cap[:, :, :3] = cap_rgb
    fg_cap[:, :, 3] = a_white * 255.0
    cap_img.alpha_composite(Image.fromarray(fg_cap.astype(np.uint8), mode="RGBA"))

    # Small glowing radar dot marker for center of Everywhere map (visible behind letter 'w')
    pin_sz = 192
    py, px = np.mgrid[0:pin_sz, 0:pin_sz].astype(np.float32)
    pc = (pin_sz - 1) * 0.5
    pd = np.hypot(px - pc, py - pc)
    pin = np.zeros((pin_sz, pin_sz, 4), dtype=np.float32)
    pr_halo = 70.0
    pr_green = 48.0
    pr_white = 20.0
    pr_blue = 14.0
    # Soft outer translucent ring
    a_h = np.clip((pr_halo - pd) * 0.6 + 0.5, 0.0, 1.0) * 0.34
    a_g = np.clip((pr_green - pd) * 0.9 + 0.5, 0.0, 1.0)
    a_w = np.clip((pr_white - pd) * 1.1 + 0.5, 0.0, 1.0)
    a_b = np.clip((pr_blue - pd) * 1.1 + 0.5, 0.0, 1.0)
    col = c_outer[None, None, :] * 0.85 + 35.0
    col = col * (1.0 - a_g[:, :, None]) + c_outer[None, None, :] * a_g[:, :, None]
    col = col * (1.0 - a_w[:, :, None]) + 255.0 * a_w[:, :, None]
    col = col * (1.0 - a_b[:, :, None]) + c_dot[None, None, :] * a_b[:, :, None]
    alpha = np.maximum(a_h, a_g)
    pin[:, :, :3] = np.clip(col, 0, 255)
    pin[:, :, 3] = np.clip(alpha * 255.0, 0, 255)
    pin_img = Image.fromarray(pin.astype(np.uint8), mode="RGBA")

    return {
        "radar_base": base,
        "radar_cone": cone_img,
        "radar_cap": cap_img,
        "map_center_pin": pin_img,
    }


def _draw_thick_polyline(
    draw: ImageDraw.ImageDraw,
    pts: list[tuple[float, float]],
    width: int,
    color: tuple[int, int, int, int],
) -> None:
    if len(pts) < 2:
        return
    draw.line(pts, fill=color, width=width, joint="curve")
    r = width * 0.5
    for x, y in pts:
        draw.ellipse((x - r, y - r, x + r, y + r), fill=color)


def build_procedural_vector_map(scene2_cfg: dict[str, Any], width: int = 2400, height: int = 1440) -> Image.Image:
    """Generate a richly detailed high-DPI procedural vector city/knowledge map (0 external assets)."""
    theme = str(scene2_cfg.get("map_theme", "london_bright")).lower()
    labels = list(scene2_cfg.get("map_labels", ["NORTH", "CENTRAL", "A101", "EAST ROAD", "HARBOUR", "PLAZA"]))
    while len(labels) < 6:
        labels.append(f"SECTOR {len(labels) + 1}")

    if "obsidian" in theme or "violet" in theme or "purple" in theme:
        pal = {
            "bg": (241, 239, 248),
            "land_tint": (232, 227, 245),
            "water": (166, 152, 244),
            "water_deep": (132, 114, 230),
            "park": (196, 178, 250),
            "park_stripe": (172, 148, 244),
            "local_road": (214, 210, 228),
            "sub_road": (196, 189, 220),
            "arterial_case": (88, 54, 176),
            "arterial_fill": (134, 102, 226),
            "label_fg": (48, 28, 102),
            "label_halo": (245, 243, 252),
            "badge_bg": (250, 248, 255),
            "badge_border": (78, 44, 165),
            "river_label": (72, 42, 156),
        }
        seed = 202612
    else:
        pal = {
            "bg": (241, 242, 245),
            "land_tint": (244, 234, 214),
            "water": (108, 184, 232),
            "water_deep": (88, 166, 218),
            "park": (140, 224, 128),
            "park_stripe": (118, 212, 106),
            "local_road": (218, 222, 228),
            "sub_road": (196, 202, 214),
            "arterial_case": (92, 96, 154),
            "arterial_fill": (152, 158, 214),
            "label_fg": (56, 62, 104),
            "label_halo": (244, 245, 248),
            "badge_bg": (248, 250, 252),
            "badge_border": (44, 48, 72),
            "river_label": (40, 90, 142),
        }
        seed = 109471

    rng = np.random.default_rng(seed)
    img = Image.new("RGBA", (width, height), pal["bg"] + (255,))
    draw = ImageDraw.Draw(img, "RGBA")

    # 1. Warm urban zoning patches (subtle beige/lavender commercial zones)
    zone_boxes = [
        (0.18, 0.14, 0.34, 0.32),
        (0.42, 0.24, 0.56, 0.44),
        (0.62, 0.12, 0.78, 0.30),
        (0.32, 0.56, 0.58, 0.84),
        (0.70, 0.52, 0.90, 0.78),
        (0.06, 0.42, 0.22, 0.64),
    ]
    for x0, y0, x1, y1 in zone_boxes:
        poly = [
            (x0 * width, y0 * height),
            (x1 * width, (y0 + 0.03) * height),
            ((x1 - 0.02) * width, y1 * height),
            ((x0 + 0.02) * width, (y1 - 0.02) * height),
        ]
        draw.polygon(poly, fill=pal["land_tint"] + (210,))

    # 2. Winding river + docks/canals (inspired by Isle of Dogs / Thames meander, genericized)
    river_main = [
        (-0.04, 0.84),
        (0.07, 0.62),
        (0.18, 0.64),
        (0.26, 0.80),
        (0.33, 1.04),
    ]
    river_east = [
        (0.62, 1.06),
        (0.67, 0.86),
        (0.76, 0.72),
        (0.84, 0.54),
        (0.79, 0.36),
        (0.72, 0.24),
        (0.60, 0.15),
        (0.58, -0.04),
    ]
    river_bay = [
        (0.70, 0.78),
        (0.82, 0.76),
        (0.92, 0.85),
        (1.04, 0.92),
    ]
    canal_nw = [
        (0.24, -0.02),
        (0.18, 0.18),
        (0.21, 0.32),
        (0.38, 0.34),
        (0.56, 0.16),
    ]

    def _smooth_poly(norm_pts: list[tuple[float, float]], steps: int = 8) -> list[tuple[float, float]]:
        pts = [(x * width, y * height) for x, y in norm_pts]
        out = []
        for i in range(len(pts) - 1):
            p0 = pts[max(0, i - 1)]
            p1 = pts[i]
            p2 = pts[i + 1]
            p3 = pts[min(len(pts) - 1, i + 2)]
            for s_i in range(steps):
                t = s_i / float(steps)
                t2 = t * t
                t3 = t2 * t
                x = 0.5 * (
                    (2 * p1[0])
                    + (-p0[0] + p2[0]) * t
                    + (2 * p0[0] - 5 * p1[0] + 4 * p2[0] - p3[0]) * t2
                    + (-p0[0] + 3 * p1[0] - 3 * p2[0] + p3[0]) * t3
                )
                y = 0.5 * (
                    (2 * p1[1])
                    + (-p0[1] + p2[1]) * t
                    + (2 * p0[1] - 5 * p1[1] + 4 * p2[1] - p3[1]) * t2
                    + (-p0[1] + 3 * p1[1] - 3 * p2[1] + p3[1]) * t3
                )
                out.append((x, y))
        out.append(pts[-1])
        return out

    _draw_thick_polyline(draw, _smooth_poly(river_main), int(width * 0.068), pal["water"] + (255,))
    _draw_thick_polyline(draw, _smooth_poly(river_east), int(width * 0.056), pal["water"] + (255,))
    _draw_thick_polyline(draw, _smooth_poly(river_bay), int(width * 0.085), pal["water"] + (255,))
    _draw_thick_polyline(draw, _smooth_poly(canal_nw), int(width * 0.014), pal["water_deep"] + (235,))

    # Dock rectangular water basins (Canary Wharf / Vault basin style)
    basins = [
        (0.32, 0.71, 0.58, 0.745),
        (0.36, 0.77, 0.60, 0.80),
        (0.68, 0.68, 0.88, 0.75),
    ]
    for bx0, by0, bx1, by1 in basins:
        draw.rounded_rectangle(
            [bx0 * width, by0 * height, bx1 * width, by1 * height],
            radius=14,
            fill=pal["water"] + (255,),
        )

    # 3. Parks & green/violet clusters scattered densely across canvas
    park_centers = [
        (0.11, 0.14, 0.09, 0.08),
        (0.30, 0.08, 0.10, 0.07),
        (0.41, 0.34, 0.08, 0.09),
        (0.51, 0.29, 0.04, 0.07),
        (0.76, 0.14, 0.09, 0.08),
        (0.14, 0.34, 0.06, 0.06),
        (0.64, 0.36, 0.07, 0.06),
        (0.88, 0.38, 0.07, 0.08),
        (0.14, 0.84, 0.08, 0.09),
        (0.48, 0.88, 0.07, 0.06),
        (0.82, 0.90, 0.07, 0.06),
        (0.28, 0.44, 0.05, 0.05),
        (0.58, 0.56, 0.05, 0.05),
    ]
    for pcx, pcy, rx, ry in park_centers:
        pts = []
        n_v = 7
        for k in range(n_v):
            a = 2.0 * math.pi * k / n_v + float(rng.uniform(-0.18, 0.18))
            rad = float(rng.uniform(0.68, 1.08))
            pts.append((
                (pcx + math.cos(a) * rx * rad) * width,
                (pcy + math.sin(a) * ry * rad) * height,
            ))
        draw.polygon(pts, fill=pal["park"] + (235,))

    # 4. Dense procedural local street grid (neighborhood blocks, gives crisp cartographic richness!)
    grid_x = np.linspace(-0.02, 1.02, 34)
    grid_y = np.linspace(-0.02, 1.02, 22)
    for gy in grid_y:
        y_base = gy * height
        pts = []
        for gx in np.linspace(-0.02, 1.02, 14):
            jitter_y = math.sin(gx * 7.5 + gy * 4.2) * 14.0 + float(rng.uniform(-6.0, 6.0))
            pts.append((gx * width, y_base + jitter_y))
        draw.line(pts, fill=pal["local_road"] + (210,), width=3)

    for gx in grid_x:
        x_base = gx * width
        pts = []
        for gy in np.linspace(-0.02, 1.02, 10):
            jitter_x = math.cos(gy * 6.5 + gx * 5.0) * 14.0 + float(rng.uniform(-6.0, 6.0))
            pts.append((x_base + jitter_x, gy * height))
        draw.line(pts, fill=pal["local_road"] + (200,), width=3)

    # Diagonal collector streets
    for _ in range(42):
        sx = float(rng.uniform(0.0, 1.0)) * width
        sy = float(rng.uniform(0.0, 1.0)) * height
        ang = float(rng.choice([0.2, 0.55, -0.35, -0.75, 1.15, 1.45])) + float(rng.uniform(-0.12, 0.12))
        ln = float(rng.uniform(160, 460))
        ex = sx + math.cos(ang) * ln
        ey = sy + math.sin(ang) * ln
        draw.line([(sx, sy), (ex, ey)], fill=pal["sub_road"] + (225,), width=5)

    # 5. Major arterial highways / transit corridors (bold cased blue-purple roads!)
    arterials = [
        [(-0.04, 0.41), (0.14, 0.45), (0.31, 0.48), (0.50, 0.50), (0.68, 0.48), (0.86, 0.34), (1.04, 0.28)],
        [(-0.04, 0.56), (0.14, 0.51), (0.30, 0.63), (0.48, 0.69), (0.64, 0.67), (0.88, 0.58), (1.04, 0.54)],
        [(0.52, -0.04), (0.56, 0.20), (0.60, 0.48), (0.61, 0.72), (0.58, 1.04)],
        [(0.22, -0.04), (0.26, 0.24), (0.31, 0.52), (0.38, 0.74), (0.32, 1.04)],
        [(-0.02, 0.18), (0.24, 0.20), (0.46, 0.06), (0.74, 0.04), (1.02, 0.16)],
        [(0.74, -0.02), (0.82, 0.24), (0.90, 0.56), (0.84, 0.84), (0.76, 1.04)],
    ]
    for path in arterials:
        sm = _smooth_poly(path, steps=10)
        _draw_thick_polyline(draw, sm, 26, pal["arterial_case"] + (245,))
        _draw_thick_polyline(draw, sm, 17, pal["arterial_fill"] + (255,))

    # Roundabouts / junctions at major intersections
    for rx, ry in [(0.60, 0.48), (0.31, 0.48), (0.89, 0.57), (0.61, 0.69)]:
        cx_r, cy_r = rx * width, ry * height
        draw.ellipse((cx_r - 30, cy_r - 30, cx_r + 30, cy_r + 30), outline=pal["arterial_case"] + (255,), width=10)
        draw.ellipse((cx_r - 22, cy_r - 22, cx_r + 22, cy_r + 22), outline=pal["arterial_fill"] + (255,), width=6)

    # 6. Cartographic typography: highway route shields + district labels + landmark circle
    font_dist = load_font(54, weight="bold", family="grotesk")
    font_sub = load_font(34, weight="semibold", family="grotesk")
    font_badge = load_font(38, weight="bold", family="grotesk")

    def _draw_halo_text(x: float, y: float, txt: str, fnt: Any, col: tuple[int, int, int], halo: tuple[int, int, int]) -> None:
        for dx, dy in [(-3, 0), (3, 0), (0, -3), (0, 3), (-2, -2), (2, 2), (-2, 2), (2, -2)]:
            draw_tracked_text(draw, x + dx, y + dy, txt, fnt, halo + (235,), tracking_em=0.04)
        draw_tracked_text(draw, x, y, txt, fnt, col + (255,), tracking_em=0.04)

    # District 0 (POPLAR / DAILY NOTES) right below-right of center
    _draw_halo_text(width * 0.54, height * 0.605, labels[0], font_dist, pal["label_fg"], pal["label_halo"])
    # District 1 (CANARY WHARF / SECOND BRAIN) lower-center
    _draw_halo_text(width * 0.315, height * 0.795, labels[1], font_dist, pal["label_fg"], pal["label_halo"])
    # Sub-label 4 (MARSH WALL / CANVAS) bottom
    _draw_halo_text(width * 0.35, height * 0.895, labels[4], font_sub, pal["label_fg"], pal["label_halo"])

    # Rotated road label (BARKING ROAD / BACKLINKS) on upper-right diagonal
    road_lbl = Image.new("RGBA", (540, 90), (0, 0, 0, 0))
    rd = ImageDraw.Draw(road_lbl)
    draw_tracked_text(rd, 16, 18, labels[3], font_sub, pal["label_fg"] + (245,), tracking_em=0.06)
    road_lbl = road_lbl.rotate(36, expand=True, resample=Image.Resampling.BICUBIC)
    img.alpha_composite(road_lbl, (int(width * 0.80), int(height * 0.08)))

    # Route shield pill badge (A1205 / VAULT 01) upper-left
    bw, _, _ = measure_tracked_text(labels[2], font_badge, tracking_em=0.02)
    bx, by = int(width * 0.21), int(height * 0.16)
    pad_bx = 24
    draw.rounded_rectangle(
        [bx - pad_bx, by - 14, bx + bw + pad_bx, by + 56],
        radius=18,
        fill=pal["badge_bg"] + (255,),
        outline=pal["badge_border"] + (255,),
        width=6,
    )
    draw_tracked_text(draw, bx, by + 2, labels[2], font_badge, pal["badge_border"] + (255,), tracking_em=0.02)

    # Landmark circular badge bottom-right (THE O2 / PLUGINS)
    lx, ly = int(width * 0.745), int(height * 0.84)
    draw.ellipse((lx - 42, ly - 42, lx + 42, ly + 42), fill=(248, 250, 255, 255), outline=pal["arterial_case"] + (240,), width=5)
    draw.ellipse((lx - 30, ly - 16, lx + 30, ly + 22), fill=pal["arterial_fill"] + (240,))
    draw.arc((lx - 26, ly - 24, lx + 26, ly + 16), 190, 350, fill=pal["label_fg"] + (255,), width=5)
    _draw_halo_text(lx - 72, ly + 48, labels[5], font_sub, pal["label_fg"], pal["label_halo"])

    return img


def build_trail_icon(icon_cfg: dict[str, Any], size: int = 640) -> Image.Image:
    """Build one of the 3 persistent-world squircle icons strictly from JSON spec."""
    itype = str(icon_cfg.get("type", "notes_pad")).lower()
    pad = 72

    if itype in ("notes_pad", "markdown_doc"):
        header_hex = icon_cfg.get("header_hex", "#F1D874")
        body_hex = icon_cfg.get("body_hex", "#FFFFFF")
        tile, mask, (x0, y0, x1, y1) = make_squircle_base(
            size=size,
            pad=pad,
            top_hex=body_hex,
            bot_hex="#F4F4F7",
            shadow_alpha=64,
            shadow_offset_y=18,
            shadow_blur=24,
            bevel=True,
        )
        inner_w = x1 - x0
        inner_h = y1 - y0
        overlay = Image.new("RGBA", (size, size), (0, 0, 0, 0))
        d = ImageDraw.Draw(overlay, "RGBA")

        # Top colored header band (24% height) with subtle warm gradient
        hdr_h = int(inner_h * 0.235)
        c_h = hex_to_rgb_u8(header_hex)
        c_h_top = _lerp_rgb(c_h, (255, 255, 255), 0.16)
        c_h_bot = _lerp_rgb(c_h, (0, 0, 0), 0.08)
        for dy in range(hdr_h):
            u = dy / max(hdr_h - 1, 1)
            col = _lerp_rgb(c_h_top, c_h_bot, u)
            d.line([(x0, y0 + dy), (x1, y0 + dy)], fill=col + (255,))
        # Subtle shadow line under header
        for dy in range(10):
            al = int(32 * (1.0 - dy / 10.0))
            d.line([(x0, y0 + hdr_h + dy), (x1, y0 + hdr_h + dy)], fill=(40, 35, 20, al))

        # 16 crisp tear-off perforation dots right under header!
        dot_y = y0 + hdr_h + int(inner_h * 0.068)
        n_dots = 16
        margin_x = int(inner_w * 0.055)
        dot_r = max(4, int(inner_w * 0.011))
        for i in range(n_dots):
            dx = x0 + margin_x + (inner_w - 2 * margin_x) * (i / float(n_dots - 1))
            d.ellipse((dx - dot_r, dot_y - dot_r, dx + dot_r, dot_y + dot_r), fill=(192, 195, 204, 245))

        # 3 crisp horizontal notebook ruled lines
        for row in range(3):
            ly = y0 + int(inner_h * (0.485 + row * 0.21))
            d.line([(x0 + 16, ly), (x1 - 16, ly)], fill=(216, 219, 226, 255), width=4)

        if itype == "markdown_doc":
            # Add refined Markdown syntax cues (header badge + subtle # / [[link]] lines)
            f_hdr = load_font(int(inner_w * 0.095), weight="bold", family="grotesk")
            draw_tracked_text(d, x0 + int(inner_w * 0.09), y0 + int(hdr_h * 0.22), "MD", f_hdr, (255, 255, 255, 245))
            c_acc = hex_to_rgb_u8(header_hex)
            f_sym = load_font(int(inner_w * 0.115), weight="bold", family="grotesk")
            draw_tracked_text(d, x0 + int(inner_w * 0.11), y0 + int(inner_h * 0.34), "#", f_sym, c_acc + (225,))
            d.rounded_rectangle(
                [x0 + int(inner_w * 0.24), y0 + int(inner_h * 0.385), x0 + int(inner_w * 0.72), y0 + int(inner_h * 0.425)],
                radius=8,
                fill=(182, 178, 204, 210),
            )
            d.rounded_rectangle(
                [x0 + int(inner_w * 0.11), y0 + int(inner_h * 0.56), x0 + int(inner_w * 0.84), y0 + int(inner_h * 0.60)],
                radius=8,
                fill=(206, 204, 222, 200),
            )
            d.rounded_rectangle(
                [x0 + int(inner_w * 0.11), y0 + int(inner_h * 0.76), x0 + int(inner_w * 0.58), y0 + int(inner_h * 0.80)],
                radius=8,
                fill=c_acc + (175,),
            )

        # Clip overlay cleanly to squircle mask
        ov_arr = np.asarray(overlay, dtype=np.uint8).copy()
        m_arr = np.asarray(mask, dtype=np.float32) / 255.0
        ov_arr[:, :, 3] = (ov_arr[:, :, 3].astype(np.float32) * m_arr).astype(np.uint8)
        tile.alpha_composite(Image.fromarray(ov_arr, mode="RGBA"))
        return tile

    if itype in ("reminders_list", "tags_bookmarks"):
        dots = list(icon_cfg.get("dots", ["#2E8BFF", "#FF3B30", "#FF9500"]))
        while len(dots) < 3:
            dots.append("#3E95F5")
        tile, mask, (x0, y0, x1, y1) = make_squircle_base(
            size=size,
            pad=pad,
            top_hex="#FCFCFE",
            bot_hex="#EFEFF4",
            shadow_alpha=62,
            shadow_offset_y=18,
            shadow_blur=24,
            bevel=True,
        )
        inner_w = x1 - x0
        inner_h = y1 - y0
        dot_x = x0 + int(inner_w * 0.215)
        dot_r = int(inner_w * 0.068)
        line_x0 = x0 + int(inner_w * 0.36)
        line_x1 = x1 - int(inner_w * 0.12)
        ys = [y0 + int(inner_h * f) for f in (0.265, 0.50, 0.735)]

        # Soft colored radial halos around each dot (distinctive Apple Reminders look!)
        halo_layer = Image.new("RGBA", (size, size), (0, 0, 0, 0))
        hd = ImageDraw.Draw(halo_layer, "RGBA")
        for cy_d, dhex in zip(ys, dots[:3]):
            c = hex_to_rgb_u8(dhex)
            hr = int(dot_r * 1.48)
            hd.ellipse((dot_x - hr, cy_d - hr, dot_x + hr, cy_d + hr), fill=c + (120,))
        halo_layer = halo_layer.filter(ImageFilter.GaussianBlur(radius=14))
        tile.alpha_composite(halo_layer)

        fg = Image.new("RGBA", (size, size), (0, 0, 0, 0))
        fd = ImageDraw.Draw(fg, "RGBA")
        for idx, (cy_d, dhex) in enumerate(zip(ys, dots[:3])):
            c = hex_to_rgb_u8(dhex)
            c_hi = _lerp_rgb(c, (255, 255, 255), 0.32)
            # Crisp main dot + white thin ring + specular highlight
            fd.ellipse((dot_x - dot_r, cy_d - dot_r, dot_x + dot_r, cy_d + dot_r), fill=c + (255,))
            fd.ellipse(
                (dot_x - dot_r * 0.62, cy_d - dot_r * 0.62, dot_x + dot_r * 0.32, cy_d + dot_r * 0.28),
                fill=c_hi + (130,),
            )
            # Rounded grey line bar (or tag pill for tags_bookmarks)
            bar_h = max(8, int(inner_h * 0.028))
            if itype == "tags_bookmarks":
                pill_x1 = line_x0 + int((line_x1 - line_x0) * (0.85 if idx != 1 else 0.68))
                fd.rounded_rectangle(
                    [line_x0, cy_d - bar_h, pill_x1, cy_d + bar_h],
                    radius=bar_h,
                    fill=(196, 198, 210, 245),
                )
                # Tiny accent tag chip at right
                fd.rounded_rectangle(
                    [pill_x1 + 14, cy_d - bar_h, line_x1, cy_d + bar_h],
                    radius=bar_h,
                    fill=c + (185,),
                )
            else:
                fd.rounded_rectangle(
                    [line_x0, cy_d - bar_h // 2, line_x1, cy_d + bar_h // 2],
                    radius=bar_h // 2,
                    fill=(198, 200, 208, 255),
                )
        tile.alpha_composite(fg)
        return tile

    # Pages Pen or Graph Node (gradient colored tile!)
    top_hex = icon_cfg.get("top_hex", "#FFDBA0")
    bot_hex = icon_cfg.get("bot_hex", "#EF882A")
    tile, mask, (x0, y0, x1, y1) = make_squircle_base(
        size=size,
        pad=pad,
        top_hex=top_hex,
        bot_hex=bot_hex,
        shadow_alpha=66,
        shadow_offset_y=18,
        shadow_blur=24,
        bevel=True,
    )
    inner_w = x1 - x0
    inner_h = y1 - y0
    cx = (x0 + x1) * 0.5
    cy = (y0 + y1) * 0.5

    fg = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    fd = ImageDraw.Draw(fg, "RGBA")

    if itype == "graph_node":
        # Crisp glowing knowledge-graph constellation inside purple gradient squircle
        hub = (cx, cy - inner_h * 0.02)
        nodes = [
            (cx - inner_w * 0.25, cy - inner_h * 0.22, 18),
            (cx + inner_w * 0.26, cy - inner_h * 0.18, 22),
            (cx + inner_w * 0.22, cy + inner_h * 0.18, 17),
            (cx - inner_w * 0.23, cy + inner_h * 0.20, 20),
            (cx + inner_w * 0.02, cy - inner_h * 0.28, 14),
        ]
        # Edges
        for nx, ny, _ in nodes:
            fd.line([hub, (nx, ny)], fill=(255, 255, 255, 195), width=8)
        fd.line([(nodes[0][0], nodes[0][1]), (nodes[4][0], nodes[4][1])], fill=(255, 255, 255, 125), width=5)
        fd.line([(nodes[1][0], nodes[1][1]), (nodes[2][0], nodes[2][1])], fill=(255, 255, 255, 125), width=5)
        # Soft glow behind hub
        glow = Image.new("RGBA", (size, size), (0, 0, 0, 0))
        gd = ImageDraw.Draw(glow, "RGBA")
        gd.ellipse((hub[0] - 48, hub[1] - 48, hub[0] + 48, hub[1] + 48), fill=(255, 255, 255, 150))
        glow = glow.filter(ImageFilter.GaussianBlur(radius=16))
        tile.alpha_composite(glow)
        # Hub & satellite dots
        for nx, ny, nr in nodes:
            fd.ellipse((nx - nr, ny - nr, nx + nr, ny + nr), fill=(255, 255, 255, 245))
        fd.ellipse((hub[0] - 32, hub[1] - 32, hub[0] + 32, hub[1] + 32), fill=(255, 255, 255, 255))
        # Crisp baseline accent
        fd.rounded_rectangle(
            [x0 + inner_w * 0.22, y1 - inner_h * 0.15, x1 - inner_w * 0.22, y1 - inner_h * 0.132],
            radius=5,
            fill=(255, 255, 255, 205),
        )
    else:
        # Authentic Apple Pages diagonal white stylus/fountain pen + baseline rule
        pen_canvas = Image.new("RGBA", (size, size), (0, 0, 0, 0))
        pd = ImageDraw.Draw(pen_canvas, "RGBA")
        # Draw pen vertically centered, then rotate -45 deg cleanly!
        pw = int(inner_w * 0.115)
        # Cap (top section)
        pd.rounded_rectangle([cx - pw * 0.5, cy - inner_h * 0.39, cx + pw * 0.5, cy - inner_h * 0.16], radius=pw * 0.45, fill=(255, 255, 255, 255))
        # Main barrel (with crisp gap below cap)
        pd.rounded_rectangle([cx - pw * 0.5, cy - inner_h * 0.125, cx + pw * 0.5, cy + inner_h * 0.22], radius=8, fill=(255, 255, 255, 255))
        # Tapered tip
        tip_poly = [
            (cx - pw * 0.48, cy + inner_h * 0.225),
            (cx + pw * 0.48, cy + inner_h * 0.225),
            (cx + pw * 0.14, cy + inner_h * 0.365),
            (cx - pw * 0.14, cy + inner_h * 0.365),
        ]
        pd.polygon(tip_poly, fill=(255, 255, 255, 248))
        # Nib point
        nib_poly = [
            (cx - pw * 0.12, cy + inner_h * 0.37),
            (cx + pw * 0.12, cy + inner_h * 0.37),
            (cx, cy + inner_h * 0.43),
        ]
        pd.polygon(nib_poly, fill=(255, 255, 255, 235))
        pen_rot = pen_canvas.rotate(-44, center=(cx, cy), resample=Image.Resampling.BICUBIC)
        fg.alpha_composite(pen_rot)

        # Crisp white horizontal line at the pen tip base
        base_y = y1 - int(inner_h * 0.18)
        fd.rounded_rectangle(
            [x0 + int(inner_w * 0.20), base_y - 4, x1 - int(inner_w * 0.19), base_y + 4],
            radius=4,
            fill=(255, 255, 255, 225),
        )

    tile.alpha_composite(fg)
    return tile


def build_scene8_card_icon(icon_type: str, color_hex: str, size: int = 320) -> Image.Image:
    """Build crisp high-DPI vector icon for Scene 8 pastel feature cards (clipped by GPU pill SDF!)."""
    itype = str(icon_type).lower()
    c = hex_to_rgb_u8(color_hex)
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(img, "RGBA")
    cx, cy = size * 0.5, size * 0.5

    if itype == "checklist":
        # Bold rounded clipboard/checklist card with crisp transparent checkmarks + lines
        m = int(size * 0.14)
        d.rounded_rectangle([m, m, size - m, size - m], radius=int(size * 0.14), fill=c + (255,))
        # Carve out 2 checkmarks + 2 horizontal bars in clean cutouts (alpha 0!)
        cut = Image.new("L", (size, size), 255)
        cd = ImageDraw.Draw(cut)
        for row_y in (int(size * 0.36), int(size * 0.66)):
            # Checkmark
            pts = [
                (int(size * 0.24), row_y),
                (int(size * 0.34), row_y + int(size * 0.095)),
                (int(size * 0.47), row_y - int(size * 0.085)),
            ]
            cd.line(pts, fill=0, width=int(size * 0.068), joint="curve")
            for px, py in pts:
                rr = int(size * 0.034)
                cd.ellipse((px - rr, py - rr, px + rr, py + rr), fill=0)
            # Horizontal bar
            bh = int(size * 0.034)
            cd.rounded_rectangle(
                [int(size * 0.55), row_y - bh, int(size * 0.77), row_y + bh],
                radius=bh,
                fill=0,
            )
        arr = np.asarray(img, dtype=np.uint8).copy()
        arr[:, :, 3] = np.minimum(arr[:, :, 3], np.asarray(cut, dtype=np.uint8))
        return Image.fromarray(arr, mode="RGBA")

    if itype == "document":
        # Slightly tilted folded-corner document with 3 crisp cutout lines
        base = Image.new("RGBA", (size, size), (0, 0, 0, 0))
        bd = ImageDraw.Draw(base, "RGBA")
        x0, y0, x1, y1 = int(size * 0.21), int(size * 0.12), int(size * 0.79), int(size * 0.90)
        fold = int(size * 0.17)
        poly = [(x0, y0), (x1 - fold, y0), (x1, y0 + fold), (x1, y1), (x0, y1)]
        bd.polygon(poly, fill=c + (255,))
        # Slightly darker top-right corner fold accent
        c_fold = _lerp_rgb(c, (255, 255, 255), 0.25)
        bd.polygon([(x1 - fold, y0), (x1, y0 + fold), (x1 - fold, y0 + fold)], fill=c_fold + (255,))
        # Cutout 3 horizontal bars
        cut = Image.new("L", (size, size), 255)
        cd = ImageDraw.Draw(cut)
        for idx, fy in enumerate((0.49, 0.62, 0.75)):
            ly = int(size * fy)
            bh = int(size * 0.032)
            rx = int(size * (0.69 if idx < 2 else 0.58))
            cd.rounded_rectangle([int(size * 0.31), ly - bh, rx, ly + bh], radius=bh, fill=0)
        arr = np.asarray(base, dtype=np.uint8).copy()
        arr[:, :, 3] = np.minimum(arr[:, :, 3], np.asarray(cut, dtype=np.uint8))
        return Image.fromarray(arr, mode="RGBA").rotate(-7, resample=Image.Resampling.BICUBIC)

    if itype == "lightbulb":
        # Bright studio lightbulb with 7 radial rays + smooth glossy inner reflection
        bcx, bcy = cx, cy + size * 0.04
        r_bulb = size * 0.195
        # Radial rays around upper-side arc
        for deg in (-155, -125, -90, -55, -25, 10, 170):
            rad = math.radians(deg)
            r0 = r_bulb * 1.40
            r1 = r_bulb * 1.88
            p0 = (bcx + math.cos(rad) * r0, bcy + math.sin(rad) * r0)
            p1 = (bcx + math.cos(rad) * r1, bcy + math.sin(rad) * r1)
            d.line([p0, p1], fill=c + (255,), width=int(size * 0.045))
            rr = int(size * 0.0225)
            d.ellipse((p0[0] - rr, p0[1] - rr, p0[0] + rr, p0[1] + rr), fill=c + (255,))
            d.ellipse((p1[0] - rr, p1[1] - rr, p1[0] + rr, p1[1] + rr), fill=c + (255,))
        # Bulb glass + neck
        d.ellipse((bcx - r_bulb, bcy - r_bulb, bcx + r_bulb, bcy + r_bulb), fill=c + (255,))
        neck_w = r_bulb * 0.54
        d.rounded_rectangle(
            [bcx - neck_w, bcy + r_bulb * 0.42, bcx + neck_w, bcy + r_bulb * 1.48],
            radius=int(size * 0.04),
            fill=c + (255,),
        )
        # Screw base bar
        d.rounded_rectangle(
            [bcx - neck_w * 0.85, bcy + r_bulb * 1.56, bcx + neck_w * 0.85, bcy + r_bulb * 1.82],
            radius=int(size * 0.03),
            fill=c + (235,),
        )
        # Soft specular highlight arc inside bulb
        c_hi = _lerp_rgb(c, (255, 255, 255), 0.42)
        d.arc(
            (bcx - r_bulb * 0.66, bcy - r_bulb * 0.66, bcx + r_bulb * 0.66, bcy + r_bulb * 0.66),
            205,
            275,
            fill=c_hi + (245,),
            width=int(size * 0.042),
        )
        return img.rotate(-6, resample=Image.Resampling.BICUBIC)

    if itype == "link_chain":
        # Two interlocking rounded chain links (diagonal 45 deg)
        base = Image.new("RGBA", (size, size), (0, 0, 0, 0))
        bd = ImageDraw.Draw(base, "RGBA")
        lw = int(size * 0.088)
        # Left-upper link
        bd.rounded_rectangle(
            [int(size * 0.14), int(size * 0.34), int(size * 0.58), int(size * 0.66)],
            radius=int(size * 0.16),
            outline=c + (255,),
            width=lw,
        )
        # Right-lower link
        bd.rounded_rectangle(
            [int(size * 0.42), int(size * 0.34), int(size * 0.86), int(size * 0.66)],
            radius=int(size * 0.16),
            outline=c + (255,),
            width=lw,
        )
        # Center bridge pill
        bd.rounded_rectangle(
            [int(size * 0.36), int(size * 0.455), int(size * 0.64), int(size * 0.545)],
            radius=int(size * 0.045),
            fill=c + (255,),
        )
        return base.rotate(-36, resample=Image.Resampling.BICUBIC)

    # graph_cluster (Obsidian Graph View icon)
    pts = [
        (size * 0.50, size * 0.46, size * 0.115),
        (size * 0.24, size * 0.30, size * 0.072),
        (size * 0.77, size * 0.28, size * 0.078),
        (size * 0.26, size * 0.72, size * 0.082),
        (size * 0.74, size * 0.74, size * 0.074),
        (size * 0.52, size * 0.84, size * 0.062),
    ]
    hub = pts[0]
    for nx, ny, _ in pts[1:]:
        d.line([(hub[0], hub[1]), (nx, ny)], fill=c + (235,), width=int(size * 0.042))
    d.line([(pts[1][0], pts[1][1]), (pts[2][0], pts[2][1])], fill=c + (170,), width=int(size * 0.028))
    d.line([(pts[3][0], pts[3][1]), (pts[5][0], pts[5][1])], fill=c + (170,), width=int(size * 0.028))
    for nx, ny, nr in pts:
        d.ellipse((nx - nr, ny - nr, nx + nr, ny + nr), fill=c + (255,))
    return img


def build_brand_logo_tile(scene9_cfg: dict[str, Any], size: int = 512) -> Image.Image:
    """Build Scene 9 glossy raised white squircle tile with procedural brand logo (Notion / Obsidian / custom)."""
    tile_bg = scene9_cfg.get("tile_bg_hex", "#F4F4F6")
    primary_hex = scene9_cfg.get("logo_primary_hex", "#101012")
    secondary_hex = scene9_cfg.get("logo_secondary_hex", "#FFFFFF")
    logo_type = str(scene9_cfg.get("logo_type", "notion_cube")).lower()
    custom_path = scene9_cfg.get("logo_image_path_resolved") or scene9_cfg.get("logo_image_path")

    pad = 58
    top_rgb = hex_to_rgb_u8(tile_bg)
    top_hex = "#{:02X}{:02X}{:02X}".format(*_lerp_rgb(top_rgb, (255, 255, 255), 0.35))
    bot_hex = "#{:02X}{:02X}{:02X}".format(*_lerp_rgb(top_rgb, (215, 215, 224), 0.35))
    tile, mask, (x0, y0, x1, y1) = make_squircle_base(
        size=size,
        pad=pad,
        top_hex=top_hex,
        bot_hex=bot_hex,
        shadow_alpha=54,
        shadow_offset_y=14,
        shadow_blur=20,
        bevel=True,
    )

    inner_w = x1 - x0
    cx = size * 0.5
    cy = size * 0.5

    if custom_path and Path(custom_path).exists():
        ext = Image.open(custom_path).convert("RGBA")
        target = int(inner_w * 0.62)
        ext.thumbnail((target, target), Image.Resampling.LANCZOS)
        tile.alpha_composite(ext, (int(cx - ext.width * 0.5), int(cy - ext.height * 0.5)))
        return tile

    fg = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(fg, "RGBA")

    if logo_type == "obsidian_crystal":
        # Multi-faceted 3D Obsidian gemstone crystal (authentic faceted geometry, vivid violet palette)
        c1 = hex_to_rgb_u8(primary_hex)
        c2 = hex_to_rgb_u8(secondary_hex)
        c_hi = _lerp_rgb(c2, (255, 255, 255), 0.35)
        c_mid = c1
        c_deep = _lerp_rgb(c1, (16, 8, 36), 0.45)
        c_dark = _lerp_rgb(c1, (10, 4, 24), 0.68)
        c_glow = _lerp_rgb(c1, c2, 0.55)

        s = inner_w * 0.355
        # 7 key crystal vertices
        p_top = (cx + s * 0.14, cy - s * 1.00)
        p_ul = (cx - s * 0.64, cy - s * 0.42)
        p_ml = (cx - s * 0.74, cy + s * 0.24)
        p_bot = (cx + s * 0.18, cy + s * 0.98)
        p_mr = (cx + s * 0.78, cy + s * 0.38)
        p_ur = (cx + s * 0.66, cy - s * 0.32)
        p_c1 = (cx - s * 0.04, cy - s * 0.18)
        p_c2 = (cx + s * 0.16, cy + s * 0.22)

        # Draw 7 facets with distinct lighting values
        d.polygon([p_top, p_ul, p_c1], fill=c_hi + (255,))
        d.polygon([p_top, p_c1, p_ur], fill=c_glow + (255,))
        d.polygon([p_ul, p_ml, p_c1], fill=c_mid + (255,))
        d.polygon([p_ml, p_bot, p_c2, p_c1], fill=c_dark + (255,))
        d.polygon([p_c1, p_ur, p_mr, p_c2], fill=c_mid + (255,))
        d.polygon([p_c2, p_mr, p_bot], fill=c_deep + (255,))
        # Crisp bright specular ridge lines
        d.line([p_top, p_c1, p_c2, p_bot], fill=(255, 255, 255, 165), width=4)
        d.line([p_ul, p_c1, p_ur], fill=(255, 255, 255, 140), width=3)
        d.line([p_c2, p_mr], fill=(255, 255, 255, 95), width=3)
    elif logo_type == "monogram":
        # Clean studio geometric rounded badge with bold centered brand monogram letter(s)
        c1 = hex_to_rgb_u8(primary_hex)
        c2 = hex_to_rgb_u8(secondary_hex)
        r_badge = int(inner_w * 0.34)
        bx0, by0 = int(cx - r_badge), int(cy - r_badge)
        bx1, by1 = int(cx + r_badge), int(cy + r_badge)
        d.rounded_rectangle([bx0, by0, bx1, by1], radius=int(r_badge * 0.48), fill=c1 + (255,))
        d.rounded_rectangle([bx0 + 4, by0 + 4, bx1 - 4, by1 - 4], radius=int(r_badge * 0.44), outline=(255, 255, 255, 70), width=4)
        glyph = str(scene9_cfg.get("logo_text", "G"))[:2].upper()
        fnt = load_font(int(r_badge * (1.15 if len(glyph) == 1 else 0.86)), weight="bold", family="grotesk")
        bbox = d.textbbox((0, 0), glyph, font=fnt)
        gw, gh = bbox[2] - bbox[0], bbox[3] - bbox[1]
        d.text((cx - gw * 0.5 - bbox[0], cy - gh * 0.5 - bbox[1]), glyph, fill=c2 + (255,), font=fnt)
    else:
        # Procedural 3D tilted cube + bold serif monogram 3D tilted cube + bold serif 'N'
        ink = hex_to_rgb_u8(primary_hex)
        paper = hex_to_rgb_u8(secondary_hex)
        s = inner_w * 0.305
        # Tilted cube outer silhouette
        p_tl_back = (cx - s * 1.02, cy - s * 0.80)
        p_tr_back = (cx + s * 0.68, cy - s * 0.96)
        p_tr_front = (cx + s * 1.04, cy - s * 0.66)
        p_tl_front = (cx - s * 0.68, cy - s * 0.50)
        p_bl_front = (cx - s * 0.64, cy + s * 0.96)
        p_br_front = (cx + s * 1.02, cy + s * 0.82)
        p_bl_back = (cx - s * 0.98, cy + s * 0.58)

        # Solid ink outer body (gives crisp bold border & solid left 3D face)
        outer_poly = [p_tl_back, p_tr_back, p_tr_front, p_br_front, p_bl_front, p_bl_back]
        d.polygon(outer_poly, fill=ink + (255,))
        # Round outer corners smoothly with bold stroke
        d.line(outer_poly + [outer_poly[0]], fill=ink + (255,), width=14, joint="curve")

        # Top angled white face
        top_inset = [
            (cx - s * 0.82, cy - s * 0.72),
            (cx + s * 0.58, cy - s * 0.85),
            (cx + s * 0.84, cy - s * 0.64),
            (cx - s * 0.58, cy - s * 0.52),
        ]
        d.polygon(top_inset, fill=paper + (255,))

        # Front white face
        front_inset = [
            (cx - s * 0.52, cy - s * 0.38),
            (cx + s * 0.86, cy - s * 0.49),
            (cx + s * 0.85, cy + s * 0.67),
            (cx - s * 0.49, cy + s * 0.79),
        ]
        d.polygon(front_inset, fill=paper + (255,))

        # Bold serif 'N' rendered crisp at high-res and slightly tilted to match cube plane
        n_layer = Image.new("RGBA", (size, size), (0, 0, 0, 0))
        nd = ImageDraw.Draw(n_layer, "RGBA")
        f_n = load_font(int(s * 1.18), weight="bold", family="serif")
        nb = nd.textbbox((0, 0), "N", font=f_n)
        nw = nb[2] - nb[0]
        nh = nb[3] - nb[1]
        nd.text((cx + s * 0.18 - nw * 0.5 - nb[0], cy + s * 0.16 - nh * 0.5 - nb[1]), "N", font=f_n, fill=ink + (255,))
        n_layer = n_layer.rotate(4.5, center=(cx + s * 0.18, cy + s * 0.16), resample=Image.Resampling.BICUBIC)
        fg.alpha_composite(n_layer)

    tile.alpha_composite(fg)
    return tile
