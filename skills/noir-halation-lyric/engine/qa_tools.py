"""[Modified by Gemini - 2026-12-06] Portable QA audit, hero grid, 2 fps sheet & 10 fps hybrid 2D/3D strips for Gainmotion Skill #11 (noir-halation-lyric v2)."""
import argparse
from fractions import Fraction
import json
import math
from pathlib import Path
import subprocess
import sys

import cv2
import numpy as np
from PIL import Image, ImageDraw

_HERE = str(Path(__file__).resolve().parent)
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)


def default_video_qa() -> Path | None:
    here = Path(__file__).resolve()
    for parent in here.parents:
        cand = parent / "shared" / "tools" / "video_qa.py"
        if cand.is_file():
            return cand
    return None


def probe(path: Path) -> dict:
    info = json.loads(subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", str(path)],
        text=True,
    ))
    v = next(s for s in info["streams"] if s["codec_type"] == "video")
    a = next(s for s in info["streams"] if s["codec_type"] == "audio")

    def duration(s):
        return Fraction(s["duration_ts"]) * Fraction(s["time_base"])

    pcm = subprocess.check_output(["ffmpeg", "-v", "error", "-i", str(path), "-map", "0:a:0", "-f", "f32le", "-"])
    peak = float(20 * np.log10(max(1e-9, float(np.max(np.abs(np.frombuffer(pcm, "<f4")))))))
    return {
        "width": int(v["width"]),
        "height": int(v["height"]),
        "fps": v["avg_frame_rate"],
        "r_frame_rate": v["r_frame_rate"],
        "video_codec": v["codec_name"],
        "pixel_format": v["pix_fmt"],
        "colors": [v.get(k) for k in ("color_space", "color_transfer", "color_primaries")],
        "color_range": v.get("color_range", "unknown"),
        "frames": int(v["nb_frames"]),
        "video_duration_s": round(float(duration(v)), 6),
        "audio_duration_s": round(float(duration(a)), 6),
        "drift_ms": round(float(abs(duration(v) - duration(a)) * 1000.0), 3),
        "audio_codec": a["codec_name"],
        "sample_rate": int(a["sample_rate"]),
        "channels": int(a["channels"]),
        "audio_average_bps": int(a.get("bit_rate", 0)),
        "audio_peak_db": round(peak, 3),
        "size_mb": round(path.stat().st_size / (1024 * 1024), 2),
    }


