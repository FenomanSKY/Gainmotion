# [Modified by Gemini - 2026-12-05] OpenGL 3.3 Core GPU Renderer (Float16 HDR, 6x Shutter, Quarter-Res Dual Bloom, Atmospheric Light-Veil, Screen-Space Shutter Collapse & Film Burn)
from __future__ import annotations

import math
from typing import List, Optional, Tuple

import moderngl
import numpy as np

from textures import TextureAsset


QUAD_VS = """
#version 330 core
in vec2 in_pos;
in vec2 in_uv;
uniform mat4 u_mvp;
out vec2 v_uv;
void main() {
    v_uv = in_uv;
    gl_Position = u_mvp * vec4(in_pos, 0.0, 1.0);
}
"""

QUAD_FS = """
#version 330 core
in vec2 v_uv;
uniform sampler2D u_tex;
uniform vec4 u_tint;
uniform vec2 u_reveal;
uniform float u_reveal_soft;
uniform float u_blur_uv;
out vec4 f_color;

vec4 sample_tex(vec2 uv) {
    if (u_blur_uv <= 0.0001) {
        return texture(u_tex, uv);
    }
    vec4 acc = texture(u_tex, uv) * 0.28;
    float r = u_blur_uv;
    acc += texture(u_tex, uv + vec2( r, 0.0)) * 0.12;
    acc += texture(u_tex, uv + vec2(-r, 0.0)) * 0.12;
    acc += texture(u_tex, uv + vec2(0.0,  r)) * 0.12;
    acc += texture(u_tex, uv + vec2(0.0, -r)) * 0.12;
    acc += texture(u_tex, uv + vec2( r,  r) * 0.707) * 0.06;
    acc += texture(u_tex, uv + vec2(-r,  r) * 0.707) * 0.06;
    acc += texture(u_tex, uv + vec2( r, -r) * 0.707) * 0.06;
    acc += texture(u_tex, uv + vec2(-r, -r) * 0.707) * 0.06;
    return acc;
}

void main() {
    float mask = 1.0;
    if (u_reveal.x > 0.0001) {
        mask *= smoothstep(u_reveal.x - u_reveal_soft, u_reveal.x + u_reveal_soft, v_uv.x);
    }
    if (u_reveal.y < 0.9999) {
        mask *= 1.0 - smoothstep(u_reveal.y - u_reveal_soft, u_reveal.y + u_reveal_soft, v_uv.x);
    }
    if (mask <= 0.0005) discard;
    vec4 tex = sample_tex(v_uv);
    float a = u_tint.a * mask;
    f_color = vec4(tex.rgb * u_tint.rgb * a, tex.a * a);
}
"""

SOLID_VS = """
#version 330 core
in vec3 in_pos;
in vec2 in_uv;
uniform mat4 u_mvp;
out vec2 v_uv;
void main() {
    v_uv = in_uv;
    gl_Position = u_mvp * vec4(in_pos, 1.0);
}
"""

SOLID_FS = """
#version 330 core
in vec2 v_uv;
uniform vec4 u_color;
uniform int u_mode; // 0=solid, 1=soft circle, 2=radial halo, 3=box soft edge, 4=vertical gradient light shaft
uniform float u_soft;
out vec4 f_color;

void main() {
    float a = u_color.a;
    if (u_mode == 1) {
        float d = length(v_uv * 2.0 - 1.0);
        float edge = 1.0 - smoothstep(max(0.0, 1.0 - u_soft), 1.0, d);
        a *= edge;
    } else if (u_mode == 2) {
        float d = length(v_uv * 2.0 - 1.0);
        float g = exp(-d * d * (2.4 + u_soft * 3.0)) * smoothstep(1.0, 0.18, d);
        a *= g;
    } else if (u_mode == 3) {
        vec2 e = min(v_uv, 1.0 - v_uv);
        float m = min(e.x, e.y);
        a *= smoothstep(0.0, max(0.001, u_soft), m);
    } else if (u_mode == 4) {
        float h = 1.0 - abs(v_uv.x * 2.0 - 1.0);
        float fade_x = smoothstep(0.0, max(0.05, u_soft), h);
        float fade_y = smoothstep(1.0, 0.0, v_uv.y) * smoothstep(0.0, 0.16, v_uv.y);
        a *= fade_x * fade_y;
    }
    if (a <= 0.0005) discard;
    f_color = vec4(u_color.rgb * a, a);
}
"""

