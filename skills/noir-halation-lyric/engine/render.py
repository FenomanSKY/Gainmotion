"""[Modified by Gemini - 2026-12-05] Noir Halation v2 3D One-Take film renderer. Paths in a score are relative to that score."""
import argparse
from collections import deque
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import time

import cv2
import numpy as np

_HERE = str(Path(__file__).resolve().parent)
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)

from gpu import Studio
from score import load_score


def ff(args, **kwargs):
    return subprocess.run(
        ["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", *map(str, args)],
        check=True,
        **kwargs,
    )


def master_audio(cfg, out):
    sr = 44100
    data = ff(
        ["-i", cfg["audio_path"], "-vn", "-ac", 2, "-ar", sr, "-t", cfg["duration_s"], "-f", "f32le", "-"],
        capture_output=True,
    ).stdout
    pcm = np.frombuffer(data, "<f4").reshape(-1, 2)
    samples = round(cfg["duration_s"] * sr)
    if not len(pcm):
        raise ValueError("Empty audio")
    if len(pcm) < samples:
        pcm = np.pad(pcm, ((0, samples - len(pcm)), (0, 0)))
    peak = np.max(np.abs(pcm))
    if peak <= 1e-8:
        raise ValueError("Silent audio")
    target = 10 ** (-2.5 / 20)
    gain_db = float(20 * np.log10(target / peak))
    low = high = None
    best_error = float("inf")
    best_bytes = None
    best_peak = None
    # Calibrate after actual AAC lossy encode; limiter latency is compensated before trimming.
    for _ in range(12):
        gain = 10 ** (gain_db / 20)
        ff(
            [
                "-f", "f32le", "-ar", sr, "-ac", 2, "-i", "-",
                "-af", f"volume={gain:.9f},alimiter=limit=0.85:attack=3:release=55:level=0:latency=1,apad,atrim=end_sample={samples}",
                "-ar", sr, "-c:a", "aac", "-b:a", "192k", out,
            ],
            input=pcm[:samples].tobytes(),
        )
        decoded = ff(["-i", out, "-f", "f32le", "-"], capture_output=True).stdout
        observed = float(np.abs(np.frombuffer(decoded, "<f4")).max())
        observed_db = float(20 * np.log10(observed))
        mono = ff(["-i", out, "-ac", 1, "-ar", 22050, "-f", "s16le", "-"], capture_output=True).stdout
        mono_peak = float(np.max(np.abs(np.frombuffer(mono, "<i2").astype(np.float64)))) / 32768
        mono_db = float(20 * np.log10(max(mono_peak, 1e-9)))
        aim = -2.5 + min(0.82, max(0.0, (observed_db - mono_db) / 2))
        error = observed_db - aim
        score = abs(error) + (10.0 if not -3.5 <= observed_db <= -1.5 else 0.0)
        if score < best_error:
            best_error, best_peak, best_bytes = score, observed_db, out.read_bytes()
        if abs(error) < 0.14 or (abs(error) < 0.25 and -3.45 <= mono_db <= -1.55):
            break
        if error > 0:
            high = gain_db
        else:
            low = gain_db
        gain_db = (low + high) / 2 if low is not None and high is not None else gain_db - error
    if not -3.5 <= best_peak <= -1.5:
        raise ValueError(f"Could not calibrate decoded AAC peak ({best_peak:.3f} dB)")
    out.write_bytes(best_bytes)
    return best_peak


def preview_frames(cfg):
    times = set()
    for seg in cfg["segments"]:
        start, end = seg["start_s"], seg["end_s"]
        times.add((start + end) * 0.5)
        for item in seg.get("words", []) + seg.get("clips", []) + seg.get("beats", []) + seg.get("lines", []) + seg.get("captions", []):
            if "start_s" in item and "end_s" in item:
                times.add((item["start_s"] + item["end_s"]) * 0.5)
            if item.get("split_invert"):
                times.add(item["split_invert"]["start_s"] + 0.016)
        if seg.get("climax_invert"):
            times.add(seg["climax_invert"]["start_s"] + 0.016)
    return sorted({min(round(cfg["duration_s"] * cfg["fps"]) - 1, max(0, round(t * cfg["fps"]))) for t in times})


