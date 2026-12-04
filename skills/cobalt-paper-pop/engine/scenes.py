# [Modified by Gemini - 2026-12-04] 100% data-driven 5-act GPU scene director for Gainmotion Skill #07 (cobalt-paper-pop)
"""100% data-driven 5-act scene director for Cobalt Paper-Pop / Y2K Kinetic Lyric GPU engine.

Supported act types:
  1. spotify_iris_card
  2. kinetic_ribbon_band
  3. polaroid_3d_gallery
  4. spline_ribbon_glitch_word
  5. giant_dual_pan_invert
"""

from __future__ import annotations

import hashlib
import math
import random
from typing import Any, Dict, List, Optional, Tuple

from gl_core import GLRenderer
from motion import (
    clamp,
    cubic_bezier,
    ease_am_mid,
    ease_am_out,
    ease_am_smooth,
    ease_am_sym,
    ease_roller_close,
    ease_roller_open,
    ease_whip,
    ease_whip_in,
    ease_whip_out,
    eval_pchip_1d,
    eval_waypoints_dict,
    hex_to_rgb01,
    hex_to_rgb255,
    inv_lerp,
    lerp,
    mat4_identity,
    mat4_mul,
    mat4_rot_x,
    mat4_rot_y,
    mat4_rot_z,
    mat4_scale,
    mat4_translate,
    perspective_matrix,
    smootherstep,
    smoothstep,
)
from textures import (
    build_display_word_texture,
    build_polaroid_card_texture,
    build_script_texture,
    build_spotify_card_texture,
    build_word_letter_sprites,
)

# At fov_y = 45 deg, camera distance Z_REF gives visible vertical span = 2.0 world units at z = 0
Z_REF = 1.0 / math.tan(math.radians(22.5))  # 2.414213562373095


def _stable_seed(text: str) -> int:
    h = hashlib.sha256(text.encode("utf-8")).digest()
    return int.from_bytes(h[:4], "little")


def _px_to_world(px: float, frame_h: int) -> float:
    return (px / float(max(frame_h, 1))) * 2.0


def _make_model(
    tx: float = 0.0,
    ty: float = 0.0,
    tz: float = 0.0,
    rx_deg: float = 0.0,
    ry_deg: float = 0.0,
    rz_deg: float = 0.0,
    sx: float = 1.0,
    sy: float = 1.0,
) -> List[float]:
    m = mat4_translate(tx, ty, tz)
    if abs(rz_deg) > 1e-5:
        m = mat4_mul(m, mat4_rot_z(rz_deg))
    if abs(ry_deg) > 1e-5:
        m = mat4_mul(m, mat4_rot_y(ry_deg))
    if abs(rx_deg) > 1e-5:
        m = mat4_mul(m, mat4_rot_x(rx_deg))
    if abs(sx - 1.0) > 1e-5 or abs(sy - 1.0) > 1e-5:
        m = mat4_mul(m, mat4_scale(sx, sy, 1.0))
    return m


def _make_view(
    cam_x: float = 0.0,
    cam_y: float = 0.0,
    cam_z: float = Z_REF,
    roll_deg: float = 0.0,
    pitch_deg: float = 0.0,
) -> List[float]:
    # Camera inverse transform: R_inv * T_inv
    v = mat4_identity()
    if abs(roll_deg) > 1e-5:
        v = mat4_mul(v, mat4_rot_z(-roll_deg))
    if abs(pitch_deg) > 1e-5:
        v = mat4_mul(v, mat4_rot_x(-pitch_deg))
    v = mat4_mul(v, mat4_translate(-cam_x, -cam_y, -cam_z))
    return v


