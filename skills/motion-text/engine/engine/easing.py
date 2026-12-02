# [Modified by Gemini - 2026-12-02] Alight Motion-derived cubic-bezier curves and Additive Keyframe Overlapping helpers.
"""Easing curves and Additive Keyframe Overlapping physics (Alight Motion Ping-Pong Null model)."""
import math
from typing import Callable, Dict, Iterable, List, Optional


def clamp(v: float, lo: float = 0.0, hi: float = 1.0) -> float:
    if v < lo:
        return lo
    if v > hi:
        return hi
    return v


def cubic_bezier(x1: float, y1: float, x2: float, y2: float) -> Callable[[float], float]:
    """Exact CSS/Alight Motion cubic-bezier(x1, y1, x2, y2) solver via Newton-Raphson + bisection fallback."""
    cx = 3.0 * x1
    bx = 3.0 * (x2 - x1) - cx
    ax = 1.0 - cx - bx

    cy = 3.0 * y1
    by = 3.0 * (y2 - y1) - cy
    ay = 1.0 - cy - by

    def sample_x(u: float) -> float:
        return ((ax * u + bx) * u + cx) * u

    def sample_dx(u: float) -> float:
        return (3.0 * ax * u + 2.0 * bx) * u + cx

    def sample_y(u: float) -> float:
        return ((ay * u + by) * u + cy) * u

    def solve(t: float) -> float:
        if t <= 0.0:
            return 0.0
        if t >= 1.0:
            return 1.0
        u = t
        for _ in range(6):
            err = sample_x(u) - t
            if abs(err) < 1e-6:
                return sample_y(u)
            d = sample_dx(u)
            if abs(d) < 1e-6:
                break
            u -= err / d
        lo, hi = 0.0, 1.0
        u = t
        for _ in range(14):
            x = sample_x(u)
            if abs(x - t) < 1e-6:
                break
            if x < t:
                lo = u
            else:
                hi = u
            u = 0.5 * (lo + hi)
        return sample_y(u)

    return solve


# Alight Motion & Kinetic Mograph Master standard curves
EZ: Dict[str, Callable[[float], float]] = {
    "linear": lambda t: clamp(t),
    "amTail": cubic_bezier(0.42, 0.0, 0.356, 1.0),     # Firm entry, long deceleration tail
    "amMid": cubic_bezier(0.42, 0.0, 0.439, 1.0),      # Relay camera standard
    "amSym": cubic_bezier(0.42, 0.0, 0.58, 1.0),       # Balanced S-curve ease-in-out
    "amSmooth": cubic_bezier(0.42, 0.0, 0.498, 1.0),   # Smooth settle / pull-back
    "amOut": cubic_bezier(0.42, 0.0, 0.0, 1.0),        # Fast element pop, long ease-out
    "easeOutExpo": lambda t: 1.0 if t >= 1.0 else (0.0 if t <= 0.0 else 1.0 - math.pow(2.0, -10.0 * t)),
    "easeOutCubic": lambda t: 1.0 - math.pow(1.0 - clamp(t), 3.0),
    "easeInOutCubic": lambda t: (4.0 * t * t * t) if t < 0.5 else (1.0 - math.pow(-2.0 * t + 2.0, 3.0) / 2.0),
    "whip": cubic_bezier(0.68, 0.0, 0.28, 1.0),        # Fast whip-pan / carriage swoop
    "swoopX": cubic_bezier(0.56, 0.0, 0.26, 1.0),      # Slightly earlier X acceleration for curved diagonal arc
    "swoopY": cubic_bezier(0.32, 0.0, 0.36, 1.0),      # Slightly gentler Y curve -> inertia arc!
}


def get_ease(name: Optional[str]) -> Callable[[float], float]:
    if not name:
        return EZ["amMid"]
    return EZ.get(name, EZ["amMid"])


def smoothstep(edge0: float, edge1: float, x: float) -> float:
    if edge1 == edge0:
        return 1.0 if x >= edge1 else 0.0
    t = clamp((x - edge0) / (edge1 - edge0))
    return t * t * (3.0 - 2.0 * t)


def add_delta(t: float, start: float, end: float, delta: float, ease: str = "amMid") -> float:
    """Additive keyframe delta (equivalent to Alight Motion Null parenting)."""
    if t <= start or end <= start:
        return 0.0
    if t >= end:
        return delta
    p = (t - start) / (end - start)
    return delta * get_ease(ease)(p)


def pulse_bell(t: float, start: float, peak: float, end: float, amp: float, ease_in: str = "amOut", ease_out: str = "amSmooth") -> float:
    """Smooth rise-and-return impulse (ideal for zoom-out breath & carriage-return tilt)."""
    if t <= start or t >= end:
        return 0.0
    if t <= peak:
        if peak <= start:
            return amp
        return amp * get_ease(ease_in)((t - start) / (peak - start))
    if end <= peak:
        return 0.0
    return amp * (1.0 - get_ease(ease_out)((t - peak) / (end - peak)))


def eval_additive_chain(t: float, moves: Iterable[dict], base: Optional[Dict[str, float]] = None) -> Dict[str, float]:
    """
    Evaluate an Additive Keyframe Overlapping camera chain in continuous time (seconds).
    P_total(t) = P_0 + sum_i Delta_P_i(t) => V_total(t) = sum_i V_i(t), preventing V=0 stalls.
    """
    state = {
        "x": 0.0,
        "y": 0.0,
        "z": 0.0,
        "scale": 1.0,
        "rx": 0.0,
        "ry": 0.0,
        "rz": 0.0,
    }
    if base:
        state.update(base)
    for m in moves:
        s = float(m["s"])
        e = float(m["e"])
        ez = m.get("ez", "amMid")
        if "dx" in m:
            state["x"] += add_delta(t, s, e, float(m["dx"]), m.get("ez_x", ez))
        if "dy" in m:
            state["y"] += add_delta(t, s, e, float(m["dy"]), m.get("ez_y", ez))
        if "dz" in m:
            state["z"] += add_delta(t, s, e, float(m["dz"]), ez)
        if "ds" in m:
            state["scale"] += add_delta(t, s, e, float(m["ds"]), ez)
        if "drx" in m:
            state["rx"] += add_delta(t, s, e, float(m["drx"]), ez)
        if "dry" in m:
            state["ry"] += add_delta(t, s, e, float(m["dry"]), ez)
        if "drz" in m:
            state["rz"] += add_delta(t, s, e, float(m["drz"]), ez)
    return state
