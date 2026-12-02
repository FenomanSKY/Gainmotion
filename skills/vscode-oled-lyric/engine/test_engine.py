# [Modified by Gemini - 2026-12-03] Standalone unit and 2.5s TypeScript smoke test suite for Gainmotion Skill #02
"""
Unit & Smoke Test Suite for vscode-lyric-gemini.
Verifies:
  1. Multi-language & theme profiles (rust, typescript, python, go)
  2. Timeline compiler & auto-close / squiggle / symbol-highlight resolution
  3. Additive Keyframe Overlapping camera continuity (zero V=0 dead stalls)
  4. End-to-end 2.5s @ 60fps synthetic TypeScript song render (1080x1920 H.264 BT.709)
     verifying valid MP4 output, exact frame count, non-black frames, and active motion.
"""
from __future__ import annotations

import json
import subprocess
import sys
import tempfile
from pathlib import Path

import cv2
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))

from camera import AdditiveCameraRig
from editor_canvas import VSCodeCanvasRenderer
from postfx import OpticalPostProcessor
from renderer import render_video
from schema import compile_project, evaluate_typing_state
from themes import get_language, get_theme


def build_synthetic_ts_config() -> dict:
    """Synthetic 2.5s TypeScript song config (completely independent from Rust sample)."""
    return {
        "meta": {
            "title": "Synthetic Neon Rain (Smoke Test)",
            "workspace": "NEON RAIN",
            "folder": "src",
            "filename": "midnight_rain.ts",
            "secondary_tab": "synth_wave.ts",
            "breadcrumb_fn": "async function midnightRain",
            "language": "typescript",
            "theme": "tokyo_night_oled",
            "duration_sec": 2.5,
            "fade_out_sec": 0.25,
            "rms_60fps": [0.45 + 0.25 * float(np.sin(i * 0.25)) for i in range(160)],
        },
        "lines": [
            {
                "line_no": 1,
                "indent": 0,
                "preset": True,
                "git_added": True,
                "tokens": [
                    {"text": "async function ", "kind": "keyword"},
                    {"text": "midnightRain", "kind": "function"},
                    {"text": "()", "kind": "bracket_1"},
                    {"text": ": ", "kind": "operator"},
                    {"text": "Promise<Glow>", "kind": "type"},
                    {"text": " {", "kind": "bracket_0"},
                ],
            },
            {
                "line_no": 2,
                "indent": 1,
                "git_added": True,
                "tokens": [
                    {"text": "await ", "kind": "keyword", "s": 0.15, "e": 0.45},
                    {"text": "city", "kind": "property", "s": 0.45, "e": 0.72},
                    {"text": ".", "kind": "operator", "s": 0.72, "e": 0.76},
                    {"text": "echo", "kind": "method", "s": 0.76, "e": 1.05},
                    {"text": "(", "kind": "bracket_0", "s": 1.05, "e": 1.08},
                    {"text": "\"neon\"", "kind": "string", "s": 1.08, "e": 1.45},
                    {"text": ");", "kind": "bracket_0", "s": 1.45, "e": 1.52},
                ],
                "inlay_hint": {"text": "240Hz OLED", "show_at": 1.55},
            },
            {
                "line_no": 3,
                "indent": 1,
                "git_added": True,
                "tokens": [
                    {"text": "if ", "kind": "keyword", "s": 1.55, "e": 1.72},
                    {"text": "(", "kind": "bracket_0", "s": 1.72, "e": 1.75},
                    {"text": "signal_lost", "kind": "error", "s": 1.75, "e": 2.15, "caret_mood": "error"},
                    {"text": ")", "kind": "bracket_0", "s": 2.15, "e": 2.20},
                ],
                "squiggles": [{"token_range": [2, 2], "style": "error"}],
            },
            {
                "line_no": 4,
                "indent": 0,
                "git_added": True,
                "tokens": [{"text": "}", "kind": "bracket_0", "s": 2.22, "e": 2.35}],
            },
        ],
        "intellisense": [
            {
                "line_no": 2,
                "anchor_col": 14,
                "start": 0.72,
                "end": 1.15,
                "hover_switch_at": 0.90,
                "initial_index": 1,
                "final_index": 0,
                "items": [
                    {"icon": "box", "icon_color": "#58B4FF", "label": "echo", "detail": "-> Glow"},
                    {"icon": "err", "icon_color": "#F7768E", "label": "fade", "detail": "-> Void"},
                    {"icon": "fn", "icon_color": "#8896AA", "label": "drift", "detail": "() => void"},
                ],
            }
        ],
        "terminal": {
            "active_tab": "TERMINAL",
            "prompt_user": "neon@dev",
            "prompt_path": "~/neon-rain (main*)",
            "command": "npx tsx src/midnight_rain.ts",
            "reveal_start": 1.8,
            "logs": [
                {"level": "info", "prefix": "info", "text": "city.echo(\"neon\") -> ok", "at": 1.9},
            ],
        },
    }


