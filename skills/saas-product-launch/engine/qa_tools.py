# [Modified by Gemini - 2026-12-05] Portable QA & visual inspection toolkit for Gainmotion Skill #08 (saas-product-launch)
from __future__ import annotations

import argparse
import json
import math
import subprocess
import sys
from pathlib import Path
from typing import Any

_HERE = Path(__file__).resolve().parent
if str(_HERE) not in sys.path:
    sys.path.insert(0, str(_HERE))

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont


def _find_shared_video_qa() -> Path | None:
    """Locate Gainmotion's shared/tools/video_qa.py relative to this engine folder."""
    for parent in _HERE.parents:
        cand = parent / "shared" / "tools" / "video_qa.py"
        if cand.is_file():
            return cand
    return None


def probe_video(video_path: str | Path) -> dict[str, Any]:
    p = Path(video_path)
    cmd = [
        "ffprobe",
        "-v",
        "error",
        "-show_streams",
        "-show_format",
        "-of",
        "json",
        str(p),
    ]
    raw = subprocess.check_output(cmd, text=True)
    data = json.loads(raw)
    v = next((s for s in data.get("streams", []) if s.get("codec_type") == "video"), {})
    a = next((s for s in data.get("streams", []) if s.get("codec_type") == "audio"), {})
    fmt = data.get("format", {})

    v_dur = float(v.get("duration", fmt.get("duration", 0.0)))
    a_dur = float(a.get("duration", v_dur)) if a else 0.0
    drift_ms = abs(v_dur - a_dur) * 1000.0 if a else 0.0

    return {
        "path": str(p.name),
        "width": int(v.get("width", 0)),
        "height": int(v.get("height", 0)),
        "codec_v": v.get("codec_name", ""),
        "r_frame_rate": v.get("r_frame_rate", ""),
        "avg_frame_rate": v.get("avg_frame_rate", ""),
        "nb_frames": int(v.get("nb_frames", 0)) if str(v.get("nb_frames", "")).isdigit() else 0,
        "pix_fmt": v.get("pix_fmt", ""),
        "color_range": v.get("color_range", ""),
        "color_space": v.get("color_space", ""),
        "color_primaries": v.get("color_primaries", ""),
        "color_transfer": v.get("color_transfer", ""),
        "v_duration_s": round(v_dur, 4),
        "a_duration_s": round(a_dur, 4),
        "av_drift_ms": round(drift_ms, 2),
        "codec_a": a.get("codec_name", "") if a else "",
        "sample_rate": int(a.get("sample_rate", 0)) if a else 0,
        "channels": int(a.get("channels", 0)) if a else 0,
        "a_bitrate_kbps": round(int(a.get("bit_rate", 0)) / 1000.0, 1) if a and str(a.get("bit_rate", "")).isdigit() else 0.0,
        "file_size_mb": round(p.stat().st_size / (1024 * 1024), 2) if p.exists() else 0.0,
    }


def run_video_qa(video_path: str | Path) -> dict[str, Any]:
    qa_script = _find_shared_video_qa()
    if qa_script is None:
        return {"skipped": "shared/tools/video_qa.py not found in standalone install", "failed": []}
    res = subprocess.run(
        [sys.executable, "-I", "-B", "-X", "utf8", str(qa_script), str(video_path)],
        capture_output=True,
        text=True,
        check=False,
    )
    txt = (res.stdout or "").strip()
    try:
        return json.loads(txt)
    except Exception:
        return {"raw_stdout": txt, "raw_stderr": (res.stderr or "").strip(), "returncode": res.returncode}


