"""[Modified by Gemini - 2026-12-05] Continuous C1 PCHIP 3D One-Take Camera & Top-Down Perspective Math for Noir Halation v2."""
from dataclasses import dataclass
import math
import numpy as np


def _normalize(v: np.ndarray) -> np.ndarray:
    n = float(np.linalg.norm(v))
    return v / n if n > 1e-8 else np.array([0.0, 0.0, -1.0], dtype=np.float32)


def mat4_perspective_topdown(fov_y_deg: float, aspect: float, near: float = 0.12, far: float = 120.0) -> np.ndarray:
    """Right-handed perspective projection with negated Y so row 0 of the OpenGL FBO is the top of the frame."""
    f = 1.0 / math.tan(math.radians(fov_y_deg) * 0.5)
    m = np.zeros((4, 4), dtype=np.float32)
    m[0, 0] = f / max(1e-4, aspect)
    m[1, 1] = -f
    m[2, 2] = (far + near) / (near - far)
    m[2, 3] = (2.0 * far * near) / (near - far)
    m[3, 2] = -1.0
    return m


def mat4_view(cam_pos: np.ndarray, cam_target: np.ndarray, roll_rad: float = 0.0) -> np.ndarray:
    """Right-handed LookAt view matrix with continuous camera bank/roll around the view axis."""
    pos = np.asarray(cam_pos, dtype=np.float32)
    tgt = np.asarray(cam_target, dtype=np.float32)
    fwd = _normalize(tgt - pos)
    world_up = np.array([0.0, 1.0, 0.0], dtype=np.float32)
    if abs(float(np.dot(fwd, world_up))) > 0.992:
        world_up = np.array([0.0, 0.0, -1.0], dtype=np.float32)
    r0 = _normalize(np.cross(fwd, world_up))
    u0 = _normalize(np.cross(r0, fwd))
    cr, sr = math.cos(roll_rad), math.sin(roll_rad)
    right = r0 * cr + u0 * sr
    up = -r0 * sr + u0 * cr

    m = np.eye(4, dtype=np.float32)
    m[0, :3] = right
    m[1, :3] = up
    m[2, :3] = -fwd
    m[0, 3] = -float(np.dot(right, pos))
    m[1, 3] = -float(np.dot(up, pos))
    m[2, 3] = float(np.dot(fwd, pos))
    return m


def rot_xyz_matrix(yaw: float, pitch: float, roll: float) -> np.ndarray:
    """3x3 intrinsic Y (yaw) -> X (pitch) -> Z (roll) rotation matrix."""
    cy, sy = math.cos(yaw), math.sin(yaw)
    cp, sp = math.cos(pitch), math.sin(pitch)
    cr, sr = math.cos(roll), math.sin(roll)
    ry = np.array([[cy, 0.0, sy], [0.0, 1.0, 0.0], [-sy, 0.0, cy]], dtype=np.float32)
    rx = np.array([[1.0, 0.0, 0.0], [0.0, cp, -sp], [0.0, sp, cp]], dtype=np.float32)
    rz = np.array([[cr, -sr, 0.0], [sr, cr, 0.0], [0.0, 0.0, 1.0]], dtype=np.float32)
    return (ry @ rx @ rz).astype(np.float32)


def mat4_model(pos: np.ndarray, yaw: float = 0.0, pitch: float = 0.0, roll: float = 0.0,
               sx: float = 1.0, sy: float = 1.0, sz: float = 1.0) -> np.ndarray:
    rot = rot_xyz_matrix(yaw, pitch, roll)
    m = np.eye(4, dtype=np.float32)
    m[:3, 0] = rot[:, 0] * sx
    m[:3, 1] = rot[:, 1] * sy
    m[:3, 2] = rot[:, 2] * sz
    m[:3, 3] = np.asarray(pos, dtype=np.float32)
    return m


