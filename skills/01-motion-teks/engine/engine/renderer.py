# [Diubah oleh Gemini - 2026-12-02] Renderer utama 3D Perspective Code-Lyric: FreeType Supersampled Mipmap, Per-Line DOF, Crimson Cursor Trail, Autocomplete Popup, Mirror Reflection, dan 3D Infinite Echo Tunnel.
"""Core 3D Code-Lyric Frame Renderer with dual-level mipmapping and modular effects."""
import math
from dataclasses import dataclass
from typing import Dict, List, Optional, Tuple

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

from .camera import CameraPose, CameraRig3D
from .easing import clamp, get_ease, smoothstep
from .effects import OpticalCompositor
from .schema import CodeLineSpec, EffectSpec, SongManifest
from .theme import hex_to_rgb
from .timeline import CursorState, SongTimeline


@dataclass
class LineTextureCache:
    line_idx: int
    tex_scale: float         # High-res supersample factor (e.g. 3.5)
    mip_scale: float         # Low-res overview mipmap factor (e.g. 1.5)
    origin_x: float          # World X of texture pixel (0, 0)
    origin_y: float          # World Y of texture pixel (0, 0)
    hi_rgb: np.ndarray       # float32 (H, W, 3) in [0, 1]
    hi_alpha: np.ndarray     # float32 (H, W) in [0, 1]
    hi_mid_rgb: np.ndarray   # pre-blurred DOF level 1
    hi_mid_alpha: np.ndarray
    hi_far_rgb: np.ndarray   # pre-blurred DOF level 2
    hi_far_alpha: np.ndarray
    mip_rgb: np.ndarray      # Overview mipmap float32
    mip_alpha: np.ndarray
    code_start_px_hi: int    # X pixel in hi texture where char 0 begins
    char_w_px_hi: float      # Monospace advance in hi pixels
    code_start_px_mip: int
    char_w_px_mip: float
    pad_x: int
    pad_y: int