class SceneAssets:
    """Pre-synthesized GPU textures & procedural layouts compiled once from any JSON manifest."""

    def __init__(self, manifest: Dict[str, Any], gl: GLRenderer):
        self.manifest = manifest
        self.gl = gl
        self.width = int(manifest.get("width", gl.width))
        self.height = int(manifest.get("height", gl.height))
        self.aspect = self.width / float(self.height)
        self.proj = perspective_matrix(45.0, self.aspect, 0.05, 50.0)

        pal = manifest.get("palette", {})
        self.palette = pal
        self.col_paper_center = hex_to_rgb01(pal.get("paper_center", "#FFFFFF"))
        self.col_paper_edge = hex_to_rgb01(pal.get("paper_edge", "#F1F1F1"))
        self.col_paper_corner = hex_to_rgb01(pal.get("paper_corner", "#DFDFDF"))
        self.col_cobalt_light = hex_to_rgb01(pal.get("cobalt_light", "#717CE7"))
        self.col_cobalt_primary = hex_to_rgb01(pal.get("cobalt_primary", "#4956E2"))
        self.col_cobalt_deep = hex_to_rgb01(pal.get("cobalt_deep", "#3240D7"))
        self.col_charcoal = hex_to_rgb01(pal.get("charcoal", "#353639"))
        self.col_white = hex_to_rgb01(pal.get("white", "#FFFFFF"))

        self.rgb255_charcoal = hex_to_rgb255(pal.get("charcoal", "#353639"))
        self.rgb255_charcoal_dark = hex_to_rgb255(pal.get("charcoal_dark", "#262729"))
        self.rgb255_cobalt = hex_to_rgb255(pal.get("cobalt_primary", "#4956E2"))
        self.rgb255_white = hex_to_rgb255(pal.get("white", "#FFFFFF"))

        self.act_data: Dict[str, Dict[str, Any]] = {}
        for idx, act in enumerate(manifest.get("acts", [])):
            aid = str(act.get("id", f"act_{idx}"))
            atype = str(act.get("type", ""))
            if atype == "spotify_iris_card":
                self.act_data[aid] = self._compile_act1_spotify(act)
            elif atype == "kinetic_ribbon_band":
                self.act_data[aid] = self._compile_act2_ribbon_band(act)
            elif atype == "polaroid_3d_gallery":
                self.act_data[aid] = self._compile_act3_polaroids(act)
            elif atype == "spline_ribbon_glitch_word":
                self.act_data[aid] = self._compile_act4_spline_glitch(act)
            elif atype == "giant_dual_pan_invert":
                self.act_data[aid] = self._compile_act5_giant_pan(act)

    def _compile_act1_spotify(self, act: Dict[str, Any]) -> Dict[str, Any]:
        asset = build_spotify_card_texture(
            header_title=str(act.get("header_title", self.manifest.get("title", "Track"))),
            header_artist=str(act.get("header_artist", self.manifest.get("artist", "Artist"))),
            lines=[str(x) for x in act.get("lines", ["Lyrics line 1", "Lyrics line 2"])],
            active_line_index=int(act.get("active_line_index", 0)),
            palette=self.palette,
        )
        tex = self.gl.upload_texture(asset, mipmap=True)
        return {
            "tex": tex,
            "aspect": asset.width / float(asset.height),
            "active_y_norm": float(asset.meta.get("active_y_norm", 0.45)),
        }

    def _compile_act2_ribbon_band(self, act: Dict[str, Any]) -> Dict[str, Any]:
        word = str(act.get("word", "WORD")).upper()
        script_txt = str(act.get("script_overlay", ""))

        # Target band height = 437px at 1344p -> cap_h ~ 396px (auto-condensed to fit 96% width)
        band_h_px = int(round(self.height * 0.325))  # 437px
        cap_h = int(round(band_h_px * 0.91))         # ~398px

        sprites, total_w, _ = build_word_letter_sprites(
            word=word,
            cap_h=cap_h,
            fill_rgb=self.rgb255_charcoal_dark,
            outline_rgb=self.rgb255_white,
            outline_px=4.2,
            condense_x=0.78,
            tracking_em=-0.028,
        )

        # Fit entire word comfortably inside 91% of frame width at base zoom 1.0 (zero edge clip on zoom)
        target_max_w = self.width * 0.91
        fit_scale = min(1.0, target_max_w / max(total_w, 1.0))

        gl_letters = []
        rng = random.Random(_stable_seed(word + "_act2"))
        n_let = max(1, len(sprites))
        order = list(range(n_let))
        rng.shuffle(order)
        rank_map = {orig_i: r for r, orig_i in enumerate(order)}

        for i, sp in enumerate(sprites):
            solid_asset = sp["solid"]
            outline_asset = sp["outline"]
            gl_letters.append({
                "cx_px": float(sp["cx"]) * fit_scale,
                "solid_tex": self.gl.upload_texture(solid_asset, mipmap=True),
                "solid_w_px": solid_asset.width * fit_scale,
                "solid_h_px": solid_asset.height * fit_scale,
                "outline_tex": self.gl.upload_texture(outline_asset, mipmap=True) if outline_asset else None,
                "outline_w_px": (outline_asset.width * fit_scale) if outline_asset else 0.0,
                "outline_h_px": (outline_asset.height * fit_scale) if outline_asset else 0.0,
                "rank": rank_map[i] / float(max(n_let - 1, 1)),
                "phase": rng.uniform(0.0, 1.0),
                "index": i,
            })

        script_tex = None
        script_w_px = 0.0
        script_h_px = 0.0
        if script_txt.strip():
            s_asset = build_script_texture(
                text=script_txt,
                height_px=int(round(self.height * 0.125)),
                role="script",
                color_rgb=self.rgb255_white,
                stroke_rgb=(36, 38, 54),
                stroke_px=3.0,
                italic_shear=0.05,
                shadow_alpha=0.26,
            )
            script_tex = self.gl.upload_texture(s_asset, mipmap=True)
            # Fit script prominently inside pill box (matching h05 'ku')
            max_sw = self.width * 0.42
            max_sh = self.height * 0.135
            sc = min(1.0, max_sw / max(s_asset.width, 1.0), max_sh / max(s_asset.height, 1.0))
            script_w_px = s_asset.width * sc
            script_h_px = s_asset.height * sc

        # 36 deterministic 5-point cobalt stars distributed in upper & lower studio paper zones
        rng_s = random.Random(_stable_seed(word + "_stars2"))
        stars_bg = []
        for si in range(38):
            # Place mostly in upper and lower regions above/below the central band, plus a few near corners
            sx = rng_s.uniform(-1.05, 1.05) * self.aspect
            if si % 2 == 0:
                sy = rng_s.uniform(0.28, 1.12)
            else:
                sy = rng_s.uniform(-1.12, -0.28)
            depth = rng_s.uniform(0.0, 1.0)  # 0 = far pale bokeh, 1 = close vivid royal star
            size = lerp(0.032, 0.115, depth ** 1.6)
            if si == 37:
                # Signature larger vibrant foreground star near bottom-right (matches h04/h05!)
                sx = self.aspect * 0.84
                sy = -0.78
                size = 0.175
                depth = 1.0
            stars_bg.append({
                "x": sx,
                "y": sy,
                "z": lerp(-0.55, 0.25, depth),
                "size": size,
                "rot0": rng_s.uniform(0.0, 360.0),
                "rot_v": rng_s.uniform(-24.0, 24.0),
                "alpha": lerp(0.22, 0.96, depth),
                "soft": lerp(0.11, 0.018, depth),
                "depth": depth,
            })

        return {
            "band_h_px": float(band_h_px),
            "letters": gl_letters,
            "script_tex": script_tex,
            "script_w_px": script_w_px,
            "script_h_px": script_h_px,
            "stars_bg": stars_bg,
        }

    def _compile_act3_polaroids(self, act: Dict[str, Any]) -> Dict[str, Any]:
        mode = str(act.get("polaroid_mode", "photo"))
        cards_in = list(act.get("cards", []))
        compiled_cards = []
        rng = random.Random(_stable_seed(str(act.get("id", "act3")) + str(len(cards_in))))

        for idx, c in enumerate(cards_in):
            lbl = str(c.get("label", f"CARD {idx + 1}")).upper()
            p_asset = build_polaroid_card_texture(
                mode=mode,
                media_path=c.get("media_path"),
                label=lbl,
                palette=self.palette,
            )
            p_tex = self.gl.upload_texture(p_asset, mipmap=True)

            # Bold ultra-condensed cobalt label texture overlapping the Polaroid chin
            lbl_asset = build_display_word_texture(
                text=lbl,
                cap_h=240,
                fill_rgb=self.rgb255_cobalt,
                condense_x=0.76,
                tracking_em=-0.025,
                shadow_alpha=0.28,
                shadow_offset=(4, 6),
                shadow_blur=4.5,
            )
            lbl_tex = self.gl.upload_texture(lbl_asset, mipmap=True)

            wp = c.get("world_pos", [idx * 1.25, 0.0, 0.0])
            wx = float(wp[0]) * 1.72
            wy = -float(wp[1]) * 1.52  # manifest +y = down on screen -> OpenGL -y
            wz = float(wp[2]) * 1.15
            tilt_deg = float(c.get("tilt_deg", 0.0))
            scale = float(c.get("scale", 1.0))

            compiled_cards.append({
                "id": str(c.get("id", f"p{idx+1}")),
                "label": lbl,
                "start_s": float(c.get("start_s", act["start_s"])),
                "end_s": float(c.get("end_s", act["end_s"])),
                "zo_start_s": c.get("zoom_out_showcase_start_s"),
                "zo_end_s": c.get("zoom_out_showcase_end_s"),
                "wx": wx,
                "wy": wy,
                "wz": wz,
                "tilt_deg": tilt_deg,
                "scale": scale,
                "echo_pulse": bool(c.get("echo_pulse", True)),
                "card_tex": p_tex,
                "card_aspect": float(p_asset.meta.get("aspect", 1024.0 / 1200.0)),
                "lbl_tex": lbl_tex,
                "lbl_w": lbl_asset.width,
                "lbl_h": lbl_asset.height,
                "star_rot0": rng.uniform(-18.0, 22.0),
                "star_rot_v": rng.choice([-1.0, 1.0]) * rng.uniform(7.0, 13.0),
                "flank_seed": rng.uniform(0.0, 360.0),
            })

        # Ambient 3D floating 4-point astroid stars spanning the bounding box of all Polaroids
        if compiled_cards:
            min_x = min(c["wx"] for c in compiled_cards) - 1.8
            max_x = max(c["wx"] for c in compiled_cards) + 1.8
            min_y = min(c["wy"] for c in compiled_cards) - 1.7
            max_y = max(c["wy"] for c in compiled_cards) + 1.7
        else:
            min_x, max_x, min_y, max_y = -2.0, 2.0, -2.0, 2.0

        ambient_stars = []
        for si in range(54):
            sx = rng.uniform(min_x, max_x)
            sy = rng.uniform(min_y, max_y)
            sz = rng.uniform(-0.85, 0.35)
            is_outline = (si % 4 == 0)
            size = rng.uniform(0.055, 0.24) if not is_outline else rng.uniform(0.14, 0.32)
            ambient_stars.append({
                "x": sx,
                "y": sy,
                "z": sz,
                "size": size,
                "outline": is_outline,
                "rot0": rng.uniform(0.0, 360.0),
                "rot_v": rng.uniform(-18.0, 18.0),
                "alpha": rng.uniform(0.45, 0.92),
            })

        # Build smooth C1/C2 3D camera waypoint timeline automatically from cards[]
        cam_wps = self._build_polaroid_camera_waypoints(act, compiled_cards)
        return {
            "cards": compiled_cards,
            "ambient_stars": ambient_stars,
            "cam_wps": cam_wps,
        }

    def _build_polaroid_camera_waypoints(
        self,
        act: Dict[str, Any],
        cards: List[Dict[str, Any]],
    ) -> List[Dict[str, float]]:
        if not cards:
            return [{"t": float(act["start_s"]), "x": 0.0, "y": 0.0, "z": Z_REF, "roll": 0.0}]

        wps: List[Dict[str, float]] = []
        t_act0 = float(act["start_s"])
        t_act1 = float(act["end_s"])

        for i, c in enumerate(cards):
            t0 = c["start_s"]
            t1 = c["end_s"]
            dur = max(0.18, t1 - t0)
            hero_z = (Z_REF / max(c["scale"], 0.65)) * 0.96 + c["wz"]
            card_roll = -c["tilt_deg"] * 0.22

            if i == 0:
                # Rapid whip-in from left into card 0
                wps.append({
                    "t": t_act0,
                    "x": c["wx"] - 1.55,
                    "y": c["wy"] + 0.05,
                    "z": hero_z + 0.35,
                    "roll": card_roll + 5.5,
                })
                wps.append({
                    "t": t0 + min(0.16, dur * 0.26),
                    "x": c["wx"] - 0.08,
                    "y": c["wy"] + 0.02,
                    "z": hero_z + 0.08,
                    "roll": card_roll + 1.0,
                })
                # Continuous gentle drift through hold (zero pause!)
                wps.append({
                    "t": t1 - min(0.14, dur * 0.22),
                    "x": c["wx"] + 0.14,
                    "y": c["wy"] - 0.02,
                    "z": hero_z - 0.12,
                    "roll": card_roll - 1.4,
                })
            else:
                prev = cards[i - 1]
                zo0 = c["zo_start_s"]
                zo1 = c["zo_end_s"]
                if zo0 is not None and zo1 is not None and float(zo1) > float(zo0):
                    zo0_f, zo1_f = float(zo0), float(zo1)
                    zo_mid = 0.5 * (zo0_f + zo1_f)
                    zo_dur = zo1_f - zo0_f
                    # Dramatic 3D multi-polaroid Zoom-Out Showcase!
                    pull_z = 4.65 if zo_dur >= 0.24 else 3.75
                    wps.append({
                        "t": zo_mid,
                        "x": lerp(prev["wx"], c["wx"], 0.45),
                        "y": lerp(prev["wy"], c["wy"], 0.45),
                        "z": pull_z,
                        "roll": lerp(-prev["tilt_deg"] * 0.2, card_roll, 0.5) + 4.5,
                    })
                    t_land = min(t1 - 0.12, zo1_f + 0.10)
                    wps.append({
                        "t": t_land,
                        "x": c["wx"] - 0.04,
                        "y": c["wy"] + 0.02,
                        "z": hero_z + 0.05,
                        "roll": card_roll + 1.2,
                    })
                else:
                    # Direct high-energy swoop between cards with natural arc
                    t_mid = t0 + min(0.06, dur * 0.12)
                    wps.append({
                        "t": t_mid,
                        "x": lerp(prev["wx"], c["wx"], 0.58),
                        "y": lerp(prev["wy"], c["wy"], 0.58) + 0.06,
                        "z": max(hero_z, Z_REF) + 0.42,
                        "roll": lerp(-prev["tilt_deg"] * 0.2, card_roll, 0.5),
                    })
                    wps.append({
                        "t": t0 + min(0.16, dur * 0.30),
                        "x": c["wx"] - 0.05,
                        "y": c["wy"] + 0.01,
                        "z": hero_z + 0.06,
                        "roll": card_roll + 1.0,
                    })

                # Continuous gentle drift through card focus window
                t_drift = max(wps[-1]["t"] + 0.06, t1 - min(0.12, dur * 0.20))
                if t_drift < t1:
                    wps.append({
                        "t": t_drift,
                        "x": c["wx"] + 0.12,
                        "y": c["wy"] - 0.02,
                        "z": hero_z - 0.10,
                        "roll": card_roll - 1.2,
                    })

        # Smooth anticipation exit off left edge while Act 4 S-Ribbon enters over final Polaroid!
        last = cards[-1]
        last_z = (Z_REF / max(last["scale"], 0.65)) * 0.96 + last["wz"]
        wps.append({
            "t": t_act1 + 0.16,
            "x": last["wx"] + 2.35,
            "y": last["wy"] - 0.05,
            "z": last_z + 0.20,
            "roll": -last["tilt_deg"] * 0.2 - 3.5,
        })

        # Ensure strictly increasing timestamps for PCHIP spline stability
        cleaned: List[Dict[str, float]] = []
        for wp in sorted(wps, key=lambda d: d["t"]):
            if not cleaned or wp["t"] > cleaned[-1]["t"] + 0.015:
                cleaned.append(wp)
            else:
                # Average tightly overlapping control points
                prev_wp = cleaned[-1]
                for k in ("x", "y", "z", "roll"):
                    prev_wp[k] = 0.5 * (prev_wp[k] + wp[k])
        return cleaned

    def _compile_act4_spline_glitch(self, act: Dict[str, Any]) -> Dict[str, Any]:
        word = str(act.get("word", "WORD")).upper()
        bg_word = str(act.get("bg_outline_word", word)).upper()
        script_txt = str(act.get("script_overlay", ""))

        # Layer 1: Giant tilted thin cobalt outline background word (~480px tall at 1344p)
        bg_cap_h = int(round(self.height * 0.36))
        bg_asset = build_display_word_texture(
            text=bg_word,
            cap_h=bg_cap_h,
            fill_rgb=None,
            outline_rgb=self.rgb255_cobalt,
            outline_px=6.2,
            condense_x=0.80,
            tracking_em=-0.02,
        )
        bg_tex = self.gl.upload_texture(bg_asset, mipmap=True)

        # Layer 2: Solid charcoal foreground word (~243px tall, auto-fit max 82% frame width)
        fg_cap_h = int(round(self.height * 0.181))  # 243px
        sprites, total_w, _ = build_word_letter_sprites(
            word=word,
            cap_h=fg_cap_h,
            fill_rgb=self.rgb255_charcoal,
            outline_rgb=None,
            outline_px=0.0,
            condense_x=0.78,
            tracking_em=-0.024,
        )
        max_fg_w = self.width * 0.82
        fit_sc = min(1.0, max_fg_w / max(total_w, 1.0))
        rng = random.Random(_stable_seed(word + "_act4"))

        gl_letters = []
        n_let = max(1, len(sprites))
        for i, sp in enumerate(sprites):
            sa = sp["solid"]
            # Staggered pseudo-random onset + rapid flicker frequencies for authentic glitch-reveal
            gl_letters.append({
                "cx_px": float(sp["cx"]) * fit_sc,
                "tex": self.gl.upload_texture(sa, mipmap=True),
                "w_px": sa.width * fit_sc,
                "h_px": sa.height * fit_sc,
                "onset": rng.uniform(0.0, 0.45),
                "lock": rng.uniform(0.62, 0.98),
                "freq": rng.uniform(14.0, 26.0),
                "phase": rng.uniform(0.0, 6.28),
                "index": i,
            })

        # Layer 3: Sleek white calligraphy script overlapping bottom-right of solid word (matches h09 'ketagihan')
        script_tex = None
        script_w_px = 0.0
        script_h_px = 0.0
        if script_txt.strip():
            sc_asset = build_script_texture(
                text=script_txt,
                height_px=int(round(self.height * 0.115)),
                role="script_thin",
                color_rgb=self.rgb255_white,
                stroke_rgb=(24, 25, 32),
                stroke_px=2.2,
                italic_shear=0.06,
                shadow_alpha=0.30,
            )
            script_tex = self.gl.upload_texture(sc_asset, mipmap=True)
            max_sw = self.width * 0.60
            max_sh = self.height * 0.155
            s_fit = min(1.0, max_sw / max(sc_asset.width, 1.0), max_sh / max(sc_asset.height, 1.0))
            script_w_px = sc_asset.width * s_fit
            script_h_px = sc_asset.height * s_fit

        # 12 floating 4-point cobalt stars above & below (matching h09)
        rng_st = random.Random(_stable_seed(word + "_stars4"))
        stars = []
        for si in range(14):
            sx = rng_st.uniform(-0.92, 0.92) * self.aspect
            sy = rng_st.uniform(0.32, 0.88) if (si % 2 == 0) else rng_st.uniform(-0.88, -0.32)
            size = rng_st.uniform(0.032, 0.135)
            if si == 1:
                # Prominent bottom-center solid cobalt star (matches h09!)
                sx, sy, size = 0.04, -0.68, 0.18
            stars.append({
                "x": sx,
                "y": sy,
                "size": size,
                "rot0": rng_st.uniform(-25.0, 35.0),
                "rot_v": rng_st.uniform(-18.0, 18.0),
                "alpha": rng_st.uniform(0.55, 0.98),
            })

        return {
            "bg_tex": bg_tex,
            "bg_w_px": float(bg_asset.width),
            "bg_h_px": float(bg_asset.height),
            "letters": gl_letters,
            "fg_total_w_px": total_w * fit_sc,
            "fg_cap_h_px": fg_cap_h * fit_sc,
            "script_tex": script_tex,
            "script_w_px": script_w_px,
            "script_h_px": script_h_px,
            "stars": stars,
        }

    def _compile_act5_giant_pan(self, act: Dict[str, Any]) -> Dict[str, Any]:
        top_line = str(act.get("top_line", "TOP LINE")).upper()
        bot_line = str(act.get("bottom_line", "BOTTOM LINE")).upper()

        # Exact reference geometry at 1344p: top cap_h = 366px (27.2%), bottom cap_h = 365px, blue bar = 439px, gap = 26px!
        top_cap_h = int(round(self.height * 0.272))  # 366px
        bot_cap_h = int(round(self.height * 0.271))  # 365px

        top_asset = build_display_word_texture(
            text=top_line,
            cap_h=top_cap_h,
            fill_rgb=self.rgb255_charcoal,
            condense_x=0.79,
            tracking_em=-0.024,
            shadow_alpha=0.14,
            shadow_offset=(3, 4),
            shadow_blur=2.5,
        )
        bot_asset = build_display_word_texture(
            text=bot_line,
            cap_h=bot_cap_h,
            fill_rgb=self.rgb255_charcoal_dark,
            condense_x=0.79,
            tracking_em=-0.024,
            shadow_alpha=0.0,
            shadow_offset=(0, 0),
            shadow_blur=0.0,
        )
        top_tex = self.gl.upload_texture(top_asset, mipmap=True)
        bot_tex = self.gl.upload_texture(bot_asset, mipmap=True)

        return {
            "top_tex": top_tex,
            "top_w_px": float(top_asset.width),
            "top_h_px": float(top_asset.height),
            "top_ink_w_px": float(top_asset.meta["ink_w"]),
            "top_ink_x0_px": float(top_asset.meta.get("ink_x0", 0.0)),
            "top_cap_h_px": float(top_cap_h),
            "bot_tex": bot_tex,
            "bot_w_px": float(bot_asset.width),
            "bot_h_px": float(bot_asset.height),
            "bot_ink_w_px": float(bot_asset.meta["ink_w"]),
            "bot_ink_x0_px": float(bot_asset.meta.get("ink_x0", 0.0)),
            "bot_cap_h_px": float(bot_cap_h),
            "bar_h_px": float(round(self.height * 0.3266)),  # 439px
            "gap_px": float(round(self.height * 0.0194)),    # 26px
        }


