# [Modified by Gemini - 2026-12-05] Portable automated QA suite (ffprobe, video_qa, 30 fps 240x240 flow/jerk/luma, 8-panel ASCII hero, 2 fps sheet, & 10 fps transition strips)
"""Automated QA metrics, hero showcase, 2 fps contact sheet & 10 fps transition strips."""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path
from typing import Any

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont


def _ascii(text: str) -> str:
    return text.encode("ascii", "replace").decode("ascii")


def _find_video_qa() -> Path | None:
    here = Path(__file__).resolve()
    for parent in here.parents:
        cand = parent / "shared" / "tools" / "video_qa.py"
        if cand.is_file():
            return cand
    return None


def probe_video(video_path: Path) -> dict[str, Any]:
    raw = subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_format", "-show_streams", "-of", "json", str(video_path)]
    )
    info = json.loads(raw)
    v = next(s for s in info["streams"] if s["codec_type"] == "video")
    a = next(s for s in info["streams"] if s["codec_type"] == "audio")
    vdur = float(v.get("duration", info["format"]["duration"]))
    adur = float(a.get("duration", info["format"]["duration"]))
    return {
        "width": int(v["width"]),
        "height": int(v["height"]),
        "r_frame_rate": v["r_frame_rate"],
        "avg_frame_rate": v["avg_frame_rate"],
        "pix_fmt": v["pix_fmt"],
        "color_space": v.get("color_space"),
        "color_primaries": v.get("color_primaries"),
        "color_transfer": v.get("color_transfer"),
        "audio_codec": a.get("codec_name"),
        "audio_sample_rate": int(a.get("sample_rate", 0)),
        "audio_channels": int(a.get("channels", 0)),
        "video_dur_s": round(vdur, 6),
        "audio_dur_s": round(adur, 6),
        "av_drift_ms": round(abs(vdur - adur) * 1000.0, 3),
        "size_mb": round(video_path.stat().st_size / 1e6, 2),
    }


def run_video_qa(video_path: Path) -> dict[str, Any]:
    qa_script = _find_video_qa()
    if qa_script is None:
        return {"skipped": True, "failed": []}
    proc = subprocess.run(
        [sys.executable, "-I", "-B", str(qa_script), str(video_path)],
        capture_output=True,
        text=True,
        check=False,
    )
    try:
        data = json.loads(proc.stdout)
    except json.JSONDecodeError:
        return {"returncode": proc.returncode, "stdout": proc.stdout, "stderr": proc.stderr, "failed": ["parse_error"]}
    # Normalize key across both English (failed) and Indonesian (gagal) video_qa.py builds
    failed = data.get("failed", data.get("gagal", []))
    return {
        "failed": failed,
        "peak_db": data.get("peak_db", data.get("puncak_db")),
        "mean_db": data.get("mean_db", data.get("rata_db")),
        "longest_silence_s": data.get("longest_silence_s", data.get("sunyi_terpanjang_s")),
        "longest_still_s": data.get("longest_still_s", data.get("diam_terpanjang_s")),
        "longest_shot_s": data.get("longest_shot_s", data.get("shot_terpanjang_s")),
    }


def _decode_gray_grid(video_path: Path, fps: float, size: int = 240) -> np.ndarray:
    cmd = [
        "ffmpeg",
        "-v",
        "error",
        "-i",
        str(video_path),
        "-vf",
        f"fps={fps},scale={size}:{size}:flags=area",
        "-f",
        "rawvideo",
        "-pix_fmt",
        "gray",
        "pipe:1",
    ]
    raw = subprocess.check_output(cmd)
    n = len(raw) // (size * size)
    return np.frombuffer(raw[: n * size * size], dtype=np.uint8).reshape(n, size, size)


