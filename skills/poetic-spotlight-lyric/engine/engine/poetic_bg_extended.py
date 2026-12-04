# [Modified by Gemini - 2026-12-04] Extended Lyric-Reactive A24 Dark-Luxury Atmospheric Worlds for Skill #03 (poetic-spotlight-lyric).
"""
Extended modular procedural background worlds for the Poetic One-Take Cinema Engine.

Provides 13 distinct, universal, lyric-reactive A24 dark-luxury f/1.4 telephoto worlds so
any song can shift scenes rapidly (every 2.5-5.0s) to match exact lyrical metaphors and moods:
  1. rainy_window_solitude     : Midnight rain-streaked window, city bokeh & sliding raindrops
  2. twilight_ocean_drift      : Rolling moonlit ocean swells & two distant swaying ship lanterns
  3. gathering_storm_horizon   : Sweeping storm clouds, building tension glow & distant sheet lightning
  4. golden_rain_confession    : Warm backlit champagne-amber rain streaks & floating golden dust
  5. floating_sky_lanterns     : 3D parallax warm candle-lit sky lanterns rising into velvet night
  6. misty_bridge_distance     : Perspective misty bridge lamps & two distant separated silhouettes
  7. crimson_pulse_ember_field : Rising copper/crimson embers & concentric RMS acoustic ripples
  8. sunbreak_cloud_rays       : Parting dark storm clouds pierced by golden volumetric god-rays
  9. midnight_city_bokeh_rush  : Wong Kar-Wai late-night rain-kissed streetlights & wet reflections
 10. starlit_constellation_sky : Deep indigo Milky Way wash, twinkling starfield & shooting stars
 11. stormy_lighthouse_waves   : Silhouetted sea cliff lighthouse sweeping a golden beam over waves
 12. aurora_horizon_swell      : Silhouetted mountain ridges beneath sweeping teal-gold-violet aurora
 13. united_silhouettes_dawn   : Radiant golden-rose sunrise over calm water & two united silhouettes
"""
import math
from typing import Dict, List, Tuple

import cv2
import numpy as np

from .easing import clamp, smoothstep
from .poetic_camera import CameraPose


