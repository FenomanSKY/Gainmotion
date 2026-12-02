# [Modified by Gemini - 2026-12-02] Portable data-driven song manifest loader, validator, and cross-platform monospace font resolver.
"""Data-driven song manifest schema loader and validator."""
import json
import os
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, Tuple

from .theme import resolve_theme, tokenize_js_line


@dataclass
class SegmentSpec:
    text: str
    start: float
    end: float
    role: Optional[str] = None
    char_weights: Optional[List[float]] = None


@dataclass
class CodeLineSpec:
    line_num: int
    indent: int
    text: str
    start: float
    end: float
    segments: List[SegmentSpec] = field(default_factory=list)
    tokens: List[Tuple[str, str]] = field(default_factory=list)  # [(text, role), ...]
    char_roles: List[str] = field(default_factory=list)          # length == len(full_text)
    camera_mood: Dict[str, Any] = field(default_factory=dict)
    is_blank: bool = False
    breath_after: float = 0.0
    breath_zoom: float = 0.0


@dataclass
class EffectSpec:
    kind: str
    start: float
    end: float
    params: Dict[str, Any] = field(default_factory=dict)


@dataclass
class SongManifest:
    title: str
    artist: str
    width: int
    height: int
    fps: int
    duration: float
    audio_path: str
    rms_path: Optional[str]
    font_path: str
    theme: Dict[str, str]
    layout: Dict[str, Any]
    camera: Dict[str, Any]
    lines: List[CodeLineSpec]
    effects: List[EffectSpec]
    rms: List[float] = field(default_factory=list)


DEFAULT_FONT_CANDIDATES = [
    # Windows monospace fonts
    r"C:\Windows\Fonts\CascadiaMono.ttf",
    r"C:\Windows\Fonts\CascadiaCode.ttf",
    r"C:\Windows\Fonts\consola.ttf",
    os.path.join(os.path.expanduser("~"), "AppData", "Local", "Microsoft", "Windows", "Fonts", "JetBrainsMono-Regular.ttf"),
    os.path.join(os.path.expanduser("~"), "AppData", "Local", "Microsoft", "Windows", "Fonts", "UbuntuSansMono[wght].ttf"),
    # macOS monospace fonts
    "/System/Library/Fonts/Supplemental/Courier New.ttf",
    "/System/Library/Fonts/Menlo.ttc",
    "/Library/Fonts/JetBrainsMono-Regular.ttf",
    # Linux monospace fonts
    "/usr/share/fonts/truetype/jetbrains-mono/JetBrainsMono-Regular.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationMono-Regular.ttf",
]


def _pick_font(requested: Optional[str], base_dir: Optional[str] = None) -> str:
    if requested:
        if os.path.exists(requested):
            return requested
        if base_dir:
            rel = os.path.normpath(os.path.join(base_dir, requested))
            if os.path.exists(rel):
                return rel
    for p in DEFAULT_FONT_CANDIDATES:
        if os.path.exists(p):
            return p
    raise FileNotFoundError(
        "No local monospace TTF font found. Install CascadiaMono/JetBrainsMono/DejaVuSansMono "
        "or set 'font_path' in your song manifest JSON."
    )


def _expand_char_roles(full_text: str, explicit_tokens: Optional[List[dict]], role_overrides: Dict[str, str]) -> Tuple[List[Tuple[str, str]], List[str]]:
    if explicit_tokens:
        toks = [(str(t["text"]), str(t.get("role", "identifier"))) for t in explicit_tokens]
        joined = "".join(t[0] for t in toks)
        if joined == full_text:
            roles: List[str] = []
            for s, r in toks:
                roles.extend([r] * len(s))
            return toks, roles
    toks = tokenize_js_line(full_text, role_overrides=role_overrides)
    roles = []
    for s, r in toks:
        roles.extend([r] * len(s))
    if len(roles) < len(full_text):
        roles.extend(["identifier"] * (len(full_text) - len(roles)))
    return toks, roles[: len(full_text)]


