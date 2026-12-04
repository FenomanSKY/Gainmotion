# [Modified by Gemini - 2026-12-05] Gainmotion Skill #09 (editorial-loop-lyric) — Portable 60fps CFR BT.709 GPU CLI Renderer
from __future__ import annotations

import argparse
import json
import math
import subprocess
import sys
import time
from pathlib import Path
from typing import Any, Dict, List, Optional

_ROOT = str(Path(__file__).resolve().parent)
if _ROOT not in sys.path:
    sys.path.insert(0, _ROOT)

import numpy as np
from PIL import Image

from gl_core import GLRenderer
from scenes import EditorialSceneEngine


def _resolve_manifest_path(raw: Any, manifest_dir: Path) -> Optional[Path]:
    if not raw:
        return None
    p = Path(str(raw))
    if not p.is_absolute():
        p = (manifest_dir / p).resolve()
    return p


def _default_preview_times(manifest: Dict[str, Any], duration_s: float) -> List[float]:
    acts = manifest.get("acts", [])
    by_type = {a.get("type"): a for a in acts}
    pts: List[float] = []

    def _add(t_val: float) -> None:
        t_clamped = round(max(0.0, min(duration_s - 0.02, float(t_val))), 2)
        if not pts or abs(pts[-1] - t_clamped) >= 0.08:
            pts.append(t_clamped)

    if "orbital_opener" in by_type:
        a = by_type["orbital_opener"]
        _add(float(a["start"]) + (float(a["end"]) - float(a["start"])) * 0.72)
    if "serif_card_flip" in by_type:
        a = by_type["serif_card_flip"]
        cf = float(a.get("card_flip_start", float(a["start"]) + 1.5))
        bars = float(a.get("bars_start", cf + 0.7))
        _add(float(a["start"]) + (cf - float(a["start"])) * 0.76)
        _add((cf + bars) * 0.52)
        _add((bars + float(a["end"])) * 0.45)
    if "corridor_portal" in by_type:
        a = by_type["corridor_portal"]
        cs = float(a.get("corridor_start", a["start"]))
        ce = float(a.get("corridor_end", cs + 1.0))
        ps = float(a.get("portal_start", ce))
        pe = float(a.get("portal_end", ps + 1.5))
        _add((cs + ce) * 0.52)
        _add((ps + pe) * 0.62)
    if "stacked_monument" in by_type:
        a = by_type["stacked_monument"]
        fb_s = float(a.get("film_burn_start", float(a["end"]) - 1.0))
        _add(float(a["start"]) + (fb_s - float(a["start"])) * 0.85)
    if "ribbon_calligraphy" in by_type:
        a = by_type["ribbon_calligraphy"]
        hero_s = float(a.get("hero_enter", float(a["start"]) + 3.0))
        snap_t = float(a.get("snap_zoomout_time", hero_s + 1.5))
        _add((hero_s + snap_t) * 0.55)
        _add(min(float(a["end"]) - 0.25, snap_t + 0.55))
    if "vortex_3d_props" in by_type:
        a = by_type["vortex_3d_props"]
        _add(float(a["start"]) + (float(a["end"]) - float(a["start"])) * 0.35)
    if not pts:
        pts = [round(duration_s * f, 2) for f in (0.10, 0.25, 0.42, 0.58, 0.74, 0.88)]
    return pts


def _render_single_frame_rgb(
    renderer: GLRenderer,
    engine: EditorialSceneEngine,
    t_center: float,
    frame_dt: float,
    duration_s: float,
    posterize_fps: Optional[float],
) -> bytes:
    pp = engine.get_post_params(t_center)
    n_sub = max(1, int(pp.shutter_samples))
    if posterize_fps is not None:
        n_sub = 1

    renderer.begin_accum()
    if n_sub == 1:
        renderer.begin_subsample(pp.bg_rgb)
        engine.render_subsample(t_center)
        renderer.end_subsample_into_accum(1.0)
    else:
        shutter_span = frame_dt * pp.shutter_angle
        offsets = np.linspace(-0.5, 0.5, n_sub, dtype=np.float64)
        weights = np.exp(-2.2 * offsets * offsets)
        weights /= weights.sum()
        for off, w_sub in zip(offsets, weights):
            ts = max(0.0, min(duration_s, t_center + float(off) * shutter_span))
            renderer.begin_subsample(pp.bg_rgb)
            engine.render_subsample(ts)
            renderer.end_subsample_into_accum(float(w_sub))

    return renderer.finish_post_and_read_rgb(
        t=t_center,
        bg_void=engine.c_bg_void,
        bloom_strength=pp.bloom_strength,
        bloom_thresh=pp.bloom_thresh,
        atmo_strength=pp.atmo_strength,
        atmo_color=pp.atmo_color,
        atmo_vel=pp.atmo_vel,
        shutter_open=pp.shutter_open,
        shutter_angle_deg=pp.shutter_angle_deg,
        burn_amt=pp.burn_amt,
        burn_peak_white=pp.burn_peak_white,
        burn_mid=engine.c_burn_mid,
        burn_hot=engine.c_burn_hot,
        vig_strength=pp.vig_strength,
        vig_edge_dark=pp.vig_edge_dark,
        grain_amt=0.007,
    )


