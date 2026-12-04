#!/usr/bin/env python3
# [Modified by Gemini - 2026-12-04] Gainmotion Skill #06 (kinetic-3d-sculpture) — OpenGL 3.3 CLI Renderer with Preview Sheet & Full 6x Shutter MP4 Export
"""Render an animated 3D kinetic typography sculpture from a JSON manifest."""
import argparse
from bisect import bisect_right
import math
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import time

# Support isolated mode (python -I) from any working directory
_ENGINE_DIR = str(Path(__file__).resolve().parent)
if _ENGINE_DIR not in sys.path:
    sys.path.insert(0, _ENGINE_DIR)

import moderngl as gl
import numpy as np
from PIL import Image, ImageDraw, ImageFont

from geometry import build_dust, build_glyphs, build_text
from scene import Scene, load_manifest, rgb
import shaders


class Renderer:
    def __init__(self, config: dict):
        self.cfg = config
        self.scene = Scene(config)
        self.w, self.h = config["resolution"]
        self.samples = int(config.get("subframes", 6))
        if not 1 <= self.samples <= 8:
            raise ValueError("subframes must be between 1 and 8")
        self.ctx = gl.create_standalone_context(require=330)
        ctx = self.ctx
        print(f"GPU {ctx.info['GL_RENDERER']}, {self.samples} shutter samples", flush=True)
        self.text = ctx.program(vertex_shader=shaders.TEXT_VERTEX, fragment_shader=shaders.TEXT_FRAGMENT)
        atlas, glyphs = build_glyphs(self.scene)
        layers, gh, gw = atlas.shape
        self.atlas = ctx.texture_array((gw, gh, layers), 1, atlas.tobytes())
        self.atlas.build_mipmaps()
        self.atlas.filter = (gl.LINEAR_MIPMAP_LINEAR, gl.LINEAR)
        self.atlas.repeat_x = self.atlas.repeat_y = False
        self.text["glyphs"] = self.samples
        # Preserve dense visible Stacko tower behind the active line while keeping hero letters crisp.
        default_fade = 0.42 if self.scene.layout == "stacko" else 0.88
        self.text["history_fade"] = float(config.get("history_fade", default_fade))
        verts, inds, self.ends, self.starts = build_text(self.scene, glyphs)
        self.cues = [p.data["start"] + 0.085 for p in self.scene.planes]
        self.type_mesh = ctx.vertex_array(
            self.text,
            [
                (
                    ctx.buffer(verts),
                    "3f 3f 3f 2f f f f f f 3f",
                    "pivot",
                    "delta",
                    "normal",
                    "atlas_uv",
                    "layer",
                    "onset",
                    "rise",
                    "em",
                    "release_time",
                    "material",
                )
            ],
            ctx.buffer(inds),
        )
        particles = build_dust(self.scene)
        self.dust = ctx.program(vertex_shader=shaders.DUST_VERTEX, fragment_shader=shaders.DUST_FRAGMENT)
        self.dust_mesh = ctx.vertex_array(
            self.dust,
            [(ctx.buffer(particles), "3f f 3f f f", "anchor", "radius", "tint", "brightness", "orb")],
        )
        self.dust["height_px"] = float(self.h)
        size = (self.w, self.h)
        depth = ctx.depth_renderbuffer(size)
        self.exposures = [ctx.texture(size, 4) for _ in range(self.samples)]
        self.targets = [ctx.framebuffer([tex], depth) for tex in self.exposures]
        for tex in self.exposures:
            tex.filter = gl.NEAREST, gl.NEAREST
        samples_glsl = "\n".join(f"scene+=texture(shots[{i}],uv);" for i in range(self.samples))
        frag = shaders.RESOLVE.replace("SUBFRAMES", str(self.samples)).replace("SAMPLES", samples_glsl)
        self.optics = ctx.program(vertex_shader=shaders.SCREEN_VERTEX, fragment_shader=frag)
        self.quad = ctx.vertex_array(self.optics, [])
        self.output = ctx.framebuffer([ctx.renderbuffer(size, 4)])
        self.optics["shots"] = tuple(range(self.samples)) if self.samples > 1 else 0
        theme = config["theme"]
        for uniform, key in [
            ("dome", "dome"),
            ("dark", "dark"),
            ("flare", "flare"),
            ("warm", "ghost_warm"),
            ("cool", "ghost_cool"),
        ]:
            self.optics[uniform].value = tuple(rgb(theme[key]))
        self.optics["size"] = size
        ctx.blend_func = gl.ONE, gl.ONE_MINUS_SRC_ALPHA
        self.shutter = config.get("shutter", 0.68) / config["fps"]
        self.offsets = ((np.arange(self.samples) + 0.5) / self.samples - 0.5) * self.shutter

    def flare(self, t: float):
        for i, (start, end) in enumerate(self.scene.bursts):
            if start <= t <= end:
                u = (t - start) / (end - start)
                direction = 1 if i % 2 == 0 else -1
                x = direction * (u - 0.46) * self.scene.aspect * 0.93
                y = 0.17 * math.sin(i * 2.37 + 0.36) + (u - 0.5) * 0.17 * direction
                power = math.sin(math.pi * u) ** 1.65
                if "energy" in self.cfg:
                    idx = min(len(self.cfg["energy"]) - 1, round(t * self.cfg["energy_fps"]))
                    power *= 0.96 + 0.10 * self.cfg["energy"][idx]
                return x, y, power, 0.0
        return 0.0, 0.0, 0.0, 0.0

    def frame(self, t: float) -> bytes:
        ctx = self.ctx
        self.atlas.use(self.samples)
        ctx.enable_only(gl.BLEND | gl.DEPTH_TEST | gl.PROGRAM_POINT_SIZE)
        for offset, target in zip(self.offsets, self.targets):
            ts = max(0.0, t + offset)
            vp, focus, eye = self.scene.camera(ts)
            self.dust["volume_center"].value = tuple(eye + vp[3, :3] * focus)
            matrix = vp.T.astype("f4").tobytes()
            target.use()
            target.depth_mask = True
            target.clear(0, 0, 0, 0, depth=1)
            for prog in (self.text, self.dust):
                prog["vp"].write(matrix)
                prog["focus"] = focus
                prog["seconds"] = ts
            cue = bisect_right(self.cues, ts) - 1
            weight = 0.0
            if cue >= 0:
                plane = self.scene.planes[cue]
                basis = np.eye(4)[:, [0, 1, 3]]
                basis[:3, 0] = plane.axes[:, 0] * plane.width * 0.5
                basis[:3, 1] = plane.axes[:, 1] * plane.height * 0.5
                basis[:3, 2] = plane.center
                homography = (vp @ basis)[[0, 1, 3], :]
                if abs(np.linalg.det(homography)) > 1e-5:
                    inv = np.linalg.inv(homography).T.astype("f4")
                    self.text["read_zone"].write(inv.tobytes())
                    remaining = self.cues[cue + 1] - ts if cue + 1 < len(self.cues) else 1.0
                    phase = min(1.0, (ts - self.cues[cue]) / 0.12, remaining / 0.075)
                    weight = phase * phase * (3.0 - 2.0 * phase)
                self.text["read_end"] = plane.data["end"]
            self.text["read_weight"] = weight
            active = bisect_right(self.starts, ts)
            if active:
                self.type_mesh.render(vertices=self.ends[active - 1])
            target.depth_mask = False
            self.dust_mesh.render(mode=gl.POINTS)
        self.output.use()
        ctx.enable_only(0)
        for i, texture in enumerate(self.exposures):
            texture.use(i)
        self.optics["seconds"] = t
        self.optics["lamp"] = self.flare(t)
        self.optics["exposure"] = 1.0
        self.quad.render(mode=gl.TRIANGLES, vertices=3)
        return self.output.read(components=3, alignment=1)

    def close(self):
        self.ctx.release()


