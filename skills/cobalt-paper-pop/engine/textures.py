# [Modified by Gemini - 2026-12-04] Supersampled texture synthesis (3D Spotify lyrics card, SDF-outlined condensed display, calligraphy script & full-bleed cover Polaroids)
"""High-resolution supersampled texture synthesis for Cobalt Paper-Pop GPU engine."""

from __future__ import annotations

import math
import os
from dataclasses import dataclass
from typing import Dict, List, Optional, Tuple

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageOps

from fonts import load_truetype
from motion import hex_to_rgb255


@dataclass
class TextureAsset:
    """CPU-side RGBA uint8 premultiplied image ready for GPU upload."""
    rgba: np.ndarray  # shape (H, W, 4), uint8, straight or premultiplied (we store straight and premultiply cleanly)
    width: int
    height: int
    meta: Dict[str, float]


def _pil_to_rgba(im: Image.Image) -> np.ndarray:
    if im.mode != "RGBA":
        im = im.convert("RGBA")
    return np.asarray(im, dtype=np.uint8)


def _draw_5point_star_outline(draw: ImageDraw.ImageDraw, cx: float, cy: float, r_out: float, r_in: float, color, width: int = 5):
    pts = []
    for i in range(10):
        ang = -math.pi * 0.5 + i * math.pi / 5.0
        r = r_out if (i % 2 == 0) else r_in
        pts.append((cx + r * math.cos(ang), cy + r * math.sin(ang)))
    pts.append(pts[0])
    draw.line(pts, fill=color, width=width, joint="curve")