# ---------------------------------------------------------------------------
# Subframe Rendering Functions (Per Act)
# ---------------------------------------------------------------------------

def _render_act1_spotify(t: float, act: Dict[str, Any], data: Dict[str, Any], assets: SceneAssets, gl: GLRenderer):
    t0 = float(act["start_s"])
    t1 = float(act["end_s"])
    if t < t0 or t > t1:
        return

    open0 = float(act.get("iris_open_start_s", t0 + 0.067))
    open1 = float(act.get("iris_open_end_s", t0 + 0.767))
    close0 = float(act.get("iris_close_start_s", t1 - 0.334))
    close1 = float(act.get("iris_close_end_s", t1))

    # Full corner radius in (ndc.x * aspect, ndc.y) space
    r_full = math.hypot(assets.aspect, 1.0) + 0.12
    iris_r: Optional[float] = None
    iris_feather = 0.036
    extra_blur = 0.0

    if t < open0:
        # Clean studio paper before iris dot opens
        return
    elif t < open1:
        u = inv_lerp(t, open0, open1)
        e = cubic_bezier(u, 0.56, 0.0, 0.32, 1.0)
        iris_r = lerp(0.025, r_full, e)
        iris_feather = lerp(0.016, 0.044, math.sin(u * math.pi))
    elif t > close0:
        u = inv_lerp(t, close0, close1)
        e = ease_roller_close(u)
        iris_r = lerp(r_full, 0.0, e)
        if iris_r <= 0.004:
            return
        iris_feather = lerp(0.032, 0.11, u)
        extra_blur = lerp(0.0, 16.0, u ** 1.35)

    wps = act.get("camera_waypoints", [])
    if wps:
        cam = eval_waypoints_dict(wps, ("x", "y", "zoom", "roll_deg", "pitch_deg"), t)
    else:
        cam = {"x": 0.0, "y": 0.0, "zoom": 1.2, "roll_deg": 0.0, "pitch_deg": 8.0}

    # Subtle continuous forward breathe & zero-pause drift (keeps 03-04s flow alive right into iris collapse!)
    u_act = inv_lerp(t, t0, t1)
    zoom = max(0.65, cam["zoom"] + 0.055 * math.sin(u_act * math.pi) - 0.065 * (u_act ** 1.6))
    # Perspective camera distance controlled by zoom
    cam_z = Z_REF / zoom

    # Card plane geometry: large 3D plane pitched backward at top so bottom lines enlarge dramatically (matches h03!)
    card_h = 3.25
    card_w = card_h * data["aspect"]

    # Map normalized manifest (x, y) smoothly across the 3200x2400 Spotify lyrics plane
    tx = -cam["x"] * 2.55 + 0.09 * math.sin(u_act * 2.0 * math.pi)
    ty = -cam["y"] * 1.35 - 0.08 + 0.04 * math.cos(u_act * 1.5 * math.pi)
    # Pitch backward (negative rot_x pushes top away into -Z and pulls bottom closer to +Z!)
    pitch_eff = -(24.0 + cam["pitch_deg"] * 1.45)
    roll_eff = cam["roll_deg"] + 1.4 * math.sin(u_act * 2.2 * math.pi)

    model = _make_model(tx=tx, ty=ty, tz=0.0, rx_deg=pitch_eff, rz_deg=roll_eff, sx=card_w, sy=card_h)
    view = _make_view(cam_x=0.0, cam_y=0.0, cam_z=cam_z)
    mvp = mat4_mul(assets.proj, mat4_mul(view, model))

    gl.draw_quad(
        tex=data["tex"],
        mvp=mvp,
        alpha=1.0,
        dof_strength=6.2,
        dof_focus_v=data["active_y_norm"],
        extra_blur=extra_blur,
        iris_radius=iris_r,
        iris_feather=iris_feather,
    )


