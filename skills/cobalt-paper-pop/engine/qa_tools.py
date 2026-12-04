#!/usr/bin/env python3
# [Modified by Gemini - 2026-12-04] Portable visual & 30 fps optical-flow QA suite for Gainmotion Skill #07 (cobalt-paper-pop)
"""Portable QA toolkit for Cobalt Paper-Pop & Polaroid Preset Engine (Gainmotion Skill #07).

Computes ffprobe metadata, 30 fps Farneback optical flow (216x267), 30 fps jerk,
10 fps center/full near-static ratios, cobalt hue stability, full-bleed right-edge check,
2 fps overview contact sheet, 10 fps transition micro-strips, and optional Gainmotion video_qa.py.
"""

from __future__ import annotations

import argparse
import json
import math
import subprocess
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import cv2
import numpy as np
from PIL import Image, ImageDraw

_THIS_DIR = str(Path(__file__).resolve().parent)
if _THIS_DIR not in sys.path:
    sys.path.insert(0, _THIS_DIR)

from fonts import load_truetype


def _find_shared_video_qa() -> Optional[Path]:
    """Locate Gainmotion's shared/tools/video_qa.py relative to this engine if available."""
    here = Path(__file__).resolve()
    for parent in here.parents:
        cand = parent / "shared" / "tools" / "video_qa.py"
        if cand.is_file():
            return cand
    return None


def probe_video(video_path: Path) -> Dict[str, Any]:
    """Inspect video and audio streams via ffprobe and check broadcast contract."""
    raw = subprocess.check_output(
        [
            "ffprobe", "-v", "error",
            "-show_format", "-show_streams",
            "-of", "json",
            str(video_path),
        ],
        text=True,
    )
    info = json.loads(raw)
    v_stream = next((s for s in info.get("streams", []) if s.get("codec_type") == "video"), None)
    a_stream = next((s for s in info.get("streams", []) if s.get("codec_type") == "audio"), None)
    if not v_stream:
        raise RuntimeError(f"No video stream in {video_path}")

    v_dur = float(v_stream.get("duration") or info.get("format", {}).get("duration") or 0.0)
    a_dur = float(a_stream.get("duration") or v_dur) if a_stream else 0.0
    drift_ms = abs(v_dur - a_dur) * 1000.0 if a_stream else 0.0
    nb_frames = int(v_stream.get("nb_frames") or 0)

    return {
        "width": int(v_stream.get("width", 0)),
        "height": int(v_stream.get("height", 0)),
        "codec": v_stream.get("codec_name"),
        "pix_fmt": v_stream.get("pix_fmt"),
        "r_frame_rate": v_stream.get("r_frame_rate"),
        "avg_frame_rate": v_stream.get("avg_frame_rate"),
        "nb_frames": nb_frames,
        "video_duration_s": round(v_dur, 4),
        "color_space": v_stream.get("color_space"),
        "color_primaries": v_stream.get("color_primaries"),
        "color_transfer": v_stream.get("color_transfer"),
        "color_range": v_stream.get("color_range"),
        "audio_codec": a_stream.get("codec_name") if a_stream else None,
        "audio_sample_rate": int(a_stream.get("sample_rate", 0)) if a_stream else 0,
        "audio_channels": int(a_stream.get("channels", 0)) if a_stream else 0,
        "audio_bit_rate": int(a_stream.get("bit_rate", 0)) if a_stream else 0,
        "audio_duration_s": round(a_dur, 4),
        "av_drift_ms": round(drift_ms, 2),
        "size_mb": round(video_path.stat().st_size / (1024.0 * 1024.0), 2),
    }


def run_video_qa(video_path: Path, video_qa_script: Optional[Path] = None) -> Dict[str, Any]:
    script = video_qa_script if video_qa_script is not None else _find_shared_video_qa()
    if script is None or not script.is_file():
        return {"skipped": True, "failed": []}
    out = subprocess.check_output(
        [sys.executable, "-I", "-B", "-X", "utf8", str(script), str(video_path)],
        text=True,
    )
    return json.loads(out)


def _decode_video_frames_at_fps(video_path: Path, fps: int = 30) -> List[np.ndarray]:
    probe = probe_video(video_path)
    w, h = probe["width"], probe["height"]
    cmd = [
        "ffmpeg", "-v", "error",
        "-i", str(video_path),
        "-vf", f"fps={fps}",
        "-f", "rawvideo",
        "-pix_fmt", "bgr24",
        "-",
    ]
    raw = subprocess.check_output(cmd)
    frame_bytes = w * h * 3
    n = len(raw) // frame_bytes
    arr = np.frombuffer(raw[: n * frame_bytes], dtype=np.uint8).reshape(n, h, w, 3)
    return [arr[i] for i in range(n)]


