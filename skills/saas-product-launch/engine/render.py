# [Modified by Gemini - 2026-12-05] Portable CLI renderer for Gainmotion Skill #08 (saas-product-launch: OpenGL 3.3 + 4x MSAA + Adaptive 12x Tent Shutter + BT.709 FFmpeg)
from __future__ import annotations

import argparse
import subprocess
import sys
import time
from pathlib import Path

_HERE = str(Path(__file__).resolve().parent)
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)

from PIL import Image

from renderer_gl import GLStudioRenderer
from scenes import SceneDirector
from schema import load_manifest


DEFAULT_PREVIEW_STAMPS: list[tuple[str, float]] = [
    ("01_s1_opening", 0.45),
    ("02_s2_radar", 0.90),
    ("03_s2_iris", 1.13),
    ("04_s2_map_everywhere", 1.73),
    ("05_s3_icon1", 2.80),
    ("06_s3_trail_pan", 3.45),
    ("07_s3_icon3", 4.98),
    ("08_s4_tabs_grid", 5.80),
    ("09_s5_slows_zoom", 8.45),
    ("10_s6_dark_crt", 9.60),
    ("11_s7_phone_orbit", 11.70),
    ("12_s8_cards_pullback", 15.85),
    ("13_s9_lockup", 18.20),
]


def _tent_weights(n: int) -> list[tuple[float, float]]:
    """Return n (offset_in_[-0.5, 0.5], normalized_tent_weight) pairs for silky shutter accumulation."""
    if n <= 1:
        return [(0.0, 1.0)]
    raw: list[tuple[float, float]] = []
    wsum = 0.0
    for i in range(n):
        u = (i + 0.5) / float(n)
        off = u - 0.5
        w = 1.0 - abs(2.0 * off) * 0.72
        raw.append((off, w))
        wsum += w
    return [(off, w / wsum) for off, w in raw]


def _render_frame_rgb(
    gl: GLStudioRenderer,
    director: SceneDirector,
    t_center: float,
    frame_idx: int,
    fps: float,
    max_subframes: int,
) -> bytes:
    nsub = director.subframe_count(t_center, max_subframes=max_subframes)
    span = director.shutter_span_s(t_center, fps)
    radial = director.radial_blur_amount(t_center)
    samples = _tent_weights(nsub)

    gl.begin_accum()
    for off, weight in samples:
        ts = max(0.0, t_center + off * span)
        gl.begin_subframe()
        director.render_subframe(ts)
        gl.end_subframe_and_accumulate(weight=weight, radial_blur=radial)
    return gl.resolve_to_rgb24(frame_idx)


def _save_preview_stills(
    gl: GLStudioRenderer,
    director: SceneDirector,
    preview_dir: Path,
    fps: float,
    duration_s: float,
    max_subframes: int,
    preview_times: list[float] | None = None,
) -> list[Path]:
    preview_dir.mkdir(parents=True, exist_ok=True)
    if preview_times:
        stamps = [(f"preview_{i + 1:02d}", float(ts)) for i, ts in enumerate(preview_times)]
    else:
        stamps = DEFAULT_PREVIEW_STAMPS

    saved: list[Path] = []
    for name, ts in stamps:
        t_clamped = min(max(0.0, ts), max(0.0, duration_s - 1.0 / fps))
        fidx = int(round(t_clamped * fps))
        rgb = _render_frame_rgb(gl, director, t_clamped, fidx, fps, max_subframes=max_subframes)
        img = Image.frombytes("RGB", (gl.width, gl.height), rgb)
        out_png = preview_dir / f"{name}_t{t_clamped:05.2f}.png"
        img.save(out_png)
        saved.append(out_png)
    print(f"[saas-launch] Saved {len(saved)} hero preview stills -> {preview_dir}", flush=True)
    return saved


