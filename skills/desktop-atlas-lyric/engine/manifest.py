# [Modified by Gemini - 2026-12-05] Portable 12-scene manifest validator & relative asset resolver for Hybrid Desktop-Atlas Lyric Engine (Gainmotion Skill #10)
"""Read, validate, and resolve the 12-scene desktop-atlas-lyric JSON manifest."""
from __future__ import annotations

import json
import math
import re
from pathlib import Path
from typing import Any

SCENES: tuple[str, ...] = (
    "s01_desktop_spotify",
    "s02_google_search",
    "s03_explorer_vlc",
    "s04_vscode_ide",
    "s05_map_ring",
    "s06_map_trail_split",
    "s07_win_quick_settings",
    "s08_map_card_monument",
    "s09_newspaper_columns",
    "s10_social_feed",
    "s11_spotify_lyrics",
    "s12_living_newspaper_desk",
)

COLORS: tuple[str, ...] = (
    "desktop_bg",
    "desktop_accent",
    "spotify_album_top",
    "spotify_album_bot",
    "google_bg",
    "google_surface",
    "google_pill",
    "google_link",
    "explorer_bg",
    "folder_blue",
    "vlc_orange",
    "vscode_bg",
    "vscode_active_line",
    "vscode_code_main",
    "vscode_code_dim",
    "map_day_bg",
    "map_day_water",
    "map_day_road",
    "map_night_bg",
    "map_night_road",
    "map_night_accent",
    "quick_bg",
    "quick_tile",
    "quick_accent",
    "map_card_bg",
    "map_card_blue",
    "map_teal_bg",
    "paper_bg",
    "paper_ink",
    "social_bg",
    "spotify_lyrics_bg",
    "spotify_lyrics_dim",
    "wood_base",
    "wood_dark",
)

TEXT_FIELDS: tuple[tuple[str, ...], ...] = (
    (),
    ("brand_logo", "sub_link", "btn1_text", "btn2_text", "search_text"),
    ("folder_word1", "folder_word2", "folder_sub", "vlc_prefix", "vlc_ext"),
    ("filename", "active_prefix", "active_text", "active_suffix"),
    (),
    ("split_word",),
    ("highlight_tile", "slider_text", "battery_pct", "clock_text"),
    ("card_title", "card_subtitle", "card_pill_text", "pin_caption"),
    (
        "col1_headline",
        "col1_pull_left",
        "col1_pull_right",
        "col1_footer",
        "col2_headline",
        "col2_caption",
        "col2_quote",
    ),
    ("author_name", "handle", "sound_label", "caption_text"),
    (),
    ("masthead", "subhead", "headline_text", "side_left_title", "side_right_title"),
)

TIME_FIELDS: tuple[tuple[str, ...], ...] = (
    ("spotify_enter", "whip_start"),
    (
        "btn1_start",
        "btn1_end",
        "btn2_start",
        "btn2_end",
        "zoom_pill_start",
        "search_start",
        "search_end",
        "sparks_start",
        "sparks_end",
    ),
    (
        "vortex_start",
        "vortex_end",
        "word1_t",
        "word2_t",
        "vlc_enter",
        "vlc_type_start",
        "vlc_type_end",
    ),
    ("type_start", "type_end"),
    ("iris_start", "iris_end", "night_shift_start", "night_shift_end"),
    ("cluster_start", "split_start", "split_word_t"),
    ("type_start", "type_end"),
    ("card_exit", "teal_shift_start", "teal_shift_end"),
    (
        "col1_type_start",
        "col1_type_end",
        "pan_start",
        "pan_end",
        "col2_type_start",
        "col2_type_end",
    ),
    ("type_start", "type_end"),
    ("scrubber_start", "scrubber_end"),
    (
        "type_start",
        "type_end",
        "desk_zoom_start",
        "desk_zoom_end",
        "fade_black_start",
        "fade_black_end",
    ),
)

LIST_FIELDS: tuple[tuple[str, ...], ...] = (
    ("desktop_icons",),
    (),
    (),
    ("code_top", "code_bottom"),
    ("map_labels",),
    ("poi_labels",),
    ("tiles",),
    (),
    (),
    (),
    ("lines",),
    (),
)

WORD_CUE_FIELDS: dict[int, tuple[str, ...]] = {
    4: ("ring_words",),
    5: ("trail_words", "cluster_words"),
    7: ("ring_words",),
    10: ("active_words",),
}


def _check(condition: bool, msg: str) -> None:
    if not condition:
        raise ValueError(msg)


def _is_number(val: Any) -> bool:
    return type(val) in (int, float) and math.isfinite(val)


def _resolve_asset(base_dir: Path, raw: Any, *, required: bool = True) -> str | None:
    if raw is None or raw == "":
        if required:
            raise ValueError("Missing required asset path")
        return None
    _check(isinstance(raw, str), f"Asset path must be string, got {type(raw).__name__}")
    p = Path(raw)
    resolved = p.resolve() if p.is_absolute() else (base_dir / p).resolve()
    if required:
        _check(resolved.is_file(), f"Missing asset file: {resolved}")
    return str(resolved) if resolved.is_file() else None


