# [Modified by Gemini - 2026-12-03] Data-driven song JSON schema loader and per-character timeline compiler for Gainmotion Skill #02
"""
Data-driven song configuration loader, validator, and per-character timeline compiler.
Supports any song, language, theme, line layout, and micro-IDE reactive events.
"""
from __future__ import annotations

import json
import math
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple


@dataclass
class CharEvent:
    char: str
    kind: str
    italic: bool
    col: int              # column index including indentation
    reveal_t: float       # exact timestamp when char appears
    word_end_t: float     # end of parent token
    token_idx: int
    caret_mood: str = ""  # optional override ('error', etc.)


@dataclass
class AutoCloseSpec:
    open_col: int         # absolute col of opening char '(' or '"'
    close_col: int        # absolute col where closing char appears in final line
    close_char: str       # ')' or '"'
    close_kind: str       # e.g. 'bracket_0' or 'string'
    open_t: float         # time opening char is typed
    close_t: float        # time closing char itself is reached/confirmed


@dataclass
class SquiggleSpec:
    start_col: int
    end_col: int
    style: str            # 'error' or 'warn'
    appear_t: float       # time when squiggle starts showing (typically mid/end of span)


@dataclass
class SymbolHighlightSpec:
    start_col: int
    end_col: int
    active_from: float
    active_until: float
    symbol: str


@dataclass
class InlayHintSpec:
    col: int
    text: str
    show_at: float


@dataclass
class CompiledLine:
    line_no: int
    indent: int
    preset: bool
    git_added: bool
    start_t: float
    end_t: float
    full_text: str
    chars: List[CharEvent]
    auto_closes: List[AutoCloseSpec] = field(default_factory=list)
    squiggles: List[SquiggleSpec] = field(default_factory=list)
    symbol_highlights: List[SymbolHighlightSpec] = field(default_factory=list)
    inlay_hint: Optional[InlayHintSpec] = None


@dataclass
class IntelliSenseItem:
    icon: str             # 'box', 'err', 'fn', 'prop'
    icon_color: Tuple[int, int, int]
    label: str
    detail: str


@dataclass
class IntelliSenseEvent:
    line_no: int
    anchor_col: int
    start_t: float
    end_t: float
    hover_switch_t: float
    initial_index: int
    final_index: int
    items: List[IntelliSenseItem]


@dataclass
class CameraEvent:
    kind: str             # 'stanza_pullback', 'terminal_outro', 'hero_tilt', 'zoom_pulse'
    start_t: float
    peak_t: float
    end_t: float
    zoom_mult: float = 2.35
    yaw_delta: float = -12.0
    pitch_delta: float = 6.0
    roll_delta: float = -6.0
    target_line_offset: float = -2.2
    target_col_offset: float = 0.0


@dataclass
class TerminalLogLine:
    level: str            # 'cmd', 'error', 'warn', 'info', 'dim'
    prefix: str
    text: str
    at: float


@dataclass
class TerminalConfig:
    active_tab: str
    prompt_user: str
    prompt_path: str
    command: str
    reveal_start: float
    logs: List[TerminalLogLine]


@dataclass
class CompiledProject:
    title: str
    workspace: str
    folder: str
    filename: str
    secondary_tab: str
    breadcrumb_fn: str
    language: str
    theme: str
    duration_sec: float
    audio_path: Optional[str]
    rms_60fps: List[float]
    indent_spaces: int
    lines: List[CompiledLine]
    intellisense: List[IntelliSenseEvent]
    camera_events: List[CameraEvent]
    terminal: Optional[TerminalConfig]
    fade_out_sec: float = 0.55
    font_path: Optional[str] = None
    ui_font_path: Optional[str] = None

    def rms_at(self, t: float) -> float:
        if not self.rms_60fps:
            return 0.45
        idx = int(max(0, min(len(self.rms_60fps) - 1, round(t * 60.0))))
        return float(self.rms_60fps[idx])