def render_previews_only(
    manifest_path: Path,
    previews_dir: Path,
    preview_times: Optional[List[float]] = None,
    theme_mode_override: Optional[str] = None,
) -> Dict[str, Any]:
    """Render keyframe preview PNGs without invoking FFmpeg (fast visual sign-off gate)."""
    t_wall0 = time.perf_counter()
    manifest_dir = manifest_path.resolve().parent
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    if theme_mode_override:
        manifest["theme_mode"] = theme_mode_override

    width = int(manifest.get("width", 1440))
    height = int(manifest.get("height", 1080))
    fps = int(manifest.get("fps", 60))
    duration_s = float(manifest.get("duration_s", 30.55))
    posterize_fps = manifest.get("posterize_fps", None)

    previews_dir.mkdir(parents=True, exist_ok=True)
    pts = preview_times if preview_times else _default_preview_times(manifest, duration_s)

    renderer = GLRenderer(width=width, height=height)
    saved: List[str] = []
    try:
        engine = EditorialSceneEngine(renderer, manifest, manifest_dir=manifest_dir)
        print(f"[auto-theme] {json.dumps(engine.theme_report, ensure_ascii=False)}", flush=True)
        frame_dt = 1.0 / float(fps)
        for pt in pts:
            t_clamped = max(0.0, min(duration_s, float(pt)))
            rgb = _render_single_frame_rgb(renderer, engine, t_clamped, frame_dt, duration_s, posterize_fps)
            out_png = previews_dir / f"preview_{t_clamped:05.2f}s.png"
            Image.frombytes("RGB", (width, height), rgb).save(out_png)
            saved.append(str(out_png))
    finally:
        renderer.release()

    return {
        "mode": "previews_only",
        "previews_dir": str(previews_dir),
        "saved": saved,
        "elapsed_s": round(time.perf_counter() - t_wall0, 2),
        "theme_report": engine.theme_report,
    }


def render_video(
    manifest_path: Path,
    out_path: Path,
    previews_dir: Optional[Path] = None,
    preview_times: Optional[List[float]] = None,
    crf: int = 17,
    preset: str = "medium",
    max_frames: Optional[int] = None,
    theme_mode_override: Optional[str] = None,
) -> Dict[str, Any]:
    t_wall0 = time.perf_counter()
    manifest_dir = manifest_path.resolve().parent
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    if theme_mode_override:
        manifest["theme_mode"] = theme_mode_override

    width = int(manifest.get("width", 1440))
    height = int(manifest.get("height", 1080))
    fps = int(manifest.get("fps", 60))
    duration_s = float(manifest.get("duration_s", 30.55))
    posterize_fps = manifest.get("posterize_fps", None)
    audio_path = _resolve_manifest_path(manifest.get("audio_path"), manifest_dir)

    n_frames = int(round(duration_s * fps))
    if max_frames is not None:
        n_frames = min(n_frames, int(max_frames))

    out_path.parent.mkdir(parents=True, exist_ok=True)
    if previews_dir is not None:
        previews_dir.mkdir(parents=True, exist_ok=True)

    renderer = GLRenderer(width=width, height=height)
    engine = EditorialSceneEngine(renderer, manifest, manifest_dir=manifest_dir)
    print(f"[auto-theme] {json.dumps(engine.theme_report, ensure_ascii=False)}", flush=True)

    preview_idx_map: Dict[int, float] = {}
    if previews_dir is not None:
        pts = preview_times if preview_times else _default_preview_times(manifest, duration_s)
        for pt in pts:
            if 0.0 <= pt <= duration_s:
                fi = min(n_frames - 1, max(0, int(round(pt * fps))))
                preview_idx_map[fi] = pt

    ff_cmd: List[str] = [
        "ffmpeg", "-y", "-v", "error",
        "-f", "rawvideo",
        "-pix_fmt", "rgb24",
        "-s", f"{width}x{height}",
        "-r", str(fps),
        "-i", "pipe:0",
    ]
    has_audio = audio_path is not None and audio_path.exists()
    exact_dur = n_frames / float(fps)
    if has_audio:
        ff_cmd.extend(["-i", str(audio_path)])
    ff_cmd.extend(["-map", "0:v:0"])
    if has_audio:
        ff_cmd.extend(["-map", "1:a:0"])
    ff_cmd.extend([
        "-t", f"{exact_dur:.6f}",
        "-r", str(fps),
        "-fps_mode", "cfr",
        "-vf", "scale=in_range=full:out_color_matrix=bt709:out_range=tv,format=yuv420p",
        "-c:v", "libx264",
        "-preset", preset,
        "-crf", str(crf),
        "-pix_fmt", "yuv420p",
        "-x264-params", "colorprim=bt709:transfer=bt709:colormatrix=bt709",
        "-colorspace", "bt709",
        "-color_primaries", "bt709",
        "-color_trc", "bt709",
        "-color_range", "tv",
        "-movflags", "+faststart",
    ])
    if has_audio:
        ff_cmd.extend([
            "-af", f"apad=whole_dur={exact_dur:.6f}",
            "-c:a", "aac",
            "-b:a", "192k",
            "-ar", "44100",
            "-ac", "2",
        ])
    ff_cmd.append(str(out_path))

    proc = subprocess.Popen(ff_cmd, stdin=subprocess.PIPE, stderr=subprocess.PIPE)
    assert proc.stdin is not None

    frame_dt = 1.0 / float(fps)
    try:
        for fi in range(n_frames):
            t_raw = fi * frame_dt
            if posterize_fps is not None and float(posterize_fps) > 0:
                pf = float(posterize_fps)
                t_center = math.floor(t_raw * pf) / pf
            else:
                t_center = t_raw

            rgb_bytes = _render_single_frame_rgb(renderer, engine, t_center, frame_dt, duration_s, posterize_fps)
            try:
                proc.stdin.write(rgb_bytes)
            except (BrokenPipeError, OSError) as exc:
                err_txt = proc.stderr.read().decode("utf-8", errors="replace") if proc.stderr else ""
                raise RuntimeError(f"FFmpeg pipe error at frame {fi}: {exc}\n{err_txt}") from exc

            if fi in preview_idx_map and previews_dir is not None:
                pt = preview_idx_map[fi]
                im = Image.frombytes("RGB", (width, height), rgb_bytes)
                im.save(previews_dir / f"preview_{pt:05.2f}s.png")

            if (fi + 1) % 300 == 0 or (fi + 1) == n_frames:
                elapsed = time.perf_counter() - t_wall0
                rate = (fi + 1) / max(elapsed, 1e-4)
                print(
                    f"[render] {fi + 1}/{n_frames} frames ({(fi + 1)/n_frames*100:.1f}%) | "
                    f"{rate:.1f} fps | elapsed {elapsed:.1f}s",
                    flush=True,
                )

        proc.stdin.close()
        stderr_out = proc.stderr.read().decode("utf-8", errors="replace") if proc.stderr else ""
        rc = proc.wait()
        if rc != 0:
            raise RuntimeError(f"FFmpeg failed with code {rc}: {stderr_out}")
    finally:
        renderer.release()

    elapsed_total = time.perf_counter() - t_wall0
    return {
        "out_path": str(out_path),
        "frames": n_frames,
        "fps": fps,
        "duration_s": round(exact_dur, 4),
        "render_seconds": round(elapsed_total, 2),
        "render_fps": round(n_frames / max(elapsed_total, 1e-4), 2),
        "posterize_fps": posterize_fps,
        "has_audio": has_audio,
        "theme_report": engine.theme_report,
    }


