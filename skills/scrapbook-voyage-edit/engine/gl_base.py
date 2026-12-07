# [Modified by Gemini - 2026-12-08] OpenGL 3.3 Core Compositor Base (4x MSAA, Float16 Shutter Accumulation, Bloom/CA/Flare/Grain Post-FX)
import moderngl
import numpy as np
from camera_rig import gl_mat4_bytes


QUAD_VERT = """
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

QUAD_FRAG = """
#version 330 core
in vec2 v_uv;
uniform sampler2D u_tex;
uniform float u_alpha;
uniform vec3 u_tint;
uniform float u_emissive;
uniform vec2 u_uv_scale;
uniform vec2 u_uv_offset;
uniform float u_round_r;
out vec4 f_color;

float roundedBoxSDF(vec2 p, vec2 b, float r) {
    vec2 q = abs(p) - b + vec2(r);
    return length(max(q, 0.0)) + min(max(q.x, q.y), 0.0) - r;
}

void main() {
    vec2 uv = v_uv * u_uv_scale + u_uv_offset;
    vec4 tex = texture(u_tex, uv);
    float mask = 1.0;
    if (u_round_r > 0.0001) {
        float d = roundedBoxSDF(v_uv - 0.5, vec2(0.5), u_round_r);
        mask = 1.0 - smoothstep(-0.004, 0.004, d);
    }
    float a = tex.a * u_alpha * mask;
    if (a < 0.003) discard;
    vec3 col = tex.rgb * u_tint * (1.0 + u_emissive);
    f_color = vec4(col, a);
}
"""

ACCUM_VERT = """
#version 330 core
in vec2 in_pos;
out vec2 v_uv;
void main() {
    v_uv = in_pos * 0.5 + 0.5;
    gl_Position = vec4(in_pos, 0.0, 1.0);
}
"""

ACCUM_FRAG = """
#version 330 core
in vec2 v_uv;
uniform sampler2D u_tex;
uniform float u_weight;
out vec4 f_color;
void main() {
    vec3 c = texture(u_tex, v_uv).rgb;
    f_color = vec4(c * u_weight, 1.0);
}
"""

POST_FRAG = """
#version 330 core
in vec2 v_uv;
uniform sampler2D u_tex;
uniform float u_time;
uniform float u_ca;
uniform float u_bloom;
uniform float u_vignette;
uniform float u_grain;
uniform float u_scanline;
uniform float u_flare;
uniform vec3 u_flare_col;
uniform float u_exposure;
uniform float u_sat;
uniform float u_letterbox;
out vec4 f_color;

float hash12(vec2 p) {
    vec3 p3 = fract(vec3(p.xyx) * 0.1031);
    p3 += dot(p3, p3.yzx + 33.33);
    return fract((p3.x + p3.y) * p3.z);
}

vec3 sampleScene(vec2 uv) {
    return texture(u_tex, clamp(uv, 0.001, 0.999)).rgb;
}

