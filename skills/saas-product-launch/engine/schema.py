# [Modified by Gemini - 2026-12-05] Portable schema loader, relative asset path resolver, and strict validator for Gainmotion Skill #08 (saas-product-launch)
from __future__ import annotations

import json
import subprocess
import wave
from pathlib import Path
from typing import Any


REQUIRED_SECTIONS = (
    "meta",
    "palette",
    "scene1_opening",
    "scene2_everywhere",
    "scene3_trail",
    "scene4_tabs",
    "scene5_slows",
    "scene6_dark",
    "scene7_phone",
    "scene8_cards",
    "scene9_lockup",
)


def hex_to_rgb_u8(hex_color: str) -> tuple[int, int, int]:
    """Parse #RRGGBB or #RGB hex string into (r, g, b) 0..255."""
    s = str(hex_color).strip().lstrip("#")
    if len(s) == 3:
        s = "".join(ch * 2 for ch in s)
    if len(s) < 6:
        raise ValueError(f"Invalid hex color: {hex_color!r}")
    return int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16)


def hex_to_rgba_u8(hex_color: str, alpha: int = 255) -> tuple[int, int, int, int]:
    r, g, b = hex_to_rgb_u8(hex_color)
    return r, g, b, max(0, min(255, int(alpha)))


def hex_to_rgb_f(hex_color: str) -> tuple[float, float, float]:
    r, g, b = hex_to_rgb_u8(hex_color)
    return r / 255.0, g / 255.0, b / 255.0


def hex_to_rgba_f(hex_color: str, alpha: float = 1.0) -> tuple[float, float, float, float]:
    r, g, b = hex_to_rgb_f(hex_color)
    return r, g, b, float(alpha)


def resolve_asset_path(raw_path: str, manifest_path: Path) -> Path:
    """Resolve an audio or image path relative to the manifest directory if not absolute."""
    p = Path(raw_path)
    if p.is_absolute():
        return p
    candidate = (manifest_path.parent / p).resolve()
    if candidate.exists():
        return candidate
    return p.resolve()


def resolve_audio_path(raw_path: str, manifest_path: Path) -> Path:
    """Backward-compatible alias for resolving audio_path relative to the manifest."""
    return resolve_asset_path(raw_path, manifest_path)


def probe_audio_duration(audio_path: Path) -> float:
    """Get exact audio duration in seconds via wave or ffprobe fallback."""
    if not audio_path.exists():
        raise FileNotFoundError(f"Audio file not found: {audio_path}")
    if audio_path.suffix.lower() == ".wav":
        try:
            with wave.open(str(audio_path), "rb") as w:
                sr = w.getframerate()
                if sr > 0:
                    return w.getnframes() / float(sr)
        except Exception:
            pass
    out = subprocess.check_output(
        [
            "ffprobe",
            "-v",
            "error",
            "-show_entries",
            "format=duration",
            "-of",
            "default=noprint_wrappers=1:nokey=1",
            str(audio_path),
        ],
        text=True,
    ).strip()
    return float(out)


def validate_manifest(data: dict[str, Any]) -> None:
    """Strict structural validation ensuring all 9 scenes are fully data-driven."""
    if not isinstance(data, dict):
        raise ValueError("Manifest root must be a JSON object")
    for sec in REQUIRED_SECTIONS:
        if sec not in data or not isinstance(data[sec], dict):
            raise ValueError(f"Missing or invalid required section: {sec}")

    meta = data["meta"]
    w = int(meta.get("width", 1920))
    h = int(meta.get("height", 1080))
    fps = int(meta.get("fps", 60))
    dur = float(meta.get("duration_s", 19.1667))
    if w <= 0 or h <= 0 or (w % 2) != 0 or (h % 2) != 0:
        raise ValueError(f"Video dimensions must be positive even integers, got {w}x{h}")
    if fps <= 0:
        raise ValueError(f"FPS must be positive, got {fps}")
    if dur <= 0.0:
        raise ValueError(f"duration_s must be positive, got {dur}")

    if len(data["scene1_opening"].get("words", [])) < 1:
        raise ValueError("scene1_opening.words must have at least 1 word")
    if len(data["scene3_trail"].get("icons", [])) != 3:
        raise ValueError("scene3_trail.icons must have exactly 3 icon entries")
    if len(data["scene4_tabs"].get("cards", [])) < 1:
        raise ValueError("scene4_tabs.cards must have at least 1 card")
    if len(data["scene5_slows"].get("words", [])) < 1:
        raise ValueError("scene5_slows.words must have at least 1 word")
    if len(data["scene7_phone"].get("orbit_icons", [])) < 1:
        raise ValueError("scene7_phone.orbit_icons must have at least 1 orbiting icon")
    if len(data["scene8_cards"].get("cards", [])) != 3:
        raise ValueError("scene8_cards.cards must have exactly 3 feature cards")
    if len(data["scene9_lockup"].get("tagline_words", [])) < 1:
        raise ValueError("scene9_lockup.tagline_words must have at least 1 word")


def load_manifest(manifest_path: str | Path) -> dict[str, Any]:
    """Load, validate, and normalize a SaaS product launch JSON manifest."""
    path = Path(manifest_path).resolve()
    raw = json.loads(path.read_text(encoding="utf-8"))
    validate_manifest(raw)

    meta = dict(raw["meta"])
    meta["width"] = int(meta.get("width", 1920))
    meta["height"] = int(meta.get("height", 1080))
    meta["fps"] = int(meta.get("fps", 60))
    meta["duration_s"] = float(meta.get("duration_s", 19.1667))
    meta["total_frames"] = int(round(meta["duration_s"] * meta["fps"]))
    meta["exact_duration_s"] = meta["total_frames"] / float(meta["fps"])
    if meta.get("audio_path"):
        meta["audio_path_resolved"] = str(resolve_asset_path(str(meta["audio_path"]), path))
    else:
        meta["audio_path_resolved"] = ""
    raw["meta"] = meta

    s9 = dict(raw["scene9_lockup"])
    if s9.get("logo_image_path"):
        s9["logo_image_path_resolved"] = str(resolve_asset_path(str(s9["logo_image_path"]), path))
    raw["scene9_lockup"] = s9
    raw["_manifest_path"] = str(path)
    return raw
