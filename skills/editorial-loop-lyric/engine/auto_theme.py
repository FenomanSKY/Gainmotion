# [Modified by Gemini - 2026-12-05] Lyric-Driven Automatic Concept, Palette & Procedural Asset Resolver (6 Code-Only Worlds)
from __future__ import annotations

import copy
import re
from typing import Any, Dict, List, Tuple


CONCEPT_WORLDS: Dict[str, Dict[str, Any]] = {
    "golden_romance_youth": {
        "label": "Golden Romance & Youth",
        "keywords": [
            "kiss", "cheeks", "love", "loved", "eighteen", "18", "holding", "arms",
            "playground", "sweet", "heart", "hands", "pressed", "darling", "baby",
            "forever", "summer", "smile", "young", "warm", "golden", "romance", "belong",
        ],
        "theme": {
            "name": "golden_romance_youth",
            "concept_world": "golden_romance_youth",
            "bg_void": "#07050B",
            "bg_invert": "#FFF9F0",
            "text_primary": "#FFFDF8",
            "text_accent": "#EC5B78",
            "text_accent_glow": "#9E2A45",
            "arc_color": "#E8B858",
            "card_bg": "#110B18",
            "bar_stripe": "#E8B044",
            "corridor_style": "playground_arches",
            "corridor_frames": ["#FFE8B6", "#E8B858", "#9B6D34", "#3E2918"],
            "portal_style": "sunburst_pavilion",
            "portal_pillars": ["#FFFDF8", "#7AA6DA", "#1E2A40"],
            "portal_emblem": "sunburst_heart",
            "film_burn_mid": "#9C4E38",
            "film_burn_hot": "#FFBE94",
            "ribbon_colors": ["#E8B044", "#EC5B78", "#FFF8EC"],
            "vortex_prop_style": "love_letter_polaroid",
            "vortex_outline": "#FFF3DC",
            "vortex_accent": "#EC5B78",
            "vortex_stripe_dark": "#8F2B46",
            "vortex_label": "18",
            "vortex_sublabel": "LOVE",
            "subtitle_color": "#F5D99B",
            "corner_color": "#A395B0",
        },
    },
    "haunted_noir_winter": {
        "label": "Haunted Noir & Winter Editorial",
        "keywords": [
            "christmas", "haunted", "halls", "home", "died", "slow", "ghost", "call",
            "ticket", "carousel", "winter", "snow", "cold", "december", "shadow", "dark",
            "toughest", "gaze", "heavy", "runnin", "bleachers", "merry",
        ],
        "theme": {
            "name": "haunted_noir_winter",
            "concept_world": "haunted_noir_winter",
            "bg_void": "#000000",
            "bg_invert": "#FFFFFF",
            "text_primary": "#FFFFFF",
            "text_accent": "#B60D1C",
            "text_accent_glow": "#890A16",
            "arc_color": "#CCCCCC",
            "card_bg": "#000000",
            "bar_stripe": "#B40D1C",
            "corridor_style": "nested_halls",
            "corridor_frames": ["#FDFFC1", "#DCDA94", "#686747", "#2B2B1E"],
            "portal_style": "gothic_colonnade",
            "portal_pillars": ["#FFFFFF", "#6A6F85", "#1A1C24"],
            "portal_emblem": "cross_window",
            "film_burn_mid": "#8E4A35",
            "film_burn_hot": "#E8A38B",
            "ribbon_colors": ["#C81020", "#2A9D27", "#FFFFFF"],
            "vortex_prop_style": "ticket_stub",
            "vortex_outline": "#E8E8E8",
            "vortex_accent": "#E188A1",
            "vortex_stripe_dark": "#8F2238",
            "vortex_label": "TICKET",
            "vortex_sublabel": "",
            "subtitle_color": "#CBCB9B",
            "corner_color": "#787878",
        },
    },
    "celestial_midnight_dream": {
        "label": "Celestial Midnight & Starlight",
        "keywords": [
            "star", "stars", "moon", "sky", "night", "dream", "dreams", "galaxy",
            "heaven", "midnight", "universe", "constellation", "fly", "orbit", "cosmos",
            "moonlight", "astronaut", "gravity", "cloud", "clouds", "angel",
        ],
        "theme": {
            "name": "celestial_midnight_dream",
            "concept_world": "celestial_midnight_dream",
            "bg_void": "#040611",
            "bg_invert": "#F2F7FF",
            "text_primary": "#F6F9FF",
            "text_accent": "#5A9BFF",
            "text_accent_glow": "#2A56B8",
            "arc_color": "#B8D0FF",
            "card_bg": "#080D22",
            "bar_stripe": "#6CE5FF",
            "corridor_style": "astrolabe_rings",
            "corridor_frames": ["#DCEBFF", "#96C2FF", "#476EAD", "#1B2C4F"],
            "portal_style": "lunar_observatory",
            "portal_pillars": ["#F6F9FF", "#6B7DB3", "#151D38"],
            "portal_emblem": "crescent_star",
            "film_burn_mid": "#2E468F",
            "film_burn_hot": "#9CC8FF",
            "ribbon_colors": ["#5A9BFF", "#A47CFF", "#F6F9FF"],
            "vortex_prop_style": "celestial_card",
            "vortex_outline": "#E4F0FF",
            "vortex_accent": "#7CB8FF",
            "vortex_stripe_dark": "#253D73",
            "vortex_label": "ORBIT",
            "vortex_sublabel": "SKY",
            "subtitle_color": "#B8D4FF",
            "corner_color": "#7E8EB2",
        },
    },
    "nostalgic_analog_memory": {
        "label": "Nostalgic Analog & Tape Memory",
        "keywords": [
            "remember", "memory", "memories", "rewind", "tape", "cassette", "vinyl",
            "radio", "song", "melody", "dance", "yesterday", "photograph", "polaroid",
            "nostalgia", "years", "road", "sunset", "amber", "retro", "vintage",
        ],
        "theme": {
            "name": "nostalgic_analog_memory",
            "concept_world": "nostalgic_analog_memory",
            "bg_void": "#090604",
            "bg_invert": "#FFF7EB",
            "text_primary": "#FFF7EB",
            "text_accent": "#E57A3C",
            "text_accent_glow": "#9E4518",
            "arc_color": "#E6C17A",
            "card_bg": "#140D08",
            "bar_stripe": "#E5A03C",
            "corridor_style": "cinema_aperture",
            "corridor_frames": ["#FFE8C2", "#E6B97A", "#916537", "#3A2715"],
            "portal_style": "sunburst_pavilion",
            "portal_pillars": ["#FFF7EB", "#6D8F96", "#1D2C30"],
            "portal_emblem": "vinyl_sun",
            "film_burn_mid": "#A15022",
            "film_burn_hot": "#FFD094",
            "ribbon_colors": ["#E57A3C", "#4FA6AD", "#FFF7EB"],
            "vortex_prop_style": "cassette_tape",
            "vortex_outline": "#FFF0D8",
            "vortex_accent": "#E88B4D",
            "vortex_stripe_dark": "#7A3A18",
            "vortex_label": "SIDE A",
            "vortex_sublabel": "TAPE",
            "subtitle_color": "#F0CF9B",
            "corner_color": "#9E8D7B",
        },
    },
    "heartbreak_crimson_rain": {
        "label": "Heartbreak Rain & Glass Prism",
        "keywords": [
            "cry", "crying", "tears", "broken", "break", "hurt", "rain", "goodbye",
            "alone", "lonely", "pain", "scars", "leave", "leaving", "gone", "empty",
            "fall", "falling", "lose", "lost", "sorry", "fade", "fading", "apart",
        ],
        "theme": {
            "name": "heartbreak_crimson_rain",
            "concept_world": "heartbreak_crimson_rain",
            "bg_void": "#05060A",
            "bg_invert": "#F5F7FA",
            "text_primary": "#F5F7FC",
            "text_accent": "#D42648",
            "text_accent_glow": "#8A122C",
            "arc_color": "#A6B5C9",
            "card_bg": "#0A0D16",
            "bar_stripe": "#D42648",
            "corridor_style": "rain_blinds",
            "corridor_frames": ["#DCE6F2", "#9AB0C9", "#52667D", "#1E2733"],
            "portal_style": "gothic_colonnade",
            "portal_pillars": ["#F5F7FC", "#5C738F", "#141D29"],
            "portal_emblem": "broken_prism",
            "film_burn_mid": "#7A2A3B",
            "film_burn_hot": "#E899AA",
            "ribbon_colors": ["#D42648", "#5E8BB8", "#F5F7FC"],
            "vortex_prop_style": "hourglass_prism",
            "vortex_outline": "#E4ECF5",
            "vortex_accent": "#E05A76",
            "vortex_stripe_dark": "#6E182D",
            "vortex_label": "TIME",
            "vortex_sublabel": "FADE",
            "subtitle_color": "#B8C7D9",
            "corner_color": "#7E8B9E",
        },
    },
    "neon_cyber_pulse": {
        "label": "Neon Pulse & Electric City",
        "keywords": [
            "city", "neon", "drive", "fast", "electric", "fire", "burn", "wild",
            "run", "running", "chase", "alive", "tonight", "lights", "speed", "pulse",
            "rush", "thunder", "energy", "future", "laser", "highway", "spark",
        ],
        "theme": {
            "name": "neon_cyber_pulse",
            "concept_world": "neon_cyber_pulse",
            "bg_void": "#04050B",
            "bg_invert": "#F7FBFF",
            "text_primary": "#FFFFFF",
            "text_accent": "#FF2E7E",
            "text_accent_glow": "#A81252",
            "arc_color": "#5CE6FF",
            "card_bg": "#090B1A",
            "bar_stripe": "#00D8FF",
            "corridor_style": "prism_tunnel",
            "corridor_frames": ["#C7FAFF", "#5CE6FF", "#2A7EA6", "#11334A"],
            "portal_style": "lunar_observatory",
            "portal_pillars": ["#FFFFFF", "#4FA6C9", "#101E2E"],
            "portal_emblem": "diamond_core",
            "film_burn_mid": "#8F1E5C",
            "film_burn_hot": "#FF94C2",
            "ribbon_colors": ["#FF2E7E", "#00D8FF", "#FFFFFF"],
            "vortex_prop_style": "neon_pass",
            "vortex_outline": "#E6FBFF",
            "vortex_accent": "#FF4F96",
            "vortex_stripe_dark": "#7A1642",
            "vortex_label": "PULSE",
            "vortex_sublabel": "LIVE",
            "subtitle_color": "#9CEEFF",
            "corner_color": "#8094B0",
        },
    },
}