def render_previews(config: dict, preview_dir: Path, times: list[float] | None = None):
    """Render individual hero preview frames plus a labeled 4x2 contact sheet without encoding MP4."""
    preview_dir = Path(preview_dir).resolve()
    preview_dir.mkdir(parents=True, exist_ok=True)
    dur = float(config["duration"])
    if not times:
        planes = config["phrases"]
        if len(planes) >= 8:
            idxs = sorted({round(k * (len(planes) - 1) / 7.0) for k in range(8)})
            times = [round(planes[i]["start"] + 0.65 * (planes[i]["end"] - planes[i]["start"]), 2) for i in idxs]
        else:
            times = [round(dur * (k + 0.5) / 8.0, 2) for k in range(8)]
    renderer = Renderer(config)
    try:
        tiles = []
        for idx, t in enumerate(times):
            tc = max(0.0, min(dur - 0.02, float(t)))
            raw = renderer.frame(tc)
            img = Image.frombytes("RGB", (renderer.w, renderer.h), raw)
            out_jpg = preview_dir / f"preview_{idx + 1:02d}_t{tc:05.2f}s.jpg"
            img.save(out_jpg, quality=92)
            tiles.append((tc, img))
        cols = min(4, len(tiles))
        rows = math.ceil(len(tiles) / cols)
        tw = 480
        th = max(2, round(tw * renderer.h / renderer.w))
        sheet = Image.new("RGB", (tw * cols, th * rows), (12, 16, 22))
        draw = ImageDraw.Draw(sheet)
        font = ImageFont.truetype(str(config["font"]), 18)
        for idx, (tc, img) in enumerate(tiles):
            r, c = divmod(idx, cols)
            sheet.paste(img.resize((tw, th), Image.Resampling.LANCZOS), (c * tw, r * th))
            draw.rectangle([c * tw + 8, r * th + 8, c * tw + 110, r * th + 34], fill=(0, 0, 0))
            draw.text((c * tw + 14, r * th + 10), f"t={tc:05.2f}s", fill=(255, 224, 130), font=font)
        sheet_path = preview_dir / "preview_sheet.jpg"
        sheet.save(sheet_path, quality=92)
        print(f"Previews saved -> {sheet_path} ({len(tiles)} frames)", flush=True)
    finally:
        renderer.close()


