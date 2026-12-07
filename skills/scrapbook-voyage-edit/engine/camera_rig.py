# [Modified by Gemini - 2026-12-08] 3D One-Take Camera Rig, C1 PCHIP Splines, Roller-Coaster Curves & Matrix Math
import math
import numpy as np


def clamp(v: float, lo: float = 0.0, hi: float = 1.0) -> float:
    return lo if v < lo else (hi if v > hi else v)


def smoothstep(edge0: float, edge1: float, x: float) -> float:
    t = clamp((x - edge0) / max(edge1 - edge0, 1e-9), 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


def smootherstep(edge0: float, edge1: float, x: float) -> float:
    t = clamp((x - edge0) / max(edge1 - edge0, 1e-9), 0.0, 1.0)
    return t * t * t * (t * (t * 6.0 - 15.0) + 10.0)


def roller_coaster_ease(u: float) -> float:
    """
    Roller-coaster velocity curve: glides smoothly during photo reading,
    then accelerates into a fast whip sweep and lands cleanly with zero shake.
    """
    u = clamp(u, 0.0, 1.0)
    if u < 0.45:
        x = u / 0.45
        return 0.14 * (x * x * (2.0 - x))
    x = (u - 0.45) / 0.55
    s = 1.0 - (1.0 - x) ** 3
    s2 = x * x * (3.0 - 2.0 * x)
    return 0.14 + 0.86 * (0.65 * s + 0.35 * s2)


def ease_out_expo(u: float) -> float:
    u = clamp(u, 0.0, 1.0)
    return 1.0 if u >= 1.0 else 1.0 - pow(2.0, -10.0 * u)


def ease_out_cubic(u: float) -> float:
    u = clamp(u, 0.0, 1.0)
    return 1.0 - (1.0 - u) ** 3


def ease_in_out_quart(u: float) -> float:
    u = clamp(u, 0.0, 1.0)
    if u < 0.5:
        return 8.0 * u * u * u * u
    return 1.0 - pow(-2.0 * u + 2.0, 4) / 2.0


class PchipTrack:
    """
    Shape-preserving C1 Fritsch-Carlson Piecewise Cubic Hermite Interpolating Polynomial.
    Guarantees zero overshoot, zero jitter/shake, and smooth continuous velocity
    for continuous one-take 3D camera choreography.
    """

    def __init__(self, times, values):
        t = np.asarray(times, dtype=np.float64)
        y = np.asarray(values, dtype=np.float64)
        if y.ndim == 1:
            y = y[:, None]
        self.t = t
        self.y = y
        self.n = len(t)
        self.dim = y.shape[1]
        if self.n < 2:
            self.d = np.zeros_like(y)
            return

        h = np.diff(t)
        delta = np.diff(y, axis=0) / h[:, None]
        d = np.zeros_like(y)

        if self.n == 2:
            d[0] = delta[0]
            d[1] = delta[0]
        else:
            for k in range(1, self.n - 1):
                for j in range(self.dim):
                    if delta[k - 1, j] * delta[k, j] > 0.0:
                        w1 = 2.0 * h[k] + h[k - 1]
                        w2 = h[k] + 2.0 * h[k - 1]
                        d[k, j] = (w1 + w2) / (w1 / delta[k - 1, j] + w2 / delta[k, j])
                    else:
                        d[k, j] = 0.0
            for j in range(self.dim):
                d0 = ((2.0 * h[0] + h[1]) * delta[0, j] - h[0] * delta[1, j]) / (h[0] + h[1])
                if np.sign(d0) != np.sign(delta[0, j]):
                    d0 = 0.0
                elif np.sign(delta[0, j]) != np.sign(delta[1, j]) and abs(d0) > abs(3.0 * delta[0, j]):
                    d0 = 3.0 * delta[0, j]
                d[0, j] = d0

                dn = ((2.0 * h[-1] + h[-2]) * delta[-1, j] - h[-1] * delta[-2, j]) / (h[-1] + h[-2])
                if np.sign(dn) != np.sign(delta[-1, j]):
                    dn = 0.0
                elif np.sign(delta[-1, j]) != np.sign(delta[-2, j]) and abs(dn) > abs(3.0 * delta[-1, j]):
                    dn = 3.0 * delta[-1, j]
                d[-1, j] = dn
        self.d = d

    def eval(self, x: float) -> np.ndarray:
        if x <= self.t[0]:
            return self.y[0].copy()
        if x >= self.t[-1]:
            return self.y[-1].copy()
        i = int(np.searchsorted(self.t, x, side="right")) - 1
        i = max(0, min(i, self.n - 2))
        h = self.t[i + 1] - self.t[i]
        s = (x - self.t[i]) / max(h, 1e-12)
        s2 = s * s
        s3 = s2 * s
        h00 = 2.0 * s3 - 3.0 * s2 + 1.0
        h10 = s3 - 2.0 * s2 + s
        h01 = -2.0 * s3 + 3.0 * s2
        h11 = s3 - s2
        return h00 * self.y[i] + h10 * h * self.d[i] + h01 * self.y[i + 1] + h11 * h * self.d[i + 1]

    def deriv(self, x: float) -> np.ndarray:
        eps = 1e-4
        return (self.eval(x + eps) - self.eval(x - eps)) / (2.0 * eps)


def perspective(fov_y_deg: float, aspect: float, near: float = 0.05, far: float = 200.0) -> np.ndarray:
    f = 1.0 / math.tan(math.radians(fov_y_deg) * 0.5)
    m = np.zeros((4, 4), dtype=np.float32)
    m[0, 0] = f / aspect
    m[1, 1] = f
    m[2, 2] = (far + near) / (near - far)
    m[2, 3] = (2.0 * far * near) / (near - far)
    m[3, 2] = -1.0
    return m


def look_at(eye, target, up=(0.0, 1.0, 0.0), roll_deg: float = 0.0) -> np.ndarray:
    e = np.asarray(eye, dtype=np.float64)
    c = np.asarray(target, dtype=np.float64)
    u = np.asarray(up, dtype=np.float64)
    f = c - e
    fn = np.linalg.norm(f)
    if fn < 1e-9:
        f = np.array([0.0, 0.0, -1.0])
    else:
        f /= fn
    s = np.cross(f, u)
    sn = np.linalg.norm(s)
    if sn < 1e-9:
        s = np.array([1.0, 0.0, 0.0])
    else:
        s /= sn
    u2 = np.cross(s, f)

    if abs(roll_deg) > 1e-5:
        rad = math.radians(roll_deg)
        cr, sr = math.cos(rad), math.sin(rad)
        s_rot = s * cr + u2 * sr
        u_rot = -s * sr + u2 * cr
        s, u2 = s_rot, u_rot

    m = np.eye(4, dtype=np.float32)
    m[0, 0:3] = s
    m[1, 0:3] = u2
    m[2, 0:3] = -f
    m[0, 3] = -np.dot(s, e)
    m[1, 3] = -np.dot(u2, e)
    m[2, 3] = np.dot(f, e)
    return m


def model_matrix(pos=(0.0, 0.0, 0.0), rot_deg=(0.0, 0.0, 0.0), scale=(1.0, 1.0, 1.0)) -> np.ndarray:
    px, py, pz = pos
    rx, ry, rz = [math.radians(a) for a in rot_deg]
    sx, sy, sz = scale if isinstance(scale, (tuple, list, np.ndarray)) else (scale, scale, scale)

    cx, sx_ = math.cos(rx), math.sin(rx)
    cy, sy_ = math.cos(ry), math.sin(ry)
    cz, sz_ = math.cos(rz), math.sin(rz)

    Rx = np.array([[1, 0, 0], [0, cx, -sx_], [0, sx_, cx]], dtype=np.float64)
    Ry = np.array([[cy, 0, sy_], [0, 1, 0], [-sy_, 0, cy]], dtype=np.float64)
    Rz = np.array([[cz, -sz_, 0], [sz_, cz, 0], [0, 0, 1]], dtype=np.float64)
    R = Rz @ Ry @ Rx
    S = np.diag([sx, sy, sz])
    M = np.eye(4, dtype=np.float32)
    M[0:3, 0:3] = (R @ S).astype(np.float32)
    M[0:3, 3] = [px, py, pz]
    return M


def gl_mat4_bytes(mat: np.ndarray) -> bytes:
    """Convert row-major numpy 4x4 matrix to column-major bytes for OpenGL uniforms."""
    return np.ascontiguousarray(mat.T, dtype=np.float32).tobytes()
