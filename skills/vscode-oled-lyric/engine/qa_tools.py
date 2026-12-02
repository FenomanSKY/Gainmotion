# [Modified by Gemini - 2026-12-03] Visual QA contact sheet (2 fps), Pillow-labeled micro-strips (10 fps), and FULL+CENTER smoothness metrics
"""Visual & motion-smoothness QA utility for Gainmotion Skill #02 (vscode-oled-lyric)."""
from __future__ import annotations

import argparse
import json
import math
import os
import subprocess
from pathlib import Path
from typing import List, Tuple

import numpy as np
from PIL import Image, ImageDraw, ImageFont

FONT_CANDIDATES = [
    r"C:\Windows\Fonts\CascadiaMono.ttf",
    r"C:\Windows\Fonts\consola.ttf",
    "/System/Library/Fonts/Menlo.ttc",
    "/System/Library/Fonts/Monaco.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationMono-Regular.ttf",
]


def get_font(size: int) -> ImageFont.FreeTypeFont:
    for fp in FONT_CANDIDATES:
        if os.path.exists(fp):
            try:
                return ImageFont.truetype(fp, size)
            except Exception:
                pass
    return ImageFont.load_default()


def make_sheet(
    video_path: str,
    out_path: str,
    ranges: List[Tuple[float, float]],
    fps: float,
    cols: int,
    thumb_w: int = 240,
) -> None:
    """Build labeled contact sheet from one or more (start_s, end_s) ranges."""
    probe = subprocess.run(
        [
            "ffprobe",
            "-v",
            "error",
            "-select_streams",
            "v:0",
            "-show_entries",
            "stream=width,height",
            "-of",
            "csv=p=0",
            video_path,
        ],
        capture_output=True,
        text=True,
        check=True,
    )
    w, h = map(int, probe.stdout.strip().split(","))
    thumb_h = int(round(thumb_w * h / w))
    thumb_h += thumb_h % 2

    font = get_font(18)
    imgs: List[Image.Image] = []
    for start_s, end_s in ranges:
        dur = max(0.05, end_s - start_s)
        cmd = [
            "ffmpeg",
            "-v",
            "error",
            "-ss",
            f"{start_s:.4f}",
            "-t",
            f"{dur:.4f}",
            "-i",
            video_path,
            "-vf",
            f"fps={fps},scale={thumb_w}:{thumb_h}:flags=lanczos",
            "-f",
            "rawvideo",
            "-pix_fmt",
            "rgb24",
            "-",
        ]
        proc = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=True)
        raw = proc.stdout
        fb = thumb_w * thumb_h * 3
        n = len(raw) // fb
        arr = np.frombuffer(raw[: n * fb], dtype=np.uint8).reshape(n, thumb_h, thumb_w, 3)
        for i in range(n):
            ts = start_s + i / fps
            pil = Image.fromarray(arr[i])
            draw = ImageDraw.Draw(pil)
            draw.rectangle([0, 0, thumb_w, 24], fill=(0, 0, 0))
            draw.text((6, 2), f"{ts:05.2f}s", fill=(120, 232, 255), font=font)
            imgs.append(pil)

    if not imgs:
        raise RuntimeError(f"No frames decoded for {video_path} {ranges}")

    rows = math.ceil(len(imgs) / cols)
    sheet = Image.new("RGB", (cols * thumb_w, rows * thumb_h), (8, 10, 14))
    for i, im in enumerate(imgs):
        r, c = divmod(i, cols)
        sheet.paste(im, (c * thumb_w, r * thumb_h))
    Path(out_path).resolve().parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out_path, quality=92)
    print(f"Saved {out_path}: {len(imgs)} tiles ({cols}x{rows}), {sheet.size}")