def _render_act2_ribbon_band(t: float, act: Dict[str, Any], data: Dict[str, Any], assets: SceneAssets, gl: GLRenderer):
    t0 = float(act["start_s"])
    t1 = float(act["end_s"])
    if t < t0 or t > t1:
        return

    b_open0 = float(act.get("band_open_s", t0))
    b_open1 = float(act.get("band_open_end_s", t0 + 0.167))
    flash0 = float(act.get("letter_flash_start_s", t0 + 0.033))
    flash1 = float(act.get("letter_flash_end_s", t0 + 0.633))
    helix0 = float(act.get("helix_start_s", t0 + 0.700))
    helix1 = float(act.get("helix_end_s", t0 + 0.933))
    script0 = float(act.get("script_start_s", t0 + 0.767))
    slit0 = float(act.get("slit_close_start_s", t1 - 0.133))
    slit1 = float(act.get("slit_close_end_s", t1))

    # Continuous slow zoom-in across Act 2 (0.95 -> 1.22x) keeping all letters edge-to-edge readable + zero-pause!
    u_zoom = inv_lerp(t, b_open0, slit0)
    cam_zoom = lerp(0.95, 1.22, smoothstep(u_zoom) * 0.72 + u_zoom * 0.28)
    cam_z = Z_REF / cam_zoom
    view = _make_view(cam_x=0.0, cam_y=0.0, cam_z=cam_z)
    vp = mat4_mul(assets.proj, view)

    # 1. Floating 5-point cobalt stars in 3D parallax space (fade gently during slit collapse)
    slit_u = inv_lerp(t, slit0, slit1)
    star_fade = 1.0 - smoothstep(slit_u)
    star_in = smoothstep(inv_lerp(t, t0, t0 + 0.14))
    dt_act = t - t0
    for st in data["stars_bg"]:
        # Gentle upward/outward drift + slow rotation
        sx = st["x"] * (1.0 + 0.04 * dt_act)
        sy = st["y"] + 0.045 * dt_act * (1.0 if st["y"] > 0 else -1.0)
        rot = st["rot0"] + st["rot_v"] * dt_act
        col_top = assets.col_cobalt_light if st["depth"] < 0.55 else assets.col_cobalt_primary
        col_bot = assets.col_cobalt_primary if st["depth"] < 0.55 else assets.col_cobalt_deep
        m_st = _make_model(tx=sx, ty=sy, tz=st["z"], rz_deg=rot, sx=st["size"], sy=st["size"])
        gl.draw_star(
            mvp=mat4_mul(vp, m_st),
            col_top=col_top,
            col_bot=col_bot,
            alpha=st["alpha"] * star_in * star_fade,
            star_type=1,  # 5-point stars matching h04/h05!
            outline=False,
            softness=st["soft"],
            shadow=0.12 if st["depth"] > 0.7 else 0.0,
        )

    # 2. Band geometry: opens vertically while straightening from +5.5 deg (left lower, right higher) to 0 deg
    u_open = inv_lerp(t, b_open0, b_open1)
    open_e = ease_am_out(u_open)
    full_band_h = _px_to_world(data["band_h_px"], assets.height)
    cur_band_h = lerp(0.036, full_band_h, open_e)

    # Band tilt snaps cleanly from +5.5 deg -> 0.0 deg right as the band opens (matches Ref f131-f138!)
    u_tilt = inv_lerp(t, b_open0, b_open0 + 0.16)
    band_tilt_deg = lerp(5.5, 0.0, ease_am_out(u_tilt))

    # Slit collapse aperture in NDC Y
    slit_half_ndc: Optional[float] = None
    if t >= slit0:
        e_slit = ease_roller_close(slit_u)
        # Current half-height of band on screen in NDC
        screen_half_h = (cur_band_h * 0.5) * cam_zoom
        slit_half_ndc = lerp(screen_half_h * 1.15, 0.0, e_slit)
        if slit_half_ndc <= 0.002:
            return

    # Draw cobalt band rectangle (wide overscan so tilted ends never expose corners!)
    m_band = _make_model(tx=0.0, ty=0.0, tz=0.0, rz_deg=band_tilt_deg, sx=assets.aspect * 2.8, sy=cur_band_h)
    gl.draw_rect(
        mvp=mat4_mul(vp, m_band),
        col_top=assets.col_cobalt_light if u_open < 0.5 else (0.37, 0.42, 0.91),
        col_bot=assets.col_cobalt_deep,
        alpha=1.0,
        slit_half_ndc=slit_half_ndc,
    )

    # 3. Ultra-condensed letters: thin white outline -> per-letter solid charcoal pop (1.22x -> 1.0x)
    u_flash = inv_lerp(t, flash0, flash1)
    n_letters = max(1, len(data["letters"]))
    for lt in data["letters"]:
        lx = _px_to_world(lt["cx_px"], assets.height)
        sw = _px_to_world(lt["solid_w_px"], assets.height)
        sh = _px_to_world(lt["solid_h_px"], assets.height)
        ow = _px_to_world(lt["outline_w_px"], assets.height)
        oh = _px_to_world(lt["outline_h_px"], assets.height)

        # Rotate letter position with the band
        rad = math.radians(band_tilt_deg)
        wx = lx * math.cos(rad)
        wy = lx * math.sin(rad)

        # Anticipation pop of first letter even while band is opening (matches p03 f129!)
        early_pop = 0.0
        if lt["index"] == 0 and t >= b_open0 + 0.02 and t < b_open0 + 0.14:
            u_ep = inv_lerp(t, b_open0 + 0.02, b_open0 + 0.14)
            early_pop = math.sin(u_ep * math.pi)

        # Determine if this letter is solid charcoal or outline at time t
        # Staggered burst cascade + final lock at flash1
        lock_u = lerp(0.18, 0.94, lt["rank"])
        # Transient burst before final lock (creates authentic h04 flash feel)
        burst_center = lerp(0.08, 0.72, (lt["rank"] + 0.35) % 1.0)
        burst = math.exp(-((u_flash - burst_center) / 0.095) ** 2) if (0.0 < u_flash < lock_u) else 0.0

        is_locked = u_flash >= lock_u
        pop_decay = math.exp(-max(0.0, u_flash - lock_u) * 14.0) if is_locked else 0.0
        solid_strength = clamp(max(early_pop, burst, 1.0 if is_locked else 0.0))

        # Scale pop when letter flashes solid (overshoots band top/bottom briefly just like h04!)
        scale_y_pop = 1.0 + 0.20 * max(early_pop, burst, pop_decay)
        scale_x_pop = 1.0 + 0.06 * max(early_pop, burst, pop_decay)

        # Outline appears as band opens (clipped vertically to band height when outline)
        if solid_strength < 0.92 and lt["outline_tex"] is not None and u_open > 0.12:
            out_scale_y = min(1.0, cur_band_h / max(full_band_h, 1e-4))
            m_out = _make_model(
                tx=wx, ty=wy, tz=0.004, rz_deg=band_tilt_deg,
                sx=ow, sy=oh * max(0.25, out_scale_y),
            )
            gl.draw_quad(
                tex=lt["outline_tex"],
                mvp=mat4_mul(vp, m_out),
                alpha=(1.0 - solid_strength * 0.85) * smoothstep(inv_lerp(u_open, 0.12, 0.45)),
                slit_half_ndc=slit_half_ndc,
            )

        if solid_strength > 0.04:
            m_sol = _make_model(
                tx=wx, ty=wy, tz=0.008, rz_deg=band_tilt_deg,
                sx=sw * scale_x_pop, sy=sh * scale_y_pop,
            )
            gl.draw_quad(
                tex=lt["solid_tex"],
                mvp=mat4_mul(vp, m_sol),
                alpha=smoothstep(clamp(solid_strength * 1.4)),
                slit_half_ndc=slit_half_ndc,
            )

    # 4. Double-Helix Sine Ribbons crossing left->right, settling into sleek diagonal ribbon behind pill (h05!)
    if t >= helix0:
        u_hx = inv_lerp(t, helix0, helix1)
        u_settle = inv_lerp(t, helix1, helix1 + 0.18)
        draw_prog = ease_am_out(u_hx)
        n_pts = 40
        x_left = -assets.aspect * 1.15
        x_right = assets.aspect * 1.15
        x_end = lerp(x_left + 0.08, x_right, draw_prog)

        # Morph amplitude from double-helix sine wave into clean diagonal sweep (matches f150 -> f157!)
        sine_amp = lerp(0.115, 0.022, smoothstep(u_settle))
        diag_slope = lerp(0.0, 0.29, smoothstep(u_settle))
        phase = u_hx * 3.8

        pts_a = []
        pts_b = []
        for k in range(n_pts):
            f = k / float(n_pts - 1)
            px = lerp(x_left, x_end, f)
            norm_x = px / max(assets.aspect, 0.1)
            ya = diag_slope * norm_x + sine_amp * math.sin(norm_x * 4.2 - phase)
            yb = -diag_slope * norm_x - sine_amp * math.sin(norm_x * 4.2 - phase)
            pts_a.append((px, ya))
            pts_b.append((px, yb))

        # Secondary crossing helix fades smoothly as primary settles into the diagonal stripe
        b_alpha = (1.0 - smoothstep(u_settle)) * 0.92
        if b_alpha > 0.02:
            gl.draw_ribbon(
                pts_aspect_ndc=pts_b,
                half_w=0.015,
                col_top=(0.72, 0.77, 1.0),
                col_bot=assets.col_cobalt_light,
                alpha=b_alpha,
                shadow=0.10,
                slit_half_ndc=slit_half_ndc,
            )
        gl.draw_ribbon(
            pts_aspect_ndc=pts_a,
            half_w=lerp(0.016, 0.020, smoothstep(u_settle)),
            col_top=assets.col_cobalt_light,
            col_bot=assets.col_cobalt_primary,
            alpha=0.98,
            shadow=0.14,
            slit_half_ndc=slit_half_ndc,
        )

    # 5. Solid Cobalt Pill Box + Calligraphy Script Overlay (matches h05 'ku')
    if t >= script0 and data["script_tex"] is not None:
        u_sc = inv_lerp(t, script0, script0 + 0.19)
        pill_e = ease_am_out(u_sc)
        pill_w = max(_px_to_world(assets.width * 0.48, assets.height), _px_to_world(data["script_w_px"] + 135.0, assets.height))
        pill_h = _px_to_world(assets.height * 0.145, assets.height)

        # Subtle dark drop shadow beneath cobalt pill
        m_sh = _make_model(tx=0.008, ty=-0.018, tz=0.015, sx=pill_w * pill_e * 1.02, sy=pill_h * 1.05)
        gl.draw_rect(
            mvp=mat4_mul(vp, m_sh),
            col_top=(0.12, 0.14, 0.34),
            col_bot=(0.12, 0.14, 0.34),
            alpha=0.28 * pill_e,
            feather=0.12,
            slit_half_ndc=slit_half_ndc,
        )

        # Solid cobalt rectangle pill
        m_pill = _make_model(tx=0.0, ty=0.0, tz=0.018, sx=pill_w * pill_e, sy=pill_h)
        gl.draw_rect(
            mvp=mat4_mul(vp, m_pill),
            col_top=(0.35, 0.42, 0.93),
            col_bot=assets.col_cobalt_primary,
            alpha=1.0,
            slit_half_ndc=slit_half_ndc,
        )

        # Calligraphy script text revealed swiftly left->right
        sw_w = _px_to_world(data["script_w_px"], assets.height)
        sh_w = _px_to_world(data["script_h_px"], assets.height)
        m_txt = _make_model(tx=0.0, ty=0.0, tz=0.022, sx=sw_w, sy=sh_w)
        gl.draw_quad(
            tex=data["script_tex"],
            mvp=mat4_mul(vp, m_txt),
            alpha=smoothstep(inv_lerp(u_sc, 0.08, 0.55)),
            reveal_u0=0.0,
            reveal_u1=ease_am_out(inv_lerp(t, script0 + 0.02, script0 + 0.22)),
            slit_half_ndc=slit_half_ndc,
        )