def extract_manifest_lyrics(manifest: Dict[str, Any]) -> str:
    """Gather all lyric strings, song title, and optional mood_hint for concept matching."""
    chunks: List[str] = []
    for k in ("title", "mood_hint"):
        if manifest.get(k):
            chunks.append(str(manifest[k]))
    for act in manifest.get("acts", []):
        for k in (
            "headline", "subline", "script_lead", "serif_main", "serif_accent",
            "card_flip_word", "bars_word", "corridor_script", "corridor_serif",
            "portal_script", "portal_serif_top", "portal_serif_bottom",
            "reveal_word", "upper_script", "lower_script", "hero_script", "corner_text",
        ):
            if act.get(k):
                chunks.append(str(act[k]))
        for ln in act.get("lines", []):
            if isinstance(ln, dict) and ln.get("text"):
                chunks.append(str(ln["text"]))
        for sub in act.get("subtitles", []):
            if isinstance(sub, dict) and sub.get("text"):
                chunks.append(str(sub["text"]))
    return " ".join(chunks)


def _derive_prop_labels_from_lyrics(manifest: Dict[str, Any], default_label: str, default_sublabel: str) -> Tuple[str, str]:
    """Automatically choose short evocative 3D prop labels from lyrics/title when theme is auto-derived."""
    title = str(manifest.get("title", "")).strip()
    tokens = re.findall(r"[A-Za-z0-9']+", title)
    label = default_label
    sublabel = default_sublabel
    if tokens and len(tokens[0]) <= 7:
        cand = tokens[0].upper()
        if cand not in ("THE", "AND", "FOR", "YOU", "WITH", "FROM", "MERRY"):
            label = cand
    lyrics_low = extract_manifest_lyrics(manifest).lower()
    if "ticket" in lyrics_low:
        return "TICKET", ""
    if "18" in lyrics_low or "eighteen" in lyrics_low:
        return "18", "LOVE"
    if "love" in lyrics_low and not sublabel:
        sublabel = "LOVE"
    return label, sublabel


