# [Modified by Gemini - 2026-12-05] High-DPI procedural UI generators: 6 Scene-4 web mockup cards, Scene-7 smartphone OS screen, and 5 orbiting app icons
from __future__ import annotations

import math
from typing import Any

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from schema import hex_to_rgb_u8
from typography import draw_tracked_text, load_font, measure_tracked_text


def _lerp_rgb(c0: tuple[int, int, int], c1: tuple[int, int, int], u: float) -> tuple[int, int, int]:
    u = max(0.0, min(1.0, float(u)))
    return (
        int(round(c0[0] + (c1[0] - c0[0]) * u)),
        int(round(c0[1] + (c1[1] - c0[1]) * u)),
        int(round(c0[2] + (c1[2] - c0[2]) * u)),
    )


def _rounded_mask(w: int, h: int, r: int) -> Image.Image:
    ss = 2
    m = Image.new("L", (w * ss, h * ss), 0)
    d = ImageDraw.Draw(m)
    d.rounded_rectangle([0, 0, w * ss - 1, h * ss - 1], radius=r * ss, fill=255)
    return m.resize((w, h), Image.Resampling.LANCZOS)


def _gradient_bg(w: int, h: int, top_hex: str, bot_hex: str, angle: float = 0.0) -> Image.Image:
    c0 = np.array(hex_to_rgb_u8(top_hex), dtype=np.float32)
    c1 = np.array(hex_to_rgb_u8(bot_hex), dtype=np.float32)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    u = (yy / max(h - 1, 1)) * math.cos(angle) + (xx / max(w - 1, 1)) * math.sin(angle)
    u = np.clip(u, 0.0, 1.0)
    rgb = c0[None, None, :] * (1.0 - u[:, :, None]) + c1[None, None, :] * u[:, :, None]
    return Image.fromarray(rgb.astype(np.uint8), mode="RGB").convert("RGBA")


def _draw_centered_text(
    draw: ImageDraw.ImageDraw,
    cx: float,
    y: float,
    text: str,
    font: Any,
    fill: tuple[int, int, int, int],
    tracking_em: float = -0.025,
) -> float:
    tw, _, _ = measure_tracked_text(text, font, tracking_em=tracking_em)
    draw_tracked_text(draw, cx - tw * 0.5, y, text, font, fill, tracking_em=tracking_em)
    return tw