def measure_30fps_telemetry(video_path: Path) -> dict[str, Any]:
    """Unified 30 fps 240x240 telemetry (p90 optical flow, diff_cv, jerk & 10 fps center near_static)."""
    g30 = _decode_gray_grid(video_path, 30.0, 240)
    luma_per_frame = g30.mean(axis=(1, 2))
    diffs: list[float] = []
    flow_p90s: list[float] = []
    for i in range(1, len(g30)):
        prev, cur = g30[i - 1], g30[i]
        diffs.append(float(np.abs(cur.astype(np.float32) - prev.astype(np.float32)).mean()))
        fl = cv2.calcOpticalFlowFarneback(prev, cur, None, 0.5, 3, 15, 3, 5, 1.2, 0)
        mag = np.hypot(fl[..., 0], fl[..., 1])
        flow_p90s.append(float(np.percentile(mag, 90)))

    fl_arr = np.asarray(flow_p90s, dtype=np.float64)
    df_arr = np.asarray(diffs, dtype=np.float64)
    jerk = float(np.abs(np.diff(df_arr)).mean()) if len(df_arr) > 1 else 0.0

    g10 = _decode_gray_grid(video_path, 10.0, 240)
    ctr = g10[:, 48:192, 48:192].astype(np.float32)
    ctr_diffs = np.abs(np.diff(ctr, axis=0)).mean(axis=(1, 2))
    near_static_pct = float((ctr_diffs < 0.15).mean() * 100.0) if len(ctr_diffs) else 0.0

    return {
        "frames_30fps": int(len(g30)),
        "mean_luma": round(float(luma_per_frame.mean()), 2),
        "dark_lt10": int((luma_per_frame < 10.0).sum()),
        "white_gt242": int((luma_per_frame > 242.0).sum()),
        "pct_slow_flow_lt1_5": round(float((fl_arr < 1.5).mean() * 100.0), 2),
        "flow_p10": round(float(np.percentile(fl_arr, 10)), 3),
        "flow_p25": round(float(np.percentile(fl_arr, 25)), 3),
        "flow_p50": round(float(np.percentile(fl_arr, 50)), 3),
        "flow_p90": round(float(np.percentile(fl_arr, 90)), 3),
        "diff_cv": round(float(df_arr.std() / max(df_arr.mean(), 1e-6)), 3),
        "mean_jerk_30fps": round(jerk, 3),
        "pct_10fps_near_static_center_lt0_15": round(near_static_pct, 2),
    }


def _grab_frame(video_path: Path, t_sec: float, w: int, h: int) -> Image.Image:
    cmd = [
        "ffmpeg",
        "-v",
        "error",
        "-ss",
        f"{max(0.0, t_sec):.4f}",
        "-i",
        str(video_path),
        "-frames:v",
        "1",
        "-vf",
        f"scale={w}:{h}",
        "-f",
        "rawvideo",
        "-pix_fmt",
        "rgb24",
        "pipe:1",
    ]
    raw = subprocess.check_output(cmd)
    return Image.frombytes("RGB", (w, h), raw[: w * h * 3])


def build_contact_sheet(video_path: Path, out_path: Path, dur_s: float, fps: float = 2.0, cols: int = 10, tile: int = 180) -> None:
    times = [i / fps for i in range(int(dur_s * fps) + 1) if i / fps < dur_s - 0.02]
    rows = (len(times) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * tile, rows * tile), (16, 16, 18))
    dr = ImageDraw.Draw(sheet)
    f = ImageFont.load_default()
    for idx, ts in enumerate(times):
        r, c = divmod(idx, cols)
        frame = _grab_frame(video_path, ts, tile, tile)
        sheet.paste(frame, (c * tile, r * tile))
        dr.rectangle((c * tile, r * tile, c * tile + 56, r * tile + 14), fill=(0, 0, 0))
        dr.text((c * tile + 4, r * tile + 2), _ascii(f"{ts:05.2f}s"), fill=(255, 255, 255), font=f)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out_path, quality=90)


def build_hero_grid(video_path: Path, out_path: Path, panels: list[tuple[float, str]], tile: int = 380) -> None:
    cols, rows = 4, 2
    hdr = 26
    sheet = Image.new("RGB", (cols * tile, rows * (tile + hdr)), (14, 14, 18))
    dr = ImageDraw.Draw(sheet)
    f = ImageFont.load_default()
    for idx, (ts, label) in enumerate(panels[:8]):
        r, c = divmod(idx, cols)
        x0, y0 = c * tile, r * (tile + hdr)
        dr.rectangle((x0, y0, x0 + tile, y0 + hdr), fill=(24, 24, 30))
        dr.text((x0 + 8, y0 + 7), _ascii(f"{ts:05.2f}s - {label}"), fill=(242, 244, 248), font=f)
        sheet.paste(_grab_frame(video_path, ts, tile, tile), (x0, y0 + hdr))
    out_path.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out_path, quality=92)


def build_10fps_strip(video_path: Path, out_path: Path, t_start: float, count: int = 10, tile: int = 180, title: str = "") -> None:
    hdr = 24
    strip = Image.new("RGB", (count * tile, tile + hdr), (16, 16, 20))
    dr = ImageDraw.Draw(strip)
    f = ImageFont.load_default()
    dr.text((8, 6), _ascii(title), fill=(240, 242, 246), font=f)
    for i in range(count):
        ts = t_start + i * 0.10
        x0 = i * tile
        strip.paste(_grab_frame(video_path, ts, tile, tile), (x0, hdr))
        dr.rectangle((x0, hdr, x0 + 52, hdr + 14), fill=(0, 0, 0))
        dr.text((x0 + 3, hdr + 2), _ascii(f"{ts:05.2f}s"), fill=(255, 255, 255), font=f)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    strip.save(out_path, quality=91)


