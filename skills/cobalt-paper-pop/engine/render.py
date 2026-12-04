#!/usr/bin/env python3
# [Modified by Gemini - 2026-12-04] Portable CLI renderer for Gainmotion Skill #07 (cobalt-paper-pop): OpenGL 3.3 GPU + 4x MSAA + 6x shutter blur -> BT.709 60 fps CFR + AAC 192k
"""Cobalt Paper-Pop & Polaroid Preset GPU Engine CLI (Gainmotion Skill #07).

Usage:
    python -I render.py --manifest <manifest.json> --output <out.mp4> [--previews <dir>] [--subframes 6]
    python -I render.py --manifest <manifest.json> --previews <dir> --previews-only
"""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import time
import wave
from pathlib import Path
from typing import Any, Dict, List, Optional

from PIL import Image

# Ensure local modules resolve cleanly under `python -I` (isolated mode)
_THIS_DIR = str(Path(__file__).resolve().parent)
if _THIS_DIR not in sys.path:
    sys.path.insert(0, _THIS_DIR)

from fonts import discover_all_roles
from gl_core import GLRenderer
from scenes import SceneAssets, render_subframe


def _resolve_manifest_paths(manifest: Dict[str, Any], base_dir: Path) -> Dict[str, Any]:
    """Resolve relative audio_path and Polaroid card media_path entries against manifest directory."""
    audio_path = manifest.get("audio_path")
    if isinstance(audio_path, str) and audio_path.strip() and not os.path.isabs(audio_path):
        cand = (base_dir / audio_path).resolve()
        if cand.exists():
            manifest["audio_path"] = str(cand)

    for act in manifest.get("acts", []):
        if act.get("type") == "polaroid_3d_gallery":
            for card in act.get("cards", []):
                mp = card.get("media_path")
                if isinstance(mp, str) and mp.strip() and not os.path.isabs(mp):
                    cand = (base_dir / mp).resolve()
                    if cand.exists():
                        card["media_path"] = str(cand)
    return manifest


def _probe_audio_duration(audio_path: str) -> Optional[float]:
    if not audio_path or not os.path.isfile(audio_path):
        return None
    if audio_path.lower().endswith(".wav"):
        try:
            with wave.open(audio_path, "rb") as wf:
                return wf.getnframes() / float(wf.getframerate())
        except Exception:
            pass
    try:
        out = subprocess.check_output(
            [
                "ffprobe", "-v", "error",
                "-show_entries", "format=duration",
                "-of", "default=noprint_wrappers=1:nokey=1",
                audio_path,
            ],
            stderr=subprocess.DEVNULL,
            text=True,
        ).strip()
        return float(out)
    except Exception:
        return None


def _render_frame_rgb(
    gl: GLRenderer,
    assets: SceneAssets,
    t_center: float,
    fps: int,
    subframes: int,
    shutter_angle: float = 210.0,
) -> bytes:
    """Render one frame with tent-weighted temporal shutter accumulation across `subframes` samples."""
    gl.begin_frame_accum()
    n_sub = max(1, int(subframes))
    if n_sub == 1:
        gl.begin_subframe()
        render_subframe(t_center, assets, gl)
        gl.commit_subframe(1.0)
    else:
        dt_window = (shutter_angle / 360.0) / float(fps)
        weights = []
        offsets = []
        for s in range(n_sub):
            u = (s + 0.5) / float(n_sub)
            off = (u - 0.5) * dt_window
            w = 1.0 - 0.45 * abs(2.0 * u - 1.0)
            offsets.append(off)
            weights.append(w)
        w_sum = sum(weights)
        for off, w in zip(offsets, weights):
            ts = max(0.0, t_center + off)
            gl.begin_subframe()
            render_subframe(ts, assets, gl)
            gl.commit_subframe(w / w_sum)
    return gl.resolve_frame_rgb24()


