# [Modified by Gemini - 2026-12-04] Integrated ExtendedPoeticWorlds (13 universal lyric-reactive A24 scenes) into PoeticBackgroundCompositor.
# [Modified by Gemini - 2026-12-03] Forbidden-Love Winter Cinema Atmospheric Background Engine (A24 Dark-Luxury Telephoto Bokeh).
"""
Modular data-driven atmospheric background worlds for the Poetic One-Take Cinema Engine.

Every scene is crafted around A24 / Wong Kar-Wai dark-luxury f/1.4 telephoto bokeh aesthetics
telling the visual story of two lovers divided by social status on a snowy Christmas midnight:
  - gilded_divide_embers    : Warm chandelier gold (wealth) vs. cold indigo (outsider) + fading crimson heartbeat
  - palace_ballroom_halls   : Receding aristocratic arched corridors, floating chandelier bokeh & cold mist
  - iron_gate_lovers        : Ornate wrought-iron estate gate dividing two rim-lit telephoto lover silhouettes
  - lonely_streetlamp_snow  : Solitary sodium-amber streetlamp, misty street & lone departing coat silhouette
  - estate_christmas_courtyard : 62-light bokeh Nordic pine tree + distant warm manor window silhouette + snow
  - winter_aurora_parting   : Glacial teal & midnight-violet aurora sky ribbons over the snowy estate
  - winter_snowfall         : 3-layer 3D parallax snowfall (deep bokeh, crisp crystals, periphery foreground bokeh)
  - longing_ring_pulse      : Concentric velvet-crimson acoustic longing ripples synced to RMS
"""
import math
from typing import Dict, List, Tuple

import cv2
import numpy as np

from .easing import clamp, smoothstep
from .poetic_bg_extended import ExtendedPoeticWorlds
from .poetic_camera import CameraPose
from .schema import BgSceneSpec


def _eval_curve(points: List[List[float]], t: float, default: float = 1.0) -> float:
    if not points:
        return default
    if t <= points[0][0]:
        return float(points[0][1])
    if t >= points[-1][0]:
        return float(points[-1][1])
    for i in range(len(points) - 1):
        t0, v0 = float(points[i][0]), float(points[i][1])
        t1, v1 = float(points[i + 1][0]), float(points[i + 1][1])
        if t0 <= t <= t1:
            u = smoothstep(t0, t1, t)
            return v0 + (v1 - v0) * u
    return float(points[-1][1])


def _scene_weight(scene: BgSceneSpec, t: float) -> float:
    if t < scene.start or t > scene.end:
        return 0.0
    fi = max(0.05, float(scene.fade_in))
    fo = max(0.05, float(scene.fade_out))
    in_w = smoothstep(scene.start, scene.start + fi, t)
    out_w = 1.0 - smoothstep(scene.end - fo, scene.end, t)
    return float(in_w * out_w * scene.intensity)


def _make_anamorphic_bokeh_kernel(radius: int, anamorphic_y: float = 1.15, ring_boost: float = 0.24) -> np.ndarray:
    rx = max(3, int(radius))
    ry = max(3, int(round(rx * anamorphic_y)))
    yy, xx = np.mgrid[-ry : ry + 1, -rx : rx + 1].astype(np.float32)
    r = np.sqrt((xx / float(rx)) ** 2 + (yy / float(ry)) ** 2)
    edge = np.clip((1.0 - r) / 0.24, 0.0, 1.0)
    edge = edge * edge * (3.0 - 2.0 * edge)
    ring = np.exp(-((r - 0.78) ** 2) / (2.0 * 0.14 ** 2))
    k = (edge * (0.76 + ring_boost * ring)).astype(np.float32)
    m = float(k.max())
    return k / m if m > 1e-6 else k


def _make_soft_glow_kernel(radius: int) -> np.ndarray:
    r = max(4, int(radius))
    yy, xx = np.mgrid[-r : r + 1, -r : r + 1].astype(np.float32)
    dist2 = (xx / float(r)) ** 2 + (yy / float(r)) ** 2
    k = np.exp(-dist2 * 3.8).astype(np.float32)
    edge = np.clip((1.0 - np.sqrt(np.maximum(0.0, dist2))) / 0.25, 0.0, 1.0)
    return (k * edge * edge).astype(np.float32)


def _make_snow_kernel(radius: int) -> np.ndarray:
    r = max(3, int(radius))
    yy, xx = np.mgrid[-r : r + 1, -r : r + 1].astype(np.float32)
    dist = np.sqrt((xx / float(r)) ** 2 + (yy / float(r)) ** 2)
    soft = np.exp(-(dist ** 2) * 3.2)
    core = np.exp(-(dist ** 2) * 14.0) * 0.45
    edge = np.clip((1.0 - dist) / 0.22, 0.0, 1.0)
    k = ((soft + core) * edge * edge).astype(np.float32)
    m = float(k.max())
    return k / m if m > 1e-6 else k


def _stamp_additive(
    buf: np.ndarray,
    cx: float,
    cy: float,
    kernel: np.ndarray,
    color_rgb: Tuple[float, float, float],
    alpha: float,
) -> None:
    if alpha <= 1e-4:
        return
    bh, bw = buf.shape[:2]
    kh, kw = kernel.shape
    hy, hx = kh // 2, kw // 2
    ix, iy = int(round(cx)), int(round(cy))
    x0, y0 = ix - hx, iy - hy
    x1, y1 = x0 + kw, y0 + kh
    if x1 <= 0 or y1 <= 0 or x0 >= bw or y0 >= bh:
        return
    sx0, sy0 = max(0, -x0), max(0, -y0)
    sx1, sy1 = kw - max(0, x1 - bw), kh - max(0, y1 - bh)
    dx0, dy0 = max(0, x0), max(0, y0)
    dx1, dy1 = min(bw, x1), min(bh, y1)
    if dx1 <= dx0 or dy1 <= dy0:
        return
    patch = kernel[sy0:sy1, sx0:sx1] * float(alpha)
    buf[dy0:dy1, dx0:dx1, 0] += patch * float(color_rgb[0])
    buf[dy0:dy1, dx0:dx1, 1] += patch * float(color_rgb[1])
    buf[dy0:dy1, dx0:dx1, 2] += patch * float(color_rgb[2])


def _ecg_pulse(phase: float) -> float:
    p = 0.16 * math.exp(-((phase - 0.18) ** 2) / (2.0 * 0.026 ** 2))
    q = -0.18 * math.exp(-((phase - 0.275) ** 2) / (2.0 * 0.008 ** 2))
    r = 1.00 * math.exp(-((phase - 0.300) ** 2) / (2.0 * 0.009 ** 2))
    s = -0.32 * math.exp(-((phase - 0.328) ** 2) / (2.0 * 0.010 ** 2))
    tw = 0.28 * math.exp(-((phase - 0.48) ** 2) / (2.0 * 0.044 ** 2))
    return p + q + r + s + tw