def measure(path: Path) -> dict:
    cap = cv2.VideoCapture(str(path))
    if not cap.isOpened():
        raise ValueError(f"Cannot open {path}")
    fps = cap.get(cv2.CAP_PROP_FPS) or 60.0
    lumas, flows, flows98, diffs, diffs10 = [], [], [], [], []
    prev30 = prev10 = None
    index = sample = 0
    step10 = max(1, round(fps / 10.0))
    try:
        while cap.grab():
            take30 = (index == round(sample * fps / 30.0))
            take10 = (index % step10 == 0)
            if not (take30 or take10):
                index += 1
                continue
            ok, bgr = cap.retrieve()
            if not ok:
                raise IOError(f"Unreadable frame {index}")
            gray = cv2.cvtColor(cv2.resize(bgr, (320, 240), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2GRAY)
            if take30:
                lumas.append(float(gray.mean()))
                if prev30 is not None:
                    flow = cv2.calcOpticalFlowFarneback(prev30, gray, None, 0.5, 3, 15, 3, 5, 1.2, 0)
                    mag = np.hypot(flow[:, :, 0], flow[:, :, 1])
                    flows.append(float(np.percentile(mag, 90)))
                    flows98.append(float(np.percentile(mag, 98)))
                    diffs.append(float(np.abs(gray.astype(np.float32) - prev30.astype(np.float32)).mean()))
                prev30 = gray
                sample += 1
            if take10:
                if prev10 is not None:
                    diffs10.append(float(np.abs(gray.astype(np.float32) - prev10.astype(np.float32)).mean()))
                prev10 = gray
            index += 1
    finally:
        cap.release()
    if len(flows) < 2:
        raise ValueError("At least three 30 Hz samples required for jerk")
    l, f, f98, d = map(np.array, (lumas, flows, flows98, diffs))
    d10 = np.array(diffs10) if diffs10 else np.array([1.0])
    return {
        "frames_30fps": int(len(l)),
        "mean_luma": round(float(l.mean()), 2),
        "p95_luma": round(float(np.percentile(l, 95)), 2),
        "min_luma": round(float(l.min()), 2),
        "max_luma": round(float(l.max()), 2),
        "dark_lt10_frames": int(np.sum(l < 10.0)),
        "white_gt242_frames": int(np.sum(l > 242.0)),
        "pct_slow_flow_lt1_5": round(float(np.mean(f < 1.5) * 100.0), 2),
        "flow_p50": round(float(np.percentile(f, 50)), 3),
        "flow_p90": round(float(np.percentile(f, 90)), 3),
        "subject_flow_p98_median": round(float(np.percentile(f98, 50)), 3),
        "subject_pct_active_gt0_8": round(float(np.mean(f98 > 0.8) * 100.0), 2),
        "diff_mean": round(float(d.mean()), 3),
        "diff_cv": round(float(d.std() / max(1e-6, d.mean())), 3),
        "mean_jerk_30fps_full": round(float(np.abs(np.diff(f)).mean()), 3),
        "near_static_10fps_pct": round(float(np.mean(d10 < 0.35) * 100.0), 2),
    }


def _grab(cap, frame_idx: int, tw: int, th: int) -> Image.Image:
    total = max(1, int(cap.get(cv2.CAP_PROP_FRAME_COUNT)))
    idx = max(0, min(total - 1, int(frame_idx)))
    cap.set(cv2.CAP_PROP_POS_FRAMES, idx)
    ok, bgr = cap.read()
    if not ok:
        return Image.new("RGB", (tw, th), (16, 16, 20))
    rgb = cv2.cvtColor(cv2.resize(bgr, (tw, th), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2RGB)
    return Image.fromarray(rgb)


def save_hero_grid(video: Path, out_path: Path, timestamps_labels: list[tuple[float, str]], cols=4):
    cap = cv2.VideoCapture(str(video))
    fps = cap.get(cv2.CAP_PROP_FPS) or 60.0
    tw, th = 420, 315
    rows = math.ceil(len(timestamps_labels) / cols)
    sheet = Image.new("RGB", (cols * tw, rows * (th + 22)), (14, 15, 18))
    draw = ImageDraw.Draw(sheet)
    try:
        for i, (ts, label) in enumerate(timestamps_labels):
            r, c = divmod(i, cols)
            x0, y0 = c * tw, r * (th + 22)
            sheet.paste(_grab(cap, round(ts * fps), tw, th), (x0, y0 + 22))
            draw.rectangle([x0, y0, x0 + tw, y0 + 22], fill=(24, 26, 32))
            draw.text((x0 + 8, y0 + 5), f"{ts:05.2f}s - {label}", fill=(238, 240, 244))
    finally:
        cap.release()
    out_path.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out_path, quality=92)


def save_2fps_sheet(video: Path, out_path: Path, cols=7):
    cap = cv2.VideoCapture(str(video))
    fps = cap.get(cv2.CAP_PROP_FPS) or 60.0
    total = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    dur = total / fps
    times = [i * 0.5 for i in range(int(math.floor(dur * 2.0)))]
    tw, th = 224, 168
    rows = math.ceil(len(times) / cols)
    sheet = Image.new("RGB", (cols * tw, rows * (th + 18)), (14, 15, 18))
    draw = ImageDraw.Draw(sheet)
    try:
        for i, ts in enumerate(times):
            r, c = divmod(i, cols)
            x0, y0 = c * tw, r * (th + 18)
            sheet.paste(_grab(cap, round(ts * fps), tw, th), (x0, y0 + 18))
            draw.rectangle([x0, y0, x0 + tw, y0 + 18], fill=(22, 24, 30))
            draw.text((x0 + 6, y0 + 3), f"{ts:05.2f}s", fill=(220, 224, 232))
    finally:
        cap.release()
    out_path.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out_path, quality=90)


def save_10fps_strip(video: Path, out_path: Path, start_s: float, title: str, frames=10):
    cap = cv2.VideoCapture(str(video))
    fps = cap.get(cv2.CAP_PROP_FPS) or 60.0
    tw, th = 220, 165
    cols = 5
    rows = math.ceil(frames / cols)
    sheet = Image.new("RGB", (cols * tw, rows * (th + 20) + 24), (14, 15, 18))
    draw = ImageDraw.Draw(sheet)
    draw.rectangle([0, 0, cols * tw, 24], fill=(20, 22, 28))
    draw.text((8, 6), f"10 FPS Strip - {title} (from {start_s:05.2f}s)", fill=(160, 230, 240))
    try:
        for i in range(frames):
            ts = start_s + i * 0.1
            r, c = divmod(i, cols)
            x0, y0 = c * tw, 24 + r * (th + 20)
            sheet.paste(_grab(cap, round(ts * fps), tw, th), (x0, y0 + 20))
            draw.rectangle([x0, y0, x0 + tw, y0 + 20], fill=(24, 26, 32))
            draw.text((x0 + 6, y0 + 4), f"{ts:05.2f}s", fill=(235, 238, 242))
    finally:
        cap.release()
    out_path.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out_path, quality=92)