def encoder_options(renderer, size, mode="auto", crf=19):
    software = [
        "-c:v", "libx264", "-preset", "medium", "-crf", str(crf), "-threads:v", "4",
        "-x264-params", "colorprim=bt709:transfer=bt709:colormatrix=bt709",
    ]
    if mode == "x264" or (mode == "auto" and ("radeon" not in renderer.lower() or min(size) < 256)):
        return software
    hardware = [
        "-c:v", "h264_amf", "-usage", "transcoding", "-quality", "balanced",
        "-rc", "cqp", "-qp_i", str(crf), "-qp_p", str(crf + 2), "-profile:v", "high",
    ]
    check = subprocess.run(
        [
            "ffmpeg", "-v", "error", "-f", "lavfi", "-i", f"color=size={size[0]}x{size[1]}:rate=60",
            "-frames:v", "1", *hardware, "-f", "null", "-",
        ],
        capture_output=True,
    )
    return hardware if check.returncode == 0 else software


def render(cfg, out, qa_dir, previews=False, encoder_mode="auto", crf=19):
    start = time.perf_counter()
    studio = Studio(cfg)
    try:
        if previews:
            qa_dir = qa_dir or out.parent / (out.stem + "_previews")
            qa_dir.mkdir(exist_ok=True, parents=True)
            for i in preview_frames(cfg):
                studio.render(i, True).save(qa_dir / f"frame_{i:05d}.png")
            return
        out.parent.mkdir(exist_ok=True, parents=True)
        with tempfile.TemporaryDirectory(prefix=".darkroom3d-", dir=out.parent) as tmp:
            audio = Path(tmp) / "master.m4a"
            peak = master_audio(cfg, audio)
            encoded = Path(tmp) / "picture.mp4"
            encoder = encoder_options(studio.ctx.info["GL_RENDERER"], studio.size, encoder_mode, crf)
            args = [
                "ffmpeg", "-nostdin", "-v", "error", "-y",
                "-f", "rawvideo", "-pixel_format", "yuv420p",
                "-video_size", f"{cfg['width']}x{cfg['height']}",
                "-framerate", str(cfg["fps"]), "-i", "pipe:0",
                "-i", str(audio), "-map", "0:v:0", "-map", "1:a:0",
                "-vf", "setparams=range=limited:color_primaries=bt709:color_trc=bt709:colorspace=bt709",
                *encoder, "-fps_mode", "cfr", "-r", str(cfg["fps"]),
                "-pix_fmt", "yuv420p", "-colorspace", "bt709", "-color_trc", "bt709",
                "-color_primaries", "bt709", "-color_range", "tv",
                "-c:a", "copy", "-movflags", "+faststart", str(encoded),
            ]
            count = round(cfg["duration_s"] * cfg["fps"])
            with subprocess.Popen(args, stdin=subprocess.PIPE) as pipe:
                try:
                    with ThreadPoolExecutor(max_workers=1) as writer:
                        queue = deque()
                        for i in range(count):
                            if len(queue) >= 3:
                                queue.popleft().result()
                            queue.append(writer.submit(pipe.stdin.write, studio.render(i)))
                            if i and i % 240 == 0:
                                print(f"{i}/{count}", flush=True)
                        for job in queue:
                            job.result()
                    pipe.stdin.close()
                    if pipe.wait():
                        raise RuntimeError("FFmpeg encoding failed")
                except BaseException:
                    pipe.kill()
                    raise
            encoded.replace(out)
        if qa_dir is not None:
            qa_dir.mkdir(exist_ok=True, parents=True)
            cap = cv2.VideoCapture(str(out))
            try:
                for i in preview_frames(cfg):
                    cap.set(cv2.CAP_PROP_POS_FRAMES, i)
                    ok, frame = cap.read()
                    if not ok or not cv2.imwrite(str(qa_dir / f"frame_{i:05d}.png"), frame):
                        raise IOError(f"Could not save keyframe {i}")
            finally:
                cap.release()
    finally:
        studio.close()
    print(
        json.dumps(
            dict(
                file=str(out),
                frames=count,
                encoder=encoder[1],
                camera_mode=cfg["camera_mode"],
                extrude_depth=cfg["extrude_depth"],
                elapsed_s=round(time.perf_counter() - start, 2),
                audio_peak_db=round(peak, 3),
            )
        ),
        flush=True,
    )


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--manifest", required=True, type=Path)
    p.add_argument("--out", required=True, type=Path)
    p.add_argument("--qa-dir", type=Path)
    p.add_argument("--previews-only", action="store_true")
    p.add_argument("--encoder", choices=("auto", "x264", "amf"), default="x264")
    p.add_argument("--crf", type=int, default=19)
    a = p.parse_args()
    cfg = load_score(a.manifest, a.previews_only)
    render(cfg, a.out, a.qa_dir, a.previews_only, a.encoder, a.crf)


if __name__ == "__main__":
    main()
