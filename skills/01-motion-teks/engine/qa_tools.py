# [Diubah oleh Gemini - 2026-12-02] Utilitas QA visual (contact sheet 2fps, micro-strip 10fps berlabel timestamp via Pillow, & ffprobe).
"""Visual QA contact sheet and micro-strip generator (Windows-safe Pillow timestamp labels)."""
import argparse
import json
import math
import os
import subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont

FONT_CANDIDATES = [
    r"C:\Windows\Fonts\CascadiaMono.ttf",
    r"C:\Windows\Fonts\consola.ttf",
    "/System/Library/Fonts/Menlo.ttc",
    "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf",
]


def get_font(size: int):
    for fp in FONT_CANDIDATES:
        if os.path.exists(fp):
            try:
                return ImageFont.truetype(fp, size)
            except Exception:
                pass
    return ImageFont.load_default()


def make_sheet(video_path: str, out_path: str, ranges, fps: float, cols: int, thumb_w: int = 240):
    """Build labeled contact sheet from one or more (start_s, end_s) ranges."""
    if isinstance(ranges, tuple):
        ranges = [ranges]
    probe = subprocess.run(
        ["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height", "-of", "csv=p=0", video_path],
        capture_output=True, text=True, check=True,
    )
    w, h = map(int, probe.stdout.strip().split(","))
    thumb_h = int(round(thumb_w * h / w))
    thumb_h += thumb_h % 2

    font = get_font(18)
    imgs = []
    for start_s, end_s in ranges:
        dur = max(0.05, end_s - start_s)
        cmd = [
            "ffmpeg", "-v", "error",
            "-ss", f"{start_s:.4f}",
            "-t", f"{dur:.4f}",
            "-i", video_path,
            "-vf", f"fps={fps},scale={thumb_w}:{thumb_h}:flags=lanczos",
            "-f", "rawvideo", "-pix_fmt", "rgb24", "-",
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
            draw.text((6, 2), f"{ts:05.2f}s", fill=(255, 220, 100), font=font)
            imgs.append(pil)

    if not imgs:
        raise RuntimeError(f"No frames decoded for {video_path} {ranges}")

    rows = math.ceil(len(imgs) / cols)
    sheet = Image.new("RGB", (cols * thumb_w, rows * thumb_h), (12, 12, 16))
    for i, im in enumerate(imgs):
        r, c = divmod(i, cols)
        sheet.paste(im, (c * thumb_w, r * thumb_h))
    os.makedirs(os.path.dirname(os.path.abspath(out_path)), exist_ok=True)
    sheet.save(out_path, quality=92)
    print(f"Saved {out_path}: {len(imgs)} tiles ({cols}x{rows}), {sheet.size}")


def parse_ranges(spec: str, max_dur: float):
    out = []
    for part in spec.split(";"):
        s, e = map(float, part.strip().split(","))
        out.append((max(0.0, s), min(max_dur, e)))
    return out


def main():
    parser = argparse.ArgumentParser(description="Generate QA visual sheets & strips")
    parser.add_argument("video", help="Input MP4 video")
    parser.add_argument("--out-dir", required=True, help="Output directory for QA images")
    parser.add_argument("--intro", default="0.0,4.0", help="Intro strip start,end")
    parser.add_argument("--transition", default="4.4,6.4;11.6,13.6", help="Transition+autocomplete/reflection strip start,end[;start,end]")
    parser.add_argument("--climax", default="21.5,29.0", help="Climax+outro strip start,end")
    args = parser.parse_args()

    probe = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", args.video],
        capture_output=True, text=True, check=True,
    )
    dur = float(probe.stdout.strip())

    # 1. Full 2fps contact sheet
    make_sheet(args.video, os.path.join(args.out_dir, "qa_sheet_2fps.jpg"), [(0.0, dur)], fps=2.0, cols=8, thumb_w=240)

    # 2. 10fps micro-strips
    make_sheet(args.video, os.path.join(args.out_dir, "qa_strip_10fps_intro.jpg"), parse_ranges(args.intro, dur), fps=10.0, cols=8, thumb_w=240)
    make_sheet(args.video, os.path.join(args.out_dir, "qa_strip_10fps_transition.jpg"), parse_ranges(args.transition, dur), fps=10.0, cols=8, thumb_w=240)
    make_sheet(args.video, os.path.join(args.out_dir, "qa_strip_10fps_climax.jpg"), parse_ranges(args.climax, dur), fps=10.0, cols=8, thumb_w=240)


if __name__ == "__main__":
    main()
