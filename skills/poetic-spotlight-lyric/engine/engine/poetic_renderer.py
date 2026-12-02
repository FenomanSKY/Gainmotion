# [Modified by Gemini - 2026-12-03] Poetic Single-Line Spotlight Renderer (Garamond serif/italic + moving golden spotlight sweep + 3D pinhole one-take + A24 atmospheric worlds).
"""
Core frame renderer for the Poetic One-Take Cinema Lyric Engine.

Visual grammar:
  - Single-line literary serif typography (Garamond Regular + Garamond Italic) — zero coding UI.
  - Each word blooms organically from left to right synced strictly to vocal timing while a warm
    golden spotlight sweeps rightward across the phrase with a delicate filigree hairline & ember point.
  - Continuous 3D pinhole steadicam glide + gentle ethereal drift-out transitions between lines.
  - Optional frost-glass vertical mirror reflection & 3D receding poetic echo on emotional peaks.
  - Composited over 8 A24 dark-luxury forbidden-love winter atmospheric worlds + optical bloom/grain.
"""
import math
from dataclasses import dataclass
from typing import Dict, List, Optional, Tuple

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

from .easing import clamp, get_ease, smoothstep
from .effects import OpticalCompositor, hex_to_rgb
from .poetic_bg import PoeticBackgroundCompositor
from .poetic_camera import CameraPose, LineStageGeometry, PoeticCameraRig
from .schema import PoeticLine, PoeticManifest, PoeticWord


@dataclass
class _PreRenderedWord:
    word: PoeticWord
    x0: float               # Base world px from line left
    x1: float               # Base world px from line left
    rgba_hi: np.ndarray     # Supersampled float32 RGBA (H_hi, W_hi, 4)
    color_rgb: np.ndarray   # Normalized float32 (3,)
    px_x0: int              # Supersampled x offset inside line stage canvas
    px_w: int


@dataclass
class _LineStageCache:
    line: PoeticLine
    geom: LineStageGeometry
    words: List[_PreRenderedWord]
    stage_w: int            # Supersampled canvas width (px)
    stage_h: int            # Supersampled canvas height (px)
    pad_x: int              # Supersampled left/right padding
    baseline_y: int         # Supersampled top of glyph line
    glyph_h: int            # Supersampled nominal glyph line height
    ss: float               # Supersample scale factor


def _rgb_norm(hex_col: str) -> np.ndarray:
    r, g, b = hex_to_rgb(hex_col)
    return np.array([r / 255.0, g / 255.0, b / 255.0], dtype=np.float32)