def _draw_human_silhouette_mask(
    mask: np.ndarray,
    cx: float,
    head_y: float,
    scale: float,
    facing: float = 1.0,
    style: str = "coat",
    reaching: float = 0.0,
) -> None:
    """
    Paint an elegant, natural human bust/figure silhouette onto a uint8 mask (for telephoto f/1.4 blur).
    style='coat' (masculine tailored winter coat) or style='gown' (feminine soft shoulder / hair / cloak).
    """
    H, W = mask.shape
    s = float(scale)
    f = 1.0 if facing >= 0 else -1.0

    # Head (slightly oval, natural tilt toward other lover)
    hrx = int(round(14.0 * s))
    hry = int(round(17.5 * s))
    hx = int(round(cx + f * 1.5 * s))
    hy = int(round(head_y))
    cv2.ellipse(mask, (hx, hy), (hrx, hry), f * 5.0, 0, 360, 255, -1, cv2.LINE_AA)

    if style == "gown":
        # Flowing soft hair chignon / waves on back of head
        cv2.ellipse(
            mask,
            (int(round(hx - f * 9.0 * s)), int(round(hy + 4.0 * s))),
            (int(round(12.0 * s)), int(round(18.0 * s))),
            -f * 14.0, 0, 360, 255, -1, cv2.LINE_AA,
        )
        # Graceful neck
        cv2.line(
            mask,
            (int(round(cx)), int(round(hy + 12 * s))),
            (int(round(cx - f * 1.5 * s)), int(round(hy + 32 * s))),
            255, max(2, int(round(10.5 * s))), cv2.LINE_AA,
        )
        # Elegant sloping shoulders & flowing winter cloak/ballroom gown silhouette
        pts = np.array([
            [cx - f * 26 * s, hy + 36 * s],
            [cx - f * 12 * s, hy + 28 * s],
            [cx + f * 14 * s, hy + 29 * s],
            [cx + f * 23 * s, hy + 42 * s],
            [cx + f * 20 * s, hy + 92 * s],
            [cx + f * 44 * s, hy + 225 * s],
            [cx - f * 52 * s, hy + 225 * s],
            [cx - f * 32 * s, hy + 102 * s],
        ], dtype=np.int32)
        cv2.fillPoly(mask, [pts], 255, cv2.LINE_AA)
    else:
        # Tailored coat collar & neck
        cv2.line(
            mask,
            (int(round(cx)), int(round(hy + 12 * s))),
            (int(round(cx - f * 1.0 * s)), int(round(hy + 33 * s))),
            255, max(2, int(round(13.0 * s))), cv2.LINE_AA,
        )
        # Broad structured wool winter coat shoulders
        pts = np.array([
            [cx - f * 34 * s, hy + 38 * s],
            [cx - f * 16 * s, hy + 28 * s],
            [cx + f * 18 * s, hy + 29 * s],
            [cx + f * 31 * s, hy + 42 * s],
            [cx + f * 28 * s, hy + 125 * s],
            [cx + f * 34 * s, hy + 235 * s],
            [cx - f * 38 * s, hy + 235 * s],
            [cx - f * 36 * s, hy + 115 * s],
        ], dtype=np.int32)
        cv2.fillPoly(mask, [pts], 255, cv2.LINE_AA)

    if reaching > 0.05:
        # Subtle raised forearm reaching gently toward the iron bars
        sh_x = cx + f * 18 * s
        sh_y = hy + 48 * s
        el_x = cx + f * (34 + 10 * reaching) * s
        el_y = hy + (76 - 10 * reaching) * s
        hd_x = cx + f * (46 + 22 * reaching) * s
        hd_y = hy + (54 - 8 * reaching) * s
        cv2.line(mask, (int(sh_x), int(sh_y)), (int(el_x), int(el_y)), 255, max(2, int(round(12 * s))), cv2.LINE_AA)
        cv2.line(mask, (int(el_x), int(el_y)), (int(hd_x), int(hd_y)), 255, max(2, int(round(9.5 * s))), cv2.LINE_AA)
        cv2.circle(mask, (int(hd_x), int(hd_y)), max(2, int(round(6.0 * s))), 255, -1, cv2.LINE_AA)