def build_spotify_card_texture(
    header_title: str,
    header_artist: str,
    lines: List[str],
    active_line_index: int,
    palette: Dict[str, str],
) -> TextureAsset:
    """Build a super-wide high-res Spotify lyrics card texture (3200 x 2400) for 3D perspective pan/pitch."""
    W, H = 3200, 2400
    c_top = np.array(hex_to_rgb255(palette.get("cobalt_light", "#717CE7")), dtype=np.float32)
    c_mid = np.array(hex_to_rgb255(palette.get("cobalt_primary", "#4956E2")), dtype=np.float32)
    c_bot = np.array(hex_to_rgb255(palette.get("cobalt_deep", "#3240D7")), dtype=np.float32)
    c_charcoal = hex_to_rgb255(palette.get("charcoal_dark", "#24252E"))
    c_white = hex_to_rgb255(palette.get("white", "#FFFFFF"))

    # Smooth vertical cobalt gradient + upper-left subtle studio lift (matching h02/h03)
    y_norm = np.linspace(0.0, 1.0, H, dtype=np.float32)[:, None]
    x_norm = np.linspace(0.0, 1.0, W, dtype=np.float32)[None, :]
    t1 = np.clip(y_norm * 2.0, 0.0, 1.0)
    t2 = np.clip((y_norm - 0.5) * 2.0, 0.0, 1.0)
    top_to_mid = c_top[None, None, :] * (1.0 - t1[:, :, None]) + c_mid[None, None, :] * t1[:, :, None]
    grad = np.where(
        y_norm[:, :, None] < 0.5,
        top_to_mid,
        c_mid[None, None, :] * (1.0 - t2[:, :, None]) + c_bot[None, None, :] * t2[:, :, None],
    )
    # Soft radial highlight in upper-left quadrant
    dist_hl = np.sqrt(((x_norm - 0.28) * 1.15) ** 2 + ((y_norm - 0.24) * 1.1) ** 2)
    hl = np.clip(1.0 - dist_hl / 0.72, 0.0, 1.0) ** 2.0
    grad = np.clip(grad + hl[:, :, None] * np.array([22.0, 24.0, 28.0], dtype=np.float32), 0.0, 255.0)

    rgba = np.empty((H, W, 4), dtype=np.uint8)
    rgba[..., :3] = grad.astype(np.uint8)
    rgba[..., 3] = 255

    img = Image.fromarray(rgba, mode="RGBA")
    overlay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)

    cx = W * 0.5
    header_y = int(H * 0.255)

    # Left circular chevron button (soft warm-gray translucent pill)
    btn_x = int(cx - 520)
    btn_y = header_y + 16
    btn_r = 72
    draw.ellipse(
        [btn_x - btn_r, btn_y - btn_r, btn_x + btn_r, btn_y + btn_r],
        fill=(158, 156, 150, 155),
    )
    # Downward chevron 'v'
    chev_pts = [
        (btn_x - 28, btn_y - 14),
        (btn_x, btn_y + 19),
        (btn_x + 28, btn_y - 14),
    ]
    draw.line(chev_pts, fill=(64, 66, 74, 238), width=13, joint="curve")

    # Right 5-point star outline icon
    star_x = int(cx + 520)
    star_y = header_y + 16
    _draw_5point_star_outline(draw, star_x, star_y, 44.0, 19.0, color=(205, 212, 250, 150), width=7)

    # Header Title (Bold White) & Artist (Regular Lavender-White)
    f_title = load_truetype("sans_bold", 78)
    f_artist = load_truetype("sans_regular", 66)
    tb = draw.textbbox((0, 0), header_title, font=f_title)
    tw = tb[2] - tb[0]
    draw.text((cx - tw * 0.5, header_y - 54), header_title, font=f_title, fill=(*c_white, 248))

    ab = draw.textbbox((0, 0), header_artist, font=f_artist)
    aw = ab[2] - ab[0]
    draw.text((cx - aw * 0.5, header_y + 36), header_artist, font=f_artist, fill=(228, 233, 255, 208))

    # Lyric lines — single horizontal lines centered, bold Spotify sans
    n_lines = max(1, len(lines))
    # Auto-size font so longest line fits cleanly inside 2920px while keeping bold heroic Ref #6 scale
    base_sz = 162
    probe_font = load_truetype("sans_bold", base_sz)
    max_w = 1
    for ln in lines:
        bb = draw.textbbox((0, 0), ln, font=probe_font)
        max_w = max(max_w, bb[2] - bb[0])
    if max_w > 2920:
        base_sz = max(86, int(base_sz * (2920.0 / max_w)))
    f_lyric = load_truetype("sans_bold", base_sz)

    # Layout lines vertically in the central band (tighter vertical rhythm matching h03/spotify_4lines_check)
    y_start = int(H * 0.445)
    line_step = int(base_sz * 1.28)

    # Subtle bloom layer for active white line
    glow_layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gdraw = ImageDraw.Draw(glow_layer)

    active_y_norm = 0.45
    for i, ln in enumerate(lines):
        bb = draw.textbbox((0, 0), ln, font=f_lyric)
        lw = bb[2] - bb[0]
        lh = bb[3] - bb[1]
        lx = cx - lw * 0.5 - bb[0]
        ly = y_start + i * line_step - bb[1]
        if i == active_line_index:
            active_y_norm = (y_start + i * line_step + lh * 0.5) / float(H)
            gdraw.text((lx, ly), ln, font=f_lyric, fill=(255, 255, 255, 110))
            draw.text((lx, ly), ln, font=f_lyric, fill=(*c_white, 255))
        else:
            # Dark charcoal lyric lines (slightly deeper on lower lines for rich contrast)
            draw.text((lx, ly), ln, font=f_lyric, fill=(*c_charcoal, 246))

    glow_layer = glow_layer.filter(ImageFilter.GaussianBlur(radius=9.0))
    img = Image.alpha_composite(img, glow_layer)
    img = Image.alpha_composite(img, overlay)

    return TextureAsset(
        rgba=_pil_to_rgba(img),
        width=W,
        height=H,
        meta={
            "active_y_norm": active_y_norm,
            "header_y_norm": header_y / float(H),
            "n_lines": float(n_lines),
        },
    )