def run_tests() -> None:
    print("[1/4] Checking multi-language & theme profiles...")
    for lang in ("rust", "typescript", "python", "go"):
        lp = get_language(lang)
        assert lp.name == lang and lp.ext.startswith(".")
    for th in ("vscode_neon_dark", "tokyo_night_oled"):
        tp = get_theme(th)
        assert tp.name == th and "error" in tp.tokens

    print("[2/4] Compiling synthetic TypeScript project & verifying camera physics...")
    cfg = build_synthetic_ts_config()
    proj = compile_project(cfg)
    assert len(proj.lines) == 4
    assert len(proj.lines[1].auto_closes) >= 2  # both () and "" auto-detected!

    canvas = VSCodeCanvasRenderer(proj)
    rig = AdditiveCameraRig(proj, canvas.metrics, out_w=1080, out_h=1920)
    post = OpticalPostProcessor(out_w=1080, out_h=1920)

    # Verify camera momentum never collapses to V=0 across active timeline
    vels = [rig.evaluate(t, fps=60.0).vel_mag for t in np.linspace(0.05, 2.35, 90)]
    min_v = float(min(vels))
    med_v = float(np.median(vels))
    assert min_v > 0.05, f"Camera stalled! min_v={min_v}"
    print(f"      Camera velocity continuous: min={min_v:.2f}, median={med_v:.2f} px/frame")

    # Verify single frame render produces vibrant non-black output
    t_mid = 0.95
    caret = evaluate_typing_state(proj, t_mid)
    cam = rig.evaluate(t_mid, fps=60.0)
    H, H_inv = rig.compute_homography(cam)
    roi = post.visible_canvas_roi(H_inv, canvas.canvas_w, canvas.canvas_h)
    c_rgb = canvas.render_canvas(t_mid, caret, macro_factor=cam.macro_factor, visible_roi=roi)
    frame_bgr = post.process_frame(c_rgb, H, H_inv, cam, frame_idx=57)
    assert frame_bgr.shape == (1920, 1080, 3) and frame_bgr.dtype == np.uint8
    assert float(frame_bgr.max()) > 150.0, "Preview frame too dark!"

    print("[3/4] Running 2.5s @ 60fps end-to-end smoke render (TypeScript)...")
    with tempfile.TemporaryDirectory(prefix="vscode_lyric_smoke_") as td:
        td_path = Path(td)
        cfg_file = td_path / "smoke_ts.json"
        out_mp4 = td_path / "smoke_test_ts.mp4"
        cfg_file.write_text(json.dumps(cfg, indent=2), encoding="utf-8")

        stats = render_video(
            config_path=cfg_file,
            output_path=out_mp4,
            width=1080,
            height=1920,
            fps=60,
            workers=4,
            crf=20,
            preset="fast",
        )
        print("      Smoke render stats:", json.dumps(stats))
        assert out_mp4.exists() and out_mp4.stat().st_size > 50_000

        print("[4/4] Probing rendered MP4 metadata via ffprobe...")
        probe = subprocess.check_output(
            [
                "ffprobe",
                "-v",
                "error",
                "-select_streams",
                "v:0",
                "-show_entries",
                "stream=width,height,r_frame_rate,nb_frames,pix_fmt,color_space",
                "-of",
                "json",
                str(out_mp4),
            ],
            text=True,
        )
        info = json.loads(probe)["streams"][0]
        assert info["width"] == 1080 and info["height"] == 1920
        assert info["r_frame_rate"] == "60/1"
        assert info["pix_fmt"] == "yuv420p"
        assert info["color_space"] == "bt709"
        assert int(info["nb_frames"]) == 150
        print("      ffprobe verified:", info)

    print("ALL ENGINE UNIT & SMOKE TESTS PASSED!")


if __name__ == "__main__":
    run_tests()
