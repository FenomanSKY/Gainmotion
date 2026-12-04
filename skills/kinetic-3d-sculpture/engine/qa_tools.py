#!/usr/bin/env python3
# [Modified by Gemini - 2026-12-04] Gainmotion Skill #06 (kinetic-3d-sculpture) — Standalone Motion, Zero-Pause Optical Flow & Visual Sheet QA Tool
"""Generate 2 fps contact sheet, 10 fps micro-strips, 30 fps Farneback flow audit, and ffprobe summary."""
import argparse
import json
import math
from pathlib import Path
import subprocess
import sys

_ENGINE_DIR = str(Path(__file__).resolve().parent)
if _ENGINE_DIR not in sys.path:
    sys.path.insert(0, _ENGINE_DIR)

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

from scene import discover_bold_font


def probe_video(mp4: Path) -> dict:
    raw = subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", str(mp4)]
    )
    data = json.loads(raw)
    v = next(s for s in data["streams"] if s["codec_type"] == "video")
    a = next((s for s in data["streams"] if s["codec_type"] == "audio"), None)
    vdur = float(v.get("duration") or data["format"]["duration"])
    adur = float(a.get("duration") or vdur) if a else vdur
    return {
        "bytes": mp4.stat().st_size,
        "mib": round(mp4.stat().st_size / (1024 * 1024), 2),
        "width": int(v["width"]),
        "height": int(v["height"]),
        "r_frame_rate": v.get("r_frame_rate"),
        "avg_frame_rate": v.get("avg_frame_rate"),
        "nb_frames": int(v.get("nb_frames") or 0),
        "pix_fmt": v.get("pix_fmt"),
        "color_space": v.get("color_space"),
        "color_transfer": v.get("color_transfer"),
        "color_primaries": v.get("color_primaries"),
        "color_range": v.get("color_range"),
        "video_dur_s": round(vdur, 4),
        "audio_dur_s": round(adur, 4),
        "av_drift_ms": round(abs(vdur - adur) * 1000.0, 2),
        "audio_codec": a.get("codec_name") if a else None,
        "audio_sr": int(a.get("sample_rate") or 0) if a else 0,
        "audio_channels": int(a.get("channels") or 0) if a else 0,
        "audio_br_k": round(int(a.get("bit_rate") or 0) / 1000.0, 1) if a and a.get("bit_rate") else None,
    }


def analyze_motion(mp4: Path) -> dict:
    cap = cv2.VideoCapture(str(mp4))
    fps = cap.get(cv2.CAP_PROP_FPS) or 60.0
    step30 = max(1, int(round(fps / 30.0)))
    step10 = max(1, int(round(fps / 10.0)))

    grays30, ctrs30 = [], []
    grays10, ctrs10 = [], []
    lumas = []
    dark_lt10 = 0
    idx = 0
    while True:
        ok, bgr = cap.read()
        if not ok:
            break
        if idx % step30 == 0:
            small = cv2.resize(bgr, (320, 180), interpolation=cv2.INTER_AREA)
            g = cv2.cvtColor(small, cv2.COLOR_BGR2GRAY)
            luma = float(g.mean())
            lumas.append(luma)
            if luma < 10.0:
                dark_lt10 += 1
            grays30.append(g)
            h, w = g.shape
            ctrs30.append(g[int(h * 0.2):int(h * 0.8), int(w * 0.2):int(w * 0.8)])
        if idx % step10 == 0:
            small = cv2.resize(bgr, (320, 180), interpolation=cv2.INTER_AREA)
            g = cv2.cvtColor(small, cv2.COLOR_BGR2GRAY)
            grays10.append(g)
            h, w = g.shape
            ctrs10.append(g[int(h * 0.2):int(h * 0.8), int(w * 0.2):int(w * 0.8)])
        idx += 1
    cap.release()

    flows_p90, diffs30, cdiffs30 = [], [], []
    for a, b, ca, cb in zip(grays30[:-1], grays30[1:], ctrs30[:-1], ctrs30[1:]):
        flow = cv2.calcOpticalFlowFarneback(a, b, None, 0.5, 3, 15, 3, 5, 1.2, 0)
        mag = np.hypot(flow[..., 0], flow[..., 1])
        flows_p90.append(float(np.percentile(mag, 90)))
        diffs30.append(float(np.mean(np.abs(b.astype(np.float32) - a.astype(np.float32)))))
        cdiffs30.append(float(np.mean(np.abs(cb.astype(np.float32) - ca.astype(np.float32)))))

    diffs10 = [float(np.mean(np.abs(b.astype(np.float32) - a.astype(np.float32)))) for a, b in zip(grays10[:-1], grays10[1:])]
    cdiffs10 = [float(np.mean(np.abs(b.astype(np.float32) - a.astype(np.float32)))) for a, b in zip(ctrs10[:-1], ctrs10[1:])]

    fa = np.array(flows_p90)
    da = np.array(diffs30)
    cda = np.array(cdiffs30)
    return {
        "n_pairs_30fps": len(flows_p90),
        "pct_slow_flow_lt_1_5": round(float(np.mean(fa < 1.5) * 100.0), 2),
        "pct_slow_diff_lt_3_0": round(float(np.mean(da < 3.0) * 100.0), 2),
        "flow_p10": round(float(np.percentile(fa, 10)), 2),
        "flow_p25": round(float(np.percentile(fa, 25)), 2),
        "flow_p50": round(float(np.percentile(fa, 50)), 2),
        "flow_p75": round(float(np.percentile(fa, 75)), 2),
        "flow_p90": round(float(np.percentile(fa, 90)), 2),
        "diff_cv": round(float(np.std(da) / max(1e-6, np.mean(da))), 3),
        "full_jerk30": round(float(np.mean(np.abs(np.diff(da)))), 3),
        "ctr_jerk30": round(float(np.mean(np.abs(np.diff(cda)))), 3),
        "near_static_10fps_full_pct": round(float(np.mean(np.array(diffs10) < 0.15) * 100.0), 2),
        "near_static_10fps_ctr_pct": round(float(np.mean(np.array(cdiffs10) < 0.15) * 100.0), 2),
        "mean_luma": round(float(np.mean(lumas)), 2),
        "min_luma": round(float(np.min(lumas)), 2),
        "dark_lt10_frames_30fps": dark_lt10,
    }