def render(config: dict, output: Path):
    output = Path(output).resolve()
    output.parent.mkdir(parents=True, exist_ok=True)
    fps = config["fps"]
    nframes = round(config["duration"] * fps)
    samples_audio = round(nframes * 44100 / fps)
    start = time.perf_counter()
    renderer = Renderer(config)
    audio_filter = (
        f"aresample=44100,aformat=channel_layouts=stereo,"
        f"alimiter=limit=0.76:level=disabled:latency=1,apad,atrim=end_sample={samples_audio},asetpts=N/SR/TB"
    )
    try:
        with tempfile.TemporaryDirectory(dir=output.parent, prefix=".kinetic-") as work:
            target = Path(work) / "video.mp4"
            args = [
                "ffmpeg", "-nostdin", "-hide_banner", "-loglevel", "error", "-y",
                "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{renderer.w}x{renderer.h}",
                "-r", str(fps), "-i", "pipe:0",
                "-i", str(config["audio"]), "-map", "0:v:0", "-map", "1:a:0",
                "-vf",
                "scale=in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p,"
                "setparams=range=limited:color_primaries=bt709:color_trc=bt709:colorspace=bt709",
                "-c:v", "libx264", "-preset", config.get("preset", "veryfast"), "-crf", str(config.get("crf", 16)),
                "-threads", "4", "-x264-params", "colorprim=bt709:transfer=bt709:colormatrix=bt709",
                "-colorspace", "bt709", "-color_trc", "bt709", "-color_primaries", "bt709",
                "-color_range", "tv", "-c:a", "aac", "-b:a", "192k", "-ar", "44100", "-ac", "2",
                "-af", audio_filter, "-movie_timescale", str(math.lcm(fps, 44100)),
                "-movflags", "+faststart", str(target),
            ]
            proc = subprocess.Popen(args, stdin=subprocess.PIPE)
            try:
                for frame in range(nframes):
                    proc.stdin.write(renderer.frame(frame / fps))
                    if frame and frame % (fps * 4) == 0:
                        print(f"{frame}/{nframes} frames in {time.perf_counter() - start:.1f}s", flush=True)
                proc.stdin.close()
                if proc.wait():
                    raise RuntimeError("ffmpeg failed to finish the MP4")
            finally:
                if proc.poll() is None:
                    proc.kill()
                    proc.wait()
            os.replace(target, output)
    finally:
        renderer.close()
    print(f"{output} | {nframes} frames | {time.perf_counter() - start:.2f}s", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest", required=True, type=Path, help="Path to JSON manifest.")
    parser.add_argument("--output", type=Path, default=None, help="Output MP4 path.")
    parser.add_argument("--previews", type=Path, default=None, help="Render preview stills and preview_sheet.jpg into this directory.")
    parser.add_argument("--preview-times", type=float, nargs="*", default=None, help="Optional timestamps (seconds) for --previews.")
    parser.add_argument("--width", type=int, default=None, help="Optional output width override (even int).")
    parser.add_argument("--height", type=int, default=None, help="Optional output height override (even int).")
    parser.add_argument("--fps", type=int, default=None, help="Optional output FPS override.")
    parser.add_argument("--subframes", type=int, default=None, help="Optional shutter motion blur subframes (1-8).")
    parser.add_argument("--layout", choices=("stacko", "open"), default=None, help="3D block architecture: 'stacko' (default interlocking tower) or 'open' (legacy).")
    args = parser.parse_args()

    if not args.output and not args.previews:
        parser.error("Provide --output <video.mp4> and/or --previews <dir>.")
    cfg = load_manifest(args.manifest, require_audio=bool(args.output))
    if args.width or args.height:
        cfg["resolution"] = [args.width or cfg["resolution"][0], args.height or cfg["resolution"][1]]
    if args.fps:
        cfg["fps"] = args.fps
    if args.subframes:
        cfg["subframes"] = args.subframes
    if args.layout:
        cfg["layout"] = args.layout
    if args.previews:
        render_previews(cfg, args.previews, args.preview_times)
    if args.output:
        render(cfg, args.output)


if __name__ == "__main__":
    main()