def _decode_frames_at_fps(video_path: Path, target_fps: float, max_dur_s: float | None, w: int, h: int) -> list[np.ndarray]:
    cmd = ["ffmpeg", "-hide_banner", "-loglevel", "error", "-i", str(video_path)]
    if max_dur_s is not None:
        cmd.extend(["-t", f"{max_dur_s:.6f}"])
    cmd.extend(
        [
            "-vf",
            f"fps={target_fps}:round=near,scale={w}:{h}:flags=area",
            "-f",
            "rawvideo",
            "-pix_fmt",
            "gray",
            "pipe:1",
        ]
    )
    raw = subprocess.check_output(cmd)
    frame_bytes = w * h
    n = len(raw) // frame_bytes
    arr = np.frombuffer(raw[: n * frame_bytes], dtype=np.uint8).reshape(n, h, w)
    return [arr[i] for i in range(n)]


def analyze_motion_30fps(video_path: str | Path, max_dur_s: float | None = None) -> dict[str, Any]:
    """Compute 30 fps Farneback optical flow, jerk, luminance, full-bleed borders, and 10 fps near-static metrics."""
    p = Path(video_path)
    frames30 = _decode_frames_at_fps(p, 30.0, max_dur_s, 320, 180)
    n = len(frames30)
    if n < 3:
        raise RuntimeError(f"Too few frames decoded from {p}: {n}")

    lumas = np.array([float(f.mean()) for f in frames30], dtype=np.float64)
    top_border = np.array([float(f[:6, :].mean()) for f in frames30], dtype=np.float64)
    bot_border = np.array([float(f[-6:, :].mean()) for f in frames30], dtype=np.float64)

    h, w = frames30[0].shape
    cy0, cy1 = int(h * 0.25), int(h * 0.75)
    cx0, cx1 = int(w * 0.25), int(w * 0.75)

    flow_p90_list: list[float] = []
    diff_full: list[float] = []
    diff_ctr: list[float] = []

    for i in range(1, n):
        f0 = frames30[i - 1]
        f1 = frames30[i]
        fl = cv2.calcOpticalFlowFarneback(f0, f1, None, 0.5, 3, 15, 3, 5, 1.2, 0)
        mag = np.sqrt(fl[..., 0] ** 2 + fl[..., 1] ** 2)
        flow_p90_list.append(float(np.percentile(mag, 90)))
        df = np.abs(f1.astype(np.float32) - f0.astype(np.float32))
        diff_full.append(float(df.mean()))
        diff_ctr.append(float(df[cy0:cy1, cx0:cx1].mean()))

    fa = np.array(flow_p90_list, dtype=np.float32)
    dfa = np.array(diff_full, dtype=np.float32)
    dca = np.array(diff_ctr, dtype=np.float32)

    idx10 = list(range(0, n, 3))
    d10f = np.array(
        [float(np.abs(frames30[b].astype(np.float32) - frames30[a].astype(np.float32)).mean()) for a, b in zip(idx10[:-1], idx10[1:])],
        dtype=np.float32,
    )
    d10c = np.array(
        [
            float(np.abs(frames30[b][cy0:cy1, cx0:cx1].astype(np.float32) - frames30[a][cy0:cy1, cx0:cx1].astype(np.float32)).mean())
            for a, b in zip(idx10[:-1], idx10[1:])
        ],
        dtype=np.float32,
    )

    return {
        "frames_30fps": n,
        "mean_luma": round(float(lumas.mean()), 2),
        "min_luma": round(float(lumas.min()), 2),
        "max_luma": round(float(lumas.max()), 2),
        "dark_lt10_frames": int((lumas < 10.0).sum()),
        "white_gt242_frames": int((lumas > 242.0).sum()),
        "top_border_luma_p50": round(float(np.median(top_border)), 2),
        "bot_border_luma_p50": round(float(np.median(bot_border)), 2),
        "pct_slow_flow_lt1_5": round(float((fa < 1.5).mean() * 100.0), 2),
        "pct_slow_diff_lt3_0": round(float((dfa < 3.0).mean() * 100.0), 2),
        "flow_p10": round(float(np.percentile(fa, 10)), 3),
        "flow_p25": round(float(np.percentile(fa, 25)), 3),
        "flow_p50": round(float(np.percentile(fa, 50)), 3),
        "flow_p75": round(float(np.percentile(fa, 75)), 3),
        "flow_p90": round(float(np.percentile(fa, 90)), 3),
        "diff_mean": round(float(dfa.mean()), 3),
        "diff_cv": round(float(dfa.std() / max(float(dfa.mean()), 1e-6)), 3),
        "mean_jerk_30fps_full": round(float(np.abs(np.diff(dfa)).mean()), 3) if len(dfa) >= 2 else 0.0,
        "mean_jerk_30fps_center": round(float(np.abs(np.diff(dca)).mean()), 3) if len(dca) >= 2 else 0.0,
        "near_static_10fps_full_pct": round(float((d10f < 0.15).mean() * 100.0), 2) if len(d10f) else 0.0,
        "near_static_10fps_center_pct": round(float((d10c < 0.15).mean() * 100.0), 2) if len(d10c) else 0.0,
    }


