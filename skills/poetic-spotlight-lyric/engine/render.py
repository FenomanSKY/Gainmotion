# [Modified by Gemini - 2026-12-03] Multiprocessing 60 fps BT.709 CLI Renderer for Poetic One-Take Cinema Lyric Engine.
"""
Poetic One-Take Cinema Lyric Engine CLI Renderer.

Usage:
  python render.py --song songs/merry_christmas_poetic.json --preview 2.5 8.2 12.6 16.8 21.6 32.0 --out previews
  python render.py --song songs/merry_christmas_poetic.json --out output.mp4 --workers 6
"""
import argparse
import multiprocessing as mp
import os
import subprocess
import sys
import time
from typing import List

import cv2

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

from engine.poetic_renderer import PoeticLyricRenderer
from engine.schema import load_poetic_manifest

_WORKER_RENDERER = None


def _init_worker(manifest_path: str) -> None:
    global _WORKER_RENDERER
    cv2.setNumThreads(1)
    manifest = load_poetic_manifest(manifest_path)
    _WORKER_RENDERER = PoeticLyricRenderer(manifest)


def _render_chunk(frame_indices: List[int]) -> List[bytes]:
    return [_WORKER_RENDERER.render_frame(fi).tobytes() for fi in frame_indices]


def render_previews(manifest_path: str, out_dir: str, times: List[float]) -> List[str]:
    os.makedirs(out_dir, exist_ok=True)
    manifest = load_poetic_manifest(manifest_path)
    renderer = PoeticLyricRenderer(manifest)
    t0 = time.perf_counter()
    saved: List[str] = []
    for ts in times:
        fi = max(0, min(int(round(manifest.duration * manifest.fps)) - 1, int(round(ts * manifest.fps))))
        rgb = renderer.render_frame(fi)
        bgr = cv2.cvtColor(rgb, cv2.COLOR_RGB2BGR)
        p = os.path.join(out_dir, f"preview_{ts:05.2f}s_f{fi:04d}.png")
        cv2.imwrite(p, bgr)
        saved.append(p)
        print(f"Saved preview: {p}", flush=True)
    print(f"Rendered {len(times)} previews in {time.perf_counter() - t0:.2f}s", flush=True)
    return saved


