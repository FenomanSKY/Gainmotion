"""[Modified by Gemini - 2026-12-05] Manifest loading, persistent 3D world layout, and continuous one-take camera choreography."""
from dataclasses import dataclass, field
import json
import math
from pathlib import Path
import re

import numpy as np

from camera3d import CameraRig3D, CameraState, mat4_model, rot_xyz_matrix
from plates import NAMES
from typography import random_ranks


COLORS = dict(
    bg_hex="#0D0E0E",
    text_hex="#FDFCFA",
    halation_hex="#7DE3CC",
    burn_warm_hex="#CBB8AE",
    clip_tint_hex="#5B706B",
    eye_tint_hex="#B8AEA8",
)
KINDS = {
    "beat_flash": "words",
    "split_glide": "words",
    "whip_pan": "words",
    "stacked_waterfall": "lines",
    "scattered_finale": "lines",
    "step_push": "steps",
    "hero_flashback": None,
    "eye_scramble": None,
    "dark_breath": None,
    "projector_roll": "words",
    "darkroom_interlude": None,
    "duet_echo": "lines",
    "crescendo_strobe": "beats",
    "editorial_spread": None,
    "silver_coda": None,
    "sculpture_3d": None,
    "editorial_2d_print": "lines",
}


def asset(manifest: Path, filename: str) -> Path:
    path = Path(filename).expanduser()
    return path if path.is_absolute() else (manifest.parent / path).resolve()


def _validate_clip(path: Path, clip: dict):
    if clip.get("footage_path"):
        clip["footage_path"] = str(asset(path, clip["footage_path"]))
        if not Path(clip["footage_path"]).is_file():
            raise FileNotFoundError(clip["footage_path"])
    elif clip.get("plate") is not None and clip.get("plate") not in NAMES:
        raise ValueError(f"Unknown plate: {clip.get('plate')}")


def load_score(path, previews=False):
    path = Path(path).resolve()
    cfg = json.loads(path.read_text(encoding="utf-8-sig"))
    for key, default in (("width", 1440), ("height", 1080), ("fps", 60)):
        value = cfg.setdefault(key, default)
        if type(value) is not int or value < 1 or (key != "fps" and (value < 4 or value % 2)):
            raise ValueError(f"Invalid {key}: {value}")
    duration = cfg["duration_s"]
    if not math.isfinite(duration) or duration <= 0 or abs(duration * cfg["fps"] - round(duration * cfg["fps"])) > 1e-5:
        raise ValueError("Duration must end on a frame boundary")
    cfg.setdefault("camera_mode", "3d_onetake")
    if cfg["camera_mode"] not in ("3d_onetake", "2d_classic"):
        raise ValueError(f"Invalid camera_mode: {cfg['camera_mode']}")
    cfg.setdefault("hybrid_2d_on_footage", True)
    cfg.setdefault("extrude_depth", 0.095)
    cfg.setdefault("extrude_slices", 20)
    cfg.setdefault("dust_count", 64)
    theme = cfg["theme"] = {**COLORS, "grain_amount": 0.022, "halation_strength": 1.0, **cfg.get("theme", {})}
    if not all(re.fullmatch(r"#[0-9a-fA-F]{6}", theme[k]) for k in COLORS):
        raise ValueError("Expected six-digit theme colors")
    if not cfg.get("segments"):
        raise ValueError("Empty timeline")

    def readable_text(item, key="text", indices="swash_indices"):
        txt = item[key]
        if not txt.strip() or any(not c.isprintable() for c in txt):
            raise ValueError("Expected printable text")
        if any(type(i) is not int or not 0 <= i < len(txt) for i in item.get(indices, [])):
            raise ValueError(f"Invalid swash index in {txt}")

    last = -1.0
    for seg in cfg["segments"]:
        start, end = seg["start_s"], seg["end_s"]
        if not 0 <= start < end <= duration + 0.00001 or start < last:
            raise ValueError(f"Invalid segment times: {seg.get('id')}")
        last = start
        kind = seg["type"]
        if kind not in KINDS:
            raise ValueError(f"Unknown segment type: {kind}")
        collection = KINDS[kind]
        if collection:
            if not seg.get(collection):
                raise ValueError(f"{kind} requires {collection}")
            for item in seg[collection]:
                if item.get("text"):
                    readable_text(item)
                if "start_s" in item and item["start_s"] >= item["end_s"]:
                    raise ValueError("Invalid word interval")
                if item.get("plate") or item.get("footage_path"):
                    _validate_clip(path, item)
        if kind in ("hero_flashback", "editorial_spread"):
            readable_text(seg, "hero_text", "hero_swash_indices")
            for item in seg.get("satellites", []):
                readable_text(item)
            for item in seg.get("ribbons", []):
                readable_text(item)
        if kind in ("eye_scramble", "silver_coda"):
            readable_text(seg)
        if kind == "darkroom_interlude":
            for cap in seg.get("captions", []):
                readable_text(cap)
        if kind == "sculpture_3d":
            for item in seg.get("lines", []):
                if item.get("text"):
                    readable_text(item)
            for mono in seg.get("monoliths", []):
                if mono.get("text"):
                    readable_text(mono)
        if seg.get("plate") or seg.get("footage_path"):
            _validate_clip(path, seg)
        for clip in seg.get("clips", []):
            _validate_clip(path, clip)
        if kind == "eye_scramble" and not seg.get("footage_path") and seg.get("plate") not in NAMES:
            raise ValueError("Unknown plate")
    if not previews:
        cfg["audio_path"] = str(asset(path, cfg["audio_path"]))
        if not Path(cfg["audio_path"]).is_file():
            raise FileNotFoundError(cfg["audio_path"])
    return cfg


def unit(t: float) -> float:
    return min(1.0, max(0.0, t))


def ease(t: float) -> float:
    t = unit(t)
    return t * t * (3.0 - 2.0 * t)


def ease_out_cubic(t: float) -> float:
    u = 1.0 - unit(t)
    return 1.0 - u * u * u


@dataclass
class Look:
    plate: int = -1
    plate_alpha: float = 1.0
    footage: str = ""
    footage_offset_s: float = 0.0
    footage_speed: float = 1.0
    footage_gain: float = 1.0
    footage_crop: tuple = (0.5, 0.5, 1.0)
    use_eye_tint: bool = False
    age: float = 0.0
    white: float = 0.0
    inverse: int = 0   # 1 whole, 2 left, 3 right, 4 top, 5 bottom, 6 radial iris
    gain: float = 1.0
    burn: float = 0.0
    burn_dir: int = 1
    blur: float = 0.0
    blur_y: float = 0.0
    wrap: int = 0
    breath: float = 0.0
    split_prism: float = 0.0
    letterbox: float = 0.0
    iris_vignette: float = 0.0
    warmth: float = 0.0
    gate_weave: float = 0.0


@dataclass
class WordNode3D:
    """A persistent 3D extruded typography sculpture placed in continuous darkroom world space."""
    text: str
    swash_indices: tuple
    font_style: str
    size_rel: float
    tracking_extra: float
    pos: np.ndarray            # 3D world anchor (x, y, z)
    yaw: float = 0.0
    pitch: float = 0.0
    roll: float = 0.0
    scale_x: float = 1.0
    scale_y: float = 1.0
    extrude_depth: float = 0.042
    visible_start_s: float = 0.0
    visible_end_s: float = 1.0
    reveal_start_s: float = 0.0
    reveal_dur_s: float = 0.18
    fade_in_s: float = 0.12
    fade_out_s: float = 0.36
    base_opacity: float = 1.0
    scramble_seed: int | None = None
    scramble_offset: int = 0
    scramble_total: int = 0
    reverse_reveal: bool = False
    softness: float = 0.65
    max_w_frac: float = 0.80
    # Dynamic micro-motion inside its own 3D anchor (e.g. subtle float or ribbon slide)
    drift_local: tuple[float, float, float] = (0.0, 0.0, 0.0)
    active_start_s: float = 0.0
    active_end_s: float = 1.0
    face_gain: float = 1.0
    near_fade_min: float = 0.24
    near_fade_span: float = 0.61


@dataclass
class RenderItem3D:
    word: object
    model: np.ndarray
    normal: np.ndarray
    center: np.ndarray
    depth: float
    reveal: float
    opacity: float
    coc: float
    rank: list | None = None
    rank_count: int | None = None
    reverse_reveal: bool = False
    softness: float = 0.65
    face_gain: float = 1.0


