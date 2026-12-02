# [Diubah oleh Gemini - 2026-12-02] Tema warna syntax VSCode gelap sinematik (berdasarkan kalibrasi HEX piksel referensi) + auto-tokenizer JS/TS.
"""VSCode dark cinematic syntax themes & automatic JS/TS code tokenizer."""
import re
from typing import Dict, List, Tuple

# Built-in calibrated themes
THEMES: Dict[str, Dict[str, str]] = {
    # Calibrated directly from reference 1080x1920 pixel measurements
    "obsidian_crimson": {
        "bg": "#010101",
        "ambient_glow": "#2D130D",
        "ambient_glow_climax": "#7A2810",
        "cursor": "#FF2420",
        "cursor_glow": "#FF3B1F",
        "gutter": "#525560",
        "keyword": "#FF2420",       # if, return, const, while, for, ===, break, surrender
        "operator": "#FF2420",      # ===, !==, =>, &&, ||
        "danger": "#FF2420",        # poetic critical verb/action (break, surrender, cantRemember)
        "string": "#EEBA6B",        # "about you", "on a train"
        "function": "#EEBA6B",      # tell, miss, think, about
        "warm": "#EEBA6B",          # highlighted warm noun/call
        "property": "#8BB2D7",      # areHonest, mirror, something, heart
        "comment": "#7A9EC4",       # // I never know what to think about
        "identifier": "#CED1D7",    # I, you, my, now, it
        "punctuation": "#A8ADB8",   # ( ) { } . , ;
        "number": "#F0A868",
        "popup_bg": "#090B12",
        "popup_border": "#22293B",
        "popup_selected_bg": "#192030",
        "popup_selected_fg": "#98BBE0",
        "popup_item_fg": "#5B6273",
        "reflection_tint": "#84A9CF",
        "reflection_line": "#7EA3C9",
        "bokeh_core": "#FFCA65",
        "bokeh_mid": "#FF6A20",
        "bokeh_outer": "#7E240E",
    },
    # Alternate reusable themes for future songs
    "tokyo_midnight": {
        "bg": "#020308",
        "ambient_glow": "#141B36",
        "ambient_glow_climax": "#3C2066",
        "cursor": "#F7466E",
        "cursor_glow": "#FF4D80",
        "gutter": "#464F6B",
        "keyword": "#F7466E",
        "operator": "#89DDFF",
        "danger": "#FF5572",
        "string": "#E0AF68",
        "function": "#7AA2F7",
        "warm": "#FF9E64",
        "property": "#7DCFFF",
        "comment": "#6678A8",
        "identifier": "#C0CAF5",
        "punctuation": "#8E9BC7",
        "number": "#FF9E64",
        "popup_bg": "#0A0E1A",
        "popup_border": "#242D4A",
        "popup_selected_bg": "#1B2440",
        "popup_selected_fg": "#7DCFFF",
        "popup_item_fg": "#5A6587",
        "reflection_tint": "#7AA2F7",
        "reflection_line": "#7AA2F7",
        "bokeh_core": "#FFD37A",
        "bokeh_mid": "#E06C75",
        "bokeh_outer": "#4B1C54",
    },
    "monokai_ember": {
        "bg": "#020102",
        "ambient_glow": "#2A1216",
        "ambient_glow_climax": "#6E1D28",
        "cursor": "#FF2E54",
        "cursor_glow": "#FF4530",
        "gutter": "#57525E",
        "keyword": "#F92672",
        "operator": "#F92672",
        "danger": "#FF3B30",
        "string": "#E6DB74",
        "function": "#A6E22E",
        "warm": "#FD971F",
        "property": "#66D9EF",
        "comment": "#7E8394",
        "identifier": "#F8F8F2",
        "punctuation": "#B0AEB8",
        "number": "#AE81FF",
        "popup_bg": "#0D0B10",
        "popup_border": "#2A2433",
        "popup_selected_bg": "#211C2B",
        "popup_selected_fg": "#66D9EF",
        "popup_item_fg": "#666070",
        "reflection_tint": "#66D9EF",
        "reflection_line": "#66D9EF",
        "bokeh_core": "#FFE074",
        "bokeh_mid": "#FF5B36",
        "bokeh_outer": "#6E1624",
    },
}