def render_video(
    manifest_path: str,
    out_mp4: str,
    workers: int = 6,
    crf: int = 16,
    preset: str = "medium",
    chunk_size: int = 10,
) -> dict:
    manifest = load_poetic_manifest(manifest_path)
    out_mp4 = os.path.abspath(out_mp4)
    os.makedirs(os.path.dirname(out_mp4), exist_ok=True)

    W, H, FPS = manifest.width, manifest.height, manifest.fps
    total_frames = int(round(manifest.duration * FPS))
    print(
        f"[Poetic One-Take Engine] '{manifest.title}' ({manifest.artist}) | "
        f"{W}x{H} @ {FPS}fps | {total_frames} frames ({manifest.duration:.2f}s) | workers={workers}",
        flush=True,
    )

    tmp_video = out_mp4 + ".video_only.mp4"
    ffmpeg_vid_cmd = [
        "ffmpeg", "-y", "-v", "error",
        "-f", "rawvideo",
        "-pix_fmt", "rgb24",
        "-s", f"{W}x{H}",
        "-r", str(FPS),
        "-i", "-",
        "-c:v", "libx264",
        "-preset", preset,
        "-crf", str(crf),
        "-pix_fmt", "yuv420p",
        "-color_range", "tv",
        "-colorspace", "bt709",
        "-color_primaries", "bt709",
        "-color_trc", "bt709",
        "-x264-params", "colorprim=bt709:transfer=bt709:colormatrix=bt709:fullrange=off",
        "-movflags", "+faststart",
        tmp_video,
    ]

    t0 = time.perf_counter()
    proc = subprocess.Popen(ffmpeg_vid_cmd, stdin=subprocess.PIPE, stderr=subprocess.PIPE)
    assert proc.stdin is not None

    chunks: List[List[int]] = [
        list(range(start, min(total_frames, start + chunk_size)))
        for start in range(0, total_frames, chunk_size)
    ]

    rendered = 0
    try:
        if workers <= 1:
            renderer = PoeticLyricRenderer(manifest)
            for ch in chunks:
                for fi in ch:
                    proc.stdin.write(renderer.render_frame(fi).tobytes())
                    rendered += 1
                if rendered % 180 < chunk_size or rendered == total_frames:
                    el = time.perf_counter() - t0
                    print(f"  Progress: {rendered}/{total_frames} ({100.0 * rendered / total_frames:.1f}%) | {rendered / max(0.1, el):.1f} fps", flush=True)
        else:
            ctx = mp.get_context("spawn")
            with ctx.Pool(processes=workers, initializer=_init_worker, initargs=(os.path.abspath(manifest_path),)) as pool:
                for frame_bytes_list in pool.imap(_render_chunk, chunks, chunksize=1):
                    for fb in frame_bytes_list:
                        proc.stdin.write(fb)
                        rendered += 1
                    if rendered % 180 < chunk_size or rendered == total_frames:
                        el = time.perf_counter() - t0
                        print(f"  Progress: {rendered}/{total_frames} ({100.0 * rendered / total_frames:.1f}%) | {rendered / max(0.1, el):.1f} fps", flush=True)
    finally:
        proc.stdin.close()
        stderr_data = proc.stderr.read().decode("utf-8", errors="replace") if proc.stderr else ""
        rc = proc.wait()
        if rc != 0:
            raise RuntimeError(f"FFmpeg video encode failed (rc={rc}): {stderr_data}")

    vid_elapsed = time.perf_counter() - t0
    print(f"Video encode complete in {vid_elapsed:.2f}s ({total_frames / max(0.1, vid_elapsed):.1f} fps). Muxing audio...", flush=True)

    if manifest.audio_path and os.path.isfile(manifest.audio_path):
        # AAC 192k 44.1kHz stereo + safe peak limiter (<= -1.2 dB headroom, zero clipping, 100% social compatible)
        gain_part = f"volume={manifest.audio_gain_db:.2f}dB," if abs(manifest.audio_gain_db) > 0.01 else ""
        af_chain = f"{gain_part}alimiter=limit=0.76:attack=2:release=40:level=disabled"
        ffmpeg_mux_cmd = [
            "ffmpeg", "-y", "-v", "error",
            "-i", tmp_video,
            "-i", manifest.audio_path,
            "-map", "0:v:0",
            "-map", "1:a:0",
            "-c:v", "copy",
            "-c:a", "aac",
            "-b:a", "192k",
            "-ar", "44100",
            "-ac", "2",
            "-af", af_chain,
            "-t", f"{manifest.duration:.6f}",
            "-movflags", "+faststart",
            out_mp4,
        ]
        res = subprocess.run(ffmpeg_mux_cmd, capture_output=True, text=True)
        if res.returncode != 0:
            raise RuntimeError(f"FFmpeg audio mux failed: {res.stderr}")
        if os.path.exists(tmp_video):
            os.remove(tmp_video)
    else:
        os.replace(tmp_video, out_mp4)

    total_elapsed = time.perf_counter() - t0
    size_mb = os.path.getsize(out_mp4) / (1024 * 1024)
    print(f"DONE -> {out_mp4} ({size_mb:.2f} MB) in {total_elapsed:.2f}s", flush=True)
    return {
        "output": out_mp4,
        "frames": total_frames,
        "duration_s": manifest.duration,
        "size_mb": round(size_mb, 2),
        "elapsed_s": round(total_elapsed, 2),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Poetic One-Take Cinema Lyric Engine CLI")
    parser.add_argument("--song", required=True, help="Path to poetic song manifest JSON")
    parser.add_argument("--out", help="Output MP4 path (or preview directory when using --preview)")
    parser.add_argument("--workers", type=int, default=6, help="Number of worker processes (default: 6)")
    parser.add_argument("--crf", type=int, default=16)
    parser.add_argument("--preset", default="medium")
    parser.add_argument("--preview", nargs="+", type=float, help="Timestamps in seconds to render preview PNG stills")
    parser.add_argument("--preview-dir", help="Output directory for preview PNG stills")
    parser.add_argument("--preview-times", help="Comma-separated timestamps in seconds")
    args = parser.parse_args()

    if args.preview:
        out_dir = args.out or args.preview_dir or "./tmp_previews"
        render_previews(args.song, out_dir, list(args.preview))
    elif args.preview_dir and args.preview_times:
        times = [float(x.strip()) for x in args.preview_times.split(",") if x.strip()]
        render_previews(args.song, args.preview_dir, times)
    else:
        if not args.out:
            parser.error("--out is required unless --preview is specified")
        render_video(
            manifest_path=args.song,
            out_mp4=args.out,
            workers=args.workers,
            crf=args.crf,
            preset=args.preset,
        )


if __name__ == "__main__":
    main()