def measure_30fps_metrics(video_path: Path) -> Dict[str, Any]:
    """Compute 30 fps Farneback (216x267), jerk, luma, 10 fps center near-static, blue hue & full-bleed check."""
    frames = _decode_video_frames_at_fps(video_path, fps=30)
    if len(frames) < 4:
        raise RuntimeError(f"Too few frames decoded from {video_path}: {len(frames)}")

    fw, fh = 216, 267
    lumas = []
    flow_p90_list = []
    flow_mean_list = []
    diff_full_list = []
    diff_center_list = []
    blue_hues_deg = []
    right_strip_min_lumas = []

    prev_small = None
    prev_center = None

    for fi, bgr in enumerate(frames):
        gray = cv2.cvtColor(bgr, cv2.COLOR_BGR2GRAY)
        lumas.append(float(gray.mean()))
        right_strip_min_lumas.append(float(gray[:, -12:].mean()))

        small = cv2.resize(gray, (fw, fh), interpolation=cv2.INTER_AREA)
        ch0, ch1 = fh // 4, (3 * fh) // 4
        cw0, cw1 = fw // 4, (3 * fw) // 4
        center = small[ch0:ch1, cw0:cw1]

        if prev_small is not None:
            flow = cv2.calcOpticalFlowFarneback(
                prev_small, small, None,
                pyr_scale=0.5, levels=3, winsize=15,
                iterations=3, poly_n=5, poly_sigma=1.2, flags=0,
            )
            mag = np.hypot(flow[..., 0], flow[..., 1])
            flow_p90_list.append(float(np.percentile(mag, 90)))
            flow_mean_list.append(float(mag.mean()))
            diff_full_list.append(float(np.abs(small.astype(np.float32) - prev_small.astype(np.float32)).mean()))
            diff_center_list.append(float(np.abs(center.astype(np.float32) - prev_center.astype(np.float32)).mean()))

        prev_small = small
        prev_center = center

        if fi % 10 == 0:
            hsv = cv2.cvtColor(cv2.resize(bgr, (180, 222), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2HSV)
            bmask = (hsv[..., 0] >= 95) & (hsv[..., 0] <= 135) & (hsv[..., 1] > 110) & (hsv[..., 2] > 90)
            if int(bmask.sum()) > 80:
                blue_hues_deg.append(float(np.median(hsv[..., 0][bmask]) * 2.0))

    d10f = []
    d10c = []
    prev10 = None
    prev10c = None
    for fi in range(0, len(frames), 3):
        gray = cv2.cvtColor(frames[fi], cv2.COLOR_BGR2GRAY)
        sm = cv2.resize(gray, (fw, fh), interpolation=cv2.INTER_AREA).astype(np.float32)
        ct = sm[fh // 4 : (3 * fh) // 4, fw // 4 : (3 * fw) // 4]
        if prev10 is not None:
            d10f.append(float(np.abs(sm - prev10).mean()))
            d10c.append(float(np.abs(ct - prev10c).mean()))
        prev10 = sm
        prev10c = ct

    luma_arr = np.array(lumas, dtype=np.float64)
    fl_arr = np.array(flow_p90_list, dtype=np.float64)
    df_arr = np.array(diff_full_list, dtype=np.float64)
    dc_arr = np.array(diff_center_list, dtype=np.float64)
    d10f_arr = np.array(d10f, dtype=np.float64)
    d10c_arr = np.array(d10c, dtype=np.float64)

    jerk30_full = float(np.abs(np.diff(df_arr)).mean()) if len(df_arr) > 1 else 0.0
    jerk30_center = float(np.abs(np.diff(dc_arr)).mean()) if len(dc_arr) > 1 else 0.0

    per_sec = []
    n_sec = int(math.ceil(len(frames) / 30.0))
    for s in range(n_sec):
        i0 = max(0, s * 30)
        i1 = min(len(fl_arr), (s + 1) * 30)
        if i1 <= i0:
            continue
        sub_fl = fl_arr[i0:i1]
        sub_df = df_arr[i0:i1]
        sub_lu = luma_arr[i0 : min(len(luma_arr), (s + 1) * 30)]
        per_sec.append({
            "sec": f"{s:02d}-{s+1:02d}s",
            "luma_mean": round(float(sub_lu.mean()), 2),
            "flow_p50": round(float(np.median(sub_fl)), 2),
            "flow_max": round(float(sub_fl.max()), 2),
            "pct_slow_flow_lt1_5": round(100.0 * float((sub_fl < 1.5).mean()), 1),
            "diff_mean": round(float(sub_df.mean()), 2),
        })

    hue_min = round(float(min(blue_hues_deg)), 1) if blue_hues_deg else -1.0
    hue_max = round(float(max(blue_hues_deg)), 1) if blue_hues_deg else -1.0
    hue_med = round(float(np.median(blue_hues_deg)), 1) if blue_hues_deg else -1.0

    return {
        "frames_30fps": len(frames),
        "duration_s": round(len(frames) / 30.0, 3),
        "mean_luma": round(float(luma_arr.mean()), 2),
        "min_frame_luma": round(float(luma_arr.min()), 2),
        "max_frame_luma": round(float(luma_arr.max()), 2),
        "dark_lt10_frames": int((luma_arr < 10.0).sum()),
        "white_gt242_frames": int((luma_arr > 242.0).sum()),
        "right_edge_min_luma": round(float(min(right_strip_min_lumas)), 2),
        "pct_slow_flow_lt1_5": round(100.0 * float((fl_arr < 1.5).mean()), 2),
        "pct_slow_diff_lt3_0": round(100.0 * float((df_arr < 3.0).mean()), 2),
        "flow_p10": round(float(np.percentile(fl_arr, 10)), 3),
        "flow_p25": round(float(np.percentile(fl_arr, 25)), 3),
        "flow_p50": round(float(np.percentile(fl_arr, 50)), 3),
        "flow_p75": round(float(np.percentile(fl_arr, 75)), 3),
        "flow_p90": round(float(np.percentile(fl_arr, 90)), 3),
        "flow_mean": round(float(fl_arr.mean()), 3),
        "diff_mean": round(float(df_arr.mean()), 3),
        "diff_cv": round(float(df_arr.std() / max(df_arr.mean(), 1e-6)), 3),
        "full_mean_jerk_30fps": round(jerk30_full, 3),
        "center_mean_jerk_30fps": round(jerk30_center, 3),
        "near_static_10fps_full_lt0_15_pct": round(100.0 * float((d10f_arr < 0.15).mean()), 2),
        "near_static_10fps_center_lt0_15_pct": round(100.0 * float((d10c_arr < 0.15).mean()), 2),
        "blue_hue_deg_min": hue_min,
        "blue_hue_deg_med": hue_med,
        "blue_hue_deg_max": hue_max,
        "per_second": per_sec,
    }


def build_sheet_2fps(video_path: Path, out_jpg: Path, cols: int = 6):
    frames = _decode_video_frames_at_fps(video_path, fps=2)
    if not frames:
        raise RuntimeError(f"No frames decoded for 2 fps sheet: {video_path}")
    tw, th = 220, 272
    rows = math.ceil(len(frames) / float(cols))
    sheet = Image.new("RGB", (cols * tw, rows * th), (16, 16, 22))
    draw = ImageDraw.Draw(sheet)
    font = load_truetype("sans_bold", 16)
    for k, bgr in enumerate(frames):
        rgb = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)
        im = Image.fromarray(rgb).resize((tw, th), Image.Resampling.LANCZOS)
        r, c = divmod(k, cols)
        sheet.paste(im, (c * tw, r * th))
        lbl = f"t={k * 0.5:05.2f}s"
        draw.rectangle([c * tw + 2, r * th + 2, c * tw + 108, r * th + 24], fill=(10, 12, 18))
        draw.text((c * tw + 6, r * th + 4), lbl, fill=(255, 240, 120), font=font)
    out_jpg.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out_jpg, quality=91)