def audit_video(
    video_path: Path,
    out_json: Path | None = None,
    sheet_2fps: Path | None = None,
    hero_out: Path | None = None,
    strips_dir: Path | None = None,
    hero_panels: list[tuple[float, str]] | None = None,
    strip_cues: list[tuple[str, float, str]] | None = None,
) -> dict[str, Any]:
    probe = probe_video(video_path)
    vqa = run_video_qa(video_path)
    tele = measure_30fps_telemetry(video_path)
    dur = probe["video_dur_s"]

    gates = {
        "even_resolution": probe["width"] % 2 == 0 and probe["height"] % 2 == 0,
        "cfr_60fps": probe["r_frame_rate"] == "60/1" and probe["avg_frame_rate"] == "60/1",
        "bt709_full": probe["pix_fmt"] == "yuv420p"
        and probe["color_space"] == "bt709"
        and probe["color_primaries"] == "bt709"
        and probe["color_transfer"] == "bt709",
        "aac_stereo_44k1": probe["audio_codec"] == "aac" and probe["audio_sample_rate"] == 44100 and probe["audio_channels"] == 2,
        "av_drift_ok": probe["av_drift_ms"] <= 15.0,
        "video_qa_pass": len(vqa.get("failed", [])) == 0,
        "peak_below_minus2db": (vqa.get("peak_db") is None) or (float(vqa["peak_db"]) <= -1.95),
        "slow_flow_ok": tele["pct_slow_flow_lt1_5"] <= 28.0,
        "jerk_smooth": tele["mean_jerk_30fps"] <= 2.4,
        "near_static_ok": tele["pct_10fps_near_static_center_lt0_15"] <= 3.0,
        "no_white_blowout": tele["white_gt242"] <= 2,
    }
    report = {
        "video": str(video_path.name),
        "probe": probe,
        "video_qa": vqa,
        "telemetry_30fps": tele,
        "gates": gates,
        "passed": int(sum(gates.values())),
        "total": int(len(gates)),
        "all_pass": all(gates.values()),
    }

    if out_json:
        out_json.parent.mkdir(parents=True, exist_ok=True)
        out_json.write_text(json.dumps(report, indent=2), encoding="utf-8")
    if sheet_2fps:
        build_contact_sheet(video_path, sheet_2fps, dur)
    if hero_out:
        default_panels = [
            (dur * 0.025, "Desktop & Spotify"),
            (dur * 0.125, "Google Pill Track"),
            (dur * 0.285, "VS Code IDE"),
            (dur * 0.375, "Atlas Medallion"),
            (dur * 0.461, "Horizon Mirror Split"),
            (dur * 0.677, "Monument Ring"),
            (dur * 0.765, "Editorial Press"),
            (dur * 0.964, "Living Desk Pullback"),
        ]
        build_hero_grid(video_path, hero_out, hero_panels or default_panels)
    if strips_dir:
        cues = strip_cues or [
            ("qa_strip_10fps_desktop_google.jpg", max(0.0, dur * 0.030), "Strip A - Desktop Whip & Google Pill"),
            ("qa_strip_10fps_horizon_quick.jpg", max(0.0, dur * 0.440), "Strip B - Horizon Split & Quick Settings"),
            ("qa_strip_10fps_living_desk.jpg", max(0.0, dur * 0.942), "Strip C - Living Newspaper Desk Pullback"),
        ]
        for fname, ts, title in cues:
            build_10fps_strip(video_path, strips_dir / fname, ts, count=10, title=title)

    return report


def main() -> None:
    ap = argparse.ArgumentParser(description="Run automated QA & generate visual proof sheets.")
    ap.add_argument("--video", required=True)
    ap.add_argument("--out-json")
    ap.add_argument("--sheet-2fps")
    ap.add_argument("--hero-out")
    ap.add_argument("--strips-dir")
    args = ap.parse_args()
    res = audit_video(
        Path(args.video),
        Path(args.out_json) if args.out_json else None,
        Path(args.sheet_2fps) if args.sheet_2fps else None,
        Path(args.hero_out) if args.hero_out else None,
        Path(args.strips_dir) if args.strips_dir else None,
    )
    print(json.dumps(res, indent=2))
    if not res["all_pass"]:
        sys.exit(1)


if __name__ == "__main__":
    main()
