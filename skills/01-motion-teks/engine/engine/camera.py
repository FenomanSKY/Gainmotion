# [Diubah oleh Gemini - 2026-12-02] Sistem Kamera 3D Pinhole dengan Additive Keyframe Overlapping, Spring Tracking, Carriage-Return Swoop Arc, dan Living Drift.
"""3D Pinhole Camera Rig with Additive Keyframe Overlapping & organic inertia arcs."""
import math
from dataclasses import dataclass
from typing import Dict, List, Tuple

import numpy as np

from .easing import add_delta, clamp, get_ease, pulse_bell, smoothstep
from .schema import SongManifest
from .timeline import SongTimeline


@dataclass
class CameraPose:
    cx: float                # World X point looked at (base 1x coordinates)
    cy: float                # World Y point looked at (base 1x coordinates)
    zoom: float              # Effective magnification (1.0 = overview, ~3.2 = macro typing)
    rx: float                # Pitch in degrees (tilt forward/backward in 3D)
    ry: float                # Yaw in degrees (look slightly from left/right)
    rz: float                # Roll in degrees (dutch tilt)
    dof_strength: float      # 1.0 = strong focal DOF on active line, 0.0 = all lines crisp (overview)
    vx: float                # Screen-space velocity X (px/s) for directional motion blur
    vy: float                # Screen-space velocity Y (px/s) for directional motion blur
    screen_offset_x: float   # Target pixel offset from screen center X
    screen_offset_y: float   # Target pixel offset from screen center Y