RIBBON_VS = """
#version 330 core
in vec3 in_pos;
in vec2 in_meta;
uniform mat4 u_mvp;
out vec2 v_meta;
void main() {
    v_meta = in_meta;
    gl_Position = u_mvp * vec4(in_pos, 1.0);
}
"""

RIBBON_FS = """
#version 330 core
in vec2 v_meta;
uniform vec3 u_color;
uniform float u_alpha;
uniform float u_core;
uniform float u_glow;
uniform vec2 u_clip_u;
out vec4 f_color;

void main() {
    float u = v_meta.y;
    float edge_u = smoothstep(u_clip_u.x - 0.015, u_clip_u.x + 0.015, u)
                 * (1.0 - smoothstep(u_clip_u.y - 0.025, u_clip_u.y + 0.01, u));
    if (edge_u <= 0.001) discard;

    float d = abs(v_meta.x);
    float core = 1.0 - smoothstep(u_core * 0.65, u_core, d);
    float halo = exp(-d * d * 4.2) * (1.0 - smoothstep(0.75, 1.0, d));
    float intensity = core + halo * u_glow;
    float a = clamp((core + halo * 0.85) * u_alpha * edge_u, 0.0, 1.0);
    vec3 col = mix(u_color, mix(u_color, vec3(1.0), 0.35), core * 0.55);
    f_color = vec4(col * intensity * u_alpha * edge_u, a);
}
"""

FULLSCREEN_VS = """
#version 330 core
in vec2 in_pos;
out vec2 v_uv;
void main() {
    v_uv = in_pos * 0.5 + 0.5;
    gl_Position = vec4(in_pos, 0.0, 1.0);
}
"""

ACCUM_FS = """
#version 330 core
in vec2 v_uv;
uniform sampler2D u_tex;
uniform float u_weight;
out vec4 f_color;
void main() {
    vec4 c = texture(u_tex, v_uv);
    f_color = vec4(c.rgb * u_weight, c.a * u_weight);
}
"""

BLOOM_EXTRACT_FS = """
#version 330 core
in vec2 v_uv;
uniform sampler2D u_tex;
uniform float u_thresh;
out vec4 f_color;
void main() {
    vec3 c = texture(u_tex, v_uv).rgb;
    float br = max(max(c.r, c.g), c.b);
    float k = smoothstep(u_thresh, u_thresh + 0.45, br);
    f_color = vec4(c * k, 1.0);
}
"""

BLUR_FS = """
#version 330 core
in vec2 v_uv;
uniform sampler2D u_tex;
uniform vec2 u_dir;
out vec4 f_color;
void main() {
    vec3 acc = texture(u_tex, v_uv).rgb * 0.227027;
    acc += texture(u_tex, v_uv + u_dir * 1.384615).rgb * 0.316216;
    acc += texture(u_tex, v_uv - u_dir * 1.384615).rgb * 0.316216;
    acc += texture(u_tex, v_uv + u_dir * 3.230769).rgb * 0.070270;
    acc += texture(u_tex, v_uv - u_dir * 3.230769).rgb * 0.070270;
    f_color = vec4(acc, 1.0);
}
"""

