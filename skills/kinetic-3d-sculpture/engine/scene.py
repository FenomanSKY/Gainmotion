# [Modified by Gemini - 2026-12-04] Gainmotion Skill #06 (kinetic-3d-sculpture) — Portable Cross-OS OpenGL 3.3 Scene & Continuous Zero-Pause Camera Engine (Codex Astra v2 core)
"""Manifest loader, persistent 3D typography planes, and continuous overlapping C2 perspective camera."""
from bisect import bisect_right
from dataclasses import dataclass
import json
import math
import os
from pathlib import Path
import platform

import numpy as np
from PIL import ImageFont


DEFAULT_THEME = dict(
    primary="#FFFFFF",
    accent="#E41026",
    dome="#50565B",
    dark="#0C1318",
    flare="#4F6FFF",
    ghost_warm="#9A4A35",
    ghost_cool="#3D687A",
    dust=["#A689E8", "#7CB0F0", "#FFFFFF", "#D98CB8", "#6A4235", "#3A576C"],
)

AUTO = [
    "hero_open",
    "roll_90_cw",
    "pitch_floor",
    "track_glide",
    "spiral_whip",
    "yaw_swing",
    "roll_90_ccw",
    "orbit_180",
    "glide_right",
    "pitch_up",
]

# Local axis (0=X, 1=Y, 2=Z) followed by angle in degrees, accumulated in incoming basis.
TURNS = {
    "hero_open": [],
    "roll_90_cw": [(2, -90), (1, 45)],
    "roll_90_ccw": [(2, 90), (0, 45)],
    "pitch_down": [(0, -90)],
    "pitch_up": [(0, 90)],
    "pitch_floor": [(0, 90)],
    "yaw_orbit": [(1, 80), (2, 38)],
    "yaw_swing": [(1, -90)],
    "spiral_whip": [(1, 75), (2, 64)],
    "orbit_180": [(1, 180)],
    "orbit_135": [(1, 135)],
    "dramatic_roll": [(2, -90), (1, -45)],
    "whip_snap": [(1, -90), (2, 45)],
    "track_glide": [(1, 15)],
    "glide_right": [(2, 12)],
    "punch_dolly": [(1, 38)],
    "pullback_setup": [(2, -45)],
    "z_flythrough_climax": [(2, -14)],
}


def discover_bold_font(explicit: str | None = None, base_dir: Path | None = None) -> Path:
    """Locate a bold geometric sans-serif TrueType/OpenType font across Windows, macOS, and Linux."""
    candidates: list[Path] = []
    if explicit:
        raw = Path(explicit)
        candidates.append(raw if raw.is_absolute() or base_dir is None else (base_dir / raw))

    engine_dir = Path(__file__).resolve().parent
    candidates.extend([
        engine_dir / "fonts" / "Poppins-Bold.ttf",
        engine_dir / "fonts" / "Montserrat-Bold.ttf",
    ])

    sys_name = platform.system()
    if sys_name == "Windows":
        win_fonts = Path(os.environ.get("WINDIR", "C:/Windows")) / "Fonts"
        local_fonts = Path(os.environ.get("LOCALAPPDATA", "")) / "Microsoft" / "Windows" / "Fonts"
        for folder in (local_fonts, win_fonts):
            for fname in ("Poppins-Bold.ttf", "Montserrat-Bold.ttf", "segoeuib.ttf", "arialbd.ttf", "calibrib.ttf"):
                candidates.append(folder / fname)
    elif sys_name == "Darwin":
        for folder in (Path("/Library/Fonts"), Path("/System/Library/Fonts"), Path.home() / "Library" / "Fonts"):
            for fname in (
                "Poppins-Bold.ttf",
                "Montserrat-Bold.ttf",
                "Arial Bold.ttf",
                "HelveticaNeue.ttc",
                "Avenir Next.ttc",
                "Supplemental/Arial Bold.ttf",
            ):
                candidates.append(folder / fname)
    else:
        for folder in (
            Path("/usr/share/fonts"),
            Path("/usr/local/share/fonts"),
            Path.home() / ".local" / "share" / "fonts",
        ):
            for rel in (
                "truetype/poppins/Poppins-Bold.ttf",
                "truetype/montserrat/Montserrat-Bold.ttf",
                "truetype/dejavu/DejaVuSans-Bold.ttf",
                "truetype/liberation/LiberationSans-Bold.ttf",
                "truetype/noto/NotoSans-Bold.ttf",
                "truetype/freefont/FreeSansBold.ttf",
            ):
                candidates.append(folder / rel)

    for cand in candidates:
        if cand.is_file():
            try:
                ImageFont.truetype(str(cand), 64)
                return cand.resolve()
            except OSError:
                continue
    raise ValueError(
        "No readable bold TrueType font found. Provide 'font' in the manifest or install "
        "Poppins-Bold / Arial Bold / DejaVuSans-Bold."
    )


