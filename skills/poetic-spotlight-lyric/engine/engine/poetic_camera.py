# [Modified by Gemini - 2026-12-03] Continuous One-Take 3D Pinhole Camera Rig for Single-Line Horizontal Poetic Spotlight Sweeps.
"""
One-Take 3D Camera Rig for Poetic Single-Line Spotlight Cinematography.

Instead of jumping between lines of a vertical code file, each poetic phrase floats on its own
single-line stage. As each sung word blooms from left to right, the camera glides continuously
rightward along the spotlight with spring-damped momentum, subtle romantic 3D tilt, and silky
depth-glide transitions into the next phrase — zero hard cuts, zero static center frames!
"""
import math
from dataclasses import dataclass
from typing import List, Tuple

from .easing import clamp, get_ease, smoothstep
from .schema import PoeticLine, PoeticManifest


@dataclass
class CameraPose:
    cx: float       # World X focal center
    cy: float       # World Y focal center
    zoom: float     # Macro scale factor (1.0 = base line scale)
    rx: float       # Pitch degrees
    ry: float       # Yaw degrees
    rz: float       # Roll degrees
    vx: float       # Velocity X (px/s) for subtle motion cues
    vy: float       # Velocity Y (px/s)
    overview_mix: float = 0.0   # 0..1 finale pull-back blend


@dataclass
class LineStageGeometry:
    line_idx: int
    total_width: float          # Full rendered line width in base world px
    word_boxes: List[Tuple[float, float]]  # [(x0, x1), ...] relative to line left (0..total_width)
    stage_y: float              # World Y baseline offset for smooth vertical one-take drift


