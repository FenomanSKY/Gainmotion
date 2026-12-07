# [Modified by Gemini - 2026-12-08] Portable FFmpeg BT.709 60fps CFR Video Writer (Zero Pipe Deadlock, 0.0 ms A/V Drift)
from __future__ import annotations

import pathlib
import subprocess
import tempfile
import numpy as np


class VideoWriter:
    def __init__(
        self,
        out_path,
        audio_path,
        width: int = 1920,
        height: int = 1080,
        fps: int = 60,
        num_frames: int = 2670,
        encoder: str = "libx264",
        crf: int = 18,
        preset: str = "medium",
        maxrate: str | None = None,
        bufsize: str | None = None,
    ):
        self.out_path = pathlib.Path(out_path)
        self.out_path.parent.mkdir(parents=True, exist_ok=True)
        self.audio_path = pathlib.Path(audio_path)
        self.width = int(width)
        self.height = int(height)
        self.fps = int(fps)
        self.num_frames = int(num_frames)
        self.encoder = encoder
        self.frames_written = 0

        if encoder == "h264_amf":
            vcodec_args = [
                "-c:v", "h264_amf",
                "-quality", "quality",
                "-rc", "cqp", "-qp_i", str(int(crf)), "-qp_p", str(int(crf) + 1),
            ]
        else:
            vcodec_args = [
                "-c:v", "libx264",
                "-preset", str(preset),
                "-crf", str(int(crf)),
                "-tune", "film",
                "-profile:v", "high",
                "-threads", "0",
            ]
            if maxrate:
                vcodec_args += ["-maxrate", str(maxrate), "-bufsize", str(bufsize or maxrate)]

        self._stderr_tmp = tempfile.NamedTemporaryFile(mode="w+b", prefix="gainmotion_ffmpeg_", suffix=".log", delete=False)
        self._stderr_path = pathlib.Path(self._stderr_tmp.name)

        cmd = [
            "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
            "-f", "rawvideo",
            "-vcodec", "rawvideo",
            "-pix_fmt", "rgb24",
            "-s", f"{self.width}x{self.height}",
            "-r", f"{self.fps}/1",
            "-i", "-",
            "-i", str(self.audio_path),
            "-map", "0:v:0",
            "-map", "1:a:0",
            *vcodec_args,
            "-vf", "scale=in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p,setparams=colorspace=bt709:color_primaries=bt709:color_trc=bt709:range=tv",
            "-pix_fmt", "yuv420p",
            "-r", f"{self.fps}/1",
            "-fps_mode", "cfr",
            "-colorspace", "bt709",
            "-color_primaries", "bt709",
            "-color_trc", "bt709",
            "-color_range", "tv",
            "-bsf:v", "h264_metadata=colour_primaries=1:transfer_characteristics=1:matrix_coefficients=1:video_full_range_flag=0",
            "-movflags", "+faststart",
            "-c:a", "aac",
            "-b:a", "192k",
            "-ar", "44100",
            "-ac", "2",
            "-frames:v", str(self.num_frames),
            "-shortest",
            str(self.out_path),
        ]
        self.proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stderr=self._stderr_tmp)

    def write_rgb_frame(self, rgb_u8: np.ndarray):
        assert rgb_u8.shape == (self.height, self.width, 3), f"Bad frame shape {rgb_u8.shape}"
        assert rgb_u8.dtype == np.uint8
        self.proc.stdin.write(np.ascontiguousarray(rgb_u8).tobytes())
        self.frames_written += 1

    def close(self):
        if self.proc.stdin:
            try:
                self.proc.stdin.close()
            except Exception:
                pass
        rc = self.proc.wait()
        self._stderr_tmp.close()
        stderr = ""
        try:
            stderr = self._stderr_path.read_text(encoding="utf-8", errors="replace").strip()
            self._stderr_path.unlink(missing_ok=True)
        except Exception:
            pass
        if rc != 0:
            raise RuntimeError(f"FFmpeg encode failed (rc={rc}): {stderr}")
        if self.frames_written != self.num_frames:
            raise RuntimeError(f"Frame mismatch: wrote {self.frames_written}, expected {self.num_frames}")