def _extract_rgb_frames(video_path: Path, timestamps: list[float], thumb_w: int, thumb_h: int) -> list[Image.Image]:
    cap = cv2.VideoCapture(str(video_path))
    fps = cap.get(cv2.CAP_PROP_FPS) or 60.0
    total = int(cap.get(cv2.CAP_PROP_FRAME_COUNT) or 0)
    out: list[Image.Image] = []
    for ts in timestamps:
        fidx = min(max(0, int(round(ts * fps))), max(total - 1, 0))
        cap.set(cv2.CAP_PROP_POS_FRAMES, fidx)
        ok, bgr = cap.read()
        if not ok:
            out.append(Image.new("RGB", (thumb_w, thumb_h), (24, 24, 28)))
            continue
        rgb = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)
        im = Image.fromarray(rgb).resize((thumb_w, thumb_h), Image.Resampling.LANCZOS)
        out.append(im)
    cap.release()
    return out


def build_contact_sheet_2fps(
    video_path: str | Path,
    out_jpg: str | Path,
    max_dur_s: float | None = None,
    cols: int = 5,
    thumb_w: int = 384,
    thumb_h: int = 216,
    title: str | None = None,
) -> Path:
    vp = Path(video_path)
    out = Path(out_jpg)
    out.parent.mkdir(parents=True, exist_ok=True)

    probe = probe_video(vp)
    dur = float(max_dur_s) if max_dur_s is not None else float(probe["v_duration_s"])
    stamps = [round(k * 0.5, 2) for k in range(int(math.floor(dur * 2.0)) + 1)]
    frames = _extract_rgb_frames(vp, stamps, thumb_w, thumb_h)
    rows = int(math.ceil(len(frames) / float(cols)))

    hdr_h = 44
    pad = 8
    sheet_w = cols * (thumb_w + pad) + pad
    sheet_h = hdr_h + rows * (thumb_h + pad) + pad
    sheet = Image.new("RGB", (sheet_w, sheet_h), (18, 20, 26))
    draw = ImageDraw.Draw(sheet)
    font = ImageFont.load_default()
    draw.text((14, 14), title or f"2 FPS Contact Sheet - {vp.name}", fill=(240, 244, 250), font=font)

    for idx, (ts, im) in enumerate(zip(stamps, frames)):
        r = idx // cols
        c = idx % cols
        x = pad + c * (thumb_w + pad)
        y = hdr_h + pad + r * (thumb_h + pad)
        sheet.paste(im, (x, y))
        draw.rectangle((x + 4, y + 4, x + 76, y + 22), fill=(12, 14, 20))
        draw.text((x + 9, y + 7), f"t={ts:05.2f}s", fill=(255, 232, 120), font=font)

    sheet.save(out, quality=90)
    return out


