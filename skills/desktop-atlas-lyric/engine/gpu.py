# [Modified by Gemini - 2026-12-05] OpenGL 3.3 Hybrid projective compositor: 4x MSAA, 4x-6x Float16 shutter accumulation, arbitrary even aspect ratios, subtle OLED studio vignette, and HiDPI UV-cropped text labels
"""OpenGL 3.3 projective sprite compositor with 4x MSAA, temporal shutter blur, and aspect-safe framing."""
from __future__ import annotations

import math
from functools import lru_cache
from itertools import groupby
from typing import Any

import moderngl as gl
import numpy as np
from PIL import Image, ImageDraw

from art import font


def translate(x: float, y: float) -> np.ndarray:
    return np.array(((1.0, 0.0, x), (0.0, 1.0, y), (0.0, 0.0, 1.0)), dtype=float)


def transform(
    x: float = 0.0,
    y: float = 0.0,
    sx: float = 1.0,
    sy: float | None = None,
    angle: float = 0.0,
    pitch: float = 0.0,
    yaw: float = 0.0,
) -> np.ndarray:
    sy = sx if sy is None else sy
    r, rx, ry = map(math.radians, (angle, pitch, yaw))
    cr, sr = math.cos(r), math.sin(r)
    a = math.cos(ry) * sx
    b = math.sin(rx) * math.sin(ry) * sy
    d = math.cos(rx) * sy
    return translate(x, y) @ np.array(
        (
            (cr * a, cr * b - sr * d, 0.0),
            (sr * a, sr * b + cr * d, 0.0),
            (math.sin(ry) * sx / 1650.0, -math.sin(rx) * math.cos(ry) * sy / 1650.0, 1.0),
        ),
        dtype=float,
    )


VERT = """#version 330
in vec3 pos;
in vec2 uv;
in vec4 tint;
uniform vec2 aspect_scale;
out vec2 texcoord;
out vec4 color;
void main() {
    vec2 ndc = (pos.xy / 500.0 - pos.zz) * aspect_scale;
    gl_Position = vec4(ndc, 0.0, pos.z);
    texcoord = uv;
    color = tint;
}
"""

FRAG = """#version 330
uniform sampler2D plate;
uniform vec4 mask_box;
uniform float mask_radius;
uniform vec2 output_res;
uniform vec2 aspect_scale;
uniform int circle;
in vec2 texcoord;
in vec4 color;
out vec4 frag;
void main() {
    // Map fragment coordinate back into 1000x1000 virtual studio space
    vec2 ndc = (gl_FragCoord.xy / output_res) * 2.0 - 1.0;
    vec2 p = (ndc / aspect_scale + 1.0) * 500.0;
    vec2 q = abs(p - mask_box.xy) - mask_box.zw + mask_radius;
    float border = length(max(q, 0.0)) + min(max(q.x, q.y), 0.0) - mask_radius;
    float coverage = 1.0 - smoothstep(-0.8, 0.8, border);
    if (coverage <= 0.0) discard;
    if (circle != 0) {
        float r = length(texcoord - 0.5);
        coverage *= 1.0 - smoothstep(0.5 - fwidth(r), 0.5, r);
    }
    vec4 c = texture(plate, texcoord) * color;
    frag = vec4(c.rgb, c.a * coverage);
}
"""

FULLVERT = """#version 330
in vec2 pos;
out vec2 uv;
void main() {
    gl_Position = vec4(pos, 0.0, 1.0);
    uv = pos * 0.5 + 0.5;
}
"""

ACCUM_FRAG = """#version 330
uniform sampler2D plate;
uniform float weight;
in vec2 uv;
out vec4 frag;
void main() {
    frag = vec4(texture(plate, uv).rgb * weight, 1.0);
}
"""

RESOLVE_FRAG = """#version 330
uniform sampler2D plate;
uniform float vignette_strength;
uniform float contrast_gain;
in vec2 uv;
out vec4 frag;
void main() {
    vec3 col = clamp(texture(plate, uv).rgb, 0.0, 1.0);
    // Subtle studio glass contrast & gentle optical vignette (zero blotchy grain)
    col = clamp((col - 0.5) * contrast_gain + 0.5, 0.0, 1.0);
    vec2 d = (uv - 0.5) * 1.41421356;
    float vig = 1.0 - vignette_strength * dot(d, d);
    col = clamp(col * vig, 0.0, 1.0);
    frag = vec4(col, 1.0);
}
"""