def verify(m: dict, p: dict, v: dict | None, mode: str = "3d_onetake") -> dict:
    vqa_ok = True if v is None else (len(v.get("failed", [])) == 0)
    vqa_peak = None if v is None else v.get("peak_db")
    peak_ok = (-3.5 <= p["audio_peak_db"] <= -1.5) and (vqa_peak is None or -3.5 <= vqa_peak <= -1.5)
    # Continuous 3D One-Take camera stays smoothly flowing (measuring active 3D subject flow + reduced slow-frame rate)
    flow_ok = (
        (m["subject_pct_active_gt0_8"] >= 55.0 and m["near_static_10fps_pct"] <= 1.0)
        if mode == "3d_onetake"
        else (50.0 <= m["pct_slow_flow_lt1_5"] <= 88.0)
    )
    return {
        "format": (p["fps"], p["r_frame_rate"], p["pixel_format"], p["video_codec"]) == ("60/1", "60/1", "yuv420p", "h264")
        and p["width"] % 2 == 0 and p["height"] % 2 == 0 and p["colors"] == ["bt709"] * 3,
        "audio": p["audio_codec"] == "aac" and p["channels"] == 2 and p["sample_rate"] == 44100,
        "sync": p["drift_ms"] <= 15.0,
        "peak": peak_ok,
        "mean_luma": 30.0 <= m["mean_luma"] <= 68.0,
        "black_floor": m["min_luma"] >= 10.5 and m["dark_lt10_frames"] == 0,
        "continuous_3d_flow": flow_ok,
        "jerk": m["mean_jerk_30fps_full"] <= 2.40,
        "near_static": m["near_static_10fps_pct"] <= 2.5,
        "video_qa": vqa_ok,
    }


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--video", required=True, type=Path)
    p.add_argument("--out-dir", required=True, type=Path)
    p.add_argument("--video-qa", type=Path, default=default_video_qa())
    p.add_argument("--mode", choices=("3d_onetake", "2d_classic"), default="3d_onetake")
    p.add_argument("--no-sheets", action="store_true")
    args = p.parse_args()

    props = probe(args.video)
    m = measure(args.video)
    v = None
    if args.video_qa and args.video_qa.is_file():
        v = json.loads(subprocess.check_output([sys.executable, "-I", "-B", str(args.video_qa), str(args.video)], text=True))

    checks = verify(m, props, v, args.mode)
    report = {
        "file": args.video.name,
        "mode": args.mode,
        "ffprobe": props,
        "video_qa": v,
        "metrics_30fps": m,
        "checks": checks,
        "all_pass": all(checks.values()),
    }
    args.out_dir.mkdir(parents=True, exist_ok=True)
    (args.out_dir / "qa_metrics.json").write_text(json.dumps(report, indent=2), encoding="utf-8")

    if not args.no_sheets:
        dur = props["video_duration_s"]
        if abs(dur - 35.0) < 1.5:
            hero = [
                (1.90, "VOID 3D - Monolith P + Swash Stack"),
                (4.65, "FOOTAGE 2D - Ice Couple Neg-Space"),
                (8.55, "VOID 3D - Giant 'O' Portal + BaLLroom"),
                (11.60, "VOID 3D - Rose Chamber 'Doors' + D"),
                (18.20, "FOOTAGE 2D - 4K Eye Neg-Space"),
                (21.65, "VOID 3D - Monolith S + Less Is More"),
                (24.75, "FOOTAGE 2D - Corridor Neg-Space"),
                (31.65, "VOID 3D - Climax Cascade"),
            ]
            strip_specs = [
                ("qa_strip_10fps_portal_O.jpg", 7.80, "VOID 3D Giant 'O' Portal Fly-Through"),
                ("qa_strip_10fps_footage_to_void.jpg", 4.75, "FOOTAGE 2D Ice -> Burn -> VOID 3D"),
                ("qa_strip_10fps_climax_3d_to_2d.jpg", 32.00, "VOID 3D Climax -> Burn -> FOOTAGE 2D Coda"),
            ]
        else:
            hero = [(dur * frac, f"Beat {idx + 1}") for idx, frac in enumerate((0.04, 0.14, 0.30, 0.42, 0.54, 0.68, 0.82, 0.94))]
            strip_specs = [
                ("qa_strip_10fps_opening_flythrough.jpg", max(0.0, dur * 0.05), "Opening 3D Fly-Through"),
                ("qa_strip_10fps_burn_doors.jpg", max(0.0, dur * 0.28), "Mid-Clip 3D Orbit"),
                ("qa_strip_10fps_crane_drop.jpg", max(0.0, dur - 1.5), "Closing 3D Coda"),
            ]
        save_hero_grid(args.video, args.out_dir / "preview_hero.jpg", hero, cols=4)
        save_2fps_sheet(args.video, args.out_dir / "qa_sheet_2fps.jpg", cols=7)
        for fname, start_s, title in strip_specs:
            save_10fps_strip(args.video, args.out_dir / fname, start_s, title, frames=10)

    print(json.dumps(report, indent=2))
    return 0 if report["all_pass"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