def resolve_manifest_theme(manifest: Dict[str, Any]) -> Tuple[Dict[str, Any], Dict[str, Any]]:
    """
    Automatically infer the complete visual concept, color palette, architectural backdrop,
    portal emblem, and 3D procedural prop from the song lyrics (and optional mood_hint):
    - `theme_mode == "auto"` (or missing `theme`): 100% lyric-driven auto-theme, preserving
      any explicit overrides provided in `theme_overrides`.
    - `theme_mode == "hybrid_enrich"` (when a partial `theme` block exists): auto-fills any
      omitted procedural concept fields (`corridor_style`, `portal_style`, `vortex_prop_style`)
      so every song gets concept-matched code-only assets with zero concept clashes.
    """
    m = copy.deepcopy(manifest)
    lyrics_text = extract_manifest_lyrics(m)
    words = re.findall(r"[a-z0-9']+", lyrics_text.lower())
    word_set = set(words)

    scores: Dict[str, Tuple[int, List[str]]] = {}
    for wid, spec in CONCEPT_WORLDS.items():
        matched = [kw for kw in spec["keywords"] if kw in word_set]
        freq_score = sum(words.count(kw) for kw in matched) + len(matched) * 2
        scores[wid] = (freq_score, matched)

    best_world = max(scores.keys(), key=lambda k: scores[k][0])
    best_score, best_matches = scores[best_world]
    if best_score == 0:
        best_world = "golden_romance_youth"

    auto_th = copy.deepcopy(CONCEPT_WORLDS[best_world]["theme"])
    auto_lbl, auto_sub = _derive_prop_labels_from_lyrics(m, auto_th["vortex_label"], auto_th["vortex_sublabel"])
    auto_th["vortex_label"] = auto_lbl
    auto_th["vortex_sublabel"] = auto_sub

    mode = str(m.get("theme_mode", "auto" if not m.get("theme") else "hybrid_enrich")).lower()
    user_th = m.get("theme") or {}
    overrides = m.get("theme_overrides") or {}

    if mode == "auto":
        merged = auto_th
        merged.update(overrides)
    else:
        merged = auto_th
        for k, v in user_th.items():
            if v is not None:
                merged[k] = v
        merged.update(overrides)

    m["theme"] = merged
    report = {
        "theme_mode": mode,
        "detected_concept_world": best_world,
        "concept_label": CONCEPT_WORLDS[best_world]["label"],
        "score": best_score,
        "matched_keywords": best_matches,
        "selected_corridor_style": merged.get("corridor_style"),
        "selected_portal_style": merged.get("portal_style"),
        "selected_portal_emblem": merged.get("portal_emblem"),
        "selected_vortex_prop_style": merged.get("vortex_prop_style"),
        "selected_vortex_label": merged.get("vortex_label"),
        "selected_vortex_sublabel": merged.get("vortex_sublabel"),
    }
    return m, report