class World3D:
    """Persistent 3D typography sculpture & continuous one-take PCHIP camera graph for any Skill #11 manifest."""

    def __init__(self, cfg: dict, types):
        self.cfg = cfg
        self.types = types
        self.w, self.h = cfg["width"], cfg["height"]
        self.aspect = self.w / self.h
        self.fov_base = 42.0
        self.d_read = 2.65
        # Exact visible frustum height & width at d_read so typography proportions match 1:1 with cinema framing
        self.vis_h = 2.0 * self.d_read * math.tan(math.radians(self.fov_base) * 0.5)
        self.vis_w = self.vis_h * self.aspect
        self.world_per_px = self.vis_h / self.h
        self.default_depth = float(cfg.get("extrude_depth", 0.095))
        self.hybrid_2d_on_footage = bool(cfg.get("hybrid_2d_on_footage", True))

        self.nodes: list[WordNode3D] = []
        self.cam_keys: list[tuple[float, list[float], list[float], float, float]] = []
        self._build_world()
        self.rig = CameraRig3D(self.cam_keys, self.aspect)
        self.dust = self._build_dust(int(cfg.get("dust_count", 48)))

    def _cam_pos_from_orbit(self, tgt: np.ndarray, yaw: float, pitch: float, dist: float) -> list[float]:
        """Compute camera world position looking at tgt from spherical offset (yaw around Y, pitch around X)."""
        rot = rot_xyz_matrix(yaw, pitch, 0.0)
        offset = rot @ np.array([0.0, 0.0, dist], dtype=np.float32)
        return (tgt + offset).tolist()

    def _add_key(self, t: float, tgt: np.ndarray, yaw: float, pitch: float, dist: float, roll: float, fov: float = 42.0):
        t_clamped = max(0.0, min(self.cfg["duration_s"], float(t)))
        self.cam_keys.append((t_clamped, self._cam_pos_from_orbit(tgt, yaw, pitch, dist), tgt.tolist(), float(roll), float(fov)))

    def _fit_scale(self, text: str, swashes: tuple, style: str, size_rel: float, tracking: float, max_w_frac: float, zoom: float = 1.0) -> float:
        word = self.types.word(text, swashes, style, size_rel, tracking)
        if max_w_frac > 0.0 and word.width > 1.0:
            w_world = word.width * self.world_per_px * zoom
            max_world = max_w_frac * self.vis_w
            if w_world > max_world:
                return zoom * (max_world / w_world)
        return zoom

    def _build_dust(self, count: int) -> np.ndarray:
        """Populate delicate persistent 3D silver dust motes spanning the camera's 3D path."""
        if count <= 0:
            return np.zeros((0, 4), dtype=np.float32)
        rng = np.random.default_rng(7411)
        # Sample points along the camera's 3D corridor so dust exists everywhere the camera flies
        ts = np.linspace(0.0, self.cfg["duration_s"], max(12, count))
        pts = []
        for i in range(count):
            t0 = float(ts[i % len(ts)])
            st = self.rig.sample(t0)
            c = st.target
            ox = rng.uniform(-2.6, 2.6)
            oy = rng.uniform(-1.6, 1.6)
            oz = rng.uniform(-2.2, 2.2)
            rad = rng.uniform(0.010, 0.026)
            pts.append([c[0] + ox, c[1] + oy, c[2] + oz, rad])
        return np.asarray(pts, dtype=np.float32)

    def _build_world(self):
        # Continuous 3D cursor advancing seamlessly through darkroom space (zero teleports!)
        cursor = np.array([0.0, 0.0, 0.0], dtype=np.float32)
        dur_total = float(self.cfg["duration_s"])
        segs = self.cfg["segments"]

        for s_idx, seg in enumerate(segs):
            kind = seg["type"]
            t0, t1 = float(seg["start_s"]), float(seg["end_s"])
            span = max(0.05, t1 - t0)
            depth = float(seg.get("extrude_depth", self.default_depth))
            # Determine next segment start for smooth persistent tail overlap
            next_t0 = float(segs[s_idx + 1]["start_s"]) if s_idx + 1 < len(segs) else dur_total
            has_burn = bool(seg.get("exit_burn"))
            burn_peak = float(seg["exit_burn"]["peak_s"]) if has_burn else None

            # Advance cursor smoothly along -Z into a fresh uncluttered 3D room for each act
            if s_idx > 0:
                if kind == "projector_roll":
                    cursor = cursor + np.array([0.35, 0.45, -2.6], dtype=np.float32)
                elif kind in ("whip_pan", "split_glide"):
                    cursor = cursor + np.array([0.65, 0.08, -2.7], dtype=np.float32)
                elif kind == "silver_coda":
                    cursor = cursor + np.array([0.0, 0.10, -2.8], dtype=np.float32)
                else:
                    alt = 0.45 if (s_idx % 2 == 0) else -0.45
                    cursor = cursor + np.array([alt, 0.05 * ((s_idx % 3) - 1), -2.6], dtype=np.float32)

            if kind == "beat_flash":
                words = seg["words"]
                for wi, item in enumerate(words):
                    ws, we = float(item["start_s"]), float(item["end_s"])
                    wspan = max(0.08, we - ws)
                    sign = -1.0 if (wi % 2 == 0) else 1.0
                    pos = cursor + np.array([sign * 0.24, (0.08 if wi % 2 == 0 else -0.06), -wi * 1.45], dtype=np.float32)
                    word_yaw = sign * 0.14
                    word_pitch = -0.04 if wi % 2 == 0 else 0.05
                    sc = self._fit_scale(item["text"], tuple(item.get("swash_indices", [])),
                                         item.get("font_style", "serif_swash"), item.get("size_rel", 0.085), 0.0, 0.76, 1.12)
                    v_end = min(dur_total, we + 0.65)
                    if burn_peak is not None and wi == len(words) - 1:
                        v_end = min(v_end, burn_peak)
                    self.nodes.append(WordNode3D(
                        text=item["text"], swash_indices=tuple(item.get("swash_indices", [])),
                        font_style=item.get("font_style", "serif_swash"), size_rel=item.get("size_rel", 0.085),
                        tracking_extra=0.0, pos=pos, yaw=word_yaw, pitch=word_pitch, roll=0.0,
                        scale_x=sc, scale_y=sc, extrude_depth=depth * 1.15,
                        visible_start_s=max(0.0, ws - 0.48), visible_end_s=v_end,
                        reveal_start_s=ws, reveal_dur_s=0.04, fade_in_s=0.14, fade_out_s=0.38,
                        active_start_s=ws, active_end_s=we,
                    ))
                    # Smooth zero-pinch roller-coaster Z-fly-through (no mid-word stall, no violent whip teleport!)
                    if wi == 0 and s_idx == 0:
                        self._add_key(0.0, pos, word_yaw - 0.44 * sign, word_pitch - 0.08, self.d_read + 0.58, -0.075 * sign, 42.0)
                    if wspan < 0.44:
                        self._add_key(ws + 0.48 * wspan, pos, word_yaw - 0.24 * sign, word_pitch, self.d_read - 0.08, -0.045 * sign, 42.5)
                    else:
                        self._add_key(ws + 0.26 * wspan, pos, word_yaw - 0.34 * sign, word_pitch - 0.06, self.d_read + 0.16, -0.060 * sign, 42.0)
                        self._add_key(we - 0.24 * wspan, pos, word_yaw + 0.28 * sign, word_pitch + 0.07, self.d_read - 0.34, 0.062 * sign, 43.5)
                cursor = cursor + np.array([0.0, 0.0, -(len(words) - 1) * 1.45], dtype=np.float32)

            elif kind == "stacked_waterfall":
                lines = seg["lines"]
                anchor = cursor.copy()
                z_start = float(seg.get("zoom_start", 0.86))
                z_end = min(1.34, float(seg.get("zoom_end", 1.28)))
                n_lines = max(1, len(lines))
                mean_y = sum(float(l.get("y_rel", 0.5)) for l in lines) / n_lines
                for row, line in enumerate(lines):
                    frac = (row / max(1, n_lines - 1)) - 0.5
                    z_off = -frac * 0.32
                    persp_comp = (self.d_read - z_off) / self.d_read
                    ly = -(float(line.get("y_rel", 0.5)) - mean_y) * self.vis_h * 1.14 * persp_comp
                    lx = float(line.get("x_offset_rel", 0.0)) * self.vis_w * 0.88 * persp_comp
                    pos = anchor + np.array([lx, ly, z_off], dtype=np.float32)
                    sc = self._fit_scale(line["text"], tuple(line.get("swash_indices", [])),
                                         line.get("font_style", "serif_swash"), line.get("size_rel", 0.10), 0.0, 0.74, 0.96)
                    rs = float(line["reveal_start_s"])
                    rd = float(line.get("reveal_dur_s", 0.28))
                    v_end = burn_peak if burn_peak is not None else min(dur_total, t1 + 0.48)
                    self.nodes.append(WordNode3D(
                        text=line["text"], swash_indices=tuple(line.get("swash_indices", [])),
                        font_style=line.get("font_style", "serif_swash"), size_rel=line.get("size_rel", 0.10),
                        tracking_extra=0.0, pos=pos, yaw=0.0, pitch=0.0, roll=0.0,
                        scale_x=sc, scale_y=sc, extrude_depth=depth * 1.15,
                        visible_start_s=max(t0 - 0.12, rs - 0.08), visible_end_s=v_end,
                        reveal_start_s=rs, reveal_dur_s=rd, fade_in_s=0.08, fade_out_s=0.26,
                        drift_local=(0.0, 0.025 * frac, 0.0), active_start_s=rs, active_end_s=t1,
                    ))
                d0 = self.d_read / max(0.82, z_start * 0.96) + 0.18
                d1 = self.d_read / max(0.95, min(1.16, z_end * 0.86)) - 0.22
                self._add_key(t0 + 0.14 * span, anchor + np.array([0.0, 0.14, 0.0], np.float32), -0.42, -0.11, d0, -0.075, 42.0)
                self._add_key(t0 + 0.52 * span, anchor, 0.18, -0.02, (d0 + d1) * 0.5, 0.028, 42.0)
                self._add_key(t1 - 0.12 * span, anchor + np.array([0.0, -0.06, 0.0], np.float32), 0.40, 0.09, d1, 0.070, 43.5)

            elif kind == "split_glide":
                words = seg["words"]
                for wi, item in enumerate(words):
                    ws, we = float(item["start_s"]), float(item["end_s"])
                    wspan = max(0.08, we - ws)
                    step_x = 2.30
                    pos = cursor + np.array([wi * step_x, 0.08 * math.sin(wi * 1.3), -wi * 0.62], dtype=np.float32)
                    word_yaw = 0.16 - wi * 0.14
                    sc = self._fit_scale(item["text"], tuple(item.get("swash_indices", [])),
                                         item.get("font_style", "serif_swash"), item.get("size_rel", 0.13), 0.0, 0.76, 1.12)
                    v_end = min(dur_total, we + 0.60)
                    if burn_peak is not None and wi == len(words) - 1:
                        v_end = min(v_end, burn_peak)
                    self.nodes.append(WordNode3D(
                        text=item["text"], swash_indices=tuple(item.get("swash_indices", [])),
                        font_style=item.get("font_style", "serif_swash"), size_rel=item.get("size_rel", 0.13),
                        tracking_extra=0.0, pos=pos, yaw=word_yaw, pitch=0.0, roll=0.0,
                        scale_x=sc, scale_y=sc, extrude_depth=depth * 1.20,
                        visible_start_s=max(t0 - 0.24, ws - 0.42), visible_end_s=v_end,
                        reveal_start_s=ws, reveal_dur_s=float(item.get("reveal_dur_s", 0.22)) if wi == 0 else 0.08,
                        fade_in_s=0.14, fade_out_s=0.34, active_start_s=ws, active_end_s=we,
                    ))
                    self._add_key(ws + 0.22 * wspan, pos, word_yaw - 0.34, -0.06, self.d_read + 0.12, -0.072, 42.0)
                    self._add_key(we - 0.20 * wspan, pos, word_yaw + 0.32, 0.06, self.d_read - 0.22, 0.065, 43.0)
                cursor = cursor + np.array([(len(words) - 1) * 2.30, 0.0, -(len(words) - 1) * 0.62], dtype=np.float32)

            elif kind in ("hero_flashback", "editorial_spread"):
                anchor = cursor.copy()
                h_style = seg.get("hero_font_style", "hero_sans_swash")
                h_sw = tuple(seg.get("hero_swash_indices", []))
                h_sz = float(seg["hero_size_rel"])
                h_sc = self._fit_scale(seg["hero_text"], h_sw, h_style, h_sz, 0.0, 0.70, 0.86)
                v_end_hero = burn_peak if burn_peak is not None else t1
                self.nodes.append(WordNode3D(
                    text=seg["hero_text"], swash_indices=h_sw, font_style=h_style, size_rel=h_sz,
                    tracking_extra=0.0, pos=anchor, yaw=0.0, pitch=0.0, roll=0.0,
                    scale_x=h_sc, scale_y=h_sc, extrude_depth=depth * 1.55,
                    visible_start_s=max(0.0, t0 - 0.08), visible_end_s=v_end_hero,
                    reveal_start_s=t0, reveal_dur_s=float(seg.get("hero_reveal_s", 0.34)),
                    fade_in_s=0.06, fade_out_s=0.10, active_start_s=t0, active_end_s=t1,
                ))
                for sat in seg.get("satellites", []):
                    st_style = sat.get("style", "sans_upper")
                    obj = self.types.word(sat["text"], tuple(sat.get("swash_indices", [])), st_style, sat["size_rel"])
                    desired = sat.get("width_rel", obj.width / self.w) * self.w
                    sx = desired / max(1.0, obj.width)
                    px_rel = (sat["x_rel"] + desired / (2.0 * self.w) - 0.045 if st_style == "sans_justified" else sat["x_rel"] - 0.026) - 0.5
                    base_py = (sat["y_rel"] - 0.036 if st_style == "sans_upper" else sat["y_rel"] + 0.009) - 0.5
                    py_rel = base_py + (-0.052 if base_py < 0.0 else 0.052)
                    z_sat = 0.18
                    comp = (self.d_read - z_sat) / self.d_read
                    spos = anchor + np.array([px_rel * self.vis_w * comp, -py_rel * self.vis_h * comp, z_sat], dtype=np.float32)
                    rs = float(sat.get("reveal_start_s", t0))
                    self.nodes.append(WordNode3D(
                        text=sat["text"], swash_indices=tuple(sat.get("swash_indices", [])),
                        font_style=st_style, size_rel=sat["size_rel"], tracking_extra=0.0,
                        pos=spos, yaw=0.0, pitch=0.0, roll=0.0,
                        scale_x=sx * 0.86, scale_y=0.86, extrude_depth=depth * 0.65,
                        visible_start_s=max(t0, rs - 0.04), visible_end_s=v_end_hero,
                        reveal_start_s=rs, reveal_dur_s=float(sat.get("reveal_dur_s", 0.28)),
                        fade_in_s=0.05, fade_out_s=0.08, active_start_s=rs, active_end_s=t1,
                    ))
                for rib in seg.get("ribbons", []):
                    rs = float(rib.get("start_s", t0))
                    re_ = float(rib.get("end_s", t1))
                    ry = -(float(rib.get("y_rel", 0.22)) - 0.5) * self.vis_h
                    rpos = anchor + np.array([(float(rib.get("x_rel", 0.5)) - 0.5) * self.vis_w, ry, 0.30], dtype=np.float32)
                    self.nodes.append(WordNode3D(
                        text=rib["text"], swash_indices=tuple(rib.get("swash_indices", [])),
                        font_style=rib.get("font_style", "sans_upper"), size_rel=rib["size_rel"],
                        tracking_extra=float(rib.get("tracking_extra", 0.28)),
                        pos=rpos, yaw=0.0, pitch=0.0, roll=0.0,
                        scale_x=0.90, scale_y=0.90, extrude_depth=depth * 0.55,
                        visible_start_s=rs, visible_end_s=min(re_, v_end_hero),
                        reveal_start_s=rs, reveal_dur_s=float(rib.get("reveal_dur_s", 0.28)),
                        base_opacity=float(rib.get("opacity", 0.84)),
                        drift_local=(float(rib.get("slide_dx", 0.12)) * self.vis_w, 0.0, 0.0),
                        active_start_s=rs, active_end_s=re_,
                    ))
                # If clips start mid-segment (e.g. void 3D intro -> white flash -> 2D footage montage),
                # focus the 3D orbital approach across the void intro so it match-cuts cleanly into 2D on the flash!
                clips = seg.get("clips", [])
                void_end = min((float(c["start_s"]) for c in clips), default=t1)
                if void_end > t0 + 0.25 and void_end < t1 - 0.25:
                    vspan = void_end - t0
                    self._add_key(t0 + 0.12 * vspan, anchor, -0.40, -0.09, self.d_read + 0.36, -0.070, 42.0)
                    self._add_key(void_end - 0.04 * vspan, anchor, -0.08, 0.02, self.d_read - 0.16, -0.008, 42.0)
                    self._add_key(t1 - 0.04 * span, anchor + np.array([0.0, 0.0, -0.45], np.float32), 0.16, 0.04, self.d_read - 0.35, 0.035, 43.0)
                else:
                    self._add_key(t0 + 0.08 * span, anchor, -0.44, -0.10, self.d_read + 0.44, -0.082, 42.0)
                    self._add_key(t0 + 0.48 * span, anchor, -0.16, 0.05, self.d_read + 0.02, 0.025, 41.5)
                    self._add_key(t1 - 0.14 * span, anchor, 0.42, 0.09, self.d_read - 0.34, 0.082, 43.0)
                    self._add_key(t1 - 0.02 * span, anchor + np.array([0.0, 0.0, -0.55], np.float32), 0.46, 0.09, self.d_read - 0.78, 0.088, 45.0)

            elif kind == "whip_pan":
                words = seg["words"]
                step_x = 2.35
                for wi, item in enumerate(words):
                    ws, we = float(item["start_s"]), float(item["end_s"])
                    wspan = max(0.08, we - ws)
                    pos = cursor + np.array([wi * step_x, 0.07 * (1 if wi % 2 == 0 else -1), -wi * 0.45], dtype=np.float32)
                    wyaw = 0.14 if wi % 2 == 0 else -0.14
                    sc = self._fit_scale(item["text"], tuple(item.get("swash_indices", [])),
                                         item.get("font_style", "serif_swash"), item.get("size_rel", 0.105), 0.0, 0.76, 1.08)
                    v_end = min(dur_total, we + 0.60)
                    if burn_peak is not None and wi == len(words) - 1:
                        v_end = min(v_end, burn_peak)
                    self.nodes.append(WordNode3D(
                        text=item["text"], swash_indices=tuple(item.get("swash_indices", [])),
                        font_style=item.get("font_style", "serif_swash"), size_rel=item.get("size_rel", 0.105),
                        tracking_extra=0.0, pos=pos, yaw=wyaw, pitch=0.0, roll=0.0,
                        scale_x=sc, scale_y=sc, extrude_depth=depth * 1.25,
                        visible_start_s=max(t0 - 0.20, ws - 0.38), visible_end_s=v_end,
                        reveal_start_s=ws - 0.06, reveal_dur_s=0.08, fade_in_s=0.10, fade_out_s=0.34,
                        active_start_s=ws, active_end_s=we,
                    ))
                    self._add_key(ws + 0.22 * wspan, pos, wyaw - 0.34, -0.06, self.d_read + 0.12, -0.078, 42.0)
                    self._add_key(we - 0.20 * wspan, pos, wyaw + 0.34, 0.06, self.d_read - 0.20, 0.072, 43.0)
                cursor = cursor + np.array([(len(words) - 1) * step_x, 0.0, -(len(words) - 1) * 0.45], dtype=np.float32)

            elif kind == "step_push":
                steps = seg["steps"]
                for si, item in enumerate(steps):
                    ws, we = float(item["start_s"]), float(item["end_s"])
                    wspan = max(0.08, we - ws)
                    sign = -1.0 if si % 2 == 0 else 1.0
                    pos = cursor + np.array([sign * 0.16, 0.05 * sign, -si * 1.45], dtype=np.float32)
                    sc = self._fit_scale(item["text"], tuple(item.get("swash_indices", [])),
                                         "sans_bold", item.get("size_rel", 0.03), 0.0, 0.78, 1.32)
                    v_end = min(dur_total, we + 0.55)
                    if burn_peak is not None and si == len(steps) - 1:
                        v_end = min(v_end, burn_peak)
                    self.nodes.append(WordNode3D(
                        text=item["text"], swash_indices=tuple(item.get("swash_indices", [])),
                        font_style="sans_bold", size_rel=item.get("size_rel", 0.03),
                        tracking_extra=0.0, pos=pos, yaw=sign * 0.12, pitch=0.0, roll=0.0,
                        scale_x=sc, scale_y=sc, extrude_depth=depth * (0.95 + 0.22 * si),
                        visible_start_s=max(t0 - 0.12, ws - 0.32), visible_end_s=v_end,
                        reveal_start_s=ws, reveal_dur_s=0.03, fade_in_s=0.06, fade_out_s=0.30,
                        active_start_s=ws, active_end_s=we,
                    ))
                    g = float(item.get("growth_end", 1.04))
                    if wspan < 0.42:
                        self._add_key(ws + 0.48 * wspan, pos, -sign * 0.22, 0.0, self.d_read - 0.05, sign * 0.05, 42.5)
                    else:
                        self._add_key(ws + 0.24 * wspan, pos, -sign * 0.28, -0.05, self.d_read + 0.16, sign * 0.058, 42.0)
                        self._add_key(we - 0.22 * wspan, pos, sign * 0.30, 0.05, self.d_read / max(1.02, g) - 0.22, -sign * 0.050, 43.0)
                cursor = cursor + np.array([0.0, 0.0, -(len(steps) - 1) * 1.45], dtype=np.float32)

            elif kind == "eye_scramble":
                anchor = cursor.copy()
                sc = self._fit_scale(seg["text"], tuple(seg.get("swash_indices", [])), "sans_bold", seg.get("size_rel", 0.03), 0.0, 0.80, 1.38)
                n_chars = sum(not c.isspace() for c in seg["text"])
                self.nodes.append(WordNode3D(
                    text=seg["text"], swash_indices=tuple(seg.get("swash_indices", [])),
                    font_style="sans_bold", size_rel=seg.get("size_rel", 0.03), tracking_extra=0.0,
                    pos=anchor, yaw=0.0, pitch=0.0, roll=0.0,
                    scale_x=sc, scale_y=sc, extrude_depth=depth * 1.20,
                    visible_start_s=t0, visible_end_s=burn_peak if burn_peak is not None else t1,
                    reveal_start_s=float(seg.get("scramble_start_s", t0)),
                    reveal_dur_s=float(seg.get("scramble_dur_s", 0.44)),
                    fade_in_s=0.05, fade_out_s=float(seg.get("fade_out_s", 0.14)),
                    scramble_seed=int(seg.get("seed", 0)), scramble_offset=0, scramble_total=n_chars,
                    active_start_s=t0, active_end_s=t1,
                ))
                # Asymmetric sculptural 3D orbit keeping metallic silver bevel clearly visible even at segment midpoint!
                self._add_key(t0 + 0.08 * span, anchor, 0.44, 0.09, self.d_read + 0.26, -0.082, 42.0)
                self._add_key(t0 + 0.52 * span, anchor, 0.20, 0.02, self.d_read - 0.04, 0.015, 41.5)
                self._add_key(t1 - 0.08 * span, anchor, -0.28, -0.08, self.d_read - 0.34, 0.078, 40.8)

            elif kind == "dark_breath":
                anchor = cursor + np.array([0.18, 0.06, -0.95], dtype=np.float32)
                self._add_key(t0 + 0.50 * span, anchor, -0.12, 0.04, self.d_read + 0.14, -0.050, 42.0)
                cursor = anchor

            elif kind == "scattered_finale":
                anchor = cursor.copy()
                lines = seg["lines"]
                counts = [sum(not c.isspace() for c in l["text"]) for l in lines]
                total = sum(counts)
                seed = int(seg.get("seed", 0))
                offset = 0
                for li, (line, cnt) in enumerate(zip(lines, counts)):
                    z_off = 0.16 if li == 0 else -0.16
                    persp_comp = (self.d_read - z_off) / self.d_read
                    ly = -(float(line.get("y_rel", 0.5)) - 0.5) * self.vis_h * 1.12 * persp_comp
                    sc = self._fit_scale(line["text"], tuple(line.get("swash_indices", [])),
                                         line.get("font_style", "sans_bold"), line["size_rel"], 0.0, 0.76, 1.00)
                    self.nodes.append(WordNode3D(
                        text=line["text"], swash_indices=tuple(line.get("swash_indices", [])),
                        font_style=line.get("font_style", "sans_bold"), size_rel=line["size_rel"],
                        tracking_extra=0.0, pos=anchor + np.array([0.0, ly, z_off], np.float32),
                        scale_x=sc, scale_y=sc, extrude_depth=depth * 1.18,
                        visible_start_s=t0, visible_end_s=burn_peak if burn_peak is not None else min(dur_total, t1 + 0.35),
                        reveal_start_s=float(seg.get("scramble_start_s", t0)),
                        reveal_dur_s=float(seg.get("scramble_dur_s", 0.75)),
                        fade_in_s=0.04, fade_out_s=0.26,
                        scramble_seed=seed, scramble_offset=offset, scramble_total=total,
                        active_start_s=t0, active_end_s=t1,
                    ))
                    offset += cnt
                climax = seg.get("climax_invert")
                self._add_key(t0 + 0.10 * span, anchor, 0.38, 0.08, self.d_read + 0.30, -0.072, 42.0)
                if climax:
                    ct = float(climax["start_s"])
                    self._add_key(max(t0 + 0.36 * span, ct - 0.16), anchor, -0.26, -0.06, self.d_read - 0.04, 0.058, 42.0)
                    self._add_key(min(t1 - 0.04, ct + 0.06), anchor, -0.18, 0.02, self.d_read - 0.42, 0.032, 43.0)
                else:
                    self._add_key(t1 - 0.10 * span, anchor, -0.34, -0.07, self.d_read - 0.24, 0.065, 42.0)

            elif kind == "projector_roll":
                # Silky continuous vertical 3D crane drop shaft down the dark corridor!
                direction = float(seg.get("direction", 1.0))
                words = seg["words"]
                step_y = -1.78 * (1.0 if direction >= 0 else -1.0)
                for wi, item in enumerate(words):
                    ws, we = float(item["start_s"]), float(item["end_s"])
                    wspan = max(0.08, we - ws)
                    pos = cursor + np.array([0.16 * (1 if wi % 2 == 0 else -1), wi * step_y, -wi * 0.44], dtype=np.float32)
                    wpitch = 0.10 if direction >= 0 else -0.10
                    wyaw = 0.10 if wi % 2 == 0 else -0.10
                    sc = self._fit_scale(item["text"], tuple(item.get("swash_indices", [])),
                                         item.get("font_style", "serif_swash"), item.get("size_rel", 0.115), 0.0, 0.76, 1.08)
                    v_end = min(dur_total, we + 0.65)
                    if burn_peak is not None and wi == len(words) - 1:
                        v_end = min(v_end, burn_peak)
                    self.nodes.append(WordNode3D(
                        text=item["text"], swash_indices=tuple(item.get("swash_indices", [])),
                        font_style=item.get("font_style", "serif_swash"), size_rel=item.get("size_rel", 0.115),
                        tracking_extra=0.0, pos=pos, yaw=wyaw, pitch=wpitch, roll=0.0,
                        scale_x=sc, scale_y=sc, extrude_depth=depth * 1.32,
                        visible_start_s=max(t0 - 0.24, ws - 0.42), visible_end_s=v_end,
                        reveal_start_s=ws - 0.06, reveal_dur_s=0.08, fade_in_s=0.10, fade_out_s=0.36,
                        active_start_s=ws, active_end_s=we,
                    ))
                    self._add_key(ws + 0.24 * wspan, pos, wyaw - 0.34, wpitch - 0.11, self.d_read + 0.14, -0.075 if wi % 2 == 0 else 0.075, 42.0)
                    self._add_key(we - 0.22 * wspan, pos, wyaw + 0.32, wpitch + 0.11, self.d_read - 0.22, 0.068 if wi % 2 == 0 else -0.068, 43.0)
                cursor = cursor + np.array([0.0, (len(words) - 1) * step_y, -(len(words) - 1) * 0.44], dtype=np.float32)

            elif kind == "darkroom_interlude":
                anchor = cursor.copy()
                for ci, cap in enumerate(seg.get("captions", [])):
                    cs, ce = float(cap["start_s"]), float(cap["end_s"])
                    pos = anchor + np.array([(cap.get("x_rel", 0.5) - 0.5) * self.vis_w, -(cap.get("y_rel", 0.5) - 0.5) * self.vis_h, -ci * 0.9], np.float32)
                    self.nodes.append(WordNode3D(
                        text=cap["text"], swash_indices=tuple(cap.get("swash_indices", [])),
                        font_style=cap.get("font_style", "sans_upper"), size_rel=cap.get("size_rel", 0.03),
                        tracking_extra=float(cap.get("tracking_extra", 0.26)), pos=pos,
                        extrude_depth=depth * 0.60, visible_start_s=cs, visible_end_s=ce,
                        reveal_start_s=cs, reveal_dur_s=float(cap.get("reveal_dur_s", 0.55)),
                        fade_in_s=float(cap.get("fade_in_s", 0.45)), fade_out_s=float(cap.get("fade_out_s", 0.45)),
                        base_opacity=float(cap.get("opacity", 0.88)), active_start_s=cs, active_end_s=ce,
                    ))
                self._add_key(t0 + 0.10 * span, anchor, -0.14, 0.02, self.d_read + 0.18, -0.04, 42.0)
                self._add_key(t1 - 0.10 * span, anchor + np.array([0.0, 0.0, -0.8], np.float32), 0.14, -0.02, self.d_read - 0.15, 0.04, 42.0)

            elif kind == "duet_echo":
                for li, line in enumerate(seg["lines"]):
                    ls, le = float(line["start_s"]), float(line["end_s"])
                    lspan = max(0.08, le - ls)
                    pos = cursor + np.array([(li % 2) * 0.35 - 0.18, 0.0, -li * 1.85], dtype=np.float32)
                    sc = self._fit_scale(line["text"], tuple(line.get("swash_indices", [])),
                                         line.get("font_style", "serif_swash"), line.get("size_rel", 0.095), 0.0, 0.78, 1.0)
                    # Foreground sharp 3D vocal line
                    self.nodes.append(WordNode3D(
                        text=line["text"], swash_indices=tuple(line.get("swash_indices", [])),
                        font_style=line.get("font_style", "serif_swash"), size_rel=line.get("size_rel", 0.095),
                        tracking_extra=0.0, pos=pos, yaw=0.10 if li % 2 == 0 else -0.10,
                        scale_x=sc, scale_y=sc, extrude_depth=depth * 1.05,
                        visible_start_s=max(t0, ls - 0.12), visible_end_s=min(dur_total, le + 0.45),
                        reveal_start_s=ls, reveal_dur_s=float(line.get("reveal_dur_s", 0.34)),
                        fade_in_s=0.12, fade_out_s=float(line.get("fade_out_s", 0.24)),
                        active_start_s=ls, active_end_s=le,
                    ))
                    # Ghosted larger 3D depth echo floating physically behind (-0.55 Z)
                    self.nodes.append(WordNode3D(
                        text=line["text"], swash_indices=tuple(line.get("swash_indices", [])),
                        font_style=line.get("font_style", "serif_swash"), size_rel=line.get("size_rel", 0.095),
                        tracking_extra=0.0, pos=pos + np.array([-0.08, 0.06, -0.55], np.float32),
                        yaw=0.10 if li % 2 == 0 else -0.10,
                        scale_x=sc * 1.18, scale_y=sc * 1.18, extrude_depth=depth * 0.65,
                        visible_start_s=ls, visible_end_s=le, reveal_start_s=ls, reveal_dur_s=0.25,
                        fade_in_s=0.35, fade_out_s=0.25, base_opacity=float(line.get("echo_opacity", 0.18)),
                        active_start_s=ls, active_end_s=le,
                    ))
                    if line.get("sub_text"):
                        sub_s = float(line.get("sub_start_s", ls + 0.35))
                        self.nodes.append(WordNode3D(
                            text=line["sub_text"], swash_indices=tuple(line.get("sub_swash_indices", [])),
                            font_style=line.get("sub_style", "sans_upper"), size_rel=line.get("sub_size_rel", 0.028),
                            tracking_extra=float(line.get("sub_tracking", 0.24)),
                            pos=pos + np.array([0.0, -float(line.get("sub_dy", 0.115)) * self.vis_h, 0.24], np.float32),
                            extrude_depth=depth * 0.50, visible_start_s=sub_s, visible_end_s=le,
                            reveal_start_s=sub_s, reveal_dur_s=0.28, base_opacity=0.86, active_start_s=sub_s, active_end_s=le,
                        ))
                    self._add_key(ls + 0.10 * lspan, pos, -0.34 if li % 2 == 0 else 0.34, 0.06, self.d_read + 0.14, -0.065, 42.0)
                    self._add_key(le - 0.10 * lspan, pos, 0.32 if li % 2 == 0 else -0.32, -0.06, self.d_read - 0.18, 0.060, 42.5)
                cursor = cursor + np.array([0.0, 0.0, -(len(seg["lines"]) - 1) * 1.85], dtype=np.float32)

            elif kind == "crescendo_strobe":
                for bi, beat in enumerate(seg["beats"]):
                    bs, be = float(beat["start_s"]), float(beat["end_s"])
                    bspan = max(0.08, be - bs)
                    sign = -1.0 if bi % 2 == 0 else 1.0
                    pos = cursor + np.array([sign * 0.24, 0.07 * sign, -bi * 1.90], dtype=np.float32)
                    if beat.get("text"):
                        sc = self._fit_scale(beat["text"], tuple(beat.get("swash_indices", [])),
                                             beat.get("font_style", "serif_swash"), beat.get("size_rel", 0.11), 0.0, 0.76, 1.08)
                        self.nodes.append(WordNode3D(
                            text=beat["text"], swash_indices=tuple(beat.get("swash_indices", [])),
                            font_style=beat.get("font_style", "serif_swash"), size_rel=beat.get("size_rel", 0.11),
                            tracking_extra=0.0, pos=pos, yaw=sign * 0.12,
                            scale_x=sc, scale_y=sc, extrude_depth=depth * 1.35,
                            visible_start_s=max(t0, bs - 0.28), visible_end_s=min(dur_total, be + 0.58),
                            reveal_start_s=bs, reveal_dur_s=0.04 if beat.get("instant", True) else float(beat.get("reveal_dur_s", 0.16)),
                            active_start_s=bs, active_end_s=be,
                        ))
                    self._add_key(bs + 0.08 * bspan, pos, -sign * 0.32, 0.06, self.d_read - 0.20, sign * 0.072, 43.0)
                    self._add_key(be - 0.08 * bspan, pos, sign * 0.30, -0.06, self.d_read + 0.06, -sign * 0.058, 42.0)
                cursor = cursor + np.array([0.0, 0.0, -(len(seg["beats"]) - 1) * 1.90], dtype=np.float32)

            elif kind == "silver_coda":
                anchor = cursor.copy()
                sc = self._fit_scale(seg["text"], tuple(seg.get("swash_indices", [])),
                                     seg.get("font_style", "serif_swash"), seg.get("size_rel", 0.118), 0.0, 0.74, 1.02)
                n_chars = sum(not c.isspace() for c in seg["text"])
                ly = -(float(seg.get("y_rel", 0.49)) - 0.5) * self.vis_h
                evap_s = float(seg.get("evap_start_s", t0 + span * 0.35))
                evap_d = float(seg.get("evap_dur_s", span * 0.50))
                coda_has_plate = bool(seg.get("footage_path") or seg.get("plate"))
                self.nodes.append(WordNode3D(
                    text=seg["text"], swash_indices=tuple(seg.get("swash_indices", [])),
                    font_style=seg.get("font_style", "serif_swash"), size_rel=seg.get("size_rel", 0.118),
                    tracking_extra=0.0, pos=anchor + np.array([0.0, ly, 0.0], np.float32),
                    scale_x=sc, scale_y=sc, extrude_depth=depth * 1.40,
                    visible_start_s=t0 if (self.hybrid_2d_on_footage and coda_has_plate) else max(0.0, t0 - 0.08),
                    visible_end_s=t1 + 0.2,
                    reveal_start_s=evap_s, reveal_dur_s=evap_d, fade_in_s=0.14, fade_out_s=0.01,
                    scramble_seed=int(seg.get("seed", 9021)), scramble_offset=0, scramble_total=n_chars,
                    reverse_reveal=True, softness=1.25, active_start_s=t0, active_end_s=t1,
                ))
                if seg.get("epilogue"):
                    ep_s = float(seg.get("epilogue_start_s", t0 + 0.55))
                    self.nodes.append(WordNode3D(
                        text=seg["epilogue"], swash_indices=(), font_style="sans_upper", size_rel=0.022,
                        tracking_extra=0.34, pos=anchor + np.array([0.0, -(0.64 - 0.5) * self.vis_h, 0.24], np.float32),
                        extrude_depth=depth * 0.55, visible_start_s=ep_s, visible_end_s=t1 + 0.2,
                        reveal_start_s=ep_s, reveal_dur_s=0.75, fade_in_s=0.45, fade_out_s=0.01,
                        base_opacity=0.76, active_start_s=ep_s, active_end_s=t1,
                    ))
                # Serene majestic orbital sweep keeping gleaming 3D metallic silver edge visible through evaporation
                self._add_key(t0 + 0.06 * span, anchor, 0.38, 0.09, self.d_read - 0.28, 0.075, 42.5)
                self._add_key(t0 + 0.52 * span, anchor, 0.16, 0.04, self.d_read + 0.10, 0.032, 41.5)
                self._add_key(t1, anchor, -0.16, 0.02, self.d_read + 0.46, -0.015, 41.0)

            elif kind == "sculpture_3d":
                anchor = cursor.copy()
                # 1. Monumental sculptural 3D architectural backdrop glyphs / hollow portals (e.g. 'O', 'P', 'D', 'S', 'R')
                for mono in seg.get("monoliths", []):
                    ms = float(mono.get("start_s", t0))
                    me = float(mono.get("end_s", burn_peak if burn_peak is not None else t1))
                    if burn_peak is not None:
                        me = min(me, burn_peak)
                    po = mono.get("pos_offset", [0.0, 0.0, 0.0])
                    mpos = anchor + np.array([float(po[0]), float(po[1]), float(po[2])], dtype=np.float32)
                    msc = float(mono.get("scale", 2.0))
                    self.nodes.append(WordNode3D(
                        text=mono["text"], swash_indices=tuple(mono.get("swash_indices", [])),
                        font_style=mono.get("font_style", "monumental"), size_rel=float(mono.get("size_rel", 0.42)),
                        tracking_extra=float(mono.get("tracking_extra", 0.0)),
                        pos=mpos,
                        yaw=math.radians(float(mono.get("yaw_deg", 0.0))),
                        pitch=math.radians(float(mono.get("pitch_deg", 0.0))),
                        roll=math.radians(float(mono.get("roll_deg", 0.0))),
                        scale_x=msc, scale_y=msc,
                        extrude_depth=float(mono.get("depth", depth * 1.85)),
                        visible_start_s=ms, visible_end_s=me,
                        reveal_start_s=ms, reveal_dur_s=float(mono.get("reveal_dur_s", 0.18)),
                        fade_in_s=float(mono.get("fade_in_s", 0.18)),
                        fade_out_s=float(mono.get("fade_out_s", 0.24)),
                        base_opacity=float(mono.get("opacity", 0.90)),
                        drift_local=tuple(float(v) for v in mono.get("drift_local", [0.0, 0.0, 0.0])),
                        active_start_s=ms, active_end_s=me,
                        face_gain=float(mono.get("face_gain", 0.36)),
                        near_fade_min=float(mono.get("near_fade_min", 0.06)),
                        near_fade_span=float(mono.get("near_fade_span", 0.16)),
                    ))
                # 2. Laser-tidy editorial 3D lyric lines with strict left/center/right alignment & zero overlap
                for line in seg.get("lines", []):
                    ls = float(line.get("start_s", t0))
                    le = float(line.get("end_s", burn_peak if burn_peak is not None else t1))
                    if burn_peak is not None:
                        le = min(le, burn_peak)
                    st = line.get("font_style", "serif_swash")
                    sw = tuple(line.get("swash_indices", []))
                    sz = float(line.get("size_rel", 0.10))
                    tr = float(line.get("tracking_extra", 0.0))
                    max_w = float(line.get("max_w_frac", 0.72))
                    sc = self._fit_scale(line["text"], sw, st, sz, tr, max_w, float(line.get("scale_mult", 1.0)))
                    w_obj = self.types.word(line["text"], sw, st, sz, tr)
                    w_world = w_obj.width * sc * self.world_per_px
                    align = line.get("align", "center")
                    if "pos_offset" in line:
                        po = line["pos_offset"]
                        px, py, pz = float(po[0]), float(po[1]), float(po[2])
                    else:
                        px = (float(line.get("x_rel", 0.5)) - 0.5) * self.vis_w
                        py = -(float(line.get("y_rel", 0.5)) - 0.5) * self.vis_h
                        pz = float(line.get("z_offset", 0.0))
                    if align == "left":
                        px += 0.5 * w_world
                    elif align == "right":
                        px -= 0.5 * w_world
                    lpos = anchor + np.array([px, py, pz], dtype=np.float32)
                    self.nodes.append(WordNode3D(
                        text=line["text"], swash_indices=sw, font_style=st, size_rel=sz,
                        tracking_extra=tr, pos=lpos,
                        yaw=math.radians(float(line.get("yaw_deg", 0.0))),
                        pitch=math.radians(float(line.get("pitch_deg", 0.0))),
                        roll=math.radians(float(line.get("roll_deg", 0.0))),
                        scale_x=sc, scale_y=sc,
                        extrude_depth=float(line.get("depth", depth * 1.12)),
                        visible_start_s=ls, visible_end_s=le,
                        reveal_start_s=float(line.get("reveal_start_s", ls)),
                        reveal_dur_s=float(line.get("reveal_dur_s", 0.24)),
                        fade_in_s=float(line.get("fade_in_s", 0.08)),
                        fade_out_s=float(line.get("fade_out_s", 0.14)),
                        base_opacity=float(line.get("opacity", 1.0)),
                        scramble_seed=line.get("scramble_seed"),
                        scramble_offset=0,
                        scramble_total=sum(not c.isspace() for c in line["text"]) if line.get("scramble_seed") is not None else 0,
                        drift_local=tuple(float(v) for v in line.get("drift_local", [0.0, 0.0, 0.0])),
                        active_start_s=ls, active_end_s=le,
                        face_gain=float(line.get("face_gain", 1.0)),
                        near_fade_min=float(line.get("near_fade_min", 0.24)),
                        near_fade_span=float(line.get("near_fade_span", 0.58)),
                    ))
                # 3. Custom sculptural C1 PCHIP camera choreography for this darkroom void chapter
                for ck in seg.get("camera_keys", []):
                    kt = float(ck["t_s"])
                    to = ck.get("target_offset", [0.0, 0.0, 0.0])
                    tgt = anchor + np.array([float(to[0]), float(to[1]), float(to[2])], dtype=np.float32)
                    self._add_key(
                        kt, tgt,
                        math.radians(float(ck.get("yaw_deg", 0.0))),
                        math.radians(float(ck.get("pitch_deg", 0.0))),
                        float(ck.get("dist", self.d_read)),
                        math.radians(float(ck.get("roll_deg", 0.0))),
                        float(ck.get("fov", 42.0)),
                    )
                cursor = cursor + np.array([
                    float(seg.get("x_advance", 0.0)),
                    float(seg.get("y_advance", 0.0)),
                    -float(seg.get("z_advance", 3.6)),
                ], dtype=np.float32)

            elif kind == "editorial_2d_print":
                # Strictly flat 2D real-footage section: keep 3D cursor advancing cleanly so adjacent 3D void chapters never collide
                anchor = cursor.copy()
                self._add_key(t0 + 0.5 * span, anchor, 0.0, 0.0, self.d_read, 0.0, 42.0)
                cursor = cursor + np.array([0.0, 0.0, -2.4], dtype=np.float32)

        if not self.cam_keys:
            self._add_key(0.0, cursor, 0.0, 0.0, self.d_read, 0.0, 42.0)
            self._add_key(dur_total, cursor, 0.0, 0.0, self.d_read, 0.0, 42.0)

    def evaluate_look(self, t: float) -> Look:
        """Evaluate global 35mm darkroom optics, footage plate, burns, flashes, and inversions at time t."""
        look = Look()
        active = [s for s in self.cfg["segments"] if s["start_s"] <= t < s["end_s"]]
        if not active:
            return look
        seg = active[-1]
        kind = seg["type"]
        age = t - seg["start_s"]
        span = max(1e-4, seg["end_s"] - seg["start_s"])
        phase = unit(age / span)

        look.warmth = float(seg.get("warmth", 0.0))
        look.iris_vignette = float(seg.get("iris_vignette", 0.0))
        look.gate_weave = float(seg.get("gate_weave", 0.0))

        def set_plate(clip, start_key="start_s", fade_in_s=0.10, fade_out_s=0.0):
            look.age = max(0.0, t - clip.get(start_key, seg["start_s"]))
            look.footage = clip.get("footage_path", "")
            if look.footage:
                look.plate = 99
                look.footage_offset_s = float(clip.get("footage_offset_s", 0.0))
                look.footage_speed = float(clip.get("footage_speed", 1.0))
                look.footage_gain = float(clip.get("footage_gain", 1.0))
                crop = clip.get("footage_crop", [0.5, 0.5, 1.0])
                look.footage_crop = (float(crop[0]), float(crop[1]), float(crop[2]))
                look.use_eye_tint = bool(clip.get("use_eye_tint", kind == "eye_scramble"))
            elif clip.get("plate"):
                look.plate = NAMES.index(clip["plate"])
            if look.plate >= 0:
                a_in = ease(look.age / fade_in_s) if fade_in_s > 0.001 else 1.0
                c_end = clip.get("end_s", seg["end_s"])
                a_out = ease((c_end - t) / fade_out_s) if fade_out_s > 0.001 else 1.0
                look.plate_alpha = min(a_in, a_out)

        if kind in ("beat_flash", "whip_pan", "split_glide", "step_push"):
            key = "steps" if kind == "step_push" else "words"
            if seg.get("plate") or seg.get("footage_path"):
                set_plate(seg, fade_in_s=0.14)
            for item in seg[key]:
                start, end = item["start_s"], item["end_s"]
                if not start <= t < end:
                    continue
                dt = t - start
                if kind == "beat_flash":
                    fw = item.get("flash_white_s", 0.0)
                    look.white = float(dt < fw)
                    look.inverse = int(fw <= dt < fw + item.get("invert_s", 0.0))
                elif kind == "split_glide":
                    if dt < item.get("enter_invert_s", 0.0):
                        look.inverse = 1
                    split = item.get("split_invert")
                    if split and 0 <= t - split["start_s"] < split["dur_s"]:
                        first = t - split["start_s"] < split["dur_s"] / 3.0
                        look.inverse = 2 if first == (split["order"] == "left_then_right") else 3
                elif kind == "whip_pan":
                    look.white = float(dt < item.get("flash_start_s", 0.0) or end - t <= item.get("flash_end_s", 0.0))
                elif kind == "step_push":
                    snap = item.get("snap_blur_s", 0.0)
                    if snap > 0.0:
                        b = 1.0 - ease(dt / snap)
                        look.blur = b * 0.016 * self.w

        elif kind == "stacked_waterfall":
            if seg.get("plate") or seg.get("footage_path"):
                set_plate(seg, fade_in_s=0.14)

        elif kind == "hero_flashback":
            for clip in seg.get("clips", []):
                if clip["start_s"] <= t < clip["end_s"]:
                    set_plate(clip, fade_in_s=0.0)
                    look.white = float(look.age < clip.get("flash_s", 0.0))
            climax = seg.get("exit_climax", {})
            white = climax.get("white_s", 0.0)
            if span - age <= white:
                look.white = 1.0
            elif span - age <= white + climax.get("invert_s", 0.0):
                look.inverse = 1

        elif kind in ("eye_scramble", "scattered_finale"):
            if kind == "eye_scramble" or seg.get("plate") or seg.get("footage_path"):
                set_plate(seg, fade_in_s=0.10, fade_out_s=float(seg.get("fade_out_s", 0.14)))
            for event in seg.get("flickers", []):
                if 0 <= t - event["t"] < event["dur_s"]:
                    look.gain = event["gain"]
            if seg.get("fade_out_s"):
                look.gain *= ease((span - age) / seg["fade_out_s"])
            climax = seg.get("climax_invert")
            if climax and climax["start_s"] <= t < climax["start_s"] + climax["dur_s"]:
                look.inverse = 1

        elif kind == "dark_breath":
            look.breath = 1.0

        elif kind == "projector_roll":
            if seg.get("plate") or seg.get("footage_path"):
                set_plate(seg, fade_in_s=0.14)
            look.gate_weave = float(seg.get("gate_weave", 0.35))
            for item in seg["words"]:
                start, end = item["start_s"], item["end_s"]
                if not start <= t < end:
                    continue
                dt = t - start
                if item.get("plate") or item.get("footage_path"):
                    set_plate(item, fade_in_s=0.06)
                if dt < item.get("flash_s", 0.0):
                    look.white = 0.85
                inv_mode = item.get("invert_mode", 0)
                if inv_mode and dt < item.get("invert_s", 0.04):
                    look.inverse = int(inv_mode)

        elif kind == "darkroom_interlude":
            lb0 = float(seg.get("letterbox_start", 0.105))
            lb1 = float(seg.get("letterbox_end", 0.115))
            look.letterbox = lb0 + (lb1 - lb0) * ease(phase)
            look.gate_weave = float(seg.get("gate_weave", 0.65))
            look.iris_vignette = float(seg.get("iris_vignette", 0.42))
            look.gain = float(seg.get("base_gain", 0.96)) + 0.04 * math.sin(2.0 * math.pi * float(seg.get("pulse_hz", 0.42)) * age)
            for clip in seg.get("clips", []):
                if clip["start_s"] <= t < clip["end_s"]:
                    set_plate(clip, fade_in_s=float(clip.get("fade_in_s", 0.25)), fade_out_s=float(clip.get("fade_out_s", 0.25)))
                    if clip.get("warmth") is not None:
                        look.warmth = float(clip["warmth"])

        elif kind == "duet_echo":
            lb0 = float(seg.get("letterbox_start", 0.115))
            lb1 = float(seg.get("letterbox_end", 0.0))
            look.letterbox = lb0 + (lb1 - lb0) * ease(phase)
            look.iris_vignette = float(seg.get("iris_vignette", 0.34)) * (1.0 - 0.5 * phase)
            look.split_prism = float(seg.get("split_prism", 0.48))
            if seg.get("plate") or seg.get("footage_path"):
                set_plate(seg, fade_in_s=0.15)
            for clip in seg.get("clips", []):
                if clip["start_s"] <= t < clip["end_s"]:
                    set_plate(clip, fade_in_s=0.12)

        elif kind == "crescendo_strobe":
            for beat in seg["beats"]:
                if not beat["start_s"] <= t < beat["end_s"]:
                    continue
                dt = t - beat["start_s"]
                if beat.get("plate") or beat.get("footage_path"):
                    set_plate(beat, fade_in_s=0.0)
                if beat.get("warmth") is not None:
                    look.warmth = float(beat["warmth"])
                fw = beat.get("flash_white_s", 0.0)
                if dt < fw:
                    look.white = 1.0
                if fw <= dt < fw + beat.get("invert_s", 0.0):
                    look.inverse = int(beat.get("invert_mode", 1))
                mid_inv = beat.get("mid_invert")
                if mid_inv and 0 <= t - mid_inv["start_s"] < mid_inv["dur_s"]:
                    look.inverse = int(mid_inv.get("mode", 2))

        elif kind == "editorial_spread":
            if seg.get("plate") or seg.get("footage_path"):
                set_plate(seg, fade_in_s=0.12)
            for clip in seg.get("clips", []):
                if clip["start_s"] <= t < clip["end_s"]:
                    set_plate(clip, fade_in_s=0.0)
                    if clip.get("warmth") is not None:
                        look.warmth = float(clip["warmth"])
                    if look.age < clip.get("flash_s", 0.0):
                        look.white = 1.0
            for inv in seg.get("inversions", []):
                if 0 <= t - inv["start_s"] < inv["dur_s"]:
                    look.inverse = int(inv.get("mode", 6))

        elif kind == "silver_coda":
            if seg.get("plate") or seg.get("footage_path"):
                set_plate(seg, fade_in_s=0.12)
            lb0 = float(seg.get("letterbox_start", 0.0))
            lb1 = float(seg.get("letterbox_end", 0.11))
            look.letterbox = lb0 + (lb1 - lb0) * ease(phase)
            look.iris_vignette = 0.24 + 0.40 * ease(phase)
            look.gate_weave = 0.32
            look.split_prism = 0.24 * math.sin(phase * math.pi)
            look.gain = 1.0 - 0.34 * ease(unit((phase - 0.54) / 0.46))

        elif kind == "sculpture_3d":
            if seg.get("plate") or seg.get("footage_path"):
                set_plate(seg, fade_in_s=0.12)
            for fl in seg.get("flashes", []):
                if 0.0 <= t - float(fl["t"]) < float(fl.get("dur_s", 0.034)):
                    look.white = float(fl.get("strength", 1.0))
            for inv in seg.get("inversions", []):
                if 0.0 <= t - float(inv["start_s"]) < float(inv.get("dur_s", 0.05)):
                    look.inverse = int(inv.get("mode", 1))

        elif kind == "editorial_2d_print":
            if seg.get("plate") or seg.get("footage_path"):
                set_plate(seg, fade_in_s=float(seg.get("fade_in_s", 0.06)), fade_out_s=float(seg.get("fade_out_s", 0.0)))
            lb0 = float(seg.get("letterbox_start", 0.0))
            lb1 = float(seg.get("letterbox_end", 0.0))
            look.letterbox = lb0 + (lb1 - lb0) * ease(phase)
            look.iris_vignette = float(seg.get("iris_vignette", 0.14))
            look.gate_weave = float(seg.get("gate_weave", 0.24))
            for fl in seg.get("flashes", []):
                if 0.0 <= t - float(fl["t"]) < float(fl.get("dur_s", 0.034)):
                    look.white = float(fl.get("strength", 1.0))
            if seg.get("tail_dim", 0.0) > 0.0:
                look.gain = 1.0 - float(seg["tail_dim"]) * ease(unit((phase - 0.58) / 0.42))

        for layer in self.cfg["segments"]:
            burn = layer.get("exit_burn")
            if burn and burn["start_s"] <= t < burn["end_s"]:
                peak = burn["peak_s"]
                ratio = (t - burn["start_s"]) / max(1e-4, peak - burn["start_s"]) if t <= peak else (burn["end_s"] - t) / max(1e-4, burn["end_s"] - peak)
                look.burn = max(look.burn, ease(ratio))
                look.burn_dir = 1 if burn.get("direction") == "right_to_left" else -1
        return look

    def evaluate_3d(self, t: float) -> tuple[CameraState, list[RenderItem3D]]:
        """Sample continuous 3D camera and depth-sorted visible 3D extruded typography nodes at subframe time t."""
        cam = self.rig.sample(t)
        items: list[tuple[float, RenderItem3D]] = []

        for node in self.nodes:
            if not (node.visible_start_s <= t <= node.visible_end_s):
                continue
            # Fade envelope for smooth persistence (never pops!)
            a_in = ease((t - node.visible_start_s) / max(0.001, node.fade_in_s))
            a_out = ease((node.visible_end_s - t) / max(0.001, node.fade_out_s)) if node.fade_out_s > 0.02 else 1.0
            opacity = node.base_opacity * min(a_in, a_out)
            if opacity <= 0.005:
                continue

            # Subtle internal drift
            act_u = unit((t - node.active_start_s) / max(0.05, node.active_end_s - node.active_start_s))
            pos = node.pos + np.array([
                node.drift_local[0] * (act_u - 0.5),
                node.drift_local[1] * (act_u - 0.5),
                node.drift_local[2] * (act_u - 0.5),
            ], dtype=np.float32)

            # Signed depth along camera forward axis
            z_cam = float(np.dot(pos - cam.pos, cam.fwd))
            z_min = float(node.near_fade_min)
            if z_cam <= z_min or z_cam > 16.0:
                continue
            # Smooth near-lens dissolve as camera flies straight THROUGH a finished 3D word or monumental portal!
            z_span = max(0.01, float(node.near_fade_span))
            if z_cam < z_min + z_span:
                opacity *= ease((z_cam - z_min) / z_span)
            # Gentle far darkroom mist attenuation
            if z_cam > 5.5:
                opacity *= max(0.0, 1.0 - (z_cam - 5.5) / 8.5)
            if opacity <= 0.005:
                continue

            # Optical Circle-of-Confusion relative to camera focal distance
            coc = float(np.clip(abs(z_cam - cam.focal_dist) * 0.42, 0.0, 1.0))

            # Reveal progress
            rev = unit((t - node.reveal_start_s) / max(0.001, node.reveal_dur_s))
            if node.reverse_reveal:
                # Silver coda soft evaporation opacity taper
                opacity *= 1.0 - 0.22 * rev

            word = self.types.word(node.text, node.swash_indices, node.font_style, node.size_rel, node.tracking_extra)
            if not word.glyphs:
                continue
            rank = None
            rank_count = None
            if node.scramble_seed is not None and node.scramble_total > 0:
                order = random_ranks(node.scramble_total, node.scramble_seed)
                n_ch = len(word.glyphs)
                rank = order[node.scramble_offset:node.scramble_offset + n_ch]
                rank_count = node.scramble_total

            model = mat4_model(pos, node.yaw, node.pitch, node.roll, node.scale_x, node.scale_y, 1.0)
            normal = (rot_xyz_matrix(node.yaw, node.pitch, node.roll) @ np.array([0.0, 0.0, 1.0], dtype=np.float32))
            items.append((z_cam, RenderItem3D(
                word=word, model=model, normal=normal, center=pos,
                depth=node.extrude_depth, reveal=rev, opacity=opacity, coc=coc,
                rank=rank, rank_count=rank_count, reverse_reveal=node.reverse_reveal, softness=node.softness,
                face_gain=float(node.face_gain),
            )))

        # Painter's order: farthest Z first -> nearest Z last!
        items.sort(key=lambda pair: pair[0], reverse=True)
        return cam, [it for _, it in items]