POST_FS = """
#version 330 core
in vec2 v_uv;
uniform sampler2D u_scene;
uniform sampler2D u_bloom;
uniform vec2 u_resolution;
uniform float u_bloom_strength;

uniform float u_atmo_strength;
uniform vec3 u_atmo_color;
uniform vec2 u_atmo_vel;

uniform float u_shutter_open;
uniform float u_shutter_angle_rad;
uniform vec3 u_bg_void;

uniform float u_burn_amt;
uniform float u_burn_peak_white;
uniform vec3 u_burn_mid;
uniform vec3 u_burn_hot;
uniform float u_time;

uniform float u_vig_strength;
uniform float u_vig_edge_dark;
uniform float u_grain_amt;
uniform float u_flip_y;

out vec4 f_color;

float hash21(vec2 p) {
    p = fract(p * vec2(123.34, 456.21));
    p += dot(p, p + 45.32);
    return fract(p.x * p.y);
}

float vnoise(vec2 p) {
    vec2 i = floor(p);
    vec2 f = fract(p);
    f = f * f * (3.0 - 2.0 * f);
    float a = hash21(i);
    float b = hash21(i + vec2(1.0, 0.0));
    float c = hash21(i + vec2(0.0, 1.0));
    float d = hash21(i + vec2(1.0, 1.0));
    return mix(mix(a, b, f.x), mix(c, d, f.x), f.y);
}

float fbm(vec2 p) {
    float v = 0.0;
    float amp = 0.5;
    for (int i = 0; i < 4; i++) {
        v += amp * vnoise(p);
        p = p * 2.03 + vec2(17.1, 31.7);
        amp *= 0.5;
    }
    return v;
}

void main() {
    vec2 uv = vec2(v_uv.x, mix(v_uv.y, 1.0 - v_uv.y, u_flip_y));
    vec3 col = texture(u_scene, uv).rgb;
    vec3 blm = texture(u_bloom, uv).rgb;
    col += blm * u_bloom_strength;

    if (u_atmo_strength > 0.001) {
        vec2 auv = uv * vec2(2.8, 2.1) + u_atmo_vel * u_time;
        float veil = fbm(auv) * 0.65 + fbm(auv * 1.95 - vec2(u_time * 0.55, u_time * 0.25)) * 0.35;
        float beam = exp(-pow((uv.y - 0.52 + 0.18 * (uv.x - 0.5)), 2.0) * 5.2);
        col += u_atmo_color * (veil * (0.45 + 0.55 * beam)) * u_atmo_strength;
    }

    if (u_shutter_open < 0.999) {
        vec2 frag_uv = gl_FragCoord.xy / u_resolution;
        if (u_flip_y > 0.5) frag_uv.y = 1.0 - frag_uv.y;
        vec2 p = (frag_uv - 0.5) * vec2(u_resolution.x / u_resolution.y, 1.0);
        float cs = cos(u_shutter_angle_rad);
        float sn = sin(u_shutter_angle_rad);
        vec2 pr = vec2(cs * p.x - sn * p.y, sn * p.x + cs * p.y);
        float half_h = max(0.0, u_shutter_open * 0.62);
        float soft = mix(0.0025, 0.009, clamp(u_shutter_open, 0.0, 1.0));
        float gate = 1.0 - smoothstep(max(0.0, half_h - soft), half_h + soft, abs(pr.y));
        if (u_shutter_open < 0.035 && u_shutter_open > 0.001) {
            float dash = smoothstep(0.18, 0.55, sin(pr.x * 34.0 + u_time * 9.0) * 0.5 + 0.5);
            gate *= mix(1.0, 0.25 + 0.75 * dash, 1.0 - u_shutter_open / 0.035);
        }
        col = mix(u_bg_void, col, gate);
    }

    if (u_burn_amt > 0.001) {
        vec2 buv = uv;
        float n1 = fbm(buv * vec2(2.6, 2.0) + vec2(u_time * 1.45, -u_time * 0.92));
        float n2 = fbm(buv * vec2(4.4, 3.4) + vec2(-u_time * 1.15, u_time * 1.35));
        vec2 drift_br = vec2(0.76 + sin(u_time * 1.8) * 0.09, 0.24 + cos(u_time * 1.5) * 0.07);
        vec2 drift_tl = vec2(0.22 + cos(u_time * 1.4) * 0.08, 0.84 + sin(u_time * 1.6) * 0.06);
        float spot_br = exp(-dot(buv - drift_br, buv - drift_br) * 3.4);
        float spot_tl = exp(-dot(buv - drift_tl, buv - drift_tl) * 4.2) * 0.48;
        float leak_field = clamp(0.32 + 0.42 * n1 + 0.24 * n2 + 0.92 * spot_br + spot_tl, 0.0, 2.0);

        vec3 leak_col = mix(u_burn_mid * 0.82, u_burn_hot, clamp((leak_field - 0.35) * 0.72, 0.0, 1.0));
        float b = clamp(u_burn_amt, 0.0, 1.0);
        vec3 burned = col * (1.0 - 0.35 * b) + leak_col * b * (0.68 + 0.78 * leak_field);
        vec3 hot_white = vec3(1.0, 0.992, 0.980);
        col = mix(burned, hot_white, clamp(u_burn_peak_white * (0.88 + 0.22 * leak_field), 0.0, 1.0));
    }

    if (u_vig_strength > 0.001) {
        vec2 d = abs(uv - 0.5) * 2.0;
        float edge = max(d.x, d.y);
        float frame_dark = smoothstep(0.86, 1.01, edge);
        float rad = length(d);
        float rad_vig = smoothstep(0.72, 1.48, rad);
        float mask = 1.0 - clamp(frame_dark * u_vig_edge_dark + rad_vig * u_vig_strength, 0.0, 0.96);
        col *= mask;
    }

    col = clamp(col, 0.0, 1.0);

    if (u_grain_amt > 0.0001) {
        float g = (hash21(gl_FragCoord.xy + fract(u_time * 13.71) * 100.0) - 0.5) * u_grain_amt;
        col = clamp(col + g, 0.0, 1.0);
    }

    f_color = vec4(col, 1.0);
}
"""