def _parse_rgb(val: Any, fallback: Tuple[int, int, int]) -> Tuple[int, int, int]:
    if isinstance(val, (list, tuple)) and len(val) == 3:
        return (int(val[0]), int(val[1]), int(val[2]))
    if isinstance(val, str) and val.startswith("#") and len(val) == 7:
        return (int(val[1:3], 16), int(val[3:5], 16), int(val[5:7], 16))
    return fallback


def compile_project(config: Dict[str, Any], base_dir: Optional[Path] = None) -> CompiledProject:
    meta = config.get("meta", {})
    duration_sec = float(meta.get("duration_sec", 10.0))
    if duration_sec <= 0:
        raise ValueError("meta.duration_sec must be > 0")

    audio_path = meta.get("audio_path")
    if audio_path and base_dir and not Path(audio_path).is_absolute():
        audio_path = str((base_dir / audio_path).resolve())

    font_path = meta.get("font_path")
    if font_path and base_dir and not Path(font_path).is_absolute():
        font_path = str((base_dir / font_path).resolve())
    ui_font_path = meta.get("ui_font_path")
    if ui_font_path and base_dir and not Path(ui_font_path).is_absolute():
        ui_font_path = str((base_dir / ui_font_path).resolve())

    rms_values: List[float] = [float(x) for x in meta.get("rms_60fps", [])]
    rms_path = meta.get("rms_path")
    if not rms_values and rms_path:
        rp = Path(rms_path)
        if base_dir and not rp.is_absolute():
            rp = (base_dir / rp).resolve()
        if rp.is_file():
            raw_rms = json.loads(rp.read_text(encoding="utf-8"))
            if isinstance(raw_rms, list):
                rms_values = [float(x) for x in raw_rms]
            elif isinstance(raw_rms, dict):
                seq = raw_rms.get("rms_60fps") or raw_rms.get("rms") or raw_rms.get("values") or []
                rms_values = [float(x) for x in seq]

    indent_spaces = int(meta.get("indent_spaces", 4))
    raw_lines = config.get("lines", [])
    if not raw_lines:
        raise ValueError("Config must define at least one code line in 'lines'")

    compiled_lines: List[CompiledLine] = []
    symbol_occurrences: Dict[str, List[Tuple[int, int, int, float]]] = {}

    for idx, rl in enumerate(raw_lines):
        line_no = int(rl.get("line_no", idx + 1))
        indent = int(rl.get("indent", 0))
        preset = bool(rl.get("preset", False))
        git_added = bool(rl.get("git_added", True))
        tokens = rl.get("tokens", [])

        cur_col = indent * indent_spaces
        chars: List[CharEvent] = []
        token_spans: List[Tuple[int, int, float, float, str]] = []

        line_start = float(rl.get("start", 0.0))
        line_end = float(rl.get("end", line_start))

        # First pass: compute default token times if any token omits s/e
        total_non_preset_chars = sum(len(t.get("text", "")) for t in tokens)
        accum_chars = 0

        for t_idx, tok in enumerate(tokens):
            text = str(tok.get("text", ""))
            kind = str(tok.get("kind", "plain"))
            italic = bool(tok.get("italic", False))
            mood = str(tok.get("caret_mood", ""))
            n = len(text)
            if n == 0:
                token_spans.append((cur_col, cur_col, line_start, line_start, text))
                continue

            if preset:
                ts, te = 0.0, 0.0
            else:
                if "s" in tok and "e" in tok:
                    ts = float(tok["s"])
                    te = max(ts + 0.015, float(tok["e"]))
                else:
                    span = max(0.05, line_end - line_start)
                    ts = line_start + span * (accum_chars / max(1, total_non_preset_chars))
                    te = line_start + span * ((accum_chars + n) / max(1, total_non_preset_chars))

            span_start_col = cur_col
            # Distribute character reveal timestamps across [ts, te] with natural human typing cadence
            # Typing finishes at ~86% of spoken word window so viewer reads full word while vocal sustains
            type_dur = max(0.02, (te - ts) * (0.84 if n > 2 else 0.72))
            for ci, ch in enumerate(text):
                if preset:
                    rt = -1.0
                elif n == 1:
                    rt = ts
                else:
                    u = ci / max(1, n - 1)
                    # Mild front-loaded curve (slight organic deceleration at end of word)
                    u_curved = 0.85 * u + 0.15 * (1.0 - (1.0 - u) ** 2)
                    rt = ts + type_dur * u_curved
                chars.append(
                    CharEvent(
                        char=ch,
                        kind=kind,
                        italic=italic,
                        col=cur_col,
                        reveal_t=rt,
                        word_end_t=te,
                        token_idx=t_idx,
                        caret_mood=mood,
                    )
                )
                cur_col += 1
            accum_chars += n
            token_spans.append((span_start_col, cur_col, ts, te, text))

            # Record clean identifier words for symbol-occurrence lookup
            stripped = text.strip(" ()[]{};.,:\"'")
            if len(stripped) >= 3:
                symbol_occurrences.setdefault(stripped.lower(), []).append(
                    (line_no, span_start_col, cur_col, ts)
                )

        if not preset and chars:
            line_start = min(c.reveal_t for c in chars)
            line_end = max(c.word_end_t for c in chars)

        # Build auto-close specs (either explicit or automatic on matching () / "" inside active lines)
        auto_closes: List[AutoCloseSpec] = []
        if not preset:
            explicit_ac = rl.get("auto_close")
            if explicit_ac is not None:
                for ac in explicit_ac:
                    oc = int(ac["open_col"])
                    cc = int(ac["close_col"])
                    ot = next((c.reveal_t for c in chars if c.col == oc), line_start)
                    ct = next((c.reveal_t for c in chars if c.col == cc), line_end)
                    auto_closes.append(
                        AutoCloseSpec(
                            open_col=oc,
                            close_col=cc,
                            close_char=str(ac["close_char"]),
                            close_kind=str(ac.get("close_kind", "bracket_0")),
                            open_t=ot,
                            close_t=ct,
                        )
                    )
            else:
                # Auto-detect matching (...) and "..." pairs on the same line
                paren_stack: List[CharEvent] = []
                quote_open: Optional[CharEvent] = None
                for c in chars:
                    if c.char == "(":
                        paren_stack.append(c)
                    elif c.char == ")" and paren_stack:
                        op = paren_stack.pop()
                        if c.col > op.col + 1:
                            auto_closes.append(
                                AutoCloseSpec(
                                    open_col=op.col,
                                    close_col=c.col,
                                    close_char=")",
                                    close_kind=c.kind,
                                    open_t=op.reveal_t,
                                    close_t=c.reveal_t,
                                )
                            )
                    elif c.char == '"':
                        if quote_open is None:
                            quote_open = c
                        else:
                            if c.col > quote_open.col + 1:
                                auto_closes.append(
                                    AutoCloseSpec(
                                        open_col=quote_open.col,
                                        close_col=c.col,
                                        close_char='"',
                                        close_kind=c.kind,
                                        open_t=quote_open.reveal_t,
                                        close_t=c.reveal_t,
                                    )
                                )
                            quote_open = None

        # Squiggles
        squiggles: List[SquiggleSpec] = []
        for sq in rl.get("squiggles", []):
            if "token_range" in sq:
                t0, t1 = int(sq["token_range"][0]), int(sq["token_range"][1])
                t0 = max(0, min(len(token_spans) - 1, t0))
                t1 = max(t0, min(len(token_spans) - 1, t1))
                sc = token_spans[t0][0]
                ec = token_spans[t1][1]
                at = float(sq.get("appear_t", token_spans[t0][2] + 0.12))
            else:
                sc = int(sq["start_col"])
                ec = int(sq["end_col"])
                at = float(sq.get("appear_t", line_start + 0.15))
            squiggles.append(SquiggleSpec(start_col=sc, end_col=ec, style=str(sq.get("style", "error")), appear_t=at))

        # Inlay hint
        inlay_hint = None
        ih = rl.get("inlay_hint")
        if ih:
            inlay_hint = InlayHintSpec(
                col=cur_col + 2,
                text=str(ih["text"]),
                show_at=float(ih.get("show_at", line_end + 0.12)),
            )

        full_text = (" " * (indent * indent_spaces)) + "".join(c.char for c in chars)
        compiled_lines.append(
            CompiledLine(
                line_no=line_no,
                indent=indent,
                preset=preset,
                git_added=git_added,
                start_t=line_start,
                end_t=line_end,
                full_text=full_text,
                chars=chars,
                auto_closes=auto_closes,
                squiggles=squiggles,
                symbol_highlights=[],
                inlay_hint=inlay_hint,
            )
        )

    # Resolve symbol highlights across lines (both per-line and global symbol_highlights)
    line_map = {cl.line_no: cl for cl in compiled_lines}
    for sh in config.get("symbol_highlights", []):
        sym = str(sh["symbol"]).lower()
        af = float(sh["active_from"])
        au = float(sh.get("active_until", duration_sec + 1.0))
        for ln, sc, ec, _ in symbol_occurrences.get(sym, []):
            if ln in line_map:
                line_map[ln].symbol_highlights.append(
                    SymbolHighlightSpec(
                        start_col=sc,
                        end_col=ec,
                        active_from=af,
                        active_until=au,
                        symbol=sym,
                    )
                )

    # IntelliSense dropdown events
    intellisense: List[IntelliSenseEvent] = []
    for ev in config.get("intellisense", []):
        items = []
        for it in ev.get("items", []):
            items.append(
                IntelliSenseItem(
                    icon=str(it.get("icon", "box")),
                    icon_color=_parse_rgb(it.get("icon_color"), (110, 184, 255)),
                    label=str(it.get("label", "")),
                    detail=str(it.get("detail", "")),
                )
            )
        intellisense.append(
            IntelliSenseEvent(
                line_no=int(ev["line_no"]),
                anchor_col=int(ev["anchor_col"]),
                start_t=float(ev["start"]),
                end_t=float(ev["end"]),
                hover_switch_t=float(ev.get("hover_switch_at", (float(ev["start"]) + float(ev["end"])) * 0.42)),
                initial_index=int(ev.get("initial_index", 1 if len(items) > 1 else 0)),
                final_index=int(ev.get("final_index", 0)),
                items=items,
            )
        )

    # Camera events
    cam_events: List[CameraEvent] = []
    for ce in config.get("camera_events", []):
        s = float(ce["start"])
        e = float(ce["end"])
        p = float(ce.get("peak", (s + e) * 0.5))
        cam_events.append(
            CameraEvent(
                kind=str(ce["type"]),
                start_t=s,
                peak_t=p,
                end_t=e,
                zoom_mult=float(ce.get("zoom_mult", 2.35)),
                yaw_delta=float(ce.get("yaw", -12.0)),
                pitch_delta=float(ce.get("pitch", 6.0)),
                roll_delta=float(ce.get("roll", -6.0)),
                target_line_offset=float(ce.get("target_line_offset", -2.2)),
                target_col_offset=float(ce.get("target_col_offset", 0.0)),
            )
        )

    # Terminal config
    term_cfg = None
    rt = config.get("terminal")
    if rt:
        logs = [
            TerminalLogLine(
                level=str(lg.get("level", "info")),
                prefix=str(lg.get("prefix", "")),
                text=str(lg.get("text", "")),
                at=float(lg.get("at", 0.0)),
            )
            for lg in rt.get("logs", [])
        ]
        term_cfg = TerminalConfig(
            active_tab=str(rt.get("active_tab", "TERMINAL")),
            prompt_user=str(rt.get("prompt_user", "dev@vscode")),
            prompt_path=str(rt.get("prompt_path", "~/project (main*)")),
            command=str(rt.get("command", "cargo run --release")),
            reveal_start=float(rt.get("reveal_start", max(0.0, duration_sec - 3.5))),
            logs=logs,
        )

    return CompiledProject(
        title=str(meta.get("title", "Untitled")),
        workspace=str(meta.get("workspace", "WORKSPACE")),
        folder=str(meta.get("folder", "src")),
        filename=str(meta.get("filename", "main.rs")),
        secondary_tab=str(meta.get("secondary_tab", "lib.rs")),
        breadcrumb_fn=str(meta.get("breadcrumb_fn", "fn main")),
        language=str(meta.get("language", "rust")),
        theme=str(meta.get("theme", "vscode_neon_dark")),
        duration_sec=duration_sec,
        audio_path=audio_path,
        rms_60fps=rms_values,
        indent_spaces=indent_spaces,
        lines=compiled_lines,
        intellisense=intellisense,
        camera_events=cam_events,
        terminal=term_cfg,
        fade_out_sec=float(meta.get("fade_out_sec", 0.55)),
        font_path=font_path,
        ui_font_path=ui_font_path,
    )


