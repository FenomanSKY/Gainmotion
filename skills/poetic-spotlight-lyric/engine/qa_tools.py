# [Modified by Gemini - 2026-12-02] Added bestpart 10 fps strip, ffprobe summary, and 10 fps / 30 fps FULL + CENTER motion smoothness metrics (near_static, mean_diff, mean_jerk).
# [Modified by Gemini - 2026-12-02] Visual QA contact sheet (2 fps), Pillow-labeled micro-strip (10 fps), and ffprobe utility.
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


def _compute_motion_stats(frames: np.ndarray, thresh: float = 0.15):
    diffs = np.mean(np.abs(frames[1:] - frames[:-1]), axis=(1, 2))
    near_static = float(np.mean(diffs < thresh) * 100.0)
    jerk = float(np.mean(np.abs(np.diff(diffs, n=2)))) if len(diffs) > 2 else 0.0
    return {
        "mean_diff": round(float(np.mean(diffs)), 4),
        "near_static_pct": round(near_static, 2),
        "mean_jerk": round(jerk, 4),
    }


def measure_motion_metrics(video_path: str, sample_fps: float = 10.0, center_ratio: float = 0.5, thresh: float = 0.15):
    size = 160
    vf = f"fps={sample_fps},scale={size}:{size},format=gray"
    proc = subprocess.run(
        ["ffmpeg", "-v", "error", "-i", video_path, "-vf", vf, "-f", "rawvideo", "-"],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        check=True,
    )
    frames = np.frombuffer(proc.stdout, dtype=np.uint8).reshape(-1, size, size).astype(np.float32)
    full = _compute_motion_stats(frames, thresh)
    margin = int(size * (1.0 - center_ratio) / 2.0)
    ctr_frames = frames[:, margin : size - margin, margin : size - margin]
    center = _compute_motion_stats(ctr_frames, thresh)
    print(
        f"[{os.path.basename(video_path)}] sample_fps={sample_fps:g} | frames={len(frames)} | thresh={thresh}\n"
        f"  FULL FRAME         : mean_diff={full['mean_diff']:.3f}, near_static={full['near_static_pct']:.2f}%, mean_jerk={full['mean_jerk']:.3f}\n"
        f"  CENTER ({int(center_ratio*100)}%x{int(center_ratio*100)}%) : mean_diff={center['mean_diff']:.3f}, near_static={center['near_static_pct']:.2f}%, mean_jerk={center['mean_jerk']:.3f}"
    )
    return {"sample_fps": sample_fps, "frames": int(len(frames)), "full": full, "center": center}


def probe_video(video_path: str) -> dict:
    proc = subprocess.run(
        ["ffprobe", "-v", "error", "-show_format", "-show_streams", "-of", "json", video_path],
        capture_output=True, text=True, check=True,
    )
    data = json.loads(proc.stdout)
    v = next((s for s in data.get("streams", []) if s.get("codec_type") == "video"), {})
    a = next((s for s in data.get("streams", []) if s.get("codec_type") == "audio"), {})
    fmt = data.get("format", {})
    return {
        "width": v.get("width"),
        "height": v.get("height"),
        "r_frame_rate": v.get("r_frame_rate"),
        "avg_frame_rate": v.get("avg_frame_rate"),
        "pix_fmt": v.get("pix_fmt"),
        "color_space": v.get("color_space"),
        "color_transfer": v.get("color_transfer"),
        "color_primaries": v.get("color_primaries"),
        "video_codec": v.get("codec_name"),
        "video_duration": v.get("duration"),
        "audio_codec": a.get("codec_name"),
        "audio_sample_rate": a.get("sample_rate"),
        "audio_channels": a.get("channels"),
        "audio_duration": a.get("duration"),
        "format_duration": fmt.get("duration"),
        "size_bytes": fmt.get("size"),
    }


def main():
    parser = argparse.ArgumentParser(description="Generate QA visual sheets, strips, ffprobe & motion metrics")
    parser.add_argument("video", help="Input MP4 video")
    parser.add_argument("--out-dir", "--outdir", dest="out_dir", required=True, help="Output directory for QA images & metrics")
    parser.add_argument("--intro", default="", help="Optional intro strip start,end")
    parser.add_argument("--transition", default="", help="Optional transition strip start,end[;start,end]")
    parser.add_argument("--climax", default="", help="Optional climax strip start,end")
    parser.add_argument("--bestpart", default="18.5,33.0", help="Best-part 10fps strip start,end (default: 18.5,33.0)")
    args = parser.parse_args()

    os.makedirs(args.out_dir, exist_ok=True)
    probe_info = probe_video(args.video)
    dur = float(probe_info["format_duration"])
    print("FFPROBE:", json.dumps(probe_info, indent=2))

    # 1. Full 2fps contact sheet
    make_sheet(args.video, os.path.join(args.out_dir, "qa_sheet_2fps.jpg"), [(0.0, dur)], fps=2.0, cols=8, thumb_w=240)

    # 2. Best-part 10fps micro-strip (and optional legacy strips)
    if args.bestpart:
        make_sheet(args.video, os.path.join(args.out_dir, "qa_strip_10fps_bestpart.jpg"), parse_ranges(args.bestpart, dur), fps=10.0, cols=10, thumb_w=200)
    if args.intro:
        make_sheet(args.video, os.path.join(args.out_dir, "qa_strip_10fps_intro.jpg"), parse_ranges(args.intro, dur), fps=10.0, cols=8, thumb_w=240)
    if args.transition:
        make_sheet(args.video, os.path.join(args.out_dir, "qa_strip_10fps_transition.jpg"), parse_ranges(args.transition, dur), fps=10.0, cols=8, thumb_w=240)
    if args.climax:
        make_sheet(args.video, os.path.join(args.out_dir, "qa_strip_10fps_climax.jpg"), parse_ranges(args.climax, dur), fps=10.0, cols=8, thumb_w=240)

    # 3. Honest 10fps & 30fps motion metrics (FULL + CENTER 50%x50%)
    m10 = measure_motion_metrics(args.video, sample_fps=10.0, center_ratio=0.5, thresh=0.15)
    m30 = measure_motion_metrics(args.video, sample_fps=30.0, center_ratio=0.5, thresh=0.15)
    metrics_path = os.path.join(args.out_dir, "qa_metrics.json")
    with open(metrics_path, "w", encoding="utf-8") as mf:
        json.dump({"ffprobe": probe_info, "metrics_10fps": m10, "metrics_30fps": m30}, mf, indent=2)
    print(f"Saved metrics: {metrics_path}")


if __name__ == "__main__":
    main()
