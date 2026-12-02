# [Modified by Gemini - 2026-12-03] VS Code OLED syntax themes and language chrome profiles for Gainmotion Skill #02
"""
VS Code authentic dark-OLED syntax themes and language chrome profiles.
All colors are calibrated against direct pixel measurements of the reference.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, Tuple

RGB = Tuple[int, int, int]


def hex_to_rgb(h: str) -> RGB:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


@dataclass(frozen=True)
class LanguageProfile:
    name: str
    ext: str
    badge: str
    badge_color: RGB
    tab_accent: RGB
    fn_badge: str
    fn_badge_color: RGB
    default_cmd: str
    comment_prefix: str


LANGUAGES: Dict[str, LanguageProfile] = {
    "rust": LanguageProfile(
        name="rust",
        ext=".rs",
        badge="RS",
        badge_color=(222, 118, 72),
        tab_accent=(178, 34, 58),
        fn_badge="fn",
        fn_badge_color=(214, 72, 92),
        default_cmd="cargo run --release",
        comment_prefix="//",
    ),
    "typescript": LanguageProfile(
        name="typescript",
        ext=".ts",
        badge="TS",
        badge_color=(56, 152, 236),
        tab_accent=(46, 134, 224),
        fn_badge="fx",
        fn_badge_color=(82, 174, 248),
        default_cmd="npx tsx src/main.ts",
        comment_prefix="//",
    ),
    "python": LanguageProfile(
        name="python",
        ext=".py",
        badge="PY",
        badge_color=(236, 194, 56),
        tab_accent=(62, 168, 226),
        fn_badge="def",
        fn_badge_color=(238, 196, 58),
        default_cmd="python main.py",
        comment_prefix="#",
    ),
    "go": LanguageProfile(
        name="go",
        ext=".go",
        badge="GO",
        badge_color=(42, 206, 230),
        tab_accent=(42, 206, 230),
        fn_badge="fn",
        fn_badge_color=(42, 206, 230),
        default_cmd="go run .",
        comment_prefix="//",
    ),
}


@dataclass(frozen=True)
class ThemePalette:
    name: str
    void_bg: RGB
    editor_bg: RGB
    chrome_bg: RGB
    tab_active_bg: RGB
    tab_inactive_bg: RGB
    tab_text_active: RGB
    tab_text_inactive: RGB
    dirty_dot: RGB
    breadcrumb_text: RGB
    breadcrumb_accent: RGB
    gutter_text: RGB
    gutter_active: RGB
    git_added: RGB
    indent_guide: RGB
    active_line_bg: RGB
    active_line_border: RGB
    tokens: Dict[str, RGB]
    caret_default: RGB
    caret_glow_default: RGB
    caret_danger: RGB
    caret_glow_danger: RGB
    squiggle_error: RGB
    squiggle_warn: RGB
    bracket_match_bg: RGB
    bracket_match_border: RGB
    symbol_hl_bg: RGB
    symbol_hl_border: RGB
    inlay_bg: RGB
    inlay_border: RGB
    inlay_text: RGB
    popup_bg: RGB
    popup_border: RGB
    popup_selected_bg: RGB
    popup_selected_border: RGB
    popup_text_active: RGB
    popup_text_dim: RGB
    popup_detail: RGB
    terminal_bg: RGB
    terminal_border: RGB
    terminal_tab_active: RGB
    terminal_tab_dim: RGB
    terminal_accent: RGB


THEMES: Dict[str, ThemePalette] = {
    "vscode_neon_dark": ThemePalette(
        name="vscode_neon_dark",
        void_bg=(0, 0, 0),
        editor_bg=(4, 7, 12),
        chrome_bg=(6, 9, 15),
        tab_active_bg=(9, 13, 21),
        tab_inactive_bg=(5, 8, 13),
        tab_text_active=(228, 236, 248),
        tab_text_inactive=(96, 110, 130),
        dirty_dot=(234, 186, 66),
        breadcrumb_text=(116, 130, 152),
        breadcrumb_accent=(212, 160, 32),
        gutter_text=(58, 72, 92),
        gutter_active=(136, 156, 184),
        git_added=(46, 178, 86),
        indent_guide=(28, 38, 52),
        active_line_bg=(11, 21, 32),
        active_line_border=(36, 56, 78),
        tokens={
            "keyword": (156, 108, 255),      # vivid neon purple (#9C6CFF)
            "type": (32, 222, 188),          # electric mint-teal (#20DEBC)
            "function": (54, 198, 248),      # crisp sky-cyan (#36C6F8)
            "string": (44, 212, 246),        # luminous cyan string (#2CD4F6)
            "property": (232, 146, 30),      # warm tangerine orange (#E8921E)
            "method": (242, 196, 22),        # radiant amber-gold (#F2C416)
            "error": (244, 52, 74),          # emotional crimson red (#F4344A)
            "operator": (122, 132, 232),     # cool periwinkle dots/arrows (#7A84E8)
            "punctuation": (218, 170, 34),   # warm gold semicolon (#DAAA22)
            "number": (246, 154, 78),        # warm peach-amber (#F69A4E)
            "comment": (88, 106, 128),       # slate comment (#586A80)
            "bracket_0": (238, 188, 22),     # bracket pair L1 gold (#EEBC16)
            "bracket_1": (156, 108, 255),    # bracket pair L2 violet (#9C6CFF)
            "bracket_2": (52, 206, 248),     # bracket pair L3 cyan (#34CEF8)
            "plain": (214, 228, 244),        # neutral bright code (#D6E4F4)
            "muted": (118, 134, 156),        # muted hint
        },
        caret_default=(244, 250, 255),
        caret_glow_default=(120, 225, 255),
        caret_danger=(255, 92, 118),
        caret_glow_danger=(255, 42, 74),
        squiggle_error=(236, 40, 62),
        squiggle_warn=(234, 184, 34),
        bracket_match_bg=(232, 184, 22),
        bracket_match_border=(245, 204, 56),
        symbol_hl_bg=(20, 126, 172),
        symbol_hl_border=(48, 152, 198),
        inlay_bg=(16, 23, 35),
        inlay_border=(46, 60, 82),
        inlay_text=(124, 140, 164),
        popup_bg=(8, 14, 22),
        popup_border=(36, 56, 80),
        popup_selected_bg=(14, 76, 142),
        popup_selected_border=(56, 144, 226),
        popup_text_active=(242, 248, 255),
        popup_text_dim=(132, 148, 170),
        popup_detail=(92, 118, 148),
        terminal_bg=(4, 7, 12),
        terminal_border=(26, 38, 54),
        terminal_tab_active=(232, 240, 250),
        terminal_tab_dim=(86, 100, 118),
        terminal_accent=(206, 42, 68),
    ),
    "tokyo_night_oled": ThemePalette(
        name="tokyo_night_oled",
        void_bg=(0, 0, 0),
        editor_bg=(5, 7, 14),
        chrome_bg=(7, 10, 18),
        tab_active_bg=(11, 15, 26),
        tab_inactive_bg=(6, 9, 16),
        tab_text_active=(226, 234, 250),
        tab_text_inactive=(94, 108, 134),
        dirty_dot=(224, 175, 104),
        breadcrumb_text=(112, 126, 154),
        breadcrumb_accent=(122, 162, 247),
        gutter_text=(58, 68, 94),
        gutter_active=(138, 154, 190),
        git_added=(115, 218, 202),
        indent_guide=(28, 36, 56),
        active_line_bg=(13, 20, 36),
        active_line_border=(42, 58, 92),
        tokens={
            "keyword": (187, 154, 247),
            "type": (42, 195, 222),
            "function": (122, 162, 247),
            "string": (158, 206, 106),
            "property": (255, 158, 100),
            "method": (224, 175, 104),
            "error": (247, 118, 142),
            "operator": (137, 221, 255),
            "punctuation": (169, 177, 214),
            "number": (255, 158, 100),
            "comment": (86, 95, 137),
            "bracket_0": (224, 175, 104),
            "bracket_1": (187, 154, 247),
            "bracket_2": (125, 207, 255),
            "plain": (192, 202, 245),
            "muted": (110, 122, 158),
        },
        caret_default=(240, 246, 255),
        caret_glow_default=(125, 180, 255),
        caret_danger=(255, 108, 136),
        caret_glow_danger=(247, 68, 102),
        squiggle_error=(247, 78, 108),
        squiggle_warn=(224, 175, 104),
        bracket_match_bg=(224, 175, 104),
        bracket_match_border=(240, 196, 128),
        symbol_hl_bg=(36, 116, 182),
        symbol_hl_border=(86, 158, 226),
        inlay_bg=(16, 22, 38),
        inlay_border=(48, 62, 92),
        inlay_text=(124, 138, 172),
        popup_bg=(9, 13, 24),
        popup_border=(42, 58, 92),
        popup_selected_bg=(28, 72, 144),
        popup_selected_border=(102, 152, 244),
        popup_text_active=(240, 245, 255),
        popup_text_dim=(126, 138, 170),
        popup_detail=(92, 112, 152),
        terminal_bg=(5, 7, 14),
        terminal_border=(30, 42, 66),
        terminal_tab_active=(230, 238, 252),
        terminal_tab_dim=(86, 98, 126),
        terminal_accent=(187, 154, 247),
    ),
}


def get_language(name: str) -> LanguageProfile:
    key = (name or "rust").strip().lower()
    if key in LANGUAGES:
        return LANGUAGES[key]
    return LANGUAGES["rust"]


def get_theme(name: str) -> ThemePalette:
    key = (name or "vscode_neon_dark").strip().lower()
    if key in THEMES:
        return THEMES[key]
    return THEMES["vscode_neon_dark"]


def caret_tint_for_kind(theme: ThemePalette, kind: str) -> Tuple[RGB, RGB]:
    """Return (caret_core_rgb, caret_glow_rgb) reactive to the active token kind."""
    if kind == "error":
        return theme.caret_danger, theme.caret_glow_danger
    tok = theme.tokens.get(kind, theme.caret_glow_default)
    # Mix 78% bright white + 22% semantic token tint for luminous core, pure token for outer glow
    core = (
        min(255, int(246 * 0.78 + tok[0] * 0.22)),
        min(255, int(248 * 0.78 + tok[1] * 0.22)),
        min(255, int(252 * 0.78 + tok[2] * 0.22)),
    )
    return core, tok