def build_10fps_strip(video_path: Path, start_s: float, count: int, out_jpg: Path, title: str = "10 fps Micro-Strip"):
    """Build a single-row 10 fps transition inspection micro-strip."""
    cap = cv2.VideoCapture(str(video_path))
    fps = cap.get(cv2.CAP_PROP_FPS) or 60.0
    tw, th = 180, 222
    hdr = 34
    canvas = Image.new("RGB", (count * tw, hdr + th), (14, 16, 22))
    draw = ImageDraw.Draw(canvas)
    f_hdr = load_truetype("sans_bold", 19)
    f_lbl = load_truetype("sans_bold", 14)
    draw.rectangle([0, 0, count * tw, hdr], fill=(20, 24, 38))
    draw.text((10, 6), title, fill=(255, 242, 140), font=f_hdr)

    for i in range(count):
        ts = start_s + i * 0.1
        fi = max(0, int(round(ts * fps)))
        cap.set(cv2.CAP_PROP_POS_FRAMES, fi)
        ok, bgr = cap.read()
        if not ok:
            continue
        im = Image.fromarray(cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)).resize((tw, th), Image.Resampling.LANCZOS)
        x0 = i * tw
        canvas.paste(im, (x0, hdr))
        draw.rectangle([x0 + 2, hdr + 2, x0 + 74, hdr + 20], fill=(0, 0, 0))
        draw.text((x0 + 5, hdr + 3), f"{ts:05.2f}s", fill=(255, 245, 130), font=f_lbl)
    cap.release()
    out_jpg.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(out_jpg, quality=91)