def render_previews(
    manifest: Dict[str, Any],
    out_dir: Path,
    subframes: int = 6,
    timestamps: Optional[List[float]] = None,
) -> List[Path]:
    """Quickly render representative keyframe stills into out_dir for visual inspection."""
    out_dir.mkdir(parents=True, exist_ok=True)
    width = int(manifest.get("width", 1088))
    height = int(manifest.get("height", 1344))
    fps = int(manifest.get("fps", 60))
    duration_s = float(manifest.get("duration_s", 10.0))

    if not timestamps:
        pts: List[float] = []
        for act in manifest.get("acts", []):
            a0 = float(act.get("start_s", 0.0))
            a1 = float(act.get("end_s", duration_s))
            pts.append(a0 + 0.25 * (a1 - a0))
            pts.append(a0 + 0.72 * (a1 - a0))
        timestamps = sorted(set(round(min(max(0.05, p), duration_s - 0.05), 3) for p in pts))

    gl = GLRenderer(width, height)
    saved: List[Path] = []
    try:
        assets = SceneAssets(manifest, gl)
        for i, ts in enumerate(timestamps):
            raw = _render_frame_rgb(gl, assets, ts, fps, subframes)
            im = Image.frombytes("RGB", (width, height), raw)
            fp = out_dir / f"preview_{i:02d}_t{ts:06.3f}s.jpg"
            im.save(fp, quality=94)
            saved.append(fp)
    finally:
        gl.release()
    return saved


def render_video(
    manifest_path: Path,
    output_path: Path,
    subframes: int = 6,
    shutter_angle: float = 210.0,
    crf: int = 16,
    preset: str = "medium",
    previews_dir: Optional[Path] = None,
) -> Dict[str, Any]:
    t_wall0 = time.perf_counter()
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    manifest = _resolve_manifest_paths(manifest, manifest_path.parent)

    width = int(manifest.get("width", 1088))
    height = int(manifest.get("height", 1344))
    fps = int(manifest.get("fps", 60))
    duration_s = float(manifest.get("duration_s", 0.0))
    audio_path = manifest.get("audio_path")

    if duration_s <= 0.0:
        probed = _probe_audio_duration(audio_path or "")
        duration_s = probed if probed and probed > 0.0 else 5.0

    if width % 2 != 0 or height % 2 != 0:
        raise ValueError(f"Video dimensions must be even for yuv420p, got {width}x{height}")

    total_frames = int(round(duration_s * fps))
    exact_dur = total_frames / float(fps)

    output_path.parent.mkdir(parents=True, exist_ok=True)
    roles = discover_all_roles()
    print(f"[cobalt-paper-pop] Project: {manifest.get('project_id', manifest_path.stem)}")
    print(f"[cobalt-paper-pop] Target: {width}x{height} @ {fps} fps CFR ({total_frames} frames, {exact_dur:.3f}s), subframes={subframes}")
    print(
        f"[cobalt-paper-pop] Fonts: sans_bold={os.path.basename(roles.get('sans_bold') or 'default')}, "
        f"display={os.path.basename(roles.get('display') or 'default')}, "
        f"script={os.path.basename(roles.get('script') or 'default')}"
    )

    gl = GLRenderer(width, height)
    try:
        assets = SceneAssets(manifest, gl)
        t_init = time.perf_counter() - t_wall0
        print(f"[cobalt-paper-pop] GPU context & textures ready in {t_init:.2f}s (MSAA={'4x' if gl.use_msaa else 'off'})")

        cmd: List[str] = [
            "ffmpeg", "-y", "-v", "error",
            "-f", "rawvideo",
            "-pix_fmt", "rgb24",
            "-s", f"{width}x{height}",
            "-framerate", str(fps),
            "-i", "pipe:0",
        ]
        has_audio = bool(audio_path and os.path.isfile(audio_path))
        if has_audio:
            cmd.extend(["-i", audio_path])
        else:
            cmd.extend(["-f", "lavfi", "-i", f"anullsrc=channel_layout=stereo:sample_rate=44100:d={exact_dur:.6f}"])

        cmd.extend([
            "-map", "0:v:0",
            "-map", "1:a:0",
            "-vf", "scale=in_color_matrix=bt709:out_color_matrix=bt709,setparams=colorspace=bt709:color_primaries=bt709:color_trc=bt709:range=tv,format=yuv420p",
            "-c:v", "libx264",
            "-crf", str(crf),
            "-preset", preset,
            "-x264-params", "colorprim=bt709:transfer=bt709:colormatrix=bt709",
            "-r", str(fps),
            "-fps_mode", "cfr",
            "-pix_fmt", "yuv420p",
            "-colorspace", "bt709",
            "-color_primaries", "bt709",
            "-color_trc", "bt709",
            "-color_range", "tv",
            "-movflags", "+faststart",
            "-c:a", "aac",
            "-b:a", "192k",
            "-ar", "44100",
            "-ac", "2",
            "-t", f"{exact_dur:.6f}",
            str(output_path),
        ])

        proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stderr=subprocess.PIPE)
        assert proc.stdin is not None

        preview_indices: Dict[int, str] = {}
        if previews_dir is not None:
            previews_dir.mkdir(parents=True, exist_ok=True)
            for idx, act in enumerate(manifest.get("acts", [])):
                a0 = float(act.get("start_s", 0.0))
                a1 = float(act.get("end_s", exact_dur))
                for frac, tag in ((0.25, "a"), (0.72, "b")):
                    fi = min(total_frames - 1, max(0, int(round((a0 + frac * (a1 - a0)) * fps))))
                    preview_indices[fi] = f"act{idx+1}_{tag}_f{fi:04d}.jpg"

        t_loop0 = time.perf_counter()
        try:
            for fi in range(total_frames):
                t_sec = fi / float(fps)
                rgb = _render_frame_rgb(gl, assets, t_sec, fps, subframes, shutter_angle=shutter_angle)
                proc.stdin.write(rgb)
                if fi in preview_indices and previews_dir is not None:
                    Image.frombytes("RGB", (width, height), rgb).save(previews_dir / preview_indices[fi], quality=93)
                if (fi + 1) % 180 == 0 or (fi + 1) == total_frames:
                    el = time.perf_counter() - t_loop0
                    rate = (fi + 1) / max(el, 1e-6)
                    print(f"[cobalt-paper-pop] Rendered {fi+1}/{total_frames} frames ({rate:.1f} fps)")
        finally:
            proc.stdin.close()

        stderr_bytes = proc.stderr.read() if proc.stderr else b""
        rc = proc.wait()
        if rc != 0:
            raise RuntimeError(f"FFmpeg exited with code {rc}: {stderr_bytes.decode('utf-8', errors='replace')}")
    finally:
        gl.release()

    wall_s = time.perf_counter() - t_wall0
    size_mb = output_path.stat().st_size / (1024.0 * 1024.0)
    print(f"[cobalt-paper-pop] Done -> {output_path} ({size_mb:.2f} MB in {wall_s:.2f}s)")
    return {
        "output": str(output_path),
        "frames": total_frames,
        "duration_s": round(exact_dur, 4),
        "wall_time_s": round(wall_s, 2),
        "size_mb": round(size_mb, 2),
        "subframes": subframes,
    }


