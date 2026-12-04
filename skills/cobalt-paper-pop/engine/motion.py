# [Modified by Gemini - 2026-12-04] Zero-pause C1/C2 motion curves, Alight Motion cubic-bezier & PCHIP/Hermite camera splines
"""Kinetic motion curves and zero-pause C2 spline evaluation (no artificial shake)."""

from __future__ import annotations

import math
from typing import Dict, List, Sequence, Tuple


def clamp(v: float, lo: float = 0.0, hi: float = 1.0) -> float:
    if v < lo:
        return lo
    if v > hi:
        return hi
    return v


def lerp(a: float, b: float, t: float) -> float:
    return a + (b - a) * t


def inv_lerp(t: float, t0: float, t1: float) -> float:
    if t1 <= t0:
        return 1.0 if t >= t1 else 0.0
    return clamp((t - t0) / (t1 - t0), 0.0, 1.0)


def smoothstep(u: float) -> float:
    u = clamp(u)
    return u * u * (3.0 - 2.0 * u)


def smootherstep(u: float) -> float:
    u = clamp(u)
    return u * u * u * (u * (u * 6.0 - 15.0) + 10.0)


def cubic_bezier(u: float, x1: float, y1: float, x2: float, y2: float) -> float:
    """Evaluate exact 1D CSS/Alight Motion cubic-bezier(x1, y1, x2, y2) at x = u in [0, 1]."""
    u = clamp(u)
    if u <= 0.0:
        return 0.0
    if u >= 1.0:
        return 1.0

    # Solve B_x(s) = u via Newton-Raphson with bisection safeguard
    cx = 3.0 * x1
    bx = 3.0 * (x2 - x1) - cx
    ax = 1.0 - cx - bx

    cy = 3.0 * y1
    by = 3.0 * (y2 - y1) - cy
    ay = 1.0 - cy - by

    s = u
    lo, hi = 0.0, 1.0
    for _ in range(8):
        x_val = ((ax * s + bx) * s + cx) * s - u
        if abs(x_val) < 1e-6:
            break
        dx = (3.0 * ax * s + 2.0 * bx) * s + cx
        if x_val < 0.0:
            lo = s
        else:
            hi = s
        if abs(dx) > 1e-6:
            s_new = s - x_val / dx
            if lo < s_new < hi:
                s = s_new
            else:
                s = 0.5 * (lo + hi)
        else:
            s = 0.5 * (lo + hi)
    return ((ay * s + by) * s + cy) * s


# Standard Alight Motion / Roller-Coaster curves (from kinetic-mograph-master)
def ease_am_tail(u: float) -> float:
    return cubic_bezier(u, 0.42, 0.0, 0.356, 1.0)


def ease_am_mid(u: float) -> float:
    return cubic_bezier(u, 0.42, 0.0, 0.439, 1.0)


def ease_am_sym(u: float) -> float:
    return cubic_bezier(u, 0.42, 0.0, 0.58, 1.0)


def ease_am_smooth(u: float) -> float:
    return cubic_bezier(u, 0.42, 0.0, 0.498, 1.0)


def ease_am_out(u: float) -> float:
    return cubic_bezier(u, 0.16, 1.0, 0.30, 1.0)


def ease_whip(u: float) -> float:
    return cubic_bezier(u, 0.68, 0.0, 0.28, 1.0)


def ease_whip_in(u: float) -> float:
    return cubic_bezier(u, 0.12, 0.88, 0.24, 1.0)


def ease_whip_out(u: float) -> float:
    return cubic_bezier(u, 0.72, 0.0, 0.88, 0.22)


def ease_roller_open(u: float) -> float:
    """Roller-coaster expand: slow lingering start then explosive rush to full screen."""
    return cubic_bezier(u, 0.66, 0.0, 0.30, 1.0)


def ease_roller_close(u: float) -> float:
    """Roller-coaster collapse: fast initial pull then smooth vanish."""
    return cubic_bezier(u, 0.32, 0.0, 0.78, 1.0)


def eval_pchip_1d(times: Sequence[float], values: Sequence[float], t: float) -> float:
    """Shape-preserving C1 cubic Hermite spline (Fritsch-Carlson) for smooth zero-overshoot motion."""
    n = len(times)
    if n == 0:
        return 0.0
    if n == 1 or t <= times[0]:
        return float(values[0])
    if t >= times[-1]:
        return float(values[-1])

    # Compute secants
    h = [times[i + 1] - times[i] for i in range(n - 1)]
    d = [(values[i + 1] - values[i]) / max(h[i], 1e-9) for i in range(n - 1)]

    # Tangents
    m = [0.0] * n
    if n == 2:
        m[0] = m[1] = d[0]
    else:
        for i in range(1, n - 1):
            if d[i - 1] * d[i] > 0.0:
                w1 = 2.0 * h[i] + h[i - 1]
                w2 = h[i] + 2.0 * h[i - 1]
                m[i] = (w1 + w2) / (w1 / d[i - 1] + w2 / d[i])
            else:
                # Preserve slight smooth flow through extrema via damped Catmull-Rom instead of dead flat stop
                m[i] = 0.22 * (d[i - 1] + d[i])
        # Endpoint slopes
        m0 = ((2.0 * h[0] + h[1]) * d[0] - h[0] * d[1]) / max(h[0] + h[1], 1e-9)
        if m0 * d[0] <= 0.0:
            m0 = 0.35 * d[0]
        elif abs(m0) > 2.5 * abs(d[0]):
            m0 = 2.5 * d[0]
        m[0] = m0

        mn = ((2.0 * h[-1] + h[-2]) * d[-1] - h[-1] * d[-2]) / max(h[-1] + h[-2], 1e-9)
        if mn * d[-1] <= 0.0:
            mn = 0.35 * d[-1]
        elif abs(mn) > 2.5 * abs(d[-1]):
            mn = 2.5 * d[-1]
        m[-1] = mn

    # Locate segment
    idx = 0
    for i in range(n - 1):
        if times[i] <= t <= times[i + 1]:
            idx = i
            break

    hi = max(h[idx], 1e-9)
    s = (t - times[idx]) / hi
    s2 = s * s
    s3 = s2 * s
    h00 = 2.0 * s3 - 3.0 * s2 + 1.0
    h10 = s3 - 2.0 * s2 + s
    h01 = -2.0 * s3 + 3.0 * s2
    h11 = s3 - s2
    return (
        h00 * values[idx]
        + h10 * hi * m[idx]
        + h01 * values[idx + 1]
        + h11 * hi * m[idx + 1]
    )