class CodeLyricRenderer:
    """Renders any frame of a SongManifest at native 1080x1920 60fps with true 3D cinema quality."""

    def __init__(self, manifest: SongManifest):
        self.manifest = manifest
        self.timeline = SongTimeline(manifest)
        self.camera = CameraRig3D(manifest, self.timeline)
        self.compositor = OpticalCompositor(
            width=manifest.width,
            height=manifest.height,
            theme=manifest.theme,
            bloom_intensity=float(manifest.layout.get("bloom_intensity", 1.0)),
            grain_amount=float(manifest.layout.get("grain_amount", 3.2)),
        )

        self.supersample = float(manifest.layout["supersample"])
        self.mip_scale = 1.5
        self.hi_font_size = int(round(self.timeline.base_font_size * self.supersample))
        self.gutter_font_size = max(12, int(round(self.hi_font_size * float(manifest.layout["gutter_ratio"]))))
        self.hi_font = ImageFont.truetype(manifest.font_path, self.hi_font_size)
        self.gutter_font = ImageFont.truetype(manifest.font_path, self.gutter_font_size)
        self.popup_font = ImageFont.truetype(manifest.font_path, int(round(self.hi_font_size * 0.43)))

        self.line_caches: Dict[int, LineTextureCache] = {}
        self.popup_caches: Dict[int, Tuple[np.ndarray, np.ndarray]] = {}  # effect_idx -> (rgb, alpha)
        self._build_all_line_textures()
        self._build_all_popup_textures()

    def _role_color_rgb(self, role: str) -> Tuple[int, int, int]:
        hex_c = self.manifest.theme.get(role, self.manifest.theme["identifier"])
        return hex_to_rgb(hex_c)

    def _build_all_line_textures(self):
        tl = self.timeline
        s = self.supersample
        pad_x = int(round(28 * s))
        pad_y = int(round(24 * s))

        gutter_rgb = hex_to_rgb(self.manifest.theme["gutter"])

        for idx, line in enumerate(self.manifest.lines):
            if line.is_blank or not line.text:
                continue
            m = tl.line_metrics[idx]
            # Span from gutter left to end of code line
            world_left = m.x_gutter
            world_right = m.x_code + len(line.text) * m.char_w + m.char_w * 1.2
            span_w_hi = int(math.ceil((world_right - world_left) * s))
            tex_w = span_w_hi + pad_x * 2
            tex_h = int(math.ceil(m.font_size * 1.65 * s)) + pad_y * 2

            pil = Image.new("RGBA", (tex_w, tex_h), (0, 0, 0, 0))
            draw = ImageDraw.Draw(pil)

            # Vertical baseline placement: center code glyph vertically inside texture
            glyph_top = pad_y + int(round(m.font_size * 0.14 * s))
            # Draw zero-padded 2-digit gutter number cleanly aligned with lowercase x-height center
            g_text = f"{line.line_num:02d}"
            g_y = glyph_top + int(round(self.hi_font_size * 0.34))
            draw.text((pad_x, g_y), g_text, font=self.gutter_font, fill=(*gutter_rgb, 200))

            # Draw syntax-highlighted characters individually at exact monospace grid coordinates
            code_start_px = pad_x + int(round((m.x_code - world_left) * s))
            for ci, ch in enumerate(line.text):
                if ch == " ":
                    continue
                role = line.char_roles[ci] if ci < len(line.char_roles) else "identifier"
                rgb = self._role_color_rgb(role)
                cx = code_start_px + ci * tl.hi_char_w
                draw.text((cx, glyph_top), ch, font=self.hi_font, fill=(*rgb, 255))

            arr = np.array(pil, dtype=np.float32) / 255.0
            hi_rgb = arr[:, :, :3]
            hi_alpha = arr[:, :, 3]

            # Premultiply RGB by alpha for artifact-free Gaussian blur & perspective warping!
            hi_pm = hi_rgb * hi_alpha[:, :, None]

            # Precompute 2 DOF blur levels (sigma scaled to supersampled texture space)
            hi_mid_pm = cv2.GaussianBlur(hi_pm, (0, 0), sigmaX=3.2, sigmaY=3.2)
            hi_mid_a = cv2.GaussianBlur(hi_alpha, (0, 0), sigmaX=3.2, sigmaY=3.2)

            hi_far_pm = cv2.GaussianBlur(hi_pm, (0, 0), sigmaX=6.8, sigmaY=6.8)
            hi_far_a = cv2.GaussianBlur(hi_alpha, (0, 0), sigmaX=6.8, sigmaY=6.8)

            # Pre-filtered 1.5x overview mipmap (eliminates any aliasing when zoomed out to 1.0x!)
            ratio = self.mip_scale / s
            mip_w = max(8, int(round(tex_w * ratio)))
            mip_h = max(8, int(round(tex_h * ratio)))
            mip_pm = cv2.resize(hi_pm, (mip_w, mip_h), interpolation=cv2.INTER_AREA)
            mip_a = cv2.resize(hi_alpha, (mip_w, mip_h), interpolation=cv2.INTER_AREA)

            # Compute world origin of texture pixel (0, 0) so glyph center aligns with m.y_base
            glyph_center_v = glyph_top + self.hi_font_size * 0.56
            origin_x = world_left - pad_x / s
            origin_y = m.y_base - glyph_center_v / s

            self.line_caches[idx] = LineTextureCache(
                line_idx=idx,
                tex_scale=s,
                mip_scale=self.mip_scale,
                origin_x=origin_x,
                origin_y=origin_y,
                hi_rgb=hi_pm,
                hi_alpha=hi_alpha,
                hi_mid_rgb=hi_mid_pm,
                hi_mid_alpha=hi_mid_a,
                hi_far_rgb=hi_far_pm,
                hi_far_alpha=hi_far_a,
                mip_rgb=mip_pm,
                mip_alpha=mip_a,
                code_start_px_hi=code_start_px,
                char_w_px_hi=tl.hi_char_w,
                code_start_px_mip=int(round(code_start_px * ratio)),
                char_w_px_mip=tl.hi_char_w * ratio,
                pad_x=pad_x,
                pad_y=pad_y,
            )

    def _build_all_popup_textures(self):
        """Pre-render crisp supersampled VSCode IntelliSense autocomplete cards matching frame_07.10s.png."""
        s = self.supersample
        theme = self.manifest.theme
        bg_c = hex_to_rgb(theme["popup_bg"])
        border_c = hex_to_rgb(theme["popup_border"])
        sel_bg_c = hex_to_rgb(theme["popup_selected_bg"])
        sel_fg_c = hex_to_rgb(theme["popup_selected_fg"])
        item_fg_c = hex_to_rgb(theme["popup_item_fg"])

        for eidx, ef in enumerate(self.manifest.effects):
            if ef.kind != "autocomplete":
                continue
            items: List[str] = list(ef.params.get("items", ["suggestion1", "suggestion2"]))
            sel_idx = int(ef.params.get("selected", 0))

            row_h = int(round(30 * s))
            pad_lr = int(round(13 * s))
            max_tw = max(self.popup_font.getlength(it) for it in items)
            card_w = max(int(round(136 * s)), int(math.ceil(max_tw + pad_lr * 2.3)))
            card_h = row_h * len(items) + int(round(6 * s))
            margin = int(round(16 * s))

            pil = Image.new("RGBA", (card_w + margin * 2, card_h + margin * 2), (0, 0, 0, 0))
            draw = ImageDraw.Draw(pil)

            x0, y0 = margin, margin
            x1, y1 = margin + card_w, margin + card_h

            # Soft outer dark drop shadow
            draw.rounded_rectangle([x0 + 4, y0 + 10, x1 + 4, y1 + 12], radius=int(4 * s), fill=(0, 0, 0, 175))
            # Card body + crisp 1px border (scaled)
            draw.rounded_rectangle(
                [x0, y0, x1, y1],
                radius=int(3 * s),
                fill=(*bg_c, 242),
                outline=(*border_c, 220),
                width=max(2, int(round(1.1 * s))),
            )

            top_y = y0 + int(round(4 * s))
            for ri, text in enumerate(items):
                ry0 = top_y + ri * row_h
                ry1 = ry0 + row_h
                is_sel = (ri == sel_idx)
                if is_sel:
                    draw.rectangle([x0 + 3, ry0, x1 - 3, ry1], fill=(*sel_bg_c, 248))
                    # Subtle left ice-blue selection indicator accent (authentic VSCode touch)
                    draw.rectangle([x0 + 3, ry0 + 4, x0 + 3 + int(round(2.5 * s)), ry1 - 4], fill=(*sel_fg_c, 220))
                fg = sel_fg_c if is_sel else item_fg_c
                ty = ry0 + int(round(row_h * 0.16))
                draw.text((x0 + pad_lr, ty), text, font=self.popup_font, fill=(*fg, 255))

            arr = np.array(pil, dtype=np.float32) / 255.0
            pm = arr[:, :, :3] * arr[:, :, 3:4]
            self.popup_caches[eidx] = (pm, arr[:, :, 3])

    def _warp_and_composite_premult(
        self,
        canvas: np.ndarray,
        pm_rgb: np.ndarray,
        alpha: np.ndarray,
        H_mat: np.ndarray,
        opacity: float = 1.0,
        tint: Optional[Tuple[float, float, float]] = None,
        additive: bool = False,
    ) -> None:
        """Warp a premultiplied float32 RGBA layer via 3x3 3D homography and composite onto canvas."""
        if opacity <= 1e-4:
            return
        W, H = self.manifest.width, self.manifest.height
        # Fast screen-bounds rejection using the 4 texture corners!
        th, tw = alpha.shape[:2]
        corners = np.array([[0, 0, 1], [tw, 0, 1], [tw, th, 1], [0, th, 1]], dtype=np.float64).T
        proj = H_mat @ corners
        # Reject if behind camera (w <= 0)
        if np.all(proj[2, :] <= 1e-3):
            return
        valid = proj[2, :] > 1e-3
        sx = proj[0, valid] / proj[2, valid]
        sy = proj[1, valid] / proj[2, valid]
        if sx.max() < -80 or sx.min() > W + 80 or sy.max() < -80 or sy.min() > H + 80:
            return

        # Warp 4-channel premultiplied array in a single OpenCV call (faster than 2 warps!)
        rgba = np.empty((th, tw, 4), dtype=np.float32)
        rgba[:, :, :3] = pm_rgb
        rgba[:, :, 3] = alpha

        warped = cv2.warpPerspective(
            rgba,
            H_mat,
            (W, H),
            flags=cv2.INTER_LINEAR,
            borderMode=cv2.BORDER_CONSTANT,
            borderValue=(0.0, 0.0, 0.0, 0.0),
        )
        w_rgb = warped[:, :, :3]
        w_a = warped[:, :, 3:4] * float(opacity)

        if tint is not None:
            t_arr = np.array(tint, dtype=np.float32)[None, None, :]
            w_rgb = w_rgb * t_arr

        if additive:
            canvas += w_rgb * float(opacity)
        else:
            # Standard premultiplied alpha-over blend: out = src*op + dst*(1 - a*op)
            canvas *= (1.0 - np.clip(w_a, 0.0, 1.0))
            canvas += w_rgb * float(opacity)

    def _slice_line_texture(
        self,
        cache: LineTextureCache,
        line_idx: int,
        t: float,
        use_mip: bool,
        dof_level: float,
        allow_ignition: bool = True,
    ) -> Tuple[np.ndarray, np.ndarray, float]:
        """
        Return (pm_rgb, alpha, scale) clipped smoothly to the exact currently typed characters at time t.
        Applies 2-frame smooth char fade-in + 3-frame ignition brightness pop on newest char!
        """
        tl = self.timeline
        line = self.manifest.lines[line_idx]
        total_chars = len(line.text)
        vis_cnt = tl.visible_char_count(line_idx, t)

        if use_mip:
            base_pm = cache.mip_rgb
            base_a = cache.mip_alpha
            sc = cache.mip_scale
            code_x0 = cache.code_start_px_mip
            cw = cache.char_w_px_mip
        else:
            # Blend smoothly between sharp, mid-DOF, and far-DOF pre-cached textures!
            if dof_level <= 0.02:
                base_pm, base_a = cache.hi_rgb, cache.hi_alpha
            elif dof_level <= 0.5:
                k = dof_level / 0.5
                base_pm = cache.hi_rgb * (1.0 - k) + cache.hi_mid_rgb * k
                base_a = cache.hi_alpha * (1.0 - k) + cache.hi_mid_alpha * k
            else:
                k = clamp((dof_level - 0.5) / 0.5, 0.0, 1.0)
                base_pm = cache.hi_mid_rgb * (1.0 - k) + cache.hi_far_rgb * k
                base_a = cache.hi_mid_alpha * (1.0 - k) + cache.hi_far_alpha * k
            sc = cache.tex_scale
            code_x0 = cache.code_start_px_hi
            cw = cache.char_w_px_hi

        if vis_cnt >= total_chars and (not allow_ignition or tl.char_ignition(line_idx, total_chars - 1, t) <= 0.01):
            return base_pm, base_a, sc

        # Build fast 1D horizontal reveal & ignition mask (width = tex_w)
        tw = base_a.shape[1]
        mask_a = np.zeros(tw, dtype=np.float32)
        mask_boost = np.ones(tw, dtype=np.float32)

        # Keep gutter visible once line has activated or started typing
        if vis_cnt > 0 or line_idx == tl.active_line_at(t):
            g_end = min(tw, max(0, int(code_x0)))
            mask_a[:g_end] = 1.0

        # Revealed characters
        if vis_cnt > 0:
            # Full opacity up to vis_cnt - 2, smooth fade on last 2 chars
            solid_end = int(round(code_x0 + max(0, vis_cnt - 2) * cw))
            mask_a[int(code_x0): min(tw, solid_end)] = 1.0
            for ci in range(max(0, vis_cnt - 2), vis_cnt):
                x0 = max(0, int(round(code_x0 + ci * cw - 2)))
                x1 = min(tw, int(round(code_x0 + (ci + 1) * cw + 3)))
                ca = tl.char_alpha(line_idx, ci, t)
                mask_a[x0:x1] = np.maximum(mask_a[x0:x1], ca)
                if allow_ignition:
                    ig = tl.char_ignition(line_idx, ci, t)
                    if ig > 0.01:
                        mask_boost[x0:x1] = 1.0 + 0.36 * ig

        pm_out = base_pm * (mask_a * mask_boost)[None, :, None]
        a_out = base_a * mask_a[None, :]
        return pm_out, a_out, sc

    def _render_reflection_layer(
        self,
        canvas: np.ndarray,
        pose: CameraPose,
        ef: EffectSpec,
        t: float,
    ) -> None:
        """
        Effect #2: Mirror / Train-Window Glass Reflection (exact match to frame_09.80s.png).
        Draws thin tapered horizontal glass horizon hairline + vertically flipped live-typed reflection
        in the EXACT SAME 3D plane below the target line!
        """
        in_w = smoothstep(ef.start, ef.start + 0.35, t)
        out_w = 1.0 - smoothstep(ef.end - 0.45, ef.end, t)
        weight = in_w * out_w
        if weight <= 1e-4:
            return

        line_num = int(ef.params["line_num"])
        lidx = self.timeline.get_line_index_by_num(line_num)
        if lidx is None or lidx not in self.line_caches:
            return

        cache = self.line_caches[lidx]
        m = self.timeline.line_metrics[lidx]
        # Get live typed characters of this line (sharp hi-res)
        pm, alpha, sc = self._slice_line_texture(cache, lidx, t, use_mip=False, dof_level=0.22, allow_ignition=False)
        th, tw = alpha.shape[:2]

        # Vertically flip the live text
        flip_pm = pm[::-1, :, :].copy()
        flip_a = alpha[::-1, :].copy()

        # Soft mirror reflection blur + cool ice-blue tint + vertical fade gradient (top bright -> bottom 0)
        flip_pm = cv2.GaussianBlur(flip_pm, (0, 0), sigmaX=1.35, sigmaY=1.75)
        flip_a = cv2.GaussianBlur(flip_a, (0, 0), sigmaX=1.35, sigmaY=1.75)

        vy = np.linspace(1.0, 0.0, th, dtype=np.float32) ** 1.35
        refl_opacity = float(ef.params.get("opacity", 0.40)) * weight
        tint_hex = ef.params.get("tint", self.manifest.theme["reflection_tint"])
        tint_rgb = np.array(hex_to_rgb(tint_hex), dtype=np.float32) / 255.0
        # Blend original syntax color slightly with cool mirror tint (like glass reflection!)
        luma = (0.3 * flip_pm[:, :, 0] + 0.59 * flip_pm[:, :, 1] + 0.11 * flip_pm[:, :, 2])[:, :, None]
        glass_pm = (flip_pm * 0.25 + luma * tint_rgb[None, None, :] * 0.95) * vy[:, None, None]
        glass_a = flip_a * vy[:, None]

        # Hide the gutter digits in the reflection (reference only reflects the code text!)
        g_cut = max(0, cache.code_start_px_hi - int(round(6 * sc)))
        glass_pm[:, :g_cut, :] = 0.0
        glass_a[:, :g_cut] = 0.0

        # Draw crisp thin horizontal glass horizon hairline cleanly in the gap ABOVE the reflected glyphs!
        line_y = max(2, int(round(cache.pad_y * 0.28)))
        # Taper line gently across visible typed width + small lead
        vis_cnt = self.timeline.visible_char_count(lidx, t)
        vis_end_px = min(tw - 1, int(round(cache.code_start_px_hi + (vis_cnt + 2.5) * cache.char_w_px_hi)))
        line_mask = np.zeros(tw, dtype=np.float32)
        if vis_end_px > g_cut + 20:
            u = np.linspace(0.0, 1.0, vis_end_px - g_cut, dtype=np.float32)
            # Soft sine-bell taper so horizon line fades seamlessly at edges
            line_mask[g_cut:vis_end_px] = np.maximum(0.0, np.sin(u * math.pi)) ** 0.55

        line_rgb = np.array(hex_to_rgb(self.manifest.theme["reflection_line"]), dtype=np.float32) / 255.0
        hair_thick = max(2, int(round(0.95 * sc)))
        for dy in range(hair_thick):
            yy = min(th - 1, line_y + dy)
            glass_pm[yy, :, :] = np.maximum(glass_pm[yy, :, :], line_mask[:, None] * line_rgb[None, :] * 0.65)
            glass_a[yy, :] = np.maximum(glass_a[yy, :], line_mask * 0.65)

        # Place reflection cleanly below descenders on the SAME 3D plane!
        gap_world = m.font_size * float(ef.params.get("gap_ratio", 1.76))
        H_refl = self.camera.plane_homography(
            pose=pose,
            tex_origin_x=cache.origin_x,
            tex_origin_y=cache.origin_y + gap_world,
            tex_scale=sc,
        )
        self._warp_and_composite_premult(canvas, glass_pm, glass_a, H_refl, opacity=refl_opacity, additive=False)

    def _render_autocomplete_layer(
        self,
        canvas: np.ndarray,
        pose: CameraPose,
        eidx: int,
        ef: EffectSpec,
        t: float,
    ) -> None:
        """
        Effect #1: VSCode IntelliSense Autocomplete Popup anchored in the SAME 3D code plane (frame_07.10s.png).
        """
        if eidx not in self.popup_caches:
            return
        in_p = clamp((t - ef.start) / 0.16, 0.0, 1.0)
        out_p = clamp((ef.end - t) / 0.15, 0.0, 1.0)
        ease_in = get_ease("amOut")(in_p)
        ease_out = get_ease("amSmooth")(out_p)
        alpha_w = ease_in * ease_out
        if alpha_w <= 1e-4:
            return

        line_num = int(ef.params["line_num"])
        lidx = self.timeline.get_line_index_by_num(line_num)
        if lidx is None:
            return

        m = self.timeline.line_metrics[lidx]
        anchor_col = int(ef.params.get("anchor_col", 0))
        pm, alpha = self.popup_caches[eidx]
        sc = self.supersample

        # Subtle slide-down on enter, subtle lift on exit; anchor cleanly slightly left of token start
        slide_y = (1.0 - ease_in) * (-10.0) + (1.0 - ease_out) * (-6.0)
        margin_world = 16.0
        origin_x = m.x_code + (anchor_col - 1.2) * m.char_w - margin_world
        origin_y = m.y_base + m.font_size * 0.85 + slide_y - margin_world

        H_pop = self.camera.plane_homography(
            pose=pose,
            tex_origin_x=origin_x,
            tex_origin_y=origin_y,
            tex_scale=sc,
        )
        self._warp_and_composite_premult(canvas, pm, alpha, H_pop, opacity=alpha_w, additive=False)

    def _render_echo_tunnel_layer(
        self,
        canvas: np.ndarray,
        pose: CameraPose,
        ef: EffectSpec,
        t: float,
        rms: float,
    ) -> None:
        """
        Effect #3: 3D Infinite Echo Stack / Tunnel receding upward & deep into Z-space (frame_15.50s.png).
        """
        in_w = smoothstep(ef.start, ef.start + 0.45, t)
        out_w = 1.0 - smoothstep(ef.end - 0.35, ef.end + 0.05, t)
        weight = in_w * out_w
        if weight <= 1e-4:
            return

        echo_line_nums: List[int] = list(ef.params.get("echo_lines", [int(ef.params.get("line_num", 14))]))
        layers = int(ef.params.get("layers", 18))
        step_z = float(ef.params.get("step_z", 58.0))
        step_y = float(ef.params.get("step_y", 52.0))
        cascade_dur = float(ef.params.get("cascade_duration", 0.95))

        echo_indices = [self.timeline.get_line_index_by_num(ln) for ln in echo_line_nums]
        echo_indices = [i for i in echo_indices if i is not None and i in self.line_caches]
        if not echo_indices:
            return

        # Anchor Y reference from the bottommost echoed line
        anchor_idx = echo_indices[-1]
        anchor_m = self.timeline.line_metrics[anchor_idx]
        elapsed = max(0.0, t - ef.start)
        prog = clamp(elapsed / max(0.1, ef.end - ef.start))

        # Render back-to-front (largest k first -> closest k=1 last!) for true painter's depth order
        for k in range(layers, 0, -1):
            # Staggered cascade emergence from foreground into infinite depth!
            delay_k = (k / float(layers)) * cascade_dur
            k_in = smoothstep(delay_k, delay_k + 0.32, elapsed)
            if k_in <= 1e-4:
                continue

            # Alternating echoed lines in the stack (matches reference: tell(...) + // she's heard before repeating!)
            src_idx = echo_indices[k % len(echo_indices)]
            cache = self.line_caches[src_idx]
            src_m = self.timeline.line_metrics[src_idx]

            # Progressive DOF blur with Z-depth
            if k <= 2:
                pm, a, sc = cache.hi_rgb, cache.hi_alpha, cache.tex_scale
            elif k <= 6:
                pm, a, sc = cache.hi_mid_rgb, cache.hi_mid_alpha, cache.tex_scale
            else:
                pm, a, sc = cache.hi_far_rgb, cache.hi_far_alpha, cache.tex_scale

            # Strip gutter digits on ALL echo layers so the repeating code tunnel looks pure & uncluttered!
            g_cut = max(0, cache.code_start_px_hi - 12)
            pm = pm.copy()
            a = a.copy()
            pm[:, :g_cut, :] = 0.0
            a[:, :g_cut] = 0.0

            # True 3D dense receding carpet/tunnel climbing UP (-Y) and BACK (+Z) into dark depth!
            scroll_offset = (elapsed * 0.45) % 1.0
            k_eff = k + scroll_offset * 0.40
            z_off = k_eff * step_z + 10.0 * math.sin(t * 2.0 + k * 0.4)
            # Align echoed line onto anchor_m.y_base, then pack cleanly upward per layer
            y_align = anchor_m.y_base - src_m.y_base
            y_off = y_align - k_eff * step_y - 2.5 * rms * math.sin(k * 0.5)
            # Subtle horizontal perspective wave centering around anchor line
            x_align = (anchor_m.x_code + anchor_m.text_width * 0.5) - (src_m.x_code + src_m.text_width * 0.5)
            x_off = x_align + 6.0 * math.sin(t * 1.1 + k * 0.35) + k * 1.4

            # Controlled depth falloff + warm amber illumination near the golden bokeh orb (never washes out!)
            depth_fade = math.exp(-0.088 * k) * (0.76 if k <= 3 else 0.62)
            op = depth_fade * weight * k_in
            warm_k = clamp(1.0 - abs(k - 4.0) / 7.5, 0.0, 1.0) * (0.35 + 0.25 * rms)
            tint = (1.0 + 0.36 * warm_k, 1.0 + 0.05 * warm_k, 1.0 - 0.22 * warm_k)

            H_echo = self.camera.plane_homography(
                pose=pose,
                tex_origin_x=cache.origin_x,
                tex_origin_y=cache.origin_y,
                tex_scale=sc,
                plane_z_offset=z_off,
                plane_y_offset=y_off,
                plane_x_offset=x_off,
                extra_rx=float(k) * 0.18,
                extra_rz=-0.16 * k + 0.35 * prog * k,
            )
            self._warp_and_composite_premult(canvas, pm, a, H_echo, opacity=op, tint=tint, additive=False)

    def _render_cursor_layer(
        self,
        canvas: np.ndarray,
        pose: CameraPose,
        cstate: CursorState,
        t: float,
    ) -> None:
        """
        Render glowing crimson block cursor (#FF2420) + 6-slice horizontal motion trail / ghost smear
        directly in the 3D code plane so its tilt and depth match the typography 100%.
        """
        if not cstate.visible:
            return
        m = self.timeline.line_metrics[cstate.line_idx]
        s = self.supersample

        cw_world = m.char_w * float(self.manifest.layout["cursor_width_ratio"])
        ch_world = m.font_size * float(self.manifest.layout["cursor_height_ratio"])

        # Compute bounding box in world coordinates covering current cursor + all trail ghosts
        xs = [cstate.wx] + [tr[0] for tr in cstate.trail]
        min_wx = min(xs) - cw_world * 1.4
        max_wx = max(xs) + cw_world * 2.2
        pad_w = 18.0
        pad_h = 18.0
        origin_x = min_wx - pad_w
        origin_y = cstate.wy - ch_world * 0.5 - pad_h
        tex_w = max(32, int(math.ceil((max_wx - min_wx + pad_w * 2) * s)))
        tex_h = max(32, int(math.ceil((ch_world + pad_h * 2) * s)))

        buf = np.zeros((tex_h, tex_w, 4), dtype=np.float32)
        cur_rgb = np.array(hex_to_rgb(self.manifest.theme["cursor"]), dtype=np.float32) / 255.0
        hot_rgb = np.array([1.0, 0.34, 0.24], dtype=np.float32)

        def draw_block(wx: float, alpha_val: float, stretch_x: float = 1.0, core_hot: bool = False):
            x0 = int(round((wx - origin_x) * s))
            bw = max(4, int(round(cw_world * stretch_x * s)))
            x1 = min(tex_w - 1, x0 + bw)
            x0 = max(0, x0)
            y0 = max(0, int(round(pad_h * s)))
            y1 = min(tex_h - 1, int(round((pad_h + ch_world) * s)))
            if x1 <= x0 or y1 <= y0:
                return
            col = (cur_rgb * 0.85 + hot_rgb * 0.15) if core_hot else cur_rgb
            # Soft additive/max accumulation for smooth trail blending
            prev_a = buf[y0:y1, x0:x1, 3]
            new_a = np.maximum(prev_a, alpha_val)
            buf[y0:y1, x0:x1, :3] = np.maximum(buf[y0:y1, x0:x1, :3], col[None, None, :] * alpha_val)
            buf[y0:y1, x0:x1, 3] = new_a

        # 1. Draw decaying motion trail slices (back to front) + velocity smear bridge
        for twx, _, ta in reversed(cstate.trail):
            draw_block(twx, ta * 0.88, stretch_x=1.22, core_hot=False)

        # If moving rapidly, bridge the gap between prev position and current with silky motion smear!
        if cstate.trail:
            prev_wx = cstate.trail[0][0]
            dx_w = cstate.wx - prev_wx
            if dx_w > cw_world * 0.45:
                steps = 4
                for st in range(1, steps):
                    frac = st / float(steps)
                    draw_block(prev_wx + dx_w * frac, 0.45 * frac, stretch_x=0.95, core_hot=False)

        # 2. Main crimson block cursor with soft alive breathing pulse when idle
        idle_pulse = 0.84 + 0.16 * (0.5 + 0.5 * math.sin(t * 5.2))
        main_alpha = 1.0 * cstate.typing_activity + idle_pulse * (1.0 - cstate.typing_activity)
        # Subtle kinetic horizontal stretch on rapid jump
        speed_stretch = 1.0 + clamp(abs(cstate.vx) / 900.0, 0.0, 0.24)
        draw_block(cstate.wx, main_alpha, stretch_x=speed_stretch, core_hot=True)

        # Add intense tight local crimson glow right around the cursor block!
        glow_pm = cv2.GaussianBlur(buf[:, :, :3], (0, 0), sigmaX=7.5, sigmaY=7.5)
        buf[:, :, :3] = np.clip(buf[:, :, :3] + glow_pm * 0.72, 0.0, 1.5)
        buf[:, :, 3] = np.clip(np.maximum(buf[:, :, 3], cv2.GaussianBlur(buf[:, :, 3], (0, 0), sigmaX=6.0, sigmaY=6.0) * 0.65), 0.0, 1.0)

        H_cur = self.camera.plane_homography(
            pose=pose,
            tex_origin_x=origin_x,
            tex_origin_y=origin_y,
            tex_scale=s,
        )
        self._warp_and_composite_premult(canvas, buf[:, :, :3], buf[:, :, 3], H_cur, opacity=1.0, additive=True)

    def render_frame(self, frame_idx: int) -> np.ndarray:
        """Render single 1080x1920 uint8 RGB frame at frame_idx."""
        t = frame_idx / float(self.manifest.fps)
        pose = self.camera.pose_at_frame(frame_idx)
        cstate = self.timeline.cursor_state(t)
        rms = self.timeline.get_rms(t)
        rms_smooth = self.timeline.get_rms_smooth(t, window_frames=5)

        # Evaluate active global effects (climax mix, dramatic snap fade, overview fade-out)
        climax_mix = 0.0
        bokeh_strength = 0.0
        global_fade = 1.0
        halation_boost = 1.0
        overview_glow = 0.0

        for ef in self.manifest.effects:
            if ef.kind == "echo_tunnel" and ef.start <= t <= ef.end + 0.15:
                in_w = smoothstep(ef.start, ef.start + 0.55, t)
                out_w = 1.0 - smoothstep(ef.end - 0.35, ef.end + 0.08, t)
                climax_mix = max(climax_mix, in_w * out_w)
            elif ef.kind == "bokeh_orb" and ef.start <= t <= ef.end + 0.15:
                in_w = smoothstep(ef.start, ef.start + 0.65, t)
                out_w = 1.0 - smoothstep(ef.end - 0.38, ef.end + 0.06, t)
                bokeh_strength = max(bokeh_strength, in_w * out_w)
            elif ef.kind == "dramatic_snap" and ef.start <= t <= ef.end:
                # Smooth intense blackout collapse (matching reference 17.53s..17.70s!)
                mid = ef.start + (ef.end - ef.start) * 0.52
                if t <= mid:
                    global_fade *= 1.0 - smoothstep(ef.start, mid, t)
                else:
                    global_fade *= smoothstep(mid, ef.end, t)
            elif ef.kind == "overview_outro" and t >= ef.start:
                pull_dur = float(ef.params.get("pull_duration", 0.78))
                overview_glow = max(overview_glow, smoothstep(ef.start, ef.start + pull_dur, t))
                fade_start = float(ef.params.get("fade_out_start", self.manifest.duration - 0.42))
                fade_end = float(ef.params.get("fade_out_end", self.manifest.duration - 0.02))
                if t >= fade_start:
                    global_fade *= 1.0 - smoothstep(fade_start, fade_end, t)

        # Layer 0: Obsidian Void + Warm Living Ambient Radial Pool (keeps dark edges moody even in climax!)
        glow_strength = 0.52 + 0.42 * overview_glow + 0.16 * climax_mix + 0.08 * rms_smooth
        halation_boost = 1.0 + 0.10 * climax_mix + 0.14 * overview_glow
        canvas = self.compositor.render_background(
            t=t,
            glow_cx_norm=0.52 + 0.03 * math.sin(t * 0.7),
            glow_cy_norm=0.44 + 0.02 * math.cos(t * 0.6),
            glow_strength=glow_strength,
            climax_mix=climax_mix * 0.38,
        )

        # Layer 1: 3D Infinite Echo Tunnel (behind active code plane!)
        for ef in self.manifest.effects:
            if ef.kind == "echo_tunnel" and ef.start <= t <= ef.end + 0.15:
                self._render_echo_tunnel_layer(canvas, pose, ef, t, rms_smooth)

        # Layer 2: Main 3D Code Lines with Per-Line DOF & Real-Time Character Typing
        use_mip = pose.zoom < 1.65
        active_idx = cstate.line_idx
        dof_str = pose.dof_strength

        for idx, line in enumerate(self.manifest.lines):
            if idx not in self.line_caches:
                continue
            vis_cnt = self.timeline.visible_char_count(idx, t)
            if vis_cnt <= 0 and idx != active_idx:
                continue

            # Line distance in logical non-blank order for natural optical DOF falloff
            dist = abs(idx - active_idx)
            if dist == 0:
                line_op = 1.0
                dof_lvl = 0.0
            elif dist == 1:
                line_op = 1.0 - 0.36 * dof_str
                dof_lvl = 0.36 * dof_str
            elif dist == 2:
                line_op = 1.0 - 0.54 * dof_str
                dof_lvl = 0.68 * dof_str
            else:
                line_op = 1.0 - 0.66 * dof_str
                dof_lvl = 0.96 * dof_str

            # During climax echo tunnel, cleanly hide older lines so the 3D receding tunnel is 100% uncluttered!
            if climax_mix > 0.01 and dist >= 1:
                line_op *= (1.0 - 0.99 * climax_mix)

            cache = self.line_caches[idx]
            pm, alpha, sc = self._slice_line_texture(cache, idx, t, use_mip=use_mip, dof_level=dof_lvl, allow_ignition=(dist == 0))
            H_line = self.camera.plane_homography(
                pose=pose,
                tex_origin_x=cache.origin_x,
                tex_origin_y=cache.origin_y,
                tex_scale=sc,
            )
            self._warp_and_composite_premult(canvas, pm, alpha, H_line, opacity=line_op, additive=False)

        # Layer 3: In-Plane 3D Effects (Mirror/Glass Reflection & VSCode Autocomplete Popup)
        for eidx, ef in enumerate(self.manifest.effects):
            if ef.kind == "reflection" and ef.start <= t <= ef.end:
                self._render_reflection_layer(canvas, pose, ef, t)
            elif ef.kind == "autocomplete" and ef.start <= t <= ef.end:
                self._render_autocomplete_layer(canvas, pose, eidx, ef, t)

        # Layer 4: Crimson Block Cursor + 6-Slice Motion Trail
        self._render_cursor_layer(canvas, pose, cstate, t)

        # Layer 5: Volumetric Pulsing Golden Bokeh Orb + Anamorphic Lens Flare (on top with screen-like warm bloom)
        for ef in self.manifest.effects:
            if ef.kind == "bokeh_orb" and ef.start <= t <= ef.end + 0.15:
                in_w = smoothstep(ef.start, ef.start + 0.65, t)
                out_w = 1.0 - smoothstep(ef.end - 0.38, ef.end + 0.06, t)
                b_int = in_w * out_w * float(ef.params.get("intensity", 1.0))
                self.compositor.composite_bokeh_orb(
                    canvas=canvas,
                    t=t,
                    rms=rms_smooth,
                    intensity=b_int,
                    cx_norm=float(ef.params.get("cx", 0.50)),
                    cy_norm=float(ef.params.get("cy", 0.39)),
                    base_radius_px=float(ef.params.get("radius", 65.0)),
                )

        # Layer 6a: Velocity-Driven Directional Motion Blur (during fast diagonal carriage-return swoops!)
        mb_str = float(self.manifest.camera.get("motion_blur_strength", 1.0))
        if mb_str > 0.01:
            canvas = self.compositor.apply_directional_motion_blur(canvas, pose.vx, pose.vy, strength=mb_str)

        # Layer 6b: Multi-Pass Optical Bloom/Halation + Filmic Rolloff + Vignette + Film Grain
        return self.compositor.apply_optical_finishing(
            canvas=canvas,
            frame_idx=frame_idx,
            global_fade=global_fade,
            halation_boost=halation_boost,
        )