def _render_act3_polaroids(t: float, act: Dict[str, Any], data: Dict[str, Any], assets: SceneAssets, gl: GLRenderer):
    t0 = float(act["start_s"])
    t1 = float(act["end_s"])
    # Allow brief anticipation exit overlap into Act 4 (while S-ribbon sweeps across final Polaroid!)
    t_exit_end = t1 + 0.16
    if t < t0 or t > t_exit_end:
        return

    cam = eval_waypoints_dict(data["cam_wps"], ("x", "y", "z", "roll"), t)
    view = _make_view(cam_x=cam["x"], cam_y=cam["y"], cam_z=cam["z"], roll_deg=cam["roll"])
    vp = mat4_mul(assets.proj, view)
    dt = t - t0

    # Fade cleanly at the very end of overlap exit
    exit_alpha = 1.0 - smoothstep(inv_lerp(t, t1 + 0.04, t_exit_end))
    if exit_alpha <= 0.005:
        return

    # 1. Persistent ambient 4-point astroid stars (back layer)
    for st in data["ambient_stars"]:
        if st["z"] > 0.05:
            continue
        rot = st["rot0"] + st["rot_v"] * dt
        m_st = _make_model(tx=st["x"], ty=st["y"], tz=st["z"], rz_deg=rot, sx=st["size"], sy=st["size"])
        gl.draw_star(
            mvp=mat4_mul(vp, m_st),
            col_top=assets.col_cobalt_light,
            col_bot=assets.col_cobalt_primary,
            alpha=st["alpha"] * exit_alpha,
            star_type=0,
            outline=st["outline"],
            stroke_w=0.048,
            softness=0.015,
            bloom=0.28 if st["outline"] else 0.08,
        )

    # 2. Persistent 3D Polaroid assemblies sorted back-to-front by world Z
    cards_sorted = sorted(data["cards"], key=lambda c: c["wz"])
    for c in cards_sorted:
        sc = c["scale"]
        wx, wy, wz = c["wx"], c["wy"], c["wz"]
        rz = -c["tilt_deg"]  # manifest +tilt_deg = clockwise on screen -> -rz in OpenGL
        rad = math.radians(rz)
        ca, sa = math.cos(rad), math.sin(rad)

        # (a) Giant 5-point cobalt star behind Polaroid (signature silhouette in h06/h07!)
        star_sz = 2.02 * sc
        star_rot = c["star_rot0"] + c["star_rot_v"] * dt
        m_big = _make_model(tx=wx - 0.03 * sc, ty=wy + 0.05 * sc, tz=wz - 0.07, rz_deg=star_rot, sx=star_sz, sy=star_sz)
        gl.draw_star(
            mvp=mat4_mul(vp, m_big),
            col_top=(0.39, 0.45, 0.94),
            col_bot=assets.col_cobalt_deep,
            alpha=0.98 * exit_alpha,
            star_type=1,  # 5-point star behind Polaroid matching h06/h07!
            outline=False,
            softness=0.014,
            bloom=0.14,
            shadow=0.16,
        )

        # (b) Soft paper drop shadow under Polaroid frame
        card_w = 0.88 * sc
        card_h = card_w / max(c["card_aspect"], 0.5)
        m_sh = _make_model(tx=wx + 0.032 * sc, ty=wy - 0.042 * sc, tz=wz - 0.018, rz_deg=rz, sx=card_w * 1.04, sy=card_h * 1.04)
        gl.draw_rect(
            mvp=mat4_mul(vp, m_sh),
            col_top=(0.14, 0.16, 0.24),
            col_bot=(0.14, 0.16, 0.24),
            alpha=0.22 * exit_alpha,
            feather=0.10,
        )

        # (c) Crisp Polaroid card quad (frame + full-bleed photo or '?' reference slot)
        m_card = _make_model(tx=wx, ty=wy, tz=wz, rz_deg=rz, sx=card_w, sy=card_h)
        gl.draw_quad(tex=c["card_tex"], mvp=mat4_mul(vp, m_card), alpha=exit_alpha)

        # (d) Flanking 4-point concave astroid stars (1 solid left-bottom, 1 outline + 1 solid right-bottom)
        def _card_local(lx: float, ly: float) -> Tuple[float, float]:
            return (wx + lx * ca - ly * sa, wy + lx * sa + ly * ca)

        fl_x, fl_y = _card_local(-0.49 * sc, -0.26 * sc)
        m_fl = _make_model(tx=fl_x, ty=fl_y, tz=wz + 0.025, rz_deg=rz + 14.0 + dt * 16.0, sx=0.29 * sc, sy=0.29 * sc)
        gl.draw_star(
            mvp=mat4_mul(vp, m_fl),
            col_top=assets.col_cobalt_light,
            col_bot=assets.col_cobalt_primary,
            alpha=0.96 * exit_alpha,
            star_type=0,
            outline=False,
            softness=0.014,
            bloom=0.16,
            shadow=0.14,
        )

        fr_x, fr_y = _card_local(0.50 * sc, -0.34 * sc)
        m_fr = _make_model(tx=fr_x, ty=fr_y, tz=wz + 0.032, rz_deg=rz - 18.0 - dt * 14.0, sx=0.34 * sc, sy=0.34 * sc)
        gl.draw_star(
            mvp=mat4_mul(vp, m_fr),
            col_top=assets.col_cobalt_primary,
            col_bot=assets.col_cobalt_deep,
            alpha=0.96 * exit_alpha,
            star_type=0,
            outline=True,
            stroke_w=0.048,
            softness=0.014,
            bloom=0.34,
        )

        # Small accent solid star overlapping the outline star (matches h07 bottom-right!)
        fa_x, fa_y = _card_local(0.41 * sc, -0.44 * sc)
        m_fa = _make_model(tx=fa_x, ty=fa_y, tz=wz + 0.038, rz_deg=rz + 22.0 + dt * 20.0, sx=0.15 * sc, sy=0.15 * sc)
        gl.draw_star(
            mvp=mat4_mul(vp, m_fa),
            col_top=assets.col_cobalt_primary,
            col_bot=assets.col_cobalt_deep,
            alpha=0.96 * exit_alpha,
            star_type=0,
            outline=False,
            softness=0.014,
        )

        # (e) Ultra-condensed cobalt blue label overlapping the bottom chin of Polaroid (+ echo pulse!)
        dt_card = t - c["start_s"]
        if dt_card >= -0.06:
            in_u = inv_lerp(dt_card, -0.06, 0.14)
            pop_sc = lerp(0.84, 1.0, ease_am_out(in_u))
            lbl_alpha = smoothstep(inv_lerp(dt_card, -0.06, 0.06)) * exit_alpha

            # Auto-fit label cleanly across Polaroid bottom chin
            lbl_h_w = 0.34 * sc
            lbl_w_w = lbl_h_w * (c["lbl_w"] / max(float(c["lbl_h"]), 1.0))
            max_lbl_w = card_w * 1.08
            if lbl_w_w > max_lbl_w:
                s_fit = max_lbl_w / lbl_w_w
                lbl_w_w *= s_fit
                lbl_h_w *= s_fit

            lx, ly = _card_local(0.02 * sc, -0.45 * sc)
            lbl_rz = rz * 0.38  # gently counter-balanced toward horizontal for crisp readability

            # Rhythmic horizontal ghost-echo pulse (matches p03 f171-176 & p04 f193-198, f210-214!)
            if c["echo_pulse"] and 0.0 <= dt_card <= 0.46:
                pulse = abs(math.sin(dt_card * 19.0)) * (1.0 - dt_card / 0.46)
                if pulse > 0.04:
                    m_ec = _make_model(
                        tx=lx, ty=ly, tz=wz + 0.048, rz_deg=lbl_rz,
                        sx=lbl_w_w * pop_sc * (1.0 + 0.24 * pulse),
                        sy=lbl_h_w * pop_sc * (1.0 + 0.04 * pulse),
                    )
                    gl.draw_quad(tex=c["lbl_tex"], mvp=mat4_mul(vp, m_ec), alpha=0.34 * pulse * lbl_alpha)

            m_lbl = _make_model(
                tx=lx, ty=ly, tz=wz + 0.055, rz_deg=lbl_rz,
                sx=lbl_w_w * pop_sc, sy=lbl_h_w * pop_sc,
            )
            gl.draw_quad(tex=c["lbl_tex"], mvp=mat4_mul(vp, m_lbl), alpha=lbl_alpha)

    # 3. Foreground parallax 4-point astroid stars
    for st in data["ambient_stars"]:
        if st["z"] <= 0.05:
            continue
        rot = st["rot0"] + st["rot_v"] * dt
        m_st = _make_model(tx=st["x"], ty=st["y"], tz=st["z"], rz_deg=rot, sx=st["size"], sy=st["size"])
        gl.draw_star(
            mvp=mat4_mul(vp, m_st),
            col_top=assets.col_cobalt_primary,
            col_bot=assets.col_cobalt_deep,
            alpha=st["alpha"] * exit_alpha,
            star_type=0,
            outline=st["outline"],
            stroke_w=0.046,
            softness=0.015,
            bloom=0.25 if st["outline"] else 0.06,
        )


