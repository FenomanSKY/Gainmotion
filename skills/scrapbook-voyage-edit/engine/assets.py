# [Modified by Gemini - 2026-12-08] High-DPI Tactile Punk-Zine Scrapbook Collage Assets for Gainmotion Skill #12 (scrapbook-voyage-edit)
import math
import pathlib
import random
import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter

from fonts import fit_font_size, get_font, hex_to_rgba, load_photo_cover


# ---------------------------------------------------------------------------
# Low-level tactile paper, cork, torn-edge, & halo-free shadow primitives
# ---------------------------------------------------------------------------

def _value_noise(h: int, w: int, grid_h: int, grid_w: int, seed: int) -> np.ndarray:
    rng = np.random.default_rng(seed)
    coarse = rng.random((grid_h, grid_w), dtype=np.float32)
    im = Image.fromarray((coarse * 255.0).astype(np.uint8), mode="L")
    up = im.resize((w, h), Image.Resampling.BICUBIC)
    return np.asarray(up, dtype=np.float32) / 255.0


def _paper_sheet(w: int, h: int, base_rgb, grain: float = 11.0, seed: int = 11) -> Image.Image:
    rng = np.random.default_rng(seed)
    n1 = _value_noise(h, w, max(6, h // 48), max(6, w // 48), seed)
    n2 = _value_noise(h, w, max(12, h // 12), max(12, w // 12), seed + 3)
    fine = rng.normal(0.0, grain, (h, w, 1)).astype(np.float32)
    arr = np.zeros((h, w, 3), dtype=np.float32)
    for c in range(3):
        arr[..., c] = base_rgb[c] + (n1 - 0.5) * 18.0 + (n2 - 0.5) * 10.0
    arr = np.clip(arr + fine, 0, 255).astype(np.uint8)
    return Image.fromarray(arr, mode="RGB").convert("RGBA")


def _torn_mask(w: int, h: int, margin: int = 12, amp: float = 6.5, seed: int = 7) -> Image.Image:
    rng = np.random.default_rng(seed)
    pts = []
    step = 9
    for x in range(margin, w - margin, step):
        y = margin + rng.uniform(-amp, amp) + math.sin(x * 0.055 + seed) * (amp * 0.45)
        pts.append((x, max(2, min(h - 3, y))))
    for y in range(margin, h - margin, step):
        x = (w - margin) + rng.uniform(-amp, amp) + math.cos(y * 0.05 + seed) * (amp * 0.45)
        pts.append((max(2, min(w - 3, x)), y))
    for x in range(w - margin, margin, -step):
        y = (h - margin) + rng.uniform(-amp, amp) + math.sin(x * 0.06 + seed * 2) * (amp * 0.45)
        pts.append((x, max(2, min(h - 3, y))))
    for y in range(h - margin, margin, -step):
        x = margin + rng.uniform(-amp, amp) + math.cos(y * 0.055 + seed * 3) * (amp * 0.45)
        pts.append((max(2, min(w - 3, x)), y))
    mask = Image.new("L", (w, h), 0)
    ImageDraw.Draw(mask).polygon(pts, fill=255)
    return mask.filter(ImageFilter.GaussianBlur(0.6))


def _add_shadow(im: Image.Image, offset=(12, 16), blur: int = 14, opacity: float = 0.52) -> Image.Image:
    pad = blur * 2 + max(abs(offset[0]), abs(offset[1])) + 6
    nw, nh = im.width + pad * 2, im.height + pad * 2
    out = Image.new("RGBA", (nw, nh), (0, 0, 0, 0))
    a = im.getchannel("A")
    sh_a = Image.fromarray(np.clip(np.asarray(a, dtype=np.float32) * opacity, 0, 255).astype(np.uint8), mode="L")
    sh_full = Image.new("L", (nw, nh), 0)
    sh_full.paste(sh_a, (pad + offset[0], pad + offset[1]))
    sh_full = sh_full.filter(ImageFilter.GaussianBlur(blur))
    sh = Image.new("RGBA", (nw, nh), (14, 9, 6, 255))
    sh.putalpha(sh_full)
    out.alpha_composite(sh)
    out.alpha_composite(im, (pad, pad))
    return out


def _grade_story_photo(im: Image.Image, warmth: float = 1.05, sat: float = 1.09, contrast: float = 1.08) -> Image.Image:
    rgb = im.convert("RGB")
    rgb = ImageEnhance.Contrast(rgb).enhance(contrast)
    rgb = ImageEnhance.Color(rgb).enhance(sat)
    arr = np.asarray(rgb, dtype=np.float32)
    arr[..., 0] = np.clip(arr[..., 0] * warmth + 3.5, 0, 255)
    arr[..., 1] = np.clip(arr[..., 1] * (0.5 + 0.5 * warmth) + 2.0, 0, 255)
    arr[..., 2] = np.clip(arr[..., 2] * (2.0 - warmth) + 2.0, 0, 255)
    out = Image.fromarray(arr.astype(np.uint8), mode="RGB").convert("RGBA")
    if im.mode == "RGBA":
        out.putalpha(im.getchannel("A"))
    return out


# ---------------------------------------------------------------------------
# 1. Five Richly Contrasting Tactile Collage Zone Backdrops (01b Craft!)
# ---------------------------------------------------------------------------

def make_zone_board_tile(w: int = 1024, h: int = 1024, zone: str = "desk", seed: int = 101) -> Image.Image:
    """Rich organic tactile scrapbook/cutting-mat/blueprint/chart surface per story zone."""
    rng = np.random.default_rng(seed)
    n_big = _value_noise(h, w, 14, 14, seed)
    n_med = _value_noise(h, w, 46, 46, seed + 7)
    n_fin = _value_noise(h, w, 150, 150, seed + 13)
    speck = rng.normal(0.0, 11.5, (h, w, 1)).astype(np.float32)

    if zone == "desk":
        base = np.array([152.0, 110.0, 74.0], dtype=np.float32)
        grid_col = (84, 54, 34, 42)
    elif zone == "cobalt":
        # Rich vintage aviation blueprint denim-cobalt sky
        base = np.array([56.0, 108.0, 158.0], dtype=np.float32)
        grid_col = (214, 238, 255, 42)
    elif zone == "nautical":
        # Deep indigo-teal vintage sea chart
        base = np.array([34.0, 74.0, 102.0], dtype=np.float32)
        grid_col = (165, 226, 236, 38)
    elif zone == "sunset":
        # Warm terracotta / coral-gold sunset scrapbook board
        base = np.array([156.0, 78.0, 62.0], dtype=np.float32)
        grid_col = (252, 214, 148, 38)
    elif zone == "stage":
        # Rich warm golden-crimson ballroom spotlight corkboard
        base = np.array([138.0, 96.0, 56.0], dtype=np.float32)
        grid_col = (248, 212, 124, 40)
    else:
        base = np.array([144.0, 106.0, 74.0], dtype=np.float32)
        grid_col = (80, 56, 36, 36)

    arr = np.zeros((h, w, 3), dtype=np.float32)
    for c in range(3):
        arr[..., c] = base[c] + (n_big - 0.5) * 32.0 + (n_med - 0.5) * 22.0 + (n_fin - 0.5) * 16.0

    if zone == "desk":
        # Subtle warm wood grain planks
        for y in range(0, h, 128):
            arr[max(0, y - 2):min(h, y + 3), :, :] *= 0.72
        plank_var = rng.uniform(-8.0, 8.0, (h // 128 + 1, 1, 1)).astype(np.float32)
        for idx in range(h // 128):
            arr[idx * 128:(idx + 1) * 128] += plank_var[idx]
    else:
        fleck = rng.random((h, w))
        arr[fleck > 0.965] *= 0.72
        arr[fleck < 0.025] = np.clip(arr[fleck < 0.025] * 1.15 + 10.0, 0, 255)

    arr = np.clip(arr + speck, 0, 255).astype(np.uint8)
    im = Image.fromarray(arr, mode="RGB").convert("RGBA")

    ov = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    od = ImageDraw.Draw(ov)
    step = 64
    for x in range(0, w, step):
        od.line((x, 0, x, h), fill=grid_col, width=2 if x % 256 == 0 else 1)
    for y in range(0, h, step):
        od.line((0, y, w, y), fill=grid_col, width=2 if y % 256 == 0 else 1)
    if zone in ("cobalt", "nautical"):
        # Vintage rhumb-line / latitude-longitude crosshair accents
        for cx in (256, 768):
            for cy in (256, 768):
                od.ellipse((cx - 90, cy - 90, cx + 90, cy + 90), outline=grid_col, width=2)
                od.line((cx - 115, cy, cx + 115, cy), fill=grid_col, width=1)
                od.line((cx, cy - 115, cx, cy + 115), fill=grid_col, width=1)
    im.alpha_composite(ov)
    return im


# ---------------------------------------------------------------------------
# 2. Tactile Punk-Zine Travel Clippings, Washi Tape & 35mm Filmstrips (0 EXIF!)
# ---------------------------------------------------------------------------

def make_washi_tape_pack() -> list[Image.Image]:
    specs = [
        ((236, 200, 128), "plain", (206, 168, 98)),
        ((224, 58, 72), "stripe", (254, 236, 228)),
        ((250, 212, 62), "diag", (34, 26, 22)),
        ((64, 156, 198), "dots", (236, 248, 255)),
        ((244, 238, 224), "grid", (162, 148, 132)),
        ((242, 118, 86), "stripe", (255, 244, 230)),
    ]
    out = []
    for idx, (col, pat, acc) in enumerate(specs):
        w, h = 320, 74
        im = _paper_sheet(w, h, col, grain=8.0, seed=200 + idx)
        d = ImageDraw.Draw(im)
        if pat == "stripe":
            for y in range(10, h, 14):
                d.line((0, y, w, y), fill=(*acc, 165), width=4)
        elif pat == "diag":
            for x in range(-h, w + h, 26):
                d.line((x, h, x + h, 0), fill=(*acc, 170), width=8)
        elif pat == "dots":
            for y in range(14, h - 8, 20):
                for x in range(16, w - 12, 24):
                    d.ellipse((x - 4, y - 4, x + 4, y + 4), fill=(*acc, 185))
        elif pat == "grid":
            for x in range(0, w, 18):
                d.line((x, 0, x, h), fill=(*acc, 125), width=1)
            for y in range(0, h, 18):
                d.line((0, y, w, y), fill=(*acc, 125), width=1)
        rng = np.random.default_rng(220 + idx)
        pts = [(int(rng.uniform(4, 18)), y) for y in range(3, h - 3, 6)]
        pts.append((w - 14, h - 4))
        for y in range(h - 4, 3, -6):
            pts.append((int(w - rng.uniform(4, 18)), y))
        pts.append((10, 4))
        mask = Image.new("L", (w, h), 0)
        ImageDraw.Draw(mask).polygon(pts, fill=218)
        im.putalpha(mask.filter(ImageFilter.GaussianBlur(0.5)))
        out.append(im)
    return out


def make_voyage_zine_clippings() -> list[Image.Image]:
    """Dense travel, air-mail, nautical, festival & love-letter zine clippings — 0 EXIF jargon!"""
    out = []

    # 1. Torn newspaper/journal clippings
    for k, (headline, sub) in enumerate([
        ("MORNING LETTER", "Folded with ink and sent across the sky..."),
        ("AIR MAIL GAZETTE", "Clear clouds ahead, racing to see your face."),
        ("SEA LOGBOOK", "Sailing past the lighthouse toward the harbor."),
        ("SUNSET POST", "Golden rooftops, balloons rising at dusk."),
    ]):
        w, h = 420, 310
        im = _paper_sheet(w, h, (240 - k * 4, 232 - k * 4, 214 - k * 4), grain=11.0, seed=300 + k)
        d = ImageDraw.Draw(im)
        d.rectangle((22, 22, w - 22, 74), fill=(26, 22, 24, 238))
        d.text((34, 30), headline, font=get_font("impact", 33), fill=(250, 242, 222, 255))
        d.line((22, 86, w - 22, 86), fill=(208, 46, 58, 228), width=4)
        d.text((28, 98), sub, font=get_font("serif_italic", 19), fill=(44, 36, 34, 238))
        for row in range(136, h - 30, 18):
            lw = int((w - 60) * (0.70 + 0.26 * math.sin(row * 0.22 + k)))
            d.line((28, row, 28 + lw, row), fill=(86, 76, 68, 120), width=4)
        if k % 2 == 0:
            d.ellipse((w - 114, h - 112, w - 26, h - 24), outline=(146, 94, 58, 95), width=5)
        im.putalpha(_torn_mask(w, h, margin=12, amp=7.0, seed=310 + k))
        out.append(_add_shadow(im, offset=(8, 10), blur=10, opacity=0.40))

    # 2. Handwritten notebook scraps
    notes = [
        ("PAGE 01", ["used to run around,", "now every road leads", "straight to you..."]),
        ("FLIGHT 04", ["got your photograph", "tucked inside this", "paper plane wing."]),
        ("PIER 09", ["ocean waves & light,", "sailing through the", "blue to find you."]),
        ("DELIVERED", ["all I ever wanna be", "is somebody special", "right next to you."]),
    ]
    for k, (dt, lines) in enumerate(notes):
        w, h = 360, 275
        im = _paper_sheet(w, h, (250, 245, 232), grain=8.0, seed=340 + k)
        d = ImageDraw.Draw(im)
        for y in range(54, h - 18, 34):
            d.line((18, y, w - 18, y), fill=(122, 168, 214, 130), width=2)
        d.line((58, 14, 58, h - 14), fill=(216, 86, 94, 155), width=2)
        d.text((70, 22), dt, font=get_font("mono_bold", 22), fill=(202, 42, 56, 240))
        yy = 62
        for ln in lines:
            d.text((70, yy), ln, font=get_font("script", 24), fill=(34, 32, 42, 242))
            yy += 42
        im.putalpha(_torn_mask(w, h, margin=10, amp=6.0, seed=350 + k))
        out.append(_add_shadow(im, offset=(7, 9), blur=9, opacity=0.38))

    # 3. Vintage boarding pass, ferry ticket, festival pass & airmail stamp card
    for k, (title, code, bg) in enumerate([
        ("BOARDING PASS · SKY", "GATE 04 · EXPRESS", (244, 206, 108)),
        ("FERRY TICKET · SEA", "HARBOR · PIER 09", (118, 194, 212)),
        ("AIR MAIL · PAR AVION", "PRIORITY TO YOU", (242, 236, 224)),
        ("FESTIVAL PASS · LIVE", "SUNSET TERRACE", (236, 106, 96)),
    ]):
        w, h = 390, 176
        im = _paper_sheet(w, h, bg, grain=9.0, seed=370 + k)
        d = ImageDraw.Draw(im)
        d.rectangle((14, 14, w - 14, h - 14), outline=(30, 22, 20, 215), width=3)
        d.rectangle((22, 22, w - 22, h - 22), outline=(30, 22, 20, 130), width=1)
        if k == 2:
            for x in range(14, w - 20, 28):
                c = (208, 44, 58, 230) if (x // 28) % 2 == 0 else (46, 94, 172, 230)
                d.polygon([(x, 14), (x + 14, 14), (x + 4, 28), (x - 10, 28)], fill=c)
                d.polygon([(x, h - 28), (x + 14, h - 28), (x + 4, h - 14), (x - 10, h - 14)], fill=c)
        d.text((34, 46), title, font=get_font("impact", 28), fill=(24, 18, 18, 245))
        d.text((34, 96), code, font=get_font("mono_bold", 20), fill=(48, 36, 32, 230))
        mask = Image.new("L", (w, h), 255)
        md = ImageDraw.Draw(mask)
        md.ellipse((-18, h // 2 - 22, 22, h // 2 + 22), fill=0)
        md.ellipse((w - 22, h // 2 - 22, w + 18, h // 2 + 22), fill=0)
        im.putalpha(mask)
        out.append(_add_shadow(im, offset=(7, 9), blur=8, opacity=0.40))

    # 4. Punk halftone / colorful graphic scraps
    for k, (c1, c2) in enumerate([
        ((224, 54, 72), (252, 236, 202)),
        ((28, 42, 68), (252, 216, 76)),
        ((42, 134, 162), (238, 250, 255)),
        ((244, 178, 56), (34, 26, 22)),
    ]):
        w, h = 270, 270
        im = _paper_sheet(w, h, c1, grain=10.0, seed=385 + k)
        d = ImageDraw.Draw(im)
        for y in range(18, h - 14, 18):
            for x in range(18, w - 14, 18):
                r = 2 + int(3.2 * (1.0 - y / h))
                d.ellipse((x - r, y - r, x + r, y + r), fill=(*c2, 160))
        im.putalpha(_torn_mask(w, h, margin=12, amp=8.0, seed=392 + k))
        out.append(_add_shadow(im, offset=(6, 8), blur=8, opacity=0.38))

    return out


def make_contact_strip_texture(photo_paths: list[pathlib.Path]) -> Image.Image:
    """Continuous 35mm Kodak filmstrip ribbon filled with curated story photos."""
    n = min(6, len(photo_paths))
    fw, fh = 220, 165
    gap = 18
    strip_h = fh + 74
    strip_w = n * (fw + gap) + gap
    im = Image.new("RGBA", (strip_w, strip_h), (20, 17, 15, 248))
    d = ImageDraw.Draw(im)
    for x in range(12, strip_w - 10, 32):
        d.rounded_rectangle((x, 10, x + 18, 26), radius=3, fill=(0, 0, 0, 0))
        d.rounded_rectangle((x, strip_h - 26, x + 18, strip_h - 10), radius=3, fill=(0, 0, 0, 0))
    f_edge = get_font("mono_bold", 12)
    for i in range(n):
        x0 = gap + i * (fw + gap)
        ph = _grade_story_photo(load_photo_cover(photo_paths[i % len(photo_paths)], fw, fh, focus_y=0.25))
        im.paste(ph, (x0, 37))
        d.rectangle((x0, 37, x0 + fw, 37 + fh), outline=(55, 45, 36, 220), width=2)
        d.text((x0 + 6, 27), f"KODAK GOLD 200   VOYAGE {i+1:02d}A", font=f_edge, fill=(244, 182, 76, 225))
        d.text((x0 + 6, strip_h - 38), f"AIR MAIL ROLL · #{i+1:02d}", font=f_edge, fill=(244, 182, 76, 200))
    return im


# ---------------------------------------------------------------------------
# 3. Tactile Scrapbook Voyage Props (Built 100% in 01b Collage Craft!)
# ---------------------------------------------------------------------------

def make_collage_love_letter(recipient: str = "Dear You,") -> Image.Image:
    """Rich air-mail lined scrapbook stationery with deckled edges, wax/heart stamp & airmail trim."""
    w, h = 1120, 740
    im = _paper_sheet(w, h, (250, 243, 226), grain=8.5, seed=501)
    d = ImageDraw.Draw(im)
    # Classic red/blue airmail diagonal stripes along top & bottom edges
    for x in range(20, w - 24, 44):
        c = (212, 42, 56, 235) if (x // 44) % 2 == 0 else (44, 96, 174, 235)
        d.polygon([(x, 18), (x + 24, 18), (x + 12, 38), (x - 12, 38)], fill=c)
        d.polygon([(x, h - 38), (x + 24, h - 38), (x + 12, h - 18), (x - 12, h - 18)], fill=c)
    # Notebook rule lines
    for y in (228, 336, 444, 552, 646):
        d.line((76, y, w - 76, y), fill=(138, 170, 206, 145), width=3)
    d.line((110, 52, 110, h - 52), fill=(216, 88, 96, 130), width=3)
    # Recipient greeting
    d.text((134, 96), recipient, font=get_font("script", 64), fill=(198, 38, 54, 250))
    # Postage stamp + wavy cancellation lines top-right
    sx0, sy0, sx1, sy1 = w - 216, 62, w - 66, 212
    d.rectangle((sx0, sy0, sx1, sy1), fill=(208, 42, 58, 242), outline=(250, 244, 232, 255), width=6)
    d.text(((sx0 + sx1) // 2, sy0 + 48), "AIR MAIL", font=get_font("mono_bold", 20), fill=(254, 244, 234, 248), anchor="mm")
    d.text(((sx0 + sx1) // 2, sy0 + 104), "TO YOU", font=get_font("impact", 34), fill=(254, 224, 118, 255), anchor="mm")
    for k in range(3):
        wy = 104 + k * 24
        pts = [(w - 350 + i * 16, wy + int(6 * math.sin(i * 0.9))) for i in range(9)]
        d.line(pts, fill=(46, 38, 36, 170), width=3)
    d.ellipse((w - 436, 86, w - 344, 178), outline=(46, 38, 36, 175), width=4)
    d.text((w - 390, 132), "EXPRESS", font=get_font("mono_bold", 15), fill=(46, 38, 36, 185), anchor="mm")

    im.putalpha(_torn_mask(w, h, margin=12, amp=6.5, seed=505))
    return _add_shadow(im, offset=(14, 18), blur=16, opacity=0.52)


def make_live_ink_line(text: str, color=(28, 38, 66, 252), fsize: int = 62) -> Image.Image:
    """Crisp handwritten ink strip animated via u_reveal_x synchronized to the moving pen nib."""
    font = get_font("script", fsize)
    dummy = ImageDraw.Draw(Image.new("RGBA", (16, 16)))
    bb = dummy.textbbox((0, 0), text, font=font)
    tw, th = bb[2] - bb[0], bb[3] - bb[1]
    pad_x, pad_y = 20, 18
    im = Image.new("RGBA", (tw + pad_x * 2, th + pad_y * 2), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.text((pad_x - bb[0], pad_y - bb[1]), text, font=font, fill=color)
    return im


def make_collage_fountain_pen() -> Image.Image:
    """Tactile crimson & brass vintage fountain pen with nib anchored cleanly near bottom-left."""
    w, h = 420, 420
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    # Nib tip at (48, 372), barrel extends toward (372, 48)
    d.polygon([(48, 372), (108, 342), (78, 312)], fill=(238, 198, 92, 255), outline=(48, 34, 18, 250), width=4)
    d.line((48, 372, 92, 328), fill=(42, 30, 18, 255), width=4)
    # Grip collar
    d.polygon([(82, 308), (114, 340), (154, 300), (122, 268)], fill=(34, 28, 30, 255), outline=(244, 208, 114, 250), width=4)
    # Crimson lacquer barrel
    d.polygon([(124, 266), (156, 298), (366, 88), (334, 56)], fill=(196, 32, 48, 255), outline=(36, 18, 22, 255), width=5)
    # Gold clip & bands
    d.line((150, 260, 326, 84), fill=(252, 220, 134, 175), width=8)
    d.line((258, 126, 336, 48), fill=(246, 204, 102, 255), width=10)
    return _add_shadow(im, offset=(12, 16), blur=12, opacity=0.48)


def make_collage_origami_plane() -> Image.Image:
    """Tactile folded newspaper & air-mail stripe origami paper airplane (faces right +X!)."""
    w, h = 680, 400
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    # Build textured cream/newsprint upper wing & shaded inner fold
    tex = _paper_sheet(w, h, (248, 240, 222), grain=9.0, seed=530)
    td = ImageDraw.Draw(tex)
    # Vintage airmail diagonal stripes & faux print lines on wing
    for y in range(60, h - 40, 22):
        td.line((40, y, w - 60, y - 35), fill=(116, 104, 90, 68), width=3)
    for x in range(80, 520, 46):
        c = (212, 42, 56, 215) if (x // 46) % 2 == 0 else (44, 96, 174, 215)
        td.polygon([(x, 86), (x + 22, 82), (x + 12, 108), (x - 10, 112)], fill=c)

    # Upper wing polygon (nose at right (632, 172))
    m_top = Image.new("L", (w, h), 0)
    top_pts = [(52, 118), (632, 172), (162, 222)]
    ImageDraw.Draw(m_top).polygon(top_pts, fill=255)
    top_wing = tex.copy()
    top_wing.putalpha(m_top)
    im.alpha_composite(top_wing)

    d = ImageDraw.Draw(im)
    # Inner dark crease fuselage
    mid_pts = [(162, 222), (632, 172), (194, 302)]
    d.polygon(mid_pts, fill=(182, 166, 144, 252), outline=(36, 28, 24, 245), width=5)
    # Lower folded belly fin
    bot_pts = [(194, 302), (632, 172), (288, 256)]
    d.polygon(bot_pts, fill=(214, 198, 174, 252), outline=(36, 28, 24, 245), width=5)
    # Lower far wing peek
    far_pts = [(88, 256), (632, 172), (162, 222)]
    d.polygon(far_pts, fill=(238, 228, 206, 252), outline=(36, 28, 24, 245), width=5)
    # Crisp hand-cut outline around top wing
    d.polygon(top_pts, outline=(32, 24, 22, 250), width=6)
    # Little crimson heart stamp on wing
    hx, hy = 274, 174
    d.ellipse((hx - 18, hy - 14, hx + 2, hy + 6), fill=(216, 38, 56, 250))
    d.ellipse((hx - 2, hy - 14, hx + 18, hy + 6), fill=(216, 38, 56, 250))
    d.polygon([(hx - 17, hy), (hx + 17, hy), (hx, hy + 22)], fill=(216, 38, 56, 250))
    return _add_shadow(im, offset=(14, 18), blur=14, opacity=0.50)


def make_collage_clouds_pack() -> list[Image.Image]:
    """3 rich torn-paper & halftone collage clouds (NO flat kids clipart!)."""
    out = []
    specs = [
        (680, 320, (246, 240, 226), (176, 196, 218), 551),
        (560, 280, (242, 236, 222), (212, 184, 146), 552),
        (620, 300, (248, 244, 234), (154, 188, 218), 553),
    ]
    for w, h, base_c, dot_c, seed in specs:
        sheet = _paper_sheet(w, h, base_c, grain=9.0, seed=seed)
        sd = ImageDraw.Draw(sheet)
        # Subtle vintage newsprint/halftone lower shading
        for y in range(int(h * 0.56), h - 18, 14):
            for x in range(28, w - 28, 14):
                r = 2 + int(2.6 * ((y - h * 0.56) / (h * 0.44)))
                sd.ellipse((x - r, y - r, x + r, y + r), fill=(*dot_c, 130))
        mask = Image.new("L", (w, h), 0)
        md = ImageDraw.Draw(mask)
        # Multi-lobe collage cloud silhouette with jagged paper-cut base
        lobes = [
            (w * 0.24, h * 0.56, w * 0.19, h * 0.28),
            (w * 0.44, h * 0.42, w * 0.24, h * 0.34),
            (w * 0.65, h * 0.48, w * 0.21, h * 0.31),
            (w * 0.78, h * 0.60, w * 0.16, h * 0.23),
        ]
        for cx, cy, rx, ry in lobes:
            md.ellipse((cx - rx, cy - ry, cx + rx, cy + ry), fill=255)
        md.rectangle((w * 0.16, h * 0.54, w * 0.84, h * 0.84), fill=255)
        # Torn bottom edge bite
        rng = np.random.default_rng(seed + 10)
        bite = [(0, h), (0, int(h * 0.80))]
        for x in range(0, w + 12, 12):
            bite.append((x, int(h * 0.82 + rng.uniform(-7, 7))))
        bite.append((w, h))
        md.polygon(bite, fill=0)
        sheet.putalpha(mask.filter(ImageFilter.GaussianBlur(0.7)))
        # Crisp torn-paper cream rim
        out.append(_add_shadow(sheet, offset=(10, 14), blur=12, opacity=0.42))
    return out


def make_collage_ocean_waves() -> list[Image.Image]:
    """3 tactile torn-paper indigo/teal collage wave bands with newsprint texture & jagged foam crest."""
    configs = [
        ((38, 108, 144), (24, 72, 104), 5.5, 0.2, 610),
        ((28, 92, 128),  (18, 56, 86),  6.8, 1.4, 620),
        ((22, 74, 108),  (12, 42, 68),  8.2, 2.7, 630),
    ]
    out = []
    w, h = 1680, 340
    for top_c, bot_c, freq, phase, seed in configs:
        im = _paper_sheet(w, h, top_c, grain=10.5, seed=seed)
        arr = np.asarray(im, dtype=np.float32)
        yy = np.linspace(0.0, 1.0, h, dtype=np.float32)[:, None, None]
        for c in range(3):
            arr[..., c] = np.clip(arr[..., c] * (1.0 - 0.35 * yy[..., 0]) + bot_c[c] * 0.35 * yy[..., 0], 0, 255)
        im = Image.fromarray(arr.astype(np.uint8), mode="RGBA")
        d = ImageDraw.Draw(im)
        # Vintage woodcut/zine horizontal wave etch lines
        for row in range(110, h - 18, 22):
            pts = [(x, row + int(8 * math.sin(x * 0.014 + row * 0.1 + phase))) for x in range(0, w + 24, 24)]
            d.line(pts, fill=(182, 232, 244, 64), width=3)

        # Deckled torn-paper foam wave crest
        rng = np.random.default_rng(seed + 5)
        crest = []
        for x in range(0, w + 10, 10):
            ang = (x / w) * freq * 2.0 * math.pi + phase
            y = 76 + 34 * math.sin(ang) + 12 * math.cos(ang * 2.1) + rng.uniform(-4.5, 4.5)
            crest.append((x, int(y)))
        mask = Image.new("L", (w, h), 0)
        ImageDraw.Draw(mask).polygon(crest + [(w, h), (0, h)], fill=255)
        # Thick torn cream-white paper fiber foam border along crest
        d.line(crest, fill=(248, 244, 234, 248), width=18, joint="curve")
        d.line([(x, y + 12) for (x, y) in crest], fill=(138, 208, 226, 175), width=7, joint="curve")
        im.putalpha(mask.filter(ImageFilter.GaussianBlur(0.5)))
        out.append(_add_shadow(im, offset=(0, -8), blur=10, opacity=0.38))
    return out


def make_collage_sailboat() -> Image.Image:
    """Rich tactile scrapbook paper-craft sailboat carrying a crimson-heart airmail letter on its sail."""
    w, h = 620, 620
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)

    # Mast & pennant
    d.rectangle((296, 66, 314, 434), fill=(72, 46, 32, 255), outline=(28, 18, 14, 255), width=3)
    d.polygon([(314, 70), (398, 92), (314, 114)], fill=(214, 42, 58, 252), outline=(30, 18, 18, 245), width=4)

    # Main right sail (textured warm cream paper with crimson/navy stripes + heart badge)
    main_tex = _paper_sheet(w, h, (250, 242, 224), grain=9.0, seed=641)
    md = ImageDraw.Draw(main_tex)
    for y in range(130, 410, 42):
        col = (212, 46, 60, 210) if (y // 42) % 2 == 0 else (48, 96, 168, 195)
        md.line((316, y, 540, y), fill=col, width=14)
    m_main = Image.new("L", (w, h), 0)
    main_pts = [(316, 102), (528, 396), (316, 408)]
    ImageDraw.Draw(m_main).polygon(main_pts, fill=255)
    main_tex.putalpha(m_main)
    im.alpha_composite(main_tex)
    d.polygon(main_pts, outline=(32, 24, 22, 252), width=6)

    # Left jib sail (punk-yellow textured paper)
    jib_tex = _paper_sheet(w, h, (248, 212, 74), grain=9.0, seed=642)
    m_jib = Image.new("L", (w, h), 0)
    jib_pts = [(290, 134), (118, 396), (290, 402)]
    ImageDraw.Draw(m_jib).polygon(jib_pts, fill=255)
    jib_tex.putalpha(m_jib)
    im.alpha_composite(jib_tex)
    d.polygon(jib_pts, outline=(32, 24, 22, 252), width=6)

    # Mini airmail love letter pinned onto the jib sail!
    d.rounded_rectangle((176, 286, 272, 352), radius=5, fill=(252, 246, 234, 255), outline=(34, 26, 24, 245), width=4)
    d.line([(178, 288), (224, 322), (270, 288)], fill=(198, 42, 56, 240), width=4)
    d.ellipse((214, 312, 234, 332), fill=(214, 36, 54, 255))

    # Sturdy crimson & navy paper-craft hull with portholes
    hull_pts = [(74, 422), (548, 422), (484, 540), (138, 540)]
    d.polygon(hull_pts, fill=(198, 38, 54, 255), outline=(28, 20, 20, 255), width=7)
    d.polygon([(94, 464), (528, 464), (504, 502), (118, 502)], fill=(28, 46, 78, 252))
    d.line((84, 462, 538, 462), fill=(250, 220, 118, 250), width=6)
    for px in (200, 310, 420):
        d.ellipse((px - 18, 466, px + 18, 502), fill=(252, 232, 146, 255), outline=(28, 20, 20, 250), width=4)

    return _add_shadow(im, offset=(12, 16), blur=14, opacity=0.50)


def make_collage_lighthouse() -> tuple[Image.Image, Image.Image]:
    """Returns (lighthouse_tower, rotating_light_beam) built in tactile striped scrapbook craft."""
    w, h = 420, 780
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    # Rocky torn-paper island base
    rock = _paper_sheet(w, h, (86, 74, 66), grain=12.0, seed=651)
    rm = Image.new("L", (w, h), 0)
    ImageDraw.Draw(rm).polygon([(24, 742), (72, 654), (170, 628), (274, 636), (366, 664), (398, 742)], fill=255)
    rock.putalpha(rm)
    im.alpha_composite(rock)
    d.polygon([(24, 742), (72, 654), (170, 628), (274, 636), (366, 664), (398, 742)], outline=(30, 24, 22, 245), width=5)

    # Tapered striped lighthouse tower
    tower = _paper_sheet(w, h, (248, 240, 224), grain=9.0, seed=652)
    td = ImageDraw.Draw(tower)
    for idx, y0 in enumerate(range(200, 660, 76)):
        if idx % 2 == 0:
            td.rectangle((90, y0, 330, y0 + 76), fill=(204, 38, 54, 245))
    tm = Image.new("L", (w, h), 0)
    t_pts = [(146, 204), (274, 204), (314, 652), (106, 652)]
    ImageDraw.Draw(tm).polygon(t_pts, fill=255)
    tower.putalpha(tm)
    im.alpha_composite(tower)
    d.polygon(t_pts, outline=(28, 20, 20, 255), width=6)

    # Lantern gallery & crimson dome
    d.rectangle((124, 188, 296, 212), fill=(32, 28, 34, 255), outline=(250, 216, 108, 250), width=4)
    d.rectangle((150, 114, 270, 190), fill=(255, 232, 134, 252), outline=(32, 24, 22, 255), width=5)
    for lx in (180, 210, 240):
        d.line((lx, 114, lx, 190), fill=(42, 32, 26, 240), width=4)
    d.pieslice((138, 62, 282, 166), 180, 360, fill=(202, 34, 52, 255), outline=(28, 20, 20, 255), width=5)
    d.ellipse((200, 44, 220, 66), fill=(250, 212, 86, 255), outline=(28, 20, 20, 255), width=3)
    # Little arched doorway & windows
    d.rounded_rectangle((186, 566, 234, 650), radius=18, fill=(36, 30, 32, 255), outline=(248, 212, 110, 245), width=4)
    for wy in (310, 442):
        d.rounded_rectangle((194, wy, 226, wy + 44), radius=10, fill=(255, 226, 126, 250), outline=(30, 24, 22, 250), width=4)

    # Separate halo-free golden light beam cone (pivots from lighthouse lamp!)
    bw, bh = 960, 420
    beam_a = Image.new("L", (bw, bh), 0)
    bd = ImageDraw.Draw(beam_a)
    bd.polygon([(480, 210), (24, 56), (24, 364)], fill=150)
    bd.polygon([(480, 210), (936, 56), (936, 364)], fill=150)
    beam_a = beam_a.filter(ImageFilter.GaussianBlur(18))
    # Fade edges smoothly toward left/right tips
    xx = np.linspace(-1.0, 1.0, bw, dtype=np.float32)[None, :]
    fade = np.clip(1.0 - np.abs(xx) ** 1.6, 0.0, 1.0)
    ba = np.clip(np.asarray(beam_a, dtype=np.float32) * fade, 0, 255).astype(np.uint8)
    beam = Image.new("RGBA", (bw, bh), (255, 234, 152, 255))
    beam.putalpha(Image.fromarray(ba, mode="L"))
    return _add_shadow(im, offset=(12, 14), blur=12, opacity=0.48), beam


def make_collage_popup_city(tier: int = 0) -> Image.Image:
    """Tactile torn-paper Pop-Up Zine City Skyline with glowing warm yellow cutout windows & festival lights."""
    w, h = 1680, 620
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    rng = random.Random(710 + tier * 33)
    palettes = [
        [(98, 52, 58), (138, 66, 62), (76, 54, 72), (162, 88, 64), (118, 62, 68)],
        [(206, 74, 68), (234, 148, 66), (48, 72, 104), (186, 56, 68), (224, 178, 86)],
    ][tier % 2]

    x = 24
    idx = 0
    while x < w - 90:
        bw = rng.randint(108, 176)
        bh = rng.randint(250, 495) if tier == 0 else rng.randint(190, 395)
        bx0, by0 = x, h - bh
        col = palettes[idx % len(palettes)]
        bld = _paper_sheet(bw, bh, col, grain=10.0, seed=720 + tier * 50 + idx)
        bd = ImageDraw.Draw(bld)
        bd.rectangle((4, 4, bw - 4, bh - 4), outline=(30, 20, 20, 240), width=5)
        # Roof variation (gabled or scalloped cornice)
        if idx % 3 == 0:
            bd.rectangle((0, 0, bw, 22), fill=(246, 232, 206, 245), outline=(30, 20, 20, 240), width=3)
        # Warm glowing cutout windows!
        cols = max(2, (bw - 32) // 36)
        for r in range(42, bh - 56, 48):
            for c in range(cols):
                wx = 20 + c * ((bw - 40) // cols)
                lit = ((r + c + idx) % 3 != 0)
                wcol = (255, 228, 122, 252) if lit else (38, 32, 40, 210)
                bd.rounded_rectangle((wx, r, wx + 22, r + 30), radius=4, fill=wcol, outline=(28, 20, 20, 235), width=3)
        # Torn paper roof edge mask
        bld.putalpha(_torn_mask(bw, bh, margin=4, amp=3.5, seed=760 + idx))
        im.alpha_composite(bld, (bx0, by0))
        x += bw - rng.randint(10, 24)
        idx += 1

    # Hanging festival string lights across front city tier!
    if tier == 1:
        d = ImageDraw.Draw(im)
        for seg in range(4):
            sx0, sx1 = seg * 420 + 20, (seg + 1) * 420 - 10
            pts = []
            for k in range(15):
                u = k / 14.0
                px = sx0 + (sx1 - sx0) * u
                py = 240 + 68 * math.sin(u * math.pi)
                pts.append((px, py))
            d.line(pts, fill=(32, 24, 24, 245), width=5)
            bulb_cols = [(255, 224, 96, 255), (242, 74, 86, 255), (108, 224, 236, 255), (255, 168, 84, 255)]
            for k in range(1, 14, 2):
                px, py = pts[k]
                bc = bulb_cols[(k + seg) % len(bulb_cols)]
                d.ellipse((px - 10, py + 2, px + 10, py + 22), fill=bc, outline=(30, 20, 20, 240), width=3)

    return _add_shadow(im, offset=(0, -10), blur=12, opacity=0.42)


def make_collage_hot_air_balloon() -> Image.Image:
    """Rich patchwork scrapbook hot-air balloon (crimson, punk-yellow, teal & newsprint panels)."""
    w, h = 520, 680
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    cx, cy = w // 2, 235

    # Textured paper balloon envelope with bold vertical patchwork gores
    env = _paper_sheet(w, h, (250, 240, 220), grain=9.0, seed=781)
    ed = ImageDraw.Draw(env)
    gore_cols = [(214, 42, 58, 250), (250, 210, 62, 250), (42, 134, 166, 250), (246, 238, 222, 250), (234, 98, 72, 250)]
    for i, col in enumerate(gore_cols):
        x0 = 40 + i * 88
        ed.rectangle((x0, 20, x0 + 88, 470), fill=col)
    # Decorative gold chevron band around equator
    ed.rectangle((40, 210, w - 40, 256), fill=(26, 24, 30, 240))
    for x in range(44, w - 44, 34):
        ed.polygon([(x, 214), (x + 17, 252), (x + 34, 214)], fill=(252, 216, 78, 255))

    m = Image.new("L", (w, h), 0)
    md = ImageDraw.Draw(m)
    md.ellipse((cx - 196, cy - 196, cx + 196, cy + 174), fill=255)
    md.polygon([(cx - 154, cy + 88), (cx + 154, cy + 88), (cx + 66, 466), (cx - 66, 466)], fill=255)
    env.putalpha(m)
    im.alpha_composite(env)
    # Bold black ink outline + panel ribs
    d.arc((cx - 196, cy - 196, cx + 196, cy + 174), 145, 395, fill=(28, 20, 20, 255), width=7)
    d.line([(cx - 160, cy + 92), (cx - 66, 466), (cx + 66, 466), (cx + 160, cy + 92)], fill=(28, 20, 20, 255), width=7)
    # Ropes & woven kraft basket
    d.line((cx - 54, 466, cx - 44, 548), fill=(58, 42, 30, 250), width=5)
    d.line((cx + 54, 466, cx + 44, 548), fill=(58, 42, 30, 250), width=5)
    d.line((cx - 22, 466, cx - 18, 548), fill=(58, 42, 30, 240), width=4)
    d.line((cx + 22, 466, cx + 18, 548), fill=(58, 42, 30, 240), width=4)
    d.rounded_rectangle((cx - 60, 544, cx + 60, 640), radius=12, fill=(176, 122, 72, 255), outline=(32, 22, 18, 255), width=6)
    for by in range(566, 630, 22):
        d.line((cx - 58, by, cx + 58, by), fill=(118, 76, 42, 220), width=4)
    for bx in range(cx - 38, cx + 42, 26):
        d.line((bx, 546, bx, 638), fill=(118, 76, 42, 200), width=3)

    return _add_shadow(im, offset=(12, 16), blur=14, opacity=0.48)


def make_collage_delivery_envelope_kit(recipient_footer: str = "To: Somebody Special") -> dict[str, Image.Image]:
    """Interactive 3D Air-Mail Delivery Envelope (back, hinged flap, front pocket, DELIVERED rubber stamp)."""
    w, h = 980, 620
    # 1. Envelope interior back
    back = _paper_sheet(w, h, (232, 222, 202), grain=9.0, seed=811)
    bd = ImageDraw.Draw(back)
    bd.rectangle((10, 10, w - 10, h - 10), outline=(42, 32, 28, 240), width=6)
    back = _add_shadow(back, offset=(12, 16), blur=14, opacity=0.50)

    # 2. Front airmail pocket (with V-cut top so portrait peeks cleanly out!)
    front = _paper_sheet(w, h, (250, 244, 230), grain=8.5, seed=812)
    fd = ImageDraw.Draw(front)
    for x in range(18, w - 22, 42):
        c = (212, 42, 56, 235) if (x // 42) % 2 == 0 else (44, 96, 174, 235)
        fd.polygon([(x, h - 34), (x + 22, h - 34), (x + 12, h - 14), (x - 10, h - 14)], fill=c)
    fd.line([(10, 22), (w // 2, 250), (w - 10, 22)], fill=(196, 184, 166, 240), width=6)
    fd.line([(10, h - 22), (w // 2 - 90, 220)], fill=(208, 198, 180, 170), width=4)
    fd.line([(w - 10, h - 22), (w // 2 + 90, 220)], fill=(208, 198, 180, 170), width=4)
    fd.rectangle((8, 8, w - 8, h - 8), outline=(34, 26, 24, 245), width=6)
    fd.text((64, h - 98), recipient_footer, font=get_font("script", 48), fill=(36, 30, 34, 248))
    # Cut top triangle out of front pocket!
    fm = Image.new("L", (w, h), 255)
    ImageDraw.Draw(fm).polygon([(18, 0), (w - 18, 0), (w // 2, 242)], fill=0)
    front.putalpha(fm)
    front = _add_shadow(front, offset=(8, 12), blur=10, opacity=0.38)

    # 3. Hinged triangular top flap (top edge at y=0 so hinged_flap_matrix flips it UP cleanly!)
    fh = 276
    flap = _paper_sheet(w, fh, (244, 236, 218), grain=8.5, seed=813)
    fld = ImageDraw.Draw(flap)
    for x in range(18, w - 22, 42):
        c = (212, 42, 56, 235) if (x // 42) % 2 == 0 else (44, 96, 174, 235)
        fld.polygon([(x, 8), (x + 22, 8), (x + 12, 26), (x - 10, 26)], fill=c)
    flm = Image.new("L", (w, fh), 0)
    ImageDraw.Draw(flm).polygon([(0, 0), (w, 0), (w // 2, fh - 12)], fill=255)
    fld.line([(4, 4), (w // 2, fh - 12), (w - 4, 4)], fill=(36, 26, 24, 240), width=6)
    flap.putalpha(flm)

    # 4. Bold crimson DELIVERED rubber ink stamp!
    sw, sh = 520, 186
    stamp = Image.new("RGBA", (sw, sh), (0, 0, 0, 0))
    sd = ImageDraw.Draw(stamp)
    sd.rounded_rectangle((14, 14, sw - 14, sh - 14), radius=16, fill=(252, 244, 236, 232), outline=(206, 28, 46, 252), width=11)
    sd.rounded_rectangle((28, 28, sw - 28, sh - 28), radius=10, outline=(206, 28, 46, 215), width=4)
    sd.text((sw // 2, 82), "DELIVERED", font=get_font("impact", 80), fill=(204, 26, 44, 255), anchor="mm")
    sd.text((sw // 2, 142), "AIR MAIL · SOMEBODY TO YOU", font=get_font("mono_bold", 21), fill=(176, 28, 42, 235), anchor="mm")
    stamp = _add_shadow(stamp, offset=(6, 8), blur=8, opacity=0.40)

    return {"back": back, "front": front, "flap": flap, "stamp": stamp}


def make_collage_desk_props() -> dict[str, Image.Image]:
    """Tactile brass compass, coffee cup, and vintage passport stamp."""
    out = {}
    # 1. Brass compass
    sz = 340
    im = Image.new("RGBA", (sz, sz), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    cx, cy = sz // 2, sz // 2
    d.ellipse((16, 16, sz - 16, sz - 16), fill=(214, 170, 78, 255), outline=(44, 30, 16, 255), width=8)
    d.ellipse((34, 34, sz - 34, sz - 34), fill=(248, 240, 220, 255), outline=(126, 92, 34, 245), width=4)
    for ang_deg, lbl in [(0, "E"), (90, "S"), (180, "W"), (270, "N")]:
        a = math.radians(ang_deg)
        d.text((cx + math.cos(a) * 102, cy + math.sin(a) * 102), lbl, font=get_font("serif_bold", 30), fill=(198, 34, 48, 255) if lbl == "N" else (36, 28, 24, 240), anchor="mm")
    d.polygon([(cx, cy - 82), (cx + 18, cy), (cx - 18, cy)], fill=(208, 36, 52, 255), outline=(30, 20, 20, 240), width=3)
    d.polygon([(cx, cy + 82), (cx + 18, cy), (cx - 18, cy)], fill=(42, 54, 78, 255), outline=(30, 20, 20, 240), width=3)
    d.ellipse((cx - 12, cy - 12, cx + 12, cy + 12), fill=(248, 214, 96, 255), outline=(36, 24, 16, 255), width=3)
    out["compass"] = _add_shadow(im, offset=(10, 12), blur=10, opacity=0.48)

    # 2. Overhead latte cup with heart foam
    im = Image.new("RGBA", (sz, sz), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((sz - 64, cy - 22, sz - 10, cy + 22), radius=14, fill=(248, 242, 232, 255), outline=(42, 32, 26, 245), width=6)
    d.ellipse((24, 24, sz - 42, sz - 42), fill=(248, 242, 232, 255), outline=(42, 32, 26, 245), width=7)
    d.ellipse((48, 48, sz - 66, sz - 66), fill=(134, 82, 50, 255), outline=(88, 52, 30, 240), width=5)
    # Creamy heart latte art
    hx, hy = cx - 9, cy - 8
    d.ellipse((hx - 36, hy - 26, hx + 4, hy + 14), fill=(250, 238, 218, 240))
    d.ellipse((hx - 4, hy - 26, hx + 36, hy + 14), fill=(250, 238, 218, 240))
    d.polygon([(hx - 34, hy), (hx + 34, hy), (hx, hy + 42)], fill=(250, 238, 218, 240))
    out["coffee"] = _add_shadow(im, offset=(10, 14), blur=12, opacity=0.46)

    # 3. Vintage sunburst halftone badge (for Sky & City zones)
    im = Image.new("RGBA", (360, 360), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    cx, cy = 180, 180
    for k in range(16):
        a = math.radians(k * 22.5)
        x1, y1 = cx + math.cos(a) * 100, cy + math.sin(a) * 100
        x2, y2 = cx + math.cos(a) * 164, cy + math.sin(a) * 164
        d.line((x1, y1, x2, y2), fill=(252, 214, 72, 245), width=12)
    d.ellipse((cx - 88, cy - 88, cx + 88, cy + 88), fill=(254, 214, 68, 255), outline=(36, 26, 18, 245), width=6)
    d.ellipse((cx - 64, cy - 64, cx + 64, cy + 64), outline=(232, 134, 46, 210), width=4)
    out["sun"] = _add_shadow(im, offset=(8, 10), blur=10, opacity=0.38)
    return out


# ---------------------------------------------------------------------------
# 4. Signature 01b Stage Elements (Checkered Floor, Curtains, Chandelier, Portal, Markers)
# ---------------------------------------------------------------------------

def make_stage_checker_floor(w: int = 1024, h: int = 512) -> Image.Image:
    im = _paper_sheet(w, h, (242, 232, 206), grain=9.0, seed=402)
    d = ImageDraw.Draw(im)
    tile = 64
    for r in range(h // tile + 1):
        for c in range(w // tile + 1):
            x0, y0 = c * tile, r * tile
            if (r + c) % 2 == 0:
                d.rectangle((x0, y0, x0 + tile, y0 + tile), fill=(28, 24, 26, 232))
                d.rectangle((x0 + 3, y0 + 3, x0 + tile - 3, y0 + tile - 3), outline=(224, 184, 96, 105), width=2)
            else:
                d.rectangle((x0 + 2, y0 + 2, x0 + tile - 2, y0 + tile - 2), outline=(202, 162, 82, 75), width=1)
    im.putalpha(_torn_mask(w, h, margin=14, amp=8.0, seed=409))
    return _add_shadow(im, offset=(8, 12), blur=12, opacity=0.46)


def make_stage_curtains_and_chandelier() -> tuple[Image.Image, Image.Image, Image.Image]:
    cw, ch = 440, 920
    left = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    d = ImageDraw.Draw(left)
    for fold in range(6):
        x0 = fold * 68
        col = (166 + (fold % 2) * 28, 24 + (fold % 2) * 10, 44 + (fold % 2) * 10, 248)
        wobble = int(34 * math.sin(fold * 0.7))
        d.polygon([
            (x0, 0), (x0 + 76, 0),
            (max(0, x0 + 48 - fold * 12), ch),
            (max(0, x0 - 18 - fold * 8 + wobble), ch),
        ], fill=col)
    d.line([(cw - 46, 0), (cw - 78, ch * 0.45), (cw - 145, ch)], fill=(250, 212, 108, 252), width=12)
    left = _add_shadow(left, offset=(12, 10), blur=12, opacity=0.46)
    right = left.transpose(Image.Transpose.FLIP_LEFT_RIGHT)

    w, h = 680, 380
    chd = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    cd = ImageDraw.Draw(chd)
    cx = w // 2
    cd.line((cx, 0, cx, 130), fill=(244, 198, 92, 255), width=10)
    cd.ellipse((cx - 42, 100, cx + 42, 160), fill=(244, 198, 92, 252), outline=(88, 58, 18, 255), width=4)
    for dx in (-240, -155, -75, 75, 155, 240):
        cd.arc((min(cx, cx + dx) - 20, 120, max(cx, cx + dx) + 20, 260), 0, 180, fill=(248, 206, 106, 252), width=7)
        px = cx + dx
        py = 192 + int(abs(dx) * 0.08)
        cd.rectangle((px - 10, py - 42, px + 10, py), fill=(254, 248, 232, 255), outline=(170, 135, 68, 255), width=2)
        cd.ellipse((px - 14, py - 76, px + 14, py - 40), fill=(255, 242, 178, 252))
        cd.polygon([(px, py + 8), (px + 10, py + 32), (px, py + 54), (px - 10, py + 32)], fill=(236, 248, 255, 230), outline=(255, 255, 255, 240))
    chd = _add_shadow(chd, offset=(0, 10), blur=10, opacity=0.35)
    return left, right, chd


def make_torn_portal_halves() -> tuple[Image.Image, Image.Image]:
    w, h = 640, 1080
    left = _paper_sheet(w, h, (32, 24, 24), grain=14.0, seed=801)
    rng = np.random.default_rng(802)
    mask = Image.new("L", (w, h), 0)
    pts = [(0, 0)]
    for y in range(0, h + 1, 14):
        x = int(w * 0.72 + math.sin(y * 0.022) * 48 + rng.uniform(-16, 16))
        pts.append((max(120, min(w - 18, x)), y))
    pts.append((0, h))
    ImageDraw.Draw(mask).polygon(pts, fill=255)
    d = ImageDraw.Draw(left)
    d.line(pts[1:-1], fill=(248, 240, 224, 255), width=18, joint="curve")
    left.putalpha(mask)
    right = left.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
    return left, right


def make_marker_strokes() -> dict[str, Image.Image]:
    out = {}
    # 1. Red marker slash
    w, h = 760, 120
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    pts1 = [(16 + i * 24, 62 + int(12 * math.sin(i * 0.35))) for i in range(31)]
    pts2 = [(28 + i * 24, 78 + int(9 * math.cos(i * 0.42))) for i in range(30)]
    d.line(pts1, fill=(228, 34, 50, 248), width=18, joint="curve")
    d.line(pts2, fill=(186, 20, 38, 220), width=10, joint="curve")
    out["red_slash"] = im

    # 2. Red oval circle
    w, h = 680, 280
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    pts = []
    for k in range(95):
        ang = -0.3 + k * (2.25 * math.pi / 94.0)
        rx = 305 + 14 * math.sin(ang * 2.0)
        ry = 112 + 10 * math.cos(ang * 3.0)
        pts.append((w * 0.5 + rx * math.cos(ang), h * 0.5 + ry * math.sin(ang)))
    d.line(pts, fill=(230, 36, 54, 248), width=14, joint="curve")
    out["red_circle"] = im

    # 3. Twisted crimson & gold voyage memory thread!
    w, h = 512, 48
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.line((0, h // 2 + 4, w, h // 2 + 4), fill=(22, 10, 10, 130), width=14)
    d.line((0, h // 2, w, h // 2), fill=(214, 34, 52, 252), width=12)
    for x in range(0, w, 18):
        d.line((x, h // 2 - 5, x + 10, h // 2 + 5), fill=(252, 212, 102, 220), width=3)
    out["red_thread"] = im

    # 4. Gold star & crimson heart stickers
    for name, col in [("gold_star", (254, 216, 72, 252)), ("crimson_heart", (234, 44, 78, 252))]:
        sz = 220
        im = Image.new("RGBA", (sz, sz), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        cx, cy = sz // 2, sz // 2
        if name == "gold_star":
            pts = [(cx + math.cos(math.radians(i * 36 - 90)) * (88 if i % 2 == 0 else 38),
                    cy + math.sin(math.radians(i * 36 - 90)) * (88 if i % 2 == 0 else 38)) for i in range(10)]
            d.polygon(pts, fill=col, outline=(36, 26, 14, 248), width=6)
        else:
            pts = []
            for i in range(60):
                t = i * 2.0 * math.pi / 60.0
                x = 16.0 * (math.sin(t) ** 3)
                y = -(13.0 * math.cos(t) - 5.0 * math.cos(2 * t) - 2.0 * math.cos(3 * t) - math.cos(4 * t))
                pts.append((cx + x * 4.8, cy + y * 4.8 + 8))
            d.polygon(pts, fill=col, outline=(255, 246, 244, 248), width=6)
        out[name] = _add_shadow(im, offset=(5, 7), blur=7, opacity=0.42)

    return out


def make_voyage_particles() -> dict[str, Image.Image]:
    out = {}
    # 1. Gold sparkle
    im = Image.new("RGBA", (96, 96), (0, 0, 0, 0))
    ImageDraw.Draw(im).polygon([(48, 6), (62, 34), (90, 48), (62, 62), (48, 90), (34, 62), (6, 48), (34, 34)], fill=(255, 224, 114, 250))
    out["gold_sparkle"] = im

    # 2. Crimson heart confetti
    im = Image.new("RGBA", (96, 96), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.ellipse((16, 22, 52, 58), fill=(230, 42, 68, 245))
    d.ellipse((44, 22, 80, 58), fill=(230, 42, 68, 245))
    d.polygon([(18, 44), (78, 44), (48, 84)], fill=(230, 42, 68, 245))
    out["heart"] = im

    # 3. Paper gull / bird silhouette (Sky & Ocean zones)
    im = Image.new("RGBA", (112, 64), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.line([(8, 42), (34, 16), (56, 36), (78, 16), (104, 42)], fill=(250, 246, 236, 245), width=8, joint="curve")
    out["bird"] = im

    # 4. Torn paper confetti scrap
    im = _paper_sheet(92, 68, (250, 216, 78), grain=10.0, seed=777)
    im.putalpha(_torn_mask(92, 68, margin=8, amp=5.5, seed=778))
    out["paper_scrap"] = im
    return out


# ---------------------------------------------------------------------------
# 5. Curated Story Photo Cards & 3D Vinyl Cutout (Only 6 Photos + 1 Cutout!)
# ---------------------------------------------------------------------------

def make_procedural_fallback_photo(slot_key: str, label: str = "YOUR PHOTO", accent_hex: str = "#E63946", seed: int = 1) -> Image.Image:
    """Crisp vintage postcard / travel-zine graphic portrait fallback when no local photos_dir is supplied."""
    w, h = 600, 740
    accent = hex_to_rgba(accent_hex, 255)[:3]
    palettes = [
        ((46, 68, 98), (242, 198, 92)),
        ((176, 54, 62), (248, 224, 162)),
        ((38, 108, 134), (246, 174, 96)),
        ((126, 66, 78), (250, 212, 108)),
        ((64, 94, 82), (244, 166, 98)),
        ((152, 62, 54), (252, 222, 118)),
    ]
    bg_rgb, sun_rgb = palettes[(seed - 1) % len(palettes)]
    im = _paper_sheet(w, h, bg_rgb, grain=9.0, seed=1400 + seed)
    d = ImageDraw.Draw(im)
    # Vintage travel-poster sunrise rays + geometric horizon
    cx, cy = w // 2, int(h * 0.38)
    for k in range(12):
        a0 = k * 30 - 6
        a1 = a0 + 14
        d.pieslice((cx - 460, cy - 460, cx + 460, cy + 460), a0, a1, fill=(*sun_rgb, 34))
    d.ellipse((cx - 122, cy - 122, cx + 122, cy + 122), fill=(*sun_rgb, 232), outline=(252, 246, 232, 240), width=6)
    d.polygon([(0, h), (0, int(h * 0.62)), (int(w * 0.36), int(h * 0.50)), (int(w * 0.68), int(h * 0.64)), (w, int(h * 0.52)), (w, h)], fill=(28, 24, 30, 215))
    d.polygon([(0, h), (0, int(h * 0.72)), (int(w * 0.48), int(h * 0.60)), (w, int(h * 0.74)), (w, h)], fill=(*accent, 210))
    d.rounded_rectangle((36, 36, w - 36, h - 36), radius=14, outline=(252, 244, 228, 215), width=4)
    d.text((w // 2, 86), f"SLOT {seed:02d} · {slot_key.upper()}", font=get_font("mono_bold", 22), fill=(252, 246, 234, 238), anchor="mm")
    f_lbl = fit_font_size(label.upper(), "impact", w - 108, 48, 24)
    d.text((w // 2, int(h * 0.84)), label.upper(), font=f_lbl, fill=(254, 248, 236, 250), anchor="mm")
    return im


def make_story_photo_card(
    photo_source,
    handwritten_caption: str,
    style: str = "polaroid",
    date_mark: str = "",
    accent_hex: str = "#E63946",
    seed: int = 1,
) -> Image.Image:
    accent = hex_to_rgba(accent_hex, 255)[:3]
    if isinstance(photo_source, Image.Image):
        is_land = photo_source.width > photo_source.height * 1.15
    else:
        with Image.open(photo_source) as src:
            is_land = src.width > src.height * 1.15
    pw, ph = (820, 560) if is_land else (600, 740)
    photo = _grade_story_photo(load_photo_cover(photo_source, pw, ph, focus_y=0.25))

    if style == "polaroid":
        pad_x, pad_top, pad_bot = 36, 36, 128
        cw, ch = pw + pad_x * 2, ph + pad_top + pad_bot
        card = _paper_sheet(cw, ch, (250, 246, 238), grain=6.5, seed=900 + seed)
        d = ImageDraw.Draw(card)
        card.paste(photo, (pad_x, pad_top))
        d.rectangle((pad_x, pad_top, pad_x + pw, pad_top + ph), outline=(206, 198, 186, 220), width=3)
        f_cap = fit_font_size(handwritten_caption, "script", pw - 24, 36, 20)
        d.text((cw // 2, pad_top + ph + 54), handwritten_caption, font=f_cap, fill=(32, 28, 34, 245), anchor="mm")
        if date_mark:
            d.text((cw - pad_x - 6, pad_top + ph + 102), date_mark, font=get_font("mono_bold", 20), fill=(*accent, 218), anchor="rm")
        px, py = cw // 2, 18
        d.ellipse((px - 16, py - 14, px + 16, py + 18), fill=(18, 12, 12, 110))
        d.ellipse((px - 15, py - 15, px + 15, py + 15), fill=(*accent, 255), outline=(255, 236, 232, 220), width=3)
        return _add_shadow(card, offset=(12, 18), blur=16, opacity=0.52)

    elif style == "magazine_torn":
        pad = 48
        cw, ch = pw + pad * 2, ph + pad * 2 + 54
        card = _paper_sheet(cw, ch, (246, 238, 220), grain=9.0, seed=920 + seed)
        d = ImageDraw.Draw(card)
        d.rectangle((pad + 14, pad + 14, pad + pw + 14, pad + ph + 14), fill=(*accent, 232))
        card.paste(photo, (pad, pad))
        d.rectangle((pad, pad, pad + pw, pad + ph), outline=(24, 20, 22, 248), width=5)
        f_cap = fit_font_size(handwritten_caption, "serif_italic", pw - 20, 32, 20)
        d.text((cw // 2, pad + ph + 36), handwritten_caption, font=f_cap, fill=(28, 22, 24, 245), anchor="mm")
        card.putalpha(_torn_mask(cw, ch, margin=12, amp=8.5, seed=930 + seed))
        return _add_shadow(card, offset=(14, 18), blur=16, opacity=0.54)

    else:  # "postage_stamp"
        pad = 44
        cw, ch = pw + pad * 2, ph + pad * 2 + 64
        card = _paper_sheet(cw, ch, (248, 240, 224), grain=8.0, seed=960 + seed)
        d = ImageDraw.Draw(card)
        card.paste(photo, (pad, pad))
        d.rectangle((pad - 4, pad - 4, pad + pw + 4, pad + ph + 4), outline=(42, 34, 28, 238), width=4)
        f_cap = fit_font_size(handwritten_caption, "script", pw - 24, 34, 20)
        d.text((cw // 2, pad + ph + 38), handwritten_caption, font=f_cap, fill=(42, 32, 28, 245), anchor="mm")
        mask = Image.new("L", (cw, ch), 255)
        md = ImageDraw.Draw(mask)
        for x in range(18, cw, 34):
            md.ellipse((x - 9, -9, x + 9, 9), fill=0)
            md.ellipse((x - 9, ch - 9, x + 9, ch + 9), fill=0)
        for y in range(18, ch, 34):
            md.ellipse((-9, y - 9, 9, y + 9), fill=0)
            md.ellipse((cw - 9, y - 9, cw + 9, y + 9), fill=0)
        card.putalpha(mask)
        return _add_shadow(card, offset=(12, 16), blur=15, opacity=0.50)


def make_3d_cutout_sticker(cutout_source) -> Image.Image:
    if isinstance(cutout_source, Image.Image):
        im = cutout_source.convert("RGBA")
    else:
        with Image.open(cutout_source) as opened:
            im = opened.convert("RGBA")
    bbox = im.getbbox()
    if bbox:
        im = im.crop(bbox)
    target_h = 980
    scale = target_h / max(1, im.height)
    nw = max(1, int(round(im.width * scale)))
    im = im.resize((nw, target_h), Image.Resampling.LANCZOS)
    im = _grade_story_photo(im, warmth=1.04, sat=1.07, contrast=1.06)

    pad = 44
    cw, ch = nw + pad * 2, target_h + pad * 2
    canvas = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    alpha = im.getchannel("A")
    dil = alpha.filter(ImageFilter.MaxFilter(21))
    border = Image.new("RGBA", im.size, (252, 248, 240, 255))
    border.putalpha(dil)
    canvas.paste(border, (pad, pad), border)
    canvas.alpha_composite(im, (pad, pad))
    return _add_shadow(canvas, offset=(14, 18), blur=16, opacity=0.52)


# ---------------------------------------------------------------------------
# 6. Signature 01b Giant Diegetic 3D Kinetic Typography Factory
# ---------------------------------------------------------------------------

def make_kinetic_word_tex(text: str, style: str = "ransom_dark", font_size: int = 128, seed: int = 1) -> Image.Image:
    if style == "gold_ballroom":
        font = get_font("impact", font_size)
        pad_x, pad_y = 48, 34
        dummy = ImageDraw.Draw(Image.new("RGBA", (16, 16)))
        bb = dummy.textbbox((0, 0), text, font=font, stroke_width=5)
        tw, th = bb[2] - bb[0], bb[3] - bb[1]
        w, h = tw + pad_x * 2, th + pad_y * 2
        im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        tx, ty = pad_x - bb[0], pad_y - bb[1]
        for off in range(12, 0, -2):
            d.text((tx + off, ty + off), text, font=font, fill=(58, 16, 24, 242), stroke_width=5, stroke_fill=(32, 10, 14, 248))
        d.text((tx, ty), text, font=font, fill=(254, 218, 96, 255), stroke_width=5, stroke_fill=(28, 18, 12, 255))
        return _add_shadow(im, offset=(8, 12), blur=12, opacity=0.46)

    elif style == "crimson_stamp":
        font = get_font("impact", font_size)
        pad_x, pad_y = 44, 28
        dummy = ImageDraw.Draw(Image.new("RGBA", (16, 16)))
        bb = dummy.textbbox((0, 0), text, font=font)
        tw, th = bb[2] - bb[0], bb[3] - bb[1]
        w, h = tw + pad_x * 2, th + pad_y * 2
        im = _paper_sheet(w, h, (208, 30, 48), grain=10.0, seed=1100 + seed)
        d = ImageDraw.Draw(im)
        d.rectangle((10, 10, w - 10, h - 10), outline=(254, 236, 224, 168), width=3)
        d.text((pad_x - bb[0], pad_y - bb[1]), text, font=font, fill=(255, 250, 244, 255))
        im.putalpha(_torn_mask(w, h, margin=7, amp=5.5, seed=1110 + seed))
        return _add_shadow(im, offset=(10, 14), blur=12, opacity=0.52)

    elif style == "punk_yellow":
        font = get_font("impact", font_size)
        pad_x, pad_y = 42, 26
        dummy = ImageDraw.Draw(Image.new("RGBA", (16, 16)))
        bb = dummy.textbbox((0, 0), text, font=font)
        tw, th = bb[2] - bb[0], bb[3] - bb[1]
        w, h = tw + pad_x * 2, th + pad_y * 2
        im = _paper_sheet(w, h, (252, 216, 56), grain=9.0, seed=1130 + seed)
        d = ImageDraw.Draw(im)
        d.text((pad_x - bb[0], pad_y - bb[1]), text, font=font, fill=(22, 18, 18, 255))
        im.putalpha(_torn_mask(w, h, margin=7, amp=5.5, seed=1140 + seed))
        return _add_shadow(im, offset=(10, 14), blur=12, opacity=0.50)

    elif style == "ocean_navy":
        font = get_font("impact", font_size)
        pad_x, pad_y = 44, 28
        dummy = ImageDraw.Draw(Image.new("RGBA", (16, 16)))
        bb = dummy.textbbox((0, 0), text, font=font)
        tw, th = bb[2] - bb[0], bb[3] - bb[1]
        w, h = tw + pad_x * 2, th + pad_y * 2
        im = _paper_sheet(w, h, (24, 46, 76), grain=8.5, seed=1160 + seed)
        d = ImageDraw.Draw(im)
        d.rectangle((10, 10, w - 10, h - 10), outline=(144, 218, 248, 190), width=3)
        d.text((pad_x - bb[0], pad_y - bb[1]), text, font=font, fill=(244, 250, 255, 255))
        im.putalpha(_torn_mask(w, h, margin=7, amp=5.0, seed=1170 + seed))
        return _add_shadow(im, offset=(10, 14), blur=12, opacity=0.52)

    elif style == "script_ink":
        font = get_font("script", font_size)
        pad_x, pad_y = 34, 22
        dummy = ImageDraw.Draw(Image.new("RGBA", (16, 16)))
        bb = dummy.textbbox((0, 0), text, font=font)
        tw, th = bb[2] - bb[0], bb[3] - bb[1]
        w, h = tw + pad_x * 2, th + pad_y * 2
        im = _paper_sheet(w, h, (250, 244, 230), grain=7.0, seed=1190 + seed)
        d = ImageDraw.Draw(im)
        d.text((pad_x - bb[0], pad_y - bb[1]), text, font=font, fill=(32, 26, 28, 252))
        im.putalpha(_torn_mask(w, h, margin=6, amp=4.5, seed=1200 + seed))
        return _add_shadow(im, offset=(7, 10), blur=9, opacity=0.44)

    elif style == "dark_cutout":
        font = get_font("impact", font_size)
        pad_x, pad_y = 42, 26
        dummy = ImageDraw.Draw(Image.new("RGBA", (16, 16)))
        bb = dummy.textbbox((0, 0), text, font=font)
        tw, th = bb[2] - bb[0], bb[3] - bb[1]
        w, h = tw + pad_x * 2, th + pad_y * 2
        im = _paper_sheet(w, h, (24, 20, 22), grain=9.0, seed=1220 + seed)
        d = ImageDraw.Draw(im)
        d.text((pad_x - bb[0], pad_y - bb[1]), text, font=font, fill=(250, 244, 230, 255))
        im.putalpha(_torn_mask(w, h, margin=7, amp=5.5, seed=1230 + seed))
        return _add_shadow(im, offset=(10, 14), blur=12, opacity=0.54)

    else:  # ransom_dark
        font = get_font("sans_bold" if seed % 2 == 0 else "serif_bold", font_size)
        pad_x, pad_y = 38, 24
        dummy = ImageDraw.Draw(Image.new("RGBA", (16, 16)))
        bb = dummy.textbbox((0, 0), text, font=font)
        tw, th = bb[2] - bb[0], bb[3] - bb[1]
        w, h = tw + pad_x * 2, th + pad_y * 2
        im = _paper_sheet(w, h, (248, 240, 222), grain=8.0, seed=1250 + seed)
        d = ImageDraw.Draw(im)
        d.text((pad_x - bb[0], pad_y - bb[1]), text, font=font, fill=(24, 20, 22, 255))
        im.putalpha(_torn_mask(w, h, margin=7, amp=5.0, seed=1260 + seed))
        return _add_shadow(im, offset=(8, 12), blur=10, opacity=0.46)


def make_finale_stamp_banner(title: str = "SOMEBODY TO YOU", subtitle: str = "air mail delivered · all i ever wanna be") -> Image.Image:
    w, h = 1180, 320
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    bar = _paper_sheet(w - 40, 184, (24, 20, 24), grain=10.0, seed=1301)
    bd = ImageDraw.Draw(bar)
    bd.rectangle((14, 14, bar.width - 14, bar.height - 14), outline=(248, 210, 108, 238), width=4)
    bar.putalpha(_torn_mask(bar.width, bar.height, margin=8, amp=6.5, seed=1302))
    im.alpha_composite(bar, (20, 26))

    f_big = fit_font_size(title.upper(), "impact", w - 150, 118, 56)
    d.text((w // 2 + 5, 116 + 5), title.upper(), font=f_big, fill=(204, 34, 52, 245), anchor="mm")
    d.text((w // 2, 116), title.upper(), font=f_big, fill=(254, 248, 236, 255), anchor="mm")

    sub_strip = _paper_sheet(720, 74, (250, 240, 216), grain=7.0, seed=1305)
    sd = ImageDraw.Draw(sub_strip)
    f_sub = fit_font_size(subtitle, "script", 660, 34, 18)
    sd.text((360, 36), subtitle, font=f_sub, fill=(192, 32, 48, 250), anchor="mm")
    sub_strip.putalpha(_torn_mask(720, 74, margin=6, amp=4.0, seed=1306))
    im.alpha_composite(sub_strip, ((w - 720) // 2, 206))
    return _add_shadow(im, offset=(10, 14), blur=14, opacity=0.52)