def build_web_mockup_card(card_cfg: dict[str, Any], w: int = 840, h: int = 588, pad: int = 68) -> Image.Image:
    """Generate a rich high-DPI SaaS web/app landing-page card with soft studio shadow & optional DoF."""
    bg_top = card_cfg.get("bg_top", "#3B4A9E")
    bg_bot = card_cfg.get("bg_bot", "#6D5CAE")
    title = str(card_cfg.get("title", "Product Title"))
    subtitle = str(card_cfg.get("subtitle", "Subtitle here"))
    cta = str(card_cfg.get("cta", "Get Started"))
    cta_hex = card_cfg.get("cta_hex", "#FFFFFF")
    style = str(card_cfg.get("style", "browser_stack")).lower()
    light_text = bool(card_cfg.get("light_text", True))
    dof_blur = float(card_cfg.get("dof_blur", 0.0))

    card = _gradient_bg(w, h, bg_top, bg_bot, angle=0.12)
    d = ImageDraw.Draw(card, "RGBA")
    fg = (252, 253, 255) if light_text else (16, 18, 26)
    fg_sub = (224, 232, 248) if light_text else (46, 52, 68)
    cta_rgb = hex_to_rgb_u8(cta_hex)
    cta_luma = 0.299 * cta_rgb[0] + 0.587 * cta_rgb[1] + 0.114 * cta_rgb[2]
    cta_fg = (20, 24, 34, 255) if cta_luma > 180 else (255, 255, 255, 255)

    cx = w * 0.5

    if style == "browser_stack":
        # Soft sunlit clouds on sides
        cloud = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        cd = ImageDraw.Draw(cloud, "RGBA")
        for x, y, rx, ry in [(-20, 260, 140, 80), (90, 285, 100, 62), (w - 40, 310, 130, 75), (w - 130, 340, 95, 54)]:
            cd.ellipse((x - rx, y - ry, x + rx, y + ry), fill=(255, 255, 255, 135))
        card.alpha_composite(cloud.filter(ImageFilter.GaussianBlur(radius=22)))

        # Top 3 floating white pill navbars
        d.rounded_rectangle([24, 24, 168, 54], radius=15, fill=(255, 255, 255, 235))
        d.ellipse((36, 34, 46, 44), fill=(46, 196, 106, 255))
        d.rounded_rectangle([54, 36, 152, 43], radius=4, fill=(140, 150, 168, 220))

        d.rounded_rectangle([235, 22, 605, 56], radius=17, fill=(255, 255, 255, 242))
        d.ellipse((248, 29, 270, 51), fill=(20, 24, 32, 255))
        for i in range(6):
            nx = 290 + i * 50
            d.rounded_rectangle([nx, 36, nx + 34, 43], radius=3, fill=(110, 118, 132, 230))

        d.rounded_rectangle([672, 24, 816, 54], radius=15, fill=(255, 255, 255, 235))
        d.rounded_rectangle([692, 36, 796, 43], radius=4, fill=(120, 128, 145, 220))

        # Crisp centered headline & CTA pill
        f_h1 = load_font(48, weight="bold", family="grotesk")
        f_micro = load_font(15, weight="regular", family="sans")
        f_cta = load_font(18, weight="semibold", family="sans")
        _draw_centered_text(d, cx, 128, title, f_h1, fg + (255,))
        _draw_centered_text(d, cx, 182, subtitle, f_h1, fg + (255,))
        _draw_centered_text(d, cx, 246, "Clean, focused workspace built for modern shipping", f_micro, fg_sub + (210,))

        bw = max(136, int(measure_tracked_text(cta, f_cta)[0] + 44))
        d.rounded_rectangle([cx - bw * 0.5, 282, cx + bw * 0.5, 322], radius=20, fill=cta_rgb + (255,))
        _draw_centered_text(d, cx, 292, cta, f_cta, cta_fg)

        # Layered stack of 3 mini browser windows at bottom
        # Back-right white window
        d.rounded_rectangle([475, 392, 725, h + 12], radius=22, fill=(252, 252, 255, 250), outline=(210, 218, 230, 255), width=3)
        # Back-left dark window
        d.rounded_rectangle([185, 398, 520, h + 12], radius=22, fill=(24, 28, 36, 255))
        d.ellipse((205, 412, 219, 426), fill=(255, 95, 86, 255))
        # Front warm editorial browser card
        d.rounded_rectangle([120, 424, 675, h + 18], radius=24, fill=(248, 248, 250, 255))
        d.rounded_rectangle([138, 442, 657, h + 18], radius=16, fill=(240, 226, 188, 255))
        d.rounded_rectangle([156, 456, 208, 474], radius=9, fill=(224, 72, 72, 255))
        d.rounded_rectangle([218, 456, 288, 474], radius=9, fill=(255, 255, 255, 220))
        f_card_t = load_font(30, weight="bold", family="grotesk")
        draw_tracked_text(d, 164, 502, "Designed to ship fast", f_card_t, (26, 28, 34, 255))
        draw_tracked_text(d, 164, 538, "in every browser tab", f_card_t, (26, 28, 34, 220))

    elif style == "dashboard_bars":
        # Ambient radial glow top-center
        glow = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        gd = ImageDraw.Draw(glow, "RGBA")
        gd.ellipse((cx - 320, 120, cx + 320, 560), fill=(180, 165, 255, 78))
        card.alpha_composite(glow.filter(ImageFilter.GaussianBlur(radius=45)))

        # Micro top nav
        for i in range(5):
            nx = 290 + i * 54
            d.rounded_rectangle([nx, 24, nx + 38, 30], radius=3, fill=(220, 225, 255, 165))

        f_h1 = load_font(42, weight="semibold", family="grotesk")
        f_cta = load_font(15, weight="semibold", family="sans")
        _draw_centered_text(d, cx, 94, title, f_h1, fg + (255,))
        _draw_centered_text(d, cx, 142, subtitle, f_h1, fg + (235,))
        d.rounded_rectangle([cx - 110, 204, cx + 110, 210], radius=3, fill=(210, 215, 255, 130))

        # Dual CTA buttons
        d.rounded_rectangle([cx - 118, 228, cx - 8, 256], radius=14, fill=(255, 255, 255, 235))
        _draw_centered_text(d, cx - 63, 234, cta, f_cta, (34, 38, 86, 255))
        d.rounded_rectangle([cx + 8, 228, cx + 118, 256], radius=14, fill=cta_rgb + (195,))
        _draw_centered_text(d, cx + 63, 234, "Live Demo", f_cta, (255, 255, 255, 245))

        # Frosted SaaS dashboard window
        d.rounded_rectangle([118, 286, w - 118, h + 16], radius=22, fill=(255, 255, 255, 36), outline=(255, 255, 255, 95), width=2)
        # Sidebar items
        for row in range(6):
            ry = 316 + row * 38
            d.rounded_rectangle([140, ry, 234, ry + 14], radius=7, fill=(255, 255, 255, 85 if row == 1 else 45))
        # Timeline / kanban rows
        bar_specs = [
            (268, 326, 470, (160, 175, 255, 160)),
            (310, 368, 560, (195, 150, 255, 150)),
            (280, 410, 495, (140, 210, 255, 155)),
            (360, 452, 650, (255, 255, 255, 125)),
        ]
        for bx0, by, bx1, bcol in bar_specs:
            d.rounded_rectangle([bx0, by, bx1, by + 22], radius=11, fill=bcol)
        # Histogram columns at bottom-right
        for k, bh in enumerate([46, 72, 58, 94, 118, 82, 108, 66]):
            hx = 525 + k * 22
            d.rounded_rectangle([hx, h - bh, hx + 13, h + 6], radius=5, fill=(235, 225, 255, 190))

    elif style == "floating_tickets":
        # Bright sunlit sky clouds
        cloud = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        cd = ImageDraw.Draw(cloud, "RGBA")
        for x, y, rx, ry in [(100, 470, 210, 120), (380, 520, 240, 130), (740, 450, 200, 130), (760, 190, 140, 85)]:
            cd.ellipse((x - rx, y - ry, x + rx, y + ry), fill=(255, 255, 255, 110))
        card.alpha_composite(cloud.filter(ImageFilter.GaussianBlur(radius=30)))

        # Frosted top pill navbar
        d.rounded_rectangle([240, 24, 600, 56], radius=16, fill=(255, 255, 255, 65), outline=(255, 255, 255, 110), width=2)
        d.ellipse((254, 32, 270, 48), fill=(255, 255, 255, 225))
        for i in range(4):
            d.rounded_rectangle([302 + i * 64, 37, 344 + i * 64, 43], radius=3, fill=(255, 255, 255, 190))

        # Big light editorial headline
        f_h1 = load_font(58, weight="semibold", family="grotesk")
        _draw_centered_text(d, cx, 94, title, f_h1, (255, 255, 255, 250))
        _draw_centered_text(d, cx, 158, subtitle, f_h1, (255, 255, 255, 245))
        _draw_centered_text(d, cx, 222, "and documents", f_h1, (255, 255, 255, 215))

        # 3 tilted floating ticket / card elements
        def _paste_ticket(tx: int, ty: int, tw: int, th: int, dark: bool, rot: float) -> None:
            tk = Image.new("RGBA", (tw + 40, th + 40), (0, 0, 0, 0))
            td = ImageDraw.Draw(tk, "RGBA")
            # Drop shadow
            td.rounded_rectangle([22, 26, tw + 22, th + 26], radius=18, fill=(10, 24, 48, 85))
            tk = tk.filter(ImageFilter.GaussianBlur(radius=8))
            td = ImageDraw.Draw(tk, "RGBA")
            bg_c = (18, 22, 32, 255) if dark else (252, 253, 255, 252)
            ln_c = (230, 236, 248, 210) if dark else (40, 46, 58, 210)
            td.rounded_rectangle([20, 20, tw + 20, th + 20], radius=16, fill=bg_c)
            td.rounded_rectangle([34, 38, 72, 58], radius=6, fill=(235, 110, 95, 245) if dark else (46, 134, 244, 235))
            td.rounded_rectangle([34, 74, tw + 2, 86], radius=4, fill=ln_c)
            td.rounded_rectangle([34, 96, int(tw * 0.72), 106], radius=4, fill=ln_c[:3] + (135,))
            td.rounded_rectangle([34, th - 14, tw + 2, th + 4], radius=6, fill=(255, 255, 255, 45) if dark else (28, 32, 42, 235))
            tk_r = tk.rotate(rot, expand=True, resample=Image.Resampling.BICUBIC)
            card.alpha_composite(tk_r, (int(tx - tk_r.width * 0.5), int(ty - tk_r.height * 0.5)))

        _paste_ticket(245, 344, 152, 118, False, 9.0)
        _paste_ticket(588, 344, 138, 142, False, -12.0)
        _paste_ticket(422, 346, 148, 134, True, 4.0)

        # Bottom CTA pill
        f_cta = load_font(18, weight="bold", family="sans")
        bw = max(168, int(measure_tracked_text(cta, f_cta)[0] + 48))
        d.rounded_rectangle([cx - bw * 0.5, 502, cx + bw * 0.5, 542], radius=20, fill=cta_rgb + (250,))
        _draw_centered_text(d, cx, 512, cta, f_cta, cta_fg)

    elif style == "neon_arc":
        # Glowing neon purple/indigo portal arc across upper half
        arc_layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        ad = ImageDraw.Draw(arc_layer, "RGBA")
        ac = hex_to_rgb_u8(cta_hex)
        ac_bright = _lerp_rgb(ac, (255, 255, 255), 0.45)
        ad.ellipse([30, 88, w - 30, h + 210], outline=ac + (220,), width=28)
        ad.ellipse([54, 112, w - 54, h + 186], outline=ac_bright + (150,), width=10)
        glow_arc = arc_layer.filter(ImageFilter.GaussianBlur(radius=20))
        card.alpha_composite(glow_arc)
        card.alpha_composite(arc_layer.filter(ImageFilter.GaussianBlur(radius=4)))

        # Center glowing AI / Graph badge on arc crown (auto-sized so CTA text never clips!)
        f_b = load_font(20, weight="bold", family="grotesk")
        bw = max(92, int(measure_tracked_text(cta, f_b)[0] + 38))
        d.rounded_rectangle([cx - bw * 0.5, 112, cx + bw * 0.5, 162], radius=16, fill=(38, 32, 76, 235), outline=ac_bright + (210,), width=2)
        _draw_centered_text(d, cx, 125, cta, f_b, (238, 234, 255, 245))

        # Left-aligned high-contrast editorial typography
        f_h1 = load_font(54, weight="semibold", family="grotesk")
        f_sub = load_font(18, weight="regular", family="sans")
        draw_tracked_text(d, 52, 316, title, f_h1, (242, 244, 255, 255))
        draw_tracked_text(d, 52, 380, subtitle, f_h1, (226, 230, 250, 245))
        draw_tracked_text(d, 52, 464, "Continuous precision insights across every signal", f_sub, (166, 174, 210, 200))
        draw_tracked_text(d, 52, 492, "built for instant synthesis and clarity.", f_sub, (150, 158, 196, 175))

    elif style == "wind_turbines":
        # Editorial headline & white pill button on upper sky
        f_h1 = load_font(46, weight="semibold", family="grotesk")
        f_sub = load_font(16, weight="regular", family="sans")
        f_cta = load_font(17, weight="semibold", family="sans")
        _draw_centered_text(d, cx, 42, title, f_h1, (252, 255, 254, 255))
        _draw_centered_text(d, cx, 96, subtitle, f_h1, (245, 252, 250, 250))
        _draw_centered_text(d, cx, 166, "Effortless flow, designed for speed and calm.", f_sub, (232, 248, 244, 220))

        bw = max(172, int(measure_tracked_text(cta, f_cta)[0] + 64))
        d.rounded_rectangle([cx - bw * 0.5, 216, cx + bw * 0.5, 256], radius=20, fill=cta_rgb + (252,))
        draw_tracked_text(d, cx - bw * 0.5 + 22, 226, cta, f_cta, cta_fg)
        d.ellipse((cx + bw * 0.5 - 34, 222, cx + bw * 0.5 - 6, 250), fill=(36, 128, 232, 255))

        # Layered atmospheric mountain hills at bottom
        hill1 = [(0, 445), (160, 405), (360, 430), (570, 385), (760, 412), (w, 392), (w, h), (0, h)]
        hill2 = [(0, 492), (220, 456), (480, 482), (700, 448), (w, 472), (w, h), (0, h)]
        hill3 = [(0, 540), (300, 526), (620, 538), (w, 522), (w, h), (0, h)]
        d.polygon(hill1, fill=(108, 126, 124, 235))
        d.polygon(hill2, fill=(72, 92, 86, 248))
        d.polygon(hill3, fill=(44, 68, 52, 255))

        # 4 crisp slender wind turbines standing across ridge
        for tx, ty, sc in [(145, 365, 0.92), (380, 350, 1.05), (675, 344, 1.15), (530, 418, 0.55)]:
            mast_h = int(230 * sc)
            d.polygon([(tx - 4 * sc, ty), (tx + 4 * sc, ty), (tx + 8 * sc, ty + mast_h), (tx - 8 * sc, ty + mast_h)], fill=(238, 242, 244, 245))
            d.ellipse((tx - 7 * sc, ty - 7 * sc, tx + 7 * sc, ty + 7 * sc), fill=(250, 252, 255, 255))
            for deg in (-32, 88, 208):
                rad = math.radians(deg)
                bl = 78 * sc
                perp = rad + math.pi * 0.5
                blade = [
                    (tx + math.cos(perp) * 4 * sc, ty + math.sin(perp) * 4 * sc),
                    (tx - math.cos(perp) * 4 * sc, ty - math.sin(perp) * 4 * sc),
                    (tx + math.cos(rad) * bl, ty + math.sin(rad) * bl),
                ]
                d.polygon(blade, fill=(246, 250, 252, 245))

    else:
        # concentric_rings: luminous nested rounded rectangles + center glowing pill CTA
        f_h1 = load_font(44, weight="semibold", family="grotesk")
        _draw_centered_text(d, cx, 78, title, f_h1, (246, 250, 255, 255))
        _draw_centered_text(d, cx, 130, subtitle, f_h1, (226, 234, 252, 240))

        ring_col = hex_to_rgb_u8(cta_hex)
        ring_hi = _lerp_rgb(ring_col, (220, 238, 255), 0.62)

        glow = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        gd = ImageDraw.Draw(glow, "RGBA")
        # Soft radial halo around concentric rings center
        gd.ellipse((cx - 310, 210, cx + 310, 560), fill=ring_hi + (95,))
        card.alpha_composite(glow.filter(ImageFilter.GaussianBlur(radius=42)))

        # 4 nested luminous rounded-rect rings
        for idx, (rw, rh, rad, alpha) in enumerate([
            (660, 320, 120, 72),
            (545, 250, 96, 108),
            (435, 186, 72, 152),
            (330, 124, 52, 205),
        ]):
            ry0 = 425 - rh * 0.5
            d.rounded_rectangle(
                [cx - rw * 0.5, ry0, cx + rw * 0.5, ry0 + rh],
                radius=rad,
                fill=ring_col + (int(alpha * 0.28),),
                outline=ring_hi + (alpha,),
                width=4,
            )

        # Tiny bright focal beacon dot above center pill
        d.ellipse((cx - 8, 294, cx + 8, 310), fill=(255, 255, 255, 235))

        # Center dark glass CTA pill
        f_cta = load_font(22, weight="medium", family="sans")
        cta_txt = f"{cta}  →"
        bw = max(290, int(measure_tracked_text(cta_txt, f_cta)[0] + 64))
        d.rounded_rectangle(
            [cx - bw * 0.5, 392, cx + bw * 0.5, 456],
            radius=32,
            fill=(10, 18, 46, 232),
            outline=ring_hi + (185,),
            width=3,
        )
        _draw_centered_text(d, cx, 412, cta_txt, f_cta, (242, 248, 255, 255))

    # Apply rounded mask
    r_px = int(min(w, h) * 0.115)
    mask = _rounded_mask(w, h, r_px)
    card.putalpha(mask)

    # Composite into padded canvas with soft studio drop shadow
    out_w = w + 2 * pad
    out_h = h + 2 * pad
    canvas = Image.new("RGBA", (out_w, out_h), (0, 0, 0, 0))
    sh = Image.new("L", (out_w, out_h), 0)
    sh.paste(mask, (pad, pad + 18))
    sh = sh.filter(ImageFilter.GaussianBlur(radius=22))
    sh_rgba = Image.new("RGBA", (out_w, out_h), (18, 24, 38, 0))
    sh_arr = (np.asarray(sh, dtype=np.float32) * (66.0 / 255.0)).astype(np.uint8)
    sh_rgba.putalpha(Image.fromarray(sh_arr, mode="L"))
    canvas.alpha_composite(sh_rgba)
    canvas.alpha_composite(card, (pad, pad))

    if dof_blur > 0.1:
        canvas = canvas.filter(ImageFilter.GaussianBlur(radius=dof_blur * 1.45))

    return canvas