def mat4_ortho(width: float, height: float) -> np.ndarray:
    m = np.eye(4, dtype=np.float32)
    m[0, 0] = 2.0 / width
    m[1, 1] = -2.0 / height
    m[0, 3] = -1.0
    m[1, 3] = 1.0
    return m


def mat4_perspective(fov_y_deg: float, aspect: float, znear: float = 0.1, zfar: float = 80.0) -> np.ndarray:
    f = 1.0 / math.tan(math.radians(fov_y_deg) * 0.5)
    m = np.zeros((4, 4), dtype=np.float32)
    m[0, 0] = f / aspect
    m[1, 1] = f
    m[2, 2] = (zfar + znear) / (znear - zfar)
    m[2, 3] = (2.0 * zfar * znear) / (znear - zfar)
    m[3, 2] = -1.0
    return m


def mat4_translate(x: float, y: float, z: float = 0.0) -> np.ndarray:
    m = np.eye(4, dtype=np.float32)
    m[0, 3] = x
    m[1, 3] = y
    m[2, 3] = z
    return m


def mat4_scale(sx: float, sy: float, sz: float = 1.0) -> np.ndarray:
    m = np.eye(4, dtype=np.float32)
    m[0, 0] = sx
    m[1, 1] = sy
    m[2, 2] = sz
    return m


def mat4_rot_z(rad: float) -> np.ndarray:
    c, s = math.cos(rad), math.sin(rad)
    m = np.eye(4, dtype=np.float32)
    m[0, 0] = c
    m[0, 1] = -s
    m[1, 0] = s
    m[1, 1] = c
    return m


def mat4_rot_x(rad: float) -> np.ndarray:
    c, s = math.cos(rad), math.sin(rad)
    m = np.eye(4, dtype=np.float32)
    m[1, 1] = c
    m[1, 2] = -s
    m[2, 1] = s
    m[2, 2] = c
    return m


def mat4_rot_y(rad: float) -> np.ndarray:
    c, s = math.cos(rad), math.sin(rad)
    m = np.eye(4, dtype=np.float32)
    m[0, 0] = c
    m[0, 2] = s
    m[2, 0] = -s
    m[2, 2] = c
    return m


def write_mat4(uniform, m: np.ndarray) -> None:
    uniform.write(np.ascontiguousarray(m.T, dtype=np.float32).tobytes())