def eval_waypoints_dict(waypoints: Sequence[Dict[str, float]], keys: Sequence[str], t: float) -> Dict[str, float]:
    times = [float(wp["t"]) for wp in waypoints]
    out: Dict[str, float] = {}
    for k in keys:
        vals = [float(wp.get(k, 0.0)) for wp in waypoints]
        out[k] = eval_pchip_1d(times, vals, t)
    return out


def perspective_matrix(fov_y_deg: float, aspect: float, z_near: float = 0.05, z_far: float = 50.0) -> List[float]:
    """Column-major 4x4 OpenGL perspective projection matrix."""
    f = 1.0 / math.tan(math.radians(fov_y_deg) * 0.5)
    nf = 1.0 / (z_near - z_far)
    return [
        f / aspect, 0.0, 0.0, 0.0,
        0.0, f, 0.0, 0.0,
        0.0, 0.0, (z_far + z_near) * nf, -1.0,
        0.0, 0.0, (2.0 * z_far * z_near) * nf, 0.0,
    ]


def mat4_mul(a: Sequence[float], b: Sequence[float]) -> List[float]:
    """Multiply two column-major 4x4 matrices (result = A * B)."""
    out = [0.0] * 16
    for col in range(4):
        for row in range(4):
            out[col * 4 + row] = (
                a[0 * 4 + row] * b[col * 4 + 0]
                + a[1 * 4 + row] * b[col * 4 + 1]
                + a[2 * 4 + row] * b[col * 4 + 2]
                + a[3 * 4 + row] * b[col * 4 + 3]
            )
    return out


def mat4_identity() -> List[float]:
    return [
        1.0, 0.0, 0.0, 0.0,
        0.0, 1.0, 0.0, 0.0,
        0.0, 0.0, 1.0, 0.0,
        0.0, 0.0, 0.0, 1.0,
    ]


def mat4_translate(tx: float, ty: float, tz: float) -> List[float]:
    return [
        1.0, 0.0, 0.0, 0.0,
        0.0, 1.0, 0.0, 0.0,
        0.0, 0.0, 1.0, 0.0,
        tx, ty, tz, 1.0,
    ]


def mat4_scale(sx: float, sy: float, sz: float = 1.0) -> List[float]:
    return [
        sx, 0.0, 0.0, 0.0,
        0.0, sy, 0.0, 0.0,
        0.0, 0.0, sz, 0.0,
        0.0, 0.0, 0.0, 1.0,
    ]


def mat4_rot_x(deg: float) -> List[float]:
    r = math.radians(deg)
    c, s = math.cos(r), math.sin(r)
    return [
        1.0, 0.0, 0.0, 0.0,
        0.0, c, s, 0.0,
        0.0, -s, c, 0.0,
        0.0, 0.0, 0.0, 1.0,
    ]


def mat4_rot_y(deg: float) -> List[float]:
    r = math.radians(deg)
    c, s = math.cos(r), math.sin(r)
    return [
        c, 0.0, -s, 0.0,
        0.0, 1.0, 0.0, 0.0,
        s, 0.0, c, 0.0,
        0.0, 0.0, 0.0, 1.0,
    ]


def mat4_rot_z(deg: float) -> List[float]:
    r = math.radians(deg)
    c, s = math.cos(r), math.sin(r)
    return [
        c, s, 0.0, 0.0,
        -s, c, 0.0, 0.0,
        0.0, 0.0, 1.0, 0.0,
        0.0, 0.0, 0.0, 1.0,
    ]


def hex_to_rgb01(hex_str: str, default: Tuple[float, float, float] = (1.0, 1.0, 1.0)) -> Tuple[float, float, float]:
    s = (hex_str or "").strip().lstrip("#")
    if len(s) != 6:
        return default
    try:
        return (int(s[0:2], 16) / 255.0, int(s[2:4], 16) / 255.0, int(s[4:6], 16) / 255.0)
    except ValueError:
        return default


def hex_to_rgb255(hex_str: str, default: Tuple[int, int, int] = (255, 255, 255)) -> Tuple[int, int, int]:
    s = (hex_str or "").strip().lstrip("#")
    if len(s) != 6:
        return default
    try:
        return (int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16))
    except ValueError:
        return default
