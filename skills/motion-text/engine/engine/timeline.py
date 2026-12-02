# [Modified by Gemini - 2026-12-02] Character-per-word vocal timing solver, code-line geometry, and crimson cursor trail history.
"""Character-level vocal timing solver and cursor kinematic state."""
import math
from dataclasses import dataclass
from typing import Dict, List, Optional, Tuple

from PIL import ImageFont

from .easing import clamp
from .schema import CodeLineSpec, SongManifest


@dataclass
class LineMetrics:
    line_num: int
    y_base: float            # World Y coordinate in base (1x overview) space
    x_gutter: float          # Gutter X coordinate
    x_code: float            # Starting X coordinate of first character (after indent)
    char_w: float            # Monospace advance in base space
    font_size: float         # Base font size
    line_height: float       # Base line height
    text_width: float        # Total width of code text in base space


@dataclass
class CursorState:
    line_idx: int
    char_count: int          # Number of visible characters on active line
    wx: float                # World X of cursor (base 1x space)
    wy: float                # World Y center of cursor (base 1x space)
    vx: float                # Instantaneous cursor velocity in base space (px/s)
    visible: bool
    typing_activity: float   # 0..1 indicator of recent keystroke
    trail: List[Tuple[float, float, float]]  # [(wx, wy, alpha), ...]