def load_project(json_path: str | Path) -> CompiledProject:
    p = Path(json_path).resolve()
    with p.open("r", encoding="utf-8") as f:
        data = json.load(f)
    return compile_project(data, base_dir=p.parent)


@dataclass
class CaretSnapshot:
    active_line_idx: int      # index in project.lines
    active_line_no: int
    col_float: float          # smooth fractional column for silky caret gliding
    char_count: int           # revealed chars on active line
    active_kind: str          # semantic token kind for color-reactive caret
    caret_mood: str
    last_char_age: float      # seconds since newest char appeared (for white-hot flash)
    last_char_col: int        # col of newest revealed char
    is_line_switching: bool   # True during brief jump between lines


def evaluate_typing_state(project: CompiledProject, t: float) -> CaretSnapshot:
    """
    Determine exact active line, smooth caret column, active semantic token kind,
    and white-hot flash age at timestamp t.
    """
    typed_lines = [(i, ln) for i, ln in enumerate(project.lines) if not ln.preset]
    if not typed_lines:
        ln0 = project.lines[0]
        return CaretSnapshot(0, ln0.line_no, float(len(ln0.full_text)), len(ln0.chars), "plain", "", 9.9, -1, False)

    # Before first typed line starts: rest caret smoothly at start of first typed line
    first_i, first_ln = typed_lines[0]
    if t < first_ln.start_t:
        start_col = first_ln.indent * project.indent_spaces
        first_kind = first_ln.chars[0].kind if first_ln.chars else "plain"
        return CaretSnapshot(first_i, first_ln.line_no, float(start_col), 0, first_kind, "", 9.9, -1, False)

    # Pick active typed line: switches to next line ~0.10s before next line's first char (realistic Enter jump!)
    active_idx = first_i
    active_ln = first_ln
    is_switching = False
    for k, (i, ln) in enumerate(typed_lines):
        switch_t = ln.start_t - 0.11 if k > 0 else ln.start_t
        if t >= switch_t:
            active_idx = i
            active_ln = ln
            if k > 0 and t < ln.start_t:
                is_switching = True
        else:
            break

    # Count revealed chars on active line
    revealed = 0
    last_age = 9.9
    last_col = -1
    active_kind = active_ln.chars[0].kind if active_ln.chars else "plain"
    caret_mood = ""

    base_col = float(active_ln.indent * project.indent_spaces)
    col_float = base_col

    for c in active_ln.chars:
        if t >= c.reveal_t:
            revealed += 1
            last_age = t - c.reveal_t
            last_col = c.col
            active_kind = c.kind
            caret_mood = c.caret_mood
        else:
            break

    if revealed == 0:
        col_float = base_col
    else:
        prev_c = active_ln.chars[revealed - 1]
        # Smooth glide across character width over ~65ms after each keystroke
        glide = min(1.0, max(0.0, (t - prev_c.reveal_t) / 0.065))
        glide_ease = 1.0 - (1.0 - glide) ** 3
        col_float = float(prev_c.col) + glide_ease

    return CaretSnapshot(
        active_line_idx=active_idx,
        active_line_no=active_ln.line_no,
        col_float=col_float,
        char_count=revealed,
        active_kind=active_kind,
        caret_mood=caret_mood,
        last_char_age=last_age,
        last_char_col=last_col,
        is_line_switching=is_switching,
    )
