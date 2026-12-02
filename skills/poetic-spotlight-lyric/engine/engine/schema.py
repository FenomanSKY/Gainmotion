# [Modified by Gemini - 2026-12-03] Data-driven poetic lyric manifest loader & cross-platform literary serif font resolver.
"""Schema loader and validator for Poetic One-Take Cinema Lyric manifests."""
import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple


DEFAULT_POETIC_THEME: Dict[str, str] = {
    "bg": "#030306",
    "ambient_glow": "#2B1713",
    "ambient_glow_climax": "#5E2A16",
    "bokeh_core": "#FFCA68",
    "bokeh_mid": "#C45B2A",
    "bokeh_outer": "#5A2114",
    # Literary poetic ink roles
    "base": "#F4EFE6",         # Warm luminous ivory parchment
    "emphasis": "#F6CF82",     # Champagne gold (italic)
    "heartache": "#FF6A74",    # Velvet rose-crimson (italic)
    "whisper": "#B9D0E8",      # Moonlight silver-blue (italic)
    "spotlight": "#FFE0A3",    # Moving golden spotlight glow
    "filigree": "#E8BD70",     # Delicate hairline underline
}


def resolve_poetic_fonts(regular_pref: Optional[str] = None, italic_pref: Optional[str] = None) -> Tuple[str, str]:
    """Resolve literary serif regular + italic fonts across Windows, macOS, and Linux."""
    reg_candidates = [
        regular_pref,
        # Windows
        r"C:\Windows\Fonts\GARA.TTF",
        r"C:\Windows\Fonts\pala.ttf",
        r"C:\Windows\Fonts\georgia.ttf",
        r"C:\Windows\Fonts\BASKVILL.TTF",
        r"C:\Windows\Fonts\constan.ttf",
        r"C:\Windows\Fonts\times.ttf",
        # macOS
        "/System/Library/Fonts/Supplemental/Garamond.ttf",
        "/System/Library/Fonts/Supplemental/Georgia.ttf",
        "/System/Library/Fonts/Supplemental/Baskerville.ttc",
        "/System/Library/Fonts/Supplemental/Times New Roman.ttf",
        "/Library/Fonts/Georgia.ttf",
        # Linux
        "/usr/share/fonts/truetype/ebgaramond/EBGaramond12-Regular.ttf",
        "/usr/share/fonts/opentype/ebgaramond/EBGaramond12-Regular.otf",
        "/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf",
        "/usr/share/fonts/truetype/liberation2/LiberationSerif-Regular.ttf",
        "/usr/share/fonts/truetype/noto/NotoSerif-Regular.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf",
    ]
    ita_candidates = [
        italic_pref,
        # Windows
        r"C:\Windows\Fonts\GARAIT.TTF",
        r"C:\Windows\Fonts\palai.ttf",
        r"C:\Windows\Fonts\georgiai.ttf",
        r"C:\Windows\Fonts\constani.ttf",
        r"C:\Windows\Fonts\timesi.ttf",
        # macOS
        "/System/Library/Fonts/Supplemental/Garamond Italic.ttf",
        "/System/Library/Fonts/Supplemental/Georgia Italic.ttf",
        "/System/Library/Fonts/Supplemental/Times New Roman Italic.ttf",
        "/Library/Fonts/Georgia Italic.ttf",
        # Linux
        "/usr/share/fonts/truetype/ebgaramond/EBGaramond12-Italic.ttf",
        "/usr/share/fonts/opentype/ebgaramond/EBGaramond12-Italic.otf",
        "/usr/share/fonts/truetype/liberation/LiberationSerif-Italic.ttf",
        "/usr/share/fonts/truetype/liberation2/LiberationSerif-Italic.ttf",
        "/usr/share/fonts/truetype/noto/NotoSerif-Italic.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Italic.ttf",
    ]
    reg = next((p for p in reg_candidates if p and Path(p).is_file()), None)
    ita = next((p for p in ita_candidates if p and Path(p).is_file()), reg)
    if not reg:
        raise FileNotFoundError(
            "No literary serif TTF/OTF font found on this system. "
            "Pass 'font_regular' and 'font_italic' in the song manifest JSON."
        )
    return reg, ita or reg


@dataclass
class PoeticWord:
    text: str
    start: float
    end: float
    role: str = "base"        # base | emphasis | heartache | whisper
    italic: bool = False


@dataclass
class PoeticLine:
    index: int
    words: List[PoeticWord]
    start: float
    end: float
    hold_until: float
    reflection: bool = False
    echo_text: Optional[str] = None
    echo_start: Optional[float] = None
    echo_end: Optional[float] = None
    tilt_polarity: float = 1.0
    y_offset: float = 0.0
    is_finale: bool = False

    @property
    def full_text(self) -> str:
        return " ".join(w.text for w in self.words)


