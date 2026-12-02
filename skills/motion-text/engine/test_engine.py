# [Modified by Gemini - 2026-12-02] Self-contained unit test suite verifying engine genericity, themes, easing, and synthetic song rendering.
"""Verification tests proving the code-lyric engine is generic and data-driven for any song."""
import json
import os
import sys
import tempfile

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

from engine.easing import EZ, eval_additive_chain
from engine.schema import load_manifest
from engine.theme import resolve_theme, tokenize_js_line
from engine.renderer import CodeLyricRenderer


def test_easing_and_overlap():
    for name, fn in EZ.items():
        assert abs(fn(0.0) - 0.0) < 1e-4, f"{name}(0) != 0"
        assert abs(fn(1.0) - 1.0) < 1e-4, f"{name}(1) != 1"
        mid = fn(0.5)
        assert 0.0 < mid < 1.0, f"{name}(0.5) out of range: {mid}"
    st = eval_additive_chain(1.0, [{"s": 0.0, "e": 1.0, "dx": 100.0}, {"s": 0.7, "e": 1.7, "dx": 50.0}])
    assert st["x"] > 100.0, "Additive overlapping chain failed to sum overlapping moves"


def test_auto_tokenizer_and_themes():
    toks = tokenize_js_line('if (heart.beats === true) { return "alive"; } // note')
    roles = {t: r for t, r in toks if r != "space"}
    assert roles["if"] == "keyword"
    assert roles["==="] == "operator"
    assert roles["beats"] == "property"
    assert roles["return"] == "keyword"
    assert roles['"alive"'] == "string"
    assert roles["// note"] == "comment"

    t_custom = resolve_theme({"base": "tokyo_midnight", "cursor": "#00FFAA"})
    assert t_custom["cursor"] == "#00FFAA"
    assert t_custom["bg"] == "#020308"


def test_generic_second_song_render():
    """Render 1 frame of a completely different synthetic song manifest (100% self-contained)."""
    import struct
    import wave

    with tempfile.TemporaryDirectory() as td:
        wav_path = os.path.join(td, "synth.wav")
        with wave.open(wav_path, "wb") as wf:
            wf.setnchannels(1)
            wf.setsampwidth(2)
            wf.setframerate(22050)
            wf.writeframes(struct.pack("<h", 0) * 22050)

        synth = {
            "title": "Synthetic Test",
            "artist": "Unit Test",
            "video": {"width": 540, "height": 960, "fps": 30, "duration": 2.0},
            "audio_path": wav_path,
            "theme": "tokyo_midnight",
            "lines": [
                {"line_num": 1, "indent": 0, "text": "const night = endless();", "start": 0.1, "end": 1.5}
            ],
            "effects": [
                {"kind": "reflection", "start": 0.5, "end": 1.8, "line_num": 1}
            ],
        }
        tmp_path = os.path.join(td, "song.json")
        with open(tmp_path, "w", encoding="utf-8") as tf:
            json.dump(synth, tf)

        m = load_manifest(tmp_path)
        r = CodeLyricRenderer(m)
        frame = r.render_frame(30)
        assert frame.shape == (960, 540, 3)
        assert frame.dtype.name == "uint8"
        assert int(frame.max()) > 40


if __name__ == "__main__":
    test_easing_and_overlap()
    test_auto_tokenizer_and_themes()
    test_generic_second_song_render()
    print("ALL ENGINE GENERICITY TESTS PASSED!")