class PoeticBackgroundCompositor:
    """Procedural A24 dark-luxury atmospheric world compositor for Poetic One-Take Cinema."""

    def __init__(self, width: int, height: int, fps: int, scenes: List[BgSceneSpec], seed: int = 2026):
        self.width = width
        self.height = height
        self.fps = fps
        self.scenes = scenes
        self.rng = np.random.default_rng(seed)

        # Half-resolution working buffer (540x960 for 1080x1920) -> silky optical blur & fast rendering
        self.hw = max(64, width // 2)
        self.hh = max(64, height // 2)
        yy, xx = np.mgrid[0 : self.hh, 0 : self.hw].astype(np.float32)
        self.gx = xx / float(self.hw)
        self.gy = yy / float(self.hh)
        self.aspect = float(self.hh) / float(self.hw)

        self.bokeh_kernels = {r: _make_anamorphic_bokeh_kernel(r) for r in (5, 8, 12, 17, 24, 34)}
        self.glow_kernels = {r: _make_soft_glow_kernel(r) for r in (10, 18, 30, 48)}
        self.snow_kernels = {r: _make_snow_kernel(r) for r in (3, 5, 8, 13, 21)}

        self._init_fog_noise()
        self._init_embers()
        self._init_snowfall()
        self._init_iron_gate_plate()
        self._init_christmas_tree()
        self._ext_worlds = ExtendedPoeticWorlds(self) if any(
            s.type in ExtendedPoeticWorlds.SUPPORTED_TYPES for s in scenes
        ) else None

    def _init_fog_noise(self) -> None:
        raw = self.rng.uniform(0.0, 1.0, size=(20, 14)).astype(np.float32)
        tiled = np.tile(raw, (1, 3))
        up = cv2.resize(tiled, (self.hw * 3, self.hh), interpolation=cv2.INTER_CUBIC)
        up = cv2.GaussianBlur(up, (0, 0), sigmaX=24.0, sigmaY=32.0)
        self.fog_tile = np.clip(up[:, self.hw : self.hw * 2], 0.0, 1.0)

        raw2 = self.rng.uniform(0.0, 1.0, size=(34, 24)).astype(np.float32)
        tiled2 = np.tile(raw2, (1, 3))
        up2 = cv2.resize(tiled2, (self.hw * 3, self.hh), interpolation=cv2.INTER_CUBIC)
        up2 = cv2.GaussianBlur(up2, (0, 0), sigmaX=12.0, sigmaY=16.0)
        self.fog_detail = np.clip(up2[:, self.hw : self.hw * 2], 0.0, 1.0)

    def _init_embers(self) -> None:
        n = 68
        self.embers = []
        for _ in range(n):
            depth = float(self.rng.uniform(0.25, 1.0))
            self.embers.append({
                "x0": float(self.rng.uniform(0.0, 1.0)),
                "y0": float(self.rng.uniform(0.0, 1.0)),
                "vy": float(self.rng.uniform(0.014, 0.046)) * (0.55 + 0.65 * depth),
                "vx": float(self.rng.uniform(-0.008, 0.008)),
                "phase": float(self.rng.uniform(0.0, math.tau)),
                "depth": depth,
                "radius": int(self.rng.choice([5, 8, 12, 17])),
                "warmth": float(self.rng.uniform(0.0, 1.0)),
            })

    def _init_snowfall(self) -> None:
        self.snow_layers: List[List[Dict[str, float]]] = []
        specs = [
            (72, 0.022, 0.042, 0.16, (3, 5), 0.36),    # Far soft snowy haze
            (58, 0.048, 0.088, 0.30, (5, 8), 0.70),    # Mid crisp drifting crystals
            (18, 0.090, 0.145, 0.50, (13, 21), 0.42),  # Foreground periphery lens bokeh
        ]
        for count, vmin, vmax, parallax, radii, base_a in specs:
            flakes = []
            for _ in range(count):
                flakes.append({
                    "x0": float(self.rng.uniform(-0.15, 1.15)),
                    "y0": float(self.rng.uniform(0.0, 1.0)),
                    "vy": float(self.rng.uniform(vmin, vmax)),
                    "drift": float(self.rng.uniform(0.012, 0.036)),
                    "freq": float(self.rng.uniform(0.55, 1.35)),
                    "phase": float(self.rng.uniform(0.0, math.tau)),
                    "radius": int(self.rng.choice(radii)),
                    "alpha": float(self.rng.uniform(0.55, 1.0)) * base_a,
                    "parallax": parallax,
                })
            self.snow_layers.append(flakes)

    def _init_iron_gate_plate(self) -> None:
        """
        Precompute ornate wrought-iron estate gate silhouette & frosted rim mask at half-res,
        plus the two soft telephoto lover silhouettes separated across the central iron bar.
        """
        H, W = self.hh, self.hw
        gate_mask = np.zeros((H, W), dtype=np.uint8)

        # Horizontal cross-rails (upper archway rail + mid lock rail + lower rail)
        y_top_rail = int(H * 0.24)
        y_mid_rail = int(H * 0.62)
        y_bot_rail = int(H * 0.86)
        cv2.rectangle(gate_mask, (0, y_top_rail - 4), (W, y_top_rail + 4), 255, -1)
        cv2.rectangle(gate_mask, (0, y_mid_rail - 4), (W, y_mid_rail + 4), 255, -1)
        cv2.rectangle(gate_mask, (0, y_bot_rail - 5), (W, y_bot_rail + 5), 255, -1)

        # Graceful gothic top arch crest spanning left-right with center peak
        arch_pts = []
        for i in range(41):
            u = i / 40.0
            ax = int(u * W)
            ay = int(y_top_rail - (H * 0.105) * (math.sin(u * math.pi) ** 1.6))
            arch_pts.append([ax, ay])
        cv2.polylines(gate_mask, [np.array(arch_pts, dtype=np.int32)], False, 255, 6, cv2.LINE_AA)

        # Vertical wrought-iron bars with ornate spear-tip finials (emphasize center divider bar!)
        n_bars = 9
        for bi in range(n_bars):
            u = (bi + 0.5) / n_bars
            bx = int(round(u * W))
            is_center = (bi == n_bars // 2)
            thick = 9 if is_center else 5
            top_y = int(y_top_rail - (H * 0.105) * (math.sin(u * math.pi) ** 1.6)) - (16 if is_center else 10)
            cv2.line(gate_mask, (bx, top_y), (bx, H), 255, thick, cv2.LINE_AA)
            # Spearhead diamond finial
            fh = 15 if is_center else 10
            fw = 8 if is_center else 5
            finial = np.array([
                [bx, top_y - fh],
                [bx + fw, top_y],
                [bx, top_y + int(fh * 0.55)],
                [bx - fw, top_y],
            ], dtype=np.int32)
            cv2.fillPoly(gate_mask, [finial], 255, cv2.LINE_AA)
            # Delicate scrollwork rings beneath the upper rail
            if bi < n_bars - 1:
                mid_x = int(round(((bi + 1.0) / n_bars) * W))
                cv2.circle(gate_mask, (mid_x, y_top_rail + 18), 11, 255, 2, cv2.LINE_AA)
                cv2.circle(gate_mask, (mid_x, y_mid_rail + 20), 11, 255, 2, cv2.LINE_AA)

        # Soft telephoto optical blur on the wrought-iron gate
        gate_soft = cv2.GaussianBlur(gate_mask.astype(np.float32) / 255.0, (0, 0), sigmaX=3.2, sigmaY=3.2)
        # Edge highlight for left moonlight rim & right golden rim
        gx_edge = cv2.Sobel(gate_soft, cv2.CV_32F, 1, 0, ksize=3)
        self.gate_alpha = np.clip(gate_soft, 0.0, 1.0)
        self.gate_rim_left = np.clip(-gx_edge * 1.4, 0.0, 1.0)
        self.gate_rim_right = np.clip(gx_edge * 1.4, 0.0, 1.0)

        # Two telephoto lover silhouettes on opposite sides of the central bar!
        left_raw = np.zeros((H, W), dtype=np.uint8)
        _draw_human_silhouette_mask(
            left_raw, cx=W * 0.31, head_y=H * 0.55, scale=1.75, facing=1.0, style="coat", reaching=0.85
        )
        right_raw = np.zeros((H, W), dtype=np.uint8)
        _draw_human_silhouette_mask(
            right_raw, cx=W * 0.69, head_y=H * 0.565, scale=1.68, facing=-1.0, style="gown", reaching=0.72
        )

        # Heavy f/1.4 cinema telephoto blur so they feel deeply cinematic and atmospheric (never flat cutout!)
        left_s = cv2.GaussianBlur(left_raw.astype(np.float32) / 255.0, (0, 0), sigmaX=7.5, sigmaY=7.5)
        right_s = cv2.GaussianBlur(right_raw.astype(np.float32) / 255.0, (0, 0), sigmaX=7.5, sigmaY=7.5)
        self.lover_left_alpha = np.clip(left_s, 0.0, 1.0)
        self.lover_right_alpha = np.clip(right_s, 0.0, 1.0)

        # Rim-light gradients (left figure lit by warm glow from right + moonlight from left; right figure kissed by gold)
        self.lover_left_rim = np.clip(cv2.Sobel(left_s, cv2.CV_32F, 1, 0, ksize=3) * 2.2, 0.0, 1.0)
        self.lover_right_rim = np.clip(-cv2.Sobel(right_s, cv2.CV_32F, 1, 0, ksize=3) * 2.2, 0.0, 1.0)

    def _init_christmas_tree(self) -> None:
        """Precompute Neon's 12-tier organic silhouetted Nordic pine tree + 62 anamorphic bokeh fairy lights."""
        H, W = self.hh, self.hw
        tree_mask = np.zeros((H, W), dtype=np.uint8)
        cx = W * 0.50
        apex_y = H * 0.21
        base_y = H * 0.94

        # Subtle sturdy trunk
        trunk_w = max(8, int(W * 0.022))
        cv2.rectangle(
            tree_mask,
            (int(cx - trunk_w), int(base_y - H * 0.05)),
            (int(cx + trunk_w), int(min(H - 1, base_y + H * 0.06))),
            255, -1,
        )

        # 12 organic drooping conifer bough tiers
        n_tiers = 12
        for ti in range(n_tiers):
            u0 = ti / float(n_tiers)
            u1 = (ti + 1.18) / float(n_tiers)
            ty0 = apex_y + (base_y - apex_y) * u0
            ty1 = apex_y + (base_y - apex_y) * min(1.0, u1)
            half_w = (W * 0.045 + (W * 0.43) * (u1 ** 1.10))
            pts = [[int(cx), int(ty0)]]
            # Feathery jagged bough tips down right side
            steps = 5
            for si in range(1, steps + 1):
                su = si / float(steps)
                bx = cx + half_w * su * (0.90 + 0.14 * math.sin(ti * 1.9 + si * 2.4))
                by = ty0 + (ty1 - ty0) * (su ** 0.85) + (3.5 * su if si % 2 == 1 else -2.5)
                pts.append([int(bx), int(by)])
            # Drooping underside scallops across bottom of bough
            for si in range(steps - 1, -steps, -1):
                su = si / float(steps)
                bx = cx + half_w * su
                scallop = -6.0 * (1.0 - abs(su)) - 4.0 * math.sin(abs(su) * math.pi * 3.0)
                pts.append([int(bx), int(ty1 + scallop)])
            for si in range(steps, 0, -1):
                su = si / float(steps)
                bx = cx - half_w * su * (0.90 + 0.14 * math.cos(ti * 2.1 + si * 2.3))
                by = ty0 + (ty1 - ty0) * (su ** 0.85) + (3.5 * su if si % 2 == 0 else -2.5)
                pts.append([int(bx), int(by)])
            cv2.fillPoly(tree_mask, [np.array(pts, dtype=np.int32)], 255, cv2.LINE_AA)

        tf = tree_mask.astype(np.float32) / 255.0
        self.tree_macro = cv2.GaussianBlur(tf, (0, 0), sigmaX=7.0, sigmaY=7.0)
        self.tree_overview = cv2.GaussianBlur(tf, (0, 0), sigmaX=3.2, sigmaY=3.2)
        # Soft moonlight frost rim along bough edges
        rim_m = np.abs(cv2.Sobel(self.tree_macro, cv2.CV_32F, 1, 0, ksize=3)) + np.abs(cv2.Sobel(self.tree_macro, cv2.CV_32F, 0, 1, ksize=3))
        self.tree_rim = np.clip(rim_m * 0.85, 0.0, 1.0)

        # 62 anamorphic fairy lights draped along 3D conical garlands
        palette = [
            (1.00, 0.78, 0.36),  # Warm champagne gold
            (1.00, 0.72, 0.28),  # Deep candle amber
            (0.98, 0.30, 0.26),  # Velvet ruby crimson
            (0.62, 0.84, 1.00),  # Frosted winter ice blue
            (1.00, 0.88, 0.62),  # Soft ivory fairy glow
        ]
        probs = [0.36, 0.24, 0.18, 0.14, 0.08]
        self.tree_lights = []
        for li in range(62):
            u = 0.08 + 0.88 * ((li + 0.4) / 62.0) ** 0.78
            # 3D conical surface angle around tree
            theta = li * 2.399963 + float(self.rng.uniform(-0.18, 0.18))
            cone_r = (0.045 + 0.39 * (u ** 1.08)) * float(self.rng.uniform(0.74, 0.98))
            catenary = 0.014 * math.sin(theta * 2.0)
            cidx = int(self.rng.choice(len(palette), p=probs))
            self.tree_lights.append({
                "u": float(u),
                "theta": float(theta),
                "cone_r": float(cone_r),
                "catenary": float(catenary),
                "color": palette[cidx],
                "rad_macro": int(self.rng.choice([12, 17, 24])),
                "rad_over": int(self.rng.choice([8, 12])),
                "twinkle_freq": float(self.rng.uniform(1.3, 3.6)),
                "phase": float(self.rng.uniform(0.0, math.tau)),
            })

    # ------------------------------------------------------------------
    # SCENE 1: GILDED DIVIDE + DYING EMBERS & HEARTBEAT
    # ------------------------------------------------------------------
    def _render_gilded_divide_embers(self, buf: np.ndarray, t: float, pose: CameraPose, rms: float, weight: float, params: Dict) -> None:
        H, W = self.hh, self.hw
        px = -pose.cx * 0.00022
        py = -pose.cy * 0.00018

        # Split status atmosphere: cold humble twilight on left, warm aristocratic chandelier gold on right!
        split_x = 0.52 + px * 0.6
        right_pool = np.exp(-((self.gx - (split_x + 0.26)) ** 2 / 0.16 + ((self.gy - (0.34 + py)) * self.aspect) ** 2 / 0.35))
        left_pool = np.exp(-((self.gx - (split_x - 0.28)) ** 2 / 0.18 + ((self.gy - (0.62 + py)) * self.aspect) ** 2 / 0.45))

        gold_amb = np.array([0.36, 0.20, 0.09], dtype=np.float32)
        indigo_amb = np.array([0.07, 0.11, 0.22], dtype=np.float32)
        buf += (right_pool[:, :, None] * (0.75 + 0.18 * rms) * weight) * gold_amb[None, None, :]
        buf += (left_pool[:, :, None] * 0.68 * weight) * indigo_amb[None, None, :]

        # Out-of-focus aristocratic chandelier bokeh cluster in upper-right distance
        chand_pts = [
            (0.76, 0.22, 24, 0.26), (0.83, 0.25, 17, 0.22), (0.71, 0.26, 17, 0.20),
            (0.79, 0.29, 12, 0.24), (0.86, 0.21, 12, 0.18), (0.67, 0.22, 12, 0.16),
        ]
        for cxn, cyn, rad, ba in chand_pts:
            tw = 0.85 + 0.15 * math.sin(t * 2.1 + cxn * 19.0)
            _stamp_additive(
                buf, (cxn + px * 0.8) * W, (cyn + py * 0.7) * H,
                self.bokeh_kernels[rad], (1.0, 0.80, 0.44), ba * tw * weight
            )

        # Delicate translucent vertical seam of shadow & drifting golden embers
        for e in self.embers:
            y_pos = (e["y0"] - t * e["vy"]) % 1.0
            x_pos = (e["x0"] + t * e["vx"] + 0.015 * math.sin(t * 1.1 + e["phase"]) + px * e["depth"]) % 1.0
            flick = 0.65 + 0.35 * math.sin(t * 2.8 + e["phase"])
            col = (1.0, 0.56 + 0.26 * e["warmth"], 0.22 + 0.16 * e["warmth"])
            _stamp_additive(
                buf, x_pos * W, y_pos * H,
                self.bokeh_kernels[e["radius"]], col, 0.28 * e["depth"] * flick * weight
            )

        # Slowing crimson cardiac ECG wave beneath the lyric ("died slow")
        ecg_y_base = int(H * (0.65 + py * 0.5))
        ecg_layer = np.zeros((H, W), dtype=np.float32)
        # Heart rate slows down gracefully across 0s -> 5.4s
        bpm = max(36.0, 74.0 - t * 6.5)
        beat_period = 60.0 / bpm
        lead_x = ((t * 0.24) % 1.15) - 0.08
        prev_pt = None
        for xi in range(0, W, 3):
            xn = xi / float(W)
            age = (lead_x - xn) % 1.15
            fade = math.exp(-age * 2.6) if age < 0.92 else 0.0
            if fade <= 0.02:
                prev_pt = None
                continue
            phase = ((t - age * 1.45) / beat_period) % 1.0
            amp = max(0.28, 1.0 - t * 0.11) * (H * 0.068)
            yi = int(round(ecg_y_base - _ecg_pulse(phase) * amp))
            if prev_pt is not None:
                cv2.line(ecg_layer, prev_pt, (xi, yi), float(fade), 2, cv2.LINE_AA)
            prev_pt = (xi, yi)

        ecg_glow = cv2.GaussianBlur(ecg_layer, (0, 0), sigmaX=7.5, sigmaY=7.5)
        ecg_rgb = np.array([1.0, 0.24, 0.28], dtype=np.float32)
        buf += ((ecg_layer * 0.55 + ecg_glow * 1.15)[:, :, None] * weight) * ecg_rgb[None, None, :]

    # ------------------------------------------------------------------
    # SCENE 2: PALACE BALLROOM / HAUNTED ARISTOCRATIC HALLS
    # ------------------------------------------------------------------
    def _render_palace_ballroom_halls(self, buf: np.ndarray, t: float, pose: CameraPose, rms: float, weight: float, params: Dict) -> None:
        H, W = self.hh, self.hw
        vp_x = W * (0.50 - pose.cx * 0.00018 + 0.015 * math.sin(t * 0.7))
        vp_y = H * (0.48 - pose.cy * 0.00014)

        arch_buf = np.zeros((H, W, 3), dtype=np.float32)
        run_speed = float(params.get("run_speed", 0.92))
        n_arches = 9

        # Draw receding gothic-baroque estate arches + overhead golden chandelier bokeh
        for i in range(n_arches):
            z = ((i / float(n_arches)) - (t * run_speed / float(n_arches))) % 1.0
            z = max(0.05, z)
            scale = 1.0 / (z * 3.1 + 0.28)
            depth_fade = smoothstep(0.05, 0.20, z) * (1.0 - smoothstep(0.74, 0.99, z))
            if depth_fade <= 0.01:
                continue

            aw = int(W * 0.22 * scale)
            ah = int(H * 0.19 * scale)
            x0, x1 = int(vp_x - aw), int(vp_x + aw)
            y_floor = int(vp_y + ah * 1.25)
            y_spring = int(vp_y - ah * 0.42)
            col_blue = (0.28 * depth_fade, 0.42 * depth_fade, 0.64 * depth_fade)
            thick = max(2, int(round(3.8 * scale)))

            # Tall vaulted pillars & arched ceiling
            cv2.line(arch_buf, (x0, y_spring), (x0, y_floor), col_blue, thick, cv2.LINE_AA)
            cv2.line(arch_buf, (x1, y_spring), (x1, y_floor), col_blue, thick, cv2.LINE_AA)
            cv2.ellipse(arch_buf, (int(vp_x), y_spring), (max(4, aw), max(4, int(aw * 0.72))), 0, 180, 360, col_blue, thick, cv2.LINE_AA)

            # Subtle hanging chandelier bokeh orb inside the arch vault!
            if 0.16 < z < 0.82:
                cy_ch = y_spring - int(aw * 0.22)
                rad = 17 if scale > 1.2 else (12 if scale > 0.7 else 8)
                _stamp_additive(
                    arch_buf, vp_x, cy_ch,
                    self.bokeh_kernels[rad], (1.0, 0.76, 0.36), 0.26 * depth_fade
                )

        # Telephoto DOF blur on the grand hall architecture
        arch_soft = cv2.GaussianBlur(arch_buf, (0, 0), sigmaX=5.0, sigmaY=5.0)
        buf += arch_soft * (0.95 * weight)

        # Warm flickering distant candlelight at vanishing point
        flick = 0.86 + 0.14 * math.sin(t * 7.5) + 0.08 * math.cos(t * 13.0)
        _stamp_additive(buf, vp_x, vp_y + H * 0.02, self.glow_kernels[48], (0.98, 0.66, 0.30), 0.34 * flick * weight)
        _stamp_additive(buf, vp_x, vp_y + H * 0.02, self.bokeh_kernels[12], (1.0, 0.82, 0.45), 0.30 * flick * weight)

        # Drifting cold ghostly mist across the mansion floor
        shift_x = int(t * 28.0) % W
        fog = np.roll(self.fog_tile, shift_x, axis=1)
        floor_mask = np.clip((self.gy - 0.35) / 0.55, 0.0, 1.0) * np.clip((1.05 - self.gy) / 0.35, 0.0, 1.0)
        mist_col = np.array([0.16, 0.25, 0.40], dtype=np.float32)
        buf += (fog * floor_mask * (0.34 * weight))[:, :, None] * mist_col[None, None, :]

    # ------------------------------------------------------------------
    # SCENE 3: WROUGHT-IRON ESTATE GATE DIVIDING THE TWO LOVERS
    # ------------------------------------------------------------------
    def _render_iron_gate_lovers(self, buf: np.ndarray, t: float, pose: CameraPose, rms: float, weight: float, params: Dict) -> None:
        H, W = self.hh, self.hw
        # Parallax shifts: lovers slightly deeper than gate bars -> true 3D depth separation!
        gate_dx = int(round(-pose.cx * 0.055))
        gate_dy = int(round(-pose.cy * 0.035))
        lover_dx = int(round(-pose.cx * 0.032))
        lover_dy = int(round(-pose.cy * 0.022))

        # 1. Split-status atmospheric light behind the gate:
        #    Left: cold winter moonlight indigo | Right: warm gilded estate mansion amber
        warm_bg = np.exp(-((self.gx - 0.78) ** 2 / 0.19 + ((self.gy - 0.46) * self.aspect) ** 2 / 0.55))
        cold_bg = np.exp(-((self.gx - 0.22) ** 2 / 0.19 + ((self.gy - 0.48) * self.aspect) ** 2 / 0.55))
        buf += (warm_bg[:, :, None] * (0.48 + 0.10 * rms) * weight) * np.array([0.82, 0.50, 0.22], dtype=np.float32)[None, None, :]
        buf += (cold_bg[:, :, None] * 0.46 * weight) * np.array([0.24, 0.40, 0.66], dtype=np.float32)[None, None, :]

        # Distant estate chandelier bokeh shimmering behind the right-side lover
        for ox, oy, rad, ph in [(0.74, 0.28, 24, 0.4), (0.85, 0.34, 17, 1.7), (0.68, 0.38, 12, 2.9), (0.81, 0.22, 12, 4.1)]:
            tw = 0.84 + 0.16 * math.sin(t * 1.9 + ph)
            _stamp_additive(buf, ox * W + lover_dx * 0.5, oy * H + lover_dy * 0.5, self.bokeh_kernels[rad], (1.0, 0.78, 0.40), 0.24 * tw * weight)

        # 2. Composite the two rim-lit telephoto silhouettes (shifted gently by parallax)
        M_lov = np.float32([[1, 0, lover_dx], [0, 1, lover_dy]])
        la = cv2.warpAffine(self.lover_left_alpha, M_lov, (W, H), borderMode=cv2.BORDER_CONSTANT, borderValue=0)
        ra = cv2.warpAffine(self.lover_right_alpha, M_lov, (W, H), borderMode=cv2.BORDER_CONSTANT, borderValue=0)
        lrim = cv2.warpAffine(self.lover_left_rim, M_lov, (W, H), borderMode=cv2.BORDER_CONSTANT, borderValue=0)
        rrim = cv2.warpAffine(self.lover_right_rim, M_lov, (W, H), borderMode=cv2.BORDER_CONSTANT, borderValue=0)

        # Dark velvet silhouettes absorb backdrop light cleanly
        sil_mask = np.clip((la + ra) * 0.88 * weight, 0.0, 0.90)
        buf *= (1.0 - sil_mask[:, :, None])
        # Rim lights kiss each lover's profile (silver-blue moonlight on left, warm gold on right)
        buf += (lrim[:, :, None] * 0.42 * weight) * np.array([0.62, 0.82, 1.00], dtype=np.float32)[None, None, :]
        buf += (rrim[:, :, None] * 0.48 * weight) * np.array([1.00, 0.78, 0.42], dtype=np.float32)[None, None, :]

        # 3. Wrought-iron estate gate bars in foreground depth plane separating them!
        M_gate = np.float32([[1, 0, gate_dx], [0, 1, gate_dy]])
        ga = cv2.warpAffine(self.gate_alpha, M_gate, (W, H), borderMode=cv2.BORDER_CONSTANT, borderValue=0)
        gl = cv2.warpAffine(self.gate_rim_left, M_gate, (W, H), borderMode=cv2.BORDER_CONSTANT, borderValue=0)
        gr = cv2.warpAffine(self.gate_rim_right, M_gate, (W, H), borderMode=cv2.BORDER_CONSTANT, borderValue=0)

        buf *= (1.0 - (ga * 0.84 * weight)[:, :, None])
        buf += (gl[:, :, None] * 0.24 * weight) * np.array([0.55, 0.75, 0.98], dtype=np.float32)[None, None, :]
        buf += (gr[:, :, None] * 0.28 * weight) * np.array([1.00, 0.74, 0.38], dtype=np.float32)[None, None, :]

        # Subtle drifting frosty mist across bottom
        shift_x = int(t * 18.0) % W
        fog = np.roll(self.fog_detail, shift_x, axis=1)
        bot = np.clip((self.gy - 0.58) / 0.40, 0.0, 1.0)
        buf += (fog * bot * 0.22 * weight)[:, :, None] * np.array([0.22, 0.34, 0.52], dtype=np.float32)[None, None, :]

    # ------------------------------------------------------------------
    # SCENE 4: LONELY STREETLAMP & DEPARTING SILHOUETTE IN MIST
    # ------------------------------------------------------------------
    def _render_lonely_streetlamp_snow(self, buf: np.ndarray, t: float, pose: CameraPose, rms: float, weight: float, params: Dict) -> None:
        H, W = self.hh, self.hw
        px = -pose.cx * 0.04
        py = -pose.cy * 0.025

        # Cold indigo winter night fog
        shift_x = int(t * 22.0) % W
        fog = np.roll(self.fog_tile, shift_x, axis=1)
        buf += (fog * 0.26 * weight)[:, :, None] * np.array([0.11, 0.17, 0.30], dtype=np.float32)[None, None, :]

        # Vintage swan-neck streetlamp silhouette in upper-right negative space
        lamp_x = W * 0.77 + px
        lamp_y = H * 0.23 + py
        pole_x = W * 0.86 + px
        pole_mask = np.zeros((H, W), dtype=np.uint8)
        cv2.line(pole_mask, (int(pole_x), int(lamp_y + 24)), (int(pole_x), H), 255, 6, cv2.LINE_AA)
        cv2.ellipse(pole_mask, (int((pole_x + lamp_x) * 0.5), int(lamp_y + 24)), (int(abs(pole_x - lamp_x) * 0.5), 26), 0, 180, 360, 255, 5, cv2.LINE_AA)
        pole_soft = cv2.GaussianBlur(pole_mask.astype(np.float32) / 255.0, (0, 0), sigmaX=2.2, sigmaY=2.2)
        buf *= (1.0 - (pole_soft * 0.80 * weight)[:, :, None])

        # Volumetric warm amber light cone streaming down through mist
        dx = (self.gx * W - lamp_x)
        dy = (self.gy * H - lamp_y)
        cone_width = np.maximum(24.0, 24.0 + np.maximum(0.0, dy) * 0.44)
        in_cone = (dy >= -16.0).astype(np.float32) * np.exp(-((dx / cone_width) ** 2) * 1.6) * np.exp(-np.maximum(0.0, dy) / (H * 0.52))
        cone_mod = in_cone * (0.76 + 0.24 * fog) * (0.94 + 0.08 * math.sin(t * 4.5))
        buf += (cone_mod * 0.44 * weight)[:, :, None] * np.array([1.00, 0.72, 0.34], dtype=np.float32)[None, None, :]

        # Glowing sodium lamp lantern bulb + anamorphic flare
        _stamp_additive(buf, lamp_x, lamp_y, self.glow_kernels[48], (1.00, 0.70, 0.28), 0.60 * weight)
        _stamp_additive(buf, lamp_x, lamp_y, self.bokeh_kernels[17], (1.00, 0.88, 0.62), 0.55 * weight)

        # Distant lone departing silhouette walking gently away on lower-left misty cobblestone
        walk_u = clamp((t - 13.8) / 5.2, 0.0, 1.0)
        fig_x = W * (0.34 - 0.05 * walk_u) + px * 0.7
        fig_y = H * (0.72 + 0.008 * math.sin(t * 4.8)) + py * 0.5
        fig_scale = 0.72 - 0.08 * walk_u
        lone_m = np.zeros((H, W), dtype=np.uint8)
        _draw_human_silhouette_mask(lone_m, fig_x, fig_y, fig_scale, facing=-1.0, style="coat", reaching=0.0)
        lone_soft = cv2.GaussianBlur(lone_m.astype(np.float32) / 255.0, (0, 0), sigmaX=5.0, sigmaY=5.0)
        lone_rim = np.clip(cv2.Sobel(lone_soft, cv2.CV_32F, 1, 0, ksize=3) * 2.0, 0.0, 1.0)
        buf *= (1.0 - (lone_soft * 0.82 * weight)[:, :, None])
        buf += (lone_rim[:, :, None] * 0.38 * weight) * np.array([1.00, 0.76, 0.40], dtype=np.float32)[None, None, :]

    # ------------------------------------------------------------------
    # SCENE 5: ESTATE CHRISTMAS COURTYARD TREE + WARM MANOR WINDOW
    # ------------------------------------------------------------------
    def _render_estate_christmas_courtyard(self, buf: np.ndarray, t: float, pose: CameraPose, rms: float, weight: float, params: Dict) -> None:
        H, W = self.hh, self.hw
        ov = pose.overview_mix
        climax = _eval_curve(params.get("climax_curve", []), t, float(params.get("climax", 0.45)))

        px = -pose.cx * (0.045 * (1.0 - 0.5 * ov))
        py = -pose.cy * 0.025 - ov * H * 0.035

        # Midnight snowy sky depth wash
        sky_grad = np.exp(-((self.gx - 0.50) ** 2 / 0.36 + ((self.gy - 0.48) * self.aspect) ** 2 / 0.65))
        buf += (sky_grad * (0.20 + 0.14 * climax) * weight)[:, :, None] * np.array([0.14, 0.20, 0.34], dtype=np.float32)[None, None, :]

        # Distant warm glowing arched manor window in deep upper-left (the aristocratic lover watching from inside!)
        win_x = int(W * 0.18 + px * 0.45)
        win_y = int(H * 0.29 + py * 0.45)
        win_w = int(W * 0.068)
        win_h = int(H * 0.115)
        win_mask = np.zeros((H, W), dtype=np.uint8)
        cv2.rectangle(win_mask, (win_x - win_w, win_y), (win_x + win_w, win_y + win_h), 255, -1)
        cv2.ellipse(win_mask, (win_x, win_y), (win_w, int(win_w * 0.85)), 0, 180, 360, 255, -1)
        # Subtle leaded window mullions + tiny blurred silhouette gazing out
        cv2.line(win_mask, (win_x, win_y - win_w), (win_x, win_y + win_h), 0, 3)
        cv2.line(win_mask, (win_x - win_w, win_y + win_h // 2), (win_x + win_w, win_y + win_h // 2), 0, 3)
        cv2.circle(win_mask, (win_x + int(win_w * 0.22), win_y + int(win_h * 0.52)), max(3, int(win_w * 0.24)), 0, -1)
        cv2.ellipse(win_mask, (win_x + int(win_w * 0.22), win_y + int(win_h * 0.92)), (int(win_w * 0.42), int(win_h * 0.36)), 0, 180, 360, 0, -1)
        win_soft = cv2.GaussianBlur(win_mask.astype(np.float32) / 255.0, (0, 0), sigmaX=5.5, sigmaY=5.5)
        win_glow = cv2.GaussianBlur(win_soft, (0, 0), sigmaX=18.0, sigmaY=18.0)
        warm_win_col = np.array([1.00, 0.74, 0.36], dtype=np.float32)
        buf += ((win_soft * 0.40 + win_glow * 0.46) * weight)[:, :, None] * warm_win_col[None, None, :]

        # Organic silhouetted Nordic Christmas pine tree (smooth macro-to-overview DOF transition)
        tree_a = self.tree_macro * (1.0 - ov) + self.tree_overview * ov
        M = np.float32([[1, 0, px], [0, 1, py]])
        tree_shifted = cv2.warpAffine(tree_a, M, (W, H), borderMode=cv2.BORDER_CONSTANT, borderValue=0)
        rim_shifted = cv2.warpAffine(self.tree_rim, M, (W, H), borderMode=cv2.BORDER_CONSTANT, borderValue=0)

        # Deep pine evergreen velvet shadow + pale frosty edge highlight
        # [Modified by Gemini - 2026-12-03] Mutate buf in-place so pine tree, 62 bokeh lights & crown star composite cleanly!
        pine_tint = np.array([0.04, 0.09, 0.08], dtype=np.float32)
        buf *= (1.0 - (tree_shifted * 0.72 * weight)[:, :, None])
        buf += (tree_shifted * 0.55 * weight)[:, :, None] * pine_tint[None, None, :]
        buf += (rim_shifted * 0.16 * weight)[:, :, None] * np.array([0.48, 0.68, 0.92], dtype=np.float32)[None, None, :]

        # 62 anamorphic spherical-aberration bokeh fairy lights on 3D conical garlands
        yaw_rad = math.radians(pose.ry) * 0.42
        apex_y = H * 0.21 + py
        base_y = H * 0.94 + py
        cx_tree = W * 0.50 + px

        for lt in self.tree_lights:
            ang = lt["theta"] + yaw_rad
            # Front hemisphere brightly visible, back hemisphere gently occluded through pine needles
            front_vis = 0.32 + 0.68 * max(0.0, math.cos(ang))
            lx = cx_tree + math.sin(ang) * lt["cone_r"] * W
            ly = apex_y + (base_y - apex_y) * (lt["u"] + lt["catenary"])
            tw = 0.72 + 0.28 * math.sin(t * lt["twinkle_freq"] + lt["phase"])
            pulse = 1.0 + (0.28 + 0.36 * climax) * rms
            rad = lt["rad_over"] if ov > 0.55 else lt["rad_macro"]
            alpha = (0.34 + 0.18 * climax) * front_vis * tw * pulse * weight
            _stamp_additive(buf, lx, ly, self.bokeh_kernels[rad], lt["color"], alpha)

        # Golden crown star + horizontal anamorphic diffraction flare at pine apex!
        star_x, star_y = cx_tree, apex_y - 4.0
        star_pulse = (0.85 + 0.35 * rms + 0.28 * climax) * weight
        _stamp_additive(buf, star_x, star_y, self.glow_kernels[48], (1.00, 0.68, 0.24), 0.52 * star_pulse)
        _stamp_additive(buf, star_x, star_y, self.bokeh_kernels[17 if ov < 0.5 else 12], (1.00, 0.88, 0.52), 0.78 * star_pulse)

        # Crisp diffraction cross rays on star
        dx_s = self.gx * W - star_x
        dy_s = self.gy * H - star_y
        h_ray = np.exp(-(dx_s * dx_s) / (2.0 * (W * (0.24 + 0.14 * climax)) ** 2)) * np.exp(-(dy_s * dy_s) / (2.0 * 3.2 ** 2))
        v_ray = np.exp(-(dy_s * dy_s) / (2.0 * (H * 0.08) ** 2)) * np.exp(-(dx_s * dx_s) / (2.0 * 2.6 ** 2))
        buf += ((h_ray * 0.42 + v_ray * 0.34) * star_pulse)[:, :, None] * np.array([1.00, 0.84, 0.46], dtype=np.float32)[None, None, :]

    # ------------------------------------------------------------------
    # SCENE 6: WINTER AURORA PARTING SKY
    # ------------------------------------------------------------------
    def _render_winter_aurora_parting(self, buf: np.ndarray, t: float, pose: CameraPose, rms: float, weight: float, params: Dict) -> None:
        H, W = self.hh, self.hw
        px = -pose.cx * 0.00012
        # Undulating northern sky aurora ribbons in glacial teal & midnight violet
        wave1 = 0.22 + 0.055 * np.sin((self.gx + px) * 5.2 + t * 0.55) + 0.025 * np.cos((self.gx - px) * 9.0 - t * 0.8)
        wave2 = 0.29 + 0.048 * np.cos((self.gx + px) * 4.4 - t * 0.45)
        band1 = np.exp(-((self.gy - wave1) / 0.095) ** 2)
        band2 = np.exp(-((self.gy - wave2) / 0.115) ** 2)
        curtain = 0.65 + 0.35 * np.sin((self.gx + px) * 18.0 + t * 1.1)

        teal = np.array([0.16, 0.56, 0.68], dtype=np.float32)
        violet = np.array([0.32, 0.24, 0.62], dtype=np.float32)
        buf += (band1 * curtain * (0.34 + 0.12 * rms) * weight)[:, :, None] * teal[None, None, :]
        buf += (band2 * (0.28 + 0.10 * rms) * weight)[:, :, None] * violet[None, None, :]

    # ------------------------------------------------------------------
    # SCENE 7: LONGING / UNANSWERED CALL CRIMSON RIPPLES
    # ------------------------------------------------------------------
    def _render_longing_ring_pulse(self, buf: np.ndarray, t: float, pose: CameraPose, rms: float, weight: float, params: Dict) -> None:
        H, W = self.hh, self.hw
        cx = 0.50 - pose.cx * 0.00018
        cy = 0.50 - pose.cy * 0.00015
        dx = self.gx - cx
        dy = (self.gy - cy) * self.aspect
        dist = np.sqrt(dx * dx + dy * dy)

        ring_acc = np.zeros((H, W), dtype=np.float32)
        period = float(params.get("period", 1.75))
        for k in range(3):
            prog = ((t / period) + k / 3.0) % 1.0
            radius = 0.05 + prog * 0.62
            ring_w = 0.011 + 0.014 * prog
            ring = np.exp(-((dist - radius) / ring_w) ** 2)
            fade = (1.0 - prog) ** 1.45 * smoothstep(0.0, 0.08, prog)
            ring_acc += ring * fade

        col = np.array([0.96, 0.24, 0.30], dtype=np.float32)
        buf += (ring_acc * (0.26 + 0.18 * rms) * weight)[:, :, None] * col[None, None, :]

    # ------------------------------------------------------------------
    # SCENE 8: 3-LAYER 3D PARALLAX WINTER SNOWFALL
    # ------------------------------------------------------------------
    def _render_snow_layer(self, buf: np.ndarray, layer_idx: int, t: float, pose: CameraPose, weight: float, wind: float, periphery_only: bool = False) -> None:
        if weight <= 1e-4:
            return
        H, W = self.hh, self.hw
        flakes = self.snow_layers[layer_idx]
        snow_col = (0.86, 0.93, 1.00)
        for fl in flakes:
            par = fl["parallax"]
            y_pos = (fl["y0"] + t * fl["vy"]) % 1.06 - 0.03
            sway = fl["drift"] * math.sin(t * fl["freq"] + fl["phase"])
            x_pos = (fl["x0"] + t * 0.018 * wind + sway - pose.cx * 0.00028 * par) % 1.12 - 0.06
            a = fl["alpha"] * weight
            if periphery_only:
                # Keep central horizontal poetic band 100% clear & crisp!
                center_dist = abs(y_pos - 0.50)
                if center_dist < 0.20:
                    a *= smoothstep(0.10, 0.22, center_dist) * 0.25
            _stamp_additive(buf, x_pos * W, y_pos * H, self.snow_kernels[fl["radius"]], snow_col, a)

    # ------------------------------------------------------------------
    # PUBLIC COMPOSITING ENTRYPOINTS
    # ------------------------------------------------------------------
    def render_background_layers(self, t: float, pose: CameraPose, rms: float) -> Tuple[np.ndarray, float]:
        """Render all active atmospheric worlds at half-res float32 and upscale cleanly to full res."""
        buf = np.zeros((self.hh, self.hw, 3), dtype=np.float32)
        buf[:, :, 0] = 0.012
        buf[:, :, 1] = 0.012
        buf[:, :, 2] = 0.020
        winter_mix = 0.0

        for scene in self.scenes:
            w = _scene_weight(scene, t)
            if w <= 1e-4:
                continue
            st = scene.type
            p = scene.params
            if st == "gilded_divide_embers":
                self._render_gilded_divide_embers(buf, t, pose, rms, w, p)
            elif st == "palace_ballroom_halls":
                self._render_palace_ballroom_halls(buf, t, pose, rms, w, p)
                winter_mix = max(winter_mix, w * 0.35)
            elif st == "iron_gate_lovers":
                self._render_iron_gate_lovers(buf, t, pose, rms, w, p)
                winter_mix = max(winter_mix, w * 0.50)
            elif st == "lonely_streetlamp_snow":
                self._render_lonely_streetlamp_snow(buf, t, pose, rms, w, p)
                winter_mix = max(winter_mix, w * 0.55)
            elif st == "estate_christmas_courtyard":
                self._render_estate_christmas_courtyard(buf, t, pose, rms, w, p)
                winter_mix = max(winter_mix, w * 0.72)
            elif st == "winter_aurora_parting":
                self._render_winter_aurora_parting(buf, t, pose, rms, w, p)
                winter_mix = max(winter_mix, w * 0.85)
            elif st == "longing_ring_pulse":
                self._render_longing_ring_pulse(buf, t, pose, rms, w, p)
            elif st == "winter_snowfall":
                density = _eval_curve(p.get("density_curve", []), t, float(p.get("density", 1.0)))
                wind = _eval_curve(p.get("wind_curve", []), t, float(p.get("wind", 1.0)))
                sw = w * density
                self._render_snow_layer(buf, 0, t, pose, sw * 0.90, wind)
                self._render_snow_layer(buf, 1, t, pose, sw * 1.00, wind)
                winter_mix = max(winter_mix, clamp(sw, 0.0, 1.0) * 0.82)
            elif self._ext_worlds is not None and st in ExtendedPoeticWorlds.SUPPORTED_TYPES:
                ext_wm = self._ext_worlds.render_scene(st, buf, t, pose, rms, w, p)
                winter_mix = max(winter_mix, ext_wm)

        # Dark-luxury readability scrim across the central poetic band (subtle, invisible edges)
        band_scrim = np.exp(-((self.gy - 0.50) / 0.145) ** 2) * (0.28 * (1.0 - 0.55 * pose.overview_mix))
        buf *= (1.0 - band_scrim[:, :, None])

        # Soft HDR tonal knee so background highlights glow warmly without washing out text
        buf = buf / (1.0 + 0.38 * np.maximum(0.0, buf))
        full = cv2.resize(buf, (self.width, self.height), interpolation=cv2.INTER_LINEAR)
        return np.nan_to_num(full, nan=0.0, posinf=1.0, neginf=0.0), float(clamp(winter_mix, 0.0, 1.0))

    def render_foreground_atmosphere(self, canvas: np.ndarray, t: float, pose: CameraPose) -> None:
        """Subtle out-of-focus 3rd-layer snow bokeh drifting past the lens periphery."""
        fg = np.zeros((self.hh, self.hw, 3), dtype=np.float32)
        active = False
        for scene in self.scenes:
            if scene.type != "winter_snowfall":
                continue
            w = _scene_weight(scene, t)
            if w <= 1e-4:
                continue
            density = _eval_curve(scene.params.get("density_curve", []), t, float(scene.params.get("density", 1.0)))
            wind = _eval_curve(scene.params.get("wind_curve", []), t, float(scene.params.get("wind", 1.0)))
            if w * density > 0.25:
                self._render_snow_layer(fg, 2, t, pose, w * density, wind, periphery_only=True)
                active = True
        if active:
            full_fg = cv2.resize(fg, (self.width, self.height), interpolation=cv2.INTER_LINEAR)
            canvas += full_fg * 0.65
