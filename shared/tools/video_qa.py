#!/usr/bin/env python3
# [Modified by Gemini - 2026-12-02] Global English Video & Audio Continuity QA Script
"""
Automated video & audio QA check before shipping any rendered video.
Requires Python 3, NumPy, and FFmpeg on PATH.

Usage:
  python video_qa.py <video.mp4> [--long]
    --long : apply long-form thresholds even if clip duration is under 70 s

Note: These metrics measure silence, loudness headroom, frozen frames, and cut rhythm;
they complement (never replace) visual contact-sheet inspection and human listening.
"""
import json
import subprocess
import sys
import numpy as np


def run_ffmpeg(args: list[str]) -> bytes:
    return subprocess.run(args, capture_output=True, check=True).stdout


def longest_run(mask: np.ndarray, dt: float) -> tuple[float, float]:
    best = cur = 0
    start_idx = 0
    for idx, flag in enumerate(mask):
        cur = cur + 1 if flag else 0
        if cur > best:
            best = cur
            start_idx = idx - cur + 1
    return round(best * dt, 2), round(start_idx * dt, 2)


def main() -> int:
    if len(sys.argv) < 2:
        print("Usage: python video_qa.py <video.mp4> [--long]", file=sys.stderr)
        return 1

    video_path = sys.argv[1]
    sr, fps, gw, gh = 22050, 6, 160, 90

    raw_audio = run_ffmpeg(
        ["ffmpeg", "-v", "error", "-i", video_path, "-ac", "1", "-ar", str(sr), "-f", "s16le", "-"]
    )
    audio = np.frombuffer(raw_audio, dtype=np.int16).astype(np.float64) / 32768.0
    hop = sr // 20
    rms = np.array([np.sqrt(np.mean(audio[i : i + hop] ** 2)) for i in range(0, len(audio) - hop, hop)])
    db = 20.0 * np.log10(np.maximum(rms, 1e-6))
    longest_silence_s, silence_start_s = longest_run(db < -45.0, 0.05)
    loud_segments = db[db > np.percentile(db, 70)]

    raw_gray = run_ffmpeg(
        [
            "ffmpeg",
            "-v",
            "error",
            "-i",
            video_path,
            "-vf",
            f"fps={fps},scale={gw}:{gh},format=gray",
            "-f",
            "rawvideo",
            "-",
        ]
    )
    frames = np.frombuffer(raw_gray, dtype=np.uint8)
    frames = frames[: len(frames) // (gw * gh) * gw * gh].reshape(-1, gh, gw).astype(np.float32)
    diffs = np.abs(np.diff(frames, axis=0)).mean(axis=(1, 2))
    longest_still_s, still_start_s = longest_run(diffs < 0.25, 1.0 / fps)
    cuts = np.where(diffs > 12.0)[0]
    edges = np.concatenate(([0], cuts, [len(diffs)]))
    shots = np.diff(edges) / fps
    longest_shot_idx = int(np.argmax(shots))

    is_short = frames.shape[0] / fps < 70.0 and "--long" not in sys.argv
    report = {
        "duration_s": round(len(audio) / sr, 1),
        "peak_db": round(float(20.0 * np.log10(np.abs(audio).max() or 1e-6)), 1),
        "mean_db": round(float(20.0 * np.log10(np.sqrt(np.mean(audio**2)) or 1e-6)), 1),
        "loud_part_db": round(float(np.mean(loud_segments)), 1),
        "longest_silence_s": longest_silence_s,
        "silence_start_s": silence_start_s,
        "silence_pct": round(float((db < -45.0).mean() * 100.0), 1),
        "longest_still_s": longest_still_s,
        "still_start_s": still_start_s,
        "cut_count": int(len(cuts)),
        "longest_shot_s": round(float(shots[longest_shot_idx]), 1),
        "longest_shot_start_s": round(float(edges[longest_shot_idx] / fps), 1),
    }

    limits = {
        "longest_silence_s": 1.0,
        "longest_still_s": 2.0 if is_short else 3.0,
        "longest_shot_s": 12.0 if is_short else 25.0,
    }
    failed = [key for key, limit in limits.items() if report[key] > limit]
    if report["peak_db"] > -0.5:
        failed.append("peak_db")
    if report["silence_pct"] > 3.0:
        failed.append("silence_pct")

    report["limits"] = limits
    report["failed"] = failed
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
