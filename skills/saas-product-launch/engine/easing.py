# [Modified by Gemini - 2026-12-05] Smooth C2 spline & studio graph-editor easing curves (zero shake, zero cartoonish bounce)
from __future__ import annotations

import math


def clamp(x: float, lo: float = 0.0, hi: float = 1.0) -> float:
    if x < lo:
        return lo
    if x > hi:
        return hi
    return x


def lerp(a: float, b: float, u: float) -> float:
    return a + (b - a) * u


def ramp(t: float, t0: float, t1: float) -> float:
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
    """Exact CSS/After-Effects cubic-bezier(x1, y1, x2, y2) solver via Newton-Raphson + bisection."""
    u = clamp(u, 0.0, 1.0)
    if u <= 0.0:
        return 0.0
    if u >= 1.0:
        return 1.0

    # x(s) = ((ax * s + bx) * s + cx) * s
    cx = 3.0 * x1
    bx = 3.0 * (x2 - x1) - cx
    ax = 1.0 - cx - bx

    cy = 3.0 * y1
    by = 3.0 * (y2 - y1) - cy
    ay = 1.0 - cy - by

    s = u
    for _ in range(8):
        xs = ((ax * s + bx) * s + cx) * s - u
        if abs(xs) < 1e-6:
            break
        dx = (3.0 * ax * s + 2.0 * bx) * s + cx
        if abs(dx) < 1e-6:
            break
        s = clamp(s - xs / dx, 0.0, 1.0)

    # Fallback bisection if Newton didn't converge tightly
    lo, hi = 0.0, 1.0
    xs = ((ax * s + bx) * s + cx) * s - u
    if abs(xs) > 1e-5:
        s = u
        for _ in range(18):
            xs = ((ax * s + bx) * s + cx) * s - u
            if abs(xs) < 1e-6:
                break
            if xs < 0.0:
                lo = s
            else:
                hi = s
            s = 0.5 * (lo + hi)

    return ((ay * s + by) * s + cy) * s


def ease_settle(u: float) -> float:
    """Apple/Linear studio settle curve: cubic-bezier(0.22, 1.0, 0.36, 1.0)."""
    return cubic_bezier(u, 0.22, 1.0, 0.36, 1.0)


def ease_whip(u: float) -> float:
    """High-energy studio whip-pan / zoom curve: cubic-bezier(0.76, 0.0, 0.24, 1.0)."""
    return cubic_bezier(u, 0.76, 0.0, 0.24, 1.0)


def ease_snap_out(u: float) -> float:
    """Fast arrival with long silky settle: cubic-bezier(0.16, 1.0, 0.30, 1.0)."""
    return cubic_bezier(u, 0.16, 1.0, 0.30, 1.0)


def ease_in_out_cubic(u: float) -> float:
    return cubic_bezier(u, 0.65, 0.0, 0.35, 1.0)


def ease_in_quint(u: float) -> float:
    u = clamp(u)
    return u ** 5


def ease_in_cubic(u: float) -> float:
    u = clamp(u)
    return u ** 3


def ease_out_cubic(u: float) -> float:
    u = clamp(u)
    return 1.0 - (1.0 - u) ** 3


def ease_out_expo(u: float) -> float:
    u = clamp(u)
    return 1.0 if u >= 1.0 else 1.0 - math.pow(2.0, -10.0 * u)


def ease_in_expo(u: float) -> float:
    u = clamp(u)
    return 0.0 if u <= 0.0 else math.pow(2.0, 10.0 * (u - 1.0))


def ease_pop_micro(u: float, overshoot: float = 0.025) -> float:
    """Controlled studio micro-overshoot (<= 1.03x) for squircle icon landings; zero rubber bounce."""
    u = clamp(u)
    if u <= 0.0:
        return 0.0
    if u >= 1.0:
        return 1.0
    # Base fast settle + subtle critically-damped bump peaking around u=0.55
    base = ease_settle(u)
    bump = overshoot * math.sin(math.pi * (u ** 0.75)) * (1.0 - u) * 2.2
    return base + bump


def eval_cubic_bezier_2d(
    p0: tuple[float, float],
    p1: tuple[float, float],
    p2: tuple[float, float],
    p3: tuple[float, float],
    s: float,
) -> tuple[float, float]:
    """Evaluate a 2D cubic Bezier curve at parameter s in [0, 1]."""
    u = 1.0 - s
    uu = u * u
    ss = s * s
    x = uu * u * p0[0] + 3.0 * uu * s * p1[0] + 3.0 * u * ss * p2[0] + ss * s * p3[0]
    y = uu * u * p0[1] + 3.0 * uu * s * p1[1] + 3.0 * u * ss * p2[1] + ss * s * p3[1]
    return x, y