NORMAL = (500.0, 500.0, 1500.0, 1500.0, 0.0)
IDENTITY = translate(0.0, 0.0)


class GPU:
    """Standalone OpenGL 3.3 compositor with 4x MSAA & Float16 temporal shutter resolve."""

    def __init__(self, width: int = 1080, height: int | None = None) -> None:
        self.width = int(width)
        self.height = int(width if height is None else height)
        self.size = min(self.width, self.height)

        # Cover-fit 1000x1000 studio space across any aspect ratio (1:1 -> (1, 1))
        if self.width >= self.height:
            self.aspect_scale = (1.0, float(self.width) / float(self.height))
        else:
            self.aspect_scale = (float(self.height) / float(self.width), 1.0)

        self.ctx = c = gl.create_standalone_context(require=330)
        self.pg = c.program(vertex_shader=VERT, fragment_shader=FRAG)
        self.pg["output_res"].value = (float(self.width), float(self.height))
        self.pg["aspect_scale"].value = self.aspect_scale
        self.accum_pg = c.program(vertex_shader=FULLVERT, fragment_shader=ACCUM_FRAG)
        self.resolve_pg = c.program(vertex_shader=FULLVERT, fragment_shader=RESOLVE_FRAG)
        self.resolve_pg["vignette_strength"].value = 0.13
        self.resolve_pg["contrast_gain"].value = 1.04

        self.vbo = c.buffer(reserve=1024 * 1024, dynamic=True)
        self.va = c.vertex_array(self.pg, [(self.vbo, "3f 2f 4f", "pos", "uv", "tint")])
        quad = c.buffer(np.array([(-1, -1), (1, -1), (-1, 1), (1, 1)], "f4").tobytes())
        self.accum_va = c.vertex_array(self.accum_pg, [(quad, "2f", "pos")])
        self.resolve_va = c.vertex_array(self.resolve_pg, [(quad, "2f", "pos")])

        wh = (self.width, self.height)
        self.ms = c.framebuffer(color_attachments=[c.renderbuffer(wh, 4, samples=4)])
        self.rt = c.texture(wh, 4)
        self.single = c.framebuffer([self.rt])
        self.acc = c.texture(wh, 4, dtype="f2")
        self.sum = c.framebuffer([self.acc])
        self.out = c.simple_framebuffer(wh, components=4)

        self.textures: dict[Any, Any] = {}
        self.commands: list[tuple[Any, bool, tuple[float, float, float, float, float]]] = []
        self.base = IDENTITY
        self.mask = NORMAL
        self.white = self.upload("unit", Image.new("RGBA", (2, 2), "white"))
        self.vertices = np.empty((2048, 6, 9), np.float32)
        self.normal_uv = np.array(((0, 0), (1, 0), (0, 1), (0, 1), (1, 0), (1, 1)), "f4")

    def upload(self, key: Any, im: Image.Image) -> Any:
        if key not in self.textures:
            im = im.convert("RGBA")
            tex = self.ctx.texture(im.size, 4, im.tobytes())
            tex.repeat_x = tex.repeat_y = False
            tex.build_mipmaps()
            tex.filter = (gl.LINEAR_MIPMAP_LINEAR, gl.LINEAR)
            self.textures[key] = tex
        return self.textures[key]

    @lru_cache(maxsize=4096)
    def label(self, txt: str, size: float, kind: str, stroke: int) -> tuple[Any, float, float, float]:
        f = font(kind, round(size * 2))
        x0, y0, x1, y1 = f.getbbox(txt or " ", anchor="lt", stroke_width=2 * stroke)
        pad = 4 + 2 * stroke
        im = Image.new("RGBA", (max(1, x1 - x0 + pad * 2), max(1, y1 - y0 + pad * 2)), (255, 255, 255, 0))
        ImageDraw.Draw(im).text(
            (pad - x0, pad - y0),
            txt,
            font=f,
            anchor="lt",
            fill="white",
            stroke_width=stroke * 2,
            stroke_fill="white",
        )
        return self.upload(("txt", txt, size, kind, stroke), im), im.width / 2.0, im.height / 2.0, pad / 2.0

    def draw(
        self,
        tex: Any,
        x: float,
        y: float,
        w: float,
        h: float,
        *,
        tint: tuple[int, int, int] = (255, 255, 255),
        alpha: float = 1.0,
        matrix: np.ndarray | None = None,
        crop: float = 1.0,
        circle: bool = False,
    ) -> None:
        if alpha <= 0.001 or crop <= 0.0 or w <= 0.0 or h <= 0.0:
            return
        mat = self.base if matrix is None else self.base @ matrix
        hw = w * crop * mat[:, 0]
        hh = h * mat[:, 1]
        tl = x * mat[:, 0] + y * mat[:, 1] + mat[:, 2]
        tr = tl + hw
        bl = tl + hh
        br = tr + hh
        idx = len(self.commands)
        if idx >= len(self.vertices):
            grown = np.empty((len(self.vertices) * 2, 6, 9), np.float32)
            grown[:idx] = self.vertices[:idx]
            self.vertices = grown
        v = self.vertices[idx]
        v[:, :3] = (tl, tr, bl, bl, tr, br)
        v[:, 3:5] = self.normal_uv
        if crop != 1.0:
            v[[1, 4, 5], 3] = crop
        v[:, 5:8] = tuple(ch / 255.0 for ch in tint)
        v[:, 8] = alpha
        self.commands.append((tex, bool(circle), self.mask))

    def rect(self, x: float, y: float, w: float, h: float, color: tuple[int, int, int], **kw: Any) -> None:
        self.draw(self.white, x, y, w, h, tint=color, **kw)

    def text(
        self,
        x: float,
        y: float,
        txt: str,
        size: float,
        col: tuple[int, int, int],
        kind: str = "ui",
        align: str = "left",
        reveal: int | None = None,
        caret: bool = False,
        stroke: int = 0,
        width: float | None = None,
        **kw: Any,
    ) -> float:
        if not txt:
            return 0.0
        tex, w, h, pad = self.label(txt, size, kind, stroke)
        scale = min(1.0, width / w) if width else 1.0
        left = x if align == "left" else x - (w * scale / 2.0 if align == "center" else w * scale)
        count = len(txt) if reveal is None else min(len(txt), max(0, int(reveal)))
        adv = (font(kind, round(size * 2)).getlength(txt[:count]) / 2.0 if count < len(txt) else w - pad) + pad
        crop = 1.0 if count == len(txt) else (min(1.0, adv / w) if count else 0.0)
        self.draw(tex, left - pad * scale, y - pad * scale, w * scale, h * scale, tint=col, crop=crop, **kw)
        if caret:
            self.rect(left + (adv - pad) * scale, y - 1.0, max(1.6, size * 0.055) * scale, size * 0.91 * scale, col, **kw)
        return adv * scale

    def flush(self) -> None:
        if not self.commands:
            return
        self.ms.use()
        self.ctx.enable(gl.BLEND)
        self.ctx.blend_func = (gl.SRC_ALPHA, gl.ONE_MINUS_SRC_ALPHA)
        data = self.vertices[: len(self.commands)].tobytes()
        if len(data) > self.vbo.size:
            self.vbo.orphan(size=len(data) * 2)
        else:
            self.vbo.orphan()
        self.vbo.write(data)
        first = 0
        for (tx, circ, mask), items in groupby(self.commands):
            count = sum(1 for _ in items) * 6
            self.pg["circle"].value = int(circ)
            self.pg["mask_box"].value = mask[:4]
            self.pg["mask_radius"].value = mask[4]
            tx.use(0)
            self.va.render(gl.TRIANGLES, vertices=count, first=first)
            first += count
        self.commands.clear()

    def frame(self, scene: Any, t: float, fps: int = 60, samples: int | None = None) -> bytes:
        samples = scene.shutter_samples(t) if samples is None else samples
        self.sum.clear(0.0, 0.0, 0.0, 0.0)
        for k in range(samples):
            sub_t = max(0.0, t + ((k + 0.5) / samples - 0.5) * 0.62 / fps)
            self.ms.clear(0.0, 0.0, 0.0, 1.0)
            self.base = IDENTITY
            self.mask = NORMAL
            scene(sub_t)
            self.flush()
            self.ctx.copy_framebuffer(self.single, self.ms)
            self.sum.use()
            self.ctx.enable(gl.BLEND)
            self.ctx.blend_func = (gl.ONE, gl.ONE)
            self.rt.use(0)
            self.accum_pg["weight"].value = 1.0 / samples
            self.accum_va.render(gl.TRIANGLE_STRIP)
        self.out.use()
        self.ctx.disable(gl.BLEND)
        self.acc.use(0)
        self.resolve_va.render(gl.TRIANGLE_STRIP)
        return self.out.read(components=3, alignment=1)

    def close(self) -> None:
        self.label.cache_clear()
        self.ctx.release()