class PchipTrack:
    """Fritsch-Carlson shape-preserving C1 cubic Hermite spline (zero overshoot, zero velocity kinks)."""

    def __init__(self, times, values):
        t = np.asarray(times, dtype=np.float64)
        y = np.asarray(values, dtype=np.float64)
        if y.ndim == 1:
            y = y[:, None]
        # Deduplicate strictly increasing timestamps (keep last if within 1e-5 s)
        keep = [0]
        for i in range(1, len(t)):
            if t[i] > t[keep[-1]] + 1e-5:
                keep.append(i)
            else:
                keep[-1] = i
        self.t = t[keep]
        self.y = y[keep]
        n = len(self.t)
        d = self.y.shape[1]
        self.m = np.zeros((n, d), dtype=np.float64)
        if n == 2:
            slope = (self.y[1] - self.y[0]) / max(1e-6, self.t[1] - self.t[0])
            self.m[0] = self.m[1] = slope
        elif n > 2:
            h = np.diff(self.t)[:, None]
            delta = np.diff(self.y, axis=0) / np.maximum(1e-6, h)
            for k in range(1, n - 1):
                same = (delta[k - 1] * delta[k]) > 0.0
                w1 = 2.0 * h[k] + h[k - 1]
                w2 = h[k] + 2.0 * h[k - 1]
                denom = np.where(same, w1 / np.where(same, delta[k - 1], 1.0) + w2 / np.where(same, delta[k], 1.0), 1.0)
                self.m[k] = np.where(same, (w1 + w2) / denom, 0.0)
            # Endpoint slopes (clamped non-overshooting)
            for idx, (h0, h1, d0, d1) in (
                (0, (h[0], h[1], delta[0], delta[1])),
                (n - 1, (h[-1], h[-2], delta[-1], delta[-2])),
            ):
                m_end = ((2.0 * h0 + h1) * d0 - h0 * d1) / np.maximum(1e-6, h0 + h1)
                m_end = np.where(np.sign(m_end) != np.sign(d0), 0.0, m_end)
                opp = np.sign(d0) != np.sign(d1)
                m_end = np.where(opp & (np.abs(m_end) > 3.0 * np.abs(d0)), 3.0 * d0, m_end)
                self.m[idx] = m_end

    def _eval(self, time_s: float):
        if len(self.t) == 1:
            return self.y[0].copy(), np.zeros_like(self.y[0])
        if time_s <= self.t[0]:
            return self.y[0].copy(), self.m[0].copy()
        if time_s >= self.t[-1]:
            return self.y[-1].copy(), self.m[-1].copy()
        i = int(np.searchsorted(self.t, time_s, side="right")) - 1
        i = max(0, min(len(self.t) - 2, i))
        h = self.t[i + 1] - self.t[i]
        u = (time_s - self.t[i]) / max(1e-6, h)
        u2, u3 = u * u, u * u * u
        h00 = 2.0 * u3 - 3.0 * u2 + 1.0
        h10 = u3 - 2.0 * u2 + u
        h01 = -2.0 * u3 + 3.0 * u2
        h11 = u3 - u2
        val = h00 * self.y[i] + h10 * h * self.m[i] + h01 * self.y[i + 1] + h11 * h * self.m[i + 1]

        dh00 = 6.0 * u2 - 6.0 * u
        dh10 = 3.0 * u2 - 4.0 * u + 1.0
        dh01 = -6.0 * u2 + 6.0 * u
        dh11 = 3.0 * u2 - 2.0 * u
        vel = (dh00 * self.y[i] + dh10 * h * self.m[i] + dh01 * self.y[i + 1] + dh11 * h * self.m[i + 1]) / max(1e-6, h)
        return val, vel

    def evaluate(self, time_s: float) -> np.ndarray:
        return self._eval(time_s)[0]

    def velocity(self, time_s: float) -> np.ndarray:
        return self._eval(time_s)[1]