void main() {
    vec2 uv = v_uv;
    vec2 center = uv - 0.5;
    float dist = length(center);

    vec2 ca_dir = center * u_ca * (0.35 + 1.4 * dist);
    vec3 col;
    col.r = sampleScene(uv + ca_dir).r;
    col.g = sampleScene(uv).g;
    col.b = sampleScene(uv - ca_dir).b;

    if (u_bloom > 0.001) {
        vec3 b = vec3(0.0);
        float px = 1.0 / 1920.0;
        float py = 1.0 / 1080.0;
        const float offs[4] = float[4](3.0, 7.0, 14.0, 24.0);
        const float wts[4] = float[4](0.34, 0.28, 0.22, 0.16);
        for (int i = 0; i < 4; i++) {
            float r = offs[i];
            vec3 s = (
                sampleScene(uv + vec2(r * px, 0.0)) +
                sampleScene(uv - vec2(r * px, 0.0)) +
                sampleScene(uv + vec2(0.0, r * py)) +
                sampleScene(uv - vec2(0.0, r * py)) +
                sampleScene(uv + vec2(r * px * 0.7, r * py * 0.7)) +
                sampleScene(uv - vec2(r * px * 0.7, r * py * 0.7)) +
                sampleScene(uv + vec2(r * px * 0.7, -r * py * 0.7)) +
                sampleScene(uv - vec2(r * px * 0.7, -r * py * 0.7))
            ) * 0.125;
            vec3 bright = max(s - vec3(0.52), vec3(0.0));
            b += bright * wts[i];
        }
        col += b * u_bloom * 1.45;
    }

    if (u_flare > 0.001) {
        float streak = exp(-abs(uv.y - 0.48) * 9.0) * (0.4 + 0.6 * sin(uv.x * 3.14159));
        float edgeGlow = exp(-abs(uv.x - 0.12) * 5.0) * 0.45 + exp(-abs(uv.x - 0.88) * 5.0) * 0.45;
        col += u_flare_col * (streak * 0.35 + edgeGlow * 0.28) * u_flare;
    }

    if (u_scanline > 0.001) {
        float sl = 0.5 + 0.5 * sin(uv.y * 1080.0 * 3.14159);
        col *= (1.0 - u_scanline * (1.0 - sl));
    }

    col *= u_exposure;
    col = col / (1.0 + 0.16 * max(col - 0.75, 0.0));

    float luma = dot(col, vec3(0.2126, 0.7152, 0.0722));
    col = mix(vec3(luma), col, u_sat);

    float vig = 1.0 - u_vignette * smoothstep(0.32, 0.92, dist);
    col *= vig;

    float g = (hash12(uv * vec2(1920.0, 1080.0) + fract(u_time * 37.13) * 191.0) - 0.5) * u_grain;
    col += vec3(g);

    if (u_letterbox > 0.001) {
        if (uv.y < u_letterbox || uv.y > 1.0 - u_letterbox) {
            col *= 0.04;
        }
    }

    f_color = vec4(clamp(col, 0.0, 1.0), 1.0);
}
"""


class GLRendererBase:
    """
    OpenGL 3.3 Core standalone renderer with 4x MSAA RGBA16F scene FBO,
    resolved Float16 FBO, additive Float16 shutter accumulation FBO,
    and final 8-bit post-processed output FBO.
    """

    def __init__(self, width: int = 1920, height: int = 1080, msaa: int = 4):
        self.width = int(width)
        self.height = int(height)
        self.ctx = moderngl.create_standalone_context(require=330)
        self.ctx.enable(moderngl.BLEND)
        self.ctx.blend_func = (moderngl.SRC_ALPHA, moderngl.ONE_MINUS_SRC_ALPHA)

        self.msaa_color = self.ctx.renderbuffer((self.width, self.height), components=4, samples=msaa, dtype="f2")
        self.msaa_depth = self.ctx.depth_renderbuffer((self.width, self.height), samples=msaa)
        self.fbo_msaa = self.ctx.framebuffer([self.msaa_color], self.msaa_depth)

        self.tex_resolved = self.ctx.texture((self.width, self.height), 4, dtype="f2")
        self.tex_resolved.filter = (moderngl.LINEAR, moderngl.LINEAR)
        self.fbo_resolved = self.ctx.framebuffer([self.tex_resolved])

        self.tex_accum = self.ctx.texture((self.width, self.height), 4, dtype="f2")
        self.tex_accum.filter = (moderngl.LINEAR, moderngl.LINEAR)
        self.fbo_accum = self.ctx.framebuffer([self.tex_accum])

        self.tex_out = self.ctx.texture((self.width, self.height), 4, dtype="f1")
        self.fbo_out = self.ctx.framebuffer([self.tex_out])

        self.prog_quad = self.ctx.program(vertex_shader=QUAD_VERT, fragment_shader=QUAD_FRAG)
        self.prog_accum = self.ctx.program(vertex_shader=ACCUM_VERT, fragment_shader=ACCUM_FRAG)
        self.prog_post = self.ctx.program(vertex_shader=ACCUM_VERT, fragment_shader=POST_FRAG)

        q_verts = np.array([
            -0.5, -0.5, 0.0, 0.0, 0.0,
             0.5, -0.5, 0.0, 1.0, 0.0,
             0.5,  0.5, 0.0, 1.0, 1.0,
            -0.5, -0.5, 0.0, 0.0, 0.0,
             0.5,  0.5, 0.0, 1.0, 1.0,
            -0.5,  0.5, 0.0, 0.0, 1.0,
        ], dtype="f4")
        self.vbo_quad = self.ctx.buffer(q_verts.tobytes())
        self.vao_quad = self.ctx.simple_vertex_array(self.prog_quad, self.vbo_quad, "in_pos", "in_uv")

        fs_verts = np.array([
            -1.0, -1.0,  1.0, -1.0,  1.0,  1.0,
            -1.0, -1.0,  1.0,  1.0, -1.0,  1.0,
        ], dtype="f4")
        self.vbo_fs = self.ctx.buffer(fs_verts.tobytes())
        self.vao_accum = self.ctx.simple_vertex_array(self.prog_accum, self.vbo_fs, "in_pos")
        self.vao_post = self.ctx.simple_vertex_array(self.prog_post, self.vbo_fs, "in_pos")

    def begin_accum(self):
        self.fbo_accum.use()
        self.ctx.disable(moderngl.DEPTH_TEST)
        self.ctx.clear(0.0, 0.0, 0.0, 1.0)

    def begin_scene_sample(self, clear_rgb=(0.04, 0.04, 0.06)):
        self.fbo_msaa.use()
        self.ctx.enable(moderngl.DEPTH_TEST)
        self.ctx.enable(moderngl.BLEND)
        self.ctx.blend_func = (moderngl.SRC_ALPHA, moderngl.ONE_MINUS_SRC_ALPHA)
        self.ctx.clear(clear_rgb[0], clear_rgb[1], clear_rgb[2], 1.0, depth=1.0)

    def end_scene_sample(self, weight: float):
        self.ctx.copy_framebuffer(self.fbo_resolved, self.fbo_msaa)
        self.fbo_accum.use()
        self.ctx.disable(moderngl.DEPTH_TEST)
        self.ctx.enable(moderngl.BLEND)
        self.ctx.blend_func = (moderngl.ONE, moderngl.ONE)
        self.tex_resolved.use(0)
        self.prog_accum["u_tex"].value = 0
        self.prog_accum["u_weight"].value = float(weight)
        self.vao_accum.render()

    def draw_quad(
        self,
        tex,
        mvp: np.ndarray,
        alpha: float = 1.0,
        tint=(1.0, 1.0, 1.0),
        emissive: float = 0.0,
        uv_scale=(1.0, 1.0),
        uv_offset=(0.0, 0.0),
        round_r: float = 0.0,
        depth_mask: bool = True,
        additive: bool = False,
    ):
        self.ctx.depth_mask = depth_mask
        if additive:
            self.ctx.blend_func = (moderngl.SRC_ALPHA, moderngl.ONE)
        else:
            self.ctx.blend_func = (moderngl.SRC_ALPHA, moderngl.ONE_MINUS_SRC_ALPHA)
        tex.use(0)
        self.prog_quad["u_tex"].value = 0
        self.prog_quad["u_mvp"].write(gl_mat4_bytes(mvp))
        self.prog_quad["u_alpha"].value = float(alpha)
        self.prog_quad["u_tint"].value = tuple(float(x) for x in tint)
        self.prog_quad["u_emissive"].value = float(emissive)
        self.prog_quad["u_uv_scale"].value = tuple(float(x) for x in uv_scale)
        self.prog_quad["u_uv_offset"].value = tuple(float(x) for x in uv_offset)
        self.prog_quad["u_round_r"].value = float(round_r)
        self.vao_quad.render()
        self.ctx.depth_mask = True

    def finish_post(
        self,
        t: float,
        ca: float = 0.002,
        bloom: float = 0.22,
        vignette: float = 0.28,
        grain: float = 0.025,
        scanline: float = 0.0,
        flare: float = 0.12,
        flare_col=(1.0, 0.72, 0.48),
        exposure: float = 1.0,
        sat: float = 1.08,
        letterbox: float = 0.0,
    ):
        self.fbo_out.use()
        self.ctx.disable(moderngl.DEPTH_TEST)
        self.ctx.disable(moderngl.BLEND)
        self.tex_accum.use(0)
        p = self.prog_post
        p["u_tex"].value = 0
        p["u_time"].value = float(t)
        p["u_ca"].value = float(ca)
        p["u_bloom"].value = float(bloom)
        p["u_vignette"].value = float(vignette)
        p["u_grain"].value = float(grain)
        p["u_scanline"].value = float(scanline)
        p["u_flare"].value = float(flare)
        p["u_flare_col"].value = tuple(float(x) for x in flare_col)
        p["u_exposure"].value = float(exposure)
        p["u_sat"].value = float(sat)
        p["u_letterbox"].value = float(letterbox)
        self.vao_post.render()

    def read_rgb(self) -> np.ndarray:
        raw = self.fbo_out.read(components=3, alignment=1)
        arr = np.frombuffer(raw, dtype=np.uint8).reshape((self.height, self.width, 3))
        return np.ascontiguousarray(np.flipud(arr))

    def release(self):
        self.ctx.release()
