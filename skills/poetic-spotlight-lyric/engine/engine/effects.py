# [Modified by Gemini - 2026-12-03] Self-contained hex_to_rgb helper for poetic-lyric-neon engine.
# [Modified by Gemini - 2026-12-02] Added optional winter_mix halation color balance so cool frost/snow/aurora worlds stay jewel-toned alongside warm crimson/amber bloom.
# [Modified by Gemini - 2026-12-02] Procedural optical effects: RMS-reactive Bokeh Orb, Anamorphic Flare, Float32 Bloom/Halation, Directional Motion Blur, Vignette, and Film Grain.
"""Cinema-grade procedural optical post-processing and lyric-reactive visual shaders."""
import math
from typing import Dict, Tuple

import cv2
import numpy as np

from .easing import clamp, smoothstep


def hex_to_rgb(h: str) -> Tuple[int, int, int]:
    s = h.strip().lstrip("#")
    return (int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16))


class OpticalCompositor:
    """Reusable float32 HDR-style optical finishing & shader pipeline."""

    def __init__(self, width: int, height: int, theme: Dict[str, str], bloom_intensity: float = 1.0, grain_amount: float = 3.2):
        self.width = width
        self.height = height
        self.theme = theme
        self.bloom_intensity = float(bloom_intensity)
        self.grain_amount = float(grain_amount)

        # Precompute normalized coordinate grids at 1/2 resolution for ultra-fast smooth radial gradients & bokeh
        self.hw = width // 2
        self.hh = height // 2
        yy, xx = np.mgrid[0:self.hh, 0:self.hw].astype(np.float32)
        self.grid_x = xx / float(self.hw)
        self.grid_y = yy / float(self.hh)
        self.aspect = float(height) / float(width)

        # Precompute pixel coordinates at full resolution for crisp orb disc edge
        self.bg_rgb = np.array(hex_to_rgb(theme["bg"]), dtype=np.float32) / 255.0
        self.amb_rgb = np.array(hex_to_rgb(theme["ambient_glow"]), dtype=np.float32) / 255.0
        self.amb_climax_rgb = np.array(hex_to_rgb(theme["ambient_glow_climax"]), dtype=np.float32) / 255.0
        self.bokeh_core_rgb = np.array(hex_to_rgb(theme["bokeh_core"]), dtype=np.float32) / 255.0
        self.bokeh_mid_rgb = np.array(hex_to_rgb(theme["bokeh_mid"]), dtype=np.float32) / 255.0
        self.bokeh_outer_rgb = np.array(hex_to_rgb(theme["bokeh_outer"]), dtype=np.float32) / 255.0

    def render_background(
        self,
        t: float,
        glow_cx_norm: float = 0.50,
        glow_cy_norm: float = 0.48,
        glow_strength: float = 0.72,
        climax_mix: float = 0.0,
    ) -> np.ndarray:
        """
        Render pure obsidian void (#010101) with living subtle warm radial atmospheric pool.
        Returns float32 RGB image in [0, 1], shape (H, W, 3).
        """
        dx = self.grid_x - glow_cx_norm
        dy = (self.grid_y - glow_cy_norm) * self.aspect
        dist2 = dx * dx + dy * dy

        # Soft wide radial pool centered near active focal zone (never flat black monotony!)
        pool = np.exp(-dist2 * (2.6 - 0.8 * climax_mix))
        # Subtle breathing ripple so background is subtly alive
        breath = 1.0 + 0.06 * math.sin(t * 1.4)
        color = self.amb_rgb * (1.0 - climax_mix) + self.amb_climax_rgb * climax_mix

        half_bg = self.bg_rgb[None, None, :] + (pool[:, :, None] * (glow_strength * breath)) * color[None, None, :]
        return cv2.resize(half_bg, (self.width, self.height), interpolation=cv2.INTER_LINEAR)

    def composite_bokeh_orb(
        self,
        canvas: np.ndarray,
        t: float,
        rms: float,
        intensity: float,
        cx_norm: float = 0.50,
        cy_norm: float = 0.39,
        base_radius_px: float = 64.0,
    ) -> None:
        """
        Additive volumetric golden bokeh orb + multi-radius crimson/amber halo + anamorphic horizontal lens flare.
        Modifies float32 RGB canvas in-place.
        """
        if intensity <= 1e-4:
            return

        # Subtle organic float & RMS beat breathing
        cx = cx_norm + 0.012 * math.sin(t * 1.15)
        cy = cy_norm + 0.010 * math.cos(t * 0.95)
        pulse = 0.88 + 0.24 * rms + 0.05 * math.sin(t * 3.8)
        r_px = base_radius_px * pulse

        # 1. Volumetric halos & anamorphic streak at half-res (ultra smooth, super fast!)
        dx = (self.grid_x - cx) * self.width
        dy = (self.grid_y - cy) * self.height
        r2 = dx * dx + dy * dy
        dist = np.sqrt(r2 + 1e-5)

        # Multi-stage exponential radial glow calibrated to frame_15.50s.png (#FFCA65 -> #8E3314 -> #5C2412 -> #020101)
        inner_halo = np.exp(-r2 / (2.0 * (r_px * 1.55) ** 2)) * (0.44 * pulse)
        mid_halo = np.exp(-r2 / (2.0 * (r_px * 3.15) ** 2)) * (0.24 * pulse)
        outer_wash = np.exp(-r2 / (2.0 * (r_px * 5.60) ** 2)) * (0.11 * pulse)

        # Crisp feathered circular bokeh disc (stays rich golden #FFCA65, never clips flat white!)
        disc_edge = np.clip((r_px * 1.05 - dist) / max(4.0, r_px * 0.14), 0.0, 1.0)
        disc_edge = disc_edge * disc_edge * (3.0 - 2.0 * disc_edge)
        disc_core_boost = 0.88 + 0.14 * np.exp(-r2 / (2.0 * (r_px * 0.55) ** 2))
        disc = disc_edge * disc_core_boost

        # Subtle anamorphic horizontal lens flare streak across orb equator
        flare_x = np.exp(-(dx * dx) / (2.0 * (self.width * 0.38) ** 2))
        flare_y = np.exp(-(dy * dy) / (2.0 * (10.0 * pulse) ** 2))
        anamorphic = flare_x * flare_y * (0.18 * pulse)

        # Combine volumetric halo layers first (soft warm atmospheric glow)
        half_halo = (
            inner_halo[:, :, None] * self.bokeh_mid_rgb[None, None, :]
            + mid_halo[:, :, None] * self.bokeh_outer_rgb[None, None, :]
            + outer_wash[:, :, None] * (self.bokeh_outer_rgb * 0.65)[None, None, :]
            + anamorphic[:, :, None] * (self.bokeh_mid_rgb * 0.78 + self.bokeh_core_rgb * 0.22)[None, None, :]
        ) * float(intensity)

        full_halo = cv2.resize(half_halo, (self.width, self.height), interpolation=cv2.INTER_LINEAR)
        canvas += full_halo * (1.0 - 0.35 * np.clip(canvas, 0.0, 1.0))

        # Alpha-blend the rich golden-amber orb disc cleanly so core stays deep #FFCA65 after bloom (never pale yellow/white!)
        full_disc = cv2.resize(disc, (self.width, self.height), interpolation=cv2.INTER_LINEAR) * float(intensity)
        disc_a = np.clip(full_disc, 0.0, 0.96)[:, :, None]
        rich_gold = np.array([0.98, 0.66, 0.22], dtype=np.float32)
        canvas *= (1.0 - disc_a * 0.86)
        canvas += disc_a * rich_gold[None, None, :]

        # Add tiny subtle drifting bokeh dust motes around the orb for cinema depth
        rng_motes = [
            (-0.18, -0.09, 8.0, 0.14, 0.7),
            (0.21, -0.06, 6.0, 0.11, 1.3),
            (-0.14, 0.11, 5.5, 0.10, 2.1),
            (0.16, 0.08, 8.5, 0.13, 0.4),
            (0.05, -0.15, 7.0, 0.11, 1.9),
        ]
        for ox, oy, mr, ma, ph in rng_motes:
            mx = int((cx + ox + 0.02 * math.sin(t * 0.9 + ph)) * self.width)
            my = int((cy + oy + 0.02 * math.cos(t * 0.8 + ph)) * self.height)
            rad = int(mr * (0.9 + 0.22 * rms))
            x0, x1 = max(0, mx - rad * 2), min(self.width, mx + rad * 2)
            y0, y1 = max(0, my - rad * 2), min(self.height, my + rad * 2)
            if x1 > x0 and y1 > y0:
                sub_y, sub_x = np.mgrid[y0:y1, x0:x1].astype(np.float32)
                d2 = (sub_x - mx) ** 2 + (sub_y - my) ** 2
                mote = np.exp(-d2 / (2.0 * (rad * 0.65) ** 2)) * (ma * intensity * pulse)
                canvas[y0:y1, x0:x1] += mote[:, :, None] * self.bokeh_core_rgb[None, None, :]

    def apply_directional_motion_blur(self, img: np.ndarray, vx: float, vy: float, strength: float = 1.0) -> np.ndarray:
        """Velocity-driven oriented linear motion blur strictly for fast carriage-return swoops (typing stays razor-crisp!)."""
        speed = math.hypot(vx, vy)
        if strength <= 0.01 or speed < 920.0:
            return img
        # Only triggers during rapid diagonal carriage-return swoops / zooms!
        length = clamp((speed - 920.0) / 750.0, 0.0, 1.0) * 8.5 * strength
        ksize = int(round(length)) * 2 + 1
        if ksize < 3:
            return img
        ksize = min(19, ksize)
        kernel = np.zeros((ksize, ksize), dtype=np.float32)
        center = ksize // 2
        angle = math.atan2(vy, vx)
        cos_a, sin_a = math.cos(angle), math.sin(angle)
        samples = ksize * 2
        for s in range(samples):
            frac = (s / max(1, samples - 1)) - 0.5
            px = center + frac * (ksize - 1) * cos_a
            py = center + frac * (ksize - 1) * sin_a
            ix, iy = int(round(px)), int(round(py))
            if 0 <= ix < ksize and 0 <= iy < ksize:
                kernel[iy, ix] += 1.0
        ksum = float(kernel.sum())
        if ksum > 0:
            kernel /= ksum
        return cv2.filter2D(img, -1, kernel, borderType=cv2.BORDER_CONSTANT)

    def apply_optical_finishing(
        self,
        canvas: np.ndarray,
        frame_idx: int,
        global_fade: float = 1.0,
        halation_boost: float = 1.0,
        winter_mix: float = 0.0,
    ) -> np.ndarray:
        """
        Cinema post-processing pass:
        1. Dual-stage optical bloom (quarter-res tight chromatic glow + eighth-res warm/balanced phosphor halation)
        2. Subtle edge vignette
        3. Gentle highlight rolloff tone-curve (preserves rich saturated neon reds/golds/blues!)
        4. Subtle anti-banding organic film grain
        Returns uint8 RGB image (H, W, 3).
        """
        bi = self.bloom_intensity * halation_boost

        # Extract bright emissive energy
        emissive = np.maximum(canvas - 0.14, 0.0)

        # Pass 1: Tight colored token bloom (1/4 resolution)
        q_w, q_h = self.width // 4, self.height // 4
        q_small = cv2.resize(emissive, (q_w, q_h), interpolation=cv2.INTER_AREA)
        q_blur = cv2.GaussianBlur(q_small, (0, 0), sigmaX=4.6, sigmaY=4.6)
        tight_bloom = cv2.resize(q_blur, (self.width, self.height), interpolation=cv2.INTER_LINEAR)

        # Pass 2: Wide phosphor halation (1/8 resolution; blends warm phosphor with crisp neutral-gold when cool winter worlds shine)
        e_w, e_h = self.width // 8, self.height // 8
        e_small = cv2.resize(q_blur, (e_w, e_h), interpolation=cv2.INTER_AREA)
        e_blur = cv2.GaussianBlur(e_small, (0, 0), sigmaX=9.5, sigmaY=9.5)
        wm = float(clamp(winter_mix, 0.0, 1.0))
        warm_tint = np.array([1.22, 0.82, 0.56], dtype=np.float32)
        winter_tint = np.array([1.06, 0.96, 0.94], dtype=np.float32)
        tint = warm_tint * (1.0 - wm * 0.72) + winter_tint * (wm * 0.72)
        e_blur *= tint[None, None, :]
        wide_halation = cv2.resize(e_blur, (self.width, self.height), interpolation=cv2.INTER_LINEAR)

        out = canvas + tight_bloom * (0.46 * bi) + wide_halation * (0.34 * bi)

        # Subtle filmic shoulder rolloff so bright cursor/bokeh peaks never look flat/clipped
        peak = np.maximum(out - 0.88, 0.0)
        out = np.minimum(out, 0.88) + peak / (1.0 + peak * 1.45)

        # Subtle optical lens corner vignette
        if not hasattr(self, "_vig_mask"):
            vx = (self.grid_x - 0.5) * 2.0
            vy = (self.grid_y - 0.5) * 2.0
            r2 = vx * vx * 0.72 + vy * vy * 0.52
            vig_half = np.clip(1.0 - 0.34 * (r2 ** 1.35), 0.58, 1.0).astype(np.float32)
            self._vig_mask = cv2.resize(vig_half, (self.width, self.height), interpolation=cv2.INTER_LINEAR)[:, :, None]
        out *= self._vig_mask

        # Global fade (dramatic snap or outro fade-to-black)
        if global_fade < 0.999:
            out *= float(clamp(global_fade, 0.0, 1.0))

        # Convert to 0..255 float + fine native-res organic film grain (prevents H.264 dark banding cleanly!)
        out_255 = out * 255.0
        if self.grain_amount > 0.05 and global_fade > 0.02:
            rng = np.random.default_rng(1337 + frame_idx * 7919)
            g_full = rng.normal(0.0, self.grain_amount, (self.height, self.width)).astype(np.float32)
            luma_w = np.clip(out_255.max(axis=2) / 36.0, 0.14, 0.85)
            out_255 += (g_full * luma_w * clamp(global_fade, 0.0, 1.0))[:, :, None]

        return np.clip(np.nan_to_num(out_255, nan=0.0, posinf=255.0, neginf=0.0), 0.0, 255.0).astype(np.uint8)
