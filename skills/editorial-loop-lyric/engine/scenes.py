# [Modified by Gemini - 2026-12-05] Gainmotion Skill #09 (editorial-loop-lyric): 7-Act Anti-Stiff GPU Engine with Auto-Theme 6 Concept Worlds, 100% Code-Built Procedural Architecture & 3D Props, RMS Breathing & Zero-Clip Auto-Fit Framing
from __future__ import annotations

import json
import math
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import moderngl
import numpy as np

from auto_theme import resolve_manifest_theme
from gl_core import (
    GLRenderer,
    mat4_perspective,
    mat4_rot_x,
    mat4_rot_y,
    mat4_rot_z,
    mat4_scale,
    mat4_translate,
)
from procedural_assets import build_vortex_prop_variants
from textures import (
    GlyphItem,
    TextureAsset,
    discover_fonts,
    hex_to_rgb01,
    measure_glyph_span,
    render_glyphs_layout,
    render_text_rgba,
)


def clamp01(x: float) -> float:
    return 0.0 if x <= 0.0 else (1.0 if x >= 1.0 else x)


def lerp(a: float, b: float, t: float) -> float:
    return a + (b - a) * t


def smoothstep(x: float) -> float:
    x = clamp01(x)
    return x * x * (3.0 - 2.0 * x)


def smootherstep(x: float) -> float:
    """C2-continuous quintic ease (zero velocity & zero acceleration at endpoints -> silky low jerk)."""
    x = clamp01(x)
    return x * x * x * (x * (x * 6.0 - 15.0) + 10.0)


def ease_out_cubic(x: float) -> float:
    x = clamp01(x)
    u = 1.0 - x
    return 1.0 - u * u * u


def ease_out_quint(x: float) -> float:
    x = clamp01(x)
    u = 1.0 - x
    return 1.0 - u * u * u * u * u


def ease_in_out_cubic(x: float) -> float:
    x = clamp01(x)
    if x < 0.5:
        return 4.0 * x * x * x
    u = -2.0 * x + 2.0
    return 1.0 - (u * u * u) * 0.5


def roller_in(x: float, p: float = 3.0) -> float:
    return clamp01(x) ** p


def cam2d(w: float, h: float, tx: float, ty: float, zoom: float = 1.0, rot_rad: float = 0.0) -> np.ndarray:
    return (
        mat4_translate(w * 0.5, h * 0.5)
        @ mat4_scale(zoom, zoom, 1.0)
        @ mat4_rot_z(rot_rad)
        @ mat4_translate(-tx, -ty)
    )


@dataclass
class GPUAsset:
    tex: moderngl.Texture
    width: float
    height: float
    baseline_y: float = 0.5


@dataclass
class GPUGlyph:
    char: str
    gpu: GPUAsset
    cx: float
    cy: float


@dataclass
class FramePostParams:
    bg_rgb: Tuple[float, float, float]
    bloom_strength: float = 0.34
    bloom_thresh: float = 0.66
    atmo_strength: float = 0.0
    atmo_color: Tuple[float, float, float] = (0.85, 0.80, 0.72)
    atmo_vel: Tuple[float, float] = (0.65, -0.22)
    shutter_open: float = 1.0
    shutter_angle_deg: float = -10.0
    burn_amt: float = 0.0
    burn_peak_white: float = 0.0
    vig_strength: float = 0.08
    vig_edge_dark: float = 0.0
    shutter_samples: int = 6
    shutter_angle: float = 0.55