JS_KEYWORDS = {
    "if", "else", "for", "while", "do", "return", "const", "let", "var",
    "function", "async", "await", "try", "catch", "throw", "new", "class",
    "switch", "case", "break", "continue", "import", "export", "from",
    "true", "false", "null", "undefined", "void", "typeof", "in", "of",
}

TOKEN_REGEX = re.compile(
    r"(?P<comment>//.*$)"
    r"|(?P<string>\"(?:\\.|[^\"\\])*\"|'(?:\\.|[^'\\])*'|`(?:\\.|[^`\\])*`)"
    r"|(?P<operator>===|!==|==|!=|<=|>=|=>|&&|\|\||\+\+|--|[=+\-*/%<>!?&|^~])"
    r"|(?P<number>\b\d+(?:\.\d+)?\b)"
    r"|(?P<ident>\b[A-Za-z_$][A-Za-z0-9_$]*\b)"
    r"|(?P<punct>[()\[\]{}.,;:])"
    r"|(?P<space>\s+)"
)


def hex_to_rgb(hex_str: str) -> Tuple[int, int, int]:
    h = hex_str.strip().lstrip("#")
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


def resolve_theme(theme_spec) -> Dict[str, str]:
    """Accept either a theme name string or a dict with optional base theme + color overrides."""
    if isinstance(theme_spec, str):
        return dict(THEMES.get(theme_spec, THEMES["obsidian_crimson"]))
    if isinstance(theme_spec, dict):
        base_name = theme_spec.get("base", "obsidian_crimson")
        merged = dict(THEMES.get(base_name, THEMES["obsidian_crimson"]))
        for k, v in theme_spec.items():
            if k != "base" and isinstance(v, str):
                merged[k] = v
        return merged
    return dict(THEMES["obsidian_crimson"])


def tokenize_js_line(
    text: str,
    role_overrides: Dict[str, str] = None,
) -> List[Tuple[str, str]]:
    """
    Auto-tokenize a JS/TS line into [(substring, semantic_role), ...].
    Supports semantic hints (function calls followed by '(', properties after '.', comments, strings, keywords)
    plus explicit token->role overrides (e.g. marking poetic verbs like 'surrender' as 'danger').
    """
    overrides = role_overrides or {}
    raw_tokens: List[Tuple[str, str]] = []
    pos = 0
    for m in TOKEN_REGEX.finditer(text):
        if m.start() > pos:
            raw_tokens.append((text[pos:m.start()], "identifier"))
        kind = m.lastgroup or "identifier"
        val = m.group(0)
        raw_tokens.append((val, kind))
        pos = m.end()
    if pos < len(text):
        raw_tokens.append((text[pos:], "identifier"))

    result: List[Tuple[str, str]] = []
    n = len(raw_tokens)
    for i, (val, kind) in enumerate(raw_tokens):
        if kind == "space":
            result.append((val, "space"))
            continue
        if val in overrides:
            result.append((val, overrides[val]))
            continue
        if kind == "comment":
            result.append((val, "comment"))
        elif kind == "string":
            result.append((val, "string"))
        elif kind == "operator":
            result.append((val, "operator"))
        elif kind == "number":
            result.append((val, "number"))
        elif kind == "punct":
            result.append((val, "punctuation"))
        elif kind == "ident":
            if val in JS_KEYWORDS:
                result.append((val, "keyword"))
            else:
                # Look ahead for '(' (function/method call) and look behind for '.' (property)
                next_non_space = None
                for j in range(i + 1, n):
                    if raw_tokens[j][1] != "space":
                        next_non_space = raw_tokens[j][0]
                        break
                prev_non_space = None
                for j in range(i - 1, -1, -1):
                    if raw_tokens[j][1] != "space":
                        prev_non_space = raw_tokens[j][0]
                        break
                if next_non_space == "(":
                    result.append((val, "function"))
                elif prev_non_space == ".":
                    result.append((val, "property"))
                else:
                    result.append((val, "identifier"))
        else:
            result.append((val, "identifier"))
    return result