def _render_act4_spline_glitch(t: float, act: Dict[str, Any], data: Dict[str, Any], assets: SceneAssets, gl: GLRenderer):
    t0 = float(act["start_s"])
    t1 = float(act["end_s"])
    if t < t0 or t > t1:
        return

    rib0 = float(act.get("ribbon_start_s", t0))
    rib1 = float(act.get("ribbon_end_s", t0 + 0.667))
    fl0 = float(act.get("flicker_start_s", t0 + 0.167))
    fl1 = float(act.get("flicker_lock_s", t0 + 0.700))
    sc0 = float(act.get("script_start_s", t0 + 0.367))
    whip0 = float(act.get("whip_out_start_s", t1 - 0.100))
    whip1 = float(act.get("whip_out_end_s", t1))

    # Continuous subtle slow zoom-in across Act 4 + explosive whip-pan out to LEFT at end (matches p05 f281-284)
    u_act = inv_lerp(t, t0, whip0)
    cam_zoom = lerp(0.94, 1.11, u_act)
    whip_u = inv_lerp(t, whip0, whip1)
    whip_x = lerp(0.0, 2.85, ease_whip_out(whip_u))

    view = _make_view(cam_x=whip_x, cam_y=0.0, cam_z=Z_REF / cam_zoom)
    vp = mat4_mul(assets.proj, view)
    dt = t - t0

    # 1. Layer 1 (Back): Giant tilted thin cobalt outline word (+12.5 deg: left lower, right higher, matches h09!)
    if t >= fl0 - 0.06:
        bg_in = smoothstep(inv_lerp(t, fl0 - 0.06, fl0 + 0.22))
        bg_w = _px_to_world(data["bg_w_px"], assets.height)
        bg_h = _px_to_world(data["bg_h_px"], assets.height)
        # Continuous slow diagonal slide so frame is always smoothly in motion
        bg_slide_x = lerp(0.38, -0.34, inv_lerp(t, fl0 - 0.06, whip0))
        m_bg = _make_model(tx=bg_slide_x, ty=-0.02, tz=-0.12, rz_deg=12.5, sx=bg_w, sy=bg_h)
        gl.draw_quad(tex=data["bg_tex"], mvp=mat4_mul(vp, m_bg), alpha=0.92 * bg_in)

    # 2. Floating 4-point cobalt stars above & below (matches h09!)
    if t >= fl0:
        st_in = smoothstep(inv_lerp(t, fl0, fl0 + 0.24))
        for st in data["stars"]:
            rot = st["rot0"] + st["rot_v"] * dt
            sy_drift = st["y"] + 0.03 * dt * (1.0 if st["y"] > 0 else -1.0)
            m_st = _make_model(tx=st["x"], ty=sy_drift, tz=-0.04, rz_deg=rot, sx=st["size"], sy=st["size"])
            gl.draw_star(
                mvp=mat4_mul(vp, m_st),
                col_top=assets.col_cobalt_light,
                col_bot=assets.col_cobalt_primary,
                alpha=st["alpha"] * st_in,
                star_type=0,
                outline=False,
                softness=0.014,
                bloom=0.10,
            )

    # 3. Layer 2 (Mid): Solid charcoal word entering via random staggered letter flicker -> locked solid at fl1
    if t >= fl0:
        u_fl = inv_lerp(t, fl0, fl1)
        for lt in data["letters"]:
            if u_fl >= lt["lock"]:
                vis = 1.0
            elif u_fl < lt["onset"]:
                vis = 0.0
            else:
                # Crisp staggered flicker pulse (high contrast on/off bursts like Alight Motion blink!)
                prog = inv_lerp(u_fl, lt["onset"], lt["lock"])
                wave = math.sin(dt * lt["freq"] + lt["phase"])
                thresh = lerp(0.45, -0.55, prog)
                vis = 1.0 if wave > thresh else 0.0

            if vis > 0.01:
                lx = _px_to_world(lt["cx_px"], assets.height)
                lw = _px_to_world(lt["w_px"], assets.height)
                lh = _px_to_world(lt["h_px"], assets.height)
                m_lt = _make_model(tx=lx, ty=0.0, tz=0.0, sx=lw, sy=lh)
                gl.draw_quad(tex=lt["tex"], mvp=mat4_mul(vp, m_lt), alpha=vis)

    # 4. Layer 3 (Front): White calligraphy script overlapping bottom-right + anchored 4-point cobalt star (h09!)
    if t >= sc0 and data["script_tex"] is not None:
        u_sc = inv_lerp(t, sc0, sc0 + 0.24)
        fg_w = _px_to_world(data["fg_total_w_px"], assets.height)
        fg_h = _px_to_world(data["fg_cap_h_px"], assets.height)
        sw = _px_to_world(data["script_w_px"], assets.height)
        sh = _px_to_world(data["script_h_px"], assets.height)

        # Anchor script neatly over the right-bottom quadrant of the charcoal word
        sc_x = fg_w * 0.14
        sc_y = -fg_h * 0.22
        m_sc = _make_model(tx=sc_x, ty=sc_y, tz=0.03, sx=sw, sy=sh)
        gl.draw_quad(
            tex=data["script_tex"],
            mvp=mat4_mul(vp, m_sc),
            alpha=smoothstep(inv_lerp(u_sc, 0.0, 0.35)),
            reveal_u0=0.0,
            reveal_u1=ease_am_out(u_sc),
        )

        # Anchored cobalt 4-point star tucked right at bottom-right corner of the charcoal word (h09!)
        st_pop = ease_am_out(inv_lerp(t, sc0 + 0.05, sc0 + 0.26))
        m_anc = _make_model(
            tx=fg_w * 0.51, ty=-fg_h * 0.44, tz=0.04,
            rz_deg=12.0 + dt * 18.0,
            sx=0.17 * st_pop, sy=0.17 * st_pop,
        )
        gl.draw_star(
            mvp=mat4_mul(vp, m_anc),
            col_top=assets.col_cobalt_light,
            col_bot=assets.col_cobalt_primary,
            alpha=st_pop,
            star_type=0,
            outline=False,
            softness=0.014,
            shadow=0.12,
        )

    # 5. Thick Rounded-Cap S-Curve Cobalt Spline Ribbon sweeping right -> left (matches h08 & p05 f250-269!)
    if rib0 <= t <= rib1 + 0.04:
        u_rib = inv_lerp(t, rib0, rib1)
        # Bold full-frame S-wave sliding right -> left with rounded ends (enters visibly at f249, spans whole screen at f254!)
        head_s = lerp(0.58, -2.15, ease_am_smooth(u_rib))
        tail_s = lerp(1.52, -0.58, ease_am_mid(u_rib))
        if tail_s > head_s + 0.05:
            n_pts = 42
            pts = []
            for k in range(n_pts):
                f = k / float(n_pts - 1)
                s = lerp(head_s, tail_s, f)
                px = s * assets.aspect * 1.08
                # Iconic bold S-curve: deep valley bottom-left, soaring crest upper-right (matching h08 & f254!)
                py = 0.36 * math.sin((s - 0.08) * 3.05) + 0.06
                pts.append((px, py))
            rib_alpha = smoothstep(inv_lerp(u_rib, 0.0, 0.05)) * (1.0 - smoothstep(inv_lerp(u_rib, 0.90, 1.0)))
            gl.draw_ribbon(
                pts_aspect_ndc=pts,
                half_w=0.086,  # ~115px thick rounded cobalt stroke matching Ref h08 & f254!
                col_top=(0.37, 0.43, 0.94),
                col_bot=assets.col_cobalt_deep,
                alpha=rib_alpha,
                shadow=0.18,
            )