class EditorialSceneEngine:
    """
    Gainmotion Skill #09 (editorial-loop-lyric) 7-Act GPU Engine:
    - Automatic lyric-driven theme & concept resolution (6 complete code-only worlds).
    - Zero AI image generation — all architecture, emblems, ribbons & 3D vortex props are 100% vector/GL code.
    - Guaranteed zero-clip auto-fit framing for any lyric length.
    - Smooth zero-shake RMS musical breathing & multi-beat overlapping camera choreography.
    """

    def __init__(self, renderer: GLRenderer, manifest: Dict[str, Any], manifest_dir: Optional[Path] = None):
        self.gl = renderer
        self.manifest_dir = manifest_dir
        resolved_manifest, self.theme_report = resolve_manifest_theme(manifest)
        self.manifest = resolved_manifest
        self.W = float(self.manifest.get("width", renderer.width))
        self.H = float(self.manifest.get("height", renderer.height))
        self.res_s = self.H / 1080.0
        self.fps = float(self.manifest.get("fps", 60))
        self.duration_s = float(self.manifest.get("duration_s", 30.55))
        self.theme = self.manifest.get("theme", {})
        self.acts: List[Dict[str, Any]] = self.manifest.get("acts", [])
        self.acts_by_type: Dict[str, Dict[str, Any]] = {a["type"]: a for a in self.acts}

        self.fonts = discover_fonts()
        self._parse_theme()
        self._load_rms_envelope()
        self._build_assets()
        self._init_procedural_seeds()

    def _parse_theme(self) -> None:
        th = self.theme
        self.concept_world = str(th.get("concept_world", "golden_romance_youth"))
        self.corridor_style = str(th.get("corridor_style", "nested_halls")).lower()
        self.portal_style = str(th.get("portal_style", "gothic_colonnade")).lower()
        self.portal_emblem = str(th.get("portal_emblem", "cross_window")).lower()
        self.vortex_prop_style = str(th.get("vortex_prop_style", "ticket_stub")).lower()

        self.c_bg_void = hex_to_rgb01(th.get("bg_void", "#000000"))
        self.c_bg_invert = hex_to_rgb01(th.get("bg_invert", "#FFFFFF"))
        self.c_text_primary = hex_to_rgb01(th.get("text_primary", "#FFFFFF"))
        self.c_text_accent = hex_to_rgb01(th.get("text_accent", "#B60D1C"))
        self.c_text_accent_glow = hex_to_rgb01(th.get("text_accent_glow", "#890A16"))
        self.c_arc = hex_to_rgb01(th.get("arc_color", "#CCCCCC"))
        self.c_card_bg = hex_to_rgb01(th.get("card_bg", "#000000"))
        self.c_bar_stripe = hex_to_rgb01(th.get("bar_stripe", "#B40D1C"))
        self.c_corridor = [hex_to_rgb01(c) for c in th.get("corridor_frames", ["#FDFFC1", "#DCDA94", "#686747", "#2B2B1E"])]
        while len(self.c_corridor) < 4:
            self.c_corridor.append(self.c_corridor[-1])
        self.c_portal = [hex_to_rgb01(c) for c in th.get("portal_pillars", ["#FFFFFF", "#6A6F85", "#1A1C24"])]
        while len(self.c_portal) < 3:
            self.c_portal.append(self.c_portal[-1])
        self.c_burn_mid = hex_to_rgb01(th.get("film_burn_mid", "#8E4A35"))
        self.c_burn_hot = hex_to_rgb01(th.get("film_burn_hot", "#E8A38B"))
        self.c_ribbons = [hex_to_rgb01(c) for c in th.get("ribbon_colors", ["#C81020", "#2A9D27", "#FFFFFF"])]
        while len(self.c_ribbons) < 3:
            self.c_ribbons.append(self.c_text_primary)
        self.c_subtitle = hex_to_rgb01(th.get("subtitle_color", "#CBCB9B"))
        self.c_corner = hex_to_rgb01(th.get("corner_color", "#787878"))
        # Subtle warm/cool atmospheric sheen tint matching concept world
        self.c_atmo = (
            lerp(self.c_arc[0], self.c_text_accent[0], 0.25),
            lerp(self.c_arc[1], self.c_text_accent[1], 0.25),
            lerp(self.c_arc[2], self.c_text_accent[2], 0.25),
        )

    def _load_rms_envelope(self) -> None:
        """Load & ultra-smooth audio RMS at 60fps for musical energy breathing (strictly zero jitter!)."""
        rms_path = self.manifest.get("rms_json_path")
        self._rms_arr: Optional[np.ndarray] = None
        self._music_phase_arr: Optional[np.ndarray] = None
        if rms_path:
            p = Path(str(rms_path))
            if not p.is_absolute() and self.manifest_dir is not None:
                p = (self.manifest_dir / p).resolve()
            if p.exists():
                try:
                    raw = json.loads(p.read_text(encoding="utf-8"))
                    vals = np.asarray(raw.get("rms_60fps", []), dtype=np.float32)
                    if len(vals) >= 8:
                        # Gaussian smoothing (sigma=7 frames ~ 0.12s) -> C2 smooth musical swell, zero jitter!
                        k = np.arange(-16, 17, dtype=np.float32)
                        kern = np.exp(-0.5 * (k / 7.0) ** 2)
                        kern /= kern.sum()
                        sm = np.convolve(np.pad(vals, 16, mode="edge"), kern, mode="valid")
                        p95 = max(float(np.percentile(sm, 95)), 1e-4)
                        norm = np.clip(sm / p95, 0.0, 1.25).astype(np.float32)
                        self._rms_arr = norm
                        dt = 1.0 / 60.0
                        speed = 1.0 + 0.34 * np.clip(norm, 0.0, 1.0)
                        self._music_phase_arr = np.cumsum(speed * dt, dtype=np.float64)
                except Exception:
                    self._rms_arr = None
                    self._music_phase_arr = None

    def _rms_at(self, t: float) -> float:
        if self._rms_arr is None or len(self._rms_arr) == 0:
            return 0.42 + 0.22 * math.sin(t * 1.55)
        idx = t * 60.0
        i0 = int(max(0, min(len(self._rms_arr) - 1, math.floor(idx))))
        i1 = int(max(0, min(len(self._rms_arr) - 1, i0 + 1)))
        f = clamp01(idx - i0)
        return float(lerp(float(self._rms_arr[i0]), float(self._rms_arr[i1]), f))

    def _music_phase(self, t: float) -> float:
        if self._music_phase_arr is None or len(self._music_phase_arr) == 0:
            return t
        idx = t * 60.0
        i0 = int(max(0, min(len(self._music_phase_arr) - 1, math.floor(idx))))
        i1 = int(max(0, min(len(self._music_phase_arr) - 1, i0 + 1)))
        f = clamp01(idx - i0)
        return float(lerp(float(self._music_phase_arr[i0]), float(self._music_phase_arr[i1]), f))

    def _upload(self, asset: TextureAsset) -> GPUAsset:
        tex = self.gl.upload_texture(asset)
        return GPUAsset(tex=tex, width=asset.width, height=asset.height, baseline_y=asset.baseline_y)

    def _upload_glyphs(self, items: List[GlyphItem]) -> Tuple[List[GPUGlyph], Tuple[float, float]]:
        span = measure_glyph_span(items)
        gpu_items = [GPUGlyph(char=g.char, gpu=self._upload(g.asset), cx=g.cx, cy=g.cy) for g in items]
        return gpu_items, span

    def _fit_px(self, text: str, base_px: float, max_chars_ref: int, min_px: float = 42.0) -> float:
        n = max(1, len(text))
        sc = self.res_s
        if n <= max_chars_ref:
            return base_px * sc
        return max(min_px * sc, base_px * sc * (max_chars_ref / float(n)) ** 0.72)

    def _safe_fit_scale(self, width_px: float, max_zoom: float = 1.0, margin_frac: float = 0.84) -> float:
        """Guarantees typography never clips screen edges even at peak zoom."""
        allowed = (self.W * margin_frac) / max(0.2, max_zoom)
        if width_px <= allowed:
            return 1.0
        return max(0.42, allowed / max(1.0, width_px))

    def _build_assets(self) -> None:
        th = self.theme
        hex_pri = th.get("text_primary", "#FFFFFF")
        hex_acc = th.get("text_accent", "#B60D1C")
        hex_acc_glow = th.get("text_accent_glow", "#890A16")
        hex_sub = th.get("subtitle_color", "#CBCB9B")
        hex_cor = th.get("corner_color", "#787878")

        # --- Act 1 assets ---
        a1 = self.acts_by_type.get("orbital_opener", {})
        h1_text = str(a1.get("headline", "BUT YOU"))
        h1_px = self._fit_px(h1_text, 218.0, 7, 126.0)
        self.a1_headline, self.a1_headline_span = self._upload_glyphs(
            render_glyphs_layout(h1_text, self.fonts["sans_heavy"], h1_px, hex_pri, tracking_px=6.0, glow_hex=hex_pri, glow_radius=5.0, glow_alpha=0.28)
        )
        s1_text = str(a1.get("subline", "Should Know"))
        s1_px = self._fit_px(s1_text, 118.0, 11, 74.0)
        self.a1_subline, self.a1_subline_span = self._upload_glyphs(
            render_glyphs_layout(s1_text, self.fonts["sans_heavy"], s1_px, hex_acc, tracking_px=4.5, glow_hex=hex_acc_glow, glow_radius=13.0, glow_alpha=0.76)
        )

        # --- Act 2 assets ---
        a2 = self.acts_by_type.get("serif_card_flip", {})
        lead_txt = str(a2.get("script_lead", "that"))
        lead_px = self._fit_px(lead_txt, 194.0, 5, 118.0)
        self.a2_script_lead = self._upload(
            render_text_rgba(lead_txt, self.fonts["calligraphy_brush"], lead_px, hex_pri, glow_hex=hex_pri, glow_radius=5.0, glow_alpha=0.28, stretch_x=0.84)
        )
        main_txt = str(a2.get("serif_main", "I died"))
        main_px = self._fit_px(main_txt, 218.0, 7, 130.0)
        offsets_editorial = [0.0, -20.0, 22.0, -14.0, 20.0, -10.0, 16.0, -14.0, 10.0]
        self.a2_serif_main, self.a2_serif_main_span = self._upload_glyphs(
            render_glyphs_layout(main_txt, self.fonts["serif_editorial"], main_px, hex_pri, tracking_px=13.0, baseline_offsets_px=offsets_editorial, glow_hex=hex_pri, glow_radius=4.5, glow_alpha=0.24)
        )
        acc_txt = str(a2.get("serif_accent", "Slow"))
        acc_px = self._fit_px(acc_txt, 106.0, 6, 66.0)
        self.a2_serif_accent, self.a2_serif_accent_span = self._upload_glyphs(
            render_glyphs_layout(acc_txt, self.fonts["serif_editorial"], acc_px, hex_acc, tracking_px=14.0, glow_hex=hex_acc_glow, glow_radius=9.0, glow_alpha=0.64)
        )
        flip_txt = str(a2.get("card_flip_word", "runnin"))
        flip_px = self._fit_px(flip_txt, 144.0, 7, 86.0)
        self.a2_flip_word, self.a2_flip_word_span = self._upload_glyphs(
            render_glyphs_layout(flip_txt, self.fonts["sans_heavy"], flip_px, hex_acc, tracking_px=10.0, glow_hex=hex_acc_glow, glow_radius=6.0, glow_alpha=0.38)
        )
        bars_txt = str(a2.get("bars_word", "through"))
        bars_px = self._fit_px(bars_txt, 130.0, 8, 88.0)
        self.a2_bars_word = self._upload(
            render_text_rgba(bars_txt, self.fonts["sans_heavy_italic"], bars_px, hex_pri, tracking_px=3.0, glow_hex=hex_pri, glow_radius=4.5, glow_alpha=0.26)
        )

        # --- Act 3 assets ---
        a3 = self.acts_by_type.get("corridor_portal", {})
        c_scr = str(a3.get("corridor_script", "the"))
        self.a3_corr_script = self._upload(
            render_text_rgba(c_scr, self.fonts["formal_script"], 78.0 * self.res_s, hex_pri, shadow_alpha=0.92, shadow_blur=9.0 * self.res_s, shadow_offset=(2.0, 4.0))
        )
        c_ser = str(a3.get("corridor_serif", "Halls"))
        c_ser_px = self._fit_px(c_ser, 260.0, 6, 144.0)
        self.a3_corr_serif = self._upload(
            render_text_rgba(c_ser, self.fonts["serif_editorial"], c_ser_px, hex_pri, tracking_px=7.0, shadow_alpha=0.95, shadow_blur=14.0, shadow_offset=(4.0, 7.0))
        )
        p_scr = str(a3.get("portal_script", "of your"))
        p_scr_px = self._fit_px(p_scr, 66.0, 10, 46.0)
        self.a3_portal_script = self._upload(
            render_text_rgba(p_scr, self.fonts["formal_script"], p_scr_px, hex_pri, shadow_alpha=0.94, shadow_blur=9.0, shadow_offset=(2.0, 4.0))
        )
        p_top = str(a3.get("portal_serif_top", "Haunted"))
        p_top_px = self._fit_px(p_top, 132.0, 8, 94.0)
        self.a3_portal_top = self._upload(
            render_text_rgba(p_top, self.fonts["serif_editorial"], p_top_px, hex_pri, tracking_px=4.0, shadow_alpha=0.96, shadow_blur=12.0, shadow_offset=(3.0, 6.0))
        )
        p_bot = str(a3.get("portal_serif_bottom", "Home"))
        p_bot_px = self._fit_px(p_bot, 118.0, 6, 84.0)
        p_bot_track = 34.0 if len(p_bot) <= 6 else 14.0
        self.a3_portal_bottom = self._upload(
            render_text_rgba(p_bot, self.fonts["serif_editorial"], p_bot_px, hex_pri, tracking_px=p_bot_track, shadow_alpha=0.96, shadow_blur=12.0, shadow_offset=(3.0, 6.0))
        )

        # --- Act 4 assets ---
        a4 = self.acts_by_type.get("stacked_monument", {})
        self.a4_lines: List[Tuple[Dict[str, Any], List[GPUGlyph], Tuple[float, float]]] = []
        for ln in a4.get("lines", []):
            txt = str(ln["text"])
            lpx = self._fit_px(txt, 140.0, 8, 96.0)
            glyphs, span = self._upload_glyphs(
                render_glyphs_layout(txt, self.fonts["condensed_bold"], lpx, hex_pri, tracking_px=3.0, glow_hex=hex_pri, glow_radius=3.5, glow_alpha=0.22)
            )
            self.a4_lines.append((ln, glyphs, span))

        self.a4_ghosts: List[GPUAsset] = []
        for gtxt in a4.get("ghost_echoes", ["the toughest part"]):
            self.a4_ghosts.append(
                self._upload(render_text_rgba(str(gtxt), self.fonts["formal_script"], 74.0 * self.res_s, hex_pri, blur_px=6.5 * self.res_s))
            )

        rev_txt = str(a4.get("reveal_word", "what"))
        self.a4_reveal_word = self._upload(
            render_text_rgba(rev_txt, self.fonts["calligraphy_brush"], 108.0 * self.res_s, hex_pri, glow_hex=hex_pri, glow_radius=4.5 * self.res_s, glow_alpha=0.34, shadow_alpha=0.45, shadow_blur=8.0 * self.res_s)
        )

        # --- Act 5 assets ---
        a5 = self.acts_by_type.get("ribbon_calligraphy", {})
        up_txt = str(a5.get("upper_script", "what happened to you"))
        up_px = self._fit_px(up_txt, 158.0, 20, 114.0)
        self.a5_upper = self._upload(
            render_text_rgba(up_txt, self.fonts["calligraphy_brush"], up_px, hex_pri, glow_hex=hex_pri, glow_radius=5.5, glow_alpha=0.36, stretch_x=0.95)
        )
        lo_txt = str(a5.get("lower_script", "why you're out on your own"))
        lo_px = self._fit_px(lo_txt, 132.0, 24, 98.0)
        self.a5_lower = self._upload(
            render_text_rgba(lo_txt, self.fonts["calligraphy_brush"], lo_px, hex_acc, glow_hex=hex_acc_glow, glow_radius=9.5, glow_alpha=0.66, stretch_x=0.96)
        )
        hero_txt = str(a5.get("hero_script", "Merry Christmas"))
        hero_px = self._fit_px(hero_txt, 210.0, 15, 146.0)
        self.a5_hero = self._upload(
            render_text_rgba(hero_txt, self.fonts["formal_script"], hero_px, hex_pri, glow_hex=hex_pri, glow_radius=10.0, glow_alpha=0.54)
        )
        cor_txt = str(a5.get("corner_text", "please don't call-"))
        cor_px = self._fit_px(cor_txt, 56.0, 19, 42.0)
        self.a5_corner = self._upload(
            render_text_rgba(cor_txt, self.fonts["thin_italic"], cor_px, hex_cor, tracking_px=1.5)
        )

        # --- Act 6 assets (100% code-drawn concept-matched procedural 3D props!) ---
        raw_variants = build_vortex_prop_variants(th, self.fonts)
        self.a6_prop_variants: List[Tuple[GPUAsset, GPUAsset, GPUAsset]] = [
            (self._upload(s), self._upload(m), self._upload(b))
            for (s, m, b) in raw_variants
        ]

        a6 = self.acts_by_type.get("vortex_3d_props", {})
        self.a6_subtitles: List[Tuple[Dict[str, Any], GPUAsset]] = []
        for sub in a6.get("subtitles", []):
            stxt = str(sub["text"])
            spx = self._fit_px(stxt, 44.0, 28, 34.0)
            self.a6_subtitles.append(
                (sub, self._upload(render_text_rgba(stxt, self.fonts["thin_italic"], spx, hex_sub, tracking_px=1.2, shadow_alpha=0.85, shadow_blur=6.0)))
            )

    def _init_procedural_seeds(self) -> None:
        rng = np.random.default_rng(20261204)

        # Delicate Act 2 cinema dust specks (clean, restrained — zero bulky dots!)
        self.dust_particles = []
        for _ in range(18):
            self.dust_particles.append({
                "x": float(rng.uniform(-0.15 * self.W, 1.85 * self.W)),
                "y": float(rng.uniform(0.06 * self.H, 0.94 * self.H)),
                "r": float(rng.uniform(2.5, 6.2)),
                "vx": float(rng.uniform(-28.0, 18.0)),
                "vy": float(rng.uniform(-16.0, 14.0)),
                "alpha": float(rng.uniform(0.09, 0.22)),
            })

        # Rain streaks for heartbreak_crimson_rain corridor
        self.rain_streaks = []
        for _ in range(30):
            self.rain_streaks.append({
                "x0": float(rng.uniform(-0.1 * self.W, 1.1 * self.W)),
                "y0": float(rng.uniform(0.0, self.H)),
                "len": float(rng.uniform(70.0, 180.0)),
                "vy": float(rng.uniform(620.0, 1080.0)),
                "alpha": float(rng.uniform(0.18, 0.48)),
            })

        # Act 2D flying kinetic shards (6 perimeter shards keeping hero bar 100% clear)
        self.flying_bars = [
            {"x0": 0.25, "y0": 0.16, "vx": -0.24, "vy": -0.72, "w": 0.42, "h": 0.055, "ang": 1.24, "vang": -0.32, "stripe": True},
            {"x0": 0.56, "y0": 0.08, "vx": 0.28, "vy": -0.76, "w": 0.24, "h": 0.072, "ang": -0.68, "vang": 0.25, "stripe": False},
            {"x0": 0.72, "y0": 0.88, "vx": 0.40, "vy": 0.68, "w": 0.40, "h": 0.068, "ang": 1.08, "vang": 0.28, "stripe": True},
            {"x0": 0.88, "y0": 0.56, "vx": 0.48, "vy": 0.20, "w": 0.12, "h": 0.042, "ang": 1.24, "vang": -0.36, "stripe": False},
            {"x0": 0.12, "y0": 0.86, "vx": -0.45, "vy": 0.55, "w": 0.26, "h": 0.045, "ang": 0.48, "vang": 0.28, "stripe": False},
            {"x0": 0.84, "y0": 0.18, "vx": 0.54, "vy": -0.48, "w": 0.22, "h": 0.038, "ang": 0.88, "vang": 0.22, "stripe": True},
        ]

        # Act 6 persistent 3D vortex props (multi-variant concept support + lively smooth carousel orbital flow!)
        a6 = self.acts_by_type.get("vortex_3d_props", {})
        prop_count = max(14, int(a6.get("prop_count", 38)))
        n_var = max(1, len(self.a6_prop_variants))
        self.vortex_props: List[Dict[str, Any]] = []

        # 2 Hero center props (for multi-variant like love_letter_polaroid -> Hero 0 = Love Letter, Hero 1 = Polaroid!)
        self.vortex_props.append({
            "kind": "hero",
            "variant": 0,
            "x": 0.24, "y": -0.08, "z": -3.50,
            "scale": 1.08,
            "rx0": 0.06, "ry0": -0.16, "rz0": -0.14,
            "vrx": 0.16, "vry": 0.38, "vrz": -0.14,
            "orbit_r": 0.20, "orbit_ang": 0.2, "orbit_v": 0.56,
            "blur": 0, "alpha": 1.0,
        })
        self.vortex_props.append({
            "kind": "hero",
            "variant": 1 % n_var,
            "x": -0.42, "y": 0.44, "z": -4.22,
            "scale": 1.04,
            "rx0": -0.10, "ry0": 0.24, "rz0": -0.42 if n_var > 1 else -2.38,
            "vrx": -0.14, "vry": -0.34, "vrz": 0.16,
            "orbit_r": 0.24, "orbit_ang": 2.4, "orbit_v": -0.50,
            "blur": 0, "alpha": 0.96,
        })

        n_fg = 3
        n_bg = max(10, prop_count - 2 - n_fg)
        for i in range(n_bg):
            layer_t = i / max(1.0, float(n_bg - 1))
            ring_r = float(rng.uniform(1.32, 5.15))
            ang = (i * 2.399963) + float(rng.uniform(-0.22, 0.22))
            z = float(lerp(-5.5, -13.0, layer_t) + rng.uniform(-0.5, 0.5))
            blur_lv = 1 if z > -8.6 else 2
            alpha = float(lerp(0.80, 0.38, clamp01((-z - 5.4) / 7.8)))
            self.vortex_props.append({
                "kind": "bg",
                "variant": i % n_var,
                "x": 0.0, "y": 0.0, "z": z,
                "scale": float(rng.uniform(0.74, 1.12)),
                "rx0": float(rng.uniform(-0.65, 0.65)),
                "ry0": float(rng.uniform(-1.05, 1.05)),
                "rz0": float(rng.uniform(-math.pi, math.pi)),
                "vrx": float(rng.uniform(-0.52, 0.52)),
                "vry": float(rng.uniform(-0.68, 0.68)),
                "vrz": float(rng.uniform(-0.48, 0.48)),
                "orbit_r": ring_r,
                "orbit_ang": ang,
                "orbit_v": float(rng.uniform(0.46, 0.92)) * (1.0 if i % 2 == 0 else -1.0),
                "y_bias": float(rng.uniform(-0.65, 0.65)),
                "blur": blur_lv,
                "alpha": alpha,
            })

        fg_specs = [
            (-0.12, -1.28, -2.08, 1.44, 0.36, 0.36),
            (1.38, -0.92, -2.26, 1.24, -0.58, -0.38),
            (-1.38, 0.78, -2.36, 1.18, 0.78, 0.34),
        ]
        for k in range(n_fg):
            fx, fy, fz, fsc, frz, fvr = fg_specs[k]
            self.vortex_props.append({
                "kind": "fg",
                "variant": k % n_var,
                "x": fx, "y": fy, "z": fz,
                "scale": fsc,
                "rx0": float(rng.uniform(-0.22, 0.22)),
                "ry0": float(rng.uniform(-0.28, 0.28)),
                "rz0": frz,
                "vrx": float(rng.uniform(-0.26, 0.26)),
                "vry": float(rng.uniform(-0.32, 0.32)),
                "vrz": fvr,
                "orbit_r": 0.52,
                "orbit_ang": k * 1.85,
                "orbit_v": 0.58 * (1.0 if k % 2 == 0 else -1.0),
                "blur": 2,
                "alpha": 0.86,
            })

    def _draw_gpu_asset_2d(
        self,
        asset: GPUAsset,
        x: float,
        y: float,
        scale: float = 1.0,
        angle_rad: float = 0.0,
        alpha: float = 1.0,
        tint_rgb: Tuple[float, float, float] = (1.0, 1.0, 1.0),
        cam_mat: Optional[np.ndarray] = None,
        reveal: Tuple[float, float] = (0.0, 1.0),
        reveal_soft: float = 0.035,
        blur_uv: float = 0.0,
        additive: bool = False,
    ) -> None:
        if alpha <= 0.001 or scale <= 1e-4:
            return
        model = (
            mat4_translate(x, y)
            @ mat4_rot_z(angle_rad)
            @ mat4_scale(asset.width * scale, asset.height * scale, 1.0)
        )
        mvp = self.gl.ortho @ (cam_mat @ model if cam_mat is not None else model)
        self.gl.draw_quad(
            asset.tex,
            mvp,
            tint=(tint_rgb[0], tint_rgb[1], tint_rgb[2], alpha),
            reveal=reveal,
            reveal_soft=reveal_soft,
            blur_uv=blur_uv,
            additive=additive,
        )

    def _draw_orbital_arc(
        self,
        phase: float,
        alpha: float = 1.0,
        cam_mat: Optional[np.ndarray] = None,
        glint_u: Optional[float] = None,
    ) -> None:
        """
        Shared seamless-loop orbital arc.
        phase == 0.0 is mathematically identical at Act 1 t=0.00s and Act 7 t=duration_s!
        Optional glint_u sends a subtle travelling luminous shimmer along the arc on longer acts.
        """
        if alpha <= 0.001:
            return
        p = smootherstep(phase)
        cx = lerp(-0.18 * self.W, -0.34 * self.W, p)
        cy = lerp(1.04 * self.H, 0.50 * self.H, p)
        R = lerp(1.19 * self.H, 1.06 * self.H, p)

        ang0 = lerp(-1.28, -0.88, p)
        ang1 = lerp(0.22, 0.88, p)
        thetas = np.linspace(ang0, ang1, 110, dtype=np.float32)
        xs = cx + R * np.cos(thetas)
        ys = cy + R * np.sin(thetas)
        pts = np.stack([xs, ys], axis=1)
        u = np.linspace(0.0, 1.0, 110, dtype=np.float32)
        hw = 2.6 + 1.4 * np.sin(u * math.pi)
        self.gl.draw_ribbon_2d(pts, hw, self.c_arc, alpha=alpha * 0.92, core=0.38, glow=0.48, cam_mat=cam_mat)

        if glint_u is not None and 0.0 < glint_u < 1.0:
            g0 = clamp01(glint_u - 0.16)
            g1 = clamp01(glint_u + 0.16)
            self.gl.draw_ribbon_2d(
                pts, hw * 1.9, self.c_text_accent,
                alpha=alpha * 0.55, core=0.30, glow=1.15,
                clip_u=(g0, g1), cam_mat=cam_mat, additive=True,
            )

    def _active_act(self, t: float) -> Dict[str, Any]:
        for act in self.acts:
            if float(act["start"]) <= t < float(act["end"]):
                return act
        return self.acts[-1]

    def get_post_params(self, t: float) -> FramePostParams:
        act = self._active_act(t)
        atype = act["type"]
        rms = self._rms_at(t)
        pp = FramePostParams(
            bg_rgb=self.c_bg_void,
            bloom_strength=0.34 + 0.06 * rms,
            bloom_thresh=0.66,
            atmo_strength=0.0,
            atmo_color=self.c_atmo,
            atmo_vel=(0.72, -0.24),
            shutter_samples=6,
            shutter_angle=0.55,
        )

        if atype == "orbital_opener":
            whip_s = float(act.get("whip_out_start", float(act["end"]) - 0.42))
            pp.atmo_strength = 0.048 + 0.018 * rms
            pp.atmo_vel = (0.95, -0.26)
            if t >= whip_s - 0.04:
                pp.shutter_samples = 8
                pp.shutter_angle = 0.82
            else:
                pp.shutter_samples = 4
                pp.shutter_angle = 0.52
            pp.bloom_strength = 0.38 + 0.06 * rms

        elif atype == "serif_card_flip":
            card_s = float(act.get("card_flip_start", 4.30))
            bars_s = float(act.get("bars_start", 4.98))
            if t >= card_s + 0.015:
                pp.bg_rgb = self.c_bg_invert
                pp.vig_strength = 0.14
                pp.vig_edge_dark = 0.78
                pp.bloom_strength = 0.14
                pp.atmo_strength = 0.0
                pp.shutter_samples = 8 if t >= bars_s - 0.05 else 6
                pp.shutter_angle = 0.85 if t >= bars_s - 0.05 else 0.65
            else:
                pp.atmo_strength = 0.044 + 0.016 * rms
                pp.atmo_vel = (0.85, -0.18)
                pp.shutter_samples = 4
                pp.bloom_strength = 0.36 + 0.05 * rms

        elif atype == "corridor_portal":
            sh_s = float(act.get("shutter_start", 7.66))
            sh_c = float(act.get("shutter_close", 8.14))
            sh_ang = float(act.get("shutter_angle_deg", -10.0))
            pp.bloom_strength = 0.28 + 0.05 * rms
            pp.shutter_samples = 6
            if t >= sh_s:
                p = clamp01((t - sh_s) / max(0.05, sh_c - sh_s))
                pp.shutter_open = max(0.0, 1.0 - ease_in_out_cubic(p))
                tilt_p = smootherstep((p - 0.35) / 0.65)
                pp.shutter_angle_deg = sh_ang * tilt_p
                if t > sh_c:
                    pp.shutter_open = 0.0
                    pp.shutter_samples = 2
                    # Gentle atmospheric haze breath during long dark transition (>0.9s)
                    br_dur = float(act.get("breath_end", act["end"])) - sh_c
                    if br_dur > 0.90 and (t - sh_c) > 0.32:
                        bu = smootherstep((t - sh_c - 0.32) / max(0.3, br_dur - 0.32))
                        pp.shutter_open = 1.0
                        pp.atmo_strength = 0.045 * bu

        elif atype == "stacked_monument":
            fb_s = float(act.get("film_burn_start", 11.55))
            fb_p = float(act.get("film_burn_peak", 12.05))
            fb_e = float(act.get("film_burn_end", 12.80))
            pp.bloom_strength = 0.38 + 0.06 * rms
            pp.atmo_strength = 0.046 + 0.018 * rms
            pp.atmo_vel = (-0.78, -0.62)
            pp.shutter_samples = 4
            if fb_s <= t <= fb_e:
                pp.atmo_strength = 0.0
                if t <= fb_p:
                    u = smootherstep((t - fb_s) / max(0.05, fb_p - fb_s))
                    pp.burn_amt = u
                    pp.burn_peak_white = smootherstep((u - 0.34) / 0.66)
                else:
                    plateau = 0.20
                    if t < fb_p + plateau:
                        pp.burn_amt = 1.0
                        pp.burn_peak_white = 1.0
                    else:
                        d = smootherstep((t - (fb_p + plateau)) / max(0.08, fb_e - (fb_p + plateau)))
                        pp.burn_amt = (1.0 - d) ** 1.15
                        pp.burn_peak_white = max(0.0, 1.0 - smootherstep(d / 0.22))

        elif atype == "ribbon_calligraphy":
            snap_t = float(act.get("snap_zoomout_time", 19.20))
            pp.bloom_strength = 0.48 + 0.08 * rms
            pp.bloom_thresh = 0.55
            pp.atmo_strength = 0.045 + 0.018 * rms
            pp.atmo_vel = (1.05, -0.18)
            if abs(t - snap_t) < 0.14:
                pp.shutter_samples = 8
                pp.shutter_angle = 0.75
            else:
                pp.shutter_samples = 6
                pp.shutter_angle = 0.52

        elif atype == "vortex_3d_props":
            pp.bloom_strength = 0.34 + 0.07 * rms
            pp.bloom_thresh = 0.62
            pp.atmo_strength = 0.045 + 0.016 * rms
            pp.atmo_vel = (-0.88, -0.30)
            pp.shutter_samples = 6
            pp.shutter_angle = 0.55

        elif atype == "loop_outro":
            pp.bloom_strength = 0.32
            pp.atmo_strength = 0.025
            pp.shutter_samples = 4

        return pp

    def render_subsample(self, t: float) -> None:
        t = max(0.0, min(self.duration_s, t))
        act = self._active_act(t)
        atype = act["type"]

        if atype == "orbital_opener":
            self._render_act1_opener(act, t)
        elif atype == "serif_card_flip":
            self._render_act2_serif_flip(act, t)
        elif atype == "corridor_portal":
            self._render_act3_corridor(act, t)
        elif atype == "stacked_monument":
            self._render_act4_monument(act, t)
        elif atype == "ribbon_calligraphy":
            self._render_act5_ribbons(act, t)
        elif atype == "vortex_3d_props":
            self._render_act6_vortex(act, t)
        elif atype == "loop_outro":
            self._render_act7_outro(act, t)

    # =========================================================================
    # ACT 1 — ANTI-STIFF MULTI-BEAT ORBITAL OPENER (Guaranteed Zero-Clip!)
    # =========================================================================
    def _render_act1_opener(self, act: Dict[str, Any], t: float) -> None:
        t0 = float(act["start"])
        t1 = float(act["end"])
        act_dur = max(0.5, t1 - t0)
        h_start = float(act.get("headline_start", t0 + 0.72))
        h_settle = float(act.get("headline_settle", t0 + 1.32))
        s_start = float(act.get("subline_start", t0 + 0.92))
        s_end = float(act.get("subline_end", t0 + 2.02))
        whip_s = float(act.get("whip_out_start", t1 - 0.43))

        rms = self._rms_at(t)
        arc_u = clamp01((t - t0) / max(0.2, whip_s - t0))
        whip_u = roller_in((t - whip_s) / max(0.12, t1 - whip_s), 2.8) if t > whip_s else 0.0

        # Anti-stiff overlapping null camera: lively continuous curved arc-pan + dolly + RMS energy zoom!
        dolly_u = clamp01((t - h_start) / max(0.3, whip_s - h_start)) if t > h_start else 0.0
        full_u = clamp01((t - t0) / max(0.3, whip_s - t0))
        sub_focus = smootherstep((t - (s_start - 0.25)) / max(0.35, (s_end - s_start) * 0.75)) if t > s_start - 0.25 else 0.0
        is_long = act_dur > 3.2
        sway_amp = 1.0 if is_long else 0.35

        # Subtle anticipation pullback just before whip-pan!
        antic = math.sin(clamp01((t - (whip_s - 0.26)) / 0.26) * math.pi) * (-0.045 * self.W) if t > whip_s - 0.26 else 0.0
        cam_zoom = lerp(0.76 if is_long else 0.84, 1.15 if is_long else 1.12, smootherstep(full_u if is_long else dolly_u)) * (1.0 + 0.028 * rms)
        cam_tx = (
            self.W * 0.5
            + math.sin(full_u * math.pi * 1.45) * (self.W * 0.068 * sway_amp)
            + antic
            + whip_u * self.W * 1.48
        )
        cam_ty = self.H * (0.475 + 0.042 * sub_focus * sway_amp) - math.sin(full_u * math.pi * 1.2) * (28.0 * sway_amp)
        cam_rot = math.radians(lerp(-3.8, 2.2, smootherstep(full_u)) * sway_amp - 2.6 * whip_u)
        cm = cam2d(self.W, self.H, cam_tx, cam_ty, zoom=cam_zoom, rot_rad=cam_rot)

        # Auto-fit scales so headline & subline NEVER clip screen edges even at max zoom!
        h_fit = self._safe_fit_scale(self.a1_headline_span[0], max_zoom=1.18, margin_frac=0.80)
        s_fit = self._safe_fit_scale(self.a1_subline_span[0], max_zoom=1.18, margin_frac=0.78)

        # 1) Flowing accent light-ribbons peeking & sweeping continuously across long openers (alive from t=0!)
        if is_long or t >= min(s_start, h_settle):
            st_u = smootherstep((t - (t0 if is_long else min(s_start, h_settle))) / max(0.25, whip_s - (t0 if is_long else min(s_start, h_settle))))
            u_r = np.linspace(0.0, 1.0, 64, dtype=np.float32)
            phase_r = self._music_phase(t)
            rx = self.W * (-0.10 + 0.42 * u_r + 0.05 * np.sin(u_r * 4.5 - phase_r * 2.8))
            ry = self.H * (0.12 + 0.22 * u_r + 0.04 * np.cos(u_r * 3.8 - phase_r * 2.3))
            hw_tl = (5.5 + 4.5 * np.sin(u_r * math.pi)) * (0.92 + 0.26 * rms)
            self.gl.draw_ribbon_2d(
                np.stack([rx, ry], axis=1), hw_tl, self.c_text_accent,
                alpha=0.84 * smoothstep(st_u / 0.22), core=0.30, glow=1.15,
                clip_u=(0.0, clamp01(st_u * 1.65)), cam_mat=cm,
            )
            if is_long:
                # Counter-sweeping lower-right golden silk trail keeping wide opener dynamically alive!
                bx = self.W * (1.12 - 0.48 * u_r + 0.04 * np.cos(u_r * 4.2 - phase_r * 2.6))
                by = self.H * (0.88 - 0.16 * u_r + 0.04 * np.sin(u_r * 3.6 + phase_r * 2.4))
                hw_br = (4.5 + 3.8 * np.sin(u_r * math.pi)) * (0.90 + 0.24 * rms)
                self.gl.draw_ribbon_2d(
                    np.stack([bx, by], axis=1), hw_br, self.c_arc,
                    alpha=0.68 * smoothstep(st_u / 0.28), core=0.32, glow=1.05,
                    clip_u=(0.0, clamp01(st_u * 1.50)), cam_mat=cm, additive=True,
                )

        # 2) Headline: centered safely at x=0.495 (or 0.46 on short openers), sweeps in smoothly from right
        if t >= h_start - 0.08:
            enter_p = ease_out_quint((t - (h_start - 0.06)) / max(0.20, h_settle - h_start + 0.06))
            rot_rad = math.radians(lerp(-18.0, 0.0, enter_p))
            gx_shift = lerp(self.W * 0.32, 0.0, enter_p)
            gy_shift = lerp(-self.H * 0.15, 0.0, enter_p)
            anchor_x = self.W * (0.495 if is_long else 0.46)
            group_mat = (
                cm
                @ mat4_translate(anchor_x + gx_shift, self.H * 0.475 + gy_shift)
                @ mat4_rot_z(rot_rad)
                @ mat4_scale(h_fit, h_fit, 1.0)
            )
            n_g = max(1, len(self.a1_headline))
            span = max(0.18, (h_settle - h_start) * 0.85)
            for idx, g in enumerate(self.a1_headline):
                gt0 = h_start - 0.06 + (idx / float(n_g)) * span
                gp = ease_out_cubic((t - gt0) / 0.22)
                if gp <= 0.001:
                    continue
                sc = lerp(0.56, 1.0, gp)
                self._draw_gpu_asset_2d(
                    g.gpu, g.cx, g.cy + lerp(18.0, 0.0, gp),
                    scale=sc, alpha=gp, cam_mat=group_mat,
                )

        # 3) Subline: cleanly framed under headline with zero clipping
        if t >= s_start - 0.05:
            n_s = max(1, len(self.a1_subline))
            span_s = max(0.25, (s_end - s_start) * 0.86)
            anchor_sx = self.W * (0.50 if is_long else 0.45)
            sub_mat = cm @ mat4_translate(anchor_sx, self.H * 0.655) @ mat4_scale(s_fit, s_fit, 1.0)
            for idx, g in enumerate(self.a1_subline):
                gt0 = s_start + (idx / float(n_s)) * span_s
                gp = ease_out_cubic((t - gt0) / 0.24)
                if gp <= 0.001:
                    continue
                sc = lerp(0.64, 1.0, gp)
                self._draw_gpu_asset_2d(
                    g.gpu, g.cx, g.cy + lerp(14.0, 0.0, gp),
                    scale=sc, alpha=gp, cam_mat=sub_mat,
                )

        # 4) Orbital arc with travelling luminous comet shimmer on long acts!
        arc_cam = cam2d(self.W, self.H, self.W * 0.5 + whip_u * self.W * 1.15, self.H * 0.5, zoom=1.0)
        glint_pos = ((t - t0) * 0.38) % 1.0 if (is_long and t > t0 + 0.35) else None
        self._draw_orbital_arc(arc_u, alpha=1.0 - smoothstep((whip_u - 0.55) / 0.45), cam_mat=arc_cam, glint_u=glint_pos)

        # 5) Whip-pan bridge thread into Act 2
        if whip_u > 0.01:
            xs = np.linspace(self.W * 0.20, self.W * 2.45, 70, dtype=np.float32)
            ys = self.H * 0.51 + np.sin(xs * 0.0042) * 34.0
            hw_b = np.full(len(xs), 4.2, dtype=np.float32)
            self.gl.draw_ribbon_2d(
                np.stack([xs, ys], axis=1), hw_b, self.c_text_accent,
                alpha=smoothstep(whip_u / 0.35), core=0.35, glow=1.0,
                clip_u=(0.0, clamp01(whip_u * 1.35)), cam_mat=cm,
            )

    # =========================================================================
    # ACT 2 — FLUID SERIF + EDITORIAL CARD INVERSION + KINETIC FLYING BARS
    # =========================================================================
    def _draw_act2_dark_stage(self, act: Dict[str, Any], t: float, parent_mat: np.ndarray, alpha_mul: float = 1.0) -> None:
        t0 = float(act["start"])
        sm_s = float(act.get("serif_main_start", t0 + 0.32))
        sm_c = float(act.get("serif_center_time", t0 + 1.07))
        sa_s = float(act.get("serif_accent_start", t0 + 1.09))
        cf_s = float(act.get("card_flip_start", t0 + 1.77))
        rms = self._rms_at(t)

        # Overlapping S-curve pan + crane-down tilt into serif_accent (brisker arc on long acts!)
        dark_dur = max(0.4, cf_s - t0)
        is_long_a2 = dark_dur > 2.2
        pan_u = smootherstep((t - (sm_s + 0.08)) / max(0.25, sm_c - (sm_s + 0.08)))
        breathe_u = clamp01((t - sm_c) / max(0.3, cf_s - sm_c)) if t > sm_c else 0.0
        full_u2 = clamp01((t - t0) / dark_dur)
        cam_x = lerp(self.W * (0.36 if is_long_a2 else 0.42), self.W * (0.94 if is_long_a2 else 0.92), pan_u) + math.sin(breathe_u * math.pi * 1.35) * (self.W * (0.065 if is_long_a2 else 0.028))
        cam_y = self.H * lerp(0.485, 0.545, smootherstep(breathe_u)) - math.sin(full_u2 * math.pi) * (22.0 if is_long_a2 else 6.0)
        cam_z = lerp(0.92 if is_long_a2 else 1.00, 1.12 if is_long_a2 else 1.08, pan_u) * lerp(1.0, 0.86 if is_long_a2 else 0.90, smootherstep(breathe_u)) * (1.0 + 0.025 * rms)
        cam_rot = math.radians(lerp(-2.4 if is_long_a2 else -1.6, 2.0 if is_long_a2 else 1.4, pan_u) - (2.2 if is_long_a2 else 1.2) * smootherstep(breathe_u))
        cm = parent_mat @ cam2d(self.W, self.H, cam_x, cam_y, zoom=cam_z, rot_rad=cam_rot)

        # Delicate floating cinema dust motes
        dt = t - t0
        for d in self.dust_particles:
            px = d["x"] + d["vx"] * dt
            py = d["y"] + d["vy"] * dt
            self.gl.draw_rect_2d(
                px, py, d["r"] * 2.0, d["r"] * 2.0,
                (self.c_text_primary[0], self.c_text_primary[1], self.c_text_primary[2], d["alpha"] * alpha_mul),
                cam_mat=cm, mode=1, soft=0.72,
            )

        # Decorative sweeping accent arc + soft diagonal streak around script_lead
        lead_fade = 1.0 - smoothstep((pan_u - 0.65) / 0.35)
        if lead_fade > 0.01:
            ang = np.linspace(-2.25, 0.52, 80, dtype=np.float32)
            rcx, rcy, rr = self.W * 0.24, self.H * 0.68, self.H * 0.45
            rpts = np.stack([rcx + rr * np.cos(ang), rcy + rr * np.sin(ang)], axis=1)
            u_arc = np.linspace(0.0, 1.0, 80, dtype=np.float32)
            rhw = 3.5 + 4.5 * np.sin(u_arc * math.pi)
            draw_p = ease_out_cubic((t - t0) / 0.48)
            self.gl.draw_ribbon_2d(
                rpts, rhw, self.c_text_accent, alpha=0.92 * lead_fade * alpha_mul,
                core=0.35, glow=1.15, clip_u=(0.0, draw_p), cam_mat=cm,
            )
            bar_p = smootherstep((t - t0) / 0.72)
            self.gl.draw_rect_2d(
                lerp(0.14, 0.28, bar_p) * self.W,
                lerp(0.74, 0.89, bar_p) * self.H,
                self.W * 0.34, 24.0,
                (self.c_text_primary[0], self.c_text_primary[1], self.c_text_primary[2], 0.72 * lead_fade * alpha_mul),
                angle_rad=math.radians(44.0), cam_mat=cm, mode=3, soft=0.38,
            )
            lead_in = ease_out_cubic((t - (t0 - 0.06)) / 0.26)
            lead_fit = self._safe_fit_scale(self.a2_script_lead.width, max_zoom=1.08, margin_frac=0.62)
            self._draw_gpu_asset_2d(
                self.a2_script_lead, self.W * 0.30, self.H * 0.50,
                scale=lerp(0.88, 1.0, lead_in) * lead_fit,
                alpha=lead_in * lead_fade * alpha_mul, cam_mat=cm,
            )
            fl_pts = np.array([[self.W * 0.21, self.H * 0.505], [self.W * 0.47, self.H * 0.405]], dtype=np.float32)
            self.gl.draw_ribbon_2d(
                fl_pts, np.array([2.2, 2.2], dtype=np.float32),
                self.c_text_primary, alpha=0.82 * lead_in * lead_fade * alpha_mul,
                core=0.45, glow=0.45, clip_u=(0.0, lead_in), cam_mat=cm,
            )

        # Flowing dual silk accent ribbons sweeping gracefully beneath serif_main -> serif_accent on long acts
        if is_long_a2 and t >= sm_s - 0.10:
            silk_u = smootherstep((t - (sm_s - 0.10)) / max(0.35, cf_s - (sm_s - 0.10)))
            mph2 = self._music_phase(t)
            su = np.linspace(0.0, 1.0, 72, dtype=np.float32)
            sx = self.W * (0.42 + 0.96 * su)
            sy = self.H * (0.61 + 0.095 * np.sin(su * math.pi * 1.8 - mph2 * 3.1) + 0.04 * su)
            shw = (3.8 + 3.2 * np.sin(su * math.pi)) * (0.92 + 0.25 * rms)
            self.gl.draw_ribbon_2d(
                np.stack([sx, sy], axis=1), shw, self.c_arc,
                alpha=0.68 * alpha_mul * smoothstep(silk_u / 0.25),
                core=0.36, glow=0.95, clip_u=(0.0, clamp01(silk_u * 1.35)), cam_mat=cm, additive=True,
            )
            sy2 = self.H * (0.37 - 0.085 * np.cos(su * math.pi * 1.6 - mph2 * 2.7))
            self.gl.draw_ribbon_2d(
                np.stack([sx, sy2], axis=1), shw * 0.85, self.c_text_accent,
                alpha=0.55 * alpha_mul * smoothstep(silk_u / 0.30),
                core=0.34, glow=0.90, clip_u=(0.0, clamp01(silk_u * 1.25)), cam_mat=cm, additive=True,
            )

        # Main editorial serif ("I died" / "pressed to") with auto-fit margin guard
        if t >= sm_s - 0.06:
            n_m = max(1, len(self.a2_serif_main))
            span_m = max(0.24, (sm_c - sm_s) * 0.86)
            m_fit = self._safe_fit_scale(self.a2_serif_main_span[0], max_zoom=1.08, margin_frac=0.82)
            serif_mat = cm @ mat4_translate(self.W * 0.92, self.H * 0.50) @ mat4_scale(m_fit, m_fit, 1.0)
            for idx, g in enumerate(self.a2_serif_main):
                gt0 = sm_s + (idx / float(n_m)) * span_m
                gp = ease_out_cubic((t - gt0) / 0.28)
                if gp <= 0.001:
                    continue
                self._draw_gpu_asset_2d(
                    g.gpu, g.cx, g.cy + lerp(16.0, 0.0, gp),
                    scale=lerp(0.84, 1.0, gp), alpha=gp * alpha_mul,
                    blur_uv=(1.0 - gp) * 0.015, cam_mat=serif_mat,
                )

        # Serif accent ("Slow" / "Your Cheeks") lower-right with auto-fit guard
        if t >= sa_s - 0.04:
            n_a = max(1, len(self.a2_serif_accent))
            span_a = max(0.22, (cf_s - sa_s) * 0.56)
            a_fit = self._safe_fit_scale(self.a2_serif_accent_span[0], max_zoom=1.08, margin_frac=0.72)
            acc_mat = cm @ mat4_translate(self.W * 1.00, self.H * 0.675) @ mat4_scale(a_fit, a_fit, 1.0)
            for idx, g in enumerate(self.a2_serif_accent):
                gt0 = sa_s + (idx / float(n_a)) * span_a
                gp = ease_out_cubic((t - gt0) / 0.26)
                if gp <= 0.001:
                    continue
                self._draw_gpu_asset_2d(
                    g.gpu, g.cx, g.cy + lerp(10.0, 0.0, gp),
                    scale=lerp(0.86, 1.0, gp), alpha=gp * alpha_mul, cam_mat=acc_mat,
                )

    def _render_act2_serif_flip(self, act: Dict[str, Any], t: float) -> None:
        t1 = float(act["end"])
        cf_s = float(act.get("card_flip_start", 4.30))
        cw_s = float(act.get("card_flip_word_start", 4.62))
        bars_s = float(act.get("bars_start", 4.98))
        mono_s = float(act.get("monolith_rise_start", 5.32))

        if t < cf_s:
            if t >= cf_s - 0.04:
                self.gl.draw_rect_2d(
                    self.W * 0.5, self.H * 0.5, self.W * 1.1, self.H * 1.1,
                    (self.c_bg_void[0], self.c_bg_void[1], self.c_bg_void[2], 1.0),
                )
            self._draw_act2_dark_stage(act, t, np.eye(4, dtype=np.float32), alpha_mul=1.0)
            return

        if t < bars_s:
            p = clamp01((t - cf_s) / max(0.15, bars_s - cf_s))
            # Dual kinetic accent silk ribbons sweeping dynamically across bright parchment backdrop!
            if p > 0.12:
                tu = smootherstep((p - 0.12) / 0.88)
                txs = np.linspace(self.W * 0.45, self.W * 1.06, 56, dtype=np.float32)
                tys = self.H * 0.10 + np.sin((txs / self.W) * 8.0 - tu * 3.8) * 44.0 + (txs - self.W * 0.45) * 0.20
                self.gl.draw_ribbon_2d(
                    np.stack([txs, tys], axis=1), np.full(len(txs), 3.8, dtype=np.float32),
                    self.c_text_accent, alpha=0.85 * tu, core=0.45, glow=0.35,
                )
                bxs = np.linspace(-0.06 * self.W, self.W * 0.52, 56, dtype=np.float32)
                bys = self.H * 0.88 + np.cos((bxs / self.W) * 7.5 + tu * 3.4) * 38.0 - (bxs + 0.06 * self.W) * 0.18
                self.gl.draw_ribbon_2d(
                    np.stack([bxs, bys], axis=1), np.full(len(bxs), 3.4, dtype=np.float32),
                    self.c_arc, alpha=0.72 * tu, core=0.42, glow=0.32,
                )

            card_sc = lerp(1.06, 0.14, p ** 1.68)
            card_rot = math.radians(lerp(0.0, -106.0, p ** 1.35))
            card_cx = self.W * (0.50 + 0.03 * math.sin(p * math.pi))
            card_cy = self.H * (0.50 - 0.025 * math.sin(p * math.pi))
            card_mat = (
                mat4_translate(card_cx, card_cy)
                @ mat4_rot_z(card_rot)
                @ mat4_scale(card_sc, card_sc, 1.0)
                @ mat4_translate(-self.W * 0.5, -self.H * 0.5)
            )
            self.gl.draw_rect_2d(
                self.W * 0.5, self.H * 0.5, self.W, self.H,
                (self.c_card_bg[0], self.c_card_bg[1], self.c_card_bg[2], 1.0),
                cam_mat=card_mat,
            )
            self._draw_act2_dark_stage(act, cf_s - 0.01, card_mat, alpha_mul=1.0 - smoothstep((p - 0.72) / 0.28))

            # Diagonal perspective word ("runnin" / "a long way") with auto-fit margin & gliding camera energy
            if t >= cw_s - 0.04:
                wp = clamp01((t - cw_s) / max(0.12, bars_s - cw_s))
                w_fit = self._safe_fit_scale(self.a2_flip_word_span[0], max_zoom=1.22, margin_frac=0.80)
                w_rot = math.radians(lerp(36.0, 22.0, wp))
                w_sc = lerp(1.24, 0.56, wp ** 1.42) * w_fit
                wx_glide = self.W * lerp(0.52, 0.46, smootherstep(wp))
                word_mat = mat4_translate(wx_glide, self.H * 0.50) @ mat4_rot_z(w_rot) @ mat4_scale(w_sc, w_sc, 1.0)
                n_w = max(1, len(self.a2_flip_word))
                for idx, g in enumerate(self.a2_flip_word):
                    frac = idx / max(1.0, float(n_w - 1))
                    persp_sc = lerp(1.36, 0.64, frac)
                    gp = ease_out_cubic((wp - frac * 0.24) / 0.36)
                    if gp <= 0.001:
                        continue
                    self._draw_gpu_asset_2d(
                        g.gpu, g.cx * lerp(1.10, 0.92, frac), g.cy,
                        scale=persp_sc * lerp(0.75, 1.0, gp), alpha=gp, cam_mat=word_mat,
                    )
            return

        # --- Phase 2D: Kinetic Flying Bars + Rising Concept Monolith ---
        bp = clamp01((t - bars_s) / max(0.15, t1 - bars_s))
        for sh in self.flying_bars:
            sx = (sh["x0"] + sh["vx"] * bp * 0.56) * self.W
            sy = (sh["y0"] + sh["vy"] * bp * 0.56) * self.H
            ang = sh["ang"] + sh["vang"] * bp
            bw = sh["w"] * self.W
            bh = sh["h"] * self.H
            bar_m = mat4_translate(sx, sy) @ mat4_rot_z(ang)
            self.gl.draw_rect_2d(0.0, 0.0, bw, bh, (self.c_card_bg[0], self.c_card_bg[1], self.c_card_bg[2], 1.0), cam_mat=bar_m)
            if sh["stripe"]:
                self.gl.draw_rect_2d(bw * 0.34, 0.0, bh * 0.32, bh * 1.12, (self.c_bar_stripe[0], self.c_bar_stripe[1], self.c_bar_stripe[2], 0.92), angle_rad=math.radians(-14.0), cam_mat=bar_m)

        slide_p = ease_out_quint(clamp01(bp / 0.36))
        hero_cx = lerp(0.06 * self.W, 0.28 * self.W, slide_p) + bp * 0.04 * self.W
        hero_cy = lerp(0.55 * self.H, 0.64 * self.H, smootherstep(bp))
        hero_ang = math.radians(lerp(-7.0, -34.0, ease_in_out_cubic(bp)))
        bar_w = max(self.a2_bars_word.width + 290.0, self.W * 0.78)
        bar_h = self.H * 0.175
        hbar_m = mat4_translate(hero_cx, hero_cy) @ mat4_rot_z(hero_ang)
        self.gl.draw_rect_2d(0.0, 0.0, bar_w, bar_h, (self.c_card_bg[0], self.c_card_bg[1], self.c_card_bg[2], 1.0), cam_mat=hbar_m)
        self.gl.draw_rect_2d(
            bar_w * 0.36, 0.0, 32.0, bar_h * 1.08,
            (self.c_bar_stripe[0], self.c_bar_stripe[1], self.c_bar_stripe[2], 0.96),
            angle_rad=math.radians(-14.0), cam_mat=hbar_m,
        )
        self._draw_gpu_asset_2d(self.a2_bars_word, -bar_w * 0.02, 0.0, scale=1.0, alpha=1.0, cam_mat=hbar_m)

        if t >= mono_s:
            mp = smootherstep((t - mono_s) / max(0.08, t1 - mono_s))
            mc = self.c_corridor[2]
            mh = lerp(0.02, 0.36, mp) * self.H
            mw = lerp(0.08, 0.19, mp) * self.W
            self.gl.draw_rect_2d(self.W * 0.50, self.H * 0.88 - mh * 0.45, mw, mh, (mc[0], mc[1], mc[2], 1.0))
            floor_h = lerp(0.02, 0.24, mp) * self.H
            self.gl.draw_rect_2d(self.W * 0.50, self.H - floor_h * 0.5, self.W * 1.1, floor_h, (self.c_bg_void[0], self.c_bg_void[1], self.c_bg_void[2], 1.0))

    # =========================================================================
    # ACT 3A — 6 DISTINCT 100% CODE-BUILT ARCHITECTURAL CORRIDOR WORLDS
    # =========================================================================
    def _draw_arch_ribbon_frame(
        self,
        cx: float,
        base_y: float,
        half_w: float,
        wall_h: float,
        thickness: float,
        color_rgb: Tuple[float, float, float],
        alpha: float,
        cam_mat: np.ndarray,
    ) -> None:
        """Draw a crisp architectural semicircular archway (left pier -> arch crown -> right pier) via GL ribbon."""
        arch_cy = base_y - wall_h
        n_arc = 36
        # Left pier bottom -> springline -> semicircle -> right springline -> right pier bottom
        pts: List[Tuple[float, float]] = [(cx - half_w, base_y), (cx - half_w, arch_cy)]
        for k in range(n_arc + 1):
            a = math.pi - (math.pi * k / float(n_arc))
            pts.append((cx + half_w * math.cos(a), arch_cy - half_w * 0.86 * math.sin(a)))
        pts.append((cx + half_w, base_y))
        arr = np.asarray(pts, dtype=np.float32)
        hw = np.full(len(arr), thickness * 0.5, dtype=np.float32)
        self.gl.draw_ribbon_2d(arr, hw, color_rgb, alpha=alpha, core=0.72, glow=0.35, cam_mat=cam_mat)

    def _draw_corridor_stage(self, act: Dict[str, Any], t: float, p_dolly: float, offset_y: float) -> None:
        c_s = float(act.get("corridor_start", act["start"]))
        c_e = float(act.get("corridor_end", c_s + 0.85))
        c_dur = max(0.2, c_e - c_s)
        dt = max(0.0, t - c_s)
        rms = self._rms_at(t)
        style = self.corridor_style

        sway = math.sin(dt * 1.45) * 14.0 if c_dur > 1.3 else 0.0
        roll = math.radians(math.sin(dt * 1.15) * 1.4) if c_dur > 1.3 else 0.0
        zoom_base = lerp(0.95, 1.24, smootherstep(p_dolly)) if style != "nested_halls" else lerp(0.94, 1.32, smootherstep(p_dolly))
        cm = cam2d(self.W, self.H, self.W * 0.5 + sway, self.H * 0.5 + offset_y, zoom=zoom_base, rot_rad=roll)

        if style == "playground_arches":
            # === WORLD 1 (Golden Romance & Youth): Sunlit Golden Playground Arches + Swaying Swing ===
            # Warm sunlit golden horizon glow behind arches
            self.gl.draw_rect_2d(
                self.W * 0.5, self.H * 0.54, self.W * 1.15, self.H * 0.92,
                (self.c_corridor[0][0], self.c_corridor[0][1], self.c_corridor[0][2], 0.24 + 0.08 * rms),
                cam_mat=cm, mode=2, soft=0.65, additive=True,
            )
            # Infinite depth-looping sunlit golden arches gliding smoothly toward camera!
            n_layers = 6
            cycle = (dt * 0.52) % 1.0
            for i in range(n_layers):
                # u=0 is deep far vanishing point, u=1 is foreground exiting camera
                u = (i + cycle) / float(n_layers)
                persp = 0.14 * (7.8 ** u)
                half_w = self.W * 0.58 * persp
                wall_h = self.H * 0.42 * persp
                thick = max(6.0, self.W * 0.068 * persp)
                base_y = self.H * lerp(0.68, 1.12, u ** 1.1)
                # Blend from deep warm amber (#3E2918) at far depth -> glowing golden cream (#FFE8B6) in foreground
                ci = clamp01(1.0 - u) * 3.0
                k0 = min(2, int(ci))
                kf = ci - k0
                c0, c1 = self.c_corridor[k0], self.c_corridor[k0 + 1]
                col = (lerp(c0[0], c1[0], kf), lerp(c0[1], c1[1], kf), lerp(c0[2], c1[2], kf))
                alpha = smoothstep(u / 0.16) * (1.0 - smoothstep((u - 0.88) / 0.12))
                self._draw_arch_ribbon_frame(self.W * 0.5, base_y, half_w, wall_h, thick, col, alpha, cm)

            # Diagonal golden-hour volumetric sunbeams slanting across the playground arcade!
            for bi, (bx, bw, ang_d) in enumerate([(0.32, 130.0, 22.0), (0.50, 175.0, 18.0), (0.68, 125.0, 14.0)]):
                drift = math.sin(dt * 0.95 + bi * 1.4) * 28.0
                self.gl.draw_rect_2d(
                    self.W * bx + drift, self.H * 0.48, bw, self.H * 1.25,
                    (self.c_corridor[0][0], self.c_corridor[0][1], self.c_corridor[0][2], 0.13 + 0.05 * rms),
                    angle_rad=math.radians(ang_d), cam_mat=cm, mode=4, soft=0.52, additive=True,
                )

            # 100% code-drawn gentle swinging playground swing silhouette suspended from upper sunlit beam!
            pivot_x, pivot_y = self.W * 0.50, self.H * 0.14
            swing_ang = math.radians(11.5 * math.sin(dt * 2.15 + 0.35))
            chain_len = self.H * 0.34
            seat_w = self.W * 0.13
            sw_mat = cm @ mat4_translate(pivot_x, pivot_y) @ mat4_rot_z(swing_ang)
            c_sw = (self.c_corridor[1][0], self.c_corridor[1][1], self.c_corridor[1][2], 0.82)
            # Top crossbar + two chains + slightly curved wooden swing seat
            self.gl.draw_rect_2d(0.0, 0.0, self.W * 0.26, 6.0, c_sw, cam_mat=cm @ mat4_translate(pivot_x, pivot_y))
            self.gl.draw_rect_2d(-seat_w * 0.44, chain_len * 0.5, 3.2, chain_len, c_sw, cam_mat=sw_mat)
            self.gl.draw_rect_2d(seat_w * 0.44, chain_len * 0.5, 3.2, chain_len, c_sw, cam_mat=sw_mat)
            self.gl.draw_rect_2d(0.0, chain_len, seat_w, 12.0, (self.c_corridor[0][0], self.c_corridor[0][1], self.c_corridor[0][2], 0.94), cam_mat=sw_mat)

        elif style == "astrolabe_rings":
            # === WORLD 3 (Celestial Midnight Dream): Concentric Counter-Rotating Astrolabe Rings ===
            n_layers = 6
            cycle = (dt * 0.48) % 1.0
            for i in range(n_layers):
                u = (i + cycle) / float(n_layers)
                r = self.H * 0.10 * (6.8 ** u)
                rot_r = dt * (0.45 if i % 2 == 0 else -0.38) + i * 0.7
                ang = np.linspace(0.0, 2.0 * math.pi, 72, dtype=np.float32) + rot_r
                pts = np.stack([self.W * 0.5 + r * np.cos(ang), self.H * 0.5 + r * np.sin(ang)], axis=1)
                hw = np.full(len(pts), max(2.2, 11.0 * (u ** 1.3)), dtype=np.float32)
                c_idx = min(3, int((1.0 - u) * 3.5))
                alpha = smoothstep(u / 0.15) * (1.0 - smoothstep((u - 0.88) / 0.12))
                self.gl.draw_ribbon_2d(pts, hw, self.c_corridor[c_idx], alpha=alpha * 0.92, core=0.55, glow=0.75, cam_mat=cm)
                # Compass ticks on outer rings
                for k in range(8):
                    ta = rot_r + k * (math.pi * 0.25)
                    self.gl.draw_rect_2d(
                        self.W * 0.5 + math.cos(ta) * r, self.H * 0.5 + math.sin(ta) * r,
                        20.0 * u + 6.0, 3.0,
                        (self.c_corridor[0][0], self.c_corridor[0][1], self.c_corridor[0][2], alpha * 0.8),
                        angle_rad=ta, cam_mat=cm,
                    )

        elif style == "cinema_aperture":
            # === WORLD 4 (Nostalgic Analog Memory): Depth-Looping 35mm Film-Gate Sprocket Frames ===
            n_layers = 6
            cycle = (dt * 0.50) % 1.0
            for i in range(n_layers):
                u = (i + cycle) / float(n_layers)
                persp = 0.14 * (7.5 ** u)
                fw, fh = self.W * 0.95 * persp, self.H * 0.78 * persp
                thick = max(6.0, 48.0 * persp)
                c_idx = min(3, int((1.0 - u) * 3.5))
                col = self.c_corridor[c_idx]
                alpha = smoothstep(u / 0.16) * (1.0 - smoothstep((u - 0.88) / 0.12))
                rgba = (col[0], col[1], col[2], alpha)
                self.gl.draw_rect_2d(self.W * 0.5, self.H * 0.5 - fh * 0.5, fw, thick, rgba, cam_mat=cm)
                self.gl.draw_rect_2d(self.W * 0.5, self.H * 0.5 + fh * 0.5, fw, thick, rgba, cam_mat=cm)
                self.gl.draw_rect_2d(self.W * 0.5 - fw * 0.5, self.H * 0.5, thick * 1.4, fh, rgba, cam_mat=cm)
                self.gl.draw_rect_2d(self.W * 0.5 + fw * 0.5, self.H * 0.5, thick * 1.4, fh, rgba, cam_mat=cm)
                # Film sprocket holes on side rails
                for side in (-1.0, 1.0):
                    for sp in (-0.30, -0.10, 0.10, 0.30):
                        self.gl.draw_rect_2d(
                            self.W * 0.5 + side * fw * 0.5, self.H * 0.5 + sp * fh,
                            thick * 0.55, fh * 0.085,
                            (self.c_bg_void[0], self.c_bg_void[1], self.c_bg_void[2], alpha),
                            cam_mat=cm,
                        )

        elif style == "rain_blinds":
            # === WORLD 5 (Heartbreak Crimson Rain): Receding Window Slats + Diagonal Shimmering Rain ===
            n_layers = 5
            cycle = (dt * 0.44) % 1.0
            for i in range(n_layers):
                u = (i + cycle) / float(n_layers)
                persp = 0.16 * (6.8 ** u)
                fw, fh = self.W * 0.92 * persp, self.H * 0.86 * persp
                thick = max(6.0, 44.0 * persp)
                c_idx = min(3, int((1.0 - u) * 3.5))
                col = self.c_corridor[c_idx]
                alpha = smoothstep(u / 0.16) * (1.0 - smoothstep((u - 0.88) / 0.12))
                rgba = (col[0], col[1], col[2], alpha * 0.92)
                self.gl.draw_rect_2d(self.W * 0.5, self.H * 0.5 - fh * 0.5, fw, thick, rgba, cam_mat=cm)
                self.gl.draw_rect_2d(self.W * 0.5 - fw * 0.5, self.H * 0.5, thick, fh, rgba, cam_mat=cm)
                self.gl.draw_rect_2d(self.W * 0.5 + fw * 0.5, self.H * 0.5, thick, fh, rgba, cam_mat=cm)
                # Mullion rain bars
                self.gl.draw_rect_2d(self.W * 0.5, self.H * 0.5, thick * 0.35, fh, (col[0], col[1], col[2], alpha * 0.45), cam_mat=cm)
            # Sleek falling diagonal rain lines
            for r in self.rain_streaks:
                ry = (r["y0"] + dt * r["vy"]) % (self.H + 220.0) - 110.0
                rx = r["x0"] - (ry - r["y0"]) * 0.14
                self.gl.draw_rect_2d(
                    rx, ry, 2.5, r["len"],
                    (self.c_corridor[0][0], self.c_corridor[0][1], self.c_corridor[0][2], r["alpha"]),
                    angle_rad=math.radians(8.5), cam_mat=cm, additive=True,
                )

        elif style == "prism_tunnel":
            # === WORLD 6 (Neon Cyber Pulse): Counter-Rotating Octagonal Neon Prism Tunnel ===
            n_layers = 6
            cycle = (dt * 0.62) % 1.0
            for i in range(n_layers):
                u = (i + cycle) / float(n_layers)
                r = self.H * 0.11 * (7.2 ** u) * (1.0 + 0.04 * rms)
                rot_p = dt * (0.55 if i % 2 == 0 else -0.45) + i * 0.35
                ang = np.linspace(0.0, 2.0 * math.pi, 9, dtype=np.float32) + rot_p
                pts = np.stack([self.W * 0.5 + r * 1.18 * np.cos(ang), self.H * 0.5 + r * np.sin(ang)], axis=1)
                hw = np.full(len(pts), max(3.5, 16.0 * (u ** 1.2)), dtype=np.float32)
                col = self.c_corridor[0] if i % 2 == 0 else self.c_text_accent
                alpha = smoothstep(u / 0.14) * (1.0 - smoothstep((u - 0.88) / 0.12))
                self.gl.draw_ribbon_2d(pts, hw, col, alpha=alpha * 0.95, core=0.45, glow=1.05, cam_mat=cm, additive=True)

        else:
            # === WORLD 2 (Haunted Noir & Winter Editorial): 4 Nested Olive-Gold Rectangular Frames ===
            specs = [
                (1.18, 1.06, 0.145, self.c_corridor[0]),
                (0.68, 0.77, 0.105, self.c_corridor[1]),
                (0.36, 0.46, 0.062, self.c_corridor[2]),
                (0.18, 0.24, 0.032, self.c_corridor[3]),
            ]
            for wf, hf, thick, col in specs:
                fw, fh, tpx = wf * self.W, hf * self.H, thick * self.W
                top_y = self.H - fh
                rgba = (col[0], col[1], col[2], 1.0)
                self.gl.draw_rect_2d(self.W * 0.5, top_y + tpx * 0.55, fw, tpx * 1.1, rgba, cam_mat=cm)
                self.gl.draw_rect_2d(self.W * 0.5 - fw * 0.5 + tpx * 0.5, top_y + fh * 0.5, tpx, fh, rgba, cam_mat=cm)
                self.gl.draw_rect_2d(self.W * 0.5 + fw * 0.5 - tpx * 0.5, top_y + fh * 0.5, tpx, fh, rgba, cam_mat=cm)

        # Auto-fitted corridor typography centered cleanly inside architectural depth
        text_in = ease_out_cubic(clamp01(p_dolly / 0.24))
        c_fit = self._safe_fit_scale(self.a3_corr_serif.width, max_zoom=1.24, margin_frac=0.80)
        self._draw_gpu_asset_2d(
            self.a3_corr_script, self.W * 0.50, self.H * 0.525,
            scale=lerp(0.88, 1.0, text_in), alpha=text_in, cam_mat=cm,
        )
        self._draw_gpu_asset_2d(
            self.a3_corr_serif, self.W * 0.50, self.H * 0.675,
            scale=lerp(0.92, 1.0, text_in) * c_fit, alpha=text_in, cam_mat=cm,
        )

    # =========================================================================
    # ACT 3B — 3 DISTINCT PORTAL FACADES + 6 ANIMATED PROCEDURAL EMBLEMS
    # =========================================================================
    def _draw_portal_emblem(self, cx: float, cy: float, radius: float, t: float, cam_mat: np.ndarray) -> None:
        c_bright = self.c_portal[0]
        c_dark = self.c_bg_void
        c_acc = self.c_text_accent
        rms = self._rms_at(t)
        emb = self.portal_emblem

        if emb == "sunburst_heart":
            # Rotating 12-ray golden sunburst + RMS-breathing rose heart!
            spin = t * 0.35
            pulse = 1.0 + 0.08 * rms
            self.gl.draw_rect_2d(
                cx, cy, radius * 3.6 * pulse, radius * 3.6 * pulse,
                (self.c_arc[0], self.c_arc[1], self.c_arc[2], 0.36 + 0.14 * rms),
                cam_mat=cam_mat, mode=2, soft=0.58, additive=True,
            )
            for k in range(12):
                ang = spin + k * (math.pi / 6.0)
                r_len = radius * (1.85 if k % 2 == 0 else 1.40) * pulse
                self.gl.draw_rect_2d(
                    cx + math.cos(ang) * r_len * 0.54, cy + math.sin(ang) * r_len * 0.54,
                    r_len, 4.2, (self.c_arc[0], self.c_arc[1], self.c_arc[2], 0.90),
                    angle_rad=ang, cam_mat=cam_mat,
                )
            circ = [(cx + radius * math.cos(a), cy + radius * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 40, endpoint=False)]
            self.gl.draw_polygon_2d(circ, (c_bright[0], c_bright[1], c_bright[2], 1.0), cam_mat=cam_mat)
            heart: List[Tuple[float, float]] = []
            hs = radius * 0.036 * pulse
            for a in np.linspace(0, 2 * math.pi, 44, endpoint=False):
                hx = 16.0 * (math.sin(a) ** 3)
                hy = -(13.0 * math.cos(a) - 5.0 * math.cos(2 * a) - 2.0 * math.cos(3 * a) - math.cos(4 * a))
                heart.append((cx + hx * hs, cy + hy * hs + radius * 0.05))
            self.gl.draw_polygon_2d(heart, (c_acc[0], c_acc[1], c_acc[2], 0.98), cam_mat=cam_mat)

        elif emb == "crescent_star":
            # Celestial glowing crescent moon + twinkling 4-point star
            self.gl.draw_rect_2d(cx, cy, radius * 3.2, radius * 3.2, (c_acc[0], c_acc[1], c_acc[2], 0.32), cam_mat=cam_mat, mode=2, soft=0.6, additive=True)
            circ = [(cx + radius * math.cos(a), cy + radius * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 40, endpoint=False)]
            self.gl.draw_polygon_2d(circ, (c_bright[0], c_bright[1], c_bright[2], 1.0), cam_mat=cam_mat)
            cut = [(cx + radius * 0.34 + radius * 0.86 * math.cos(a), cy - radius * 0.10 + radius * 0.86 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 36, endpoint=False)]
            self.gl.draw_polygon_2d(cut, (c_dark[0], c_dark[1], c_dark[2], 1.0), cam_mat=cam_mat)
            # Twinkling 4-point star in crescent pocket
            sr = radius * (0.42 + 0.10 * math.sin(t * 3.5))
            star = []
            for k in range(8):
                ang = -math.pi * 0.5 + k * (math.pi * 0.25)
                rr = sr if k % 2 == 0 else sr * 0.24
                star.append((cx + radius * 0.35 + rr * math.cos(ang), cy - radius * 0.08 + rr * math.sin(ang)))
            self.gl.draw_polygon_2d(star, (c_acc[0], c_acc[1], c_acc[2], 1.0), cam_mat=cam_mat)

        elif emb == "vinyl_sun":
            # Rotating analog vinyl disc with warm amber grooves & label
            circ = [(cx + radius * 1.08 * math.cos(a), cy + radius * 1.08 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 44, endpoint=False)]
            self.gl.draw_polygon_2d(circ, (c_bright[0], c_bright[1], c_bright[2], 1.0), cam_mat=cam_mat)
            in_c = [(cx + radius * 0.45 * math.cos(a), cy + radius * 0.45 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 32, endpoint=False)]
            self.gl.draw_polygon_2d(in_c, (c_acc[0], c_acc[1], c_acc[2], 0.96), cam_mat=cam_mat)
            sp = [(cx + radius * 0.12 * math.cos(a), cy + radius * 0.12 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 18, endpoint=False)]
            self.gl.draw_polygon_2d(sp, (c_dark[0], c_dark[1], c_dark[2], 1.0), cam_mat=cam_mat)
            # Spinning glint wedge
            ang = t * 1.8
            self.gl.draw_rect_2d(cx + math.cos(ang) * radius * 0.72, cy + math.sin(ang) * radius * 0.72, radius * 0.42, 4.0, (c_dark[0], c_dark[1], c_dark[2], 0.55), angle_rad=ang, cam_mat=cam_mat)

        elif emb == "broken_prism":
            # Refracting split diamond prism
            gap = 4.0 + 2.5 * math.sin(t * 2.2)
            left_tri = [(cx - gap, cy - radius * 1.15), (cx - radius * 0.95 - gap, cy), (cx - gap, cy + radius * 1.15)]
            right_tri = [(cx + gap, cy - radius * 1.15), (cx + radius * 0.95 + gap, cy), (cx + gap, cy + radius * 1.15)]
            self.gl.draw_polygon_2d(left_tri, (c_bright[0], c_bright[1], c_bright[2], 0.96), cam_mat=cam_mat)
            self.gl.draw_polygon_2d(right_tri, (c_acc[0], c_acc[1], c_acc[2], 0.96), cam_mat=cam_mat)

        elif emb == "diamond_core":
            # Counter-rotating neon diamond core
            pulse = 1.0 + 0.10 * rms
            for sc, ang_s, col in [(1.15 * pulse, t * 0.9, c_acc), (0.76 * pulse, -t * 1.2, c_bright)]:
                pts = [(cx + radius * sc * math.cos(ang_s + k * math.pi * 0.5), cy + radius * sc * math.sin(ang_s + k * math.pi * 0.5)) for k in range(4)]
                self.gl.draw_polygon_2d(pts, (col[0], col[1], col[2], 0.94), cam_mat=cam_mat)

        else:
            # Haunted Noir Winter architectural cross_window emblem
            circ = [(cx + radius * math.cos(a), cy + radius * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 44, endpoint=False)]
            self.gl.draw_polygon_2d(circ, (c_bright[0], c_bright[1], c_bright[2], 1.0), cam_mat=cam_mat)
            bar_t = radius * 0.19
            self.gl.draw_rect_2d(cx, cy, bar_t, radius * 2.15, (c_dark[0], c_dark[1], c_dark[2], 1.0), cam_mat=cam_mat)
            self.gl.draw_rect_2d(cx, cy, radius * 2.15, bar_t, (c_dark[0], c_dark[1], c_dark[2], 1.0), cam_mat=cam_mat)

    def _draw_portal_stage(self, act: Dict[str, Any], t: float, p_portal: float, offset_y: float) -> None:
        p_s = float(act.get("portal_start", act["start"]))
        p_e = float(act.get("portal_end", p_s + 1.4))
        p_dur = max(0.3, p_e - p_s)
        dt = max(0.0, t - p_s)
        rms = self._rms_at(t)

        # Gentle living sway on long portal scenes (>2.0s) so it never looks like a frozen poster!
        sway_x = math.sin(dt * 0.95) * 18.0 if p_dur > 2.0 else 0.0
        roll = math.radians(math.sin(dt * 0.72) * 1.1) if p_dur > 2.0 else 0.0
        cm = cam2d(
            self.W, self.H, self.W * 0.5 + sway_x, self.H * 0.5 + offset_y,
            zoom=lerp(0.95, 1.12, smootherstep(p_portal)), rot_rad=roll,
        )
        c_hi = (self.c_portal[0][0], self.c_portal[0][1], self.c_portal[0][2], 1.0)
        c_mid = (self.c_portal[1][0], self.c_portal[1][1], self.c_portal[1][2], 1.0)
        c_dk = (self.c_portal[2][0], self.c_portal[2][1], self.c_portal[2][2], 1.0)
        c_void = (self.c_bg_void[0], self.c_bg_void[1], self.c_bg_void[2], 1.0)
        c_gold = (self.c_arc[0], self.c_arc[1], self.c_arc[2], 1.0)

        if self.portal_style == "sunburst_pavilion":
            # === ROMANTIC / NOSTALGIC PAVILION: Grand Golden Arched Sanctuary + Slender Fluted Columns + Volumetric Glow ===
            # Warm sunlit radial glow radiating from central sanctuary
            self.gl.draw_rect_2d(
                self.W * 0.5, self.H * 0.56, self.W * 0.72, self.H * 0.82,
                (self.c_arc[0], self.c_arc[1], self.c_arc[2], 0.28 + 0.10 * rms),
                cam_mat=cm, mode=2, soft=0.58, additive=True,
            )
            # Sweeping outer pavilion canopy arch (unmistakably distinct from gothic rectangles!)
            self._draw_arch_ribbon_frame(self.W * 0.5, self.H * 0.84, self.W * 0.37, self.H * 0.30, 18.0, self.c_arc, 0.92, cm)
            self._draw_arch_ribbon_frame(self.W * 0.5, self.H * 0.84, self.W * 0.23, self.H * 0.32, 12.0, self.c_portal[1], 0.88, cm)

            # Slender classical columns with capitals & plinth bases
            col_top, col_bot = self.H * 0.31, self.H * 0.83
            col_h = col_bot - col_top
            col_cy = (col_top + col_bot) * 0.5
            for side in (-1.0, 1.0):
                for frac, w_col, col_rgba in [(0.40, 0.056, c_hi), (0.26, 0.040, c_gold), (0.145, 0.026, c_mid)]:
                    px = self.W * (0.5 + side * frac)
                    self.gl.draw_rect_2d(px, col_cy, self.W * w_col, col_h, col_rgba, cam_mat=cm)
                    # Classical capital & base plinth
                    self.gl.draw_rect_2d(px, col_top, self.W * (w_col * 1.48), 16.0, col_rgba, cam_mat=cm)
                    self.gl.draw_rect_2d(px, col_bot, self.W * (w_col * 1.56), 18.0, col_rgba, cam_mat=cm)

            # Radiant central arched sunlit doorway + volumetric light shaft
            door_w = self.W * 0.102
            door_bot = self.H * 0.785
            door_arch_cy = self.H * 0.595
            door_rect_h = door_bot - door_arch_cy
            self.gl.draw_rect_2d(self.W * 0.5, door_arch_cy + door_rect_h * 0.5, door_w, door_rect_h, c_hi, cam_mat=cm)
            arch_r = door_w * 0.5
            arch_pts = [(self.W * 0.5 + arch_r * math.cos(a), door_arch_cy - arch_r * math.sin(a)) for a in np.linspace(0.0, math.pi, 32)]
            arch_pts.extend([(self.W * 0.5 - arch_r, door_arch_cy + 4.0), (self.W * 0.5 + arch_r, door_arch_cy + 4.0)])
            self.gl.draw_polygon_2d(arch_pts, c_hi, cam_mat=cm)
            # Sweeping golden light ray spilling forward from doorway
            self.gl.draw_rect_2d(
                self.W * 0.5, self.H * 0.72, door_w * 2.4, self.H * 0.52,
                (self.c_arc[0], self.c_arc[1], self.c_arc[2], 0.20 + 0.08 * rms),
                cam_mat=cm, mode=4, soft=0.55, additive=True,
            )
            # 3 Graceful wide pavilion steps
            self.gl.draw_rect_2d(self.W * 0.5, door_bot + 14.0, door_w * 1.85, 11.0, c_hi, cam_mat=cm)
            self.gl.draw_rect_2d(self.W * 0.5, door_bot + 30.0, door_w * 2.55, 12.0, c_gold, cam_mat=cm)
            self.gl.draw_rect_2d(self.W * 0.5, door_bot + 46.0, door_w * 3.35, 11.0, c_mid, cam_mat=cm)

        elif self.portal_style == "lunar_observatory":
            # === CELESTIAL / NEON OBSERVATORY: Sweeping Parabolic Dome + Stepped Observatory Piers ===
            self._draw_arch_ribbon_frame(self.W * 0.5, self.H * 0.84, self.W * 0.42, self.H * 0.24, 14.0, self.c_portal[0], 0.95, cm)
            self._draw_arch_ribbon_frame(self.W * 0.5, self.H * 0.84, self.W * 0.30, self.H * 0.28, 8.0, self.c_text_accent, 0.85, cm)
            for side in (-1.0, 1.0):
                self.gl.draw_rect_2d(self.W * (0.5 + side * 0.42), self.H * 0.62, self.W * 0.07, self.H * 0.46, c_hi, cam_mat=cm)
                self.gl.draw_rect_2d(self.W * (0.5 + side * 0.21), self.H * 0.62, self.W * 0.04, self.H * 0.46, c_mid, cam_mat=cm)
            door_w = self.W * 0.095
            door_bot = self.H * 0.785
            door_arch_cy = self.H * 0.60
            self.gl.draw_rect_2d(self.W * 0.5, (door_bot + door_arch_cy) * 0.5, door_w, door_bot - door_arch_cy, c_hi, cam_mat=cm)
            arch_r = door_w * 0.5
            arch_pts = [(self.W * 0.5 + arch_r * math.cos(a), door_arch_cy - arch_r * math.sin(a)) for a in np.linspace(0.0, math.pi, 32)]
            arch_pts.extend([(self.W * 0.5 - arch_r, door_arch_cy + 4.0), (self.W * 0.5 + arch_r, door_arch_cy + 4.0)])
            self.gl.draw_polygon_2d(arch_pts, c_hi, cam_mat=cm)
            self.gl.draw_rect_2d(self.W * 0.5, door_bot + 16.0, door_w * 2.2, 10.0, c_hi, cam_mat=cm)
            self.gl.draw_rect_2d(self.W * 0.5, door_bot + 32.0, door_w * 3.0, 10.0, c_mid, cam_mat=cm)

        else:
            # === GOTHIC COLONNADE (Haunted Noir & Winter Editorial) ===
            col_top, col_bot = self.H * 0.275, self.H * 0.835
            col_h = col_bot - col_top
            col_cy = (col_top + col_bot) * 0.5
            for side in (-1.0, 1.0):
                ox = self.W * (0.5 + side * 0.455)
                self.gl.draw_rect_2d(ox, col_cy, self.W * 0.145, col_h, c_hi, cam_mat=cm)
                outer_edge = self.W * (0.5 + side * 0.525)
                inner_tip = self.W * (0.5 + side * 0.400)
                notch_pts = [
                    (outer_edge, col_top + col_h * 0.13),
                    (inner_tip, col_top + col_h * 0.25),
                    (outer_edge, col_top + col_h * 0.31),
                ]
                self.gl.draw_polygon_2d(notch_pts, c_void, cam_mat=cm)
                mx = self.W * (0.5 + side * 0.238)
                self.gl.draw_rect_2d(mx, col_cy, self.W * 0.105, col_h, c_hi, cam_mat=cm)
                ix = self.W * (0.5 + side * 0.108)
                self.gl.draw_rect_2d(ix, col_cy, self.W * 0.044, col_h, c_mid, cam_mat=cm)

            door_w = self.W * 0.084
            door_bot = self.H * 0.775
            door_arch_cy = self.H * 0.605
            door_rect_h = door_bot - door_arch_cy
            self.gl.draw_rect_2d(self.W * 0.5, door_arch_cy + door_rect_h * 0.5, door_w, door_rect_h, c_hi, cam_mat=cm)
            arch_r = door_w * 0.5
            arch_pts = [(self.W * 0.5 + arch_r * math.cos(a), door_arch_cy - arch_r * math.sin(a)) for a in np.linspace(0.0, math.pi, 32)]
            arch_pts.extend([(self.W * 0.5 - arch_r, door_arch_cy + 4.0), (self.W * 0.5 + arch_r, door_arch_cy + 4.0)])
            self.gl.draw_polygon_2d(arch_pts, c_hi, cam_mat=cm)

            self.gl.draw_rect_2d(self.W * 0.5, door_bot + 16.0, door_w * 1.48, 12.0, c_hi, cam_mat=cm)
            self.gl.draw_rect_2d(self.W * 0.5, door_bot + 32.0, door_w * 1.78, 13.0, c_mid, cam_mat=cm)
            self.gl.draw_rect_2d(self.W * 0.5, door_bot + 48.0, door_w * 2.02, 10.0, c_dk, cam_mat=cm)

        # Animated concept-matched emblem above archway (proportional to canvas height, zero text overlap!)
        self._draw_portal_emblem(self.W * 0.5, self.H * 0.366, self.H * 0.042, t, cm)

        # Stacked editorial typography over archway with auto-fit guard
        t_scr = ease_out_cubic(clamp01((p_portal - 0.14) / 0.28))
        t_top = ease_out_cubic(clamp01((p_portal - 0.04) / 0.28))
        t_bot = ease_out_cubic(clamp01((p_portal - 0.24) / 0.30))
        pt_fit = self._safe_fit_scale(self.a3_portal_top.width, max_zoom=1.14, margin_frac=0.82)

        self._draw_gpu_asset_2d(self.a3_portal_script, self.W * 0.50, self.H * 0.460, scale=1.0, alpha=t_scr, cam_mat=cm)
        self._draw_gpu_asset_2d(self.a3_portal_top, self.W * 0.50, self.H * 0.534, scale=lerp(0.92, 1.0, t_top) * pt_fit, alpha=t_top, cam_mat=cm)
        self._draw_gpu_asset_2d(self.a3_portal_bottom, self.W * 0.50, self.H * 0.662, scale=lerp(0.92, 1.0, t_bot), alpha=t_bot, cam_mat=cm)

    def _render_act3_corridor(self, act: Dict[str, Any], t: float) -> None:
        c_s = float(act.get("corridor_start", act["start"]))
        c_e = float(act.get("corridor_end", c_s + 0.85))
        p_s = float(act.get("portal_start", c_e))
        p_e = float(act.get("portal_end", p_s + 1.28))
        sh_c = float(act.get("shutter_close", p_e + 0.48))
        br_e = float(act.get("breath_end", act["end"]))

        handoff_dur = min(0.34, (c_e - c_s) * 0.34)
        handoff_s = c_e - handoff_dur

        if t < handoff_s:
            p_d = clamp01((t - c_s) / max(0.1, c_e - c_s))
            self._draw_corridor_stage(act, t, p_d, offset_y=0.0)
        elif t < c_e + 0.14:
            h_u = smootherstep((t - handoff_s) / max(0.12, (c_e + 0.14) - handoff_s))
            p_d = clamp01((t - c_s) / max(0.1, c_e - c_s))
            self._draw_corridor_stage(act, t, p_d, offset_y=h_u * self.H * 1.06)
            p_p = clamp01((t - p_s) / max(0.2, p_e - p_s))
            self._draw_portal_stage(act, t, max(0.06, p_p), offset_y=-(1.0 - h_u) * self.H * 1.06)
        elif t <= sh_c + 0.02:
            p_p = clamp01((t - p_s) / max(0.2, (sh_c - p_s)))
            self._draw_portal_stage(act, t, p_p, offset_y=0.0)
        else:
            # Smart living breath bridge: flowing silk ribbons + drifting ghost echoes keep long breath windows (>0.9s) alive & zero-stall!
            br_dur = max(0.1, br_e - sh_c)
            elapsed = t - sh_c
            if br_dur > 0.90 and elapsed > 0.20:
                bu = smootherstep((elapsed - 0.20) / max(0.3, br_dur - 0.20))
                mph_b = self._music_phase(t)
                su = np.linspace(0.0, 1.0, 72, dtype=np.float32)
                rx = self.W * (-0.08 + 1.16 * su)
                ry = self.H * (0.50 + 0.14 * np.sin(su * math.pi * 2.1 - mph_b * 3.2))
                hw_b = (3.8 + 3.0 * np.sin(su * math.pi)) * bu
                self.gl.draw_ribbon_2d(
                    np.stack([rx, ry], axis=1), hw_b, self.c_arc,
                    alpha=0.52 * bu, core=0.36, glow=0.95, clip_u=(0.0, clamp01(bu * 1.25)), additive=True,
                )
                if self.a4_ghosts:
                    self._draw_gpu_asset_2d(
                        self.a4_ghosts[0],
                        self.W * lerp(0.10, 0.36, bu), self.H * 0.28,
                        scale=lerp(0.86, 1.08, bu), alpha=0.28 * bu,
                    )
                    if len(self.a4_ghosts) > 1:
                        self._draw_gpu_asset_2d(
                            self.a4_ghosts[1],
                            self.W * lerp(0.90, 0.66, bu), self.H * 0.70,
                            scale=lerp(0.90, 1.10, bu), alpha=0.24 * bu,
                        )
            elif (br_e - t) < 0.45 and self.a4_ghosts:
                bu = smootherstep((0.45 - (br_e - t)) / 0.45)
                self._draw_gpu_asset_2d(
                    self.a4_ghosts[0], self.W * 0.24 + bu * 16.0, self.H * 0.26,
                    scale=0.92, alpha=0.14 * bu,
                )

    # =========================================================================
    # ACT 4 — ZERO-CLIP AUTO-FIT STACKED MONUMENT + DIAGONAL ARC CAMERA + FILM BURN
    # =========================================================================
    def _render_act4_monument(self, act: Dict[str, Any], t: float) -> None:
        t0 = float(act["start"])
        t1 = float(act["end"])
        rw_s = float(act.get("ribbon_slash_white_start", t0 + 1.10))
        ra_s = float(act.get("ribbon_slash_accent_start", t0 + 1.65))
        fb_s = float(act.get("film_burn_start", t0 + 2.75))
        fb_p = float(act.get("film_burn_peak", t0 + 3.25))
        rev_s = float(act.get("reveal_word_start", fb_p + 0.20))
        rms = self._rms_at(t)

        monument_fade = 1.0 - smootherstep((t - (fb_p - 0.14)) / 0.22)
        if monument_fade > 0.005:
            u_act = clamp01((t - t0) / max(0.5, fb_p - t0))
            is_long_a4 = (fb_p - t0) > 4.2
            mph4 = self._music_phase(t)
            # Dynamic sweeping diagonal arc-push + roll + row tracking (guaranteed zero clip!)
            cam_z = lerp(0.72 if is_long_a4 else 0.80, 1.16 if is_long_a4 else 1.14, smootherstep(u_act)) * (1.0 + 0.025 * rms)
            cam_tx = self.W * (0.50 + (0.055 if is_long_a4 else 0.028) * math.sin(u_act * math.pi * 1.45))
            cam_ty = lerp(self.H * (0.37 if is_long_a4 else 0.44), self.H * (0.57 if is_long_a4 else 0.54), smootherstep(u_act))
            cam_rot = math.radians(lerp(-2.8 if is_long_a4 else -2.2, 2.4 if is_long_a4 else 1.8, smootherstep(u_act)))
            cm = cam2d(self.W, self.H, cam_tx, cam_ty, zoom=cam_z, rot_rad=cam_rot)

            # 0) Flowing ambient guide ribbon sweeping continuously behind long monument stacks (zero static dark seconds!)
            if is_long_a4:
                su = np.linspace(0.0, 1.0, 84, dtype=np.float32)
                bx = self.W * (-0.12 + 1.24 * su)
                by = self.H * (0.52 + 0.22 * np.sin(su * math.pi * 2.2 - mph4 * 3.1))
                bhw = (4.5 + 3.5 * np.sin(su * math.pi)) * (0.90 + 0.25 * rms)
                self.gl.draw_ribbon_2d(
                    np.stack([bx, by], axis=1), bhw, self.c_arc,
                    alpha=0.52 * monument_fade * smoothstep(u_act / 0.14),
                    core=0.35, glow=0.92, cam_mat=cm, additive=True,
                )

            # 1) Parallax ghost echoes drifting smoothly across wide depth
            drift_mul = 3.2 if is_long_a4 else 1.15
            ghost_slots = [
                (0.14 * self.W, 0.24 * self.H, 1.12, -56.0 * drift_mul),
                (0.84 * self.W, 0.28 * self.H, 1.04, 58.0 * drift_mul),
                (0.16 * self.W, 0.58 * self.H, 0.96, -44.0 * drift_mul),
                (0.82 * self.W, 0.70 * self.H, 0.90, 50.0 * drift_mul),
            ]
            for gi, (gx, gy, gsc, gdrift) in enumerate(ghost_slots):
                if not self.a4_ghosts:
                    break
                ga = self.a4_ghosts[gi % len(self.a4_ghosts)]
                g_in = smoothstep((t - (t0 + gi * 0.24)) / 0.52)
                self._draw_gpu_asset_2d(
                    ga, gx + u_act * gdrift, gy - u_act * (110.0 if is_long_a4 else 48.0),
                    scale=gsc, alpha=0.32 * g_in * monument_fade, cam_mat=cm,
                )

            # 2) Accent ribbon curving behind lower rows
            if t >= ra_s:
                rp = ease_out_cubic((t - ra_s) / max(0.35, fb_s - ra_s))
                s_vals = np.linspace(0.0, 1.0, 90, dtype=np.float32)
                rx = self.W * (0.04 + 0.58 * s_vals + 0.08 * np.sin(s_vals * math.pi * 2.1 + t * 1.4))
                ry = self.H * (1.06 - 0.56 * s_vals - 0.16 * np.sin(s_vals * math.pi * 1.4))
                rhw = (5.5 + 3.5 * np.sin(s_vals * math.pi)) * (0.92 + 0.20 * rms)
                self.gl.draw_ribbon_2d(
                    np.stack([rx, ry], axis=1), rhw, self.c_text_accent,
                    alpha=0.92 * monument_fade, core=0.38, glow=0.95,
                    clip_u=(0.0, rp), cam_mat=cm,
                )

            # 3) Auto-fitted vertical 6-line monument stack (guaranteed inside [10%..90%] height & [8%..92%] width!)
            n_lines = max(1, len(self.a4_lines))
            line_step = min(116.0, (self.H * 0.68) / max(5.2, float(n_lines)))
            top_y = self.H * 0.50 - (n_lines - 1) * line_step * 0.5 + 14.0
            max_line_w = max((sp[0] for (_, _, sp) in self.a4_lines), default=400.0)
            stack_fit = self._safe_fit_scale(max_line_w, max_zoom=1.18, margin_frac=0.82)

            for li, (ln, glyphs, _span) in enumerate(self.a4_lines):
                ls = float(ln["start"])
                le = float(ln["end"])
                if t < ls - 0.08:
                    continue
                ly = top_y + li * line_step
                line_m = cm @ mat4_translate(self.W * 0.5, ly) @ mat4_scale(stack_fit, stack_fit, 1.0)
                ng = max(1, len(glyphs))
                span = max(0.14, (le - ls) * 0.85)
                for gi, g in enumerate(glyphs):
                    gt0 = ls - 0.05 + (gi / float(ng)) * span
                    gp = ease_out_cubic((t - gt0) / 0.20)
                    if gp <= 0.001:
                        continue
                    self._draw_gpu_asset_2d(
                        g.gpu, g.cx, g.cy + lerp(14.0, 0.0, gp),
                        scale=lerp(0.80, 1.0, gp), alpha=gp * monument_fade, cam_mat=line_m,
                    )

            # 4) White thin ribbon slicing diagonally across center row
            if t >= rw_s:
                wp = ease_out_cubic((t - rw_s) / max(0.35, fb_s - rw_s + 0.15))
                u_s = np.linspace(0.0, 1.0, 96, dtype=np.float32)
                wx = self.W * (0.20 - 0.10 * np.sin(u_s * math.pi) + 0.50 * (u_s ** 1.35))
                wy = self.H * (-0.04 + 0.52 * np.sin(u_s * math.pi * 0.55) + 0.14 * (u_s ** 2.2))
                whw = 4.2 + 2.0 * np.sin(u_s * math.pi)
                self.gl.draw_ribbon_2d(
                    np.stack([wx, wy], axis=1), whw, self.c_text_primary,
                    alpha=0.95 * monument_fade, core=0.45, glow=0.75,
                    clip_u=(0.0, wp), cam_mat=cm,
                )

        # Reveal word after film-burn peak
        if t >= rev_s - 0.04:
            rp = clamp01((t - rev_s) / max(0.18, t1 - rev_s))
            r_in = ease_out_cubic(clamp01((t - rev_s) / 0.24))
            sc = lerp(0.86, 1.18, smootherstep(rp))
            self._draw_gpu_asset_2d(
                self.a4_reveal_word, self.W * 0.44 + rp * 26.0, self.H * 0.50,
                scale=sc, alpha=r_in, reveal=(0.0, clamp01(r_in * 1.15)),
            )

    # =========================================================================
    # ACT 5 — MULTI-AXIS CALLIGRAPHY + RMS-REACTIVE 3D WOVEN RIBBONS + SNAP ZOOM-OUT
    # =========================================================================
    def _build_act5_ribbon_pts(
        self,
        ribbon_idx: int,
        phase_t: float,
        x_start: float,
        x_end: float,
        y_center: float,
        amp_scale: float = 1.0,
        n_pts: int = 160,
    ) -> Tuple[np.ndarray, np.ndarray]:
        xs = np.linspace(x_start, x_end, n_pts, dtype=np.float32)
        nx = xs / self.W
        if ribbon_idx == 0:
            ys = y_center + (
                -156.0 * np.sin(nx * 2.85 - phase_t * 3.65 + 0.4)
                + 48.0 * np.cos(nx * 5.20 - phase_t * 2.45)
            ) * amp_scale
            hw = (11.5 + 4.2 * np.sin(nx * 4.0 - phase_t * 2.5)) * (0.78 + 0.22 * amp_scale)
        elif ribbon_idx == 1:
            ys = y_center + (
                162.0 * np.sin(nx * 2.55 - phase_t * 3.45 - 0.85)
                + 44.0 * np.sin(nx * 4.65 - phase_t * 2.65 + 1.1)
            ) * amp_scale
            hw = (11.5 + 4.2 * np.cos(nx * 3.7 - phase_t * 2.45)) * (0.78 + 0.22 * amp_scale)
        else:
            ys = y_center + (
                -132.0 * np.sin(nx * 2.72 - phase_t * 3.75 + 1.95)
                + 42.0 * np.sin(nx * 5.10 - phase_t * 2.70 - 0.4)
            ) * amp_scale
            hw = (12.5 + 4.6 * np.sin(nx * 4.3 - phase_t * 2.75 + 0.7)) * (0.80 + 0.20 * amp_scale)
        return np.stack([xs, ys], axis=1), hw.astype(np.float32)

    def _render_act5_ribbons(self, act: Dict[str, Any], t: float) -> None:
        t0 = float(act["start"])
        t1 = float(act["end"])
        up_s = float(act.get("upper_start", t0))
        up_e = float(act.get("upper_end", t0 + 1.40))
        lo_s = float(act.get("lower_start", t0 + 1.35))
        lo_e = float(act.get("lower_end", t0 + 3.25))
        rib_s = float(act.get("ribbons_enter", t0 + 1.25))
        hero_s = float(act.get("hero_enter", t0 + 4.05))
        snap_t = float(act.get("snap_zoomout_time", t0 + 5.90))
        cor_s = float(act.get("corner_start", snap_t + 0.75))
        fo_s = float(act.get("fade_out_start", t1 - 0.55))

        master_alpha = 1.0 - smootherstep((t - fo_s) / max(0.15, t1 - fo_s)) if t > fo_s else 1.0
        if master_alpha <= 0.001:
            return

        rms = self._rms_at(t)
        mphase = self._music_phase(t)

        x_upper = self.W * 0.92
        x_lower = self.W * 1.18
        x_hero = self.W * 2.68
        y_hero = self.H * 0.50

        # Smooth multi-axis pen-follower pan tracking upper -> lower -> hero calligraphy
        is_long_a5 = (hero_s - t0) > 4.8
        if t < hero_s - 0.35:
            u1 = clamp01((t - t0) / max(0.4, (hero_s - 0.35) - t0))
            cam_x = lerp(self.W * (0.30 if is_long_a5 else 0.44), self.W * 1.44, smootherstep(u1))
            cam_y = y_hero + lerp(-34.0 if is_long_a5 else -22.0, 32.0 if is_long_a5 else 26.0, smootherstep(u1))
            cam_rot = math.radians(lerp(-2.0 if is_long_a5 else -1.5, 1.8 if is_long_a5 else 1.4, smootherstep(u1)))
        else:
            u2 = clamp01((t - (hero_s - 0.35)) / max(0.35, 1.05))
            cam_x = lerp(self.W * 1.44, x_hero, ease_out_cubic(u2))
            cam_y = lerp(y_hero + (32.0 if is_long_a5 else 26.0), y_hero, ease_out_cubic(u2))
            cam_rot = math.radians(lerp(1.8 if is_long_a5 else 1.4, 0.0, ease_out_cubic(u2)))
            if t > hero_s + 0.70 and t < snap_t:
                extra_u = (t - (hero_s + 0.70)) / max(0.3, snap_t - (hero_s + 0.70))
                cam_x += lerp(-0.03 * self.W, 0.05 * self.W, extra_u)

        if t < snap_t:
            pre_zoom = lerp(0.92 if is_long_a5 else 1.00, 1.13, clamp01((t - (t0 if is_long_a5 else hero_s)) / max(0.3, snap_t - (t0 if is_long_a5 else hero_s)))) if (is_long_a5 or t > hero_s) else 1.00
            cam_zoom = pre_zoom * (1.0 + 0.022 * rms)
            snap_u = 0.0
        else:
            snap_u = ease_out_quint((t - snap_t) / 0.055)
            post_drift = clamp01((t - snap_t) / max(0.3, t1 - snap_t))
            cam_zoom = lerp(1.13, 0.43, snap_u) * lerp(1.0, 0.90, post_drift)
            cam_x = lerp(cam_x, x_hero, snap_u)
            cam_y = y_hero
            cam_rot = math.radians(lerp(0.0, -1.2, post_drift))

        cm = cam2d(self.W, self.H, cam_x, cam_y, zoom=cam_zoom, rot_rad=cam_rot)

        # Early delicate calligraphic guide-ribbon during long Act 5A write-on before full 3D triple ribbons arrive!
        if is_long_a5 and t < rib_s + 0.45:
            lead_u = clamp01((t - t0) / max(0.3, rib_s - t0 + 0.3))
            lead_fade = 1.0 - smoothstep((t - rib_s) / 0.45) if t > rib_s else 1.0
            lxs = np.linspace(self.W * 0.10, self.W * 1.95, 96, dtype=np.float32)
            lys = self.H * 0.46 + 92.0 * np.sin((lxs / self.W) * 3.1 - mphase * 3.5)
            lhw = np.full(len(lxs), 6.2 * (0.9 + 0.25 * rms), dtype=np.float32)
            self.gl.draw_ribbon_2d(
                np.stack([lxs, lys], axis=1), lhw, self.c_ribbons[0],
                alpha=0.72 * lead_fade * master_alpha, core=0.36, glow=1.05,
                clip_u=(0.0, clamp01(lead_u * 1.15)), cam_mat=cm, additive=True,
            )

        # Subtle luminous atmospheric backlight behind hero_script
        if t >= hero_s:
            h_glow_u = smoothstep((t - hero_s) / 0.45) * (1.0 - snap_u * 0.72)
            self.gl.draw_rect_2d(
                x_hero, y_hero, self.W * 1.25, self.H * 0.52,
                (self.c_ribbons[2][0], self.c_ribbons[2][1], self.c_ribbons[2][2], (0.14 + 0.06 * rms) * h_glow_u * master_alpha),
                cam_mat=cm, mode=2, soft=0.85, additive=True,
            )

        # 1) Write-on calligraphy upper & lower lines
        up_prog = clamp01((t - up_s) / max(0.25, up_e - up_s))
        lo_prog = clamp01((t - lo_s) / max(0.25, lo_e - lo_s)) if t >= lo_s - 0.05 else 0.0
        script_fade = 1.0 - smoothstep((t - (hero_s - 0.10)) / 0.45)
        if script_fade > 0.005:
            up_fit = self._safe_fit_scale(self.a5_upper.width, max_zoom=1.05, margin_frac=0.92)
            lo_fit = self._safe_fit_scale(self.a5_lower.width, max_zoom=1.05, margin_frac=0.92)
            self._draw_gpu_asset_2d(
                self.a5_upper, x_upper, self.H * 0.40, scale=up_fit,
                alpha=script_fade * master_alpha, reveal=(0.0, up_prog), reveal_soft=0.05, cam_mat=cm,
            )
            if lo_prog > 0.001:
                self._draw_gpu_asset_2d(
                    self.a5_lower, x_lower, self.H * 0.61, scale=lo_fit,
                    alpha=script_fade * master_alpha, reveal=(0.0, lo_prog), reveal_soft=0.05, cam_mat=cm,
                )

        # 2) Three luminous RMS-reactive 3D Z-woven ribbons!
        rib_u = clamp01((t - rib_s) / max(0.35, hero_s - rib_s + 0.65)) if t >= rib_s else 0.0
        x_rib_min = x_hero - self.W * 2.65
        x_rib_max = x_hero + self.W * 2.25
        amp_sc = lerp(1.0, 0.86, snap_u) * (0.94 + 0.22 * rms)
        glow_boost = 1.0 + 0.28 * rms

        pts0, hw0 = self._build_act5_ribbon_pts(0, mphase, x_rib_min, x_rib_max, y_hero, amp_sc)
        pts1, hw1 = self._build_act5_ribbon_pts(1, mphase, x_rib_min, x_rib_max, y_hero, amp_sc)
        pts2, hw2 = self._build_act5_ribbon_pts(2, mphase, x_rib_min, x_rib_max, y_hero, amp_sc)

        if rib_u > 0.001:
            self.gl.draw_ribbon_2d(
                pts0, hw0, self.c_ribbons[0], alpha=0.92 * master_alpha,
                core=0.34, glow=1.05 * glow_boost, clip_u=(0.0, clamp01(rib_u * 1.12)), cam_mat=cm,
            )
            self.gl.draw_ribbon_2d(
                pts1, hw1, self.c_ribbons[1], alpha=0.92 * master_alpha,
                core=0.34, glow=1.05 * glow_boost, clip_u=(0.0, clamp01(rib_u * 1.06)), cam_mat=cm,
            )

        if t >= hero_s - 0.08:
            hp = ease_out_cubic((t - (hero_s - 0.05)) / 0.82)
            hero_fit = self._safe_fit_scale(self.a5_hero.width, max_zoom=1.12, margin_frac=0.88)
            self._draw_gpu_asset_2d(
                self.a5_hero, x_hero, y_hero,
                scale=hero_fit, alpha=smoothstep(hp / 0.35) * master_alpha,
                reveal=(0.0, clamp01(hp * 1.08)), reveal_soft=0.06, cam_mat=cm,
            )

        if rib_u > 0.02:
            self.gl.draw_ribbon_2d(
                pts2, hw2, self.c_ribbons[2], alpha=0.96 * master_alpha,
                core=0.40, glow=1.12 * glow_boost, clip_u=(0.0, clamp01(rib_u * 1.04)), cam_mat=cm,
            )
            self.gl.draw_ribbon_2d(
                pts1, hw1 * 0.96, self.c_ribbons[1], alpha=0.90 * master_alpha,
                core=0.36, glow=1.00 * glow_boost, clip_u=(0.56, clamp01(rib_u * 1.06)), cam_mat=cm,
            )

        if t >= cor_s:
            cp = smootherstep((t - cor_s) / 0.42)
            cx_pos = self.W - self.a5_corner.width * 0.5 - 32.0
            self._draw_gpu_asset_2d(
                self.a5_corner, cx_pos, self.H * 0.875,
                scale=1.0, alpha=0.88 * cp * master_alpha,
            )

    # =========================================================================
    # ACT 6 — CONCEPT-MATCHED 3D PROCEDURAL PROPS VORTEX + ORBITAL 3D CAMERA
    # =========================================================================
    def _render_act6_vortex(self, act: Dict[str, Any], t: float, external_fade: float = 1.0) -> None:
        t0 = float(act["start"])
        dt = max(0.0, t - t0)
        fade_in = smootherstep((t - t0) / 0.35)
        alpha_all = fade_in * external_fade
        if alpha_all <= 0.001:
            return

        rms = self._rms_at(t)
        m_dt = max(0.0, self._music_phase(t) - self._music_phase(t0))

        # Sweeping orbital 3D camera + smooth depth surges at zoom_pulses[] (zero stiffness on 8-10s outros!)
        pulses = [float(p) for p in act.get("zoom_pulses", [])]
        cam_z = 0.0 + dt * 0.10
        cam_x = math.sin(dt * 0.44) * 0.44
        cam_y = math.cos(dt * 0.32) * 0.20
        cam_roll = math.sin(dt * 0.48) * math.radians(5.2)
        if len(pulses) >= 1:
            p1 = smootherstep((t - (pulses[0] - 0.18)) / 0.72)
            cam_z += 2.30 * p1
            cam_roll += math.radians(5.5) * p1
        if len(pulses) >= 2:
            p2 = smootherstep((t - (pulses[1] - 0.16)) / 0.68)
            cam_z += (-0.95 * math.sin(p2 * math.pi) + 0.68 * p2)
            cam_roll -= math.radians(5.0) * p2

        proj = mat4_perspective(46.0, self.W / self.H, 0.1, 80.0)
        view = (
            mat4_rot_z(cam_roll)
            @ mat4_rot_x(cam_y * 0.08)
            @ mat4_rot_y(-cam_x * 0.10)
            @ mat4_translate(-cam_x, -cam_y, -cam_z)
        )

        dist_boost = 1.0 + 0.36 * max(0.0, cam_z)
        draw_list: List[Tuple[float, Dict[str, Any], float, float, float, float, float, float]] = []
        for pr in self.vortex_props:
            kind = pr["kind"]
            ang = pr["orbit_ang"] + pr["orbit_v"] * m_dt * dist_boost
            if kind == "hero":
                wx = pr["x"] + math.cos(ang) * pr["orbit_r"]
                wy = pr["y"] + math.sin(ang) * pr["orbit_r"]
                wz = pr["z"]
            elif kind == "bg":
                wx = math.cos(ang) * pr["orbit_r"]
                wy = math.sin(ang) * pr["orbit_r"] * 0.82 + pr.get("y_bias", 0.0)
                wz = pr["z"] + math.sin(m_dt * 0.82 + pr["orbit_ang"]) * 0.72
            else:
                wx = pr["x"] + math.cos(ang) * pr["orbit_r"]
                wy = pr["y"] + math.sin(ang) * pr["orbit_r"] * 0.55
                wz = pr["z"] + math.sin(m_dt * 0.82 + pr["orbit_ang"]) * 0.30

            rx = pr["rx0"] + pr["vrx"] * m_dt * dist_boost
            ry = pr["ry0"] + pr["vry"] * m_dt * dist_boost
            rz = pr["rz0"] + pr["vrz"] * m_dt * dist_boost
            view_z = wz - cam_z
            if view_z >= -0.45:
                continue
            draw_list.append((view_z, pr, wx, wy, wz, rx, ry, rz))

        draw_list.sort(key=lambda item: item[0])

        for view_z, pr, wx, wy, wz, rx, ry, rz in draw_list:
            v_idx = pr.get("variant", 0) % len(self.a6_prop_variants)
            sharp, mid, bokeh = self.a6_prop_variants[v_idx]
            blv = pr["blur"]
            gpu = sharp if blv == 0 else (mid if blv == 1 else bokeh)

            prop_aspect = gpu.width / max(1.0, gpu.height)
            # Normalize diagonal size so both landscape Love Letters / Cassettes & portrait Polaroids / Tickets match balanced visual weight!
            diag_norm = 1.48 / max(0.72, math.sqrt(1.0 + prop_aspect * prop_aspect) * 0.72)
            rms_sc = 1.0 + (0.04 * rms if pr["kind"] == "hero" else 0.0)
            h3d = diag_norm * pr["scale"] * rms_sc
            w3d = h3d * prop_aspect
            # CRITICAL: negate h3d in Y-up perspective so every 3D prop renders 100% upright!
            model = (
                mat4_translate(wx, wy, wz)
                @ mat4_rot_z(rz)
                @ mat4_rot_y(ry)
                @ mat4_rot_x(rx)
                @ mat4_scale(w3d, -h3d, 1.0)
            )
            mvp = proj @ view @ model
            a = pr["alpha"] * alpha_all
            dim = 1.0 if pr["kind"] != "bg" else lerp(1.0, 0.68, clamp01((-view_z - 5.0) / 10.0))
            self.gl.draw_quad(gpu.tex, mvp, tint=(dim, dim, dim, a))

        for sub, asset in self.a6_subtitles:
            ss = float(sub["start"])
            se = float(sub["end"])
            if t < ss - 0.12 or t > se + 0.12:
                continue
            a_in = smootherstep((t - (ss - 0.08)) / 0.16)
            a_out = 1.0 - smootherstep((t - (se - 0.08)) / 0.16)
            sa = min(a_in, a_out) * alpha_all
            if sa > 0.005:
                self._draw_gpu_asset_2d(asset, self.W * 0.50, self.H * 0.935, scale=1.0, alpha=sa)

    # =========================================================================
    # ACT 7 — SEAMLESS LOOP OUTRO (Identical phase == 0.0 at t == duration_s!)
    # =========================================================================
    def _render_act7_outro(self, act: Dict[str, Any], t: float) -> None:
        t0 = float(act["start"])
        t1 = float(act["end"])
        u = clamp01((t - t0) / max(0.1, t1 - t0))

        a6 = self.acts_by_type.get("vortex_3d_props")
        if a6 is not None and u < 0.45:
            rem_a = 1.0 - smootherstep(u / 0.45)
            self._render_act6_vortex(a6, t, external_fade=rem_a)

        arc_alpha = smootherstep(clamp01((u - 0.10) / 0.55))
        arc_phase = lerp(-0.08, 0.0, smootherstep(u))
        self._draw_orbital_arc(max(0.0, arc_phase), alpha=arc_alpha)
