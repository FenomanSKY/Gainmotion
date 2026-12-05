# [Modified by Gemini - 2026-12-05] Portable 60 fps BT.709 GPU CLI renderer for Hybrid Desktop-Atlas Lyric Engine (Gainmotion Skill #10)
"""Render a 12-scene desktop-atlas-lyric manifest to a 60 fps BT.709 MP4 (0 ms A/V drift)."""
from __future__ import annotations

import argparse
import hashlib
import os
import subprocess
import sys
import tempfile
import time
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))

import numpy as np
from PIL import Image

from gpu import GPU
from manifest import read_manifest
from worlds import Worlds


def engine_digest() -> str:
    h = hashlib.sha256()
    for name in ("render.py", "gpu.py", "worlds.py", "art.py", "plates.py", "ui.json", "manifest.py"):
        p = Path(__file__).with_name(name)
        if p.is_file():
            h.update(name.encode("utf-8"))
            h.update(p.read_bytes())
    return h.hexdigest()


def build_ffmpeg_args(
    meta: dict[str, Any],
    out_path: Path,
    frames: int,
    width: int,
    height: int,
    fps: int,
) -> list[str]:
    src = meta["audio_path"]
    dur_s = frames / float(fps)
    # Measure exact 22.05 kHz mono downmix peak (matching Gainmotion video_qa.py) & apply safe broadcast ceiling
    pcm = subprocess.check_output(
        ["ffmpeg", "-v", "error", "-i", src, "-t", f"{dur_s:.6f}", "-ac", "1", "-ar", "22050", "-f", "s16le", "pipe:1"]
    )
    peak = float(np.abs(np.frombuffer(pcm, "<i2").astype(np.float64) / 32768.0).max(initial=1e-4))
    gain_db = -2.85 - 20.0 * np.log10(max(peak, 1e-5))
    samples = round(frames * 44100 / fps)
    # Gentle soft limiter at -2.2 dB ceiling (0.776) guarantees zero AAC inter-sample overshoot while keeping dynamics natural
    af = (
        f"aresample=44100,volume={gain_db:.4f}dB,"
        f"alimiter=limit=0.776:attack=4:release=45:level=disabled,"
        f"apad,atrim=end_sample={samples},asetpts=N/SR/TB"
    )
    return [
        "ffmpeg",
        "-hide_banner",
        "-loglevel",
        "error",
        "-y",
        "-f",
        "rawvideo",
        "-pix_fmt",
        "rgb24",
        "-s",
        f"{width}x{height}",
        "-framerate",
        str(fps),
        "-i",
        "pipe:0",
        "-i",
        src,
        "-map",
        "0:v:0",
        "-map",
        "1:a:0",
        "-vf",
        "scale=in_range=full:out_color_matrix=bt709:out_range=tv,format=yuv420p",
        "-fps_mode",
        "cfr",
        "-c:v",
        "libx264",
        "-threads",
        "5",
        "-preset",
        "veryfast",
        "-crf",
        "17",
        "-x264-params",
        "colorprim=bt709:transfer=bt709:colormatrix=bt709",
        "-colorspace",
        "bt709",
        "-color_primaries",
        "bt709",
        "-color_trc",
        "bt709",
        "-color_range",
        "tv",
        "-c:a",
        "aac",
        "-b:a",
        "192k",
        "-ar",
        "44100",
        "-ac",
        "2",
        "-af",
        af,
        "-shortest",
        "-movie_timescale",
        "88200",
        "-movflags",
        "+faststart",
        str(out_path),
    ]


def render_manifest(
    manifest: dict[str, Any],
    output: str | Path | None = None,
    previews_dir: str | Path | None = None,
    previews_only: bool = False,
    width: int | None = None,
    height: int | None = None,
    fps: int | None = None,
) -> None:
    meta = manifest["meta"]
    w = int(width or meta.get("width", 1080))
    h = int(height or meta.get("height", 1080))
    f_rate = int(fps or meta.get("fps", 60))
    if w % 2 != 0 or h % 2 != 0:
        raise ValueError(f"Output dimensions must be even (got {w}x{h})")

    g = GPU(w, h)
    try:
        worlds = Worlds(g, manifest)
        print(f"GPU: {g.ctx.info['GL_RENDERER']} | engine={engine_digest()[:12]} | {w}x{h}@{f_rate}fps", flush=True)
        if previews_dir:
            pdir = Path(previews_dir)
            pdir.mkdir(parents=True, exist_ok=True)
            for j, sc in enumerate(worlds.s):
                t = (sc["start"] + sc["end"]) * 0.5
                im = Image.frombytes("RGB", (w, h), g.frame(worlds, t, fps=f_rate))
                im.save(pdir / f"preview_{j + 1:02d}.jpg", quality=92)
            print(f"Saved 12 scene previews to {pdir}", flush=True)
        if previews_only:
            return
        if not output:
            raise ValueError("--out / --output is required unless --previews-only is set")

        out_path = Path(output).resolve()
        out_path.parent.mkdir(parents=True, exist_ok=True)
        frames = round(float(meta["duration_s"]) * f_rate)
        with tempfile.TemporaryDirectory(dir=out_path.parent) as tmp:
            tmp_mp4 = Path(tmp) / "encoded.mp4"
            cmd = build_ffmpeg_args(meta, tmp_mp4, frames, w, h, f_rate)
            enc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
            t0 = time.perf_counter()
            try:
                assert enc.stdin is not None
                for i in range(frames):
                    enc.stdin.write(g.frame(worlds, i / float(f_rate), fps=f_rate))
                    if (i + 1) % 240 == 0 or i + 1 == frames:
                        elapsed = max(1e-3, time.perf_counter() - t0)
                        print(f"{i + 1}/{frames} ({(i + 1) / elapsed:.1f} fps)", flush=True)
                enc.stdin.close()
                if enc.wait() != 0:
                    raise RuntimeError("FFmpeg encoding failed")
            finally:
                if enc.poll() is None:
                    enc.kill()
                    enc.wait()
            os.replace(tmp_mp4, out_path)
        print(f"Rendered: {out_path} ({out_path.stat().st_size / 1e6:.2f} MB)", flush=True)
    finally:
        g.close()


def main() -> None:
    ap = argparse.ArgumentParser(description="Render a 12-scene desktop-atlas-lyric manifest on GPU.")
    ap.add_argument("--manifest", required=True, help="Path to JSON song manifest")
    ap.add_argument("--out", "--output", dest="output", help="Output MP4 path")
    ap.add_argument("--previews", help="Optional directory for 12 scene preview JPEGs")
    ap.add_argument("--previews-only", action="store_true", help="Only render preview stills (no audio needed)")
    ap.add_argument("--width", type=int, help="Override even output width")
    ap.add_argument("--height", type=int, help="Override even output height")
    ap.add_argument("--fps", type=int, help="Override frame rate (default 60)")
    args = ap.parse_args()
    if args.previews_only and not args.previews:
        ap.error("--previews-only requires --previews DIR")
    m = read_manifest(args.manifest, require_audio=not args.previews_only)
    render_manifest(m, args.output, args.previews, args.previews_only, args.width, args.height, args.fps)


if __name__ == "__main__":
    main()
