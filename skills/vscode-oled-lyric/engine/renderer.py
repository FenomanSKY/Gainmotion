# [Modified by Gemini - 2026-12-03] Multithreaded CLI video renderer and FFmpeg H.264 BT.709 + AAC muxer for Gainmotion Skill #02
"""
Generic Data-Driven VS Code 3D Kinetic Code-Lyric Renderer CLI.
Uses thread-local OpenCV/Pillow workers (zero Windows process-spawn or pickle IPC overhead)
streaming raw bgr24 frames directly into FFmpeg H.264 BT.709 + AAC 192k.

Usage:
  python renderer.py --config <song.json> --output <out.mp4> [--fps 60] [--width 1080] [--height 1920]
                     [--audio <wav>] [--workers 4] [--preview-times 0.3,4.3,14.3 --preview-dir <dir>]
"""
from __future__ import annotations

import argparse
import concurrent.futures
import json
import os
import subprocess
import sys
import threading
import time
from pathlib import Path
from typing import List, Optional

import cv2

sys.path.insert(0, str(Path(__file__).resolve().parent))

from camera import AdditiveCameraRig
from editor_canvas import VSCodeCanvasRenderer
from postfx import OpticalPostProcessor
from schema import CompiledProject, evaluate_typing_state, load_project


class _ThreadWorkerState:
    def __init__(self, project: CompiledProject, width: int, height: int, fps: float) -> None:
        self.project = project
        self.fps = fps
        self.canvas = VSCodeCanvasRenderer(project)
        self.camera = AdditiveCameraRig(project, self.canvas.metrics, out_w=width, out_h=height)
        self.postfx = OpticalPostProcessor(out_w=width, out_h=height)

    def render_frame(self, frame_idx: int) -> bytes:
        t = frame_idx / self.fps
        caret = evaluate_typing_state(self.project, t)
        cam = self.camera.evaluate(t, fps=self.fps)
        H, H_inv = self.camera.compute_homography(cam)
        roi = self.postfx.visible_canvas_roi(H_inv, self.canvas.canvas_w, self.canvas.canvas_h)
        canvas_rgb = self.canvas.render_canvas(t, caret, macro_factor=cam.macro_factor, visible_roi=roi)

        rem = self.project.duration_sec - t
        fade_mult = 1.0
        if self.project.fade_out_sec > 0.0 and rem < self.project.fade_out_sec:
            u = max(0.0, min(1.0, rem / self.project.fade_out_sec))
            fade_mult = u * u * (3.0 - 2.0 * u)

        bgr = self.postfx.process_frame(canvas_rgb, H, H_inv, cam, frame_idx=frame_idx, fade_mult=fade_mult)
        return bgr.tobytes()


def render_preview_frames(
    config_path: Path,
    times: List[float],
    out_dir: Path,
    width: int,
    height: int,
    fps: float,
) -> List[Path]:
    out_dir.mkdir(parents=True, exist_ok=True)
    proj = load_project(config_path)
    canvas = VSCodeCanvasRenderer(proj)
    cam_rig = AdditiveCameraRig(proj, canvas.metrics, out_w=width, out_h=height)
    post = OpticalPostProcessor(out_w=width, out_h=height)
    saved: List[Path] = []
    for t in times:
        t_clamped = max(0.0, min(proj.duration_sec - 1e-3, t))
        fi = int(round(t_clamped * fps))
        caret = evaluate_typing_state(proj, t_clamped)
        cam = cam_rig.evaluate(t_clamped, fps=fps)
        H, H_inv = cam_rig.compute_homography(cam)
        roi = post.visible_canvas_roi(H_inv, canvas.canvas_w, canvas.canvas_h)
        canvas_rgb = canvas.render_canvas(t_clamped, caret, macro_factor=cam.macro_factor, visible_roi=roi)
        rem = proj.duration_sec - t_clamped
        fade_mult = 1.0
        if proj.fade_out_sec > 0.0 and rem < proj.fade_out_sec:
            u = max(0.0, min(1.0, rem / proj.fade_out_sec))
            fade_mult = u * u * (3.0 - 2.0 * u)
        bgr = post.process_frame(canvas_rgb, H, H_inv, cam, frame_idx=fi, fade_mult=fade_mult)
        p = out_dir / f"preview_{t_clamped:05.2f}s.png"
        cv2.imwrite(str(p), bgr)
        saved.append(p)
    return saved