class CameraRig3D:
    """
    Continuous-momentum 3D camera engine combining:
    1. Critical-damped cursor spring tracking (no rigid lock, no V=0 stops)
    2. Additive Keyframe Overlapping carriage-return diagonal swoop arcs (X/Y phase-offset curves)
    3. End-of-line zoom-out breath & stanza close mini-overviews
    4. Dynamic 3D perspective tilt (pitch/yaw/roll) responding to typing direction & line mood
    5. Effect-driven choreography (3D echo tunnel pitch-up, dramatic snap reset, grand pull-back outro)
    6. Continuous multi-harmonic living drift + subtle RMS beat breath (guarantees ~0.00% near_static)
    """

    def __init__(self, manifest: SongManifest, timeline: SongTimeline):
        self.manifest = manifest
        self.timeline = timeline
        self.cfg = manifest.camera
        self.fps = manifest.fps
        self.total_frames = int(round(manifest.duration * self.fps))
        self.poses: List[CameraPose] = []
        self._bake_camera_track()

    def _compute_target_at(self, t: float) -> Tuple[float, float, float, float, float, float, float]:
        """Compute ideal desired (wx, wy, zoom, rx, ry, rz, dof) before spring smoothing & additive layers."""
        tl = self.timeline
        cfg = self.cfg
        line_idx, cnt, cursor_wx, cursor_wy = tl.cursor_world_pos(t)
        line = self.manifest.lines[line_idx]
        m = tl.line_metrics[line_idx]

        # Base macro zoom & line mood overrides
        mood = line.camera_mood
        base_zoom = float(mood.get("zoom", cfg["macro_zoom"]))

        # Position camera slightly left of cursor so cursor rides comfortably around cursor_screen_x (~62%)
        # screen_x = W/2 + (cursor_wx - cx) * zoom => cx = cursor_wx - (cursor_screen_x - 0.5) * W / zoom
        # We handle screen anchor offset smoothly!
        lead_x = (float(cfg["cursor_screen_x"]) - 0.5) * self.manifest.width / max(0.5, base_zoom)
        # Keep the beginning of short lines nicely framed (don't push line start off right edge)
        if cnt < 4:
            blend_start = clamp(cnt / 4.0)
            lead_x *= (0.38 + 0.62 * blend_start)

        target_x = cursor_wx - lead_x
        target_y = cursor_wy

        # Alternating gentle 3D perspective angle per line (matches reference +4deg / -4deg rhythm!)
        non_blank_rank = tl.non_blank_indices.index(line_idx) if line_idx in tl.non_blank_indices else 0
        sign = 1.0 if (non_blank_rank % 2 == 0) else -1.0

        # Line progress 0..1 drives subtle continuous yaw sweep as camera tracks right
        line_prog = clamp((t - line.start) / max(0.25, line.end - line.start))
        target_rx = float(mood.get("rx", cfg["base_pitch"])) + 1.4 * math.sin(line_prog * math.pi)
        target_ry = float(mood.get("ry", sign * cfg["base_yaw"])) - (line_prog - 0.5) * 4.5
        target_rz = float(mood.get("rz", sign * cfg["base_roll"])) - sign * line_prog * 1.4
        target_dof = 1.0

        return target_x, target_y, base_zoom, target_rx, target_ry, target_rz, target_dof

    def _bake_camera_track(self):
        """
        Bake smooth 60fps camera track with:
        - Spring-coupled continuous tracking (sub-stepped at 240Hz for rock-solid numerical stability)
        - Overlapping additive pulses for line breaths, carriage-return swoop arcs, and special effects
        """
        dt = 1.0 / self.fps
        substeps = 4
        sub_dt = dt / substeps

        stiff = float(self.cfg["spring_stiffness"])
        damp = float(self.cfg["spring_damping"])

        # Initialize state at t=0
        tx0, ty0, tz0, rx0, ry0, rz0, dof0 = self._compute_target_at(0.0)
        x, vx = tx0 - 18.0, 26.0   # Begin already in gentle forward motion (no static frame 0!)
        y, vy = ty0 + 8.0, -10.0
        zoom, vzoom = tz0 * 1.12, -0.35
        rx, vrx = rx0 + 1.5, 0.0
        ry, vry = ry0 - 2.0, 0.0
        rz, vrz = rz0, 0.0
        dof = dof0

        # Precompute carriage-return transition events between consecutive non-blank lines
        tl = self.timeline
        swoops: List[dict] = []
        for k in range(1, len(tl.line_windows)):
            prev_idx, _, prev_end = tl.line_windows[k - 1]
            curr_idx, curr_active, _ = tl.line_windows[k]
            prev_line = self.manifest.lines[prev_idx]
            curr_line = self.manifest.lines[curr_idx]
            gap = max(0.08, curr_line.start - prev_end)
            # Zoom-out breath starts slightly BEFORE line ends (Additive Keyframe Overlapping ~70%!)
            breath_dur = prev_line.breath_after if prev_line.breath_after > 0 else min(0.55, max(0.28, gap * 0.85))
            dip_ratio = prev_line.breath_zoom if prev_line.breath_zoom > 0 else float(self.cfg["swoop_zoom_dip"])
            swoops.append({
                "s": prev_end - 0.12,
                "peak": prev_end + breath_dur * 0.42,
                "e": curr_line.start + 0.18,
                "dip": dip_ratio,
                "arc_y": -18.0,   # Subtle upward arc before dipping into next line
                "roll_kick": -2.4 if (k % 2 == 1) else 2.4,
            })

        # Find special effects affecting camera
        tunnel_efs = [e for e in self.manifest.effects if e.kind == "echo_tunnel"]
        outro_efs = [e for e in self.manifest.effects if e.kind == "overview_outro"]
        snap_efs = [e for e in self.manifest.effects if e.kind == "dramatic_snap"]
        auto_efs = [e for e in self.manifest.effects if e.kind == "autocomplete"]

        raw_poses: List[CameraPose] = []
        for fi in range(self.total_frames + 1):
            t = fi * dt
            # Check if we just crossed a dramatic snap reset (instant clean cut into new macro framing)
            for sef in snap_efs:
                snap_t = sef.start + (sef.end - sef.start) * 0.55
                if abs(t - snap_t) < dt * 0.6:
                    nx, ny, nz, nrx, nry, nrz, _ = self._compute_target_at(sef.end + 0.05)
                    x, vx = nx - 12.0, 22.0
                    y, vy = ny + 4.0, -5.0
                    zoom, vzoom = nz * 1.08, -0.20
                    rx, vrx = nrx, 0.0
                    ry, vry = nry, 0.0
                    rz, vrz = nrz, 0.0

            # Integrate spring towards target over substeps
            for step in range(substeps):
                ts = t + step * sub_dt
                tx, ty, tzoom, trx, try_, trz, tdof = self._compute_target_at(ts)

                # Slightly different X vs Y spring stiffness creates natural curved diagonal carriage-return arcs!
                ax = stiff * 1.18 * (tx - x) - damp * 1.04 * vx
                ay = stiff * 0.88 * (ty - y) - damp * 0.96 * vy
                az = stiff * 0.72 * (tzoom - zoom) - damp * 0.95 * vzoom
                arx = stiff * 0.55 * (trx - rx) - damp * 0.92 * vrx
                ary = stiff * 0.55 * (try_ - ry) - damp * 0.92 * vry
                arz = stiff * 0.55 * (trz - rz) - damp * 0.92 * vrz

                vx += ax * sub_dt
                x += vx * sub_dt
                vy += ay * sub_dt
                y += vy * sub_dt
                vzoom += az * sub_dt
                zoom += vzoom * sub_dt
                vrx += arx * sub_dt
                rx += vrx * sub_dt
                vry += ary * sub_dt
                ry += vry * sub_dt
                vrz += arz * sub_dt
                rz += vrz * sub_dt
                dof += (tdof - dof) * min(1.0, sub_dt * 12.0)

            # Layer 2: Additive overlapping carriage-return zoom-out breaths & arc impulses
            eff_x = x
            eff_y = y
            eff_zoom = zoom
            eff_rx = rx
            eff_ry = ry
            eff_rz = rz
            eff_dof = dof

            for sw in swoops:
                w = pulse_bell(t, sw["s"], sw["peak"], sw["e"], 1.0, "amOut", "amSmooth")
                if w > 1e-4:
                    # Multiplicative zoom dip so it scales naturally
                    eff_zoom *= (1.0 - (1.0 - sw["dip"]) * w)
                    eff_y += sw["arc_y"] * w
                    eff_rz += sw["roll_kick"] * w
                    eff_dof *= (1.0 - 0.45 * w)

            # Layer 3: Continuous multi-harmonic living drift + RMS micro-breath (ZERO static frames!)
            rms = tl.get_rms_smooth(t, window_frames=6)
            drift_x = float(self.cfg["drift_amp_x"]) * (
                0.65 * math.sin(t * 1.35) + 0.35 * math.cos(t * 2.42 + 0.8)
            )
            drift_y = float(self.cfg["drift_amp_y"]) * (
                0.60 * math.cos(t * 1.12 + 0.4) + 0.40 * math.sin(t * 2.15)
            )
            drift_roll = float(self.cfg["drift_amp_roll"]) * math.sin(t * 1.05 + 0.3)
            drift_yaw = 1.6 * math.cos(t * 0.92 + 1.1)
            drift_pitch = 1.1 * math.sin(t * 0.85)
            drift_zoom = 1.0 + float(self.cfg["drift_amp_zoom"]) * math.sin(t * 1.55) + 0.022 * (rms - 0.45)

            eff_x += drift_x / max(1.0, eff_zoom)
            eff_y += drift_y / max(1.0, eff_zoom)
            eff_zoom *= drift_zoom
            eff_rx += drift_pitch
            eff_ry += drift_yaw
            eff_rz += drift_roll

            # Layer 3b: Gentle framing nudge during autocomplete popup so entire suggestion card sits cleanly centered!
            for aef in auto_efs:
                if aef.start - 0.15 <= t <= aef.end + 0.25:
                    aw = smoothstep(aef.start - 0.12, aef.start + 0.18, t) * (1.0 - smoothstep(aef.end - 0.12, aef.end + 0.22, t))
                    eff_x += 48.0 * aw
                    eff_y += 22.0 * aw
                    eff_zoom *= (1.0 - 0.10 * aw)

            # Layer 4: Echo Tunnel Climax Camera Choreography
            for tef in tunnel_efs:
                if tef.start - 0.15 <= t <= tef.end + 0.25:
                    in_w = smoothstep(tef.start, tef.start + 0.65, t)
                    out_w = 1.0 - smoothstep(tef.end - 0.35, tef.end + 0.10, t)
                    tw = in_w * out_w
                    if tw > 1e-4:
                        prog = clamp((t - tef.start) / max(0.1, tef.end - tef.start))
                        # Pull back gently & tilt steeply so dense receding 3D echo tunnel climbs above foreground line!
                        target_t_zoom = float(tef.params.get("camera_zoom", 2.15)) + 0.14 * math.sin(prog * math.pi) + 0.10 * rms
                        eff_zoom = eff_zoom * (1.0 - tw) + target_t_zoom * tw
                        # Center horizontally on the echoed phrase & place active line around y=56% so tunnel fills upper half!
                        line_num = int(tef.params.get("line_num", 14))
                        lidx = tl.get_line_index_by_num(line_num)
                        if lidx is not None:
                            lm = tl.line_metrics[lidx]
                            anchor_x = lm.x_code + lm.text_width * 0.50
                            anchor_y = lm.y_base - lm.line_height * 1.10
                            eff_x = eff_x * (1.0 - tw) + anchor_x * tw
                            eff_y = eff_y * (1.0 - tw) + anchor_y * tw
                        # Dramatic 3D perspective tilt matching frame_15.50s.png!
                        t_rx = float(tef.params.get("pitch", 26.0)) + 4.0 * math.sin(prog * math.pi)
                        t_ry = -3.5 + 8.0 * prog
                        t_rz = -5.0 + 7.5 * prog
                        eff_rx = eff_rx * (1.0 - tw) + t_rx * tw
                        eff_ry = eff_ry * (1.0 - tw) + t_ry * tw
                        eff_rz = eff_rz * (1.0 - tw) + t_rz * tw
                        eff_dof = eff_dof * (1.0 - 0.55 * tw)

            # Layer 5: Grand Pull-Back Overview Outro
            for oef in outro_efs:
                if t >= oef.start:
                    pull_dur = float(oef.params.get("pull_duration", 0.78))
                    p_pull = clamp((t - oef.start) / max(0.1, pull_dur))
                    e_pull = get_ease(oef.params.get("ease", "amTail"))(p_pull)
                    ov_zoom = float(oef.params.get("overview_zoom", tl.auto_overview_zoom))
                    # Subtle continuous majestic pull-back drift even after settling so end never freezes!
                    post_t = max(0.0, t - (oef.start + pull_dur))
                    ov_zoom_live = ov_zoom * (1.0 - 0.045 * post_t)

                    eff_x = eff_x * (1.0 - e_pull) + tl.block_center_x * e_pull
                    eff_y = eff_y * (1.0 - e_pull) + (tl.block_center_y + 10.0 * post_t) * e_pull
                    eff_zoom = eff_zoom * (1.0 - e_pull) + ov_zoom_live * e_pull
                    # Settle angles close to flat (keep tiny organic floating tilt ~0.9 deg!)
                    eff_rx = eff_rx * (1.0 - e_pull) + (1.2 * math.sin(t * 0.9)) * e_pull
                    eff_ry = eff_ry * (1.0 - e_pull) + (1.4 * math.cos(t * 0.8)) * e_pull
                    eff_rz = eff_rz * (1.0 - e_pull) + (-0.6 + 0.8 * math.sin(t * 1.1)) * e_pull
                    eff_dof = eff_dof * (1.0 - e_pull)

            # Screen Y anchor slightly above exact center (matching frame_01.50s..21.00s y=890..940)
            off_y = (float(self.cfg["cursor_screen_y"]) - 0.5) * self.manifest.height
            # During overview, center vertically on exact screen center!
            for oef in outro_efs:
                if t >= oef.start:
                    p_pull = clamp((t - oef.start) / max(0.1, float(oef.params.get("pull_duration", 0.78))))
                    off_y *= (1.0 - get_ease("amTail")(p_pull))

            raw_poses.append(
                CameraPose(
                    cx=eff_x,
                    cy=eff_y,
                    zoom=max(0.55, eff_zoom),
                    rx=eff_rx,
                    ry=eff_ry,
                    rz=eff_rz,
                    dof_strength=clamp(eff_dof, 0.0, 1.0),
                    vx=0.0,
                    vy=0.0,
                    screen_offset_x=0.0,
                    screen_offset_y=off_y,
                )
            )

        # Compute exact screen-space camera velocity (px/s) for velocity-driven directional motion blur
        for i in range(len(raw_poses)):
            p_prev = raw_poses[max(0, i - 1)]
            p_next = raw_poses[min(len(raw_poses) - 1, i + 1)]
            span = (min(len(raw_poses) - 1, i + 1) - max(0, i - 1)) * dt
            if span > 1e-6:
                raw_poses[i].vx = -(p_next.cx - p_prev.cx) * raw_poses[i].zoom / span
                raw_poses[i].vy = -(p_next.cy - p_prev.cy) * raw_poses[i].zoom / span

        self.poses = raw_poses

    def pose_at_frame(self, frame_idx: int) -> CameraPose:
        i = max(0, min(len(self.poses) - 1, frame_idx))
        return self.poses[i]

    def pose_at_time(self, t: float) -> CameraPose:
        f = t * self.fps
        i0 = int(math.floor(f))
        frac = f - i0
        i0 = max(0, min(len(self.poses) - 1, i0))
        i1 = max(0, min(len(self.poses) - 1, i0 + 1))
        a, b = self.poses[i0], self.poses[i1]
        return CameraPose(
            cx=a.cx + (b.cx - a.cx) * frac,
            cy=a.cy + (b.cy - a.cy) * frac,
            zoom=a.zoom + (b.zoom - a.zoom) * frac,
            rx=a.rx + (b.rx - a.rx) * frac,
            ry=a.ry + (b.ry - a.ry) * frac,
            rz=a.rz + (b.rz - a.rz) * frac,
            dof_strength=a.dof_strength + (b.dof_strength - a.dof_strength) * frac,
            vx=a.vx + (b.vx - a.vx) * frac,
            vy=a.vy + (b.vy - a.vy) * frac,
            screen_offset_x=a.screen_offset_x + (b.screen_offset_x - a.screen_offset_x) * frac,
            screen_offset_y=a.screen_offset_y + (b.screen_offset_y - a.screen_offset_y) * frac,
        )

    def plane_homography(
        self,
        pose: CameraPose,
        tex_origin_x: float,
        tex_origin_y: float,
        tex_scale: float,
        plane_z_offset: float = 0.0,
        plane_y_offset: float = 0.0,
        plane_x_offset: float = 0.0,
        extra_rx: float = 0.0,
        extra_ry: float = 0.0,
        extra_rz: float = 0.0,
    ) -> np.ndarray:
        """
        Compute exact 3x3 perspective homography mapping source texture pixel (u, v)
        to output 1080x1920 screen pixel (sx, sy) using a true 3D pinhole camera!

        Source pixel (u, v) -> World 2D point on code plane:
          wx = tex_origin_x + u / tex_scale + plane_x_offset
          wy = tex_origin_y + v / tex_scale + plane_y_offset
          wz = plane_z_offset
        Camera is positioned looking at (pose.cx, pose.cy, 0) from distance D = focal / pose.zoom.
        """
        W, H = float(self.manifest.width), float(self.manifest.height)
        fov_rad = math.radians(float(self.cfg.get("fov_deg", 42.0)))
        focal = (H * 0.5) / math.tan(fov_rad * 0.5)

        # Camera distance along +Z axis so that at wz=0, screen scale == pose.zoom
        cam_dist = focal / max(0.25, pose.zoom)

        # Rotation matrix R = Rz * Ry * Rx
        rx_r = math.radians(pose.rx + extra_rx)
        ry_r = math.radians(pose.ry + extra_ry)
        rz_r = math.radians(pose.rz + extra_rz)

        cx_r, sx_r = math.cos(rx_r), math.sin(rx_r)
        cy_r, sy_r = math.cos(ry_r), math.sin(ry_r)
        cz_r, sz_r = math.cos(rz_r), math.sin(rz_r)

        Rx = np.array([[1, 0, 0], [0, cx_r, -sx_r], [0, sx_r, cx_r]], dtype=np.float64)
        Ry = np.array([[cy_r, 0, sy_r], [0, 1, 0], [-sy_r, 0, cy_r]], dtype=np.float64)
        Rz = np.array([[cz_r, -sz_r, 0], [sz_r, cz_r, 0], [0, 0, 1]], dtype=np.float64)
        R = Rz @ Ry @ Rx

        # Local plane point relative to camera look-at (pose.cx, pose.cy, 0):
        # p_local = [ (tex_origin_x + plane_x_offset - pose.cx) + (1/tex_scale)*u,
        #             (tex_origin_y + plane_y_offset - pose.cy) + (1/tex_scale)*v,
        #             plane_z_offset ]
        inv_s = 1.0 / tex_scale
        tx = tex_origin_x + plane_x_offset - pose.cx
        ty = tex_origin_y + plane_y_offset - pose.cy
        tz = plane_z_offset

        # Affine map M_plane: [u, v, 1]^T -> [px, py, pz]^T
        M_plane = np.array([
            [inv_s, 0.0, tx],
            [0.0, inv_s, ty],
            [0.0, 0.0, tz],
        ], dtype=np.float64)

        # Transform into camera space: P_cam = R * M_plane * [u,v,1]^T + [0, 0, cam_dist]^T
        # Notice translation [0,0,cam_dist] adds to column 2!
        P_cam = R @ M_plane
        P_cam[2, 2] += cam_dist

        # Intrinsic matrix K projecting camera space to screen pixels
        cx_scr = W * 0.5 + pose.screen_offset_x
        cy_scr = H * 0.5 + pose.screen_offset_y
        K = np.array([
            [focal, 0.0, cx_scr],
            [0.0, focal, cy_scr],
            [0.0, 0.0, 1.0],
        ], dtype=np.float64)

        H_mat = K @ P_cam
        if abs(H_mat[2, 2]) > 1e-9:
            H_mat /= H_mat[2, 2]
        return H_mat