class PoeticLyricRenderer:
    """Renders 1080x1920 60 fps one-take poetic spotlight lyric frames."""

    def __init__(self, manifest: PoeticManifest):
        self.manifest = manifest
        self.W = manifest.width
        self.H = manifest.height
        self.fps = manifest.fps
        self.theme = manifest.theme
        self.layout = manifest.layout

        self.ss = float(self.layout.get("supersample", 2.6))
        self.font_size = int(self.layout.get("font_size", 88))
        self.focal = float(self.layout.get("perspective_focal", 1220.0))

        self.font_reg_hi = ImageFont.truetype(manifest.font_regular, int(round(self.font_size * self.ss)))
        self.font_ita_hi = ImageFont.truetype(manifest.font_italic, int(round(self.font_size * self.ss)))
        self.font_epigraph = ImageFont.truetype(manifest.font_italic, 30)
        self.font_title_sub = ImageFont.truetype(manifest.font_regular, 28)

        self.spotlight_rgb = _rgb_norm(self.theme.get("spotlight", "#FFE0A3"))
        self.filigree_rgb = _rgb_norm(self.theme.get("filigree", "#E8BD70"))

        self.role_colors: Dict[str, np.ndarray] = {
            "base": _rgb_norm(self.theme.get("base", "#F4EFE6")),
            "emphasis": _rgb_norm(self.theme.get("emphasis", "#F6CF82")),
            "heartache": _rgb_norm(self.theme.get("heartache", "#FF6A74")),
            "whisper": _rgb_norm(self.theme.get("whisper", "#B9D0E8")),
        }

        # Pre-render every poetic word at high DPI once per worker process (fast & razor crisp!)
        self.stages: List[_LineStageCache] = []
        self.geometries: List[LineStageGeometry] = []
        self._build_word_stages()

        # Pre-render delicate opening epigraph banner & closing subtle whisper signature
        self._epigraph_layer = self._build_epigraph_layer()
        self._title_footer_layer = self._build_title_footer_layer()

        # Continuous one-take 3D camera rig + 8 atmospheric forbidden-love worlds + optical compositor
        self.camera = PoeticCameraRig(manifest, self.geometries)
        self.bg = PoeticBackgroundCompositor(self.W, self.H, self.fps, manifest.bg_scenes, seed=2026)
        self.opt = OpticalCompositor(
            self.W,
            self.H,
            self.theme,
            bloom_intensity=float(self.layout.get("bloom_intensity", 1.06)),
            grain_amount=float(self.layout.get("grain_amount", 1.65)),
        )

    def _build_word_stages(self) -> None:
        ss = self.ss
        # Literary book-grade word spacing + italic slant overhang clearance
        space_hi = float(self.font_reg_hi.getlength(" ")) * 1.52
        glyph_h = int(round(self.font_size * 1.48 * ss))
        # Generous outer stage margins so spotlight halo decays smoothly to 0 well inside canvas
        pad_x = int(round(260 * ss))
        pad_top = int(round(110 * ss))
        # Extra room below baseline for filigree + mirror reflection
        pad_bot = int(round(230 * ss))
        stage_h = pad_top + glyph_h + pad_bot

        for line in self.manifest.lines:
            word_boxes: List[Tuple[float, float]] = []
            pre_words: List[_PreRenderedWord] = []
            cur_x_hi = 0.0

            for wi, w in enumerate(line.words):
                fnt = self.font_ita_hi if w.italic else self.font_reg_hi
                adv_hi = float(fnt.getlength(w.text))
                bbox = fnt.getbbox(w.text)
                # Render word glyph with generous horizontal & vertical margin so italic overhangs never clip
                left_pad = max(14, int(round(26 * ss)))
                right_pad = max(18, int(round(40 * ss)))
                w_img_w = int(math.ceil(max(adv_hi, bbox[2] - bbox[0]))) + left_pad + right_pad
                w_img_h = glyph_h + int(round(24 * ss))

                pil = Image.new("RGBA", (w_img_w, w_img_h), (0, 0, 0, 0))
                dr = ImageDraw.Draw(pil)
                # Subtle dark ink shadow behind glyphs so serif hairlines read cleanly over bright bokeh
                col_rgb = self.role_colors.get(w.role, self.role_colors["base"])
                r8, g8, b8 = (int(round(col_rgb[0] * 255)), int(round(col_rgb[1] * 255)), int(round(col_rgb[2] * 255)))
                draw_x = left_pad - min(0, bbox[0])
                draw_y = int(round(14 * ss))
                # Soft drop shadow
                dr.text((draw_x + int(round(2.5 * ss)), draw_y + int(round(3.5 * ss))), w.text, font=fnt, fill=(4, 4, 8, 175))
                # Main luminous poetic glyph
                dr.text((draw_x, draw_y), w.text, font=fnt, fill=(r8, g8, b8, 255))

                arr = np.asarray(pil, dtype=np.float32) / 255.0
                x0_base = cur_x_hi / ss
                x1_base = (cur_x_hi + adv_hi) / ss
                word_boxes.append((x0_base, x1_base))

                pre_words.append(
                    _PreRenderedWord(
                        word=w,
                        x0=x0_base,
                        x1=x1_base,
                        rgba_hi=arr,
                        color_rgb=col_rgb,
                        px_x0=pad_x + int(round(cur_x_hi)) - left_pad,
                        px_w=w_img_w,
                    )
                )
                italic_extra = (0.16 * self.font_size * ss) if w.italic else 0.0
                cur_x_hi += adv_hi + (space_hi + italic_extra if wi + 1 < len(line.words) else italic_extra * 0.45)

            total_w_base = cur_x_hi / ss
            stage_w = int(math.ceil(cur_x_hi)) + pad_x * 2 + int(round(80 * ss))
            geom = LineStageGeometry(
                line_idx=line.index,
                total_width=total_w_base,
                word_boxes=word_boxes,
                stage_y=line.y_offset,
            )
            self.geometries.append(geom)
            self.stages.append(
                _LineStageCache(
                    line=line,
                    geom=geom,
                    words=pre_words,
                    stage_w=stage_w,
                    stage_h=stage_h,
                    pad_x=pad_x,
                    baseline_y=pad_top,
                    glyph_h=glyph_h,
                    ss=ss,
                )
            )

    def _build_epigraph_layer(self) -> Optional[np.ndarray]:
        txt = self.manifest.epigraph.strip()
        if not txt:
            return None
        pil = Image.new("RGBA", (self.W, 120), (0, 0, 0, 0))
        dr = ImageDraw.Draw(pil)
        # Spaced literary italic epigraph centered near upper third
        tw = dr.textlength(txt, font=self.font_epigraph)
        tx = (self.W - tw) * 0.5
        dr.text((tx + 2, 42), txt, font=self.font_epigraph, fill=(0, 0, 0, 140))
        dr.text((tx, 40), txt, font=self.font_epigraph, fill=(234, 210, 168, 225))
        # Tiny delicate golden diamond ornaments flanking the epigraph
        cy = 56
        for ox in (tx - 26, tx + tw + 26):
            dr.polygon([(ox, cy - 5), (ox + 5, cy), (ox, cy + 5), (ox - 5, cy)], fill=(232, 189, 112, 195))
        return np.asarray(pil, dtype=np.float32) / 255.0

    def _build_title_footer_layer(self) -> np.ndarray:
        txt = f"{self.manifest.artist}  ·  {self.manifest.title}" if self.manifest.artist else self.manifest.title
        pil = Image.new("RGBA", (self.W, 100), (0, 0, 0, 0))
        dr = ImageDraw.Draw(pil)
        tw = dr.textlength(txt, font=self.font_title_sub)
        tx = (self.W - tw) * 0.5
        dr.text((tx + 2, 36), txt, font=self.font_title_sub, fill=(0, 0, 0, 195))
        dr.text((tx, 34), txt, font=self.font_title_sub, fill=(238, 222, 194, 240))
        # Subtle flanking golden whisper rules
        cy = 50
        for x0, x1 in ((tx - 54, tx - 20), (tx + tw + 20, tx + tw + 54)):
            dr.line([(x0, cy), (x1, cy)], fill=(232, 189, 112, 175), width=2)
        return np.asarray(pil, dtype=np.float32) / 255.0

    def _rms_at(self, t: float) -> float:
        if not self.manifest.rms:
            return 0.45
        idx = int(clamp(round(t * self.fps), 0, len(self.manifest.rms) - 1))
        return float(self.manifest.rms[idx])

    def _compute_homography(
        self,
        stage: _LineStageCache,
        pose: CameraPose,
        extra_y: float = 0.0,
        extra_z: float = 0.0,
        extra_scale: float = 1.0,
    ) -> np.ndarray:
        """
        Compute 3x3 projective homography mapping supersampled stage canvas pixels -> 1080x1920 output.
        Center of line sits at stage (pad_x + total_width*ss/2, baseline_y + glyph_h*0.48).
        """
        ss = stage.ss
        # World origin at center of poetic phrase
        u_mid = stage.pad_x + (stage.geom.total_width * ss) * 0.5
        v_mid = stage.baseline_y + stage.glyph_h * 0.48

        # Map supersampled stage pixel (u, v) -> base world coordinates relative to camera focus
        inv_ss = 1.0 / ss
        # Shift stage relative to camera focal point (pose.cx, pose.cy)
        T_stage = np.array(
            [
                [inv_ss * extra_scale, 0.0, -u_mid * inv_ss * extra_scale - pose.cx],
                [0.0, inv_ss * extra_scale, -v_mid * inv_ss * extra_scale + (stage.geom.stage_y + extra_y - pose.cy)],
                [0.0, 0.0, 1.0],
            ],
            dtype=np.float64,
        )

        # 3D pinhole rotations (gentle telephoto perspective)
        rx = math.radians(pose.rx)
        ry = math.radians(pose.ry)
        rz = math.radians(pose.rz)
        cx, sx = math.cos(rx), math.sin(rx)
        cy, sy = math.cos(ry), math.sin(ry)
        cz, sz = math.cos(rz), math.sin(rz)
        Rx = np.array([[1.0, 0.0, 0.0], [0.0, cx, -sx], [0.0, sx, cx]], dtype=np.float64)
        Ry = np.array([[cy, 0.0, sy], [0.0, 1.0, 0.0], [-sy, 0.0, cy]], dtype=np.float64)
        Rz = np.array([[cz, -sz, 0.0], [sz, cz, 0.0], [0.0, 0.0, 1.0]], dtype=np.float64)
        R = Rz @ Rx @ Ry

        f = self.focal
        dist = (f / max(0.35, pose.zoom)) + extra_z
        # 3D projection matrix for plane z=0 -> camera at (0, 0, dist)
        r0 = R[:, 0]
        r1 = R[:, 1]
        t_vec = np.array([0.0, 0.0, dist], dtype=np.float64)
        P_3d = np.column_stack([r0, r1, t_vec])

        K = np.array(
            [
                [f, 0.0, self.W * 0.50],
                [0.0, f, self.H * 0.50],
                [0.0, 0.0, 1.0],
            ],
            dtype=np.float64,
        )
        return (K @ P_3d @ T_stage).astype(np.float64)

    def _render_single_line_stage(
        self,
        stage: _LineStageCache,
        t: float,
        rms: float,
        line_alpha: float,
        is_exiting: bool = False,
    ) -> np.ndarray:
        """
        Compose one poetic line on its supersampled float32 RGBA canvas:
          - Moving golden spotlight glow sweeping left -> right along the active vocal timestamp
          - Each word blooms smoothly with gentle upward float & leading horizontal light-sweep reveal
          - Delicate golden filigree underline + luminous ember tip tracking the spotlight rightward
          - Optional frosted vertical mirror reflection beneath the filigree line
        """
        H_s, W_s = stage.stage_h, stage.stage_w
        ss = stage.ss
        buf = np.zeros((H_s, W_s, 4), dtype=np.float32)

        sx_base, prog = self.camera.spotlight_world_x(stage.line.index, t)
        sx_hi = stage.pad_x + sx_base * ss
        cy_hi = stage.baseline_y + stage.glyph_h * 0.46

        # 1. Soft atmospheric moving spotlight halo behind the illuminated phrase
        # Compute at 1/4 stage resolution for velvety Gaussian smoothness & high speed
        qw, qh = max(32, W_s // 4), max(32, H_s // 4)
        qy, qx = np.mgrid[0:qh, 0:qw].astype(np.float32)
        x_q = qx * 4.0
        y_q = qy * 4.0
        dx_q = (x_q - sx_hi) / (230.0 * ss)
        dy_q = (y_q - cy_hi) / (78.0 * ss)
        spot_q = np.exp(-(dx_q * dx_q + dy_q * dy_q) * 1.45)
        # Smooth continuous candlelight trail behind spotlight (zero hard vertical seam!)
        trail_dist = np.maximum(0.0, sx_hi - x_q) / max(40.0, 380.0 * ss)
        u_right = np.clip((sx_hi + 65.0 * ss - x_q) / (130.0 * ss), 0.0, 1.0)
        mask_right = u_right * u_right * (3.0 - 2.0 * u_right)
        u_left = np.clip((x_q - (stage.pad_x - 130.0 * ss)) / (130.0 * ss), 0.0, 1.0)
        mask_left = u_left * u_left * (3.0 - 2.0 * u_left)
        trail_q = mask_right * mask_left * np.exp(-trail_dist * 1.90) * np.exp(-(dy_q * dy_q) * 2.1) * 0.44

        # Smooth 2D outer border feather so warped spotlight NEVER reveals a rectangle box edge!
        fw_x = 135.0 * ss
        fw_y = 72.0 * ss
        ex_l = np.clip(x_q / fw_x, 0.0, 1.0)
        ex_r = np.clip((W_s - 1.0 - x_q) / fw_x, 0.0, 1.0)
        ey_t = np.clip(y_q / fw_y, 0.0, 1.0)
        ey_b = np.clip((H_s - 1.0 - y_q) / fw_y, 0.0, 1.0)
        edge_feath = (
            (ex_l * ex_l * (3.0 - 2.0 * ex_l))
            * (ex_r * ex_r * (3.0 - 2.0 * ex_r))
            * (ey_t * ey_t * (3.0 - 2.0 * ey_t))
            * (ey_b * ey_b * (3.0 - 2.0 * ey_b))
        )

        spot_intensity = (0.34 + 0.14 * rms) * smoothstep(stage.line.start - 0.18, stage.line.start + 0.22, t)
        if is_exiting:
            spot_intensity *= 0.45
        spot_field = cv2.resize(
            (spot_q + trail_q) * edge_feath * spot_intensity * line_alpha,
            (W_s, H_s),
            interpolation=cv2.INTER_LINEAR,
        )

        # Blend active spotlight tint (warms toward velvet rose on heartache words!)
        spot_col = self.spotlight_rgb.copy()
        for pw in stage.words:
            if pw.word.start - 0.05 <= t <= pw.word.end + 0.15:
                if pw.word.role == "heartache":
                    spot_col = spot_col * 0.52 + self.role_colors["heartache"] * 0.48
                elif pw.word.role == "whisper":
                    spot_col = spot_col * 0.58 + self.role_colors["whisper"] * 0.42
                break

        buf[:, :, :3] += spot_field[:, :, None] * spot_col[None, None, :]
        buf[:, :, 3] = np.maximum(buf[:, :, 3], np.clip(spot_field * 0.85, 0.0, 1.0))

        # 2. Composite each poetic word with vocal-synced bloom + left-to-right light-sweep reveal
        for pw in stage.words:
            w = pw.word
            # Begin soft anticipatory fade 60 ms before vocal onset for musical silkiness
            if t < w.start - 0.06:
                continue
            w_dur = max(0.08, w.end - w.start)
            u_in = clamp((t - (w.start - 0.05)) / min(0.32, max(0.14, w_dur * 0.72)), 0.0, 1.0)
            ease_in = get_ease("amOut")(u_in)

            # Subtle gentle upward drift (15 base px -> 0) as word blooms into the light
            lift_px = int(round((1.0 - ease_in) * 15.0 * ss))
            dst_y0 = stage.baseline_y - int(round(14 * ss)) + lift_px
            dst_x0 = pw.px_x0
            wh, ww = pw.rgba_hi.shape[:2]
            dst_y1 = dst_y0 + wh
            dst_x1 = dst_x0 + ww

            sy0, sy1 = max(0, -dst_y0), wh - max(0, dst_y1 - H_s)
            sx0, sx1 = max(0, -dst_x0), ww - max(0, dst_x1 - W_s)
            dy0, dy1 = max(0, dst_y0), min(H_s, dst_y1)
            dx0, dx1 = max(0, dst_x0), min(W_s, dst_x1)
            if dy1 <= dy0 or dx1 <= dx0:
                continue

            patch = pw.rgba_hi[sy0:sy1, sx0:sx1]
            # Smooth horizontal reveal curtain following spotlight across this word!
            xs_world = np.arange(dx0, dx1, dtype=np.float32)
            # Soft feather edge (55*ss wide) moving ahead of sx_hi
            sweep_mask = np.clip((sx_hi + 42.0 * ss - xs_world) / (58.0 * ss), 0.0, 1.0)
            sweep_mask = sweep_mask * sweep_mask * (3.0 - 2.0 * sweep_mask)
            # Once word duration finishes, lock sweep fully open
            if t >= w.end + 0.05:
                sweep_mask = np.ones_like(sweep_mask)
            else:
                sweep_mask = np.maximum(sweep_mask, ease_in * 0.35)

            # Spotlight proximity boost: active word glows slightly brighter & crisper than past words
            w_mid_hi = stage.pad_x + (pw.x0 + pw.x1) * 0.5 * ss
            prox = math.exp(-((w_mid_hi - sx_hi) / (155.0 * ss)) ** 2)
            # Past words stay elegantly luminous (0.85) while active spotlight word shines (1.16)
            luma_gain = (0.85 + 0.31 * prox) if not is_exiting else 0.78
            # Brief warm golden ignition shimmer right when word enters
            ignite = max(0.0, 1.0 - abs(t - w.start) / 0.22) * 0.28

            a = patch[:, :, 3] * (ease_in * line_alpha) * sweep_mask[None, :]
            rgb = patch[:, :, :3] * luma_gain + ignite * self.spotlight_rgb[None, None, :] * patch[:, :, 3:4]

            # Porter-Duff alpha over into stage RGBA
            inv_a = 1.0 - a[:, :, None]
            buf[dy0:dy1, dx0:dx1, :3] = buf[dy0:dy1, dx0:dx1, :3] * inv_a + rgb * a[:, :, None]
            buf[dy0:dy1, dx0:dx1, 3] = np.clip(buf[dy0:dy1, dx0:dx1, 3] * (1.0 - a) + a, 0.0, 1.0)

        # 3. Delicate golden poetic filigree underline + soft ember light tip sweeping rightward
        line_y = int(round(stage.baseline_y + stage.glyph_h * 0.94))
        line_x0 = int(round(stage.pad_x - 8 * ss))
        line_x1 = int(round(min(stage.pad_x + stage.geom.total_width * ss + 14 * ss, sx_hi + 10 * ss)))
        if line_x1 > line_x0 + 4 and 4 <= line_y < H_s - 4:
            thick = max(2, int(round(1.6 * ss)))
            xs_line = np.arange(line_x0, line_x1, dtype=np.float32)
            # Graceful taper at left start and luminous tip at right spotlight head
            len_l = max(1.0, float(line_x1 - line_x0))
            u_l = (xs_line - line_x0) / len_l
            fade_l = np.clip(u_l / 0.18, 0.0, 1.0) * (0.38 + 0.62 * (u_l ** 1.4)) * line_alpha * (0.55 if not is_exiting else 0.25)
            for dy_off in range(-thick // 2, thick // 2 + 1):
                yy = line_y + dy_off
                if 0 <= yy < H_s:
                    w_row = 1.0 - abs(dy_off) / max(1.0, thick * 0.85)
                    fa = fade_l * w_row
                    buf[yy, line_x0:line_x1, :3] += fa[:, None] * self.filigree_rgb[None, :]
                    buf[yy, line_x0:line_x1, 3] = np.maximum(buf[yy, line_x0:line_x1, 3], fa)

            # Tiny luminous pearl/ember point leading the spotlight right edge (not a code block cursor!)
            if not is_exiting and prog < 0.995:
                tip_x = line_x1
                tip_r = int(round(14 * ss))
                ty0, ty1 = max(0, line_y - tip_r), min(H_s, line_y + tip_r + 1)
                tx0, tx1 = max(0, tip_x - tip_r), min(W_s, tip_x + tip_r + 1)
                if ty1 > ty0 and tx1 > tx0:
                    yy_t, xx_t = np.mgrid[ty0:ty1, tx0:tx1].astype(np.float32)
                    d2 = ((xx_t - tip_x) ** 2 + (yy_t - line_y) ** 2) / ((3.8 * ss) ** 2)
                    ember = (np.exp(-d2 * 1.8) * 0.95 + np.exp(-d2 * 0.28) * 0.35) * line_alpha
                    buf[ty0:ty1, tx0:tx1, :3] += ember[:, :, None] * self.spotlight_rgb[None, None, :]
                    buf[ty0:ty1, tx0:tx1, 3] = np.maximum(buf[ty0:ty1, tx0:tx1, 3], np.clip(ember, 0.0, 1.0))

        # 4. Optional frosted mirror reflection directly below filigree hairline (ample clearance!)
        if stage.line.reflection and line_alpha > 0.02:
            src_y0 = max(0, stage.baseline_y - int(round(4 * ss)))
            src_y1 = min(H_s, line_y - int(round(4 * ss)))
            sh = src_y1 - src_y0
            if sh > 10:
                refl_src = buf[src_y0:src_y1, :, :].copy()
                # Vertical flip + subtle vertical compression (0.72x)
                refl_h = max(8, int(round(sh * 0.72)))
                refl_flip = cv2.resize(refl_src[::-1], (W_s, refl_h), interpolation=cv2.INTER_LINEAR)
                refl_blur = cv2.GaussianBlur(refl_flip, (0, 0), sigmaX=3.2 * ss * 0.5, sigmaY=3.2 * ss * 0.5)
                # Cool moonlight-frost tint + smooth top fade-in & exponential decay downward
                ramp = np.linspace(0.0, 1.0, refl_h, dtype=np.float32)
                top_in = np.clip(ramp / 0.10, 0.0, 1.0)
                top_in = top_in * top_in * (3.0 - 2.0 * top_in)
                decay = (0.34 * top_in * ((1.0 - ramp) ** 1.90))[:, None, None]
                frost_tint = np.array([0.78, 0.88, 1.00], dtype=np.float32)[None, None, :]
                ry0 = line_y + int(round(12 * ss))
                ry1 = min(H_s, ry0 + refl_h)
                rh = ry1 - ry0
                if rh > 0:
                    buf[ry0:ry1, :, :3] += refl_blur[:rh, :, :3] * frost_tint * decay[:rh]
                    buf[ry0:ry1, :, 3] = np.maximum(buf[ry0:ry1, :, 3], np.clip(refl_blur[:rh, :, 3] * decay[:rh, :, 0], 0.0, 1.0))

        return buf

    def _warp_and_composite_stage(
        self,
        canvas: np.ndarray,
        stage_rgba: np.ndarray,
        stage: _LineStageCache,
        pose: CameraPose,
        extra_y: float = 0.0,
        extra_z: float = 0.0,
        extra_scale: float = 1.0,
        opacity_mult: float = 1.0,
        additive_only: bool = False,
    ) -> None:
        H_mat = self._compute_homography(stage, pose, extra_y=extra_y, extra_z=extra_z, extra_scale=extra_scale)
        warped = cv2.warpPerspective(
            stage_rgba,
            H_mat,
            (self.W, self.H),
            flags=cv2.INTER_LINEAR,
            borderMode=cv2.BORDER_CONSTANT,
            borderValue=(0.0, 0.0, 0.0, 0.0),
        )
        rgb = warped[:, :, :3] * float(opacity_mult)
        a = np.clip(warped[:, :, 3:4] * float(opacity_mult), 0.0, 1.0)
        if additive_only:
            canvas += rgb
        else:
            # Blend crisp ink shadow/text cleanly while letting luminous spotlight bloom additively
            canvas *= (1.0 - a * 0.72)
            canvas += rgb

    def render_frame(self, frame_idx: int) -> np.ndarray:
        t = frame_idx / float(self.fps)
        rms = self._rms_at(t)
        pose = self.camera.pose_at_frame(frame_idx)

        # 1. Atmospheric Forbidden-Love A24 Background Worlds (half-res -> full-res float32)
        canvas, winter_mix = self.bg.render_background_layers(t, pose, rms)

        # Subtle golden bokeh orb behind climax echo on final "Merry Christmas, please don't call"
        finale_line = self.manifest.lines[-1]
        if finale_line.echo_start is not None and finale_line.echo_end is not None:
            orb_w = smoothstep(finale_line.echo_start - 0.3, finale_line.echo_start + 0.5, t) * (
                1.0 - smoothstep(finale_line.echo_end - 0.4, finale_line.echo_end + 0.4, t)
            )
            if orb_w > 0.01:
                self.opt.composite_bokeh_orb(
                    canvas, t=t, rms=rms, intensity=orb_w * 0.46, cx_norm=0.50, cy_norm=0.22, base_radius_px=42.0
                )

        # 2. Active Poetic Line + Silky One-Take Ethereal Drift-Out of Previous Line (zero hard cuts!)
        active_idx = self.camera.active_line_at(t)

        # Render previous line gently drifting upward & dissolving during handoff overlap (~0.62s)
        if active_idx > 0:
            prev_stage = self.stages[active_idx - 1]
            cur_line = self.manifest.lines[active_idx]
            handoff_t = min(prev_stage.line.hold_until, cur_line.start - 0.16)
            dt_exit = t - handoff_t
            if 0.0 <= dt_exit < 0.65:
                u_ex = dt_exit / 0.65
                exit_alpha = (1.0 - get_ease("amSmooth")(u_ex)) ** 1.35
                if exit_alpha > 0.015:
                    prev_buf = self._render_single_line_stage(prev_stage, handoff_t, rms, line_alpha=exit_alpha, is_exiting=True)
                    # Gentle ethereal float upward and back into depth DOF!
                    self._warp_and_composite_stage(
                        canvas,
                        prev_buf,
                        prev_stage,
                        pose,
                        extra_y=-76.0 * get_ease("amOut")(u_ex),
                        extra_z=190.0 * u_ex,
                        opacity_mult=exit_alpha,
                    )

        # Render current active poetic line
        cur_stage = self.stages[active_idx]
        cur_in = smoothstep(cur_stage.line.start - 0.22, cur_stage.line.start + 0.12, t)
        if cur_in > 0.005:
            cur_buf = self._render_single_line_stage(cur_stage, t, rms, line_alpha=cur_in, is_exiting=False)

            # Optional Ethereal 3D Receding Poetic Echo behind emotional climax phrase!
            ln = cur_stage.line
            if ln.echo_start is not None and ln.echo_end is not None and ln.echo_start <= t <= ln.echo_end + 0.6:
                ew = smoothstep(ln.echo_start, ln.echo_start + 0.45, t) * (1.0 - smoothstep(ln.echo_end, ln.echo_end + 0.55, t))
                if ew > 0.015:
                    for k in range(1, 6):
                        depth_k = k * (88.0 + 18.0 * rms)
                        dy_k = -k * 36.0
                        op_k = ew * (0.28 * (0.68 ** k))
                        self._warp_and_composite_stage(
                            canvas,
                            cur_buf,
                            cur_stage,
                            pose,
                            extra_y=dy_k,
                            extra_z=depth_k,
                            opacity_mult=op_k,
                            additive_only=True,
                        )

            self._warp_and_composite_stage(canvas, cur_buf, cur_stage, pose, opacity_mult=1.0)

        # 3. Delicate Opening Epigraph ("TWO WORLDS · ONE WINTER NIGHT") & Closing Artist Signature
        if self._epigraph_layer is not None and t < self.manifest.epigraph_end:
            ep_a = smoothstep(0.15, 0.95, t) * (1.0 - smoothstep(self.manifest.epigraph_end - 1.15, self.manifest.epigraph_end, t))
            if ep_a > 0.01:
                y0 = int(self.H * 0.24 - t * 6.0)
                eh = self._epigraph_layer.shape[0]
                if 0 <= y0 and y0 + eh <= self.H:
                    ea = self._epigraph_layer[:, :, 3:4] * (ep_a * 0.85)
                    canvas[y0 : y0 + eh] = canvas[y0 : y0 + eh] * (1.0 - ea) + self._epigraph_layer[:, :, :3] * ea

        if pose.overview_mix > 0.05:
            fa = smoothstep(0.15, 0.85, pose.overview_mix) * 0.92
            y0 = int(self.H * 0.65)
            fh = self._title_footer_layer.shape[0]
            if 0 <= y0 and y0 + fh <= self.H:
                ta = self._title_footer_layer[:, :, 3:4] * fa
                canvas[y0 : y0 + fh] = canvas[y0 : y0 + fh] * (1.0 - ta) + self._title_footer_layer[:, :, :3] * ta

        # 4. Periphery foreground snow bokeh drifting past camera lens
        self.bg.render_foreground_atmosphere(canvas, t, pose)

        # 5. Global smooth fade-in (0.0 -> 0.45s) & cinema fade-out
        fade_in = smoothstep(0.0, 0.45, t)
        fade_out = 1.0 - smoothstep(self.manifest.fade_out_start, self.manifest.fade_out_end, t)
        global_fade = float(clamp(fade_in * fade_out, 0.0, 1.0))

        # 6. Dual-pass optical bloom, warm/winter halation balance, vignette & fine organic film grain
        halation_boost = 1.0 + 0.14 * rms + 0.12 * pose.overview_mix
        return self.opt.apply_optical_finishing(
            canvas,
            frame_idx=frame_idx,
            global_fade=global_fade,
            halation_boost=halation_boost,
            winter_mix=winter_mix,
        )