def render_video(
    config_path: Path,
    output_path: Path,
    width: int = 1080,
    height: int = 1920,
    fps: int = 60,
    audio_override: Optional[Path] = None,
    workers: int = 4,
    crf: int = 17,
    preset: str = "medium",
) -> dict:
    t0 = time.perf_counter()
    proj = load_project(config_path)
    total_frames = int(round(proj.duration_sec * fps))
    output_path.parent.mkdir(parents=True, exist_ok=True)

    audio_path: Optional[Path] = audio_override
    if audio_path is None and proj.audio_path:
        ap = Path(proj.audio_path)
        if ap.exists():
            audio_path = ap

    cmd = [
        "ffmpeg",
        "-y",
        "-loglevel",
        "error",
        "-f",
        "rawvideo",
        "-vcodec",
        "rawvideo",
        "-pix_fmt",
        "bgr24",
        "-s",
        f"{width}x{height}",
        "-r",
        str(fps),
        "-i",
        "-",
    ]
    if audio_path is not None:
        cmd.extend(["-i", str(audio_path), "-map", "0:v:0", "-map", "1:a:0"])
    cmd.extend(
        [
            "-c:v",
            "libx264",
            "-preset",
            preset,
            "-crf",
            str(crf),
            "-pix_fmt",
            "yuv420p",
            "-colorspace",
            "bt709",
            "-color_primaries",
            "bt709",
            "-color_trc",
            "bt709",
            "-color_range",
            "tv",
        ]
    )
    if audio_path is not None:
        cmd.extend([
            "-af",
            "alimiter=limit=0.76:attack=2:release=40:level=disabled",
            "-c:a",
            "aac",
            "-b:a",
            "192k",
            "-ar",
            "48000",
            "-shortest",
        ])
    cmd.extend(["-movflags", "+faststart", str(output_path)])

    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stderr=subprocess.PIPE)
    assert proc.stdin is not None

    workers = max(1, min(workers, os.cpu_count() or 4))
    # Configure OpenCV internal threading evenly per worker thread
    cv2.setNumThreads(max(1, (os.cpu_count() or 4) // workers))

    tls = threading.local()

    def _get_worker() -> _ThreadWorkerState:
        w = getattr(tls, "state", None)
        if w is None:
            w = _ThreadWorkerState(proj, width, height, float(fps))
            tls.state = w
        return w

    def _render_chunk(indices: List[int]) -> List[bytes]:
        w = _get_worker()
        return [w.render_frame(i) for i in indices]

    chunk_size = 6
    chunks = [list(range(i, min(total_frames, i + chunk_size))) for i in range(0, total_frames, chunk_size)]

    rendered = 0
    last_log = time.perf_counter()

    try:
        if workers == 1:
            w = _get_worker()
            for ch in chunks:
                for fi in ch:
                    proc.stdin.write(w.render_frame(fi))
                rendered += len(ch)
                now = time.perf_counter()
                if now - last_log >= 4.0 or rendered == total_frames:
                    el = now - t0
                    print(f"  [{rendered:4d}/{total_frames}] {rendered / max(1e-3, el):5.1f} fps | {el:5.1f}s", flush=True)
                    last_log = now
        else:
            with concurrent.futures.ThreadPoolExecutor(max_workers=workers) as ex:
                max_inflight = workers * 2
                pending = []
                it = iter(chunks)
                for _ in range(max_inflight):
                    try:
                        pending.append(ex.submit(_render_chunk, next(it)))
                    except StopIteration:
                        break
                while pending:
                    fut = pending.pop(0)
                    frames_bytes = fut.result()
                    for fb in frames_bytes:
                        proc.stdin.write(fb)
                    rendered += len(frames_bytes)
                    try:
                        pending.append(ex.submit(_render_chunk, next(it)))
                    except StopIteration:
                        pass
                    now = time.perf_counter()
                    if now - last_log >= 4.0 or rendered == total_frames:
                        el = now - t0
                        print(f"  [{rendered:4d}/{total_frames}] {rendered / max(1e-3, el):5.1f} fps | {el:5.1f}s", flush=True)
                        last_log = now
    finally:
        proc.stdin.close()
        stderr_out = proc.stderr.read().decode("utf-8", errors="replace") if proc.stderr else ""
        ret = proc.wait()

    if ret != 0:
        raise RuntimeError(f"FFmpeg exited with code {ret}: {stderr_out}")

    elapsed = time.perf_counter() - t0
    return {
        "output": str(output_path),
        "width": width,
        "height": height,
        "fps": fps,
        "frames": total_frames,
        "duration_sec": round(total_frames / fps, 3),
        "audio": str(audio_path) if audio_path else None,
        "workers": workers,
        "render_sec": round(elapsed, 2),
        "throughput_fps": round(total_frames / max(1e-3, elapsed), 2),
        "size_mb": round(output_path.stat().st_size / (1024 * 1024), 2),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Gainmotion Skill #02: VS Code 3D OLED Kinetic Lyric Engine")
    parser.add_argument("--config", required=True, help="Path to song JSON config")
    parser.add_argument("--output", help="Output MP4 file path")
    parser.add_argument("--width", type=int, default=1080)
    parser.add_argument("--height", type=int, default=1920)
    parser.add_argument("--fps", type=int, default=60, choices=[30, 60, 120])
    parser.add_argument("--audio", help="Optional override path to audio WAV/MP3")
    parser.add_argument("--workers", type=int, default=4)
    parser.add_argument("--crf", type=int, default=17)
    parser.add_argument("--preset", default="medium")
    parser.add_argument("--preview-times", help="Comma-separated seconds to export PNG previews instead of full MP4")
    parser.add_argument("--preview-dir", help="Directory for preview PNGs")
    args = parser.parse_args()

    cfg_path = Path(args.config).resolve()
    if args.preview_times:
        times = [float(x.strip()) for x in args.preview_times.split(",") if x.strip()]
        pdir = Path(args.preview_dir or (cfg_path.parent / "previews")).resolve()
        saved = render_preview_frames(cfg_path, times, pdir, args.width, args.height, float(args.fps))
        print(json.dumps({"previews": [str(p) for p in saved]}, indent=2))
        return

    if not args.output:
        parser.error("--output is required when --preview-times is not set")

    stats = render_video(
        config_path=cfg_path,
        output_path=Path(args.output).resolve(),
        width=args.width,
        height=args.height,
        fps=args.fps,
        audio_override=Path(args.audio).resolve() if args.audio else None,
        workers=args.workers,
        crf=args.crf,
        preset=args.preset,
    )
    print(json.dumps(stats, indent=2))


if __name__ == "__main__":
    main()