def build_strip_10fps(
    video_path: str | Path,
    t0: float,
    t1: float,
    out_jpg: str | Path,
    title: str,
    cols: int = 6,
    thumb_w: int = 320,
    thumb_h: int = 180,
) -> Path:
    """Build a standalone 10 fps transition inspection strip for visual QA."""
    vp = Path(video_path)
    out = Path(out_jpg)
    out.parent.mkdir(parents=True, exist_ok=True)

    n_steps = max(2, int(round((t1 - t0) * 10.0)) + 1)
    stamps = [round(t0 + i * 0.1, 3) for i in range(n_steps)]
    frames = _extract_rgb_frames(vp, stamps, thumb_w, thumb_h)

    rows = int(math.ceil(len(frames) / float(cols)))
    hdr_h = 40
    pad = 6
    sheet_w = cols * (thumb_w + pad) + pad
    sheet_h = hdr_h + rows * (thumb_h + pad) + pad
    sheet = Image.new("RGB", (sheet_w, sheet_h), (16, 18, 24))
    draw = ImageDraw.Draw(sheet)
    font = ImageFont.load_default()
    draw.text((12, 12), f"{title} | 10 fps strip ({t0:.2f}s - {t1:.2f}s)", fill=(240, 245, 255), font=font)

    for idx, (ts, im) in enumerate(zip(stamps, frames)):
        r = idx // cols
        c = idx % cols
        x = pad + c * (thumb_w + pad)
        y = hdr_h + pad + r * (thumb_h + pad)
        sheet.paste(im, (x, y))
        draw.rectangle((x + 4, y + 4, x + 74, y + 20), fill=(12, 14, 20))
        draw.text((x + 8, y + 6), f"{ts:05.2f}s", fill=(160, 255, 195), font=font)

    sheet.save(out, quality=90)
    return out


def build_micro_strip_30fps(
    ref_path: str | Path,
    cand_path: str | Path,
    t0: float,
    t1: float,
    out_jpg: str | Path,
    title: str,
    step_30fps: int = 1,
    cols: int = 10,
    thumb_w: int = 240,
    thumb_h: int = 135,
) -> Path:
    """Build Ref (top) vs Candidate (bottom) paired 30 fps micro-strip when --ref is supplied."""
    rp = Path(ref_path)
    cp = Path(cand_path)
    out = Path(out_jpg)
    out.parent.mkdir(parents=True, exist_ok=True)

    f0 = int(round(t0 * 30.0))
    f1 = int(round(t1 * 30.0))
    f_indices = list(range(f0, f1 + 1, max(1, step_30fps)))
    stamps = [fi / 30.0 for fi in f_indices]

    ref_ims = _extract_rgb_frames(rp, stamps, thumb_w, thumb_h)
    cand_ims = _extract_rgb_frames(cp, stamps, thumb_w, thumb_h)

    n = len(stamps)
    groups = int(math.ceil(n / float(cols)))
    hdr_h = 40
    pad = 6
    pair_h = thumb_h * 2 + 24
    sheet_w = cols * (thumb_w + pad) + pad
    sheet_h = hdr_h + groups * (pair_h + pad) + pad
    sheet = Image.new("RGB", (sheet_w, sheet_h), (16, 18, 24))
    draw = ImageDraw.Draw(sheet)
    font = ImageFont.load_default()
    draw.text((12, 12), f"{title} | Top=REF, Bottom=ENGINE | {t0:.2f}s-{t1:.2f}s (step={step_30fps}f @30fps)", fill=(240, 245, 255), font=font)

    for idx, (fi, ts, rim, cim) in enumerate(zip(f_indices, stamps, ref_ims, cand_ims)):
        g = idx // cols
        c = idx % cols
        x = pad + c * (thumb_w + pad)
        y = hdr_h + pad + g * (pair_h + pad)

        draw.rectangle((x, y, x + thumb_w, y + 18), fill=(32, 36, 48))
        draw.text((x + 6, y + 3), f"f{fi:03d} ({ts:.3f}s)", fill=(255, 236, 140), font=font)
        sheet.paste(rim, (x, y + 18))
        sheet.paste(cim, (x, y + 18 + thumb_h + 2))
        draw.rectangle((x + 2, y + 20, x + 32, y + 34), fill=(10, 10, 14))
        draw.text((x + 5, y + 22), "REF", fill=(160, 220, 255), font=font)
        draw.rectangle((x + 2, y + 20 + thumb_h + 2, x + 46, y + 34 + thumb_h + 2), fill=(10, 10, 14))
        draw.text((x + 5, y + 22 + thumb_h + 2), "ENG", fill=(160, 255, 190), font=font)

    sheet.save(out, quality=90)
    return out