def rgb(value: str) -> np.ndarray:
    return np.frombuffer(bytes.fromhex(value.lstrip("#")), dtype=np.uint8).astype(float) / 255.0


def rot(axis: int, degrees: float) -> np.ndarray:
    a = math.radians(degrees)
    c, s = math.cos(a), math.sin(a)
    i, j = (axis + 1) % 3, (axis + 2) % 3
    m = np.eye(3)
    m[i, i], m[j, j], m[j, i], m[i, j] = c, c, s, -s
    return m


def rotation(turns: list, fraction: float = 1.0) -> np.ndarray:
    m = np.eye(3)
    for axis, angle in turns:
        m = m @ rot(axis, angle * fraction)
    return m


def ease(x):
    x = np.clip(x, 0.0, 1.0)
    return x * x * x * (10.0 + x * (6.0 * x - 15.0))


def load_manifest(path: str | Path, require_audio: bool = True) -> dict:
    path = Path(path).resolve()
    config = json.loads(path.read_text(encoding="utf-8-sig"))
    source = config
    if "lyrics_file" in config:
        source = json.loads((path.parent / config["lyrics_file"]).read_text(encoding="utf-8-sig"))
    config.setdefault("duration", source.get("duration_s", source.get("duration")))
    config.setdefault("fps", source.get("fps", 60))
    config.setdefault("resolution", [1920, 1080])
    config["phrases"] = config.get("phrases", source.get("phrases", []))
    config["theme"] = {**DEFAULT_THEME, **config.get("theme", {})}
    if config.get("audio"):
        config["audio"] = (path.parent / config["audio"]).resolve()
        if require_audio and not config["audio"].is_file():
            raise ValueError("Missing audio file: " + str(config["audio"]))
    elif require_audio:
        raise ValueError("Manifest must specify an 'audio' file path for video rendering.")
    config["font"] = discover_bold_font(config.get("font"), path.parent)
    if config.get("envelope"):
        env_path = (path.parent / config["envelope"]).resolve()
        if env_path.is_file():
            env = json.loads(env_path.read_text(encoding="utf-8-sig"))
            config["energy"] = np.asarray([f["rms"] for f in env["frames"]], dtype=float)
            config["energy_fps"] = env["fps"]
    w, h = config["resolution"]
    if min(w, h) < 2 or w % 2 or h % 2 or not isinstance(config["fps"], int) or config["fps"] < 1:
        raise ValueError("resolution needs even dimensions and fps a positive integer")
    if not config["duration"] or config["duration"] <= 0 or not config["phrases"]:
        raise ValueError("Provide duration and at least one timed phrase")
    for i, p in enumerate(config["phrases"]):
        if not (p["text"].strip() and 0 <= p["start"] < p["end"] <= config["duration"]):
            raise ValueError(f"Invalid timing/text at phrase {i + 1}")
        if i and p["start"] < config["phrases"][i - 1]["start"]:
            raise ValueError("Sort phrases by onset")
        words = p.get("words", [])
        for j, word in enumerate(words):
            if not (p["start"] <= word["start"] < word["end"] <= p["end"]):
                raise ValueError(f"Word outside its phrase at phrase {i + 1}")
            if j and word["start"] < words[j - 1]["start"]:
                raise ValueError(f"Sort word timings at phrase {i + 1}")
        last = len(config["phrases"]) - 1
        move = AUTO[i % len(AUTO)]
        if last >= 3 and i >= last - 1:
            move = "pullback_setup" if i == last - 1 else "z_flythrough_climax"
        p.setdefault("camera_move", move)
        accent = i == last or p["text"].isupper() or i % 4 == 2
        p.setdefault("role", "accent" if accent else "primary")
        p.setdefault("flare_burst", i > 0 and p["role"] == "accent")
        tokens = p["text"].casefold().split()
        p.setdefault("stack_echo", 3 if len(tokens) > 1 and len(set(tokens)) == 1 else 1)
    return config