class GLRenderer:
    def __init__(self, width: int = 1440, height: int = 1080):
        self.width = int(width)
        self.height = int(height)
        self.ctx = moderngl.create_standalone_context(require=330)
        self.ctx.enable(moderngl.BLEND)
        self.ctx.disable(moderngl.DEPTH_TEST)

        self.quad_prog = self.ctx.program(vertex_shader=QUAD_VS, fragment_shader=QUAD_FS)
        self.solid_prog = self.ctx.program(vertex_shader=SOLID_VS, fragment_shader=SOLID_FS)
        self.ribbon_prog = self.ctx.program(vertex_shader=RIBBON_VS, fragment_shader=RIBBON_FS)
        self.accum_prog = self.ctx.program(vertex_shader=FULLSCREEN_VS, fragment_shader=ACCUM_FS)
        self.bloom_ext_prog = self.ctx.program(vertex_shader=FULLSCREEN_VS, fragment_shader=BLOOM_EXTRACT_FS)
        self.blur_prog = self.ctx.program(vertex_shader=FULLSCREEN_VS, fragment_shader=BLUR_FS)
        self.post_prog = self.ctx.program(vertex_shader=FULLSCREEN_VS, fragment_shader=POST_FS)

        self.scene_tex = self.ctx.texture((self.width, self.height), 4, dtype="f2")
        self.scene_tex.filter = (moderngl.LINEAR, moderngl.LINEAR)
        self.scene_fbo = self.ctx.framebuffer(color_attachments=[self.scene_tex])

        self.accum_tex = self.ctx.texture((self.width, self.height), 4, dtype="f2")
        self.accum_tex.filter = (moderngl.LINEAR, moderngl.LINEAR)
        self.accum_fbo = self.ctx.framebuffer(color_attachments=[self.accum_tex])

        bw, bh = max(160, self.width // 4), max(120, self.height // 4)
        self.bloom_w, self.bloom_h = bw, bh
        self.bloom_a_tex = self.ctx.texture((bw, bh), 4, dtype="f2")
        self.bloom_b_tex = self.ctx.texture((bw, bh), 4, dtype="f2")
        for t in (self.bloom_a_tex, self.bloom_b_tex):
            t.filter = (moderngl.LINEAR, moderngl.LINEAR)
            t.repeat_x = False
            t.repeat_y = False
        self.bloom_a_fbo = self.ctx.framebuffer(color_attachments=[self.bloom_a_tex])
        self.bloom_b_fbo = self.ctx.framebuffer(color_attachments=[self.bloom_b_tex])

        self.final_tex = self.ctx.texture((self.width, self.height), 4, dtype="f1")
        self.final_fbo = self.ctx.framebuffer(color_attachments=[self.final_tex])

        quad_verts = np.array([
            -0.5, -0.5, 0.0, 0.0,
             0.5, -0.5, 1.0, 0.0,
            -0.5,  0.5, 0.0, 1.0,
             0.5, -0.5, 1.0, 0.0,
             0.5,  0.5, 1.0, 1.0,
            -0.5,  0.5, 0.0, 1.0,
        ], dtype=np.float32)
        self.quad_vbo = self.ctx.buffer(quad_verts.tobytes())
        self.quad_vao = self.ctx.vertex_array(self.quad_prog, [(self.quad_vbo, "2f 2f", "in_pos", "in_uv")])

        solid_quad_verts = np.array([
            -0.5, -0.5, 0.0, 0.0, 0.0,
             0.5, -0.5, 0.0, 1.0, 0.0,
            -0.5,  0.5, 0.0, 0.0, 1.0,
             0.5, -0.5, 0.0, 1.0, 0.0,
             0.5,  0.5, 0.0, 1.0, 1.0,
            -0.5,  0.5, 0.0, 0.0, 1.0,
        ], dtype=np.float32)
        self.solid_quad_vbo = self.ctx.buffer(solid_quad_verts.tobytes())
        self.solid_quad_vao = self.ctx.vertex_array(self.solid_prog, [(self.solid_quad_vbo, "3f 2f", "in_pos", "in_uv")])

        self.dyn_solid_vbo = self.ctx.buffer(reserve=65536 * 4)
        self.dyn_solid_vao = self.ctx.vertex_array(self.solid_prog, [(self.dyn_solid_vbo, "3f 2f", "in_pos", "in_uv")])

        self.dyn_ribbon_vbo = self.ctx.buffer(reserve=65536 * 4)
        self.dyn_ribbon_vao = self.ctx.vertex_array(self.ribbon_prog, [(self.dyn_ribbon_vbo, "3f 2f", "in_pos", "in_meta")])

        fs_verts = np.array([-1.0, -1.0, 1.0, -1.0, -1.0, 1.0, 1.0, -1.0, 1.0, 1.0, -1.0, 1.0], dtype=np.float32)
        self.fs_vbo = self.ctx.buffer(fs_verts.tobytes())
        self.accum_vao = self.ctx.vertex_array(self.accum_prog, [(self.fs_vbo, "2f", "in_pos")])
        self.bloom_ext_vao = self.ctx.vertex_array(self.bloom_ext_prog, [(self.fs_vbo, "2f", "in_pos")])
        self.blur_vao = self.ctx.vertex_array(self.blur_prog, [(self.fs_vbo, "2f", "in_pos")])
        self.post_vao = self.ctx.vertex_array(self.post_prog, [(self.fs_vbo, "2f", "in_pos")])

        self.ortho = mat4_ortho(float(self.width), float(self.height))
        self._textures: List[moderngl.Texture] = []

    def upload_texture(self, asset: TextureAsset) -> moderngl.Texture:
        h, w, _ = asset.rgba.shape
        tex = self.ctx.texture((w, h), 4, data=np.ascontiguousarray(asset.rgba, dtype=np.uint8).tobytes())
        tex.filter = (moderngl.LINEAR_MIPMAP_LINEAR, moderngl.LINEAR)
        tex.build_mipmaps()
        tex.repeat_x = False
        tex.repeat_y = False
        self._textures.append(tex)
        return tex

    def set_blend_normal(self) -> None:
        self.ctx.blend_func = (moderngl.ONE, moderngl.ONE_MINUS_SRC_ALPHA)

    def set_blend_additive(self) -> None:
        self.ctx.blend_func = (moderngl.ONE, moderngl.ONE)

    def begin_accum(self) -> None:
        self.accum_fbo.use()
        self.ctx.viewport = (0, 0, self.width, self.height)
        self.ctx.clear(0.0, 0.0, 0.0, 0.0)

    def begin_subsample(self, bg_rgb: Tuple[float, float, float]) -> None:
        self.scene_fbo.use()
        self.ctx.viewport = (0, 0, self.width, self.height)
        self.ctx.clear(bg_rgb[0], bg_rgb[1], bg_rgb[2], 1.0)
        self.set_blend_normal()

    def end_subsample_into_accum(self, weight: float) -> None:
        self.accum_fbo.use()
        self.ctx.viewport = (0, 0, self.width, self.height)
        self.set_blend_additive()
        self.scene_tex.use(location=0)
        self.accum_prog["u_tex"].value = 0
        self.accum_prog["u_weight"].value = float(weight)
        self.accum_vao.render(moderngl.TRIANGLES)

    def draw_quad(
        self,
        tex: moderngl.Texture,
        mvp: np.ndarray,
        tint: Tuple[float, float, float, float] = (1.0, 1.0, 1.0, 1.0),
        reveal: Tuple[float, float] = (0.0, 1.0),
        reveal_soft: float = 0.035,
        blur_uv: float = 0.0,
        additive: bool = False,
    ) -> None:
        if additive:
            self.set_blend_additive()
        else:
            self.set_blend_normal()
        tex.use(location=0)
        self.quad_prog["u_tex"].value = 0
        write_mat4(self.quad_prog["u_mvp"], mvp)
        self.quad_prog["u_tint"].value = tint
        self.quad_prog["u_reveal"].value = reveal
        self.quad_prog["u_reveal_soft"].value = float(reveal_soft)
        self.quad_prog["u_blur_uv"].value = float(blur_uv)
        self.quad_vao.render(moderngl.TRIANGLES)

    def draw_rect_2d(
        self,
        cx: float,
        cy: float,
        w: float,
        h: float,
        color: Tuple[float, float, float, float],
        angle_rad: float = 0.0,
        cam_mat: Optional[np.ndarray] = None,
        mode: int = 0,
        soft: float = 0.1,
        additive: bool = False,
    ) -> None:
        if additive:
            self.set_blend_additive()
        else:
            self.set_blend_normal()
        model = mat4_translate(cx, cy) @ mat4_rot_z(angle_rad) @ mat4_scale(w, h)
        mvp = self.ortho @ (cam_mat @ model if cam_mat is not None else model)
        write_mat4(self.solid_prog["u_mvp"], mvp)
        self.solid_prog["u_color"].value = color
        self.solid_prog["u_mode"].value = int(mode)
        self.solid_prog["u_soft"].value = float(soft)
        self.solid_quad_vao.render(moderngl.TRIANGLES)

    def draw_polygon_2d(
        self,
        pts_xy: List[Tuple[float, float]],
        color: Tuple[float, float, float, float],
        cam_mat: Optional[np.ndarray] = None,
        additive: bool = False,
    ) -> None:
        if len(pts_xy) < 3:
            return
        if additive:
            self.set_blend_additive()
        else:
            self.set_blend_normal()
        cx = sum(p[0] for p in pts_xy) / len(pts_xy)
        cy = sum(p[1] for p in pts_xy) / len(pts_xy)
        verts: List[float] = []
        n = len(pts_xy)
        for i in range(n):
            p0 = pts_xy[i]
            p1 = pts_xy[(i + 1) % n]
            verts.extend([cx, cy, 0.0, 0.5, 0.5])
            verts.extend([p0[0], p0[1], 0.0, 0.0, 0.0])
            verts.extend([p1[0], p1[1], 0.0, 1.0, 1.0])
        data = np.asarray(verts, dtype=np.float32)
        self.dyn_solid_vbo.orphan()
        self.dyn_solid_vbo.write(data.tobytes())
        mvp = self.ortho @ cam_mat if cam_mat is not None else self.ortho
        write_mat4(self.solid_prog["u_mvp"], mvp)
        self.solid_prog["u_color"].value = color
        self.solid_prog["u_mode"].value = 0
        self.solid_prog["u_soft"].value = 0.0
        self.dyn_solid_vao.render(moderngl.TRIANGLES, vertices=n * 3)

    def draw_ribbon_2d(
        self,
        pts_xy: np.ndarray,
        half_widths: np.ndarray,
        color_rgb: Tuple[float, float, float],
        alpha: float = 1.0,
        core: float = 0.36,
        glow: float = 0.85,
        clip_u: Tuple[float, float] = (0.0, 1.0),
        cam_mat: Optional[np.ndarray] = None,
        additive: bool = False,
    ) -> None:
        n = len(pts_xy)
        if n < 2 or alpha <= 0.001:
            return
        pts = np.asarray(pts_xy, dtype=np.float32)
        hw = np.asarray(half_widths, dtype=np.float32)
        if hw.ndim == 0:
            hw = np.full(n, float(hw), dtype=np.float32)

        tang = np.zeros_like(pts)
        tang[1:-1] = pts[2:] - pts[:-2]
        tang[0] = pts[1] - pts[0]
        tang[-1] = pts[-1] - pts[-2]
        norms = np.maximum(np.linalg.norm(tang, axis=1, keepdims=True), 1e-5)
        tang /= norms
        normal = np.stack([-tang[:, 1], tang[:, 0]], axis=1)

        seg_len = np.linalg.norm(pts[1:] - pts[:-1], axis=1)
        cum = np.concatenate([[0.0], np.cumsum(seg_len)])
        tot = max(float(cum[-1]), 1e-5)
        u = (cum / tot).astype(np.float32)

        strip = np.empty((n * 2, 5), dtype=np.float32)
        strip[0::2, 0:2] = pts + normal * hw[:, None]
        strip[0::2, 2] = 0.0
        strip[0::2, 3] = -1.0
        strip[0::2, 4] = u
        strip[1::2, 0:2] = pts - normal * hw[:, None]
        strip[1::2, 2] = 0.0
        strip[1::2, 3] = 1.0
        strip[1::2, 4] = u

        if additive:
            self.set_blend_additive()
        else:
            self.set_blend_normal()

        self.dyn_ribbon_vbo.orphan()
        self.dyn_ribbon_vbo.write(strip.tobytes())
        mvp = self.ortho @ cam_mat if cam_mat is not None else self.ortho
        write_mat4(self.ribbon_prog["u_mvp"], mvp)
        self.ribbon_prog["u_color"].value = color_rgb
        self.ribbon_prog["u_alpha"].value = float(alpha)
        self.ribbon_prog["u_core"].value = float(core)
        self.ribbon_prog["u_glow"].value = float(glow)
        self.ribbon_prog["u_clip_u"].value = (float(clip_u[0]), float(clip_u[1]))
        self.dyn_ribbon_vao.render(moderngl.TRIANGLE_STRIP, vertices=n * 2)

    def finish_post_and_read_rgb(
        self,
        t: float,
        bg_void: Tuple[float, float, float],
        bloom_strength: float = 0.35,
        bloom_thresh: float = 0.68,
        atmo_strength: float = 0.0,
        atmo_color: Tuple[float, float, float] = (0.9, 0.85, 0.78),
        atmo_vel: Tuple[float, float] = (0.85, -0.25),
        shutter_open: float = 1.0,
        shutter_angle_deg: float = -10.0,
        burn_amt: float = 0.0,
        burn_peak_white: float = 0.0,
        burn_mid: Tuple[float, float, float] = (0.56, 0.29, 0.21),
        burn_hot: Tuple[float, float, float] = (0.91, 0.64, 0.55),
        vig_strength: float = 0.08,
        vig_edge_dark: float = 0.0,
        grain_amt: float = 0.008,
    ) -> bytes:
        self.ctx.disable(moderngl.BLEND)

        self.bloom_a_fbo.use()
        self.ctx.viewport = (0, 0, self.bloom_w, self.bloom_h)
        self.accum_tex.use(location=0)
        self.bloom_ext_prog["u_tex"].value = 0
        self.bloom_ext_prog["u_thresh"].value = float(bloom_thresh)
        self.bloom_ext_vao.render(moderngl.TRIANGLES)

        for spread in (1.15, 2.35):
            self.bloom_b_fbo.use()
            self.bloom_a_tex.use(location=0)
            self.blur_prog["u_tex"].value = 0
            self.blur_prog["u_dir"].value = (spread / self.bloom_w, 0.0)
            self.blur_vao.render(moderngl.TRIANGLES)

            self.bloom_a_fbo.use()
            self.bloom_b_tex.use(location=0)
            self.blur_prog["u_tex"].value = 0
            self.blur_prog["u_dir"].value = (0.0, spread / self.bloom_h)
            self.blur_vao.render(moderngl.TRIANGLES)

        self.final_fbo.use()
        self.ctx.viewport = (0, 0, self.width, self.height)
        self.accum_tex.use(location=0)
        self.bloom_a_tex.use(location=1)
        self.post_prog["u_scene"].value = 0
        self.post_prog["u_bloom"].value = 1
        self.post_prog["u_resolution"].value = (float(self.width), float(self.height))
        self.post_prog["u_bloom_strength"].value = float(bloom_strength)
        self.post_prog["u_atmo_strength"].value = float(atmo_strength)
        self.post_prog["u_atmo_color"].value = atmo_color
        self.post_prog["u_atmo_vel"].value = atmo_vel
        self.post_prog["u_shutter_open"].value = float(shutter_open)
        self.post_prog["u_shutter_angle_rad"].value = float(math.radians(shutter_angle_deg))
        self.post_prog["u_bg_void"].value = bg_void
        self.post_prog["u_burn_amt"].value = float(burn_amt)
        self.post_prog["u_burn_peak_white"].value = float(burn_peak_white)
        self.post_prog["u_burn_mid"].value = burn_mid
        self.post_prog["u_burn_hot"].value = burn_hot
        self.post_prog["u_time"].value = float(t)
        self.post_prog["u_vig_strength"].value = float(vig_strength)
        self.post_prog["u_vig_edge_dark"].value = float(vig_edge_dark)
        self.post_prog["u_grain_amt"].value = float(grain_amt)
        self.post_prog["u_flip_y"].value = 1.0
        self.post_vao.render(moderngl.TRIANGLES)

        self.ctx.enable(moderngl.BLEND)
        return self.final_fbo.read(components=3, alignment=1)

    def release(self) -> None:
        for t in self._textures:
            try:
                t.release()
            except Exception:
                pass
        self._textures.clear()
        for obj in (
            self.scene_fbo, self.accum_fbo, self.bloom_a_fbo, self.bloom_b_fbo, self.final_fbo,
            self.scene_tex, self.accum_tex, self.bloom_a_tex, self.bloom_b_tex, self.final_tex,
            self.quad_vao, self.solid_quad_vao, self.dyn_solid_vao, self.dyn_ribbon_vao,
            self.accum_vao, self.bloom_ext_vao, self.blur_vao, self.post_vao,
            self.quad_vbo, self.solid_quad_vbo, self.dyn_solid_vbo, self.dyn_ribbon_vbo, self.fs_vbo,
        ):
            try:
                obj.release()
            except Exception:
                pass
        self.ctx.release()
