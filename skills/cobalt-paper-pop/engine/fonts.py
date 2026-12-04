# [Modified by Gemini - 2026-12-04] Cross-OS font auto-discovery (Windows/macOS/Linux) for Cobalt Paper-Pop Preset Engine
"""Cross-OS font discovery for the three typography roles:
1. sans_bold / sans_regular (Spotify UI card)
2. display (Ultra-Condensed Heavy ALL CAPS, e.g. Impact)
3. script (Calligraphy / Brush Script lowercase overlay)
"""

from __future__ import annotations

import os
from pathlib import Path
from typing import Dict, List, Optional

from PIL import ImageFont

FONT_SEARCH_DIRS: List[Path] = [
    Path(r"C:\Windows\Fonts"),
    Path("/System/Library/Fonts"),
    Path("/System/Library/Fonts/Supplemental"),
    Path("/Library/Fonts"),
    Path.home() / "Library" / "Fonts",
    Path("/usr/share/fonts"),
    Path("/usr/local/share/fonts"),
    Path.home() / ".local" / "share" / "fonts",
]

ROLE_CANDIDATES: Dict[str, List[str]] = {
    "sans_bold": [
        "segoeuib.ttf",
        "arialbd.ttf",
        "SFNSDisplay-Bold.otf",
        "HelveticaNeue.ttc",
        "DejaVuSans-Bold.ttf",
        "LiberationSans-Bold.ttf",
        "NotoSans-Bold.ttf",
    ],
    "sans_regular": [
        "segoeui.ttf",
        "arial.ttf",
        "SFNSDisplay-Regular.otf",
        "HelveticaNeue.ttc",
        "DejaVuSans.ttf",
        "LiberationSans-Regular.ttf",
        "NotoSans-Regular.ttf",
    ],
    "display": [
        "impact.ttf",
        "Impact.ttf",
        "ARIALNB.TTF",
        "Anton-Regular.ttf",
        "Oswald-Bold.ttf",
        "BebasNeue-Regular.ttf",
        "DejaVuSansCondensed-Bold.ttf",
        "LiberationSansNarrow-Bold.ttf",
        "segoeuib.ttf",
        "arialbd.ttf",
    ],
    "script": [
        "BRUSHSCI.TTF",
        "segoescb.ttf",
        "segoesc.ttf",
        "RAGE.TTF",
        "FRSCRIPT.TTF",
        "MISTRAL.TTF",
        "SnellRoundhand.ttc",
        "Brush Script.ttf",
        "Zapfino.ttf",
        "URWChanceryL-MediItal.ttf",
        "segoeuii.ttf",
        "ariali.ttf",
    ],
    "script_thin": [
        "segoesc.ttf",
        "FRSCRIPT.TTF",
        "BRUSHSCI.TTF",
        "RAGE.TTF",
        "SnellRoundhand.ttc",
        "URWChanceryL-MediItal.ttf",
        "segoeuii.ttf",
    ],
}

_FONT_INDEX_CACHE: Optional[Dict[str, str]] = None


def _build_font_index() -> Dict[str, str]:
    global _FONT_INDEX_CACHE
    if _FONT_INDEX_CACHE is not None:
        return _FONT_INDEX_CACHE
    idx: Dict[str, str] = {}
    for root in FONT_SEARCH_DIRS:
        if not root.exists():
            continue
        try:
            for dirpath, _dirnames, filenames in os.walk(root):
                for fn in filenames:
                    low = fn.lower()
                    if low.endswith((".ttf", ".otf", ".ttc")) and low not in idx:
                        idx[low] = os.path.join(dirpath, fn)
        except OSError:
            continue
    _FONT_INDEX_CACHE = idx
    return idx


def resolve_font_path(role: str, override: Optional[str] = None) -> Optional[str]:
    if override and os.path.isfile(override):
        return override
    idx = _build_font_index()
    for name in ROLE_CANDIDATES.get(role, ROLE_CANDIDATES["sans_bold"]):
        hit = idx.get(name.lower())
        if hit and os.path.isfile(hit):
            return hit
    # Fallback to any available font in index
    for fallback in ("arialbd.ttf", "arial.ttf", "dejavusans-bold.ttf", "dejavusans.ttf"):
        hit = idx.get(fallback)
        if hit and os.path.isfile(hit):
            return hit
    return None


def load_truetype(role: str, size_px: int, override: Optional[str] = None) -> ImageFont.FreeTypeFont:
    path = resolve_font_path(role, override=override)
    size_px = max(8, int(round(size_px)))
    if path:
        try:
            return ImageFont.truetype(path, size_px)
        except OSError:
            pass
    return ImageFont.load_default()


def discover_all_roles() -> Dict[str, Optional[str]]:
    return {role: resolve_font_path(role) for role in ROLE_CANDIDATES}