def main():
    parser = argparse.ArgumentParser(description="Visual & 30 fps QA tool for Gainmotion Skill #07 (cobalt-paper-pop)")
    parser.add_argument("--video", required=True, help="Path to rendered MP4")
    parser.add_argument("--out-dir", help="Output directory for qa_metrics.json, qa_sheet_2fps.jpg, and 10 fps strips")
    parser.add_argument("--out-json", help="Optional explicit path for metrics JSON")
    parser.add_argument("--sheet-2fps", help="Optional explicit path for 2 fps contact sheet JPEG")
    args = parser.parse_args()

    vp = Path(args.video).resolve()
    probe = probe_video(vp)
    qa = run_video_qa(vp)
    m30 = measure_30fps_metrics(vp)

    report: Dict[str, Any] = {
        "video": vp.name,
        "ffprobe": probe,
        "video_qa": qa,
        "metrics_30fps": m30,
    }

    out_dir = Path(args.out_dir).resolve() if args.out_dir else None
    sheet_path = Path(args.sheet_2fps).resolve() if args.sheet_2fps else (out_dir / "qa_sheet_2fps.jpg" if out_dir else None)
    json_path = Path(args.out_json).resolve() if args.out_json else (out_dir / "qa_metrics.json" if out_dir else None)

    if sheet_path:
        build_sheet_2fps(vp, sheet_path)

    if out_dir:
        dur = float(probe["video_duration_s"])
        strips: List[Tuple[str, float, str]] = [
            ("qa_strip_10fps_iris_band.jpg", min(max(0.0, dur * 0.27), max(0.0, dur - 1.3)), "10 fps Micro-Strip: Iris Close -> Kinetic Cobalt Band"),
            ("qa_strip_10fps_polaroid_zoom.jpg", min(max(0.0, dur * 0.44), max(0.0, dur - 1.3)), "10 fps Micro-Strip: Persistent 3D Polaroid Gallery & Zoom-Out"),
            ("qa_strip_10fps_rewind_invert.jpg", min(max(0.0, dur * 0.78), max(0.0, dur - 1.3)), "10 fps Micro-Strip: Giant Dual Pan Rewind & Blue-Bar White Inversion"),
        ]
        for fname, t0, title in strips:
            build_10fps_strip(vp, t0, 12, out_dir / fname, title=title)

    if json_path:
        json_path.parent.mkdir(parents=True, exist_ok=True)
        json_path.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")

    summary = {
        "video": vp.name,
        "size_mb": probe["size_mb"],
        "res": f"{probe['width']}x{probe['height']}",
        "fps": f"{probe['r_frame_rate']} / {probe['avg_frame_rate']}",
        "frames": probe["nb_frames"],
        "bt709": f"{probe['color_space']}/{probe['color_primaries']}/{probe['color_transfer']}",
        "av_drift_ms": probe["av_drift_ms"],
        "video_qa_failed": qa.get("failed", qa.get("gagal", [])),
        "mean_luma": m30["mean_luma"],
        "dark_lt10": m30["dark_lt10_frames"],
        "white_gt242": m30["white_gt242_frames"],
        "right_edge_min_luma": m30["right_edge_min_luma"],
        "pct_slow_flow_lt1_5": m30["pct_slow_flow_lt1_5"],
        "flow_p50": m30["flow_p50"],
        "flow_p90": m30["flow_p90"],
        "full_mean_jerk_30fps": m30["full_mean_jerk_30fps"],
        "near_static_10fps_center": m30["near_static_10fps_center_lt0_15_pct"],
        "blue_hue_deg": [m30["blue_hue_deg_min"], m30["blue_hue_deg_med"], m30["blue_hue_deg_max"]],
    }
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