def main() -> None:
    ap = argparse.ArgumentParser(
        description="Gainmotion Skill #09 (editorial-loop-lyric) — Auto-Theme 7-Act GPU Renderer"
    )
    ap.add_argument("--manifest", required=True, type=Path, help="Path to song JSON manifest")
    ap.add_argument("--out", "--output", dest="out", type=Path, default=None, help="Output MP4 path")
    ap.add_argument("--previews", type=Path, default=None, help="Optional directory for keyframe preview PNGs")
    ap.add_argument(
        "--previews-only",
        action="store_true",
        help="Render keyframe previews only (skip full MP4 encode)",
    )
    ap.add_argument(
        "--preview-times",
        type=str,
        default=None,
        help="Optional comma-separated preview timestamps in seconds (e.g. '3.8,9.0,16.0,36.8')",
    )
    ap.add_argument("--crf", type=int, default=17, help="H.264 CRF quality (default 17)")
    ap.add_argument("--preset", type=str, default="medium", help="x264 preset (default medium)")
    ap.add_argument("--max-frames", type=int, default=None, help="Optional frame cap for quick smoke render")
    ap.add_argument(
        "--theme-mode",
        type=str,
        default=None,
        choices=["auto", "hybrid_enrich"],
        help="Optional override for manifest theme_mode",
    )
    args = ap.parse_args()

    preview_times: Optional[List[float]] = None
    if args.preview_times:
        preview_times = [float(x.strip()) for x in args.preview_times.split(",") if x.strip()]

    if args.previews_only:
        pdir = args.previews or (args.manifest.resolve().parent / "previews")
        res = render_previews_only(
            manifest_path=args.manifest,
            previews_dir=pdir,
            preview_times=preview_times,
            theme_mode_override=args.theme_mode,
        )
    else:
        if args.out is None:
            ap.error("--out (or --output) is required unless --previews-only is set")
        res = render_video(
            manifest_path=args.manifest,
            out_path=args.out,
            previews_dir=args.previews,
            preview_times=preview_times,
            crf=args.crf,
            preset=args.preset,
            max_frames=args.max_frames,
            theme_mode_override=args.theme_mode,
        )
    print(json.dumps(res, indent=2))


if __name__ == "__main__":
    main()