def _render_act5_giant_pan(t: float, act: Dict[str, Any], data: Dict[str, Any], assets: SceneAssets, gl: GLRenderer):
    t0 = float(act["start_s"])
    t1 = float(act["end_s"])
    if t < t0 or t > t1:
        return

    whip_in_end = float(act.get("whip_in_end_s", t0 + 0.167))
    p1_pause = float(act.get("pass1_pause_s", t0 + 0.567))
    p1_right_end = float(act.get("pass1_right_end_s", t0 + 1.267))
    rw0 = float(act.get("rewind_start_s", p1_right_end))
    rw1 = float(act.get("rewind_end_s", rw0 + 0.433))
    wipe0 = float(act.get("blue_bar_wipe_start_s", rw0 + 0.067))
    wipe1 = float(act.get("blue_bar_wipe_end_s", rw1 - 0.033))
    p2_hold_end = float(act.get("pass2_hold_end_s", rw1 + 0.300))
    exit0 = float(act.get("pass2_exit_start_s", t1 - 0.200))
    exit1 = float(act.get("pass2_exit_end_s", t1))

    # World sizes of both giant lines
    top_w = _px_to_world(data["top_w_px"], assets.height)
    top_h = _px_to_world(data["top_h_px"], assets.height)
    top_ink_w = _px_to_world(data["top_ink_w_px"], assets.height)
    top_ink_x0 = _px_to_world(data.get("top_ink_x0_px", 0.0), assets.height)
    top_cap_h = _px_to_world(data["top_cap_h_px"], assets.height)

    bot_w = _px_to_world(data["bot_w_px"], assets.height)
    bot_h = _px_to_world(data["bot_h_px"], assets.height)
    bot_ink_w = _px_to_world(data["bot_ink_w_px"], assets.height)
    bot_ink_x0 = _px_to_world(data.get("bot_ink_x0_px", 0.0), assets.height)
    bot_cap_h = _px_to_world(data["bot_cap_h_px"], assets.height)

    bar_h = _px_to_world(data["bar_h_px"], assets.height)
    gap_w = _px_to_world(data["gap_px"], assets.height)

    # Exact vertical alignment matching ref_deep_metrics.json (top y=215..581 -> center y=398; bar y=607..1046 -> center y=826.5)
    # In NDC/world (+1 top, -1 bottom): y_world = 1.0 - 2.0 * (y_px / 1344)
    # Hero framing center_y:
    top_cy = 1.0 - 2.0 * (398.0 / 1344.0)   # +0.408
    bar_cy = top_cy - top_cap_h * 0.5 - gap_w - bar_h * 0.5  # -0.212 (exact 26px gap!)

    # Left-aligned world X coordinates (start of ink at exact x = 0.0!)
    bar_pad_x = _px_to_world(56.0, assets.height)
    bar_x0 = -bar_pad_x
    bar_x1 = bot_ink_w + bar_pad_x
    bar_total_w = bar_x1 - bar_x0

    max_ink_w = max(top_ink_w, bot_ink_w)
    vis_w = assets.aspect * 2.0  # ~1.619 world units wide

    # Camera key positions (100% proportional to actual line lengths!)
    # Left start: puts first letter cleanly at ~13% from left edge (matching Ref f288/f333/h11!)
    cam_left = vis_w * 0.37
    cam_p1_glide = cam_left + 0.38
    cam_p1_end = max(cam_p1_glide + 0.65, min(top_ink_w - vis_w * 0.36, max_ink_w * 0.68))
    cam_p2_start = cam_left - 0.03
    cam_p2_glide = cam_left + 0.24
    cam_p2_end = max(cam_p2_glide + 0.80, bot_ink_w - vis_w * 0.30)
    cam_exit = bar_x1 + vis_w * 1.15

    # Piece-wise continuous ZERO-PAUSE horizontal camera curve
    if t < whip_in_end:
        u = inv_lerp(t, t0, whip_in_end)
        cam_x = lerp(cam_left - vis_w * 1.45, cam_left, ease_whip_in(u))
    elif t < p1_pause:
        u = inv_lerp(t, whip_in_end, p1_pause)
        cam_x = lerp(cam_left, cam_p1_glide, u * 0.72 + smoothstep(u) * 0.28)
    elif t < p1_right_end:
        u = inv_lerp(t, p1_pause, p1_right_end)
        cam_x = lerp(cam_p1_glide, cam_p1_end, ease_am_mid(u) * 0.78 + u * 0.22)
    elif t < rw1:
        u = inv_lerp(t, rw0, rw1)
        cam_x = lerp(cam_p1_end, cam_p2_start, ease_whip(u))
    elif t < p2_hold_end:
        u = inv_lerp(t, rw1, p2_hold_end)
        cam_x = lerp(cam_p2_start, cam_p2_glide, u * 0.65 + smoothstep(u) * 0.35)
    elif t < exit0:
        u = inv_lerp(t, p2_hold_end, exit0)
        # Smooth continuous full-sentence sweep (fast across middle, readable across end, never static!)
        cam_x = lerp(cam_p2_glide, cam_p2_end, ease_am_sym(u) * 0.64 + u * 0.36)
    else:
        u = inv_lerp(t, exit0, exit1)
        cam_x = lerp(cam_p2_end, cam_exit, ease_whip_out(u) * 0.55 + u * 0.45)

    # Subtle vertical framing glide during Rewind (Pass 1 slightly lower like h10 -> Pass 2 hero framing like h11/h12!)
    u_rw_y = inv_lerp(t, rw0, rw1)
    cam_y = lerp(0.16, 0.0, smootherstep(u_rw_y))

    view = _make_view(cam_x=cam_x, cam_y=cam_y, cam_z=Z_REF)
    vp = mat4_mul(assets.proj, view)
    dt = t - t0

    # Blue bar wipe progress (sweeps left -> right across bottom_line during Rewind!)
    wipe_prog = ease_am_mid(inv_lerp(t, wipe0, wipe1)) if t >= wipe0 else 0.0

    # 1. Solid Cobalt Blue Bar behind bottom_line (sweeps left->right via reveal_u1!)
    if wipe_prog > 0.002:
        m_bar = _make_model(tx=bar_x0 + bar_total_w * 0.5, ty=bar_cy, tz=-0.01, sx=bar_total_w, sy=bar_h)
        gl.draw_rect(
            mvp=mat4_mul(vp, m_bar),
            col_top=(0.33, 0.39, 0.91),
            col_bot=assets.col_cobalt_deep,
            alpha=1.0,
            reveal_u0=0.0,
            reveal_u1=wipe_prog,
        )

    # 2. Top giant charcoal line (exact ink left edge aligned to world x = 0.0!)
    top_tx = top_w * 0.5 - top_ink_x0
    m_top = _make_model(tx=top_tx, ty=top_cy, tz=0.0, sx=top_w, sy=top_h)
    gl.draw_quad(tex=data["top_tex"], mvp=mat4_mul(vp, m_top), alpha=1.0)

    # 3. Bottom giant line with exact GPU wipe color inversion (charcoal -> pure white inside blue bar!)
    bot_tx = bot_w * 0.5 - bot_ink_x0
    bot_left_edge = bot_tx - bot_w * 0.5  # = -bot_ink_x0
    wipe_world_x = lerp(bar_x0, bar_x1, wipe_prog)
    wipe_u_cut = (wipe_world_x - bot_left_edge) / max(bot_w, 1e-5)

    m_bot = _make_model(tx=bot_tx, ty=bar_cy, tz=0.005, sx=bot_w, sy=bot_h)
    gl.draw_quad(
        tex=data["bot_tex"],
        mvp=mat4_mul(vp, m_bot),
        alpha=1.0,
        wipe_u_cut=wipe_u_cut if wipe_prog > 0.002 else None,
        wipe_alt_col=assets.col_white,
    )

    # 4. Signature 4-point concave astroid stars (placed dynamically relative to top_ink_w & bot_ink_w!)
    # (a) Top-left solid cobalt star above start of top_line (visible in h11 & p05 f288-296)
    m_s1 = _make_model(tx=-0.12, ty=top_cy + top_cap_h * 0.5 + 0.24, tz=0.015, rz_deg=15.0 + dt * 16.0, sx=0.31, sy=0.31)
    gl.draw_star(
        mvp=mat4_mul(vp, m_s1),
        col_top=assets.col_cobalt_light,
        col_bot=assets.col_cobalt_primary,
        alpha=0.98,
        star_type=0,
        outline=False,
        softness=0.015,
        shadow=0.10,
    )

    # (b) Floating solid cobalt star above right portion of top_line (visible in h10!)
    m_s2 = _make_model(tx=top_ink_w * 0.78, ty=top_cy + top_cap_h * 0.5 + 0.25, tz=0.015, rz_deg=-10.0 + dt * 18.0, sx=0.29, sy=0.29)
    gl.draw_star(
        mvp=mat4_mul(vp, m_s2),
        col_top=assets.col_cobalt_light,
        col_bot=assets.col_cobalt_primary,
        alpha=0.96,
        star_type=0,
        outline=False,
        softness=0.016,
        bloom=0.12,
    )

    # (c) Crisp thin cobalt outline 4-point star below start of bottom_line (visible in h11!)
    if wipe_prog > 0.05:
        s3_a = smoothstep(inv_lerp(wipe_prog, 0.05, 0.40))
        m_s3 = _make_model(tx=0.18, ty=bar_cy - bar_h * 0.5 - 0.23, tz=0.015, rz_deg=18.0 - dt * 15.0, sx=0.34, sy=0.34)
        gl.draw_star(
            mvp=mat4_mul(vp, m_s3),
            col_top=assets.col_cobalt_primary,
            col_bot=assets.col_cobalt_deep,
            alpha=0.96 * s3_a,
            star_type=0,
            outline=True,
            stroke_w=0.044,
            softness=0.014,
            bloom=0.26,
        )

    # (d) Trailing solid cobalt star to the right of top_line end (visible in h12!)
    m_s4 = _make_model(tx=top_ink_w + 0.42, ty=top_cy + 0.06, tz=0.015, rz_deg=-16.0 + dt * 19.0, sx=0.30, sy=0.30)
    gl.draw_star(
        mvp=mat4_mul(vp, m_s4),
        col_top=assets.col_cobalt_light,
        col_bot=assets.col_cobalt_primary,
        alpha=0.98,
        star_type=0,
        outline=False,
        softness=0.015,
        shadow=0.10,
    )

    # (e) Trailing thin cobalt outline star below right end of bottom_line + upper accent outline star (visible in h12!)
    m_s5 = _make_model(tx=bot_ink_w - 0.40, ty=bar_cy - bar_h * 0.5 - 0.23, tz=0.015, rz_deg=14.0 - dt * 16.0, sx=0.34, sy=0.34)
    gl.draw_star(
        mvp=mat4_mul(vp, m_s5),
        col_top=assets.col_cobalt_primary,
        col_bot=assets.col_cobalt_deep,
        alpha=0.96,
        star_type=0,
        outline=True,
        stroke_w=0.044,
        softness=0.014,
        bloom=0.26,
    )

    m_s6 = _make_model(tx=bot_ink_w - 0.08, ty=top_cy + top_cap_h * 0.5 + 0.22, tz=0.015, rz_deg=-8.0 + dt * 12.0, sx=0.22, sy=0.22)
    gl.draw_star(
        mvp=mat4_mul(vp, m_s6),
        col_top=assets.col_cobalt_primary,
        col_bot=assets.col_cobalt_deep,
        alpha=0.88,
        star_type=0,
        outline=True,
        stroke_w=0.050,
        softness=0.015,
        bloom=0.22,
    )


def render_subframe(t: float, assets: SceneAssets, gl: GLRenderer):
    """Render one temporal shutter subframe at timestamp t across all active acts."""
    # Always start with full-bleed studio paper canvas (0 black frames, 0 letterbox!)
    gl.draw_paper_bg(assets.col_paper_center, assets.col_paper_edge, assets.col_paper_corner)

    for idx, act in enumerate(assets.manifest.get("acts", [])):
        aid = str(act.get("id", f"act_{idx}"))
        atype = str(act.get("type", ""))
        data = assets.act_data.get(aid)
        if data is None:
            continue
        if atype == "spotify_iris_card":
            _render_act1_spotify(t, act, data, assets, gl)
        elif atype == "kinetic_ribbon_band":
            _render_act2_ribbon_band(t, act, data, assets, gl)
        elif atype == "polaroid_3d_gallery":
            _render_act3_polaroids(t, act, data, assets, gl)
        elif atype == "spline_ribbon_glitch_word":
            _render_act4_spline_glitch(t, act, data, assets, gl)
        elif atype == "giant_dual_pan_invert":
            _render_act5_giant_pan(t, act, data, assets, gl)
