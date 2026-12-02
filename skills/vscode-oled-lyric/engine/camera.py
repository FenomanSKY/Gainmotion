# [Modified by Gemini - 2026-12-03] 3D pinhole camera rig with Additive Keyframe Overlapping physics for Gainmotion Skill #02
"""
3D Pinhole Camera Rig with Additive Keyframe Overlapping physics (Alight Motion Null-relay model).
Guarantees continuous momentum (no V=0 stalls), curved inertia arcs on carriage returns,
organic 3D yaw/pitch/roll gimbal breath, stanza pull-backs, IntelliSense framing, and Terminal outro.
"""
from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Callable, List, Optional, Tuple

import numpy as np

from schema import CameraEvent, CompiledProject, evaluate_typing_state


# ---------------------------------------------------------------------------
# Cubic Bezier easing (Alight Motion kinetic-mograph-master curves)
# ---------------------------------------------------------------------------

def _cubic_bezier_eval(t: float, p1x: float, p1y: float, p2x: float, p2y: float) -> float:
    if t <= 0.0:
        return 0.0
    if t >= 1.0:
        return 1.0
    # Newton-Raphson solve for parameter u such that Bx(u) = t
    cx = 3.0 * p1x
    bx = 3.0 * (p2x - p1x) - cx
    ax = 1.0 - cx - bx
    cy = 3.0 * p1y
    by = 3.0 * (p2y - p1y) - cy
    ay = 1.0 - cy - by

    u = t
    for _ in range(6):
        x = ((ax * u + bx) * u + cx) * u - t
        dx = (3.0 * ax * u + 2.0 * bx) * u + cx
        if abs(dx) < 1e-6:
            break
        u = max(0.0, min(1.0, u - x / dx))
    return ((ay * u + by) * u + cy) * u


def ez_am_tail(t: float) -> float:
    return _cubic_bezier_eval(t, 0.42, 0.0, 0.356, 1.0)


def ez_am_mid(t: float) -> float:
    return _cubic_bezier_eval(t, 0.42, 0.0, 0.439, 1.0)


def ez_am_sym(t: float) -> float:
    return _cubic_bezier_eval(t, 0.42, 0.0, 0.580, 1.0)


def ez_am_smooth(t: float) -> float:
    return _cubic_bezier_eval(t, 0.42, 0.0, 0.498, 1.0)


def ez_am_out(t: float) -> float:
    return _cubic_bezier_eval(t, 0.42, 0.0, 0.0, 1.0)


def ez_whip(t: float) -> float:
    return _cubic_bezier_eval(t, 0.68, 0.0, 0.28, 1.0)


def _bell_pulse(t: float, s: float, peak: float, e: float, ez_in: Callable[[float], float], ez_out: Callable[[float], float]) -> float:
    if t <= s or t >= e:
        return 0.0
    if t <= peak:
        u = (t - s) / max(1e-4, peak - s)
        return ez_in(u)
    u = (t - peak) / max(1e-4, e - peak)
    return 1.0 - ez_out(u)


# ---------------------------------------------------------------------------
# Additive segment chain (P_total(t) = P0 + sum(delta_i * ease((t-s)/(e-s))))
# ---------------------------------------------------------------------------

@dataclass
class AdditiveMove:
    s: float
    e: float
    dx: float = 0.0
    dy: float = 0.0
    dz: float = 0.0
    dyaw: float = 0.0
    dpitch: float = 0.0
    droll: float = 0.0
    dax: float = 0.0
    day: float = 0.0
    ez: Callable[[float], float] = ez_am_mid


@dataclass
class PulseMove:
    s: float
    peak: float
    e: float
    dx: float = 0.0
    dy: float = 0.0
    dz_mult: float = 0.0   # additive multiplier to base distance (e.g. +1.35 means 2.35x)
    dyaw: float = 0.0
    dpitch: float = 0.0
    droll: float = 0.0
    dax: float = 0.0
    day: float = 0.0
    ez_in: Callable[[float], float] = ez_am_tail
    ez_out: Callable[[float], float] = ez_am_sym