def measure_motion(video_path: str, fps: float, center_ratio: float = 0.5, static_thr: float = 0.15) -> dict:
    """Measure FULL and CENTER (50%x50%) mean_diff, near_static %, and mean_jerk at exact sampling FPS."""
    grid = 160
    cmd = [
        "ffmpeg",
        "-v",
        "error",
        "-i",
        video_path,
        "-vf",
        f"fps={fps},scale={grid}:{grid}:flags=area",
        "-f",
        "rawvideo",
        "-pix_fmt",
        "gray",
        "-",
    ]
    proc = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=True)
    raw = proc.stdout
    fb = grid * grid
    n = len(raw) // fb
    frames = np.frombuffer(raw[: n * fb], dtype=np.uint8).reshape(n, grid, grid).astype(np.float32)

    def _stats(arr: np.ndarray) -> dict:
        diffs = np.mean(np.abs(np.diff(arr, axis=0)), axis=(1, 2))
        jerk = np.mean(np.abs(np.diff(diffs))) if len(diffs) > 1 else 0.0
        near_static = float(np.mean(diffs < static_thr) * 100.0) if len(diffs) else 100.0
        return {
            "mean_diff": round(float(np.mean(diffs)), 3),
            "near_static_pct": round(near_static, 2),
            "mean_jerk": round(float(jerk), 3),
        }

    m = int(round(grid * (1.0 - center_ratio) * 0.5))
    center = frames[:, m : grid - m, m : grid - m]
    return {
        "sampling_fps": fps,
        "frames_sampled": n,
        "full": _stats(frames),
        "center_50pct": _stats(center),
    }


def parse_ranges(spec: str, max_dur: float) -> List[Tuple[float, float]]:
    out: List[Tuple[float, float]] = []
    for part in spec.split(";"):
        if not part.strip():
            continue
        s, e = map(float, part.strip().split(","))
        out.append((max(0.0, s), min(max_dur, e)))
    return out


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate QA visual sheets, 10 fps micro-strips, and motion metrics")
    parser.add_argument("video", help="Input MP4 video")
    parser.add_argument("--outdir", "--out-dir", dest="outdir", required=True, help="Output directory for QA artifacts")
    parser.add_argument("--intro", default="0.0,3.2", help="Intro strip start,end")
    parser.add_argument("--transition", default="14.0,15.6;17.2,18.8", help="Transition/IntelliSense strip ranges")
    parser.add_argument("--climax", default="20.0,22.0;39.2,40.95", help="Pull-back & Terminal outro strip ranges")
    args = parser.parse_args()

    out_dir = Path(args.outdir).resolve()
    out_dir.mkdir(parents=True, exist_ok=True)

    probe = subprocess.run(
        [
            "ffprobe",
            "-v",
            "error",
            "-show_entries",
            "format=duration",
            "-of",
            "default=noprint_wrappers=1:nokey=1",
            args.video,
        ],
        capture_output=True,
        text=True,
        check=True,
    )
    dur = float(probe.stdout.strip())

    make_sheet(args.video, str(out_dir / "qa_sheet_2fps.jpg"), [(0.0, dur)], fps=2.0, cols=9, thumb_w=240)
    make_sheet(args.video, str(out_dir / "qa_strip_10fps_intro.jpg"), parse_ranges(args.intro, dur), fps=10.0, cols=8, thumb_w=240)
    make_sheet(args.video, str(out_dir / "qa_strip_10fps_transition.jpg"), parse_ranges(args.transition, dur), fps=10.0, cols=8, thumb_w=240)
    make_sheet(args.video, str(out_dir / "qa_strip_10fps_climax.jpg"), parse_ranges(args.climax, dur), fps=10.0, cols=8, thumb_w=240)

    metrics = {
        "video": str(Path(args.video).resolve()),
        "duration_sec": round(dur, 3),
        "metrics_10fps": measure_motion(args.video, fps=10.0),
        "metrics_30fps": measure_motion(args.video, fps=30.0),
    }
    (out_dir / "motion_metrics.json").write_text(json.dumps(metrics, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(metrics, indent=2))


if __name__ == "__main__":
    main()