def load_manifest(manifest_path: str) -> SongManifest:
    base_dir = os.path.dirname(os.path.abspath(manifest_path))
    with open(manifest_path, "r", encoding="utf-8") as f:
        raw = json.load(f)

    def resolve_path(p: Optional[str]) -> Optional[str]:
        if not p:
            return None
        if os.path.isabs(p):
            return p
        return os.path.normpath(os.path.join(base_dir, p))

    video = raw.get("video", {})
    width = int(video.get("width", 1080))
    height = int(video.get("height", 1920))
    fps = int(video.get("fps", 60))
    duration = float(video.get("duration", 29.0))

    audio_path = resolve_path(raw.get("audio_path"))
    if not audio_path or not os.path.exists(audio_path):
        raise FileNotFoundError(f"Audio file not found: {audio_path}")

    rms_path = resolve_path(raw.get("rms_path"))
    rms_values: List[float] = []
    if rms_path and os.path.exists(rms_path):
        with open(rms_path, "r", encoding="utf-8") as rf:
            rdata = json.load(rf)
        rms_values = list(rdata.get("rms_norm") or rdata.get("rms") or [])

    theme = resolve_theme(raw.get("theme", "obsidian_crimson"))
    role_overrides = dict(raw.get("token_roles", {}))

    layout_defaults = {
        "base_font_size": 31,
        "supersample": 3.5,          # 31 * 3.5 = 108.5 px -> native crisp macro at 3.2x zoom!
        "line_height_ratio": 2.05,
        "indent_spaces": 4,
        "gutter_ratio": 0.38,
        "gutter_gap": 28,
        "overview_margin_x": 110,
        "cursor_width_ratio": 0.58,
        "cursor_height_ratio": 1.10,
        "bloom_intensity": 1.0,
        "grain_amount": 3.5,
    }
    layout = {**layout_defaults, **raw.get("layout", {})}

    camera_defaults = {
        "fov_deg": 42.0,
        "macro_zoom": 3.18,
        "overview_zoom": 1.0,
        "cursor_screen_x": 0.62,     # Target X position of active cursor in frame width
        "cursor_screen_y": 0.485,    # Target Y position of active cursor in frame height
        "spring_stiffness": 58.0,
        "spring_damping": 13.8,
        "base_pitch": 4.2,
        "base_yaw": 5.5,
        "base_roll": 3.4,
        "drift_amp_x": 9.0,
        "drift_amp_y": 6.5,
        "drift_amp_roll": 1.45,
        "drift_amp_zoom": 0.055,
        "swoop_zoom_dip": 0.72,
        "motion_blur_strength": 1.0,
    }
    camera = {**camera_defaults, **raw.get("camera", {})}

    lines: List[CodeLineSpec] = []
    for item in raw.get("lines", []):
        line_num = int(item["line_num"])
        is_blank = bool(item.get("blank", False))
        indent = int(item.get("indent", 0))
        if is_blank:
            lines.append(
                CodeLineSpec(
                    line_num=line_num,
                    indent=0,
                    text="",
                    start=float(item.get("start", 0.0)),
                    end=float(item.get("end", 0.0)),
                    is_blank=True,
                )
            )
            continue

        segs_raw = item.get("segments", [])
        segments: List[SegmentSpec] = []
        if segs_raw:
            full_code = "".join(str(s["text"]) for s in segs_raw)
            for s in segs_raw:
                segments.append(
                    SegmentSpec(
                        text=str(s["text"]),
                        start=float(s["start"]),
                        end=float(s["end"]),
                        role=s.get("role"),
                    )
                )
            l_start = float(item.get("start", segments[0].start))
            l_end = float(item.get("end", segments[-1].end))
        else:
            full_code = str(item.get("text", ""))
            l_start = float(item["start"])
            l_end = float(item["end"])
            segments.append(SegmentSpec(text=full_code, start=l_start, end=l_end))

        # Apply segment-level role hints if provided
        line_overrides = dict(role_overrides)
        line_overrides.update(item.get("token_roles", {}))
        toks, char_roles = _expand_char_roles(full_code, item.get("tokens"), line_overrides)

        # If any segment explicitly declares a role, override its char slice
        cursor = 0
        for seg in segments:
            if seg.role:
                for k in range(cursor, min(len(char_roles), cursor + len(seg.text))):
                    if full_code[k] != " ":
                        char_roles[k] = seg.role
            cursor += len(seg.text)

        lines.append(
            CodeLineSpec(
                line_num=line_num,
                indent=indent,
                text=full_code,
                start=l_start,
                end=l_end,
                segments=segments,
                tokens=toks,
                char_roles=char_roles,
                camera_mood=dict(item.get("camera_mood", {})),
                is_blank=False,
                breath_after=float(item.get("breath_after", 0.0)),
                breath_zoom=float(item.get("breath_zoom", 0.0)),
            )
        )

    effects: List[EffectSpec] = []
    for ef in raw.get("effects", []):
        effects.append(
            EffectSpec(
                kind=str(ef["kind"]),
                start=float(ef["start"]),
                end=float(ef["end"]),
                params={k: v for k, v in ef.items() if k not in ("kind", "start", "end")},
            )
        )

    return SongManifest(
        title=str(raw.get("title", "Untitled")),
        artist=str(raw.get("artist", "")),
        width=width,
        height=height,
        fps=fps,
        duration=duration,
        audio_path=audio_path,
        rms_path=rms_path,
        font_path=_pick_font(raw.get("font_path"), base_dir=base_dir),
        theme=theme,
        layout=layout,
        camera=camera,
        lines=lines,
        effects=effects,
        rms=rms_values,
    )