class SongTimeline:
    """Computes deterministic per-frame text reveal, active line, layout geometry, and cursor motion trail."""

    def __init__(self, manifest: SongManifest):
        self.manifest = manifest
        self.base_font_size = float(manifest.layout["base_font_size"])
        self.supersample = float(manifest.layout["supersample"])
        self.hi_font_size = int(round(self.base_font_size * self.supersample))

        # Measure exact FreeType monospace character advance at high DPI
        hi_font = ImageFont.truetype(manifest.font_path, self.hi_font_size)
        self.hi_char_w = float(hi_font.getlength("M"))
        self.char_w = self.hi_char_w / self.supersample
        self.line_height = self.base_font_size * float(manifest.layout["line_height_ratio"])
        self.indent_spaces = int(manifest.layout["indent_spaces"])
        self.gutter_gap = float(manifest.layout["gutter_gap"])

        # Compute line layout geometry in centered base 1x world coordinates
        self.line_metrics: List[LineMetrics] = []
        self.non_blank_indices: List[int] = []

        max_line_w = 0.0
        for idx, line in enumerate(manifest.lines):
            if not line.is_blank:
                self.non_blank_indices.append(idx)
                w_total = (line.indent * self.indent_spaces + len(line.text)) * self.char_w
                if w_total > max_line_w:
                    max_line_w = w_total

        # Gutter occupies ~2 small digits + gap
        gutter_col_w = self.base_font_size * float(manifest.layout["gutter_ratio"]) * 1.45 + self.gutter_gap
        total_block_w = gutter_col_w + max_line_w
        n_lines = len(manifest.lines)
        total_block_h = max(1, n_lines - 1) * self.line_height + self.base_font_size * 1.4

        # Center the whole code block nicely around world origin (0, 0)
        # Slightly shift left so overview feels balanced like reference (left_margin ~102px)
        self.block_left = -total_block_w * 0.50
        self.block_top = -total_block_h * 0.50
        self.block_width = total_block_w
        self.block_height = total_block_h
        self.block_center_x = 0.0
        self.block_center_y = 0.0

        # Auto-fit overview zoom if a future song has wider/taller lines
        safe_w = manifest.width - 2.0 * float(manifest.layout["overview_margin_x"])
        safe_h = manifest.height * 0.72
        self.auto_overview_zoom = min(
            float(manifest.camera.get("overview_zoom", 1.0)),
            safe_w / max(1.0, total_block_w),
            safe_h / max(1.0, total_block_h),
        )

        for idx, line in enumerate(manifest.lines):
            y_base = self.block_top + idx * self.line_height + self.base_font_size * 0.7
            x_gutter = self.block_left
            x_code = self.block_left + gutter_col_w + line.indent * self.indent_spaces * self.char_w
            text_w = len(line.text) * self.char_w
            self.line_metrics.append(
                LineMetrics(
                    line_num=line.line_num,
                    y_base=y_base,
                    x_gutter=x_gutter,
                    x_code=x_code,
                    char_w=self.char_w,
                    font_size=self.base_font_size,
                    line_height=self.line_height,
                    text_width=text_w,
                )
            )

        # Solve exact per-character appear timestamp for every non-blank line
        self.char_appear_times: List[List[float]] = []
        for line in manifest.lines:
            if line.is_blank or not line.text:
                self.char_appear_times.append([])
                continue
            times: List[float] = []
            for seg in line.segments:
                n = len(seg.text)
                if n == 0:
                    continue
                dur = max(0.016, seg.end - seg.start)
                if n == 1:
                    times.append(seg.start)
                else:
                    # Slight natural human typing cadence (punctuation/spaces slightly snappier)
                    weights = []
                    for ch in seg.text:
                        if ch == " ":
                            weights.append(0.65)
                        elif ch in "(){}[];.,\"'":
                            weights.append(0.75)
                        else:
                            weights.append(1.0)
                    total_w = sum(weights[:-1]) if n > 1 else 1.0
                    # Leave a tiny 12% landing cushion before segment end so last char completes cleanly on vocal
                    span = dur * 0.88
                    acc = 0.0
                    for i in range(n):
                        times.append(seg.start + (acc / max(1e-6, total_w)) * span)
                        if i < n - 1:
                            acc += weights[i]
            # Pad or trim defensively
            if len(times) < len(line.text):
                last_t = times[-1] if times else line.start
                times.extend([last_t] * (len(line.text) - len(times)))
            self.char_appear_times.append(times[: len(line.text)])

        # Precompute line activation windows (handles carriage-return lead time!)
        self.line_windows: List[Tuple[int, float, float]] = []  # (line_idx, active_start, active_end)
        for k, idx in enumerate(self.non_blank_indices):
            line = manifest.lines[idx]
            if k == 0:
                a_start = 0.0
            else:
                prev_idx = self.non_blank_indices[k - 1]
                prev_line = manifest.lines[prev_idx]
                gap = line.start - prev_line.end
                # Cursor lands on new line smoothly shortly before first char types
                lead = min(0.28, max(0.06, gap * 0.48)) if gap > 0.08 else max(0.0, gap * 0.5)
                a_start = line.start - lead
            a_end = line.end
            self.line_windows.append((idx, a_start, a_end))

    def get_rms(self, t: float) -> float:
        rms = self.manifest.rms
        if not rms:
            return 0.45 + 0.15 * math.sin(t * 4.0)
        f = t * self.manifest.fps
        i0 = int(math.floor(f))
        frac = f - i0
        i0 = max(0, min(len(rms) - 1, i0))
        i1 = max(0, min(len(rms) - 1, i0 + 1))
        return rms[i0] * (1.0 - frac) + rms[i1] * frac

    def get_rms_smooth(self, t: float, window_frames: int = 8) -> float:
        rms = self.manifest.rms
        if not rms:
            return 0.5
        center = int(round(t * self.manifest.fps))
        lo = max(0, center - window_frames)
        hi = min(len(rms), center + window_frames + 1)
        if hi <= lo:
            return 0.0
        return sum(rms[lo:hi]) / (hi - lo)

    def visible_char_count(self, line_idx: int, t: float) -> int:
        times = self.char_appear_times[line_idx]
        if not times:
            return 0
        # Binary or linear count (lines are <= 50 chars, linear is instant)
        cnt = 0
        for ct in times:
            if t >= ct:
                cnt += 1
            else:
                break
        return cnt

    def char_ignition(self, line_idx: int, char_idx: int, t: float) -> float:
        """Returns 0..1 brightness ignition pop for freshly typed characters (decays over 0.14s)."""
        times = self.char_appear_times[line_idx]
        if char_idx < 0 or char_idx >= len(times):
            return 0.0
        dt = t - times[char_idx]
        if dt < 0.0 or dt > 0.16:
            return 0.0
        return (1.0 - dt / 0.16) ** 2

    def char_alpha(self, line_idx: int, char_idx: int, t: float) -> float:
        """2-frame micro-fade reveal for crisp yet silky character emergence."""
        times = self.char_appear_times[line_idx]
        if char_idx < 0 or char_idx >= len(times):
            return 0.0
        dt = t - times[char_idx]
        if dt < 0.0:
            return 0.0
        return clamp(dt / 0.036, 0.0, 1.0)

    def active_line_at(self, t: float) -> int:
        active = self.non_blank_indices[0] if self.non_blank_indices else 0
        for idx, a_start, _ in self.line_windows:
            if t >= a_start:
                active = idx
            else:
                break
        return active

    def cursor_world_pos(self, t: float) -> Tuple[int, int, float, float]:
        line_idx = self.active_line_at(t)
        cnt = self.visible_char_count(line_idx, t)
        m = self.line_metrics[line_idx]
        wx = m.x_code + cnt * m.char_w + m.char_w * 0.22
        wy = m.y_base
        return line_idx, cnt, wx, wy

    def cursor_state(self, t: float) -> CursorState:
        line_idx, cnt, wx, wy = self.cursor_world_pos(t)
        dt = 1.0 / max(1, self.manifest.fps)

        # Compute recent keystroke activity (0..1)
        times = self.char_appear_times[line_idx]
        recent_dt = 999.0
        if cnt > 0 and cnt - 1 < len(times):
            recent_dt = max(0.0, t - times[cnt - 1])
        typing_activity = clamp(1.0 - recent_dt / 0.22, 0.0, 1.0)

        # Build 6-frame historical motion trail (only on same line so carriage-return doesn't smear across whole screen)
        trail: List[Tuple[float, float, float]] = []
        prev_wx = wx
        for k in range(1, 7):
            tk = max(0.0, t - k * dt)
            li_k, _, wx_k, wy_k = self.cursor_world_pos(tk)
            if li_k == line_idx:
                if k == 1:
                    prev_wx = wx_k
                if abs(wx - wx_k) > 0.5:
                    # Exponential decay alpha for smooth glowing crimson ghosting
                    alpha = 0.58 * math.exp(-0.42 * k)
                    trail.append((wx_k, wy_k, alpha))
        vx = (wx - prev_wx) / dt

        # Check if any effect hides cursor (none normally, stays iconic!)
        visible = True
        for ef in self.manifest.effects:
            if ef.kind == "dramatic_snap" and ef.start + 0.08 <= t <= ef.end - 0.04:
                visible = False

        return CursorState(
            line_idx=line_idx,
            char_count=cnt,
            wx=wx,
            wy=wy,
            vx=vx,
            visible=visible,
            typing_activity=typing_activity,
            trail=trail,
        )

    def get_line_index_by_num(self, line_num: int) -> Optional[int]:
        for idx, line in enumerate(self.manifest.lines):
            if line.line_num == line_num:
                return idx
        return None