def full_audit(
    cand_path: str | Path,
    out_dir: str | Path,
    ref_path: str | Path | None = None,
) -> dict[str, Any]:
    cp = Path(cand_path)
    od = Path(out_dir)
    od.mkdir(parents=True, exist_ok=True)

    probe = probe_video(cp)
    dur = float(probe["v_duration_s"])
    motion = analyze_motion_30fps(cp, max_dur_s=dur)
    vqa = run_video_qa(cp)

    sheet_2fps = build_contact_sheet_2fps(
        cp,
        od / "qa_sheet_2fps.jpg",
        max_dur_s=dur,
        title=f"Gainmotion #08 saas-product-launch - 2 FPS QA ({cp.name})",
    )
    strips_10fps: dict[str, str] = {}
    if dur >= 17.5:
        strips_10fps["iris_map"] = build_strip_10fps(
            cp, 0.70, 1.80, od / "qa_strip_10fps_iris_map.jpg", "Strip 1: Radar -> Sonar Iris -> Map", cols=6
        ).name
        strips_10fps["trail_tabs"] = build_strip_10fps(
            cp, 3.20, 6.50, od / "qa_strip_10fps_trail_tabs.jpg", "Strip 2: Bezier Trail -> 6 Web Tabs", cols=6
        ).name
        strips_10fps["phone_cards_lockup"] = build_strip_10fps(
            cp, 11.10, 17.80, od / "qa_strip_10fps_phone_cards_lockup.jpg", "Strip 3: 3D Phone -> Pastel Cards -> Lockup", cols=6
        ).name

    paired_strips: dict[str, str] = {}
    if ref_path is not None and Path(ref_path).exists():
        paired_strips["iris_map"] = build_micro_strip_30fps(
            ref_path, cp, 0.70, 1.60, od / "micro_30fps_iris_map.jpg", "Strip A: Opening -> Radar Iris -> Map", step_30fps=1, cols=10
        ).name
        paired_strips["trail_tabs"] = build_micro_strip_30fps(
            ref_path, cp, 3.20, 5.80, od / "micro_30fps_trail_tabs.jpg", "Strip B: Bezier Trail -> Scattered Tabs", step_30fps=2, cols=10
        ).name
        paired_strips["phone_cards_lockup"] = build_micro_strip_30fps(
            ref_path, cp, 11.10, 17.80, od / "micro_30fps_phone_cards.jpg", "Strip C: 3D Phone Orbit -> Cards -> Lockup", step_30fps=4, cols=10
        ).name

    summary = {
        "probe": probe,
        "motion_30fps": motion,
        "video_qa": vqa,
        "sheet_2fps": sheet_2fps.name,
        "strips_10fps": strips_10fps,
        "paired_micro_strips_30fps": paired_strips,
    }
    (od / "qa_metrics.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    return summary


def main() -> int:
    parser = argparse.ArgumentParser(description="Portable QA runner for Gainmotion Skill #08 (saas-product-launch)")
    parser.add_argument("--video", required=True, help="Rendered candidate MP4")
    parser.add_argument("--out-dir", required=True, help="Directory for QA sheets & qa_metrics.json")
    parser.add_argument("--ref", default=None, help="Optional reference MP4 for paired 30 fps micro-strips")
    args = parser.parse_args()

    res = full_audit(args.video, args.out_dir, ref_path=args.ref)
    print(json.dumps(res, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