def render_video(
    manifest_path: str | Path,
    output_path: str | Path | None = None,
    previews_dir: str | Path | None = None,
    previews_only: bool = False,
    preview_times: list[float] | None = None,
    subframes: int = 12,
    crf: int = 16,
    preset: str = "medium",
) -> Path | None:
    t0_wall = time.perf_counter()
    manifest = load_manifest(manifest_path)
    meta = manifest["meta"]

    width = int(meta["width"])
    height = int(meta["height"])
    fps = int(meta["fps"])
    duration_s = float(meta["duration_s"])
    audio_raw = meta.get("audio_path_resolved") or meta.get("audio_path") or ""
    audio_path = Path(audio_raw) if audio_raw else None
    total_frames = int(round(duration_s * fps))
    exact_dur_s = total_frames / float(fps)

    gl = GLStudioRenderer(width=width, height=height, msaa_samples=4)
    try:
        director = SceneDirector(manifest, gl)
        t_bake = time.perf_counter() - t0_wall
        print(
            f"[saas-launch] Ready ({meta['id']} | {width}x{height} @ {fps}fps | {total_frames}f = {exact_dur_s:.4f}s | bake {t_bake:.2f}s)",
            flush=True,
        )

        if previews_dir is not None:
            _save_preview_stills(
                gl,
                director,
                Path(previews_dir),
                float(fps),
                exact_dur_s,
                max_subframes=subframes,
                preview_times=preview_times,
            )
            if previews_only:
                return None

        if output_path is None:
            raise ValueError("--output is required unless --previews-only is set")

        if audio_path is None or not audio_path.exists():
            raise FileNotFoundError(
                f"Audio file not found: {audio_path}. Set meta.audio_path to a valid WAV/MP3/AAC file (relative to manifest or absolute)."
            )

        out_p = Path(output_path)
        out_p.parent.mkdir(parents=True, exist_ok=True)

        cmd = [
            "ffmpeg",
            "-y",
            "-hide_banner",
            "-loglevel",
            "error",
            "-f",
            "rawvideo",
            "-vcodec",
            "rawvideo",
            "-pix_fmt",
            "rgb24",
            "-s",
            f"{width}x{height}",
            "-r",
            f"{fps}/1",
            "-i",
            "pipe:0",
            "-i",
            str(audio_path),
            "-map",
            "0:v:0",
            "-map",
            "1:a:0",
            "-c:v",
            "libx264",
            "-profile:v",
            "high",
            "-level:v",
            "4.2",
            "-preset",
            str(preset),
            "-crf",
            str(crf),
            "-pix_fmt",
            "yuv420p",
            "-r",
            f"{fps}/1",
            "-fps_mode",
            "cfr",
            "-vf",
            "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p",
            "-color_range",
            "tv",
            "-colorspace",
            "bt709",
            "-color_primaries",
            "bt709",
            "-color_trc",
            "bt709",
            "-x264-params",
            "colorprim=bt709:transfer=bt709:colormatrix=bt709:range=tv",
            "-c:a",
            "aac",
            "-b:a",
            "192k",
            "-ar",
            "44100",
            "-ac",
            "2",
            "-af",
            f"apad,atrim=0:{exact_dur_s:.6f},asetpts=PTS-STARTPTS",
            "-t",
            f"{exact_dur_s:.6f}",
            "-movflags",
            "+faststart",
            str(out_p),
        ]

        proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stderr=subprocess.PIPE)
        assert proc.stdin is not None
        pipe_err: Exception | None = None
        try:
            for fidx in range(total_frames):
                t_center = fidx / float(fps)
                rgb_bytes = _render_frame_rgb(gl, director, t_center, fidx, float(fps), max_subframes=subframes)
                try:
                    proc.stdin.write(rgb_bytes)
                except OSError as exc:
                    pipe_err = exc
                    break
                if (fidx + 1) % 240 == 0 or fidx == total_frames - 1:
                    elapsed = time.perf_counter() - t0_wall
                    print(
                        f"  frame {fidx + 1:4d}/{total_frames} ({100.0 * (fidx + 1) / total_frames:5.1f}%) | {elapsed:5.1f}s",
                        flush=True,
                    )
        finally:
            try:
                proc.stdin.close()
            except Exception:
                pass

        stderr_out = proc.stderr.read().decode("utf-8", errors="replace") if proc.stderr else ""
        rc = proc.wait()
        if rc != 0 or pipe_err is not None:
            raise RuntimeError(f"FFmpeg failed (rc={rc}, pipe_err={pipe_err}):\n{stderr_out}")

        total_wall = time.perf_counter() - t0_wall
        print(f"[saas-launch] Done -> {out_p} ({total_wall:.1f}s total)", flush=True)
        return out_p
    finally:
        gl.release()


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Gainmotion Skill #08 — SaaS Product Launch OpenGL 3.3 GPU Renderer")
    parser.add_argument("--manifest", required=True, help="Path to JSON manifest file")
    parser.add_argument("--output", default=None, help="Output MP4 path (1920x1080 60fps BT.709)")
    parser.add_argument("--previews", default=None, help="Optional directory to save hero PNG stills")
    parser.add_argument("--previews-only", action="store_true", help="Render only hero preview stills")
    parser.add_argument(
        "--preview-times",
        default=None,
        help="Optional comma-separated preview timestamps in seconds (e.g. 0.45,1.13,5.80,11.70,18.20)",
    )
    parser.add_argument("--subframes", type=int, default=12, help="Max adaptive temporal shutter subframes (default 12)")
    parser.add_argument("--crf", type=int, default=16, help="x264 CRF quality (default 16)")
    parser.add_argument("--preset", default="medium", help="x264 speed preset (default medium)")
    args = parser.parse_args(argv)

    ptimes = [float(x.strip()) for x in args.preview_times.split(",") if x.strip()] if args.preview_times else None
    render_video(
        manifest_path=args.manifest,
        output_path=args.output,
        previews_dir=args.previews,
        previews_only=args.previews_only,
        preview_times=ptimes,
        subframes=args.subframes,
        crf=args.crf,
        preset=args.preset,
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