@dataclass
class CameraState:
    tx: float              # target world X on editor canvas (px)
    ty: float              # target world Y on editor canvas (px)
    dist: float            # camera distance from target along optical axis (px)
    yaw_deg: float         # horizontal perspective tilt (deg)
    pitch_deg: float       # vertical perspective tilt (deg)
    roll_deg: float        # Dutch angle roll (deg)
    anchor_x: float        # screen-space X where target projects (px)
    anchor_y: float        # screen-space Y where target projects (px)
    fov_px: float          # pinhole focal length in output pixels
    dof_strength: float    # aperture blur intensity (0.5..1.2)
    macro_factor: float    # 0.0 (wide) .. 1.0 (macro close-up) for OLED subpixel grid
    vel_x: float = 0.0     # screen-space velocity px/frame for directional motion blur
    vel_y: float = 0.0
    vel_mag: float = 0.0


@dataclass
class CanvasMetrics:
    code_origin_x: float
    code_origin_y: float
    char_w: float
    line_h: float
    terminal_y: float
    canvas_w: float
    canvas_h: float


class AdditiveCameraRig:
    """
    Compiles a smooth, overlapping 3D camera rig from any CompiledProject.
    """

    def __init__(
        self,
        project: CompiledProject,
        metrics: CanvasMetrics,
        out_w: int = 1080,
        out_h: int = 1920,
    ) -> None:
        self.project = project
        self.metrics = metrics
        self.out_w = float(out_w)
        self.out_h = float(out_h)
        # Pinhole focal length ~ 1.48 * width (~37 deg horizontal FOV: cinema macro lens feel!)
        self.fov_px = self.out_w * 1.48
        # Macro baseline distance so 1 char (~54px canvas) renders at ~155-185px tall in 1080p!
        self.base_dist = (self.fov_px * self.metrics.line_h) / (self.out_h * 0.145)
        self.base_anchor_x = self.out_w * 0.61
        self.base_anchor_y = self.out_h * 0.50

        self.moves: List[AdditiveMove] = []
        self.pulses: List[PulseMove] = []

        # Base starting state: hero angle showing VS Code tabs, breadcrumbs & line 1 fn header
        typed = [ln for ln in project.lines if not ln.preset]
        first_ln = typed[0] if typed else project.lines[0]
        first_x = self._col_to_x(first_ln.indent * project.indent_spaces + 1.5)
        first_y = self._line_to_y(first_ln.line_no)

        # Start slightly above & zoomed out to reveal VS Code tab bar + breadcrumbs on frame 0
        self.init_tx = first_x + self.metrics.char_w * 2.5
        self.init_ty = max(self.metrics.code_origin_y - self.metrics.line_h * 0.65, first_y - self.metrics.line_h * 1.15)
        self.init_dist = self.base_dist * 1.58
        self.init_yaw = -16.0
        self.init_pitch = 10.5
        self.init_roll = 7.5
        self.init_ax = self.out_w * 0.48
        self.init_ay = self.out_h * 0.47

        self._build_chain()

    def _col_to_x(self, col: float) -> float:
        return self.metrics.code_origin_x + col * self.metrics.char_w

    def _line_to_y(self, line_no: int) -> float:
        return self.metrics.code_origin_y + (line_no - 1) * self.metrics.line_h + self.metrics.line_h * 0.5

    def _build_chain(self) -> None:
        cur_tx = self.init_tx
        cur_ty = self.init_ty
        cur_dist = self.init_dist
        cur_yaw = self.init_yaw
        cur_pitch = self.init_pitch
        cur_roll = self.init_roll
        cur_ax = self.init_ax
        cur_ay = self.init_ay

        typed = [ln for ln in self.project.lines if not ln.preset]
        if not typed:
            return

        # Move 0: Opening dive-in from VS Code tabs/breadcrumbs into line 2 macro close-up
        ln0 = typed[0]
        dive_s = 0.0
        dive_e = max(0.55, min(1.35, ln0.start_t + 0.65))
        t0_x = self._col_to_x(ln0.indent * self.project.indent_spaces + 2.2)
        t0_y = self._line_to_y(ln0.line_no)
        self.moves.append(
            AdditiveMove(
                s=dive_s,
                e=dive_e,
                dx=t0_x - cur_tx,
                dy=t0_y - cur_ty,
                dz=self.base_dist * 0.96 - cur_dist,
                dyaw=-10.0 - cur_yaw,
                dpitch=5.5 - cur_pitch,
                droll=4.2 - cur_roll,
                dax=self.base_anchor_x - cur_ax,
                day=self.base_anchor_y - cur_ay,
                ez=ez_am_tail,
            )
        )
        cur_tx, cur_ty = t0_x, t0_y
        cur_dist = self.base_dist * 0.96
        cur_yaw, cur_pitch, cur_roll = -10.0, 5.5, 4.2
        cur_ax, cur_ay = self.base_anchor_x, self.base_anchor_y

        # Alternating dynamic angles per line so every line feels handcrafted & alive
        angle_presets = [
            (-11.5, 6.2, 4.8, 0.92),
            (13.0, 5.0, -5.8, 0.96),
            (-14.5, 7.2, 6.2, 0.90),
            (11.0, 4.4, -4.6, 1.00),
            (-9.5, 6.8, 3.8, 0.94),
            (14.5, 5.6, -6.5, 0.91),
            (-12.5, 7.5, 5.4, 0.95),
            (12.0, 4.8, -5.2, 0.98),
        ]

        prev_move_s = dive_s
        prev_move_e = dive_e

        # Find earliest terminal_outro start so late closing-brace moves don't fight the outro pull-back!
        outro_ce = next((ce for ce in self.project.camera_events if ce.kind == "terminal_outro"), None)

        for li, ln in enumerate(typed):
            if not ln.chars:
                continue
            # If this is a short closing brace line starting inside terminal_outro, let terminal_outro own the pull-back smoothly
            if outro_ce is not None and li == len(typed) - 1 and len(ln.chars) <= 2 and ln.start_t >= outro_ce.start_t:
                continue
            line_y = self._line_to_y(ln.line_no)
            base_yaw, base_pitch, base_roll, dist_scale = angle_presets[li % len(angle_presets)]

            # If transitioning from a previous line, create an OVERLAPPING diagonal carriage-return whip-glide!
            if li > 0:
                # Start carriage-return at ~76% of previous move or 0.24s before new line starts
                ret_s = max(prev_move_s + 0.65 * (prev_move_e - prev_move_s), ln.start_t - 0.28)
                ret_e = max(ret_s + 0.36, ln.start_t + 0.22)
                start_col_target = ln.indent * self.project.indent_spaces + 1.8
                new_x = self._col_to_x(start_col_target)
                self.moves.append(
                    AdditiveMove(
                        s=ret_s,
                        e=ret_e,
                        dx=new_x - cur_tx,
                        dy=line_y - cur_ty,
                        dz=self.base_dist * dist_scale - cur_dist,
                        dyaw=base_yaw - cur_yaw,
                        dpitch=base_pitch - cur_pitch,
                        droll=base_roll - cur_roll,
                        ez=ez_whip,
                    )
                )
                # Mid-return subtle zoom-out pulse (+16% distance + brief roll counter-kick) for physical whip depth!
                self.pulses.append(
                    PulseMove(
                        s=ret_s,
                        peak=(ret_s + ret_e) * 0.48,
                        e=ret_e + 0.14,
                        dz_mult=0.18,
                        droll=(-3.5 if base_roll > 0 else 3.5),
                        ez_in=ez_am_out,
                        ez_out=ez_am_sym,
                    )
                )
                cur_tx, cur_ty = new_x, line_y
                cur_dist = self.base_dist * dist_scale
                cur_yaw, cur_pitch, cur_roll = base_yaw, base_pitch, base_roll
                prev_move_s, prev_move_e = ret_s, ret_e

            # Build overlapping word-tracking segments across this line
            # Group characters into token/word chunks (~3-6 chars per camera relay step)
            chunks: List[Tuple[float, float, float, str]] = []
            tok_start = 0
            while tok_start < len(ln.chars):
                t_id = ln.chars[tok_start].token_idx
                tok_end = tok_start
                while tok_end + 1 < len(ln.chars) and ln.chars[tok_end + 1].token_idx == t_id:
                    tok_end += 1
                c0 = ln.chars[tok_start]
                c1 = ln.chars[tok_end]
                chunks.append((c0.reveal_t, c1.word_end_t, float(c1.col + 0.9), c0.kind))
                tok_start = tok_end + 1

            for ci, (cs, ce, target_col, kind) in enumerate(chunks):
                target_x = self._col_to_x(target_col)
                if abs(target_x - cur_tx) < self.metrics.char_w * 0.45 and ci < len(chunks) - 1:
                    continue
                # Enforce Additive Keyframe Overlapping: start this segment at 68-78% of previous move!
                overlap_s = prev_move_s + 0.72 * (prev_move_e - prev_move_s)
                seg_s = min(cs, overlap_s) if ci > 0 else max(prev_move_s + 0.70 * (prev_move_e - prev_move_s), cs - 0.08)
                seg_s = max(0.0, seg_s)
                seg_e = max(seg_s + 0.34, ce + 0.12)

                # Slight progressive camera arc while traversing left-to-right across a line
                prog = (ci + 1) / max(1, len(chunks))
                # Gentle yaw sweep as camera tracks rightward across the 3D screen
                step_yaw = base_yaw + (prog - 0.5) * 9.0
                step_pitch = base_pitch + math.sin(prog * math.pi) * 2.2
                step_roll = base_roll + (prog - 0.5) * -3.0
                # Emotional error tokens punch in 8% closer for visceral drama!
                zoom_bias = 0.88 if kind == "error" else (0.94 if kind == "string" else dist_scale)
                step_dist = self.base_dist * zoom_bias

                ez_fn = ez_am_mid if ci % 2 == 0 else ez_am_sym
                self.moves.append(
                    AdditiveMove(
                        s=seg_s,
                        e=seg_e,
                        dx=target_x - cur_tx,
                        dy=line_y - cur_ty,
                        dz=step_dist - cur_dist,
                        dyaw=step_yaw - cur_yaw,
                        dpitch=step_pitch - cur_pitch,
                        droll=step_roll - cur_roll,
                        ez=ez_fn,
                    )
                )
                cur_tx, cur_ty = target_x, line_y
                cur_dist = step_dist
                cur_yaw, cur_pitch, cur_roll = step_yaw, step_pitch, step_roll
                prev_move_s, prev_move_e = seg_s, seg_e

        # IntelliSense framing pulses: frame the entire 3-item popup + right-aligned type hints cleanly!
        for ev in self.project.intellisense:
            self.pulses.append(
                PulseMove(
                    s=max(0.0, ev.start_t - 0.28),
                    peak=(ev.start_t + ev.end_t) * 0.50,
                    e=ev.end_t + 0.34,
                    dx=self.metrics.char_w * 3.4,
                    dy=self.metrics.line_h * 0.95,
                    dz_mult=0.52,
                    dyaw=4.5,
                    dpitch=-3.0,
                    droll=-2.0,
                    dax=self.out_w * 0.44 - self.base_anchor_x,
                    day=self.out_h * 0.45 - self.base_anchor_y,
                    ez_in=ez_am_tail,
                    ez_out=ez_am_sym,
                )
            )

        # Explicit Camera Events (Stanza Pull-Backs & Terminal Outro)
        for ce in self.project.camera_events:
            if ce.kind == "stanza_pullback":
                self.pulses.append(
                    PulseMove(
                        s=ce.start_t,
                        peak=ce.peak_t,
                        e=ce.end_t,
                        dx=ce.target_col_offset * self.metrics.char_w,
                        dy=ce.target_line_offset * self.metrics.line_h,
                        dz_mult=max(0.4, ce.zoom_mult - 1.0),
                        dyaw=ce.yaw_delta,
                        dpitch=ce.pitch_delta,
                        droll=ce.roll_delta,
                        dax=self.out_w * 0.50 - self.base_anchor_x,
                        day=self.out_h * 0.50 - self.base_anchor_y,
                        ez_in=ez_whip,
                        ez_out=ez_am_tail,
                    )
                )
            elif ce.kind == "terminal_outro":
                # Smooth permanent pull-back centered cleanly on closing '}' + full Integrated Terminal!
                term_target_x = 560.0
                term_target_y = self.metrics.terminal_y + 85.0
                outro_dist = self.base_dist * max(2.45, ce.zoom_mult)
                self.moves.append(
                    AdditiveMove(
                        s=ce.start_t,
                        e=max(ce.start_t + 0.72, ce.peak_t),
                        dx=term_target_x - cur_tx,
                        dy=term_target_y - cur_ty,
                        dz=outro_dist - cur_dist,
                        dyaw=ce.yaw_delta - cur_yaw,
                        dpitch=ce.pitch_delta - cur_pitch,
                        droll=ce.roll_delta - cur_roll,
                        dax=self.out_w * 0.48 - cur_ax,
                        day=self.out_h * 0.56 - cur_ay,
                        ez=ez_am_tail,
                    )
                )
                # Slow continuous drift back during final moments so outro stays cinematically alive
                self.moves.append(
                    AdditiveMove(
                        s=max(ce.start_t + 0.50, ce.peak_t - 0.15),
                        e=self.project.duration_sec + 0.15,
                        dx=18.0,
                        dy=24.0,
                        dz=self.base_dist * 0.28,
                        dyaw=3.2,
                        dpitch=-1.8,
                        droll=-2.0,
                        ez=ez_am_smooth,
                    )
                )

    def evaluate_raw(self, t: float) -> CameraState:
        tx = self.init_tx
        ty = self.init_ty
        dist = self.init_dist
        yaw = self.init_yaw
        pitch = self.init_pitch
        roll = self.init_roll
        ax = self.init_ax
        ay = self.init_ay

        # Sum all additive relay segments (true Alight Motion Ping-Pong Null superposition!)
        for mv in self.moves:
            if t <= mv.s:
                continue
            if t >= mv.e:
                p = 1.0
            else:
                p = mv.ez((t - mv.s) / max(1e-4, mv.e - mv.s))
            tx += mv.dx * p
            ty += mv.dy * p
            dist += mv.dz * p
            yaw += mv.dyaw * p
            pitch += mv.dpitch * p
            roll += mv.droll * p
            ax += mv.dax * p
            ay += mv.day * p

        # Superpose temporary pulses (stanza pull-backs, carriage-return kick, IntelliSense lift)
        dist_mult_add = 0.0
        for pl in self.pulses:
            w = _bell_pulse(t, pl.s, pl.peak, pl.e, pl.ez_in, pl.ez_out)
            if w <= 0.0:
                continue
            tx += pl.dx * w
            ty += pl.dy * w
            dist_mult_add += pl.dz_mult * w
            yaw += pl.dyaw * w
            pitch += pl.dpitch * w
            roll += pl.droll * w
            ax += pl.dax * w
            ay += pl.day * w

        dist = max(self.base_dist * 0.74, dist * (1.0 + dist_mult_add))

        # Continuous living handheld/gimbal organic drift + RMS audio micro-breath (prevents any V=0 stall!)
        rms = self.project.rms_at(t)
        breath_x = math.sin(t * 1.37) * 14.0 + math.cos(t * 2.41) * 6.5
        breath_y = math.cos(t * 1.13) * 8.5 + math.sin(t * 2.09) * 4.0
        breath_yaw = math.sin(t * 0.89) * 3.2 + math.sin(t * 1.93) * 1.4
        breath_pitch = math.cos(t * 0.77) * 2.1 + math.sin(t * 1.61) * 0.9
        breath_roll = math.sin(t * 0.95 + 0.7) * 2.3 + math.cos(t * 1.83) * 0.9
        rms_zoom = (rms - 0.45) * 0.032

        tx += breath_x
        ty += breath_y
        yaw += breath_yaw
        pitch += breath_pitch
        roll += breath_roll
        dist *= (1.0 - rms_zoom)

        # Macro factor: 1.0 when zoomed close (OLED sub-pixel grid vivid), 0.0 when wide pull-back
        zoom_ratio = self.base_dist / max(1.0, dist)
        macro_factor = max(0.0, min(1.0, (zoom_ratio - 0.62) / 0.42))
        # Shallow DOF widens slightly on wide shots so stanza overview stays legible while edges remain dreamy
        dof_strength = 0.88 + 0.34 * macro_factor

        return CameraState(
            tx=tx,
            ty=ty,
            dist=dist,
            yaw_deg=yaw,
            pitch_deg=pitch,
            roll_deg=roll,
            anchor_x=ax,
            anchor_y=ay,
            fov_px=self.fov_px,
            dof_strength=dof_strength,
            macro_factor=macro_factor,
        )

    def evaluate(self, t: float, fps: float = 60.0) -> CameraState:
        st = self.evaluate_raw(t)
        dt = 1.0 / max(15.0, fps)
        st_prev = self.evaluate_raw(max(0.0, t - dt))
        st_next = self.evaluate_raw(min(self.project.duration_sec, t + dt))
        # Estimate screen-space motion of target point (in output px per frame)
        scale = self.fov_px / max(1.0, st.dist)
        vx = -(st_next.tx - st_prev.tx) * 0.5 * scale
        vy = -(st_next.ty - st_prev.ty) * 0.5 * scale
        # Also include zoom/roll contribution to velocity magnitude
        vz = abs(st_next.dist - st_prev.dist) * 0.5 / max(1.0, st.dist) * 320.0
        st.vel_x = vx
        st.vel_y = vy
        st.vel_mag = math.hypot(vx, vy) + vz
        return st

    def compute_homography(self, st: CameraState, z_offset: float = 0.0) -> Tuple[np.ndarray, np.ndarray]:
        """
        Compute exact 3x3 projective homography H mapping 2D editor canvas (u, v, 1) -> output (x, y, 1)
        for a plane at world Z = z_offset (z_offset < 0 lifts element closer to camera, e.g. IntelliSense).
        Returns (H, H_inv).
        """
        ry = math.radians(st.yaw_deg)
        rx = math.radians(st.pitch_deg)
        rz = math.radians(st.roll_deg)

        cy, sy = math.cos(ry), math.sin(ry)
        cx, sx = math.cos(rx), math.sin(rx)
        cz, sz = math.cos(rz), math.sin(rz)

        Ry = np.array([[cy, 0.0, sy], [0.0, 1.0, 0.0], [-sy, 0.0, cy]], dtype=np.float64)
        Rx = np.array([[1.0, 0.0, 0.0], [0.0, cx, -sx], [0.0, sx, cx]], dtype=np.float64)
        Rz = np.array([[cz, -sz, 0.0], [sz, cz, 0.0], [0.0, 0.0, 1.0]], dtype=np.float64)

        R = Rz @ Rx @ Ry
        r0 = R[:, 0]
        r1 = R[:, 1]
        r2 = R[:, 2]

        t_vec = -r0 * st.tx - r1 * st.ty + r2 * z_offset + np.array([0.0, 0.0, st.dist], dtype=np.float64)
        M = np.column_stack([r0, r1, t_vec])
        K = np.array(
            [
                [st.fov_px, 0.0, st.anchor_x],
                [0.0, st.fov_px, st.anchor_y],
                [0.0, 0.0, 1.0],
            ],
            dtype=np.float64,
        )
        H = K @ M
        H_inv = np.linalg.inv(H)
        return H, H_inv

    def project_point(self, H: np.ndarray, u: float, v: float) -> Tuple[float, float]:
        p = H @ np.array([u, v, 1.0], dtype=np.float64)
        if abs(p[2]) < 1e-6:
            return (0.0, 0.0)
        return (float(p[0] / p[2]), float(p[1] / p[2]))