def read_manifest(path: str | Path, *, require_audio: bool = True) -> dict[str, Any]:
    """Load and strictly validate a 12-scene desktop-atlas-lyric manifest."""
    mpath = Path(path).resolve()
    data = json.loads(mpath.read_text(encoding="utf-8-sig"))
    for key in ("meta", "palette", "media", "scenes"):
        _check(isinstance(data.get(key), dict), f"Missing or invalid top-level dict: {key}")

    meta = data["meta"]
    pal = data["palette"]
    for k in ("id", "title", "artist", "album", "album_meta", "monogram"):
        _check(isinstance(meta.get(k), str) and bool(meta[k].strip()), f"meta.{k} must be a non-empty string")

    w = meta.get("width", 1080)
    h = meta.get("height", 1080)
    fps = meta.get("fps", 60)
    _check(
        isinstance(w, int) and isinstance(h, int) and w >= 240 and h >= 240 and w % 2 == 0 and h % 2 == 0,
        f"width/height must be even integers >= 240 (got {w}x{h})",
    )
    _check(isinstance(fps, int) and fps in (24, 30, 60, 120), f"fps must be 24, 30, 60, or 120 (got {fps})")
    meta["width"], meta["height"], meta["fps"] = w, h, fps

    dur = meta.get("duration_s")
    _check(_is_number(dur) and dur > 0.0, "meta.duration_s must be a positive finite number")

    for k in COLORS:
        val = pal.get(k)
        _check(isinstance(val, str) and bool(re.fullmatch(r"#[a-fA-F0-9]{6}", val)), f"palette.{k} must be #RRGGBB")

    base = mpath.parent
    meta["audio_path"] = _resolve_asset(base, meta.get("audio_path"), required=require_audio)
    meta["rms_path"] = _resolve_asset(base, meta.get("rms_path"), required=False)

    media = data["media"]
    for k in ("avatar_path", "album_cover_path", "monument_path", "wallpaper_path"):
        raw = media.get(k)
        if raw:
            media[k] = _resolve_asset(base, raw, required=True)
        else:
            media[k] = None
    photos = media.get("news_photos") or []
    _check(isinstance(photos, list), "media.news_photos must be a list")
    media["news_photos"] = [_resolve_asset(base, v, required=True) for v in photos]

    scenes_raw = data["scenes"]
    _check(set(scenes_raw.keys()) == set(SCENES), "Manifest must define all 12 named scenes")
    data["scenes"] = {k: scenes_raw[k] for k in SCENES}

    prev_end = 0.0
    for i, (key, sc) in enumerate(data["scenes"].items()):
        a = sc.get("start")
        b = sc.get("end")
        _check(_is_number(a) and _is_number(b) and abs(a - prev_end) < 1e-4 and a < b, f"{key} contiguous boundary error")
        prev_end = float(b)

        for tk in TEXT_FIELDS[i]:
            _check(isinstance(sc.get(tk), str), f"{key}.{tk} must be string")
        for ck in TIME_FIELDS[i]:
            val = sc.get(ck)
            lo = 0.0 if ck == "iris_start" else float(a)
            _check(_is_number(val) and (lo - 1e-4) <= val <= (float(b) + 1e-4), f"{key}.{ck} out of bounds")
            if ck.endswith("_end") and (ck[:-3] + "start") in sc:
                _check(val >= sc[ck[:-3] + "start"] - 1e-4, f"{key}.{ck} precedes its start")
        for lk in LIST_FIELDS[i]:
            arr = sc.get(lk)
            _check(isinstance(arr, list) and bool(arr) and all(isinstance(v, str) for v in arr), f"{key}.{lk} must be string list")
        for wk in WORD_CUE_FIELDS.get(i, ()):
            arr = sc.get(wk)
            _check(isinstance(arr, list) and bool(arr), f"{key}.{wk} must be non-empty word cue list")
            last_t = float(a) - 1e-4
            for item in arr:
                _check(
                    isinstance(item, dict)
                    and isinstance(item.get("text"), str)
                    and _is_number(item.get("t"))
                    and last_t <= item["t"] <= float(b) + 1e-4,
                    f"{key}.{wk} invalid word cue ordering",
                )
                last_t = float(item["t"])

        if i == 0:
            tracks = sc.get("tracks")
            _check(isinstance(tracks, list) and bool(tracks), "s01_desktop_spotify.tracks required")
            for tr in tracks:
                _check(
                    isinstance(tr, dict)
                    and all(isinstance(tr.get(f), str) for f in ("num", "title", "artist", "plays", "dur")),
                    "s01 track fields invalid",
                )
        elif i == 6:
            _check(len(sc["tiles"]) == 6 and sc["highlight_tile"] in sc["tiles"], "s07 requires 6 tiles + valid highlight_tile")
        elif i == 9:
            stats = sc.get("stats")
            _check(
                isinstance(stats, dict) and all(isinstance(stats.get(f), str) for f in ("likes", "comments", "reposts")),
                "s10.stats requires likes/comments/reposts",
            )
        elif i == 10:
            idx = sc.get("active_index")
            _check(type(idx) is int and 0 <= idx < len(sc["lines"]), "s11.active_index out of range")
            joined = " ".join(w["text"] for w in sc["active_words"])
            _check(joined == sc["lines"][idx], "s11.active_words must match s11.lines[active_index]")
        elif i == 11:
            beats = sc.get("beat_photo_times")
            _check(
                isinstance(beats, list)
                and bool(beats)
                and all(_is_number(v) and float(a) - 1e-4 <= v < float(b) for v in beats)
                and beats == sorted(set(beats)),
                "s12.beat_photo_times must be sorted unique timestamps inside scene",
            )

    _check(abs(prev_end - float(dur)) < 1e-4, "meta.duration_s must equal s12_living_newspaper_desk.end")
    return data