@dataclass
class BgSceneSpec:
    type: str
    start: float
    end: float
    intensity: float = 1.0
    fade_in: float = 0.9
    fade_out: float = 1.0
    params: Dict[str, Any] = field(default_factory=dict)


@dataclass
class PoeticManifest:
    title: str
    artist: str
    duration: float
    fps: int
    width: int
    height: int
    audio_path: str
    rms_path: str
    font_regular: str
    font_italic: str
    theme: Dict[str, str]
    layout: Dict[str, Any]
    lines: List[PoeticLine]
    bg_scenes: List[BgSceneSpec]
    rms: List[float]
    audio_gain_db: float = -0.3
    fade_out_start: float = 32.7
    fade_out_end: float = 33.48
    epigraph: str = ""
    epigraph_end: float = 4.6


def _resolve_rel(base_dir: Path, raw_path: Optional[str]) -> str:
    if not raw_path:
        return ""
    p = Path(raw_path)
    if p.is_absolute():
        return str(p)
    return str((base_dir / p).resolve())


def load_poetic_manifest(path: str) -> PoeticManifest:
    manifest_path = Path(path).resolve()
    base_dir = manifest_path.parent
    data = json.loads(manifest_path.read_text(encoding="utf-8"))

    theme = dict(DEFAULT_POETIC_THEME)
    theme.update(data.get("theme", {}))

    font_reg, font_ita = resolve_poetic_fonts(
        data.get("font_regular"), data.get("font_italic")
    )

    audio_path = _resolve_rel(base_dir, data.get("audio_path", ""))
    rms_path = _resolve_rel(base_dir, data.get("rms_path", ""))
    rms: List[float] = []
    if rms_path and Path(rms_path).is_file():
        rms_raw = json.loads(Path(rms_path).read_text(encoding="utf-8"))
        if isinstance(rms_raw, list):
            rms = [float(x) for x in rms_raw]
        elif isinstance(rms_raw, dict):
            seq = rms_raw.get("rms_norm") or rms_raw.get("rms") or rms_raw.get("rms_60fps") or rms_raw.get("values") or []
            rms = [float(x) for x in seq]

    lines: List[PoeticLine] = []
    for idx, ld in enumerate(data.get("lines", [])):
        words = [
            PoeticWord(
                text=str(w["text"]),
                start=float(w["start"]),
                end=float(w["end"]),
                role=str(w.get("role", "base")),
                italic=bool(w.get("italic", w.get("role", "base") in ("emphasis", "heartache", "whisper"))),
            )
            for w in ld["words"]
        ]
        l_start = float(ld.get("start", words[0].start))
        l_end = float(ld.get("end", words[-1].end))
        hold_until = float(ld.get("hold_until", l_end + 0.55))
        lines.append(
            PoeticLine(
                index=idx,
                words=words,
                start=l_start,
                end=l_end,
                hold_until=hold_until,
                reflection=bool(ld.get("reflection", False)),
                echo_text=ld.get("echo_text"),
                echo_start=float(ld["echo_start"]) if ld.get("echo_start") is not None else None,
                echo_end=float(ld["echo_end"]) if ld.get("echo_end") is not None else None,
                tilt_polarity=float(ld.get("tilt_polarity", 1.0 if idx % 2 == 0 else -1.0)),
                y_offset=float(ld.get("y_offset", 0.0)),
                is_finale=bool(ld.get("is_finale", False)),
            )
        )

    bg_scenes: List[BgSceneSpec] = []
    for bs in data.get("bg_scenes", []):
        bg_scenes.append(
            BgSceneSpec(
                type=str(bs["type"]),
                start=float(bs["start"]),
                end=float(bs["end"]),
                intensity=float(bs.get("intensity", 1.0)),
                fade_in=float(bs.get("fade_in", 0.9)),
                fade_out=float(bs.get("fade_out", 1.0)),
                params=dict(bs.get("params", {})),
            )
        )

    layout = {
        "font_size": 92,
        "supersample": 2.8,
        "bloom_intensity": 1.08,
        "grain_amount": 1.65,
        "perspective_focal": 1220.0,
    }
    layout.update(data.get("layout", {}))

    return PoeticManifest(
        title=str(data.get("title", "Poetic Lyric")),
        artist=str(data.get("artist", "")),
        duration=float(data.get("duration", 33.5)),
        fps=int(data.get("fps", 60)),
        width=int(data.get("width", 1080)),
        height=int(data.get("height", 1920)),
        audio_path=audio_path,
        rms_path=rms_path,
        font_regular=font_reg,
        font_italic=font_ita,
        theme=theme,
        layout=layout,
        lines=lines,
        bg_scenes=bg_scenes,
        rms=rms,
        audio_gain_db=float(data.get("audio_gain_db", -0.3)),
        fade_out_start=float(data.get("fade_out_start", 32.65)),
        fade_out_end=float(data.get("fade_out_end", 33.48)),
        epigraph=str(data.get("epigraph", "")),
        epigraph_end=float(data.get("epigraph_end", 4.6)),
    )