def _stamp_add(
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


def _paint_figure_silhouette(
    mask: np.ndarray,
    cx: float,
    head_y: float,
    scale: float,
    facing: float = 1.0,
    style: str = "coat",
    head_tilt_deg: float = 0.0,
) -> None:
    """Paint a natural, organic human silhouette (rounded shoulders, smooth neck, coat/hair drape)."""
    s = float(scale)
    f = 1.0 if facing >= 0 else -1.0
    hx = cx + f * 1.5 * s
    hy = head_y

    # Natural rounded cranium (avoid narrow candle-flame ovals)
    cv2.ellipse(
        mask,
        (int(round(hx)), int(round(hy))),
        (max(3, int(round(14.5 * s))), max(3, int(round(16.0 * s)))),
        float(head_tilt_deg),
        0,
        360,
        255,
        -1,
        cv2.LINE_AA,
    )

    if style == "gown":
        # Soft flowing hair drape along the back of the head & upper shoulder
        hair_pts = np.array([
            [hx - f * 12 * s, hy - 10 * s],
            [hx - f * 2 * s, hy - 15 * s],
            [hx + f * 9 * s, hy - 11 * s],
            [hx - f * 10 * s, hy + 12 * s],
            [hx - f * 19 * s, hy + 28 * s],
            [hx - f * 20 * s, hy + 12 * s],
            [hx - f * 16 * s, hy - 2 * s],
        ], dtype=np.int32)
        cv2.fillPoly(mask, [hair_pts], 255, cv2.LINE_AA)

    # Short, natural neck seamlessly connecting head base to collar (no thin wick gap)
    neck_pts = np.array([
        [cx - 7.5 * s, hy + 11 * s],
        [cx + 7.5 * s, hy + 11 * s],
        [cx + 10.5 * s, hy + 25 * s],
        [cx - 10.5 * s, hy + 25 * s],
    ], dtype=np.int32)
    cv2.fillPoly(mask, [neck_pts], 255, cv2.LINE_AA)

    # Smooth organic curved shoulders & winter-coat / dress silhouette (sampled cosine curve)
    sh_w = (26.5 if style == "gown" else 33.0) * s
    waist_w = (21.5 if style == "gown" else 28.5) * s
    hem_w = (39.0 if style == "gown" else 35.0) * s
    collar_y = hy + 21.5 * s
    sh_drop = 15.5 * s

    poly: List[List[float]] = []
    # Smooth shoulder arch from left edge -> collar -> right edge (17 points)
    for k in range(17):
        u = -1.0 + 2.0 * (k / 16.0)  # -1 .. +1
        px = cx + u * sh_w
        # Smooth natural human shoulder slope (gently curved downward near outer deltoids)
        arch = (abs(u) ** 1.85) * sh_drop
        py = collar_y + arch
        poly.append([px, py])

    # Right arm/torso contour smoothly tapering to waist then gently flaring coat/dress hem
    poly.extend([
        [cx + sh_w * 1.03, hy + 58 * s],
        [cx + waist_w * 1.04, hy + 96 * s],
        [cx + hem_w, hy + 235 * s],
        [cx - hem_w, hy + 235 * s],
        [cx - waist_w * 1.04, hy + 96 * s],
        [cx - sh_w * 1.03, hy + 58 * s],
    ])
    cv2.fillPoly(mask, [np.array(poly, dtype=np.int32)], 255, cv2.LINE_AA)


class ExtendedPoeticWorlds:
    """Self-contained procedural renderer for 13 lyric-driven A24 atmospheric worlds."""

    SUPPORTED_TYPES = {
        "rainy_window_solitude",
        "twilight_ocean_drift",
        "gathering_storm_horizon",
        "golden_rain_confession",
        "floating_sky_lanterns",
        "misty_bridge_distance",
        "crimson_pulse_ember_field",
        "sunbreak_cloud_rays",
        "midnight_city_bokeh_rush",
        "starlit_constellation_sky",
        "stormy_lighthouse_waves",
        "aurora_horizon_swell",
        "united_silhouettes_dawn",
    }

    def __init__(self, host) -> None:
        self.host = host
        self.hw = host.hw
        self.hh = host.hh
        self.gx = host.gx
        self.gy = host.gy
        self.aspect = host.aspect
        self.rng = np.random.default_rng(7719)

        self._init_raindrops()
        self._init_golden_rain()
        self._init_sky_lanterns()
        self._init_city_bokeh()
        self._init_starfield()
        self._init_plates()

    def _init_raindrops(self) -> None:
        self.window_drops: List[Dict[str, float]] = []
        for _ in range(44):
            self.window_drops.append({
                "x0": float(self.rng.uniform(0.05, 0.95)),
                "y0": float(self.rng.uniform(0.0, 1.0)),
                "vy": float(self.rng.uniform(0.032, 0.095)),
                "len": float(self.rng.uniform(18.0, 62.0)),
                "rad": int(self.rng.choice([3, 5, 8])),
                "alpha": float(self.rng.uniform(0.32, 0.78)),
                "wobble": float(self.rng.uniform(0.0, math.tau)),
            })
        self.window_city_bokeh: List[Tuple[float, float, int, Tuple[float, float, float], float, float]] = []
        pal = [
            (0.98, 0.72, 0.34),
            (0.45, 0.68, 0.96),
            (0.96, 0.44, 0.36),
            (0.88, 0.80, 0.62),
        ]
        for _ in range(28):
            col = pal[int(self.rng.integers(0, len(pal)))]
            self.window_city_bokeh.append((
                float(self.rng.uniform(0.04, 0.96)),
                float(self.rng.uniform(0.14, 0.86)),
                int(self.rng.choice([12, 17, 24, 34])),
                col,
                float(self.rng.uniform(0.14, 0.30)),
                float(self.rng.uniform(0.0, math.tau)),
            ))

    def _init_golden_rain(self) -> None:
        self.gold_streaks: List[Dict[str, float]] = []
        for _ in range(68):
            depth = float(self.rng.uniform(0.30, 1.0))
            self.gold_streaks.append({
                "x0": float(self.rng.uniform(-0.1, 1.15)),
                "y0": float(self.rng.uniform(0.0, 1.0)),
                "vy": float(self.rng.uniform(0.42, 0.85)) * (0.65 + 0.55 * depth),
                "len": float(self.rng.uniform(22.0, 56.0)) * depth,
                "depth": depth,
                "warmth": float(self.rng.uniform(0.0, 1.0)),
            })

    def _init_sky_lanterns(self) -> None:
        self.lanterns: List[Dict[str, float]] = []
        for _ in range(26):
            depth = float(self.rng.uniform(0.22, 1.0))
            self.lanterns.append({
                "x0": float(self.rng.uniform(0.04, 0.96)),
                "y0": float(self.rng.uniform(0.02, 1.05)),
                "vy": float(self.rng.uniform(0.022, 0.056)) * (0.50 + 0.65 * depth),
                "sway": float(self.rng.uniform(0.008, 0.024)),
                "freq": float(self.rng.uniform(0.45, 1.15)),
                "phase": float(self.rng.uniform(0.0, math.tau)),
                "depth": depth,
                "size": float(self.rng.uniform(7.0, 22.0)) * (0.45 + 0.75 * depth),
                "flick_f": float(self.rng.uniform(2.2, 5.2)),
            })

    def _init_city_bokeh(self) -> None:
        self.city_orbs: List[Dict[str, float]] = []
        pal = [
            (1.00, 0.74, 0.30),  # Amber streetlight
            (1.00, 0.36, 0.32),  # Rose-crimson taillight
            (0.98, 0.88, 0.62),  # Warm headlight
            (0.32, 0.72, 0.96),  # Cool rain-neon cyan
            (0.96, 0.56, 0.24),  # Deep sodium orange
        ]
        probs = [0.34, 0.22, 0.18, 0.14, 0.12]
        for _ in range(42):
            depth = float(self.rng.uniform(0.25, 1.0))
            cidx = int(self.rng.choice(len(pal), p=probs))
            self.city_orbs.append({
                "x0": float(self.rng.uniform(-0.15, 1.15)),
                "y0": float(self.rng.uniform(0.12, 0.72)),
                "vx": float(self.rng.uniform(0.045, 0.145)) * (0.45 + 0.75 * depth),
                "depth": depth,
                "rad": int(self.rng.choice([12, 17, 24, 34])) if depth > 0.55 else int(self.rng.choice([8, 12, 17])),
                "color": pal[cidx],
                "phase": float(self.rng.uniform(0.0, math.tau)),
                "alpha": float(self.rng.uniform(0.22, 0.44)) * (0.55 + 0.45 * depth),
            })

    def _init_starfield(self) -> None:
        self.stars: List[Tuple[float, float, int, Tuple[float, float, float], float, float]] = []
        star_pal = [
            (0.95, 0.96, 1.00),
            (1.00, 0.88, 0.68),
            (0.72, 0.86, 1.00),
            (1.00, 0.76, 0.52),
        ]
        for _ in range(125):
            col = star_pal[int(self.rng.integers(0, len(star_pal)))]
            self.stars.append((
                float(self.rng.uniform(0.02, 0.98)),
                float(self.rng.uniform(0.03, 0.92)),
                int(self.rng.choice([3, 3, 5, 5, 8])),
                col,
                float(self.rng.uniform(1.2, 4.2)),
                float(self.rng.uniform(0.0, math.tau)),
            ))
        # Subtle constellation pairs in upper half
        self.constellation_edges = [
            ((0.18, 0.18), (0.31, 0.14)),
            ((0.31, 0.14), (0.46, 0.21)),
            ((0.46, 0.21), (0.64, 0.15)),
            ((0.64, 0.15), (0.81, 0.22)),
            ((0.46, 0.21), (0.54, 0.30)),
            ((0.25, 0.72), (0.41, 0.78)),
            ((0.41, 0.78), (0.59, 0.74)),
            ((0.59, 0.74), (0.76, 0.80)),
        ]

    def _init_plates(self) -> None:
        H, W = self.hh, self.hw

        # 1. Misty bridge separated silhouettes plate
        br_l = np.zeros((H, W), dtype=np.uint8)
        br_r = np.zeros((H, W), dtype=np.uint8)
        _paint_figure_silhouette(br_l, cx=W * 0.20, head_y=H * 0.655, scale=1.18, facing=1.0, style="coat", head_tilt_deg=3.0)
        _paint_figure_silhouette(br_r, cx=W * 0.80, head_y=H * 0.668, scale=1.12, facing=-1.0, style="gown", head_tilt_deg=-4.0)
        self.bridge_left_a = cv2.GaussianBlur(br_l.astype(np.float32) / 255.0, (0, 0), sigmaX=4.0, sigmaY=4.0)
        self.bridge_right_a = cv2.GaussianBlur(br_r.astype(np.float32) / 255.0, (0, 0), sigmaX=4.0, sigmaY=4.0)
        self.bridge_left_rim = np.clip(cv2.Sobel(self.bridge_left_a, cv2.CV_32F, 1, 0, ksize=3) * 1.45, 0.0, 1.0)
        self.bridge_right_rim = np.clip(-cv2.Sobel(self.bridge_right_a, cv2.CV_32F, 1, 0, ksize=3) * 1.45, 0.0, 1.0)

        # 2. Lighthouse + cliff headland silhouette plate
        lh = np.zeros((H, W), dtype=np.uint8)
        cliff = np.array([
            [int(W * 0.52), int(H * 0.74)],
            [int(W * 0.64), int(H * 0.63)],
            [int(W * 0.76), int(H * 0.58)],
            [int(W * 0.90), int(H * 0.56)],
            [W, int(H * 0.58)],
            [W, H],
            [int(W * 0.44), H],
        ], dtype=np.int32)
        cv2.fillPoly(lh, [cliff], 255, cv2.LINE_AA)
        lx = int(W * 0.78)
        tower = np.array([
            [lx - 13, int(H * 0.30)],
            [lx + 13, int(H * 0.30)],
            [lx + 24, int(H * 0.60)],
            [lx - 24, int(H * 0.60)],
        ], dtype=np.int32)
        cv2.fillPoly(lh, [tower], 255, cv2.LINE_AA)
        cv2.rectangle(lh, (lx - 16, int(H * 0.295)), (lx + 16, int(H * 0.306)), 255, -1)
        dome = np.array([[lx - 15, int(H * 0.258)], [lx, int(H * 0.236)], [lx + 15, int(H * 0.258)]], dtype=np.int32)
        cv2.fillPoly(lh, [dome], 255, cv2.LINE_AA)
        self.lighthouse_a = cv2.GaussianBlur(lh.astype(np.float32) / 255.0, (0, 0), sigmaX=3.5, sigmaY=3.5)
        self.lighthouse_rim = np.clip(-cv2.Sobel(self.lighthouse_a, cv2.CV_32F, 1, 0, ksize=3) * 1.9, 0.0, 1.0)

        # 3. Layered alpine mountain ridges for aurora_horizon_swell & storm horizon
        mt_far = np.zeros((H, W), dtype=np.uint8)
        mt_near = np.zeros((H, W), dtype=np.uint8)
        pts_far = [[0, H]]
        pts_near = [[0, H]]
        for i in range(41):
            u = i / 40.0
            x = int(u * W)
            yf = int(H * (0.71 - 0.08 * math.sin(u * math.pi * 2.1 + 0.4) - 0.035 * math.cos(u * math.pi * 5.2)))
            yn = int(H * (0.79 - 0.06 * math.cos(u * math.pi * 1.8 - 0.5) - 0.025 * math.sin(u * math.pi * 4.7)))
            pts_far.append([x, yf])
            pts_near.append([x, yn])
        pts_far.append([W, H])
        pts_near.append([W, H])
        cv2.fillPoly(mt_far, [np.array(pts_far, dtype=np.int32)], 255, cv2.LINE_AA)
        cv2.fillPoly(mt_near, [np.array(pts_near, dtype=np.int32)], 255, cv2.LINE_AA)
        self.mt_far_a = cv2.GaussianBlur(mt_far.astype(np.float32) / 255.0, (0, 0), sigmaX=4.5, sigmaY=4.5)
        self.mt_near_a = cv2.GaussianBlur(mt_near.astype(np.float32) / 255.0, (0, 0), sigmaX=2.8, sigmaY=2.8)
        self.mt_far_rim = np.clip(-cv2.Sobel(self.mt_far_a, cv2.CV_32F, 0, 1, ksize=3) * 2.0, 0.0, 1.0)

        # 4. Out-of-focus midnight city skyline plate for midnight_city_bokeh_rush
        city = np.zeros((H, W), dtype=np.uint8)
        city_wins = np.zeros((H, W), dtype=np.float32)
        buildings = [
            (0.00, 0.13, 0.56), (0.11, 0.24, 0.62), (0.22, 0.34, 0.52),
            (0.33, 0.46, 0.64), (0.45, 0.57, 0.58), (0.56, 0.70, 0.50),
            (0.69, 0.83, 0.61), (0.81, 0.93, 0.54), (0.91, 1.00, 0.63),
        ]
        for bx0, bx1, top_y in buildings:
            x0, x1 = int(bx0 * W), int(bx1 * W)
            yt, yb = int(top_y * H), int(0.74 * H)
            cv2.rectangle(city, (x0, yt), (x1, yb), 255, -1)
            # Tiny blurred warm apartment windows
            for wy in range(yt + 12, yb - 12, 16):
                for wx in range(x0 + 8, x1 - 8, 12):
                    if float(self.rng.random()) < 0.34:
                        cv2.rectangle(city_wins, (wx, wy), (wx + 4, wy + 5), float(self.rng.uniform(0.35, 0.85)), -1)
        self.city_skyline_a = cv2.GaussianBlur(city.astype(np.float32) / 255.0, (0, 0), sigmaX=5.0, sigmaY=5.0)
        self.city_windows = cv2.GaussianBlur(city_wins, (0, 0), sigmaX=2.6, sigmaY=2.6)

        # 5. United lovers silhouettes standing close together holding hands at golden dawn (clear of y=0.65 footer!)
        un = np.zeros((H, W), dtype=np.uint8)
        _paint_figure_silhouette(un, cx=W * 0.432, head_y=H * 0.768, scale=1.22, facing=1.0, style="coat", head_tilt_deg=5.0)
        _paint_figure_silhouette(un, cx=W * 0.566, head_y=H * 0.784, scale=1.15, facing=-1.0, style="gown", head_tilt_deg=-6.0)
        # Gently joined arms curving down to clasped hands in the center gap
        arm_l = np.array([
            [W * 0.455, H * 0.828],
            [W * 0.478, H * 0.858],
            [W * 0.498, H * 0.876],
        ], dtype=np.int32)
        arm_r = np.array([
            [W * 0.544, H * 0.838],
            [W * 0.522, H * 0.862],
            [W * 0.502, H * 0.876],
        ], dtype=np.int32)
        cv2.polylines(un, [arm_l], False, 255, 11, cv2.LINE_AA)
        cv2.polylines(un, [arm_r], False, 255, 10, cv2.LINE_AA)
        cv2.circle(un, (int(W * 0.500), int(H * 0.876)), 8, 255, -1, cv2.LINE_AA)
        self.united_a = cv2.GaussianBlur(un.astype(np.float32) / 255.0, (0, 0), sigmaX=3.2, sigmaY=3.2)
        # Refined, thin golden backlight rim-edge (not a thick candle halo!)
        gx_u = cv2.Sobel(self.united_a, cv2.CV_32F, 1, 0, ksize=3)
        gy_u = cv2.Sobel(self.united_a, cv2.CV_32F, 0, 1, ksize=3)
        grad_mag = np.sqrt(gx_u * gx_u + gy_u * gy_u)
        # Stronger warm top-facing rim from the sunrise above, softer side rim
        top_bias = np.clip(-gy_u, 0.0, 1.0) * 1.15 + grad_mag * 0.55
        self.united_rim = np.clip(top_bias * (1.0 - self.united_a * 0.65), 0.0, 1.0)

    # ------------------------------------------------------------------
    # DISPATCHER
    # ------------------------------------------------------------------
    def render_scene(self, st: str, buf: np.ndarray, t: float, pose: CameraPose, rms: float, weight: float, params: Dict) -> float:
        """Composite an extended world onto buf in-place and return its recommended winter_mix contribution."""
        if st == "rainy_window_solitude":
            self._rainy_window_solitude(buf, t, pose, rms, weight, params)
            return weight * 0.72
        if st == "twilight_ocean_drift":
            self._twilight_ocean_drift(buf, t, pose, rms, weight, params)
            return weight * 0.78
        if st == "gathering_storm_horizon":
            self._gathering_storm_horizon(buf, t, pose, rms, weight, params)
            return weight * 0.62
        if st == "golden_rain_confession":
            self._golden_rain_confession(buf, t, pose, rms, weight, params)
            return weight * 0.14
        if st == "floating_sky_lanterns":
            self._floating_sky_lanterns(buf, t, pose, rms, weight, params)
            return weight * 0.10
        if st == "misty_bridge_distance":
            self._misty_bridge_distance(buf, t, pose, rms, weight, params)
            return weight * 0.68
        if st == "crimson_pulse_ember_field":
            self._crimson_pulse_ember_field(buf, t, pose, rms, weight, params)
            return weight * 0.12
        if st == "sunbreak_cloud_rays":
            self._sunbreak_cloud_rays(buf, t, pose, rms, weight, params)
            return weight * 0.08
        if st == "midnight_city_bokeh_rush":
            self._midnight_city_bokeh_rush(buf, t, pose, rms, weight, params)
            return weight * 0.22
        if st == "starlit_constellation_sky":
            self._starlit_constellation_sky(buf, t, pose, rms, weight, params)
            return weight * 0.65
        if st == "stormy_lighthouse_waves":
            self._stormy_lighthouse_waves(buf, t, pose, rms, weight, params)
            return weight * 0.66
        if st == "aurora_horizon_swell":
            self._aurora_horizon_swell(buf, t, pose, rms, weight, params)
            return weight * 0.85
        if st == "united_silhouettes_dawn":
            self._united_silhouettes_dawn(buf, t, pose, rms, weight, params)
            return weight * 0.10
        return 0.0

    # ------------------------------------------------------------------
    # 1. RAINY WINDOW SOLITUDE
    # ------------------------------------------------------------------
    def _rainy_window_solitude(self, buf: np.ndarray, t: float, pose: CameraPose, rms: float, weight: float, params: Dict) -> None:
        H, W = self.hh, self.hw
        px = -pose.cx * 0.00018
        py = -pose.cy * 0.00014

        # Cool midnight rain-glass wash
        cool = np.exp(-((self.gx - 0.48) ** 2 / 0.34 + ((self.gy - 0.44) * self.aspect) ** 2 / 0.72))
        buf += (cool * 0.36 * weight)[:, :, None] * np.array([0.12, 0.20, 0.38], dtype=np.float32)[None, None, :]

        # Distant blurred city streetlights through wet window glass
        for bx, by, rad, col, ba, ph in self.window_city_bokeh:
            tw = 0.82 + 0.18 * math.sin(t * 2.1 + ph)
            _stamp_add(buf, (bx + px * 0.7) * W, (by + py * 0.6) * H, self.host.bokeh_kernels[rad], col, ba * tw * weight)

        # Sliding glistening raindrops + subtle vertical wet glass streaks
        rain_layer = np.zeros((H, W), dtype=np.float32)
        for d in self.window_drops:
            yn = (d["y0"] + t * d["vy"]) % 1.08 - 0.04
            xn = (d["x0"] + 0.004 * math.sin(yn * 18.0 + d["wobble"]) + px * 1.1) % 1.0
            x_px = int(round(xn * W))
            y_px = int(round(yn * H))
            trail_y0 = max(0, int(round(y_px - d["len"])))
            cv2.line(rain_layer, (x_px, trail_y0), (x_px, y_px), float(d["alpha"] * 0.45), 1, cv2.LINE_AA)
            _stamp_add(buf, x_px, y_px, self.host.snow_kernels[d["rad"]], (0.76, 0.88, 1.00), d["alpha"] * 0.62 * weight)

        rain_soft = cv2.GaussianBlur(rain_layer, (0, 0), sigmaX=1.3, sigmaY=2.0)
        buf += ((rain_layer * 0.35 + rain_soft * 0.72) * weight)[:, :, None] * np.array([0.68, 0.84, 1.00], dtype=np.float32)[None, None, :]

        # Subtle diagonal moonlit glass reflection sheen across the rain-streaked windowpane
        sheen = np.exp(-(((self.gx * 0.85 - self.gy * 0.52 - 0.14) / 0.16) ** 2))
        buf += (sheen * 0.14 * weight)[:, :, None] * np.array([0.46, 0.64, 0.92], dtype=np.float32)[None, None, :]

        # Subtle blurred dark window frame mullions (vertical + subtle horizontal pane crossbar at y=0.34)
        frame_edge = (
            np.exp(-((self.gx - 0.07) / 0.030) ** 2)
            + np.exp(-((self.gx - 0.93) / 0.030) ** 2)
            + 0.45 * np.exp(-((self.gy - 0.34) / 0.016) ** 2)
        )
        buf *= (1.0 - np.clip(frame_edge * 0.55 * weight, 0.0, 0.65))[:, :, None]

    # ------------------------------------------------------------------
    # 2. TWILIGHT OCEAN DRIFT (two distant ship lanterns on moonlit swells)
    # ------------------------------------------------------------------
    def _twilight_ocean_drift(self, buf: np.ndarray, t: float, pose: CameraPose, rms: float, weight: float, params: Dict) -> None:
        H, W = self.hh, self.hw
        px = -pose.cx * 0.00016
        horizon = 0.58 - pose.cy * 0.00010

        # Sky gradient & soft upper-center silver moon haze
        sky_mask = np.clip((horizon + 0.04 - self.gy) / 0.14, 0.0, 1.0)
        moon_x = 0.50 + px * 0.45
        moon_y = 0.24
        moon_glow = np.exp(-(((self.gx - moon_x) ** 2) / 0.11 + (((self.gy - moon_y) * self.aspect) ** 2) / 0.24))
        buf += (sky_mask * 0.26 * weight)[:, :, None] * np.array([0.10, 0.18, 0.34], dtype=np.float32)[None, None, :]
        buf += (moon_glow * 0.48 * weight)[:, :, None] * np.array([0.56, 0.72, 0.95], dtype=np.float32)[None, None, :]
        _stamp_add(buf, moon_x * W, moon_y * H, self.host.bokeh_kernels[24], (0.88, 0.94, 1.00), 0.42 * weight)

        # Rolling midnight sea & moonlit water shimmer column
        sea_mask = np.clip((self.gy - (horizon - 0.01)) / 0.05, 0.0, 1.0)
        depth_sea = np.clip((self.gy - horizon) / max(0.05, 1.0 - horizon), 0.0, 1.0)
        wave = 0.5 + 0.5 * np.sin((self.gy * 58.0 / (0.18 + depth_sea)) - t * 2.6 + np.sin(self.gx * 11.0 + t * 0.7) * 1.4)
        shimmer_col = np.exp(-((self.gx - moon_x) / (0.08 + 0.22 * depth_sea)) ** 2)
        sea_base = np.array([0.05, 0.11, 0.22], dtype=np.float32)
        sea_spec = np.array([0.62, 0.78, 0.98], dtype=np.float32)
        buf += (sea_mask * (0.42 + 0.20 * wave) * weight)[:, :, None] * sea_base[None, None, :]
        buf += (sea_mask * shimmer_col * (wave ** 2) * 0.52 * weight)[:, :, None] * sea_spec[None, None, :]

        # Two distant swaying warm-amber ship lanterns ("tied up like two ships, drifting weightless")
        for sx0, phase, drift_dir in [(0.25, 0.4, -1.0), (0.75, 2.3, 1.0)]:
            sx = (sx0 + 0.025 * math.sin(t * 0.55 + phase) + px * 0.9) * W
            sy = (horizon - 0.012 + 0.010 * math.sin(t * 1.35 + phase)) * H
            flick = 0.84 + 0.16 * math.sin(t * 3.8 + phase)
            _stamp_add(buf, sx, sy, self.host.glow_kernels[30], (1.00, 0.68, 0.28), 0.55 * flick * weight)
            _stamp_add(buf, sx, sy, self.host.bokeh_kernels[8], (1.00, 0.90, 0.64), 0.72 * flick * weight)
            # Soft vertical reflection streak on dark water below each ship
            ref_x = np.exp(-((self.gx - sx / W) / 0.028) ** 2)
            ref_y = sea_mask * np.exp(-depth_sea * 3.8) * (0.45 + 0.55 * wave)
            buf += (ref_x * ref_y * 0.36 * flick * weight)[:, :, None] * np.array([1.00, 0.68, 0.30], dtype=np.float32)[None, None, :]

    # ------------------------------------------------------------------
    # 3. GATHERING STORM HORIZON (tension build-up before chorus drop)
    # ------------------------------------------------------------------
    def _gathering_storm_horizon(self, buf: np.ndarray, t: float, pose: CameraPose, rms: float, weight: float, params: Dict) -> None:
        H, W = self.hh, self.hw
        shift1 = int(t * 58.0) % W
        shift2 = int(t * 92.0) % W
        cloud1 = np.roll(self.host.fog_tile, shift1, axis=1)
        cloud2 = np.roll(self.host.fog_detail, -shift2, axis=1)
        clouds = np.clip(cloud1 * 0.65 + cloud2 * 0.45, 0.0, 1.0)

        # Dramatic layered stormy indigo-slate cloud billows with sculpted upper edge
        upper = np.clip((0.72 - self.gy) / 0.40, 0.0, 1.0)
        billow = np.clip((clouds - 0.28) / 0.52, 0.0, 1.0)
        buf += (billow * upper * 0.62 * weight)[:, :, None] * np.array([0.16, 0.24, 0.46], dtype=np.float32)[None, None, :]

        # Rising golden-amber horizon glow pulsing with drum swell RMS
        hor_glow = np.exp(-((self.gy - 0.68) / 0.12) ** 2) * (0.48 + 0.52 * cloud1)
        buf += (hor_glow * (0.36 + 0.48 * rms) * weight)[:, :, None] * np.array([0.96, 0.56, 0.22], dtype=np.float32)[None, None, :]

        # Distant electric cloud-to-cloud sheet lightning vein pulsing in upper storm deck
        flash_wave = max(0.0, math.sin(t * 5.2 + 0.4) * math.sin(t * 2.7 + 0.8))
        flash = (0.30 + 0.70 * rms) * (0.28 + 0.72 * (flash_wave ** 2))
        fx = 0.28 + 0.44 * (0.5 + 0.5 * math.sin(t * 1.4))
        fy = 0.20
        bolt_pool = np.exp(-(((self.gx - fx) ** 2) / 0.09 + (((self.gy - fy) * self.aspect) ** 2) / 0.14))
        buf += (bolt_pool * clouds * flash * 0.78 * weight)[:, :, None] * np.array([0.76, 0.86, 1.00], dtype=np.float32)[None, None, :]
        # Subtle forked lightning filament inside the clouds
        if flash > 0.24:
            bolt_img = np.zeros((H, W), dtype=np.float32)
            bx, by = int(fx * W), int(0.06 * H)
            pts_b = [(bx, by)]
            for step in range(5):
                bx += int((18 if (step % 2 == 0) else -22) * math.cos(t * 1.9 + step))
                by += int(0.048 * H)
                pts_b.append((bx, by))
            cv2.polylines(bolt_img, [np.array(pts_b, dtype=np.int32)], False, float(flash * 0.85), 2, cv2.LINE_AA)
            bolt_soft = cv2.GaussianBlur(bolt_img, (0, 0), sigmaX=4.5, sigmaY=4.5)
            buf += ((bolt_img * 0.35 + bolt_soft * 1.10) * weight)[:, :, None] * np.array([0.84, 0.92, 1.00], dtype=np.float32)[None, None, :]

        # Dark silhouetted storm mountain range along lower horizon for grounding depth
        dx_m = int(round(-pose.cx * 0.025))
        mf = cv2.warpAffine(self.mt_far_a, np.float32([[1, 0, dx_m], [0, 1, 0]]), (W, H), borderMode=cv2.BORDER_CONSTANT, borderValue=0)
        mrim = cv2.warpAffine(self.mt_far_rim, np.float32([[1, 0, dx_m], [0, 1, 0]]), (W, H), borderMode=cv2.BORDER_CONSTANT, borderValue=0)
        buf *= (1.0 - np.clip(mf * 0.86 * weight, 0.0, 0.88))[:, :, None]
        buf += (mrim[:, :, None] * (0.28 + 0.22 * rms) * weight) * np.array([0.96, 0.62, 0.30], dtype=np.float32)[None, None, :]

    # ------------------------------------------------------------------
    # 4. GOLDEN RAIN CONFESSION (backlit champagne-amber cinema rain)
    # ------------------------------------------------------------------
    def _golden_rain_confession(self, buf: np.ndarray, t: float, pose: CameraPose, rms: float, weight: float, params: Dict) -> None:
        H, W = self.hh, self.hw
        px = -pose.cx * 0.00020

        # Radiant backlit champagne-amber glow flooding from upper-right (kept clear of center text band)
        beam = np.exp(-(((self.gx - (0.78 + px * 0.5)) ** 2) / 0.24 + (((self.gy - 0.19) * self.aspect) ** 2) / 0.32))
        low_warm = np.exp(-(((self.gx - 0.32) ** 2) / 0.42 + (((self.gy - 0.82) * self.aspect) ** 2) / 0.44))
        buf += (beam * (0.62 + 0.20 * rms) * weight)[:, :, None] * np.array([1.00, 0.72, 0.32], dtype=np.float32)[None, None, :]
        buf += (low_warm * 0.30 * weight)[:, :, None] * np.array([0.52, 0.24, 0.16], dtype=np.float32)[None, None, :]

        # Diagonal backlit rain streaks catching golden light
        streak_img = np.zeros((H, W), dtype=np.float32)
        for st in self.gold_streaks:
            yn = (st["y0"] + t * st["vy"]) % 1.12 - 0.06
            xn = (st["x0"] - t * st["vy"] * 0.26 + px * st["depth"]) % 1.16 - 0.08
            x1 = int(round(xn * W))
            y1 = int(round(yn * H))
            x0 = int(round(x1 + st["len"] * 0.27))
            y0 = int(round(y1 - st["len"]))
            intensity = (0.35 + 0.65 * st["depth"]) * (0.75 + 0.25 * rms)
            cv2.line(streak_img, (x0, y0), (x1, y1), float(intensity), 1 if st["depth"] < 0.72 else 2, cv2.LINE_AA)

        streak_glow = cv2.GaussianBlur(streak_img, (0, 0), sigmaX=2.0, sigmaY=2.0)
        rain_col = np.array([1.00, 0.84, 0.54], dtype=np.float32)
        buf += ((streak_img * 0.40 + streak_glow * 0.62) * weight)[:, :, None] * rain_col[None, None, :]

        # Warm bokeh backlight orbs
        for bx, by, rad, ph in [(0.74, 0.18, 34, 0.3), (0.86, 0.26, 24, 1.5), (0.60, 0.22, 17, 2.7), (0.24, 0.76, 24, 4.0)]:
            tw = 0.86 + 0.14 * math.sin(t * 2.5 + ph)
            _stamp_add(buf, (bx + px * 0.6) * W, by * H, self.host.bokeh_kernels[rad], (1.00, 0.78, 0.38), 0.28 * tw * weight)

        # Gentle dark-cinema contrast cushion across the center lyric strip so serif glows crisply
        text_band = np.exp(-((self.gy - 0.50) / 0.12) ** 2)
        buf *= (1.0 - 0.28 * text_band * weight)[:, :, None]

    # ------------------------------------------------------------------
    # 5. FLOATING SKY LANTERNS (fearless warm hope)
    # ------------------------------------------------------------------
    def _floating_sky_lanterns(self, buf: np.ndarray, t: float, pose: CameraPose, rms: float, weight: float, params: Dict) -> None:
        H, W = self.hh, self.hw
        px = -pose.cx * 0.00022
        py = -pose.cy * 0.00016

        # Rich velvet indigo-plum night sky with warm horizon haze
        sky_w = np.exp(-((self.gy - 0.84) / 0.32) ** 2)
        buf += (sky_w * 0.30 * weight)[:, :, None] * np.array([0.48, 0.22, 0.14], dtype=np.float32)[None, None, :]
        top_w = np.exp(-((self.gy - 0.18) / 0.36) ** 2)
        buf += (top_w * 0.24 * weight)[:, :, None] * np.array([0.08, 0.12, 0.26], dtype=np.float32)[None, None, :]

        # Layered rising candle-lit paper sky lanterns (unmistakable dome-lantern silhouettes)
        lantern_body = np.zeros((H, W, 3), dtype=np.float32)
        lantern_core = np.zeros((H, W, 3), dtype=np.float32)
        for lt in self.lanterns:
            yn = (lt["y0"] - t * lt["vy"]) % 1.12 - 0.06
            xn = (lt["x0"] + lt["sway"] * math.sin(t * lt["freq"] + lt["phase"]) + px * lt["depth"]) % 1.08 - 0.04
            cx = xn * W
            cy = (yn + py * lt["depth"] * 0.5) * H
            flick = 0.86 + 0.14 * math.sin(t * lt["flick_f"] + lt["phase"]) + 0.10 * rms
            d = lt["depth"]

            # Outer warm candle halo
            g_rad = 48 if d > 0.70 else (30 if d > 0.45 else 18)
            _stamp_add(buf, cx, cy, self.host.glow_kernels[g_rad], (1.00, 0.52, 0.16), 0.34 * d * flick * weight)

            # Iconic glowing paper sky lantern silhouette (rounded warm dome top + tapered base + bright flame opening)
            sz = lt["size"] * (1.28 if d > 0.58 else 1.05)
            if d > 0.38:
                dome_pts = np.array([
                    [int(cx - sz * 0.34), int(cy - sz * 0.72)],
                    [int(cx), int(cy - sz * 0.84)],
                    [int(cx + sz * 0.34), int(cy - sz * 0.72)],
                    [int(cx + sz * 0.52), int(cy - sz * 0.30)],
                    [int(cx + sz * 0.34), int(cy + sz * 0.58)],
                    [int(cx - sz * 0.34), int(cy + sz * 0.58)],
                    [int(cx - sz * 0.52), int(cy - sz * 0.30)],
                ], dtype=np.int32)
                col_paper = (0.98 * d * flick, 0.56 * d * flick, 0.18 * d * flick)
                cv2.fillPoly(lantern_body, [dome_pts], col_paper, cv2.LINE_AA)
                # Subtle bright golden flame wick glowing near the lower opening
                flame_r = max(2, int(sz * 0.22))
                cv2.circle(
                    lantern_core,
                    (int(cx), int(cy + sz * 0.30)),
                    flame_r,
                    (1.00 * d * flick, 0.92 * d * flick, 0.58 * d * flick),
                    -1,
                    cv2.LINE_AA,
                )
            else:
                _stamp_add(buf, cx, cy, self.host.bokeh_kernels[8], (1.00, 0.76, 0.36), 0.34 * d * flick * weight)

        # Crisp-yet-creamy telephoto softness so the tapered paper lantern silhouettes remain recognizable
        lantern_soft = cv2.GaussianBlur(lantern_body, (0, 0), sigmaX=1.7, sigmaY=1.7)
        core_soft = cv2.GaussianBlur(lantern_core, (0, 0), sigmaX=2.2, sigmaY=2.2)
        buf += (lantern_soft * 0.78 + core_soft * 0.95) * weight

    # ------------------------------------------------------------------
    # 6. MISTY BRIDGE DISTANCE (two separated silhouettes on twilight bridge)
    # ------------------------------------------------------------------
    def _misty_bridge_distance(self, buf: np.ndarray, t: float, pose: CameraPose, rms: float, weight: float, params: Dict) -> None:
        H, W = self.hh, self.hw
        vp_x = W * (0.50 - pose.cx * 0.00018)
        vp_y = H * (0.56 - pose.cy * 0.00012)

        # Misty indigo twilight fog
        shift = int(t * 20.0) % W
        fog = np.roll(self.host.fog_tile, shift, axis=1)
        buf += (fog * 0.34 * weight)[:, :, None] * np.array([0.14, 0.22, 0.38], dtype=np.float32)[None, None, :]

        # Perspective bridge rails & receding warm sodium lampposts
        rail_buf = np.zeros((H, W, 3), dtype=np.float32)
        for side in (-1.0, 1.0):
            x_near = int(vp_x + side * W * 0.52)
            cv2.line(rail_buf, (int(vp_x + side * 22), int(vp_y)), (x_near, int(H * 0.96)), (0.28, 0.38, 0.56), 3, cv2.LINE_AA)
            cv2.line(rail_buf, (int(vp_x + side * 22), int(vp_y - 16)), (x_near, int(H * 0.80)), (0.22, 0.32, 0.48), 2, cv2.LINE_AA)
            for k in range(6):
                z = 0.14 + k * 0.14
                sc = 1.0 / (z * 3.0 + 0.32)
                lx = vp_x + side * (W * 0.18 * sc)
                ly_base = vp_y + (H * 0.14 * sc)
                ly_top = vp_y - (H * 0.14 * sc)
                cv2.line(rail_buf, (int(lx), int(ly_top)), (int(lx), int(ly_base)), (0.18, 0.24, 0.36), max(2, int(2.6 * sc)), cv2.LINE_AA)
                rad = 17 if sc > 1.0 else (12 if sc > 0.6 else 8)
                tw = 0.88 + 0.12 * math.sin(t * 2.4 + k * 1.3 + side)
                _stamp_add(buf, lx, ly_top, self.host.glow_kernels[30 if sc > 0.8 else 18], (1.00, 0.70, 0.30), 0.34 * tw * weight)
                _stamp_add(buf, lx, ly_top, self.host.bokeh_kernels[rad], (1.00, 0.86, 0.56), 0.32 * tw * weight)

        buf += cv2.GaussianBlur(rail_buf, (0, 0), sigmaX=3.2, sigmaY=3.2) * (0.85 * weight)

        # Two separated silhouettes standing apart on left and right sides of the bridge
        dx = int(round(-pose.cx * 0.036))
        dy = int(round(-pose.cy * 0.020))
        M = np.float32([[1, 0, dx], [0, 1, dy]])
        la = cv2.warpAffine(self.bridge_left_a, M, (W, H), borderMode=cv2.BORDER_CONSTANT, borderValue=0)
        ra = cv2.warpAffine(self.bridge_right_a, M, (W, H), borderMode=cv2.BORDER_CONSTANT, borderValue=0)
        lrim = cv2.warpAffine(self.bridge_left_rim, M, (W, H), borderMode=cv2.BORDER_CONSTANT, borderValue=0)
        rrim = cv2.warpAffine(self.bridge_right_rim, M, (W, H), borderMode=cv2.BORDER_CONSTANT, borderValue=0)

        sil = np.clip((la + ra) * 0.86 * weight, 0.0, 0.88)
        buf *= (1.0 - sil[:, :, None])
        buf += (lrim[:, :, None] * 0.42 * weight) * np.array([0.62, 0.80, 1.00], dtype=np.float32)[None, None, :]
        buf += (rrim[:, :, None] * 0.46 * weight) * np.array([1.00, 0.76, 0.38], dtype=np.float32)[None, None, :]

    # ------------------------------------------------------------------
    # 7. CRIMSON PULSE EMBER FIELD (intense longing & acoustic heartbeat)
    # ------------------------------------------------------------------
    def _crimson_pulse_ember_field(self, buf: np.ndarray, t: float, pose: CameraPose, rms: float, weight: float, params: Dict) -> None:
        H, W = self.hh, self.hw
        px = -pose.cx * 0.00022
        py = -pose.cy * 0.00018

        # Deep crimson-velvet & burnt-amber radial mood
        cx = 0.50 + px * 0.5
        cy = 0.50 + py * 0.5
        dx = self.gx - cx
        dy = (self.gy - cy) * self.aspect
        dist = np.sqrt(dx * dx + dy * dy)
        core = np.exp(-(dist * dist) / 0.24)
        buf += (core * (0.34 + 0.16 * rms) * weight)[:, :, None] * np.array([0.64, 0.14, 0.20], dtype=np.float32)[None, None, :]

        # Concentric crimson longing acoustic ripples synced to RMS
        ring_acc = np.zeros((H, W), dtype=np.float32)
        period = float(params.get("period", 1.55))
        for k in range(3):
            prog = ((t / period) + k / 3.0) % 1.0
            rad = 0.06 + prog * 0.66
            rw = 0.012 + 0.016 * prog
            ring = np.exp(-((dist - rad) / rw) ** 2)
            fade = ((1.0 - prog) ** 1.40) * smoothstep(0.0, 0.08, prog)
            ring_acc += ring * fade
        buf += (ring_acc * (0.32 + 0.24 * rms) * weight)[:, :, None] * np.array([1.00, 0.28, 0.34], dtype=np.float32)[None, None, :]

        # Surging copper-gold & rose embers rising faster with intensity
        for e in self.host.embers:
            y_pos = (e["y0"] - t * e["vy"] * 1.45) % 1.0
            x_pos = (e["x0"] + 0.022 * math.sin(t * 1.5 + e["phase"]) + px * e["depth"]) % 1.0
            flick = 0.68 + 0.32 * math.sin(t * 3.4 + e["phase"])
            col = (1.00, 0.34 + 0.42 * e["warmth"], 0.18 + 0.18 * e["warmth"])
            _stamp_add(buf, x_pos * W, y_pos * H, self.host.bokeh_kernels[e["radius"]], col, 0.34 * e["depth"] * flick * weight)

    # ------------------------------------------------------------------
    # 8. SUNBREAK CLOUD RAYS (golden god-rays breaking through storm clouds)
    # ------------------------------------------------------------------
    def _sunbreak_cloud_rays(self, buf: np.ndarray, t: float, pose: CameraPose, rms: float, weight: float, params: Dict) -> None:
        H, W = self.hh, self.hw
        sun_x = 0.50 - pose.cx * 0.00018
        sun_y = 0.21 - pose.cy * 0.00010

        # Parting storm clouds framing the upper sunbreak
        shift1 = int(t * 32.0) % W
        shift2 = int(t * 50.0) % W
        cloud = np.roll(self.host.fog_tile, shift1, axis=1)
        cloud2 = np.roll(self.host.fog_detail, -shift2, axis=1)
        dx = self.gx - sun_x
        dy = np.maximum(0.001, self.gy - sun_y)
        angle = np.arctan2(dx, dy)
        dist = np.sqrt(dx * dx + (dy * self.aspect) ** 2)

        # Warm golden sky glow behind parting cloud canopy
        sky_gold = np.exp(-(((self.gx - sun_x) ** 2) / 0.24 + (((self.gy - sun_y) * self.aspect) ** 2) / 0.34))
        buf += (sky_gold * 0.36 * weight)[:, :, None] * np.array([0.85, 0.54, 0.24], dtype=np.float32)[None, None, :]

        # Volumetric diagonal crepuscular god-rays fanning down from the sunbreak
        rays = (
            0.55
            + 0.45 * np.cos(angle * 11.0 + math.sin(t * 0.65) * 0.45)
        ) ** 2
        ray_env = (self.gy >= sun_y - 0.04).astype(np.float32) * np.exp(-dist * 1.45) * np.exp(-(angle / 0.92) ** 2)
        vol = rays * ray_env * (0.68 + 0.32 * cloud) * (0.85 + 0.25 * rms)
        buf += (vol * 0.85 * weight)[:, :, None] * np.array([1.00, 0.78, 0.40], dtype=np.float32)[None, None, :]

        # Sculpted dark storm cloud banks flanking left & right of the break with silver-gold rim
        cloud_band = np.clip((0.36 - self.gy) / 0.24, 0.0, 1.0)
        part_gap = np.clip((np.abs(self.gx - sun_x) - 0.11) / 0.22, 0.0, 1.0)
        bank = np.clip((cloud * 0.65 + cloud2 * 0.55 - 0.22) * 1.45, 0.0, 1.0) * cloud_band * part_gap
        buf *= (1.0 - np.clip(bank * 0.68 * weight, 0.0, 0.72))[:, :, None]
        buf += (bank * 0.24 * weight)[:, :, None] * np.array([0.14, 0.18, 0.32], dtype=np.float32)[None, None, :]
        # Silver-gold sun-lit lining along the inner cloud edge facing the sunbreak
        lining = np.exp(-((np.abs(self.gx - sun_x) - 0.17) / 0.065) ** 2) * cloud_band * (0.45 + 0.55 * cloud)
        buf += (lining * 0.50 * weight)[:, :, None] * np.array([1.00, 0.84, 0.52], dtype=np.float32)[None, None, :]

        # Radiant sun core + horizontal anamorphic lens flare
        _stamp_add(buf, sun_x * W, sun_y * H, self.host.glow_kernels[48], (1.00, 0.74, 0.30), 0.75 * weight)
        _stamp_add(buf, sun_x * W, sun_y * H, self.host.bokeh_kernels[24], (1.00, 0.92, 0.66), 0.82 * weight)
        flare = np.exp(-((self.gx - sun_x) / 0.34) ** 2) * np.exp(-((self.gy - sun_y) / 0.012) ** 2)
        buf += (flare * (0.48 + 0.22 * rms) * weight)[:, :, None] * np.array([1.00, 0.86, 0.56], dtype=np.float32)[None, None, :]

    # ------------------------------------------------------------------
    # 9. MIDNIGHT CITY BOKEH RUSH (Wong Kar-Wai gliding urban night lights)
    # ------------------------------------------------------------------
    def _midnight_city_bokeh_rush(self, buf: np.ndarray, t: float, pose: CameraPose, rms: float, weight: float, params: Dict) -> None:
        H, W = self.hh, self.hw
        px = -pose.cx * 0.00024

        # Deep nocturnal magenta-indigo city haze
        city_haze = np.exp(-((self.gy - 0.55) / 0.32) ** 2)
        buf += (city_haze * 0.24 * weight)[:, :, None] * np.array([0.24, 0.14, 0.26], dtype=np.float32)[None, None, :]

        # Out-of-focus midnight city skyline silhouette & blurred warm apartment windows
        dx_c = int(round((-t * 14.0 - pose.cx * 0.025))) % W
        sky_a = np.roll(self.city_skyline_a, dx_c, axis=1)
        sky_w = np.roll(self.city_windows, dx_c, axis=1)
        buf *= (1.0 - np.clip(sky_a * 0.62 * weight, 0.0, 0.66))[:, :, None]
        buf += (sky_w * 0.52 * weight)[:, :, None] * np.array([1.00, 0.76, 0.38], dtype=np.float32)[None, None, :]

        # Gliding out-of-focus traffic & neon bokeh orbs + wet asphalt mirror streaks below y=0.73
        for orb in self.city_orbs:
            xn = (orb["x0"] - t * orb["vx"] + px * orb["depth"]) % 1.24 - 0.12
            yn = orb["y0"] + 0.008 * math.sin(t * 1.4 + orb["phase"])
            pulse = (0.86 + 0.14 * math.sin(t * 3.1 + orb["phase"])) * (0.92 + 0.18 * rms)
            a = orb["alpha"] * pulse * weight
            _stamp_add(buf, xn * W, yn * H, self.host.bokeh_kernels[orb["rad"]], orb["color"], a)
            if yn > 0.35:
                ry = 0.73 + (0.73 - yn) * 0.62
                if ry < 0.98:
                    _stamp_add(buf, xn * W, ry * H, self.host.glow_kernels[18], orb["color"], a * 0.44)

        # Organic wet-asphalt reflection shimmer at bottom (horizontal wave distortion prevents banding)
        road = np.clip((self.gy - 0.73) / 0.10, 0.0, 1.0)
        d_road = np.clip((self.gy - 0.73) / 0.27, 0.0, 1.0)
        rip = 0.55 + 0.45 * np.sin((self.gy * 42.0 / (0.28 + d_road)) + np.sin(self.gx * 16.0 - t * 2.5) * 1.8)
        buf *= (1.0 - road * 0.20 * weight)[:, :, None]
        buf += (road * rip * 0.11 * weight)[:, :, None] * np.array([0.42, 0.30, 0.46], dtype=np.float32)[None, None, :]

    # ------------------------------------------------------------------
    # 10. STARLIT CONSTELLATION SKY (infinite open sky & shooting stars)
    # ------------------------------------------------------------------
    def _starlit_constellation_sky(self, buf: np.ndarray, t: float, pose: CameraPose, rms: float, weight: float, params: Dict) -> None:
        H, W = self.hh, self.hw
        px = -pose.cx * 0.00014
        py = -pose.cy * 0.00010

        # Diagonal Milky Way galactic nebula band
        diag = (self.gx - 0.50 + px * 0.4) * 0.78 + (self.gy - 0.46 + py * 0.4) * 0.62
        mw = np.exp(-((diag) / 0.24) ** 2) * (0.55 + 0.45 * self.host.fog_tile)
        buf += (mw * 0.32 * weight)[:, :, None] * np.array([0.18, 0.28, 0.54], dtype=np.float32)[None, None, :]
        mw_warm = np.exp(-((diag - 0.04) / 0.13) ** 2) * (0.50 + 0.50 * self.host.fog_detail)
        buf += (mw_warm * 0.22 * weight)[:, :, None] * np.array([0.56, 0.40, 0.28], dtype=np.float32)[None, None, :]

        # Delicate golden constellation hairlines
        const_img = np.zeros((H, W), dtype=np.float32)
        for (x0, y0), (x1, y1) in self.constellation_edges:
            p0 = (int((x0 + px * 0.5) * W), int((y0 + py * 0.5) * H))
            p1 = (int((x1 + px * 0.5) * W), int((y1 + py * 0.5) * H))
            cv2.line(const_img, p0, p1, 0.28, 1, cv2.LINE_AA)
            _stamp_add(buf, p0[0], p0[1], self.host.bokeh_kernels[5], (1.00, 0.88, 0.58), 0.34 * weight)
            _stamp_add(buf, p1[0], p1[1], self.host.bokeh_kernels[5], (1.00, 0.88, 0.58), 0.34 * weight)
        buf += (const_img * weight)[:, :, None] * np.array([0.92, 0.78, 0.46], dtype=np.float32)[None, None, :]

        # Twinkling starfield
        for sx, sy, rad, col, freq, ph in self.stars:
            tw = 0.45 + 0.55 * (0.5 + 0.5 * math.sin(t * freq + ph))
            _stamp_add(buf, ((sx + px * 0.6) % 1.0) * W, ((sy + py * 0.4) % 1.0) * H, self.host.snow_kernels[rad], col, 0.52 * tw * weight)

        # Graceful golden shooting stars arcing across the upper sky
        meteor = np.zeros((H, W), dtype=np.float32)
        for mi, (period, off_x, off_y) in enumerate([(2.6, 0.84, 0.10), (3.4, 0.64, 0.18)]):
            u = ((t + mi * 1.15) % period) / period
            if u < 0.38:
                p = u / 0.38
                hx = (off_x - p * 0.44) * W
                hy = (off_y + p * 0.22) * H
                tx = hx + 58.0
                ty = hy - 29.0
                fade = math.sin(p * math.pi)
                cv2.line(meteor, (int(tx), int(ty)), (int(hx), int(hy)), float(fade), 2, cv2.LINE_AA)
                _stamp_add(buf, hx, hy, self.host.bokeh_kernels[8], (1.00, 0.92, 0.68), 0.65 * fade * weight)
        m_glow = cv2.GaussianBlur(meteor, (0, 0), sigmaX=2.4, sigmaY=2.4)
        buf += ((meteor * 0.65 + m_glow * 0.85) * weight)[:, :, None] * np.array([1.00, 0.86, 0.54], dtype=np.float32)[None, None, :]

    # ------------------------------------------------------------------
    # 11. STORMY LIGHTHOUSE WAVES (golden beacon piercing dark ocean mist)
    # ------------------------------------------------------------------
    def _stormy_lighthouse_waves(self, buf: np.ndarray, t: float, pose: CameraPose, rms: float, weight: float, params: Dict) -> None:
        H, W = self.hh, self.hw
        px = int(round(-pose.cx * 0.032))
        py = int(round(-pose.cy * 0.018))

        # Stormy nocturnal ocean sky & mist
        shift = int(t * 36.0) % W
        fog = np.roll(self.host.fog_tile, shift, axis=1)
        buf += (fog * 0.32 * weight)[:, :, None] * np.array([0.12, 0.20, 0.36], dtype=np.float32)[None, None, :]

        # Lighthouse lantern origin (matches plate at 0.78*W, 0.276*H)
        lx = W * 0.78 + px
        ly = H * 0.276 + py

        # Sweeping volumetric golden lighthouse searchlight beam!
        sweep_angle = math.radians(196.0 + 26.0 * math.sin(t * 0.92))
        dir_x = math.cos(sweep_angle)
        dir_y = math.sin(sweep_angle)
        rx = self.gx * W - lx
        ry = self.gy * H - ly
        along = rx * dir_x + ry * dir_y
        perp = np.abs(-rx * dir_y + ry * dir_x)
        beam_w = np.maximum(14.0, 14.0 + np.maximum(0.0, along) * 0.22)
        in_beam = (along >= -10.0).astype(np.float32) * np.exp(-((perp / beam_w) ** 2) * 1.9) * np.exp(-np.maximum(0.0, along) / (W * 0.95))
        buf += (in_beam * (0.70 + 0.30 * fog) * (0.62 + 0.18 * rms) * weight)[:, :, None] * np.array([1.00, 0.80, 0.40], dtype=np.float32)[None, None, :]

        # Rolling dark ocean swells & wind-whipped moonlit wave crests in lower third
        sea = np.clip((self.gy - 0.68) / 0.05, 0.0, 1.0)
        d_sea = np.clip((self.gy - 0.68) / 0.32, 0.0, 1.0)
        swell = 0.5 + 0.5 * np.sin((self.gy * 52.0 / (0.20 + d_sea)) - t * 3.1 + np.sin(self.gx * 10.0 - t * 1.1) * 1.6)
        chop = 0.5 + 0.5 * np.cos((self.gx * 14.0 + t * 2.2) + np.sin(self.gy * 28.0) * 1.1)
        crest = ((swell ** 2) * (0.45 + 0.55 * chop)) * sea
        buf += (sea * (0.22 + 0.14 * swell) * weight)[:, :, None] * np.array([0.05, 0.13, 0.25], dtype=np.float32)[None, None, :]
        buf += (crest * 0.42 * weight)[:, :, None] * np.array([0.54, 0.76, 0.96], dtype=np.float32)[None, None, :]

        # Cliff & lighthouse silhouette
        M = np.float32([[1, 0, px], [0, 1, py]])
        la = cv2.warpAffine(self.lighthouse_a, M, (W, H), borderMode=cv2.BORDER_CONSTANT, borderValue=0)
        lrim = cv2.warpAffine(self.lighthouse_rim, M, (W, H), borderMode=cv2.BORDER_CONSTANT, borderValue=0)
        buf *= (1.0 - np.clip(la * 0.90 * weight, 0.0, 0.92))[:, :, None]
        buf += (lrim[:, :, None] * 0.36 * weight) * np.array([1.00, 0.80, 0.44], dtype=np.float32)[None, None, :]

        # Bright lantern beacon core
        _stamp_add(buf, lx, ly, self.host.glow_kernels[48], (1.00, 0.72, 0.28), 0.70 * weight)
        _stamp_add(buf, lx, ly, self.host.bokeh_kernels[17], (1.00, 0.92, 0.66), 0.85 * weight)

    # ------------------------------------------------------------------
    # 12. AURORA HORIZON SWELL (sweeping northern lights over dark mountains)
    # ------------------------------------------------------------------
    def _aurora_horizon_swell(self, buf: np.ndarray, t: float, pose: CameraPose, rms: float, weight: float, params: Dict) -> None:
        H, W = self.hh, self.hw
        px = -pose.cx * 0.00014

        # Silky organic sweeping multi-ribbon aurora drapes (asymmetric upward-fading curtains)
        xg = self.gx + px
        # Ribbon 1: sweeping emerald-teal curtain curving diagonally across the sky
        y_r1 = 0.27 + 0.068 * np.sin(xg * 4.6 + t * 0.62) + 0.028 * np.sin(xg * 9.2 - t * 0.85)
        dy1 = self.gy - y_r1
        # Crisp bright lower edge (dy > 0 decays quickly), silky tall upward glow (dy < 0 tapers gently)
        drape1 = np.where(dy1 >= 0.0, np.exp(-((dy1 / 0.036) ** 2)), np.exp(-((dy1 / 0.145) ** 2)))
        # Multi-frequency fine vertical aurora ray shimmer (no thick vertical pillars!)
        rays1 = 0.55 + 0.25 * np.sin(xg * 28.0 + t * 1.4 + dy1 * 6.0) + 0.20 * np.cos(xg * 47.0 - t * 1.9)

        # Ribbon 2: violet-magenta upper altitude band weaving gently behind Ribbon 1
        y_r2 = 0.20 + 0.058 * np.cos(xg * 3.8 - t * 0.52) + 0.024 * np.sin(xg * 8.1 + t * 0.74)
        dy2 = self.gy - y_r2
        drape2 = np.where(dy2 >= 0.0, np.exp(-((dy2 / 0.048) ** 2)), np.exp(-((dy2 / 0.150) ** 2)))

        # Ribbon 3: subtle golden-champagne shimmer weaving along lower horizon crest
        y_r3 = 0.33 + 0.045 * np.sin(xg * 5.8 - t * 0.68)
        dy3 = self.gy - y_r3
        drape3 = np.where(dy3 >= 0.0, np.exp(-((dy3 / 0.032) ** 2)), np.exp(-((dy3 / 0.110) ** 2)))

        buf += (drape1 * rays1 * (0.48 + 0.18 * rms) * weight)[:, :, None] * np.array([0.14, 0.76, 0.72], dtype=np.float32)[None, None, :]
        buf += (drape2 * (0.34 + 0.14 * rms) * weight)[:, :, None] * np.array([0.46, 0.24, 0.78], dtype=np.float32)[None, None, :]
        buf += (drape3 * rays1 * (0.24 + 0.12 * rms) * weight)[:, :, None] * np.array([0.92, 0.76, 0.42], dtype=np.float32)[None, None, :]

        # Subtle stars shining in upper sky
        for sx, sy, rad, col, freq, ph in self.stars[:48]:
            if sy < 0.62:
                tw = 0.5 + 0.5 * math.sin(t * freq + ph)
                _stamp_add(buf, ((sx + px * 0.5) % 1.0) * W, sy * H, self.host.snow_kernels[3], col, 0.36 * tw * weight)

        # Layered dark alpine mountain ridges with subtle aurora rim light
        dx_f = int(round(-pose.cx * 0.022))
        dx_n = int(round(-pose.cx * 0.042))
        mf = cv2.warpAffine(self.mt_far_a, np.float32([[1, 0, dx_f], [0, 1, 0]]), (W, H), borderMode=cv2.BORDER_CONSTANT, borderValue=0)
        mn = cv2.warpAffine(self.mt_near_a, np.float32([[1, 0, dx_n], [0, 1, 0]]), (W, H), borderMode=cv2.BORDER_CONSTANT, borderValue=0)
        mrim = cv2.warpAffine(self.mt_far_rim, np.float32([[1, 0, dx_f], [0, 1, 0]]), (W, H), borderMode=cv2.BORDER_CONSTANT, borderValue=0)

        buf *= (1.0 - np.clip(mf * 0.68 * weight, 0.0, 0.72))[:, :, None]
        buf += (mrim[:, :, None] * 0.36 * weight) * np.array([0.24, 0.80, 0.80], dtype=np.float32)[None, None, :]
        buf *= (1.0 - np.clip(mn * 0.88 * weight, 0.0, 0.90))[:, :, None]

    # ------------------------------------------------------------------
    # 13. UNITED SILHOUETTES AT GOLDEN DAWN (emotional climax & healing finale)
    # ------------------------------------------------------------------
    def _united_silhouettes_dawn(self, buf: np.ndarray, t: float, pose: CameraPose, rms: float, weight: float, params: Dict) -> None:
        H, W = self.hh, self.hw
        ov = pose.overview_mix
        px = -pose.cx * (0.00018 * (1.0 - 0.5 * ov))
        py = -pose.cy * 0.00010

        # Gradual dawn lift across the finale
        rise = clamp(float(params.get("dawn_lift", 0.5)) + 0.35 * ov, 0.0, 1.0)
        sun_x = 0.50 + px * 0.45
        sun_y = 0.25 - 0.03 * rise + py * 0.4
        horizon = 0.73

        # Warm rose-gold & deep velvet-plum twilight-to-dawn sky gradient (rich contrast for serif!)
        sky = np.clip((horizon + 0.04 - self.gy) / 0.14, 0.0, 1.0)
        dawn_band = np.exp(-((self.gy - (horizon - 0.03)) / 0.18) ** 2)
        sun_pool = np.exp(-(((self.gx - sun_x) ** 2) / 0.16 + (((self.gy - sun_y) * self.aspect) ** 2) / 0.22))

        buf += (sky * 0.24 * weight)[:, :, None] * np.array([0.15, 0.12, 0.28], dtype=np.float32)[None, None, :]
        buf += (dawn_band * (0.38 + 0.14 * rise) * weight)[:, :, None] * np.array([0.78, 0.34, 0.22], dtype=np.float32)[None, None, :]
        buf += (sun_pool * (0.58 + 0.20 * rms + 0.14 * ov) * weight)[:, :, None] * np.array([1.00, 0.74, 0.34], dtype=np.float32)[None, None, :]

        # Radiant sunrise orb + crisp horizontal & vertical anamorphic flare
        pulse = (0.86 + 0.24 * rms + 0.18 * ov) * weight
        _stamp_add(buf, sun_x * W, sun_y * H, self.host.glow_kernels[48], (1.00, 0.66, 0.24), 0.68 * pulse)
        _stamp_add(buf, sun_x * W, sun_y * H, self.host.bokeh_kernels[24 if ov < 0.5 else 17], (1.00, 0.92, 0.64), 0.82 * pulse)

        dx_s = self.gx - sun_x
        dy_s = self.gy - sun_y
        h_ray = np.exp(-(dx_s * dx_s) / (2.0 * (0.28 + 0.12 * ov) ** 2)) * np.exp(-(dy_s * dy_s) / (2.0 * 0.0060 ** 2))
        v_ray = np.exp(-(dy_s * dy_s) / (2.0 * 0.085 ** 2)) * np.exp(-(dx_s * dx_s) / (2.0 * 0.0050 ** 2))
        buf += ((h_ray * 0.45 + v_ray * 0.28) * pulse)[:, :, None] * np.array([1.00, 0.86, 0.52], dtype=np.float32)[None, None, :]

        # Subtle velvet atmospheric twilight veil across center lyric + footer band for crisp luxury legibility
        lyric_veil = np.exp(-((self.gy - 0.53) / 0.13) ** 2)
        buf *= (1.0 - 0.38 * lyric_veil * weight)[:, :, None]

        # Organic shimmering sunrise water reflection in lower third (y >= 0.73, matching twilight_ocean wave fidelity)
        sea = np.clip((self.gy - (horizon - 0.01)) / 0.04, 0.0, 1.0)
        d_sea = np.clip((self.gy - horizon) / max(0.05, 1.0 - horizon), 0.0, 1.0)
        wave = 0.5 + 0.5 * np.sin((self.gy * 56.0 / (0.18 + d_sea)) - t * 2.1 + np.sin(self.gx * 12.0 + t * 0.6) * 1.6)
        chop = 0.5 + 0.5 * np.cos(self.gx * 19.0 - t * 1.1 + self.gy * 22.0)
        shimmer = (wave ** 2) * (0.55 + 0.45 * chop)
        sun_path = np.exp(-((self.gx - sun_x) / (0.09 + 0.24 * d_sea)) ** 2)
        buf += (sea * (0.20 + 0.08 * wave) * weight)[:, :, None] * np.array([0.18, 0.12, 0.22], dtype=np.float32)[None, None, :]
        buf += (sea * sun_path * shimmer * 0.68 * weight)[:, :, None] * np.array([1.00, 0.72, 0.34], dtype=np.float32)[None, None, :]

        # Two natural, softly rim-lit silhouettes standing closely together holding hands (below y=0.65 footer!)
        dx_u = int(round(-pose.cx * (0.024 * (1.0 - 0.6 * ov))))
        dy_u = int(round(-pose.cy * 0.012))
        M = np.float32([[1, 0, dx_u], [0, 1, dy_u]])
        ua = cv2.warpAffine(self.united_a, M, (W, H), borderMode=cv2.BORDER_CONSTANT, borderValue=0)
        urim = cv2.warpAffine(self.united_rim, M, (W, H), borderMode=cv2.BORDER_CONSTANT, borderValue=0)

        buf *= (1.0 - np.clip(ua * 0.98 * weight, 0.0, 0.985))[:, :, None]
        buf += (urim[:, :, None] * (0.36 + 0.12 * ov) * weight) * np.array([1.00, 0.78, 0.40], dtype=np.float32)[None, None, :]