def build_phone_screen_texture(scene7_cfg: dict[str, Any], w: int = 860, h: int = 1860) -> Image.Image:
    """Generate an ultra-crisp 860x1860 iOS/Obsidian smartphone display texture with 24 app icons, badges, Dynamic Island, and dock."""
    wp_style = str(scene7_cfg.get("wallpaper_style", "ios_blue_wave")).lower()
    status_time = str(scene7_cfg.get("status_time", "10:31"))
    badges = dict(scene7_cfg.get("badges", {}))

    # 1. Rich high-contrast luxury wallpaper
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    u = xx / float(w)
    v = yy / float(h)

    if "obsidian" in wp_style or "purple" in wp_style:
        # Deep obsidian indigo-violet gradient + luminous diagonal crystal waves
        base_r = 12.0 + 38.0 * (1.0 - v) + 22.0 * np.sin(u * 3.1)
        base_g = 9.0 + 18.0 * (1.0 - v)
        base_b = 26.0 + 78.0 * (1.0 - v * 0.7)
        wave1 = np.exp(-(((u - 0.55 - 0.24 * np.sin(v * 4.2)) * 5.8) ** 2))
        wave2 = np.exp(-(((u - 0.36 + 0.20 * np.cos(v * 3.6)) * 7.0) ** 2))
        r = np.clip(base_r + wave1 * 124.0 + wave2 * 65.0, 0, 255)
        g = np.clip(base_g + wave1 * 62.0 + wave2 * 105.0, 0, 255)
        b = np.clip(base_b + wave1 * 215.0 + wave2 * 175.0, 0, 255)
        img = Image.fromarray(np.stack([r, g, b], axis=-1).astype(np.uint8), mode="RGB").convert("RGBA")
        # Subtle glowing knowledge-graph nodes & links in wallpaper background
        wd = ImageDraw.Draw(img, "RGBA")
        pts = [
            (180, 420), (650, 350), (340, 740), (720, 820),
            (220, 1140), (540, 1280), (410, 1520), (710, 1460),
        ]
        for i in range(len(pts)):
            for j in range(i + 1, len(pts)):
                if math.hypot(pts[i][0] - pts[j][0], pts[i][1] - pts[j][1]) < 460:
                    wd.line([pts[i], pts[j]], fill=(196, 181, 253, 55), width=3)
        for px, py in pts:
            wd.ellipse((px - 10, py - 10, px + 10, py + 10), fill=(216, 180, 254, 120))
    else:
        # iOS 16/17 deep midnight sapphire curved glass ribbons (matches Ref #7 f352!)
        base_r = 10.0 + 18.0 * (1.0 - v)
        base_g = 18.0 + 32.0 * (1.0 - v * 0.8)
        base_b = 42.0 + 54.0 * (1.0 - v * 0.65)
        arc1 = np.exp(-(((u - 0.56 + 0.34 * np.sin((v - 0.15) * 3.4)) * 6.5) ** 2))
        arc2 = np.exp(-(((u - 0.44 - 0.28 * np.sin((v - 0.45) * 4.0)) * 9.5) ** 2))
        rim_bright = np.exp(-(((u - 0.56 + 0.34 * np.sin((v - 0.15) * 3.4)) * 28.0) ** 2))
        r = np.clip(base_r + arc1 * 56.0 + arc2 * 30.0 + rim_bright * 155.0, 0, 255)
        g = np.clip(base_g + arc1 * 98.0 + arc2 * 56.0 + rim_bright * 185.0, 0, 255)
        b = np.clip(base_b + arc1 * 152.0 + arc2 * 108.0 + rim_bright * 215.0, 0, 255)
        img = Image.fromarray(np.stack([r, g, b], axis=-1).astype(np.uint8), mode="RGB").convert("RGBA")

    d = ImageDraw.Draw(img, "RGBA")

    # 2. Top Status Bar + Dynamic Island
    f_time = load_font(34, weight="bold", family="sans")
    draw_tracked_text(d, 74, 48, status_time, f_time, (255, 255, 255, 250), tracking_em=-0.02)
    # Tiny location arrow beside time
    d.polygon([(176, 62), (196, 54), (188, 74), (185, 65)], fill=(255, 255, 255, 235))

    # Dynamic Island pill
    d.rounded_rectangle([294, 38, 566, 108], radius=35, fill=(6, 6, 8, 255))
    # Subtle selfie camera optical lens inside Dynamic Island
    d.ellipse((502, 56, 536, 90), fill=(18, 24, 44, 255), outline=(42, 58, 92, 160), width=2)
    d.ellipse((513, 66, 523, 76), fill=(68, 118, 200, 160))

    # Signal bars + WiFi + Battery "100"
    for bi, bh in enumerate([10, 15, 20, 25]):
        bx = 648 + bi * 11
        d.rounded_rectangle([bx, 78 - bh, bx + 6, 78], radius=2, fill=(255, 255, 255, 240))
    # WiFi arcs
    d.arc((698, 54, 728, 84), 220, 320, fill=(255, 255, 255, 240), width=4)
    d.arc((704, 61, 722, 79), 220, 320, fill=(255, 255, 255, 240), width=4)
    d.ellipse((710, 72, 716, 78), fill=(255, 255, 255, 240))
    # Battery pill with "100"
    d.rounded_rectangle([740, 52, 804, 80], radius=9, fill=(255, 255, 255, 245))
    d.rounded_rectangle([806, 60, 811, 72], radius=2, fill=(255, 255, 255, 190))
    f_bat = load_font(20, weight="bold", family="sans")
    _draw_centered_text(d, 772, 55, "100", f_bat, (18, 20, 28, 255))

    # 3. 6x4 = 24 App Icons Grid
    cols, rows = 4, 6
    icon_sz = 148
    gap_x = 46
    gap_y = 54
    grid_w = cols * icon_sz + (cols - 1) * gap_x
    start_x = (w - grid_w) // 2
    start_y = 172

    def _draw_app_icon(col_i: int, row_i: int, kind: str, badge_val: str | None = None) -> None:
        ix = start_x + col_i * (icon_sz + gap_x)
        iy = start_y + row_i * (icon_sz + gap_y)
        r = 34
        icx, icy = ix + icon_sz * 0.5, iy + icon_sz * 0.5

        def _box(c_top: tuple[int, int, int], c_bot: tuple[int, int, int] | None = None) -> None:
            if c_bot is None:
                d.rounded_rectangle([ix, iy, ix + icon_sz, iy + icon_sz], radius=r, fill=c_top + (255,))
            else:
                tile_g = _gradient_bg(icon_sz, icon_sz, "#{:02X}{:02X}{:02X}".format(*c_top), "#{:02X}{:02X}{:02X}".format(*c_bot))
                tile_g.putalpha(_rounded_mask(icon_sz, icon_sz, r))
                img.alpha_composite(tile_g, (ix, iy))

        if kind == "facetime":
            _box((74, 232, 98), (32, 186, 62))
            d.rounded_rectangle([ix + 30, iy + 46, ix + 94, iy + 102], radius=14, fill=(255, 255, 255, 255))
            d.polygon([(ix + 96, iy + 64), (ix + 122, iy + 48), (ix + 122, iy + 100), (ix + 96, iy + 84)], fill=(255, 255, 255, 255))
        elif kind == "calendar":
            _box((252, 252, 255), (238, 240, 246))
            _draw_centered_text(d, icx, iy + 18, "TUE", load_font(26, "bold", "sans"), (234, 58, 52, 255))
            _draw_centered_text(d, icx, iy + 48, "10", load_font(74, "regular", "sans"), (24, 26, 32, 255))
        elif kind == "photos":
            _box((252, 253, 255))
            petal_cols = [(255, 165, 36), (255, 214, 10), (104, 214, 72), (52, 199, 212), (48, 124, 246), (138, 92, 246), (228, 78, 182), (255, 76, 86)]
            for pi, pcol in enumerate(petal_cols):
                a = math.radians(pi * 45)
                px = icx + math.cos(a) * 28
                py = icy + math.sin(a) * 28
                d.ellipse((px - 17, py - 17, px + 17, py + 17), fill=pcol + (210,))
        elif kind == "camera":
            _box((218, 222, 228), (176, 180, 188))
            d.rounded_rectangle([ix + 24, iy + 44, ix + 124, iy + 114], radius=14, fill=(44, 46, 52, 255))
            d.ellipse((icx - 24, icy - 18, icx + 24, icy + 30), fill=(24, 28, 36, 255), outline=(180, 186, 196, 255), width=5)
            d.ellipse((icx + 26, iy + 54, icx + 36, iy + 64), fill=(255, 204, 0, 255))
        elif kind == "mail":
            _box((52, 164, 255), (24, 104, 242))
            d.rounded_rectangle([ix + 24, iy + 42, ix + 124, iy + 106], radius=10, fill=(255, 255, 255, 255))
            d.line([(ix + 26, iy + 46), (icx, iy + 82), (ix + 122, iy + 46)], fill=(44, 134, 248, 255), width=6)
        elif kind == "clock":
            _box((28, 30, 36), (16, 18, 22))
            d.ellipse((ix + 16, iy + 16, ix + 132, iy + 132), fill=(248, 248, 252, 255))
            d.line([(icx, icy), (icx - 18, icy - 26)], fill=(20, 22, 28, 255), width=6)
            d.line([(icx, icy), (icx + 30, icy + 8)], fill=(20, 22, 28, 255), width=5)
            d.line([(icx, icy), (icx + 8, icy - 40)], fill=(255, 149, 0, 255), width=3)
        elif kind == "maps":
            _box((158, 232, 146), (112, 212, 128))
            d.rectangle([ix + 70, iy, ix + 148, iy + 78], fill=(92, 178, 248, 255))
            d.line([(ix, iy + 86), (ix + 148, iy + 54)], fill=(255, 255, 255, 240), width=14)
            d.line([(ix + 54, iy), (ix + 78, iy + 148)], fill=(255, 214, 88, 250), width=16)
            d.ellipse((icx - 24, icy - 20, icx + 24, icy + 28), fill=(36, 122, 252, 255), outline=(255, 255, 255, 255), width=6)
            d.polygon([(icx, icy - 10), (icx + 11, icy + 14), (icx, icy + 8), (icx - 11, icy + 14)], fill=(255, 255, 255, 255))
        elif kind == "weather":
            _box((42, 146, 246), (92, 194, 252))
            d.ellipse((ix + 54, iy + 28, ix + 108, iy + 82), fill=(255, 214, 34, 255))
            d.ellipse((ix + 26, iy + 64, ix + 86, iy + 112), fill=(255, 255, 255, 245))
            d.ellipse((ix + 56, iy + 52, ix + 122, iy + 112), fill=(255, 255, 255, 250))
        elif kind == "reminders":
            _box((254, 254, 255), (242, 244, 248))
            for ri, rc in enumerate([(44, 134, 255), (255, 64, 58), (255, 152, 14)]):
                ry = iy + 40 + ri * 34
                d.ellipse((ix + 24, ry - 10, ix + 44, ry + 10), fill=rc + (255,))
                d.rounded_rectangle([ix + 56, ry - 4, ix + 124, ry + 4], radius=4, fill=(198, 202, 212, 255))
        elif kind == "notes":
            _box((254, 254, 255), (244, 245, 248))
            d.rounded_rectangle([ix, iy, ix + icon_sz, iy + 44], radius=r, fill=(246, 208, 72, 255))
            d.rectangle([ix, iy + 22, ix + icon_sz, iy + 44], fill=(246, 208, 72, 255))
            for ri in range(3):
                ry = iy + 72 + ri * 26
                d.line([(ix + 12, ry), (ix + icon_sz - 12, ry)], fill=(214, 216, 224, 255), width=3)
        elif kind == "stocks":
            _box((34, 36, 44), (20, 22, 28))
            pts = [(ix + 12, iy + 96), (ix + 38, iy + 74), (ix + 58, iy + 92), (ix + 82, iy + 54), (ix + 104, iy + 78), (ix + 136, iy + 42)]
            d.line(pts, fill=(92, 186, 255, 255), width=5)
            d.line([(ix + 82, iy + 18), (ix + 82, iy + 132)], fill=(92, 186, 255, 110), width=2)
            d.ellipse((ix + 74, iy + 46, ix + 90, iy + 62), fill=(255, 255, 255, 255))
        elif kind == "news":
            _box((252, 252, 255))
            d.polygon([(ix + 26, iy + 28), (ix + 54, iy + 28), (ix + 122, iy + 120), (ix + 94, iy + 120)], fill=(244, 46, 92, 255))
            d.rectangle([ix + 26, iy + 28, ix + 48, iy + 120], fill=(244, 46, 92, 220))
            d.rectangle([ix + 100, iy + 28, ix + 122, iy + 120], fill=(244, 46, 92, 220))
        elif kind == "books":
            _box((255, 166, 38), (242, 112, 18))
            d.rounded_rectangle([ix + 28, iy + 42, ix + 71, iy + 110], radius=8, fill=(255, 255, 255, 250))
            d.rounded_rectangle([ix + 77, iy + 42, ix + 120, iy + 110], radius=8, fill=(255, 255, 255, 250))
        elif kind == "appstore":
            _box((38, 186, 255), (22, 112, 246))
            d.line([(icx, iy + 32), (ix + 36, iy + 116)], fill=(255, 255, 255, 255), width=12)
            d.line([(icx, iy + 32), (ix + 112, iy + 116)], fill=(255, 255, 255, 255), width=12)
            d.line([(ix + 28, iy + 92), (ix + 120, iy + 92)], fill=(255, 255, 255, 255), width=12)
        elif kind == "podcasts":
            _box((212, 86, 252), (132, 36, 226))
            d.ellipse((icx - 42, icy - 42, icx + 42, icy + 42), outline=(255, 255, 255, 210), width=7)
            d.ellipse((icx - 24, icy - 24, icx + 24, icy + 24), outline=(255, 255, 255, 235), width=7)
            d.ellipse((icx - 10, icy - 14, icx + 10, icy + 6), fill=(255, 255, 255, 255))
            d.rounded_rectangle([icx - 8, icy + 8, icx + 8, icy + 46], radius=7, fill=(255, 255, 255, 255))
        elif kind == "tv":
            _box((44, 46, 54), (24, 26, 32))
            _draw_centered_text(d, icx, iy + 48, "tv", load_font(56, "bold", "grotesk"), (255, 255, 255, 250))
        elif kind == "health":
            _box((254, 254, 255))
            d.ellipse((ix + 64, iy + 36, ix + 98, iy + 70), fill=(255, 56, 98, 255))
            d.ellipse((ix + 90, iy + 36, ix + 124, iy + 70), fill=(255, 56, 98, 255))
            d.polygon([(ix + 66, iy + 58), (ix + 122, iy + 58), (ix + 94, iy + 96)], fill=(255, 56, 98, 255))
        elif kind == "home":
            _box((254, 254, 255))
            d.polygon([(icx, iy + 26), (ix + 122, iy + 68), (ix + 114, iy + 120), (ix + 34, iy + 120), (ix + 26, iy + 68)], fill=(255, 198, 28, 255))
            d.polygon([(icx, iy + 52), (ix + 98, iy + 80), (ix + 98, iy + 114), (ix + 50, iy + 114), (ix + 50, iy + 80)], fill=(255, 232, 118, 245))
        elif kind == "wallet":
            _box((36, 38, 44), (20, 22, 28))
            d.rounded_rectangle([ix + 22, iy + 34, ix + 126, iy + 114], radius=14, fill=(238, 238, 242, 255))
            d.rounded_rectangle([ix + 26, iy + 38, ix + 122, iy + 60], radius=6, fill=(56, 152, 248, 255))
            d.rounded_rectangle([ix + 26, iy + 52, ix + 122, iy + 74], radius=6, fill=(255, 196, 46, 255))
            d.rounded_rectangle([ix + 26, iy + 66, ix + 122, iy + 88], radius=6, fill=(78, 206, 108, 255))
            d.rounded_rectangle([ix + 26, iy + 80, ix + 122, iy + 110], radius=8, fill=(242, 92, 82, 255))
        elif kind == "settings":
            _box((192, 196, 206), (132, 136, 146))
            d.ellipse((ix + 22, iy + 22, ix + 126, iy + 126), outline=(56, 58, 66, 255), width=14)
            d.ellipse((ix + 48, iy + 48, ix + 100, iy + 100), outline=(56, 58, 66, 255), width=8)
            for k in range(8):
                a = math.radians(k * 45)
                d.line([(icx + math.cos(a) * 26, icy + math.sin(a) * 26), (icx + math.cos(a) * 56, icy + math.sin(a) * 56)], fill=(56, 58, 66, 255), width=8)
        elif kind == "contacts":
            _box((242, 240, 236))
            d.ellipse((icx - 28, icy - 36, icx + 28, icy + 20), fill=(196, 192, 186, 255))
            d.pieslice((icx - 46, icy + 10, icx + 46, icy + 90), 180, 360, fill=(196, 192, 186, 255))
            for k, tc in enumerate([(56, 156, 248), (255, 168, 38), (74, 212, 108)]):
                d.rectangle([ix + 132, iy + 28 + k * 30, ix + 144, iy + 52 + k * 30], fill=tc + (255,))
        elif kind == "folder":
            d.rounded_rectangle([ix, iy, ix + icon_sz, iy + icon_sz], radius=r, fill=(72, 78, 98, 175))
            mini_cols = [(52, 152, 252), (246, 188, 42), (82, 212, 102), (166, 98, 248), (248, 88, 96), (56, 206, 224), (255, 138, 46), (124, 132, 152), (92, 228, 148)]
            for mi in range(9):
                mr, mc = divmod(mi, 3)
                mx = ix + 18 + mc * 40
                my = iy + 18 + mr * 40
                d.rounded_rectangle([mx, my, mx + 30, my + 30], radius=8, fill=mini_cols[mi] + (255,))
        elif kind == "store":
            _box((66, 218, 252), (32, 168, 242))
            d.rounded_rectangle([ix + 34, iy + 48, ix + 114, iy + 122], radius=14, fill=(255, 255, 255, 245))
            d.arc((ix + 52, iy + 26, ix + 96, iy + 70), 180, 360, fill=(255, 255, 255, 245), width=8)
        elif kind == "vault":
            _box((124, 58, 237), (76, 29, 149))
            d.polygon([(icx, iy + 26), (ix + 114, iy + 68), (icx + 8, iy + 122), (ix + 34, iy + 84)], fill=(232, 216, 255, 255))
        else:
            # CapCut / Video Studio crisp bowtie icon
            _box((252, 252, 255))
            d.line([(ix + 32, iy + 44), (ix + 116, iy + 104)], fill=(22, 24, 30, 255), width=14)
            d.line([(ix + 32, iy + 104), (ix + 116, iy + 44)], fill=(22, 24, 30, 255), width=14)
            d.line([(ix + 32, iy + 44), (ix + 32, iy + 104)], fill=(22, 24, 30, 255), width=14)

        if badge_val:
            f_bg = load_font(26, weight="bold", family="sans")
            bw, _, _ = measure_tracked_text(str(badge_val), f_bg, tracking_em=-0.02)
            pill_w = max(48, int(bw + 24))
            bx1 = ix + icon_sz + 14
            bx0 = bx1 - pill_w
            by0 = iy - 14
            by1 = by0 + 44
            d.rounded_rectangle([bx0, by0, bx1, by1], radius=22, fill=(255, 59, 48, 255))
            _draw_centered_text(d, (bx0 + bx1) * 0.5, by0 + 6, str(badge_val), f_bg, (255, 255, 255, 255))

    grid_kinds = [
        ["facetime", "calendar", "photos", "camera"],
        ["mail", "clock", "maps", "weather"],
        ["reminders", "notes", "stocks", "news"],
        ["books", "appstore", "podcasts", "tv"],
        ["health", "home", "wallet", "settings"],
        ["contacts", "folder", "store", "vault" if "obsidian" in wp_style else "editor"],
    ]
    badge_map = {
        "mail": badges.get("mail"),
        "reminders": badges.get("reminders"),
        "home": badges.get("home"),
    }
    for r_i in range(rows):
        for c_i in range(cols):
            k = grid_kinds[r_i][c_i]
            _draw_app_icon(c_i, r_i, k, badge_map.get(k))

    # 4. Frosted "Q Search" pill
    d.rounded_rectangle([332, 1468, 528, 1528], radius=30, fill=(255, 255, 255, 52))
    _draw_centered_text(d, 430, 1484, "Search", load_font(25, "semibold", "sans"), (245, 248, 255, 235))

    # 5. Frosted Glass Bottom Dock + 4 Dock Apps
    d.rounded_rectangle([38, 1586, w - 38, 1796], radius=56, fill=(245, 248, 255, 48), outline=(255, 255, 255, 72), width=2)
    dock_y = 1618
    dock_specs = [
        ("phone", (76, 232, 100), (34, 188, 62), badges.get("phone")),
        ("safari", (252, 253, 255), (240, 244, 250), None),
        ("msg", (82, 236, 108), (38, 194, 66), badges.get("msg")),
        ("music", (255, 86, 114), (238, 34, 72), None),
    ]
    for di, (dk, c0, c1, bval) in enumerate(dock_specs):
        dx = start_x + di * (icon_sz + gap_x)
        dy = dock_y
        dcx, dcy = dx + icon_sz * 0.5, dy + icon_sz * 0.5
        tile_g = _gradient_bg(icon_sz, icon_sz, "#{:02X}{:02X}{:02X}".format(*c0), "#{:02X}{:02X}{:02X}".format(*c1))
        tile_g.putalpha(_rounded_mask(icon_sz, icon_sz, 34))
        img.alpha_composite(tile_g, (dx, dy))
        if dk == "phone":
            d.arc((dx + 34, dy + 34, dx + 116, dy + 116), 95, 255, fill=(255, 255, 255, 255), width=22)
        elif dk == "safari":
            d.ellipse((dx + 18, dy + 18, dx + 130, dy + 130), fill=(36, 154, 252, 255))
            d.polygon([(dcx + 34, dcy - 34), (dcx + 12, dcy + 12), (dcx - 12, dcy - 12)], fill=(255, 68, 58, 255))
            d.polygon([(dcx - 34, dcy + 34), (dcx + 12, dcy + 12), (dcx - 12, dcy - 12)], fill=(255, 255, 255, 255))
        elif dk == "msg":
            d.ellipse((dx + 24, dy + 30, dx + 124, dy + 112), fill=(255, 255, 255, 255))
            d.polygon([(dx + 34, dy + 94), (dx + 26, dy + 122), (dx + 60, dy + 106)], fill=(255, 255, 255, 255))
        elif dk == "music":
            d.rectangle([dx + 54, dy + 38, dx + 68, dy + 104], fill=(255, 255, 255, 255))
            d.rectangle([dx + 96, dy + 30, dx + 110, dy + 96], fill=(255, 255, 255, 255))
            d.polygon([(dx + 54, dy + 38), (dx + 110, dy + 28), (dx + 110, dy + 46), (dx + 54, dy + 56)], fill=(255, 255, 255, 255))
            d.ellipse((dx + 36, dy + 90, dx + 68, dy + 116), fill=(255, 255, 255, 255))
            d.ellipse((dx + 78, dy + 82, dx + 110, dy + 108), fill=(255, 255, 255, 255))

        if bval:
            f_bg = load_font(26, weight="bold", family="sans")
            bw, _, _ = measure_tracked_text(str(bval), f_bg, tracking_em=-0.02)
            pill_w = max(48, int(bw + 24))
            bx1 = dx + icon_sz + 14
            bx0 = bx1 - pill_w
            by0 = dy - 14
            by1 = by0 + 44
            d.rounded_rectangle([bx0, by0, bx1, by1], radius=22, fill=(255, 59, 48, 255))
            _draw_centered_text(d, (bx0 + bx1) * 0.5, by0 + 6, str(bval), f_bg, (255, 255, 255, 255))

    # Home indicator pill at very bottom
    d.rounded_rectangle([300, h - 30, 560, h - 18], radius=6, fill=(255, 255, 255, 195))

    return img