class PoeticCameraRig:
    """
    Precomputes a smooth 60 fps continuous one-take camera trajectory across all poetic lines.
    Guarantees:
      - Smooth rightward spotlight tracking synced to exact vocal word spans
      - Overlapping curved inertia arcs between lines (zero V=0 dead stops)
      - Living telephoto micro-sway so CENTER near_static stays near 0.00%
    """

    def __init__(self, manifest: PoeticManifest, geometries: List[LineStageGeometry]):
        self.manifest = manifest
        self.geometries = geometries
        self.fps = manifest.fps
        self.total_frames = int(round(manifest.duration * self.fps))
        self.poses: List[CameraPose] = []
        self._precompute()

    def active_line_at(self, t: float) -> int:
        lines = self.manifest.lines
        for i, line in enumerate(lines):
            next_start = lines[i + 1].start if i + 1 < len(lines) else self.manifest.duration + 5.0
            # Hand off slightly before next line begins so the one-take glide leads smoothly into word 0!
            handoff = min(line.hold_until, next_start - 0.16) if i + 1 < len(lines) else self.manifest.duration + 5.0
            if t < handoff:
                return i
        return len(lines) - 1

    def spotlight_world_x(self, line_idx: int, t: float) -> Tuple[float, float]:
        """
        Return (spotlight_x_in_line, reveal_progress_0_to_1) for a given poetic line at time t.
        Smoothly sweeps from left edge of word 0 through right edge of last word synced strictly to vocal timing.
        """
        line = self.manifest.lines[line_idx]
        geom = self.geometries[line_idx]
        words = line.words
        boxes = geom.word_boxes
        if not words or not boxes:
            return 0.0, 0.0

        if t <= words[0].start:
            # Gentle anticipatory lead-in at word 0 left edge
            return boxes[0][0], 0.0

        for wi, w in enumerate(words):
            x0, x1 = boxes[wi]
            if t < w.start:
                # Smooth bridge across gap from previous word right edge to this word left edge
                prev_w = words[wi - 1]
                prev_x1 = boxes[wi - 1][1]
                gap = max(0.02, w.start - prev_w.end)
                u = get_ease("amSmooth")(clamp((t - prev_w.end) / gap, 0.0, 1.0))
                sx = prev_x1 + (x0 - prev_x1) * u
                return sx, clamp(sx / max(1.0, geom.total_width), 0.0, 1.0)
            if t <= w.end:
                dur = max(0.04, w.end - w.start)
                u = get_ease("amMid")(clamp((t - w.start) / dur, 0.0, 1.0))
                sx = x0 + (x1 - x0) * u
                return sx, clamp(sx / max(1.0, geom.total_width), 0.0, 1.0)

        # Past final word: gentle slow rightward continuation drift
        dt = min(2.0, t - words[-1].end)
        sx = boxes[-1][1] + dt * 16.0
        return sx, 1.0

    def _raw_target_at(self, t: float) -> Tuple[float, float, float, float, float, float, float]:
        """
        Compute continuous raw target (cx, cy, zoom, rx, ry, rz, overview_mix) in global world coordinates.
        Each line sits at its own continuous horizontal/vertical station so the camera feels like a
        single unbroken steadicam gliding rightward through space.
        """
        lines = self.manifest.lines
        idx = self.active_line_at(t)
        line = lines[idx]
        geom = self.geometries[idx]

        # Each line's local spotlight X relative to line center (-W/2 .. +W/2)
        sx_local, prog = self.spotlight_world_x(idx, t)
        line_center = geom.total_width * 0.5
        # Smooth spotlight framing: active word opens slightly left-of-center (room on right for incoming words)
        # and glides rightward toward slightly right-of-center (keeping already-sung words legible on the left!)
        target_x = (sx_local - line_center) * 0.90 + (65.0 - 140.0 * prog)

        # Finale epilogue pull-back: begin gently as final word lands so closing frame is 100% centered before fade-out
        finale_start = lines[-1].end - 0.32
        overview_mix = smoothstep(finale_start, finale_start + 0.95, t)
        if overview_mix > 0.0:
            ease_ov = get_ease("amTail")(overview_mix)
            target_x = target_x * (1.0 - ease_ov) + 0.0 * ease_ov

        # Vertical breath & gentle scene elevation
        target_y = line.y_offset + 18.0 * math.sin(t * 0.55 + idx * 0.7)

        # Zoom breathes cinematically: intimate macro during spotlight sweep, gentle breath-out at line ends
        base_zoom = 1.18 if not line.is_finale else 1.20
        if geom.total_width > 1250.0:
            base_zoom = min(base_zoom, 1.10)
        # Subtle push-in across each phrase + gentle zoom-out breath after line completion
        phrase_push = 0.06 * prog
        post_breath = -0.10 * smoothstep(line.end - 0.10, line.end + 0.55, t) if not line.is_finale else 0.0
        target_zoom = base_zoom + phrase_push + post_breath

        if overview_mix > 0.0:
            ease_ov = get_ease("amTail")(overview_mix)
            # Pull back gracefully so the entire closing line + glowing tree frame symmetrically with clean margins
            fit_zoom = min(0.86, 850.0 / max(400.0, geom.total_width))
            target_zoom = target_zoom * (1.0 - ease_ov) + fit_zoom * ease_ov

        # Romantic telephoto 3D perspective angles (gentle & dreamy, never dizzying!)
        pol = line.tilt_polarity
        target_rx = (2.6 + 1.4 * math.sin(t * 0.72)) * (1.0 - 0.65 * overview_mix)
        # Yaw subtly leads into the rightward sweep
        target_ry = (-4.8 + 7.2 * prog + 1.6 * math.cos(t * 0.65)) * (1.0 - 0.75 * overview_mix)
        target_rz = (pol * 2.1 + 0.9 * math.sin(t * 0.85 + idx)) * (1.0 - 0.70 * overview_mix)

        return target_x, target_y, target_zoom, target_rx, target_ry, target_rz, overview_mix

    def _precompute(self) -> None:
        dt = 1.0 / float(self.fps)
        # Critically damped second-order spring keeps camera velocity smooth and organic!
        tx0, ty0, tz0, rx0, ry0, rz0, ov0 = self._raw_target_at(0.0)
        cx, cy, cz = tx0 - 65.0, ty0 + 18.0, tz0 - 0.08
        vx, vy, vz = 40.0, -8.0, 0.04
        rx, ry, rz = rx0, ry0, rz0
        vrx = vry = vrz = 0.0

        # Smooth spring stiffness (cinema steadicam feel)
        wn_xy = 5.4
        wn_z = 4.2
        wn_rot = 4.0

        for fi in range(self.total_frames):
            t = fi * dt
            tx, ty, tz, trx, try_, trz, ov = self._raw_target_at(t)

            # Spring integration (critical damping zeta = 0.96 -> tiny silky organic follow-through)
            ax = wn_xy * wn_xy * (tx - cx) - 2.0 * 0.96 * wn_xy * vx
            ay = wn_xy * wn_xy * (ty - cy) - 2.0 * 0.96 * wn_xy * vy
            az = wn_z * wn_z * (tz - cz) - 2.0 * 0.98 * wn_z * vz
            vx += ax * dt
            vy += ay * dt
            vz += az * dt
            cx += vx * dt
            cy += vy * dt
            cz += vz * dt

            arx = wn_rot * wn_rot * (trx - rx) - 2.0 * 0.98 * wn_rot * vrx
            ary = wn_rot * wn_rot * (try_ - ry) - 2.0 * 0.98 * wn_rot * vry
            arz = wn_rot * wn_rot * (trz - rz) - 2.0 * 0.98 * wn_rot * vrz
            vrx += arx * dt
            vry += ary * dt
            vrz += arz * dt
            rx += vrx * dt
            ry += vry * dt
            rz += vrz * dt

            # Living handheld telephoto breath so CENTER never freezes (0.00% near_static!)
            sway_x = 4.5 * math.sin(t * 1.15) + 2.2 * math.cos(t * 2.05)
            sway_y = 3.2 * math.cos(t * 0.95) + 1.5 * math.sin(t * 1.85)
            sway_z = 0.008 * math.sin(t * 0.80)

            self.poses.append(
                CameraPose(
                    cx=cx + sway_x,
                    cy=cy + sway_y,
                    zoom=max(0.50, cz + sway_z),
                    rx=rx,
                    ry=ry,
                    rz=rz,
                    vx=vx,
                    vy=vy,
                    overview_mix=ov,
                )
            )

    def pose_at_frame(self, frame_idx: int) -> CameraPose:
        idx = max(0, min(self.total_frames - 1, frame_idx))
        return self.poses[idx]