def _render_condensed_mask(
    text: str,
    target_cap_h: int,
    condense_x: float = 0.78,
    tracking_em: float = -0.025,
    pad: int = 36,
) -> Tuple[np.ndarray, int, int]:
    """Render ultra-condensed ALL CAPS display text to a crisp anti-aliased float32 alpha mask [0..1]."""
    text_u = text.upper() if text else " "
    # Supersample 2x for crisp LANCZOS horizontal condensation
    ss = 2
    font_sz = int(round(target_cap_h * ss * 1.24))
    font = load_truetype("display", font_sz)

    # Measure reference cap height using 'H'
    probe = Image.new("L", (64, 64), 0)
    pdraw = ImageDraw.Draw(probe)
    h_box = pdraw.textbbox((0, 0), "H", font=font)
    raw_cap_h = max(1, h_box[3] - h_box[1])
    # Re-scale font_sz to exact cap height
    font_sz = max(16, int(round(font_sz * (target_cap_h * ss / float(raw_cap_h)))))
    font = load_truetype("display", font_sz)
    h_box = pdraw.textbbox((0, 0), "H", font=font)
    cap_top = h_box[1]
    cap_bot = h_box[3]

    # Manual character placement for tight editorial tracking
    track_px = font_sz * tracking_em
    advances = []
    total_w = 0.0
    for ch in text_u:
        if ch == " ":
            adv = font_sz * 0.28
        else:
            adv = float(font.getlength(ch)) + track_px
        advances.append(adv)
        total_w += adv

    raw_w = max(16, int(math.ceil(total_w)) + pad * ss * 2)
    raw_h = max(16, int(math.ceil((cap_bot - cap_top))) + pad * ss * 2)
    canvas = Image.new("L", (raw_w, raw_h), 0)
    cdraw = ImageDraw.Draw(canvas)

    cur_x = float(pad * ss)
    base_y = float(pad * ss - cap_top)
    for ch, adv in zip(text_u, advances):
        if ch != " ":
            cdraw.text((cur_x, base_y), ch, font=font, fill=255)
        cur_x += adv

    # Horizontal condensation + downscale 2x with LANCZOS
    out_w = max(8, int(round((raw_w / float(ss)) * condense_x)))
    out_h = max(8, int(round(raw_h / float(ss))))
    condensed = canvas.resize((out_w, out_h), Image.Resampling.LANCZOS)
    mask = np.asarray(condensed, dtype=np.float32) / 255.0

    # Trim horizontal excess while keeping fixed vertical cap box
    cols = np.where(mask.max(axis=0) > 0.02)[0]
    if len(cols) > 0:
        x0 = max(0, int(cols[0]) - pad // 2)
        x1 = min(out_w, int(cols[-1]) + pad // 2 + 1)
        mask = mask[:, x0:x1]
    return mask, mask.shape[1], mask.shape[0]


def build_display_word_texture(
    text: str,
    cap_h: int,
    fill_rgb: Optional[Tuple[int, int, int]] = None,
    outline_rgb: Optional[Tuple[int, int, int]] = None,
    outline_px: float = 0.0,
    condense_x: float = 0.78,
    tracking_em: float = -0.025,
    shadow_alpha: float = 0.0,
    shadow_offset: Tuple[int, int] = (4, 5),
    shadow_blur: float = 4.0,
) -> TextureAsset:
    """Build crisp solid and/or SDF-uniform-outline ultra-condensed ALL CAPS display text texture."""
    pad = max(24, int(outline_px * 2 + shadow_blur * 2 + 16))
    mask, W, H = _render_condensed_mask(
        text=text,
        target_cap_h=cap_h,
        condense_x=condense_x,
        tracking_em=tracking_em,
        pad=pad,
    )

    out = np.zeros((H, W, 4), dtype=np.float32)

    # Optional subtle drop shadow underneath
    if shadow_alpha > 0.001:
        sh = np.roll(mask, shift=shadow_offset[1], axis=0)
        sh = np.roll(sh, shift=shadow_offset[0], axis=1)
        if shadow_blur > 0.5:
            k = max(3, int(round(shadow_blur * 2)) | 1)
            sh = cv2.GaussianBlur(sh, (k, k), shadow_blur)
        sa = np.clip(sh * shadow_alpha, 0.0, 1.0)
        out[..., 0] = 18.0
        out[..., 1] = 20.0
        out[..., 2] = 32.0
        out[..., 3] = sa

    # Solid fill
    if fill_rgb is not None:
        a = np.clip(mask, 0.0, 1.0)
        fr, fg, fb = [float(c) for c in fill_rgb]
        # Alpha-over onto out
        inv_a = 1.0 - a
        new_a = a + out[..., 3] * inv_a
        safe_a = np.maximum(new_a, 1e-6)
        out[..., 0] = (fr * a + out[..., 0] * out[..., 3] * inv_a) / safe_a
        out[..., 1] = (fg * a + out[..., 1] * out[..., 3] * inv_a) / safe_a
        out[..., 2] = (fb * a + out[..., 2] * out[..., 3] * inv_a) / safe_a
        out[..., 3] = new_a

    # Uniform SDF vector outline (perfect uniform stroke width even after horizontal condensation!)
    if outline_rgb is not None and outline_px > 0.25:
        bin_in = (mask >= 0.5).astype(np.uint8)
        bin_out = (1 - bin_in).astype(np.uint8)
        dist_in = cv2.distanceTransform(bin_in, cv2.DIST_L2, 5)
        dist_out = cv2.distanceTransform(bin_out, cv2.DIST_L2, 5)
        # Signed distance: negative inside, positive outside
        sdf = dist_out - dist_in
        # Refine near zero-crossing using anti-aliased alpha
        sdf = np.where((mask > 0.05) & (mask < 0.95), 0.5 - mask, sdf)

        # Stroke band centered slightly inside-to-outside for razor sharpness
        half_w = outline_px * 0.5
        if fill_rgb is None:
            # Pure hollow outline: band in [-outline_px*0.75, +outline_px*0.25]
            d_band = np.abs(sdf + outline_px * 0.25) - half_w
        else:
            # Thin crisp outer rim around solid letter (matches AWALNYA subtle white rim)
            d_band = np.abs(sdf - half_w * 0.6) - half_w
        stroke_a = np.clip(0.5 - d_band, 0.0, 1.0)

        or_, og, ob = [float(c) for c in outline_rgb]
        inv_sa = 1.0 - stroke_a
        new_a = stroke_a + out[..., 3] * inv_sa
        safe_a = np.maximum(new_a, 1e-6)
        out[..., 0] = (or_ * stroke_a + out[..., 0] * out[..., 3] * inv_sa) / safe_a
        out[..., 1] = (og * stroke_a + out[..., 1] * out[..., 3] * inv_sa) / safe_a
        out[..., 2] = (ob * stroke_a + out[..., 2] * out[..., 3] * inv_sa) / safe_a
        out[..., 3] = new_a

    rgba = np.zeros((H, W, 4), dtype=np.uint8)
    rgba[..., :3] = np.clip(np.round(out[..., :3]), 0, 255).astype(np.uint8)
    rgba[..., 3] = np.clip(np.round(out[..., 3] * 255.0), 0, 255).astype(np.uint8)

    # Measure exact ink bounding box (use min/max — np.where sorts by row, not column!)
    ys, xs = np.where(rgba[..., 3] > 20)
    if len(xs) > 0 and len(ys) > 0:
        x_min, x_max = int(xs.min()), int(xs.max())
        y_min, y_max = int(ys.min()), int(ys.max())
        ink_w = float(x_max - x_min + 1)
        ink_h = float(y_max - y_min + 1)
    else:
        x_min, y_min, ink_w, ink_h = 0, 0, float(W), float(H)
    return TextureAsset(
        rgba=rgba,
        width=W,
        height=H,
        meta={
            "ink_w": ink_w,
            "ink_h": ink_h,
            "cap_h": float(cap_h),
            "ink_x0": float(x_min),
            "ink_y0": float(y_min),
        },
    )


def build_word_letter_sprites(
    word: str,
    cap_h: int,
    fill_rgb: Tuple[int, int, int],
    outline_rgb: Optional[Tuple[int, int, int]] = None,
    outline_px: float = 0.0,
    condense_x: float = 0.78,
    tracking_em: float = -0.025,
) -> Tuple[List[Dict[str, object]], float, float]:
    """Build per-character solid & outline textures + exact horizontal layout offsets for per-letter pop/flicker."""
    word_u = word.upper() if word else " "
    ss = 2
    font_sz = int(round(cap_h * ss * 1.24))
    font = load_truetype("display", font_sz)
    probe = Image.new("L", (64, 64), 0)
    pdraw = ImageDraw.Draw(probe)
    h_box = pdraw.textbbox((0, 0), "H", font=font)
    raw_cap_h = max(1, h_box[3] - h_box[1])
    font_sz = max(16, int(round(font_sz * (cap_h * ss / float(raw_cap_h)))))
    font = load_truetype("display", font_sz)

    track_px = font_sz * tracking_em
    advances: List[float] = []
    for ch in word_u:
        if ch == " ":
            advances.append((font_sz * 0.28 / ss) * condense_x)
        else:
            advances.append(((float(font.getlength(ch)) + track_px) / ss) * condense_x)

    total_w = sum(advances)
    sprites: List[Dict[str, object]] = []
    cur_x = -total_w * 0.5
    for idx, (ch, adv) in enumerate(zip(word_u, advances)):
        cx = cur_x + adv * 0.5
        if ch != " ":
            solid_tex = build_display_word_texture(
                ch,
                cap_h=cap_h,
                fill_rgb=fill_rgb,
                outline_rgb=(255, 255, 255) if (outline_rgb is not None and outline_px > 0) else None,
                outline_px=1.6 if (outline_rgb is not None and outline_px > 0) else 0.0,
                condense_x=condense_x,
                tracking_em=0.0,
                shadow_alpha=0.14,
                shadow_offset=(2, 3),
                shadow_blur=2.5,
            )
            outline_tex = None
            if outline_rgb is not None and outline_px > 0.25:
                outline_tex = build_display_word_texture(
                    ch,
                    cap_h=cap_h,
                    fill_rgb=None,
                    outline_rgb=outline_rgb,
                    outline_px=outline_px,
                    condense_x=condense_x,
                    tracking_em=0.0,
                )
            sprites.append({
                "index": idx,
                "char": ch,
                "cx": cx,
                "advance": adv,
                "solid": solid_tex,
                "outline": outline_tex,
            })
        cur_x += adv

    return sprites, total_w, float(cap_h)


def build_script_texture(
    text: str,
    height_px: int,
    role: str = "script",
    color_rgb: Tuple[int, int, int] = (255, 255, 255),
    stroke_rgb: Optional[Tuple[int, int, int]] = None,
    stroke_px: float = 0.0,
    italic_shear: float = 0.06,
    shadow_alpha: float = 0.28,
) -> TextureAsset:
    """Build calligraphic lowercase brush-script overlay texture with crisp optional stroke & drop shadow."""
    txt = text.strip() if text else " "
    font_sz = max(28, int(round(height_px * 1.25)))
    font = load_truetype(role, font_sz)

    probe = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    pdraw = ImageDraw.Draw(probe)
    bb = pdraw.textbbox((0, 0), txt, font=font)
    tw = max(24, bb[2] - bb[0])
    th = max(24, bb[3] - bb[1])

    # Generous padding on all sides so sweeping cursive ascenders/descenders/slants never clip!
    pad = max(96, int(stroke_px * 4 + th * 0.45))
    shear_extra = int(abs(italic_shear) * th) + 64
    W = tw + pad * 2 + shear_extra
    H = th + pad * 2

    mask_im = Image.new("L", (W, H), 0)
    mdraw = ImageDraw.Draw(mask_im)
    mdraw.text((pad + shear_extra // 2 - bb[0], pad - bb[1]), txt, font=font, fill=255)

    # Gentle calligraphic slant (keep small since BRUSHSCI/segoesc are already italic!)
    if abs(italic_shear) > 1e-3:
        mask_im = mask_im.transform(
            (W, H),
            Image.Transform.AFFINE,
            (1.0, italic_shear, -italic_shear * H * 0.5, 0.0, 1.0, 0.0),
            resample=Image.Resampling.BICUBIC,
        )

    mask = np.asarray(mask_im, dtype=np.float32) / 255.0
    out = np.zeros((H, W, 4), dtype=np.float32)

    # Shadow
    if shadow_alpha > 0.001:
        sh = np.roll(mask, shift=5, axis=0)
        sh = np.roll(sh, shift=4, axis=1)
        sh = cv2.GaussianBlur(sh, (9, 9), 3.0)
        out[..., 0] = 22.0
        out[..., 1] = 24.0
        out[..., 2] = 42.0
        out[..., 3] = np.clip(sh * shadow_alpha, 0.0, 1.0)

    # Optional crisp dark outline behind white calligraphy (matches h05 'ku')
    if stroke_rgb is not None and stroke_px > 0.3:
        bin_out = (mask < 0.45).astype(np.uint8)
        dist_out = cv2.distanceTransform(bin_out, cv2.DIST_L2, 5)
        st_a = np.clip(1.0 - (dist_out - stroke_px), 0.0, 1.0)
        sr, sg, sb = [float(c) for c in stroke_rgb]
        inv_s = 1.0 - st_a
        new_a = st_a + out[..., 3] * inv_s
        safe = np.maximum(new_a, 1e-6)
        out[..., 0] = (sr * st_a + out[..., 0] * out[..., 3] * inv_s) / safe
        out[..., 1] = (sg * st_a + out[..., 1] * out[..., 3] * inv_s) / safe
        out[..., 2] = (sb * st_a + out[..., 2] * out[..., 3] * inv_s) / safe
        out[..., 3] = new_a

    # Main white script fill
    a = np.clip(mask, 0.0, 1.0)
    fr, fg, fb = [float(c) for c in color_rgb]
    inv_a = 1.0 - a
    new_a = a + out[..., 3] * inv_a
    safe = np.maximum(new_a, 1e-6)
    out[..., 0] = (fr * a + out[..., 0] * out[..., 3] * inv_a) / safe
    out[..., 1] = (fg * a + out[..., 1] * out[..., 3] * inv_a) / safe
    out[..., 2] = (fb * a + out[..., 2] * out[..., 3] * inv_a) / safe
    out[..., 3] = new_a

    rgba = np.zeros((H, W, 4), dtype=np.uint8)
    rgba[..., :3] = np.clip(np.round(out[..., :3]), 0, 255).astype(np.uint8)
    rgba[..., 3] = np.clip(np.round(out[..., 3] * 255.0), 0, 255).astype(np.uint8)

    # Crop tightly around true min/max ink bounds (never xs[0]/xs[-1]!)
    ys, xs = np.where(rgba[..., 3] > 8)
    if len(xs) > 0 and len(ys) > 0:
        x0 = max(0, int(xs.min()) - 14)
        x1 = min(W, int(xs.max()) + 15)
        y0 = max(0, int(ys.min()) - 14)
        y1 = min(H, int(ys.max()) + 15)
        rgba = np.ascontiguousarray(rgba[y0:y1, x0:x1])
        H, W = rgba.shape[:2]

    return TextureAsset(rgba=rgba, width=W, height=H, meta={"height_px": float(height_px)})


def _cover_crop_image(im: Image.Image, target_w: int, target_h: int, y_bias: float = 0.22) -> Image.Image:
    """100% full-bleed aspect-ratio-preserving cover crop (portrait upper-center framing)."""
    im = ImageOps.exif_transpose(im).convert("RGB")
    sw, sh = im.size
    src_ar = sw / max(sh, 1)
    dst_ar = target_w / max(target_h, 1)
    if src_ar > dst_ar:
        # Source wider -> crop horizontally centered
        new_w = int(round(sh * dst_ar))
        x0 = max(0, (sw - new_w) // 2)
        im = im.crop((x0, 0, x0 + new_w, sh))
    else:
        # Source taller (portrait) -> crop vertically with upper-center bias so faces stay centered-high
        new_h = int(round(sw / dst_ar))
        extra = max(0, sh - new_h)
        y0 = int(round(extra * y_bias))
        im = im.crop((0, y0, sw, y0 + new_h))
    return im.resize((target_w, target_h), Image.Resampling.LANCZOS)


def _procedural_fallback_poster(w: int, h: int, label: str, palette: Dict[str, str]) -> Image.Image:
    """Crisp Y2K Cobalt-and-Paper editorial fallback graphic when photo mode has media_path=None."""
    c_light = np.array(hex_to_rgb255(palette.get("cobalt_light", "#717CE7")), dtype=np.float32)
    c_deep = np.array(hex_to_rgb255(palette.get("cobalt_deep", "#3240D7")), dtype=np.float32)
    yy = np.linspace(0.0, 1.0, h, dtype=np.float32)[:, None]
    xx = np.linspace(0.0, 1.0, w, dtype=np.float32)[None, :]
    mix = np.clip(0.55 * yy + 0.45 * xx, 0.0, 1.0)[:, :, None]
    rgb = (c_light[None, None, :] * (1.0 - mix) + c_deep[None, None, :] * mix).astype(np.uint8)
    im = Image.fromarray(rgb, mode="RGB")
    draw = ImageDraw.Draw(im)

    # Clean architectural concentric rings + crosshairs + central 4-point astroid star
    cx, cy = w * 0.5, h * 0.48
    for r in (int(w * 0.42), int(w * 0.30), int(w * 0.18)):
        draw.ellipse([cx - r, cy - r, cx + r, cy + r], outline=(255, 255, 255), width=3)

    # 4-point concave astroid polygon
    star_pts = []
    r_tip = w * 0.24
    r_mid = w * 0.065
    for k in range(8):
        ang = k * math.pi * 0.25
        rad = r_tip if (k % 2 == 0) else r_mid
        star_pts.append((cx + rad * math.cos(ang), cy + rad * math.sin(ang)))
    draw.polygon(star_pts, fill=(255, 255, 255))

    # Subtle editorial corner ticks
    m = 36
    draw.line([(m, m + 36), (m, m), (m + 36, m)], fill=(235, 240, 255), width=4)
    draw.line([(w - m - 36, h - m), (w - m, h - m), (w - m, h - m - 36)], fill=(235, 240, 255), width=4)

    f_sub = load_truetype("sans_bold", 34)
    tag = (label or "POSTER").upper()[:12]
    tb = draw.textbbox((0, 0), tag, font=f_sub)
    draw.text((cx - (tb[2] - tb[0]) * 0.5, h - 92), tag, font=f_sub, fill=(245, 248, 255))
    return im


def build_polaroid_card_texture(
    mode: str,
    media_path: Optional[str],
    label: str,
    palette: Dict[str, str],
) -> TextureAsset:
    """Build a crisp high-res Polaroid frame + photo/reference_slot texture (1024 x 1200 RGBA)."""
    W, H = 1024, 1200
    c_frame = np.array(hex_to_rgb255(palette.get("polaroid_frame", "#E5E8EE")), dtype=np.float32)
    c_border = hex_to_rgb255(palette.get("polaroid_border", "#4A4C54"))
    c_slot = hex_to_rgb255(palette.get("polaroid_slot_bg", "#3A3A3A"))

    # Subtle paper sheen across Polaroid frame
    yy = np.linspace(0.0, 1.0, H, dtype=np.float32)[:, None]
    xx = np.linspace(0.0, 1.0, W, dtype=np.float32)[None, :]
    sheen = (0.5 - 0.5 * yy) * 8.0 + (0.5 - 0.5 * xx) * 5.0
    bg_rgb = np.clip(c_frame[None, None, :] + sheen[:, :, None], 0, 255).astype(np.uint8)
    frame = Image.fromarray(bg_rgb, mode="RGB").convert("RGBA")
    draw = ImageDraw.Draw(frame)

    # Inner photo window coordinates (thin top/sides, thick Polaroid chin at bottom)
    pad_side = 60
    pad_top = 60
    win_w = W - pad_side * 2       # 904
    win_h = 886                    # nearly square 1.02:1 -> bottom chin = 254px
    x0, y0 = pad_side, pad_top
    x1, y1 = x0 + win_w, y0 + win_h

    if mode == "reference_slot":
        # Exact reference template slot: matte dark charcoal + crisp white '?'
        slot = Image.new("RGB", (win_w, win_h), c_slot)
        sdraw = ImageDraw.Draw(slot)
        # Very subtle tonal gradient on dark slot (matches h06/h07)
        arr = np.asarray(slot, dtype=np.float32)
        gy = np.linspace(1.04, 0.94, win_h, dtype=np.float32)[:, None, None]
        slot = Image.fromarray(np.clip(arr * gy, 0, 255).astype(np.uint8), mode="RGB")
        sdraw = ImageDraw.Draw(slot)
        f_q = load_truetype("sans_bold", 210)
        qb = sdraw.textbbox((0, 0), "?", font=f_q)
        qw, qh = qb[2] - qb[0], qb[3] - qb[1]
        sdraw.text(
            ((win_w - qw) * 0.5 - qb[0], (win_h - qh) * 0.5 - qb[1]),
            "?",
            font=f_q,
            fill=(252, 253, 255),
        )
        frame.paste(slot.convert("RGBA"), (x0, y0))
    else:
        # Real photo full-bleed cover crop, or crisp cobalt graphic fallback
        photo_img: Optional[Image.Image] = None
        if media_path and os.path.isfile(media_path):
            try:
                with Image.open(media_path) as src:
                    photo_img = _cover_crop_image(src, win_w, win_h, y_bias=0.20)
            except Exception:
                photo_img = None
        if photo_img is None:
            photo_img = _procedural_fallback_poster(win_w, win_h, label, palette)
        frame.paste(photo_img.convert("RGBA"), (x0, y0))

    # Crisp inner photo bezel & outer Polaroid hairline border (#4A4C54)
    draw.rectangle([x0, y0, x1, y1], outline=(*c_border, 170), width=2)
    draw.rectangle([1, 1, W - 2, H - 2], outline=(*c_border, 235), width=4)

    return TextureAsset(
        rgba=_pil_to_rgba(frame),
        width=W,
        height=H,
        meta={"aspect": W / float(H)},
    )