@dataclass
class CameraState:
    pos: np.ndarray
    target: np.ndarray
    roll: float
    fov: float
    speed: float
    focal_dist: float
    parallax_uv: tuple[float, float]
    bg_roll: float
    bg_zoom: float
    view: np.ndarray
    proj: np.ndarray
    vp: np.ndarray
    fwd: np.ndarray
    right: np.ndarray
    up: np.ndarray


class CameraRig3D:
    """Continuous zero-pause 3D Steadicam / Crane PCHIP trajectory."""

    def __init__(self, keyframes: list[tuple[float, list[float], list[float], float, float]], aspect: float):
        # Each keyframe: (t, pos[3], target[3], roll_rad, fov_deg)
        keyframes = sorted(keyframes, key=lambda k: k[0])
        times = [k[0] for k in keyframes]
        packed = [[*k[1], *k[2], k[3], k[4]] for k in keyframes]
        self.track = PchipTrack(times, packed)
        self.aspect = aspect

    def sample(self, t: float) -> CameraState:
        v, dv = self.track._eval(t)
        pos = v[0:3].astype(np.float32)
        target = v[3:6].astype(np.float32)
        roll = float(v[6])
        fov = float(np.clip(v[7], 28.0, 62.0))

        # Subtle continuous C2 Steadicam breath so velocity NEVER collapses to zero even on held reads
        # Zero high-frequency shake — slow architectural drift (< 0.032 world units, < 0.008 rad)
        breath_x = 0.028 * math.sin(t * 0.92) + 0.014 * math.cos(t * 1.47)
        breath_y = 0.018 * math.cos(t * 0.78 + 0.6)
        breath_roll = 0.009 * math.sin(t * 0.85 + 0.4)
        pos = pos + np.array([breath_x, breath_y, 0.0], dtype=np.float32)
        roll += breath_roll

        vel_lin = float(np.linalg.norm(dv[0:3]))
        vel_tgt = float(np.linalg.norm(dv[3:6]))
        vel_roll = abs(float(dv[6])) * 3.0
        speed = vel_lin + 0.7 * vel_tgt + vel_roll

        fwd = _normalize(target - pos)
        focal_dist = max(0.45, float(np.linalg.norm(target - pos)))
        view = mat4_view(pos, target, roll)
        proj = mat4_perspective_topdown(fov, self.aspect)
        vp = (proj @ view).astype(np.float32)

        right = view[0, :3].copy()
        up = view[1, :3].copy()

        # Synchronized full-bleed background parallax (bounded strictly within guaranteed overscan margin!)
        # Directly couples real cinema footage pan/tilt/zoom/roll to 3D camera yaw, pitch, dolly-Z & roll!
        yaw_approx = math.atan2(float(fwd[0]), max(1e-4, float(-fwd[2])))
        pitch_approx = math.asin(max(-0.98, min(0.98, float(fwd[1]))))
        lat_shift = float(np.clip(
            math.sin(pos[0] * 0.45) * 0.038 + yaw_approx * 0.055 + dv[0] * 0.0045,
            -0.068, 0.068,
        ))
        vert_shift = float(np.clip(
            math.sin(pos[1] * 0.48) * 0.034 - pitch_approx * 0.050 - dv[1] * 0.0050,
            -0.058, 0.058,
        ))
        bg_roll = float(np.clip(roll * 0.58, -0.092, 0.092))
        # Continuous smooth lens dolly breathing tied to 3D Z travel (min 1.28 guarantees zero edge bars at +-0.092 roll + +-0.068 shift!)
        z_wave = 0.055 * math.sin(pos[2] * 0.42 + t * 0.65)
        bg_zoom = float(np.clip(1.33 + z_wave + max(0.0, (43.0 - fov) * 0.010), 1.28, 1.44))

        return CameraState(
            pos=pos, target=target, roll=roll, fov=fov, speed=speed, focal_dist=focal_dist,
            parallax_uv=(lat_shift, vert_shift), bg_roll=bg_roll, bg_zoom=bg_zoom,
            view=view, proj=proj, vp=vp, fwd=fwd, right=right, up=up,
        )
