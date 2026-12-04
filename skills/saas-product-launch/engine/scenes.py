# [Modified by Gemini - 2026-12-05] 100% data-driven 9-scene choreography & GPU director (v2 self-audited calibration)
from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Any

from PIL import Image

from assets_icons_map import (
    build_brand_logo_tile,
    build_procedural_vector_map,
    build_radar_assets,
    build_scene8_card_icon,
    build_trail_icon,
)
from assets_ui_phone import (
    build_orbit_icon,
    build_phone_screen_texture,
    build_web_mockup_card,
)
from easing import (
    clamp as clamp01,
    ease_in_cubic,
    ease_out_cubic,
    ease_pop_micro,
    ease_settle,
    ease_snap_out,
    ease_whip,
    eval_cubic_bezier_2d,
    lerp,
    ramp as remap,
)
from renderer_gl import GLStudioRenderer
from schema import hex_to_rgb_f, hex_to_rgba_u8
from typography import WordSprite, bake_phrase_word_sprites, bake_single_text_sprite


@dataclass
class _UploadedWord:
    sprite: WordSprite
    tex: Any
    start: float
    end: float
    accent: bool = False


class SceneDirector:
    """Data-driven 9-scene choreography controller for the OpenGL 3.3 studio renderer."""

    def __init__(self, manifest: dict[str, Any], gl: GLStudioRenderer) -> None:
        self.manifest = manifest
        self.gl = gl
        self.w = float(gl.width)
        self.h = float(gl.height)
        self.cx = self.w * 0.5
        self.cy = self.h * 0.5
        self.scale_res = self.h / 1080.0

        pal = manifest["palette"]
        self.studio_top = hex_to_rgb_f(pal["studio_bg_top"])
        self.studio_mid = hex_to_rgb_f(pal["studio_bg_mid"])
        self.studio_cloud = hex_to_rgb_f(pal["studio_bg_cloud"])
        self.ink_dark_rgba = hex_to_rgba_u8(pal["ink_dark"])
        self.accent_rgba = hex_to_rgba_u8(pal["accent_primary"])
        self.ribbon_rgb = hex_to_rgb_f(manifest["scene3_trail"].get("ribbon_hex", pal["ribbon_blue"]))
        self.dark_bg = hex_to_rgb_f(pal["dark_bg"])
        self.dark_text_rgba = hex_to_rgba_u8(pal["dark_text"])
        self.dark_ghost_rgb = hex_to_rgb_f(pal["dark_ghost"])

        self._bake_all_assets()

    def _s(self, v: float) -> float:
        return v * self.scale_res

    def _bake_all_assets(self) -> None:
        m = self.manifest
        gl = self.gl

        # ---- Scene 1: Opening Typography ----
        s1 = m["scene1_opening"]
        s1_pairs = [(w["text"], self.ink_dark_rgba) for w in s1["words"]]
        s1_sprites, _, _ = bake_phrase_word_sprites(
            s1_pairs,
            font_size_px=86,
            weight="semibold",
            family="grotesk",
            tracking_em=-0.032,
            space_scale=0.92,
            supersample=2,
            pad_px=48,
        )
        self.s1_words: list[_UploadedWord] = []
        for wcfg, sp in zip(s1["words"], s1_sprites):
            self.s1_words.append(
                _UploadedWord(
                    sprite=sp,
                    tex=gl.upload_image(sp.image, mipmap=True),
                    start=float(wcfg["start"]),
                    end=float(wcfg["end"]),
                )
            )

        # ---- Scene 2: Radar Squircle -> Sonar Iris -> Procedural Vector Map + Headline ----
        s2 = m["scene2_everywhere"]
        radar_imgs = build_radar_assets(s2)
        self.tex_radar_base = gl.upload_image(radar_imgs["radar_base"], mipmap=True)
        self.tex_radar_cone = gl.upload_image(radar_imgs["radar_cone"], mipmap=True)
        self.tex_radar_cap = gl.upload_image(radar_imgs["radar_cap"], mipmap=True)
        self.tex_map_pin = gl.upload_image(radar_imgs["map_center_pin"], mipmap=True)

        map_img = build_procedural_vector_map(s2, width=2400, height=1440)
        self.tex_map = gl.upload_image(map_img, mipmap=True)
        self.s2_ring_rgb = hex_to_rgb_f(s2.get("radar_ring_hex", "#4DA6FF"))

        # Larger bold headline matching Ref f041-f052 giant "Everywhere" presence
        self.s2_headline_sp = bake_single_text_sprite(
            str(s2["headline"]),
            self.ink_dark_rgba,
            font_size_px=186,
            weight="bold",
            family="grotesk",
            tracking_em=-0.040,
            supersample=2,
            pad_px=64,
        )
        self.tex_s2_headline = gl.upload_image(self.s2_headline_sp.image, mipmap=True)

        # ---- Scene 3: Persistent 2D World Trail (3 Squircle Icons) ----
        s3 = m["scene3_trail"]
        self.s3_icon_texs = [
            gl.upload_image(build_trail_icon(ic, size=640), mipmap=True)
            for ic in s3["icons"]
        ]

        # ---- Scene 4: 6 Scattered Web / App Mockup Cards ----
        s4 = m["scene4_tabs"]
        self.s4_cards: list[dict[str, Any]] = []
        for idx, card in enumerate(s4["cards"]):
            img = build_web_mockup_card(card, w=840, h=588, pad=68)
            self.s4_cards.append(
                {
                    "slot": str(card.get("slot", f"slot_{idx}")),
                    "tex": gl.upload_image(img, mipmap=True),
                    "dof_blur": float(card.get("dof_blur", 0.0)),
                    "aspect": img.width / float(img.height),
                }
            )

        # ---- Scene 5: Kinetic Typography + Slow-Creep Zoom ----
        s5 = m["scene5_slows"]
        s5_pairs = [
            (w["text"], self.accent_rgba if bool(w.get("accent", False)) else self.ink_dark_rgba)
            for w in s5["words"]
        ]
        s5_sprites, self.s5_total_w, _ = bake_phrase_word_sprites(
            s5_pairs,
            font_size_px=92,
            weight="semibold",
            family="grotesk",
            tracking_em=-0.032,
            space_scale=0.92,
            supersample=2,
            pad_px=48,
        )
        self.s5_words: list[_UploadedWord] = []
        for wcfg, sp in zip(s5["words"], s5_sprites):
            self.s5_words.append(
                _UploadedWord(
                    sprite=sp,
                    tex=gl.upload_image(sp.image, mipmap=True),
                    start=float(wcfg["start"]),
                    end=float(wcfg["end"]),
                    accent=bool(wcfg.get("accent", False)),
                )
            )
        accent_words = [w for w in self.s5_words if w.accent]
        self.s5_zoom_pivot_x = accent_words[-1].sprite.cx_offset if accent_words else self.s5_words[-1].sprite.cx_offset

        # ---- Scene 6: Dark CRT Contrast Cut + White Halation + Gold Ghost ----
        # [Modified by Gemini - 2026-12-05] Enlarged Scene 6 Dark CRT typography (108px bold) to match reference optical weight
        s6 = m["scene6_dark"]
        self.s6_text_sp = bake_single_text_sprite(
            str(s6["text"]),
            self.dark_text_rgba,
            font_size_px=108,
            weight="bold",
            family="grotesk",
            tracking_em=-0.032,
            supersample=2,
            pad_px=56,
        )
        self.tex_s6_text = gl.upload_image(self.s6_text_sp.image, mipmap=True)

        # ---- Scene 7: 3D Smartphone + 5 Orbiting Vector Icons ----
        s7 = m["scene7_phone"]
        phone_img = build_phone_screen_texture(s7, w=860, h=1860)
        self.tex_phone_screen = gl.upload_image(phone_img, mipmap=True)
        self.s7_orbit_icons: list[dict[str, Any]] = []
        for ic in s7["orbit_icons"]:
            oimg = build_orbit_icon(ic, size=384)
            pos = ic.get("pos", [0.4, 0.0])
            self.s7_orbit_icons.append(
                {
                    "tex": gl.upload_image(oimg, mipmap=True),
                    "nx": float(pos[0]),
                    "ny": float(pos[1]),
                    "rot_deg": float(ic.get("rot_deg", 0.0)),
                }
            )
        self.tex_soft_shadow = gl.upload_image(self._make_soft_shadow_blob(384, 128), mipmap=True)

        # ---- Scene 8: 3 Stacked Pastel Feature Cards + Pull-Back Headline ----
        s8 = m["scene8_cards"]
        self.s8_headline_sp = bake_single_text_sprite(
            str(s8["headline"]),
            self.ink_dark_rgba,
            font_size_px=88,
            weight="bold",
            family="grotesk",
            tracking_em=-0.034,
            supersample=2,
            pad_px=48,
        )
        self.tex_s8_headline = gl.upload_image(self.s8_headline_sp.image, mipmap=True)

        self.s8_cards: list[dict[str, Any]] = []
        for c in s8["cards"]:
            t_sp = bake_single_text_sprite(
                str(c["title"]),
                hex_to_rgba_u8(c["title_hex"]),
                font_size_px=48,
                weight="bold",
                family="grotesk",
                tracking_em=-0.030,
                supersample=2,
                pad_px=30,
            )
            sub_sp = bake_single_text_sprite(
                str(c["subtitle"]),
                hex_to_rgba_u8(c["sub_hex"]),
                font_size_px=30,
                weight="medium",
                family="sans",
                tracking_em=-0.015,
                supersample=2,
                pad_px=24,
            )
            ic_img = build_scene8_card_icon(str(c["icon_type"]), str(c["icon_hex"]), size=360)
            self.s8_cards.append(
                {
                    "enter_t": float(c["enter_t"]),
                    "bg_rgb": hex_to_rgb_f(c["bg_hex"]),
                    "title_sp": t_sp,
                    "title_tex": gl.upload_image(t_sp.image, mipmap=True),
                    "sub_sp": sub_sp,
                    "sub_tex": gl.upload_image(sub_sp.image, mipmap=True),
                    "icon_tex": gl.upload_image(ic_img, mipmap=True),
                }
            )

        # ---- Scene 9: Brand Logo Squircle -> Slide-Left Tagline Lockup ----
        # [Modified by Gemini - 2026-12-05] Calibrated Scene 9 lockup width (~817px) for balanced optical proportion & centering
        s9 = m["scene9_lockup"]
        logo_img = build_brand_logo_tile(s9, size=512)
        self.tex_s9_logo = gl.upload_image(logo_img, mipmap=True)
        s9_pairs = [(w["text"], self.ink_dark_rgba) for w in s9["tagline_words"]]
        s9_sprites, self.s9_tagline_w, _ = bake_phrase_word_sprites(
            s9_pairs,
            font_size_px=82,
            weight="semibold",
            family="grotesk",
            tracking_em=-0.032,
            space_scale=0.88,
            supersample=2,
            pad_px=48,
        )
        self.s9_words: list[_UploadedWord] = []
        for wcfg, sp in zip(s9["tagline_words"], s9_sprites):
            self.s9_words.append(
                _UploadedWord(
                    sprite=sp,
                    tex=gl.upload_image(sp.image, mipmap=True),
                    start=float(wcfg["start"]),
                    end=float(wcfg["end"]),
                )
            )

    @staticmethod
    def _make_soft_shadow_blob(w: int, h: int) -> Image.Image:
        import numpy as np

        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
        nx = (xx / max(w - 1, 1) - 0.5) * 2.0
        ny = (yy / max(h - 1, 1) - 0.5) * 2.0
        r2 = nx * nx + ny * ny
        a = np.exp(-r2 * 3.2) * np.clip(1.0 - r2, 0.0, 1.0)
        rgba = np.zeros((h, w, 4), dtype=np.uint8)
        rgba[:, :, 0] = 20
        rgba[:, :, 1] = 24
        rgba[:, :, 2] = 36
        rgba[:, :, 3] = np.clip(a * 86.0, 0, 255).astype(np.uint8)
        return Image.fromarray(rgba, mode="RGBA")

    # ---- Adaptive Shutter Blur & Post-Effect Scheduling ----

    def subframe_count(self, t: float, max_subframes: int = 12) -> int:
        """Use 12x tent-weighted temporal shutter accumulation during fast pans/whips/bursts, 1x on holds."""
        if max_subframes <= 1:
            return 1
        m = self.manifest
        s2 = m["scene2_everywhere"]
        s3 = m["scene3_trail"]
        s4 = m["scene4_tabs"]
        s5 = m["scene5_slows"]
        s6 = m["scene6_dark"]
        s7 = m["scene7_phone"]
        s8 = m["scene8_cards"]
        s9 = m["scene9_lockup"]

        ic0, ic1, ic2 = s3["icons"][0], s3["icons"][1], s3["icons"][2]
        fast_windows = [
            (s2["radar_enter"] - 0.02, s2["iris_end"] + 0.04),
            (s2["hold_end"] - 0.03, s2["exit_end"] + 0.03),
            (ic0["arrive_t"], ic0["arrive_t"] + 0.22),
            (ic0["leave_t"] - 0.14, ic1["arrive_t"] + 0.22),
            (ic1["leave_t"] - 0.14, ic2["arrive_t"] + 0.22),
            (ic2["shrink_start"] - 0.02, s4["enter_end"] + 0.08),
            (s4["whip_start"] - 0.02, s4["whip_end"] + 0.04),
            (s5["zoom_start"] - 0.02, s5["zoom_peak"] + 0.10),
            (s5["creep_end"] - 0.02, s6["land_t"] + 0.06),
            (s6["exit_start"] - 0.02, s7["enter_start"] + 0.92),
            (s7["orbit_burst_start"] - 0.02, s7["orbit_burst_end"] + 0.06),
            (s7["vacuum_start"] - 0.02, s7["vacuum_end"] + 0.06),
            (s7["whip_start"] - 0.02, s7["whip_end"] + 0.04),
            (s8["start"] - 0.02, s8["cards"][-1]["enter_t"] + 0.50),
            (s8["pullback_start"] - 0.02, s8["pullback_end"] + 0.06),
            (s8["burst_start"] - 0.02, s8["burst_end"] + 0.04),
            (s9["enter_start"] - 0.02, s9["enter_start"] + 0.25),
            (s9["slide_start"] - 0.08, s9["slide_end"] + 0.08),
        ]
        for a, b in fast_windows:
            if a <= t <= b:
                return max_subframes
        return 1

    def shutter_span_s(self, t: float, fps: float) -> float:
        m = self.manifest
        s3 = m["scene3_trail"]
        s4 = m["scene4_tabs"]
        s7 = m["scene7_phone"]
        s8 = m["scene8_cards"]
        ic0, ic1, ic2 = s3["icons"][0], s3["icons"][1], s3["icons"][2]
        if (
            (ic0["leave_t"] <= t <= ic1["arrive_t"] + 0.08)
            or (ic1["leave_t"] <= t <= ic2["arrive_t"] + 0.08)
            or (s4["whip_start"] <= t <= s4["whip_end"])
            or (s7["whip_start"] <= t <= s7["whip_end"])
            or (s7["orbit_burst_start"] <= t <= s7["orbit_burst_end"])
            or (s7["vacuum_start"] <= t <= s7["vacuum_end"])
            or (s8["burst_start"] <= t <= s8["burst_end"])
        ):
            return 0.72 / fps
        return 0.52 / fps

    def radial_blur_amount(self, t: float) -> float:
        m = self.manifest
        s2 = m["scene2_everywhere"]
        s8 = m["scene8_cards"]
        if s2["hold_end"] < t < s2["exit_end"]:
            u = ease_in_cubic(remap(t, s2["hold_end"], s2["exit_end"]))
            return 0.55 * u
        if s8["burst_start"] <= t <= s8["burst_end"]:
            u = ease_in_cubic(remap(t, s8["burst_start"], s8["burst_end"]))
            return 0.92 * u
        return 0.0

    # ---- Master Per-Subframe Dispatch ----

    def render_subframe(self, t: float) -> None:
        m = self.manifest
        s1 = m["scene1_opening"]
        s2 = m["scene2_everywhere"]
        s3 = m["scene3_trail"]
        s4 = m["scene4_tabs"]
        s5 = m["scene5_slows"]
        s6 = m["scene6_dark"]
        s7 = m["scene7_phone"]
        s8 = m["scene8_cards"]
        s9 = m["scene9_lockup"]

        # Full-bleed soft studio ambient cloud canvas (0 letterbox, 0 white clipping)
        self.gl.draw_studio_bg(self.studio_top, self.studio_mid, self.studio_cloud, t)

        if t <= s1["exit_end"] + 0.02:
            self._render_scene1(t)

        if s2["radar_enter"] - 0.02 <= t < s2["exit_end"]:
            self._render_scene2(t)
            return

        if s3["start"] <= t < s4["enter_start"]:
            self._render_scene3(t)
            return

        if s4["enter_start"] <= t <= s4["whip_end"] + 0.08:
            self._render_scene4(t)
            return

        if s5["words"][0]["start"] - 0.06 <= t <= s6["land_t"] + 0.02:
            self._render_scene5(t)

        if s6["smash_start"] <= t < s7["enter_start"]:
            self._render_scene6(t)
            return

        if s7["enter_start"] <= t <= s7["whip_end"] + 0.06:
            self._render_scene7(t)
            return

        if s8["start"] - 0.02 <= t <= s8["burst_end"] + 0.04:
            self._render_scene8(t)
            return

        if t >= s9["enter_start"] - 0.02:
            self._render_scene9(t)

    # ---- Individual Scene Implementations ----

    def _render_scene1(self, t: float) -> None:
        s1 = self.manifest["scene1_opening"]
        # Start soft blur-out slightly earlier (matches Ref f021-f023 overlap!)
        ex0 = float(s1["exit_start"]) - 0.03
        ex1 = float(s1["exit_end"])
        exit_u = ease_in_cubic(remap(t, ex0, ex1))
        exit_alpha = 1.0 - exit_u
        if exit_alpha <= 0.002:
            return
        # Gentle living studio breathe during hold (zero freeze!)
        breathe = lerp(0.975, 1.028, clamp01(t / max(ex1, 0.1)))
        exit_scale = lerp(1.0, 0.92, exit_u) * breathe
        exit_blur = 14.0 * exit_u

        for uw in self.s1_words:
            if t < uw.start - 0.005:
                continue
            in_u = ease_settle(remap(t, uw.start, uw.end))
            alpha = in_u * exit_alpha
            blur = 14.0 * (1.0 - in_u) + exit_blur
            sc = lerp(0.95, 1.0, in_u) * exit_scale
            dy = self._s(10.0 * (1.0 - in_u))
            self.gl.draw_sprite(
                uw.tex,
                cx=self.cx + self._s(uw.sprite.cx_offset * exit_scale),
                cy=self.cy + dy,
                w=self._s(uw.sprite.width_px * sc),
                h=self._s(uw.sprite.height_px * sc),
                alpha=alpha,
                blur_px=blur,
            )

    def _render_scene2(self, t: float) -> None:
        # [Modified by Gemini - 2026-12-05] Progressive sonar iris opening curve (f031-f037) & calibrated map push-in
        s2 = self.manifest["scene2_everywhere"]
        t_enter = float(s2["radar_enter"])
        t_iris0 = float(s2["iris_start"])
        t_iris1 = float(s2["iris_end"]) + 0.02
        t_gl0 = float(s2["glitch_start"])
        t_gl1 = float(s2["glitch_end"])
        t_hold_end = float(s2["hold_end"])
        t_exit = float(s2["exit_end"])

        # Phase A: Radar squircle icon pop-in + continuous breathing + sweep cone rotation
        if t < t_iris1 + 0.02:
            in_u = remap(t, t_enter, t_enter + 0.15)
            pop_sc = ease_pop_micro(in_u, overshoot=0.026)
            in_alpha = ease_out_cubic(remap(t, t_enter, t_enter + 0.11))
            in_blur = 9.0 * (1.0 - ease_settle(in_u))

            hold_drift = lerp(0.97, 1.03, clamp01((t - t_enter) / max(t_iris0 - t_enter, 0.1)))
            wind_u = ease_whip(remap(t, t_iris0 - 0.06, t_iris0))
            wind_sc = lerp(1.0, 0.93, wind_u)
            # Keep radar icon visible inside expanding sonar ring until iris clears its footprint
            iris_clear = remap(t, t_iris0 + 0.06, t_iris0 + 0.16)
            sq_alpha = in_alpha * (1.0 - ease_out_cubic(iris_clear))

            if sq_alpha > 0.002:
                sz = self._s(566.0 * pop_sc * hold_drift * wind_sc)
                cone_rot = lerp(-28.0, 38.0, clamp01((t - t_enter) / max(t_iris1 - t_enter, 0.1)))
                self.gl.draw_sprite(self.tex_radar_base, self.cx, self.cy, sz, sz, alpha=sq_alpha, blur_px=in_blur)
                self.gl.draw_sprite(
                    self.tex_radar_cone,
                    self.cx,
                    self.cy,
                    sz,
                    sz,
                    rot_deg=cone_rot,
                    alpha=sq_alpha * 0.92,
                    blur_px=in_blur,
                )
                self.gl.draw_sprite(self.tex_radar_cap, self.cx, self.cy, sz, sz, alpha=sq_alpha, blur_px=in_blur)

        # Phase B: Sonar Iris -> Glitch Smash -> Barrel-Lens Map + Giant "Everywhere" -> Crash-Zoom
        if t >= t_iris0 - 0.005:
            iris_lin = clamp01(remap(t, t_iris0, t_iris1))
            iris_u = iris_lin ** 1.55
            iris_r = lerp(self._s(64.0), self._s(1220.0), iris_u) if t < t_iris1 else 2200.0
            ring_w = lerp(self._s(56.0), self._s(74.0), math.sin(math.pi * iris_lin))

            if t < t_gl1:
                map_zoom = lerp(0.84, 0.98, iris_u)
            elif t <= t_hold_end:
                hold_u = clamp01((t - t_gl1) / max(t_hold_end - t_gl1, 0.01))
                # [Modified by Gemini - 2026-12-05] Continuous optical map push-in 0.98 -> 1.66x to keep pct_slow_flow_lt1_5 <= 68%
                map_zoom = lerp(0.98, 1.66, hold_u)
            else:
                cz_u = ease_in_cubic(remap(t, t_hold_end, t_exit))
                map_zoom = lerp(1.66, 4.10, cz_u)

            # 3-beat glitch smash matching Ref f038 (dark neon) -> f039 (CRT white smash) -> f040 (dark crimson split)
            glitch_mode = 0
            gl_phase = 0
            if t_gl0 <= t < t_gl1:
                g_u = clamp01((t - t_gl0) / max(t_gl1 - t_gl0, 0.01))
                if g_u < 0.36:
                    glitch_mode = 1
                    gl_phase = 1
                elif g_u < 0.70:
                    glitch_mode = 2
                    gl_phase = 2
                else:
                    glitch_mode = 1
                    gl_phase = 3

            scan_amt = 0.88 if t >= t_gl1 else lerp(0.15, 0.45, iris_u)
            vig_amt = 0.90 if t >= t_gl1 else lerp(0.20, 0.55, iris_u)
            barrel = 0.24 if t >= t_gl1 else lerp(0.14, 0.22, iris_u)

            map_alpha = clamp01(remap(t, t_iris0, t_iris0 + 0.02))
            self.gl.draw_map_lens(
                self.tex_map,
                zoom=map_zoom,
                barrel=barrel,
                iris_radius_px=iris_r,
                iris_ring_w_px=ring_w,
                ring_rgb=self.s2_ring_rgb,
                scanline_amt=scan_amt,
                vignette=vig_amt,
                glitch_mode=glitch_mode,
                alpha=map_alpha,
            )

            # Persistent center radar pin behind "w" in "Everywhere"
            if gl_phase != 2:
                pin_pulse = 1.0 + 0.045 * math.sin((t - t_iris0) * 6.5)
                if t <= t_hold_end:
                    pin_zoom = lerp(0.84, 1.12, clamp01((t - t_iris0) / max(t_hold_end - t_iris0, 0.1)))
                else:
                    cz_u = ease_in_cubic(remap(t, t_hold_end, t_exit))
                    pin_zoom = lerp(1.12, 3.05, cz_u)
                pin_sz = self._s(164.0 * pin_zoom * pin_pulse)
                pin_a = clamp01(remap(t, t_iris0 + 0.04, t_iris0 + 0.12))
                if t > t_hold_end:
                    pin_a *= 1.0 - ease_in_cubic(remap(t, t_hold_end + 0.08, t_exit))
                self.gl.draw_sprite(self.tex_map_pin, self.cx, self.cy + self._s(6.0), pin_sz, pin_sz, alpha=pin_a)

            # Glitch preview smear of giant "Everywhere" on f039-f040 (matches Ref Strip A!)
            if gl_phase == 2:
                self.gl.draw_sprite(
                    self.tex_s2_headline,
                    cx=self.cx,
                    cy=self.cy,
                    w=self._s(self.s2_headline_sp.width_px * 1.95),
                    h=self._s(self.s2_headline_sp.height_px * 2.15),
                    alpha=0.82,
                    h_blur_px=18.0,
                    tint_rgb=(0.95, 0.97, 1.0),
                )
            elif gl_phase == 3:
                self.gl.draw_sprite(
                    self.tex_s2_headline,
                    cx=self.cx,
                    cy=self.cy,
                    w=self._s(self.s2_headline_sp.width_px * 1.52),
                    h=self._s(self.s2_headline_sp.height_px * 1.52),
                    alpha=0.90,
                    blur_px=7.0,
                    tint_rgb=(0.95, 0.90, 0.92),
                )

            # Giant bold "Everywhere" settles smoothly from 1.38x -> 1.00x -> subtle creep -> crash-zoom
            if t >= t_gl1 - 0.005:
                h_in = ease_settle(remap(t, t_gl1 - 0.005, t_gl1 + 0.16))
                if t <= t_hold_end:
                    hold_u = clamp01((t - t_gl1) / max(t_hold_end - t_gl1, 0.01))
                    h_sc = lerp(1.36, 0.96, h_in) * lerp(1.00, 1.12, hold_u)
                    h_alpha = clamp01(0.55 + 0.45 * h_in)
                    h_blur = 8.5 * (1.0 - h_in)
                else:
                    cz_u = ease_in_cubic(remap(t, t_hold_end, t_exit))
                    h_sc = 0.96 * 1.12 * lerp(1.0, 2.95, cz_u)
                    h_alpha = 1.0 - ease_in_cubic(remap(t, t_hold_end + 0.06, t_exit))
                    h_blur = 11.0 * cz_u

                self.gl.draw_sprite(
                    self.tex_s2_headline,
                    cx=self.cx,
                    cy=self.cy,
                    w=self._s(self.s2_headline_sp.width_px * h_sc),
                    h=self._s(self.s2_headline_sp.height_px * h_sc),
                    alpha=h_alpha,
                    blur_px=h_blur,
                )

    def _render_scene3(self, t: float) -> None:
        s3 = self.manifest["scene3_trail"]
        ic0, ic1, ic2 = s3["icons"][0], s3["icons"][1], s3["icons"][2]

        t0_arr = float(ic0["arrive_t"])
        t0_lv = float(ic0["leave_t"])
        t1_arr = float(ic1["arrive_t"])
        t1_lv = float(ic1["leave_t"])
        t2_arr = float(ic2["arrive_t"])
        t2_sh0 = float(ic2["shrink_start"])
        t2_sh1 = float(ic2["shrink_end"])

        # [Modified by Gemini - 2026-12-05] Fixed Scene 3 vertical icon centering (zero-mean drift) + continuous Bezier glide
        # True Persistent 2D World Coordinates (px, Y-down):
        p0 = (0.0, 0.0)
        p1 = (1640.0, -960.0)
        p2 = (20.0, -1920.0)

        # Continuous overlapping studio camera glide with long silky ease-out tails across holds
        u01_raw = remap(t, t0_lv - 0.08, t1_lv - 0.06)
        u01 = 0.72 * ease_whip(remap(t, t0_lv - 0.08, t1_arr + 0.24)) + 0.28 * ease_settle(u01_raw)
        u12_raw = remap(t, t1_lv - 0.08, t2_sh0 - 0.04)
        u12 = 0.72 * ease_whip(remap(t, t1_lv - 0.08, t2_arr + 0.24)) + 0.28 * ease_settle(u12_raw)

        # Zero-mean graceful horizontal & gentle vertical glide so each icon stays centered in frame!
        t0_u = clamp01((t - t0_arr) / max(t0_lv - t0_arr, 0.1))
        h1_u = clamp01((t - t1_arr) / max(t1_lv - t1_arr, 0.1))
        h2_u = clamp01((t - t2_arr) / max(t2_sh0 - t2_arr, 0.1))
        w0 = 1.0 - ease_whip(remap(t, t0_lv - 0.04, t1_arr))
        w1 = ease_whip(remap(t, t0_lv, t1_arr)) * (1.0 - ease_whip(remap(t, t1_lv - 0.04, t2_arr)))
        w2 = ease_whip(remap(t, t1_lv, t2_arr))
        drift_x = w0 * lerp(-95.0, 115.0, t0_u) + w1 * lerp(110.0, -110.0, h1_u) + w2 * lerp(55.0, -35.0, h2_u)
        drift_y = w0 * lerp(36.0, -36.0, t0_u) + w1 * lerp(32.0, -32.0, h1_u) + w2 * lerp(22.0, -14.0, h2_u)

        cam_x = p0[0] + (p1[0] - p0[0]) * u01 + (p2[0] - p1[0]) * u12 + drift_x
        cam_y = p0[1] + (p1[1] - p0[1]) * u01 + (p2[1] - p1[1]) * u12 + drift_y

        # Gentle pull-out arc during diagonal pans + continuous optical breathe
        pan_dip = 0.095 * math.sin(math.pi * clamp01(u01)) + 0.095 * math.sin(math.pi * clamp01(u12))
        hold_zoom = lerp(0.90, 1.09, t0_u) if t < t0_lv else (
            lerp(0.92, 1.08, h1_u) if t < t1_lv else lerp(0.96, 1.05, h2_u)
        )
        cam_zoom = hold_zoom - pan_dip

        def world_to_screen(wx: float, wy: float) -> tuple[float, float]:
            sx = self.cx + self._s((wx - cam_x) * cam_zoom)
            sy = self.cy + self._s((wy - cam_y) * cam_zoom)
            return sx, sy

        # ---- Sleek 20px S-Curve Bezier Ribbon 1 (P0 -> P1, graceful loop curving below P1 matching Ref f108-f126!) ----
        r1_head = ease_whip(remap(t, t0_lv - 0.14, t1_arr - 0.04))
        r1_tail = ease_whip(remap(t, t0_lv + 0.32, t1_lv + 0.05))
        if r1_head > r1_tail + 0.004:
            # S-curve arch rising from top of Notes, dipping smoothly beneath Reminders, tucking behind Reminders!
            c0 = (p0[0] + 20.0, p0[1] - 205.0)
            c1 = (p0[0] + 180.0, p0[1] - 1020.0)
            c2 = (p1[0] - 420.0, p1[1] + 560.0)
            c3 = (p1[0] + 10.0, p1[1] + 40.0)
            pts_s = []
            steps = 72
            for k in range(steps + 1):
                u = lerp(r1_tail, r1_head, k / float(steps))
                wx, wy = eval_cubic_bezier_2d(c0, c1, c2, c3, u)
                pts_s.append(world_to_screen(wx, wy))
            self.gl.draw_bezier_ribbon(pts_s, width_px=self._s(20.0 * cam_zoom), rgb=self.ribbon_rgb, alpha=0.98)

        # ---- Sleek 20px S-Curve Bezier Ribbon 2 (P1 -> P2, curving up-left out of P1 into bottom-right of P2!) ----
        r2_head = ease_whip(remap(t, t1_lv - 0.16, t2_arr - 0.03))
        r2_tail = ease_whip(remap(t, t1_lv + 0.30, t2_sh0 + 0.02))
        if r2_head > r2_tail + 0.004:
            c0 = (p1[0] - 20.0, p1[1] - 180.0)
            c1 = (p1[0] - 540.0, p1[1] - 960.0)
            c2 = (p2[0] + 540.0, p2[1] + 540.0)
            c3 = (p2[0] + 20.0, p2[1] + 40.0)
            pts_s = []
            steps = 72
            for k in range(steps + 1):
                u = lerp(r2_tail, r2_head, k / float(steps))
                wx, wy = eval_cubic_bezier_2d(c0, c1, c2, c3, u)
                pts_s.append(world_to_screen(wx, wy))
            self.gl.draw_bezier_ribbon(pts_s, width_px=self._s(20.0 * cam_zoom), rgb=self.ribbon_rgb, alpha=0.98)

        # ---- Draw Persistent Squircle Icons ----
        ic0_in = remap(t, t0_arr, t0_arr + 0.17)
        ic0_sc = ease_pop_micro(ic0_in, overshoot=0.026)
        ic0_blur = 7.0 * (1.0 - ease_settle(ic0_in))
        sx0, sy0 = world_to_screen(*p0)
        sz0 = self._s(668.0 * ic0_sc * cam_zoom)
        if -sz0 < sx0 < self.w + sz0 and -sz0 < sy0 < self.h + sz0:
            self.gl.draw_sprite(
                self.s3_icon_texs[0],
                sx0,
                sy0,
                sz0,
                sz0,
                alpha=ease_out_cubic(remap(t, t0_arr, t0_arr + 0.08)),
                blur_px=ic0_blur,
            )

        if t >= t0_lv - 0.05:
            sx1, sy1 = world_to_screen(*p1)
            arr1 = ease_settle(remap(t, t1_arr - 0.16, t1_arr + 0.12))
            sz1 = self._s(560.0 * lerp(0.92, 1.0, arr1) * cam_zoom)
            if -sz1 < sx1 < self.w + sz1 and -sz1 < sy1 < self.h + sz1:
                self.gl.draw_sprite(self.s3_icon_texs[1], sx1, sy1, sz1, sz1, alpha=1.0)

        if t >= t1_lv - 0.05:
            sx2, sy2 = world_to_screen(*p2)
            sh_u = ease_whip(remap(t, t2_sh0, t2_sh1))
            ic2_scale = lerp(1.0, 0.235, sh_u)
            sz2 = self._s(656.0 * ic2_scale * cam_zoom)
            if -sz2 < sx2 < self.w + sz2 and -sz2 < sy2 < self.h + sz2:
                self.gl.draw_sprite(self.s3_icon_texs[2], sx2, sy2, sz2, sz2, alpha=1.0)

    def _render_scene4(self, t: float) -> None:
        s3 = self.manifest["scene3_trail"]
        s4 = self.manifest["scene4_tabs"]
        ic2 = s3["icons"][2]

        t_ent0 = float(s4["enter_start"])
        t_ent1 = float(s4["enter_end"])
        t_wh0 = float(s4["whip_start"])
        t_wh1 = float(s4["whip_end"])

        wh_u = ease_whip(remap(t, t_wh0, t_wh1))
        whip_dx = -self._s(2950.0) * wh_u
        whip_blur = 14.0 * math.sin(math.pi * wh_u) if 0.01 < wh_u < 0.99 else 0.0

        # [Modified by Gemini - 2026-12-05] Calibrated continuous Scene 4 horizontal parallax drift (flow_p50 ~6.9)
        drift_u = clamp01((t - t_ent0) / max(t_wh0 - t_ent0, 0.1))
        const_scale = lerp(1.16, 0.87, drift_u)

        sh_u = ease_whip(remap(t, float(ic2["shrink_start"]), float(ic2["shrink_end"])))
        ic2_sz = self._s(656.0 * lerp(1.0, 0.235, sh_u) * const_scale)
        ic2_x = self.cx + self._s(-155.0 * drift_u) + whip_dx * 0.96
        if ic2_x > -ic2_sz:
            self.gl.draw_sprite(
                self.s3_icon_texs[2],
                ic2_x,
                self.cy,
                ic2_sz,
                ic2_sz,
                alpha=1.0,
                h_blur_px=whip_blur * 0.7,
            )

        # Refined balanced constellation framing with continuous silky parallax drift feeding straight into whip-pan left
        slot_layout: dict[str, tuple[float, float, float, float, float, float, float, float]] = {
            "top_left":   (505.0,  228.0, -560.0, -240.0, 648.0, -1.2, -430.0, 1.02),
            "top_center": (1145.0, 188.0,  965.0, -490.0, 628.0,  0.5, -370.0, 0.94),
            "top_right":  (1835.0, 222.0, 2540.0, -220.0, 668.0,  1.4, -490.0, 1.08),
            "bot_left":   (495.0,  865.0, -560.0, 1420.0, 650.0,  1.0, -410.0, 1.00),
            "bot_center": (1135.0, 912.0,  955.0, 1560.0, 636.0, -0.6, -385.0, 0.95),
            "bot_right":  (1825.0, 860.0, 2540.0, 1390.0, 656.0, -1.2, -475.0, 1.05),
        }

        for idx, card in enumerate(self.s4_cards):
            slot = card["slot"]
            rx, ry, sx, sy, cw, rot_deg, ddx, pdepth = slot_layout.get(
                slot, (960.0, 540.0, 960.0, -400.0, 640.0, 0.0, -32.0, 1.0)
            )
            stagger = idx * 0.016
            ent_u = ease_settle(remap(t, t_ent0 + stagger, t_ent1 + stagger))
            cx_local = lerp(sx, rx, ent_u) + ddx * drift_u
            cy_local = lerp(sy, ry, ent_u) + (10.0 if idx % 2 == 0 else -10.0) * drift_u
            # Gentle constellation zoom around screen center
            cx = self.cx + self._s((cx_local - 960.0) * const_scale) + whip_dx * pdepth
            cy = self.cy + self._s((cy_local - 540.0) * const_scale)
            w_draw = self._s(cw * const_scale)
            h_draw = w_draw / card["aspect"]

            if cx < -w_draw * 0.8 or cx > self.w + w_draw * 0.8:
                continue
            self.gl.draw_sprite(
                card["tex"],
                cx=cx,
                cy=cy,
                w=w_draw,
                h=h_draw,
                rot_deg=rot_deg * ent_u,
                alpha=clamp01(ent_u * 1.4),
                blur_px=card["dof_blur"] if whip_blur < 0.5 else 0.0,
                h_blur_px=whip_blur * pdepth,
            )

    def _render_scene5(self, t: float) -> None:
        s5 = self.manifest["scene5_slows"]
        t_w0 = float(s5["words"][0]["start"])
        t_z0 = float(s5["zoom_start"])
        t_zp = float(s5["zoom_peak"])
        t_ce = float(s5["creep_end"])
        t_pb = float(s5["pullback_end"])

        # [Modified by Gemini - 2026-12-05] Calibrated Scene 5 slow-creep zoom & Scene 6 optical halation drift
        if t < t_z0:
            # Gentle continuous zoom-in breath across word reveal & read hold (eliminates static plateau!)
            hu = clamp01((t - t_w0) / max(t_z0 - t_w0, 0.1))
            cam_scale = lerp(0.94, 1.06, hu)
            pivot_blend = 0.0
            extra_blur = 0.0
            fade_out = 1.0
        elif t < t_zp:
            u = ease_settle(remap(t, t_z0, t_zp))
            cam_scale = lerp(1.06, 2.52, u)
            pivot_blend = u
            extra_blur = 4.5 * math.sin(math.pi * u)
            fade_out = 1.0
        elif t < t_ce:
            # Sticky viscous slow-creep zoom
            u = ease_out_cubic(remap(t, t_zp, t_ce))
            cam_scale = lerp(2.52, 3.06, u)
            pivot_blend = 1.0
            extra_blur = 0.0
            fade_out = 1.0
        else:
            u = ease_whip(remap(t, t_ce, t_pb))
            cam_scale = lerp(3.06, 0.85, u)
            pivot_blend = 1.0 - u
            extra_blur = 8.0 * u
            fade_out = 1.0 - ease_in_cubic(remap(t, t_pb - 0.09, t_pb + 0.02))

        if fade_out <= 0.002:
            return

        shift_x = -self.s5_zoom_pivot_x * 0.72 * pivot_blend

        for uw in self.s5_words:
            if t < uw.start - 0.005:
                continue
            in_u = ease_settle(remap(t, uw.start, uw.end))
            alpha = in_u * fade_out
            blur = 14.0 * (1.0 - in_u) + extra_blur
            w_sc = lerp(0.955, 1.0, in_u) * cam_scale
            dy = self._s(10.0 * (1.0 - in_u))
            wx = self.cx + self._s((uw.sprite.cx_offset + shift_x) * cam_scale)
            wy = self.cy + dy
            self.gl.draw_sprite(
                uw.tex,
                cx=wx,
                cy=wy,
                w=self._s(uw.sprite.width_px * w_sc),
                h=self._s(uw.sprite.height_px * w_sc),
                alpha=alpha,
                blur_px=blur,
            )

    def _render_scene6(self, t: float) -> None:
        s6 = self.manifest["scene6_dark"]
        t_sm = float(s6["smash_start"])
        t_land = float(s6["land_t"])
        t_ex0 = float(s6["exit_start"])
        t_ex1 = float(s6["exit_end"])
        scan_p = float(s6.get("scanline_period_px", 10.0))
        base_glow = float(s6.get("glow_strength", 1.0))

        bg_alpha = clamp01(remap(t, t_sm, t_sm + 0.055))
        glow_rx = 0.42
        if t < t_land:
            sm_u = remap(t, t_sm, t_land)
            flash = math.exp(-((sm_u - 0.72) ** 2) / 0.035) * 0.65
            glow = base_glow * (0.45 + 0.55 * sm_u + flash)
            glow_cy = lerp(0.56, 0.52, sm_u)
            glow_rx = lerp(0.32, 0.40, sm_u)
        elif t <= t_ex0:
            hu = clamp01((t - t_land) / max(t_ex0 - t_land, 0.01))
            glow = base_glow * lerp(1.18, 0.88, hu)
            glow_cy = lerp(0.52, 0.42, hu)
            glow_rx = lerp(0.40, 0.52, hu)
        else:
            ex_u = ease_in_cubic(remap(t, t_ex0, t_ex1))
            glow = base_glow * lerp(0.88, 0.06, ex_u)
            glow_cy = lerp(0.42, 0.18, ex_u)
            glow_rx = lerp(0.52, 0.34, ex_u)

        self.gl.draw_dark_crt_bg(
            dark_rgb=self.dark_bg,
            glow_cx_norm=0.50,
            glow_cy_norm=glow_cy,
            glow_rx=glow_rx,
            glow_ry=0.17,
            glow_strength=glow,
            scan_period_px=scan_p,
            t=t,
            alpha=bg_alpha,
        )

        if t < t_land:
            sm_u = remap(t, t_sm, t_land)
            if sm_u < 0.55:
                st_a = 0.42 * (sm_u / 0.55)
                self.gl.draw_sprite(
                    self.tex_s6_text,
                    cx=self.cx,
                    cy=self.cy,
                    w=self._s(self.s6_text_sp.width_px * 0.96),
                    h=self._s(self.s6_text_sp.height_px * lerp(1.65, 1.18, sm_u / 0.55)),
                    alpha=st_a,
                    blur_px=10.0,
                )
            else:
                lu = ease_settle(remap(sm_u, 0.55, 1.0))
                sc = lerp(1.12, 1.00, lu)
                self.gl.draw_sprite(
                    self.tex_s6_text,
                    cx=self.cx,
                    cy=self.cy,
                    w=self._s(self.s6_text_sp.width_px * sc),
                    h=self._s(self.s6_text_sp.height_px * sc),
                    alpha=clamp01(0.45 + 0.55 * lu),
                    blur_px=9.0 * (1.0 - lu),
                )
        elif t <= t_ex0:
            hu = clamp01((t - t_land) / max(t_ex0 - t_land, 0.01))
            sc = lerp(0.96, 1.12, hu)
            cy = self.cy + self._s(lerp(12.0, -34.0, hu))
            self.gl.draw_sprite(
                self.tex_s6_text,
                cx=self.cx,
                cy=cy,
                w=self._s(self.s6_text_sp.width_px * sc),
                h=self._s(self.s6_text_sp.height_px * sc),
                alpha=0.40 * base_glow,
                blur_px=12.5,
            )
            self.gl.draw_sprite(
                self.tex_s6_text,
                cx=self.cx,
                cy=cy,
                w=self._s(self.s6_text_sp.width_px * sc),
                h=self._s(self.s6_text_sp.height_px * sc),
                alpha=1.0,
                blur_px=0.0,
            )
        else:
            ex_u = ease_in_cubic(remap(t, t_ex0, t_ex1))
            cy = self.cy - self._s(34.0 + 275.0 * ex_u)
            sc = lerp(1.12, 0.94, ex_u)
            alpha = 1.0 - ex_u
            if alpha > 0.004:
                ghost_cy = cy + self._s(34.0 * (0.4 + 0.6 * ex_u))
                self.gl.draw_sprite(
                    self.tex_s6_text,
                    cx=self.cx,
                    cy=ghost_cy,
                    w=self._s(self.s6_text_sp.width_px * sc),
                    h=self._s(self.s6_text_sp.height_px * sc),
                    alpha=alpha * 0.52,
                    blur_px=4.5 + 8.0 * ex_u,
                    tint_rgb=self.dark_ghost_rgb,
                )
                self.gl.draw_sprite(
                    self.tex_s6_text,
                    cx=self.cx,
                    cy=cy,
                    w=self._s(self.s6_text_sp.width_px * sc),
                    h=self._s(self.s6_text_sp.height_px * sc),
                    alpha=alpha,
                    blur_px=2.0 + 11.0 * ex_u,
                )

    def _render_scene7(self, t: float) -> None:
        s7 = self.manifest["scene7_phone"]
        t_ent = float(s7["enter_start"])
        t_b0 = float(s7["orbit_burst_start"])
        t_b1 = float(s7["orbit_burst_end"])
        t_v0 = float(s7["vacuum_start"])
        t_v1 = float(s7["vacuum_end"])
        t_wh0 = float(s7["whip_start"])
        t_wh1 = float(s7["whip_end"])

        # [Modified by Gemini - 2026-12-05] Calibrated 3D phone silhouette & smooth orbit (Scene 7), camera tracking (Scene 8) & lockup proportion (Scene 9)
        # ---- 1. Continuous Smooth 3D Smartphone Pose (zero freeze!) ----
        rise_u = ease_settle(remap(t, t_ent, t_ent + 0.92))
        orbit_u = clamp01((t - t_b0) / max(t_v0 - t_b0, 0.1))
        vac_lock_u = ease_settle(remap(t, t_v0, t_v1 + 0.12))
        hold_u = clamp01((t - t_v1) / max(t_wh0 - t_v1, 0.1))
        wh_u = ease_whip(remap(t, t_wh0 - 0.06, t_wh1))

        tx = lerp(0.0, 5.8, wh_u) + 0.22 * math.sin((t - t_ent) * 1.45) * rise_u * (1.0 - wh_u)
        hover_y = 0.13 * math.sin((t - t_ent) * 2.1) * rise_u * (1.0 - wh_u)
        ty = lerp(-2.45, 0.02, rise_u) + hover_y
        tz = -3.95

        yaw_enter = lerp(-48.0, -16.0, rise_u) + 15.0 * orbit_u
        yaw_mid = lerp(yaw_enter, 2.0, vac_lock_u) + 20.0 * hold_u
        yaw_deg = lerp(yaw_mid, 44.0, wh_u)

        pitch_deg = lerp(15.0, 3.0, rise_u) * (1.0 - vac_lock_u) + lerp(0.0, -5.5, hold_u) + lerp(0.0, -7.0, wh_u)
        roll_deg = lerp(-7.5, -2.0, rise_u) * (1.0 - vac_lock_u) + lerp(0.0, 6.0, hold_u) + lerp(0.0, 16.0, wh_u)

        absorb_pulse = 0.0
        if t_v1 - 0.08 <= t <= t_v1 + 0.24:
            au = clamp01((t - (t_v1 - 0.08)) / 0.32)
            absorb_pulse = 0.048 * math.sin(math.pi * au)

        phone_scale = lerp(0.76, 0.88, rise_u) * lerp(1.0, 1.12, hold_u) * (1.0 + absorb_pulse)
        phone_alpha = clamp01(remap(t, t_ent, t_ent + 0.10))

        # ---- 2. Soft Studio Ground Shadow beneath Smartphone ----
        sh_x = self.cx + self._s(tx * 420.0)
        sh_y = self.cy + self._s(398.0 - ty * 165.0)
        sh_alpha = phone_alpha * rise_u * (1.0 - wh_u)
        if sh_alpha > 0.01:
            self.gl.draw_sprite(
                self.tex_soft_shadow,
                cx=sh_x,
                cy=sh_y,
                w=self._s(470.0),
                h=self._s(96.0),
                alpha=sh_alpha * 0.68,
            )

        # ---- 3. Draw 5 Orbiting Vector Icons BEHIND 3D Phone (emerges radially -> orbits gently -> vacuumed back in!) ----
        if t_b0 - 0.01 <= t <= t_v1 + 0.03:
            drift_t = clamp01((t - t_b1) / max(t_v0 - t_b1, 0.1))
            for idx, ic in enumerate(self.s7_orbit_icons):
                stagger = idx * 0.020
                b_u = ease_settle(remap(t, t_b0 + stagger, t_b1 + stagger))
                v_u = ease_in_cubic(remap(t, t_v0 + stagger * 0.60, t_v1 + stagger * 0.40))

                radial = b_u * (1.0 - v_u)
                if radial <= 0.005:
                    continue

                # Gentle orbital arc around phone with clean bezel clearance (matching Ref Strip C f341-f365!)
                ang_arc = 0.42 * drift_t * (1.0 - v_u)
                ca, sa = math.cos(ang_arc), math.sin(ang_arc)
                rx_n = ic["nx"] * ca - ic["ny"] * sa * 0.55
                ry_n = ic["nx"] * sa * 0.55 + ic["ny"] * ca
                # Ensure inner top-right icon clears the 3D titanium bezel cleanly
                if abs(rx_n) < 0.44:
                    rx_n = math.copysign(0.48, rx_n if rx_n != 0 else 1.0)

                target_x = self.cx + self._s(rx_n * 775.0)
                target_y = self.cy + self._s(ry_n * 510.0)
                float_y = self._s(34.0 * math.sin(drift_t * math.pi + idx * 1.2) * (1.0 - v_u))

                ox = lerp(self.cx, target_x, radial)
                oy = lerp(self.cy, target_y + float_y, radial)
                sz = self._s(lerp(48.0, 186.0, radial))
                rot = ic["rot_deg"] * radial + (14.0 if idx % 2 == 0 else -14.0) * v_u
                ia = clamp01(b_u * 2.2) * (1.0 - ease_in_cubic(remap(v_u, 0.78, 1.0)))

                self.gl.draw_sprite(
                    ic["tex"],
                    cx=ox,
                    cy=oy,
                    w=sz,
                    h=sz,
                    rot_deg=rot,
                    alpha=ia,
                )

        # ---- 4. Render True 3D Perspective Titanium Smartphone Mesh (without clearing backdrop!) ----
        if tx < 5.6:
            self.gl.draw_phone_3d(
                self.tex_phone_screen,
                tx=tx,
                ty=ty,
                tz=tz,
                yaw_deg=yaw_deg,
                pitch_deg=pitch_deg,
                roll_deg=roll_deg,
                scale=phone_scale,
                alpha=phone_alpha,
            )

    def _render_scene8(self, t: float) -> None:
        s8 = self.manifest["scene8_cards"]
        t_pb0 = float(s8["pullback_start"])
        t_pb1 = float(s8["pullback_end"])
        t_bu0 = float(s8["burst_start"])
        t_bu1 = float(s8["burst_end"])

        cards = self.s8_cards
        t_c0 = cards[0]["enter_t"]
        t_c1 = cards[1]["enter_t"]
        t_c2 = cards[2]["enter_t"]

        y_locals = [-210.0, 0.0, 210.0]
        headline_y_local = -382.0

        u_c1 = ease_settle(remap(t, t_c1, t_c1 + 0.46))
        u_c2 = ease_settle(remap(t, t_c2, t_c2 + 0.56))
        u_pb = ease_settle(remap(t, t_pb0, t_pb1 + 0.10))
        u_bu = ease_in_cubic(remap(t, t_bu0, t_bu1))

        # Continuous smooth vertical framing + pull-back + living zoom creep
        cam_y = lerp(-210.0, -45.0, u_c1)
        cam_y = lerp(cam_y, 168.0, u_c2)
        cam_y = lerp(cam_y, -60.0, u_pb) - 24.0 * clamp01((t - t_pb1) / max(t_bu0 - t_pb1, 0.1))

        cam_zoom = lerp(1.44, 1.34, u_c1)
        cam_zoom = lerp(cam_zoom, 1.28, u_c2)
        cam_zoom = lerp(cam_zoom, 0.85, u_pb)
        if t > t_pb1 and t < t_bu0:
            hu = clamp01((t - t_pb1) / max(t_bu0 - t_pb1, 0.1))
            cam_zoom = lerp(0.85, 1.12, hu)
        cam_zoom = lerp(cam_zoom, 3.15, u_bu)

        global_alpha = 1.0 - ease_in_cubic(remap(u_bu, 0.48, 1.0))
        if global_alpha <= 0.002:
            return

        # ---- 1. Pull-Back Headline ----
        if t >= t_pb0 + 0.05:
            h_u = ease_settle(remap(t, t_pb0 + 0.05, t_pb1 + 0.02))
            hy = self.cy + self._s((headline_y_local - cam_y + 20.0 * (1.0 - h_u)) * cam_zoom)
            h_sc = lerp(0.95, 1.0, h_u) * cam_zoom
            self.gl.draw_sprite(
                self.tex_s8_headline,
                cx=self.cx,
                cy=hy,
                w=self._s(self.s8_headline_sp.width_px * h_sc),
                h=self._s(self.s8_headline_sp.height_px * h_sc),
                alpha=h_u * global_alpha,
                blur_px=14.0 * (1.0 - h_u),
            )

        # ---- 2. Three Stacked Pastel Cards with GPU SDF overflow:hidden Bottom-Right Icons ----
        base_w = 640.0
        base_h = 172.0
        base_r = 56.0

        for idx, card in enumerate(cards):
            t_in = card["enter_t"]
            if t < t_in - 0.01:
                continue

            if idx == 0:
                slide_u = ease_settle(remap(t, t_in, t_in + 0.27))
                dx_local = lerp(-1520.0, 0.0, slide_u)
                dy_local = 0.0
                card_alpha = clamp01(slide_u * 2.0) * global_alpha
                content_u = ease_settle(remap(t, t_in + 0.14, t_in + 0.40))
            else:
                rise_u = ease_settle(remap(t, t_in, t_in + 0.40))
                dx_local = 0.0
                dy_local = lerp(520.0, 0.0, rise_u)
                card_alpha = clamp01(rise_u * 2.2) * global_alpha
                content_u = ease_settle(remap(t, t_in + 0.08, t_in + 0.36))

            scx = self.cx + self._s(dx_local * cam_zoom)
            scy = self.cy + self._s((y_locals[idx] + dy_local - cam_y) * cam_zoom)
            sw = self._s(base_w * cam_zoom)
            sh = self._s(base_h * cam_zoom)
            sr = self._s(base_r * cam_zoom)

            if scy - sh > self.h + 40 or scy + sh < -40:
                continue

            self.gl.draw_pill_card(
                cx=scx,
                cy=scy,
                w=sw,
                h=sh,
                radius=sr,
                rgb=card["bg_rgb"],
                alpha=card_alpha,
                shadow_alpha=0.11,
            )

            clip_rect = (scx, scy, sw * 0.5, sh * 0.5, sr)
            c_blur = 8.0 * (1.0 - content_u)
            c_alpha = content_u * card_alpha

            ic_sz = sh * 1.24 * lerp(0.88, 1.0, content_u)
            self.gl.draw_sprite(
                card["icon_tex"],
                cx=scx + sw * 0.365,
                cy=scy + sh * 0.19,
                w=ic_sz,
                h=ic_sz,
                alpha=c_alpha * 0.94,
                blur_px=c_blur * 0.6,
                clip_rect=clip_rect,
            )

            left_x = scx - sw * 0.415
            t_sp: WordSprite = card["title_sp"]
            sub_sp: WordSprite = card["sub_sp"]

            self.gl.draw_sprite(
                card["title_tex"],
                cx=left_x + self._s(t_sp.raw_width_px * 0.5 * cam_zoom),
                cy=scy - sh * 0.135 + self._s(8.0 * (1.0 - content_u) * cam_zoom),
                w=self._s(t_sp.width_px * cam_zoom),
                h=self._s(t_sp.height_px * cam_zoom),
                alpha=c_alpha,
                blur_px=c_blur,
                clip_rect=clip_rect,
            )
            self.gl.draw_sprite(
                card["sub_tex"],
                cx=left_x + self._s(sub_sp.raw_width_px * 0.5 * cam_zoom),
                cy=scy + sh * 0.215 + self._s(10.0 * (1.0 - content_u) * cam_zoom),
                w=self._s(sub_sp.width_px * cam_zoom),
                h=self._s(sub_sp.height_px * cam_zoom),
                alpha=c_alpha * 0.94,
                blur_px=c_blur,
                clip_rect=clip_rect,
            )

    def _render_scene9(self, t: float) -> None:
        s9 = self.manifest["scene9_lockup"]
        t_ent = float(s9["enter_start"])
        # Begin logo slide-left 60ms earlier so tile is cleanly clear before "Work." reveals (zero overlap at f517!)
        t_sl0 = float(s9["slide_start"]) - 0.06
        t_sl1 = float(s9["slide_end"]) - 0.03
        t_end = float(s9["end_t"])

        in_u = remap(t, t_ent, t_ent + 0.23)
        pop_sc = ease_pop_micro(in_u, overshoot=0.026)
        in_alpha = ease_out_cubic(remap(t, t_ent, t_ent + 0.14))
        in_blur = 10.0 * (1.0 - ease_settle(in_u))

        slide_u = ease_settle(remap(t, t_sl0, t_sl1))
        # Subtle living studio push during final hero hold + graceful settle right at end
        hold_breathe = lerp(0.975, 1.03, clamp01((t - t_ent) / max(t_end - t_ent, 0.1)))
        end_settle_u = ease_out_cubic(remap(t, t_end - 0.12, t_end))
        end_scale = hold_breathe * lerp(1.0, 0.96, end_settle_u)
        end_alpha = lerp(1.0, 0.94, end_settle_u)

        tile_outer_locked = 198.0
        tile_inner_locked = tile_outer_locked * (396.0 / 512.0)
        gap_px = 34.0
        total_lockup_w = tile_inner_locked + gap_px + self.s9_tagline_w
        lockup_left_x = -0.5 * total_lockup_w
        logo_target_dx = lockup_left_x + 0.5 * tile_inner_locked
        phrase_center_dx = lockup_left_x + tile_inner_locked + gap_px + 0.5 * self.s9_tagline_w

        logo_dx = lerp(0.0, logo_target_dx, slide_u) * end_scale
        logo_sz = self._s(lerp(236.0, tile_outer_locked, slide_u) * pop_sc * end_scale)

        self.gl.draw_sprite(
            self.tex_s9_logo,
            cx=self.cx + self._s(logo_dx),
            cy=self.cy,
            w=logo_sz,
            h=logo_sz,
            alpha=in_alpha * end_alpha,
            blur_px=in_blur,
        )

        for uw in self.s9_words:
            if t < uw.start - 0.005:
                continue
            wu = ease_settle(remap(t, uw.start, uw.end))
            wx_local = (phrase_center_dx + uw.sprite.cx_offset + 18.0 * (1.0 - wu)) * end_scale
            sc = lerp(0.96, 1.0, wu) * end_scale
            self.gl.draw_sprite(
                uw.tex,
                cx=self.cx + self._s(wx_local),
                cy=self.cy,
                w=self._s(uw.sprite.width_px * sc),
                h=self._s(uw.sprite.height_px * sc),
                alpha=wu * end_alpha,
                blur_px=14.0 * (1.0 - wu),
            )