@dataclass
class Plane:
    center: np.ndarray
    axes: np.ndarray
    width: float
    height: float
    em: float
    rows: int
    text: str
    data: dict


@dataclass
class ReadingPose:
    time: float
    center: np.ndarray
    axes: np.ndarray
    turns: list
    distance: float


class Scene:
    def __init__(self, cfg: dict):
        self.cfg = cfg
        self.font = ImageFont.truetype(str(cfg["font"]), 192)
        self.aspect = cfg["resolution"][0] / cfg["resolution"][1]
        self.fov = cfg.get("fov", 44)
        self.stops, self.planes = [], []
        self.depth = float(cfg.get("camera_distance", 6.1))
        self.span = self.depth * 2 * math.tan(math.radians(self.fov / 2))
        self.frame_w = self.span * self.aspect
        self.compose()
        self.make_trajectory()
        self.place_pickups()
        self.framing = None
        self.bursts = []
        for p in self.planes:
            if not p.data.get("flare_burst", False):
                continue
            # Nearby triggers merge into one traveling optical flare sweep.
            t = p.data["start"]
            if self.bursts and t - self.bursts[-1][1] < 0.9:
                self.bursts[-1][1] = t + 0.57
            else:
                self.bursts.append([max(0.0, t - 0.17), t + 0.67])

    def choose_center(self, prev, axes, width, height, i, turns):
        # Score prior persistent planes from the incoming reading angle so prior
        # lyrics stay visible in peripheral depth without obscuring the active line.
        best = (float("inf"), None)
        old_planes = self.planes[-20:]
        points = []
        for old in old_planes:
            hw, hh = old.width / 2, old.height / 2
            rect = np.array([[-hw, -hh, 0], [hw, -hh, 0], [hw, hh, 0], [-hw, hh, 0]])
            points.append(old.center + rect @ old.axes.T)
        points = np.array(points)
        entry_axes = prev.axes @ partial_rotation(turns, 0.38)
        entry_corners = np.array(
            [[x * width, y * height, 0] for x in (-0.50, -0.18) for y in (-0.43, 0.43)]
        ) @ axes.T
        move = self.cfg["phrases"][i]["camera_move"]
        for y in ((1,) if move == "pitch_floor" else (1, -1, 0)):
            for x in (1, -1, 0):
                if x == y == 0:
                    continue
                for stretch in (0.64, 1.0, 1.45):
                    dx = (width * 0.32 + prev.width * 0.18) * x
                    dy = (height * 0.60 + prev.height * 0.41 + 0.35) * y
                    for advance in (0.5, 1.65):
                        center = prev.center * 0.84 + axes @ np.array([dx * stretch, dy * stretch, advance])
                        camera = (points - center) @ axes
                        depth = self.depth - camera[:, :, 2]
                        screen = camera[:, :, :2] * self.depth / np.maximum(0.35, depth[:, :, None])
                        lo, hi = screen.min(1), screen.max(1)
                        visible = depth.max(1) > 0.35
                        overlap = np.maximum(
                            0,
                            np.minimum(hi + 0.17, [width * 0.55, height * 0.73])
                            - np.maximum(lo - 0.17, [-width * 0.55, -height * 0.73]),
                        )
                        overlap = overlap.prod(1) / max(0.1, width * height)
                        front = np.where(depth.min(1) < self.depth + 0.35, 8.0, 2.5)
                        screen_distance = np.linalg.norm((lo + hi) / [self.frame_w, self.span], axis=1)
                        neighbors = np.sum(visible * np.exp(-((screen_distance - 0.70) / 0.51) ** 2))
                        score = np.sum(visible * overlap * front) - 0.43 * min(4, neighbors)
                        entry_target = 0.72 * prev.center + 0.28 * center
                        entry = (center + entry_corners - entry_target) @ entry_axes
                        z = self.depth * 1.14 - entry[:, 2]
                        corners = entry[:, :2] * self.depth / np.maximum(0.25, z[:, None])
                        limit = np.array([self.frame_w, self.span]) * 0.44
                        overflow = np.maximum(abs(corners) / limit - 1.0, 0.0)
                        score += 4.0 * np.sum(overflow ** 2) + np.sum(np.maximum(0.8 - z, 0.0))
                        score += 0.21 * np.linalg.norm(center) + 0.055 * stretch + 0.03 * abs(x - (-1) ** i)
                        if score < best[0]:
                            best = score, center
        return best[1]

    def compose(self):
        phrases = self.cfg["phrases"]
        for i, p in enumerate(phrases):
            move = p["camera_move"]
            if move not in TURNS:
                raise ValueError(f"Unknown camera_move {move!r}")
            turns = TURNS[move]
            if move in ("orbit_135", "orbit_180") and self.stops:
                incoming = self.stops[-1].turns
                if isinstance(incoming, list):
                    yaw = next((a for axis, a in reversed(incoming) if axis == 1), 1.0)
                    turns = [(1, math.copysign(turns[0][1], yaw))]
            absolute = rotation(list(enumerate(p["rot_deg"]))) if "rot_deg" in p else None
            text = p["text"].upper() if p.get("case") == "caps" else p["text"]
            rows = max(1, int(p.get("stack_echo", 1)))
            units = self.font.getlength(text) / self.font.size
            em = min(self.span * 0.252, self.frame_w * 0.715 / units, self.span * 0.74 / (rows * 0.91))
            if rows > 1:
                em *= 0.89
            em *= p.get("scale", 1.0)
            pickup = i > 0 and p["end"] - p["start"] < 0.30 and absolute is None and "pos" not in p
            if pickup:
                main = self.stops[-1]
                em *= 0.69
                direction = math.copysign(1, turns[0][1]) if turns else 1.0
                axes = main.axes @ rot(1, 25 * direction) @ rot(2, -10 * direction)
                sign = -1 if self.planes[-1].data.get("short_pickup") else 1
                center = main.center + main.axes @ [sign * self.frame_w * 0.20, sign * self.span * 0.22, 0.15]
                p = {**p, "short_pickup": True}
            else:
                main = self.stops[-1] if self.stops else None
                last_axes = main.axes if main else np.eye(3)
                axes = absolute if absolute is not None else last_axes @ rotation(turns)
                if absolute is not None:
                    turns = relative_axis(last_axes.T @ axes)
                if not main:
                    center = np.zeros(3)
                elif move == "z_flythrough_climax":
                    center = main.center + axes @ [0, 0.18, -self.depth * 1.25]
                else:
                    prev = next(n for n in reversed(self.planes) if not n.data.get("short_pickup"))
                    if move == "glide_right":
                        offset = [0.48 * (prev.width + units * em) + 0.45, 0.57 * (prev.height + em * rows), 0.18]
                        center = prev.center + prev.axes @ offset
                    elif (
                        move == "pullback_setup"
                        and i + 1 < len(phrases)
                        and phrases[i + 1].get("camera_move") == "z_flythrough_climax"
                    ):
                        center = self.choose_center(prev, axes, self.frame_w * 0.50, self.span * 0.22, i, turns)
                        center += axes @ [0, -0.18, self.depth * 1.25]
                    else:
                        center = self.choose_center(prev, axes, units * em, em * 0.91 * rows, i, turns)
                if "pos" in p:
                    center = np.asarray(p["pos"], float)
                distance_factor = {
                    "punch_dolly": 1.04,
                    "pullback_setup": 1.19,
                    "z_flythrough_climax": 0.91,
                }.get(move, 1.14)
                self.stops.append(
                    ReadingPose(
                        p["start"],
                        center,
                        axes,
                        turns,
                        p.get("distance", self.depth * distance_factor),
                    )
                )
            self.planes.append(Plane(center, axes, em * units, em * 0.91 * rows, em, rows, text, p))

    def make_trajectory(self):
        # Overlapping C2 quintic ramps connect adjacent reading poses so velocity
        # never parks at zero between phrases.
        mains = [p for p in self.planes if not p.data.get("short_pickup")]
        for i, (pose, plane) in enumerate(zip(self.stops, mains)):
            end = self.stops[i + 1].time if i + 1 < len(mains) else self.cfg["duration"]
            read_span = min(end, plane.data["end"]) - pose.time
            pose.time += (0.81 if plane.rows > 1 else 0.73) * max(0.0, read_span)
        first, last = self.stops[0], self.stops[-1]
        lead_turn = [(2, 45.0), (1, 38.0)]
        lead_axes = first.axes @ rotation(lead_turn).T
        lead = ReadingPose(
            -0.20,
            first.center + first.axes @ [-0.23 * self.frame_w, 0.12 * self.span, 0.25],
            lead_axes,
            [],
            first.distance * 1.30,
        )
        first.turns = lead_turn
        tail_turn = [(1, 46.0), (2, 27.0)]
        tail = ReadingPose(
            self.cfg["duration"] + 0.18,
            last.center + last.axes @ [0.105 * self.frame_w, -0.08 * self.span, -0.60],
            last.axes @ rotation(tail_turn),
            tail_turn,
            last.distance * 0.75,
        )
        poses = [lead, *self.stops, tail]
        self.origin = lead
        self.legs = []
        for i, (prev, dest) in enumerate(zip(poses, poses[1:])):
            gap = max(0.001, dest.time - prev.time)
            margin = 0.43 * gap
            middle = (prev.time + dest.time) * 0.5
            if 0 < i <= len(mains) - 1:
                middle = mains[i].data["start"] + (0.21 if mains[i - 1].rows > 1 else 0.15) * gap
            self.legs.append((prev.time - margin, dest.time + margin, middle, gap, prev, dest))
        self.finished = np.maximum.accumulate(
            [max(end, mid + 0.525 * gap) for _, end, mid, gap, _, _ in self.legs]
        )
        self.upcoming = np.minimum.accumulate(
            [min(start, mid - 0.525 * gap) for start, _, mid, gap, _, _ in self.legs][::-1]
        )[::-1]

    def camera_pose(self, t: float):
        done = bisect_right(self.finished, t)
        pose = self.legs[done - 1][-1] if done else self.origin
        center, axes, distance = pose.center, pose.axes, pose.distance
        active = bisect_right(self.upcoming, t)
        for start, end, middle, gap, prev, dest in self.legs[done:active]:
            k = float(ease((t - start) / (end - start)))
            track = 0.28 * k + 0.72 * float(ease(0.5 + (t - middle) / (1.05 * gap)))
            center = center + (dest.center - prev.center) * track
            distance += (dest.distance - prev.distance) * k
            axes = axes @ partial_rotation(dest.turns, k)
        return center, axes, distance

    def place_pickups(self):
        for i, plane in enumerate(self.planes):
            if not plane.data.get("short_pickup"):
                continue
            d = plane.data
            center, axes, dist = self.camera_pose(d["start"] * 0.36 + d["end"] * 0.64)
            side = -1 if self.planes[i - 1].data.get("short_pickup") else 1
            plane.axes = axes @ rot(1, side * 17) @ rot(2, side * 8)
            plane.center = center + axes @ [side * 0.15 * self.frame_w, side * 0.24 * self.span, dist * 0.12]

    def frame_ink(self, corners: np.ndarray, timing: np.ndarray):
        start, rise, end = timing.T
        slope = 0.81 * math.tan(math.radians(self.fov / 2)) * np.array([self.aspect, 1.0])
        travel = self.span * np.array([0.14 * self.aspect, 0.17])
        self.framing_rate = 30
        samples = math.ceil(self.cfg["duration"] * self.framing_rate) + 1
        path = np.zeros((samples, 3))
        for i in range(samples):
            t = i / self.framing_rate
            active = (start < t + 0.10) & (t < end + 0.14)
            if not active.any():
                continue
            center, axes, dist = self.camera_pose(t)
            local = (corners[active] - center) @ axes
            pivot = local.mean(axis=1, keepdims=True)
            u = np.clip((t + 0.05 - start[active]) / rise[active], 0.0, 1.0)
            local = pivot + (local - pivot) * (u * (2 - u))[:, None, None]
            weight = ease((t + 0.10 - start[active]) / 0.10) * (1 - ease((t - end[active]) / 0.14))
            local *= weight[:, None, None]
            depth = dist - local[:, :, 2:3]
            low = (local[:, :, :2] - depth * slope).max(axis=(0, 1))
            high = (local[:, :, :2] + depth * slope).min(axis=(0, 1))
            needed = np.maximum.reduce([0.5 * (low - high), low - travel, -high - travel, np.zeros(2)])
            dolly = min(0.85 * dist, np.max(needed / slope))
            shift = np.maximum(low - slope * dolly, 0) + np.minimum(high + slope * dolly, 0)
            path[i] = [*np.clip(shift, -travel, travel), dolly]
        kernel = np.exp(-0.5 * (np.arange(-5, 6) / 2.0) ** 2)
        pad = np.pad(path, ((5, 5), (0, 0)), mode="edge")
        self.framing = np.array([np.convolve(x, kernel / kernel.sum(), "valid") for x in pad.T]).T

    def camera(self, t: float):
        center, axes, distance = self.camera_pose(t)
        if self.framing is not None:
            u = np.clip(t * self.framing_rate, 0, len(self.framing) - 1)
            index = math.floor(u)
            x = u - index
            weights = np.array(
                [(1 - x) ** 3, 4 - 6 * x * x + 3 * x ** 3, 1 + 3 * x + 3 * x * x - 3 * x ** 3, x ** 3]
            ) / 6.0
            ids = np.clip(np.arange(index - 1, index + 3), 0, len(self.framing) - 1)
            shift = weights @ self.framing[ids]
            center = center + axes[:, :2] @ shift[:2]
            distance += shift[2]
        eye = center + axes[:, 2] * distance
        near, far = 0.035, 140.0
        f = 1.0 / math.tan(math.radians(self.fov / 2))
        proj = np.array([
            [f / self.aspect, 0, 0, 0],
            [0, f, 0, 0],
            [0, 0, (far + near) / (near - far), 2 * far * near / (near - far)],
            [0, 0, -1, 0],
        ])
        view = np.eye(4)
        view[:3, :3], view[:3, 3] = axes.T, -axes.T @ eye
        return proj @ view, distance, eye


def relative_axis(m: np.ndarray):
    vals, vecs = np.linalg.eig(m)
    axis = vecs[:, np.argmin(abs(vals - 1))].real
    axis /= np.linalg.norm(axis)
    skew = np.array([m[2, 1] - m[1, 2], m[0, 2] - m[2, 0], m[1, 0] - m[0, 1]])
    return (axis, math.atan2(0.5 * axis @ skew, np.clip((np.trace(m) - 1) / 2, -1, 1)))


def partial_rotation(turns, k: float) -> np.ndarray:
    if not isinstance(turns, tuple):
        return rotation(turns, k)
    axis, theta = turns
    x, y, z = axis
    cross = np.array([[0, -z, y], [z, 0, -x], [-y, x, 0]])
    return np.eye(3) + math.sin(k * theta) * cross + (1 - math.cos(k * theta)) * (cross @ cross)