def main():
    parser = argparse.ArgumentParser(description="Cobalt Paper-Pop & Polaroid Preset GPU Renderer (Gainmotion Skill #07)")
    parser.add_argument("--manifest", required=True, help="Path to JSON preset manifest")
    parser.add_argument("--output", help="Path to output MP4 file")
    parser.add_argument("--previews", help="Optional directory to save preview still frames")
    parser.add_argument("--previews-only", action="store_true", help="Only render preview stills, skip MP4")
    parser.add_argument("--preview-times", help="Optional comma-separated preview timestamps in seconds")
    parser.add_argument("--subframes", type=int, default=6, help="Temporal shutter subframes per frame (default: 6; use 12 for ultra-smooth whip-pans)")
    parser.add_argument("--shutter", type=float, default=210.0, help="Shutter angle in degrees (default: 210)")
    parser.add_argument("--crf", type=int, default=16, help="x264 CRF quality (default: 16)")
    parser.add_argument("--preset", default="medium", help="x264 preset (default: medium)")
    args = parser.parse_args()

    manifest_path = Path(args.manifest).resolve()
    if not manifest_path.is_file():
        print(f"ERROR: Manifest not found: {manifest_path}", file=sys.stderr)
        sys.exit(1)

    if args.previews_only:
        if not args.previews:
            print("ERROR: --previews <dir> is required with --previews-only", file=sys.stderr)
            sys.exit(1)
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        manifest = _resolve_manifest_paths(manifest, manifest_path.parent)
        ts_list = [float(x.strip()) for x in args.preview_times.split(",") if x.strip()] if args.preview_times else None
        saved = render_previews(manifest, Path(args.previews), subframes=args.subframes, timestamps=ts_list)
        print(f"[cobalt-paper-pop] Saved {len(saved)} preview stills to {args.previews}")
        return

    if not args.output:
        print("ERROR: --output <out.mp4> is required unless --previews-only is set", file=sys.stderr)
        sys.exit(1)

    render_video(
        manifest_path=manifest_path,
        output_path=Path(args.output).resolve(),
        subframes=args.subframes,
        shutter_angle=args.shutter,
        crf=args.crf,
        preset=args.preset,
        previews_dir=Path(args.previews).resolve() if args.previews else None,
    )


if __name__ == "__main__":
    main()