def build_orbit_icon(icon_cfg: dict[str, Any], size: int = 384) -> Image.Image:
    """Build crisp high-DPI orbiting productivity icon for Scene 7 (Notion Office/Google or Obsidian Knowledge icons)."""
    itype = str(icon_cfg.get("type", "word_w")).lower()
    bg_hex = icon_cfg.get("bg", "#2B6CB0")
    label = str(icon_cfg.get("label", "W"))
    c = hex_to_rgb_u8(bg_hex)
    c_dark = _lerp_rgb(c, (12, 16, 26), 0.25)
    c_light = _lerp_rgb(c, (255, 255, 255), 0.28)

    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(img, "RGBA")
    cx, cy = size * 0.5, size * 0.5

    if itype == "word_w":
        # Back document sheet with crisp blue lines
        d.rounded_rectangle([int(size * 0.44), int(size * 0.20), int(size * 0.86), int(size * 0.80)], radius=16, fill=(246, 250, 255, 255), outline=c + (255,), width=10)
        for row in range(5):
            ly = int(size * (0.31 + row * 0.095))
            d.line([(int(size * 0.52), ly), (int(size * 0.78), ly)], fill=c + (245,), width=10)
        # Front tilted blue perspective cover with bold white 'W'
        cover = [(int(size * 0.14), int(size * 0.19)), (int(size * 0.58), int(size * 0.13)), (int(size * 0.58), int(size * 0.87)), (int(size * 0.14), int(size * 0.81))]
        d.polygon(cover, fill=c + (255,))
        _draw_centered_text(d, size * 0.36, size * 0.35, label, load_font(int(size * 0.30), "bold", "grotesk"), (255, 255, 255, 255))

    elif itype == "docs_sheet":
        # Blue folded-corner Google Docs sheet with 3 clean white lines
        x0, y0, x1, y1 = int(size * 0.22), int(size * 0.12), int(size * 0.78), int(size * 0.88)
        fold = int(size * 0.17)
        d.polygon([(x0, y0), (x1 - fold, y0), (x1, y0 + fold), (x1, y1), (x0, y1)], fill=c + (255,))
        d.polygon([(x1 - fold, y0), (x1, y0 + fold), (x1 - fold, y0 + fold)], fill=c_dark + (255,))
        for ri, rx_f in enumerate([0.66, 0.66, 0.52]):
            ly = int(size * (0.47 + ri * 0.115))
            d.rounded_rectangle([int(size * 0.34), ly - 9, int(size * rx_f), ly + 9], radius=9, fill=(255, 255, 255, 250))

    elif itype == "excel_x":
        # Back spreadsheet grid
        d.rounded_rectangle([int(size * 0.44), int(size * 0.20), int(size * 0.86), int(size * 0.80)], radius=16, fill=(246, 254, 248, 255), outline=c + (255,), width=10)
        for row in range(1, 5):
            ly = int(size * (0.20 + row * 0.12))
            d.line([(int(size * 0.46), ly), (int(size * 0.84), ly)], fill=c + (235,), width=8)
        d.line([(int(size * 0.65), int(size * 0.20)), (int(size * 0.65), int(size * 0.80))], fill=c + (235,), width=8)
        # Front green perspective cover with bold white 'X'
        cover = [(int(size * 0.14), int(size * 0.18)), (int(size * 0.58), int(size * 0.12)), (int(size * 0.58), int(size * 0.88)), (int(size * 0.14), int(size * 0.82))]
        d.polygon(cover, fill=c + (255,))
        _draw_centered_text(d, size * 0.36, size * 0.34, label, load_font(int(size * 0.30), "bold", "grotesk"), (255, 255, 255, 255))

    elif itype == "teams_t":
        # Two rounded teammate silhouettes behind + purple front 'T' tile
        d.ellipse((int(size * 0.66), int(size * 0.25), int(size * 0.82), int(size * 0.41)), fill=c_dark + (255,))
        d.rounded_rectangle([int(size * 0.60), int(size * 0.44), int(size * 0.88), int(size * 0.78)], radius=24, fill=c_dark + (255,))
        d.ellipse((int(size * 0.42), int(size * 0.17), int(size * 0.66), int(size * 0.41)), fill=c_light + (255,))
        d.rounded_rectangle([int(size * 0.32), int(size * 0.44), int(size * 0.74), int(size * 0.86)], radius=42, fill=c_light + (255,))
        d.rounded_rectangle([int(size * 0.12), int(size * 0.30), int(size * 0.54), int(size * 0.72)], radius=22, fill=c + (255,))
        _draw_centered_text(d, size * 0.33, size * 0.37, label, load_font(int(size * 0.27), "bold", "grotesk"), (255, 255, 255, 255))

    elif itype == "meet_cam":
        # 4-color Google Meet modern camera geometry
        x0, y0, x1, y1 = int(size * 0.14), int(size * 0.20), int(size * 0.68), int(size * 0.80)
        # Blue left bar
        d.rounded_rectangle([x0, y0 + 36, x0 + 52, y1], radius=16, fill=(66, 133, 244, 255))
        # Red top-left corner triangle
        d.polygon([(x0, y0 + 46), (x0 + 52, y0), (x0 + 52, y0 + 46)], fill=(234, 67, 53, 255))
        # Yellow top-right L
        d.rounded_rectangle([x0 + 44, y0, x1, y0 + 52], radius=14, fill=(251, 188, 4, 255))
        d.rectangle([x1 - 48, y0 + 24, x1, int(cy) + 6], fill=(251, 188, 4, 255))
        # Green bottom + right trapezoid lens
        d.rounded_rectangle([x0 + 44, y1 - 52, x1, y1], radius=14, fill=(52, 168, 83, 255))
        d.rectangle([x1 - 48, int(cy) - 4, x1, y1 - 12], fill=(52, 168, 83, 255))
        d.polygon([(x1 - 8, int(cy) - 18), (int(size * 0.88), y0 + 18), (int(size * 0.88), y1 - 18), (x1 - 8, int(cy) + 18)], fill=(0, 172, 71, 255))
        # Clean white inner aperture
        d.rectangle([x0 + 50, y0 + 50, x1 - 46, y1 - 50], fill=(255, 255, 255, 255))

    elif itype == "md_badge":
        # Obsidian Markdown badge tile with crisp "M↓" typography
        d.rounded_rectangle([int(size * 0.14), int(size * 0.22), int(size * 0.86), int(size * 0.78)], radius=36, fill=c + (255,))
        d.rounded_rectangle([int(size * 0.18), int(size * 0.26), int(size * 0.82), int(size * 0.74)], radius=28, outline=c_light + (185,), width=6)
        _draw_centered_text(d, size * 0.44, size * 0.35, label, load_font(int(size * 0.24), "bold", "grotesk"), (255, 255, 255, 255))
        # Down arrow right
        d.line([(int(size * 0.72), int(size * 0.36)), (int(size * 0.72), int(size * 0.62))], fill=(255, 255, 255, 245), width=12)
        d.polygon([(int(size * 0.63), int(size * 0.56)), (int(size * 0.81), int(size * 0.56)), (int(size * 0.72), int(size * 0.68))], fill=(255, 255, 255, 245))

    elif itype == "pdf_sheet":
        # Rose-red PDF folded document with white pill & clean lines
        x0, y0, x1, y1 = int(size * 0.21), int(size * 0.12), int(size * 0.79), int(size * 0.88)
        fold = int(size * 0.17)
        d.polygon([(x0, y0), (x1 - fold, y0), (x1, y0 + fold), (x1, y1), (x0, y1)], fill=c + (255,))
        d.polygon([(x1 - fold, y0), (x1, y0 + fold), (x1 - fold, y0 + fold)], fill=c_dark + (255,))
        d.rounded_rectangle([int(size * 0.29), int(size * 0.42), int(size * 0.71), int(size * 0.62)], radius=14, fill=(255, 255, 255, 245))
        _draw_centered_text(d, cx, size * 0.46, label, load_font(int(size * 0.12), "bold", "grotesk"), c + (255,))
        d.rounded_rectangle([int(size * 0.31), int(size * 0.70), int(size * 0.68), int(size * 0.745)], radius=8, fill=(255, 255, 255, 220))

    elif itype == "code_braces":
        # Cyan developer code card with bold "{}" + syntax lines
        d.rounded_rectangle([int(size * 0.15), int(size * 0.15), int(size * 0.85), int(size * 0.85)], radius=44, fill=c + (255,))
        d.rounded_rectangle([int(size * 0.22), int(size * 0.22), int(size * 0.78), int(size * 0.78)], radius=30, fill=c_dark + (120,))
        _draw_centered_text(d, cx, size * 0.30, label, load_font(int(size * 0.32), "bold", "grotesk"), (255, 255, 255, 255))

    elif itype == "link_nodes":
        # Violet glowing dual-node backlink badge
        d.rounded_rectangle([int(size * 0.15), int(size * 0.15), int(size * 0.85), int(size * 0.85)], radius=44, fill=c + (255,))
        p0 = (int(size * 0.34), int(size * 0.64))
        p1 = (int(size * 0.66), int(size * 0.36))
        d.line([p0, p1], fill=(255, 255, 255, 235), width=16)
        for px, py, pr in [(p0[0], p0[1], 32), (p1[0], p1[1], 36), (int(size * 0.34), int(size * 0.34), 22)]:
            d.line([(int(size * 0.34), int(size * 0.34)), p1], fill=(255, 255, 255, 165), width=9)
            d.ellipse((px - pr, py - pr, px + pr, py + pr), fill=(255, 255, 255, 255))

    else:
        # canvas_grid: Emerald infinite-canvas icon with 3 connected board cards
        d.rounded_rectangle([int(size * 0.15), int(size * 0.15), int(size * 0.85), int(size * 0.85)], radius=44, fill=c + (255,))
        d.line([(int(size * 0.36), int(size * 0.36)), (int(size * 0.66), int(size * 0.36))], fill=(255, 255, 255, 210), width=8)
        d.line([(int(size * 0.50), int(size * 0.36)), (int(size * 0.50), int(size * 0.68))], fill=(255, 255, 255, 210), width=8)
        d.rounded_rectangle([int(size * 0.24), int(size * 0.26), int(size * 0.46), int(size * 0.46)], radius=12, fill=(255, 255, 255, 252))
        d.rounded_rectangle([int(size * 0.54), int(size * 0.26), int(size * 0.76), int(size * 0.46)], radius=12, fill=(255, 255, 255, 225))
        d.rounded_rectangle([int(size * 0.32), int(size * 0.56), int(size * 0.68), int(size * 0.76)], radius=14, fill=(255, 255, 255, 252))

    # Subtle ambient contact shadow baked gently into sprite
    sh = img.split()[3].filter(ImageFilter.GaussianBlur(radius=10))
    sh_img = Image.new("RGBA", (size, size), (16, 22, 34, 0))
    sh_arr = (np.asarray(sh, dtype=np.float32) * 0.20).astype(np.uint8)
    sh_img.putalpha(Image.fromarray(sh_arr, mode="L"))
    out = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    out.alpha_composite(sh_img, (0, 10))
    out.alpha_composite(img)
    return out