def extract_sheet(mp4: Path, out_jpg: Path, times: list[float], cols: int, tile_w: int, title: str, font_path: Path):
    cap = cv2.VideoCapture(str(mp4))
    fps = cap.get(cv2.CAP_PROP_FPS) or 60.0
    src_w = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH)) or 1920
    src_h = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT)) or 1080
    tile_h = max(2, round(tile_w * src_h / src_w))
    rows = math.ceil(len(times) / cols)
    hdr = 34
    canvas = Image.new("RGB", (cols * tile_w, hdr + rows * tile_h), (12, 16, 22))
    draw = ImageDraw.Draw(canvas)
    font = ImageFont.truetype(str(font_path), 16)
    draw.text((12, 7), title, fill=(235, 240, 248), font=font)
    for i, t in enumerate(times):
        cap.set(cv2.CAP_PROP_POS_FRAMES, max(0, int(round(t * fps))))
        ok, bgr = cap.read()
        if not ok:
            continue
        rgb_im = Image.fromarray(cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)).resize((tile_w, tile_h), Image.Resampling.LANCZOS)
        r, c = divmod(i, cols)
        x0, y0 = c * tile_w, hdr + r * tile_h
        canvas.paste(rgb_im, (x0, y0))
        draw.rectangle([x0 + 4, y0 + 4, x0 + 82, y0 + 25], fill=(0, 0, 0))
        draw.text((x0 + 8, y0 + 5), f"{t:05.2f}s", fill=(255, 224, 130), font=font)
    cap.release()
    canvas.save(out_jpg, quality=90)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("video", type=Path, help="Input MP4 video to audit.")
    parser.add_argument("--out-dir", type=Path, required=True, help="Output directory for sheets and qa_metrics.json.")
    parser.add_argument("--opening", default="0.0,3.0", help="Start,end seconds for 10 fps opening micro-strip.")
    parser.add_argument("--climax", default=None, help="Start,end seconds for 10 fps climax micro-strip (default last 3s).")
    args = parser.parse_args()

    out_dir = args.out_dir.resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    font_path = discover_bold_font()
    info = probe_video(args.video)
    motion = analyze_motion(args.video)
    dur = info["video_dur_s"]

    times_2fps = [round(t, 2) for t in np.arange(0.0, max(0.5, dur - 0.05), 0.5)]
    extract_sheet(args.video, out_dir / "qa_sheet_2fps.jpg", times_2fps, cols=6, tile_w=320,
                  title=f"2 fps Contact Sheet — {args.video.name} ({dur:.2f}s)", font_path=font_path)

    op0, op1 = [float(x) for x in args.opening.split(",")]
    times_op = [round(t, 2) for t in np.arange(op0, min(dur - 0.02, op1) + 1e-6, 0.1)]
    extract_sheet(args.video, out_dir / "qa_strip_10fps_opening.jpg", times_op, cols=6, tile_w=320,
                  title=f"10 fps Opening Micro-Strip ({op0:.2f}-{op1:.2f}s)", font_path=font_path)

    if args.climax:
        cl0, cl1 = [float(x) for x in args.climax.split(",")]
    else:
        cl0, cl1 = max(0.0, dur - 3.0), dur - 0.05
    times_cl = [round(t, 2) for t in np.arange(cl0, min(dur - 0.02, cl1) + 1e-6, 0.1)]
    extract_sheet(args.video, out_dir / "qa_strip_10fps_climax.jpg", times_cl, cols=6, tile_w=320,
                  title=f"10 fps Climax Micro-Strip ({cl0:.2f}-{cl1:.2f}s)", font_path=font_path)

    payload = {"ffprobe": info, "motion": motion}
    (out_dir / "qa_metrics.json").write_text(json.dumps(payload, indent=2), encoding="utf-8")
    print(json.dumps(payload, indent=2))


if __name__ == "__main__":
    main()
