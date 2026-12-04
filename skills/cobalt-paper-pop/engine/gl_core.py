# [Modified by Gemini - 2026-12-04] OpenGL 3.3 Core (ModernGL) GPU compositor with 4x MSAA, 6x tent shutter blur & analytical SDF shaders
"""ModernGL OpenGL 3.3 GPU renderer core with 4x MSAA, 6x float16 temporal shutter accumulation,
and analytical SDF shaders for stars, ribbons, paper vignette, DoF tilt-shift, iris & blue-bar wipe."""

from __future__ import annotations

import math
from typing import Dict, List, Optional, Sequence, Tuple

import moderngl
import numpy as np

from motion import mat4_identity, perspective_matrix
from textures import TextureAsset

# ---------------------------------------------------------------------------
# GLSL 330 Shaders
# ---------------------------------------------------------------------------

FULLSCREEN_VS = """
#version 330 core
in vec2 in_pos;
out vec2 v_uv;
void main() {
    v_uv = in_pos * 0.5 + 0.5;
    gl_Position = vec4(in_pos, 0.0, 1.0);
}
"""

# 1. Paper studio radial vignette backdrop (100% full-bleed, high-key studio paper)
PAPER_BG_FS = """
#version 330 core
in vec2 v_uv;
out vec4 fragColor;
uniform vec3 u_center_col;
uniform vec3 u_edge_col;
uniform vec3 u_corner_col;
uniform float u_aspect;
void main() {
    vec2 p = (v_uv - 0.5) * 2.0;
    vec2 pa = vec2(p.x * u_aspect, p.y);
    float r = length(pa) / sqrt(u_aspect * u_aspect + 1.0);
    // Smooth two-stage studio paper falloff calibrated to Ref #6 (blank paper mean_luma ~238.5, white_gt242 = 0)
    float t1 = smoothstep(0.06, 0.70, r);
    float t2 = smoothstep(0.50, 1.02, r);
    vec3 col = mix(u_center_col * 0.992, u_edge_col * 0.985, t1);
    col = mix(col, u_corner_col * 0.975, t2);
    fragColor = vec4(col, 1.0);
}
"""

# 2. Universal 3D Textured Quad Shader
# Supports:
#   - 3D MVP transform
#   - Optional tilt-shift / depth-of-field blur (u_dof_strength, u_dof_focus_v, u_extra_blur)
#   - Optional circular iris mask with feathered edge (u_iris_enabled, u_iris_radius, u_iris_feather, u_aspect)
#   - Optional horizontal slit vertical clip (u_slit_half_h)
#   - Optional world-X wipe / color inversion (u_wipe_mode, u_wipe_x_min, u_wipe_x_max, u_invert_color)
#   - Optional horizontal clip reveal (u_reveal_u0, u_reveal_u1)
QUAD_3D_VS = """
#version 330 core
in vec3 in_pos;
in vec2 in_uv;
uniform mat4 u_mvp;
out vec2 v_uv;
out vec2 v_ndc;
out vec2 v_local;
void main() {
    vec4 clip = u_mvp * vec4(in_pos, 1.0);
    gl_Position = clip;
    v_uv = in_uv;
    v_ndc = clip.xy / max(clip.w, 1e-5);
    v_local = in_pos.xy;
}
"""

QUAD_3D_FS = """
#version 330 core
in vec2 v_uv;
in vec2 v_ndc;
in vec2 v_local;
out vec4 fragColor;

uniform sampler2D u_tex;
uniform vec4 u_tint;
uniform float u_alpha;
uniform float u_aspect;
uniform vec2 u_resolution;

// Tilt-shift DoF + uniform radial blur (used on Spotify 3D card & iris collapse)
uniform float u_dof_strength;
uniform float u_dof_focus_v;
uniform float u_extra_blur;
uniform vec2 u_texel_size;

// Circular iris clip in screen space
uniform int u_iris_enabled;
uniform float u_iris_radius;
uniform float u_iris_feather;

// Horizontal slit aperture clip in screen space (NDC y)
uniform int u_slit_enabled;
uniform float u_slit_half_ndc;

// Horizontal UV reveal clip
uniform float u_reveal_u0;
uniform float u_reveal_u1;

// Wipe-color inversion mode (Act 5 bottom line: charcoal -> white inside blue bar wipe)
uniform int u_wipe_mode;
uniform float u_wipe_u_cut;
uniform vec3 u_wipe_alt_col;

vec4 sample_dof(vec2 uv, float radius_px) {
    if (radius_px < 0.35) {
        return texture(u_tex, uv);
    }
    vec2 step_uv = u_texel_size * radius_px;
    // 13-tap Vogel-disk Gaussian kernel for smooth optical bokeh without banding
    vec4 acc = texture(u_tex, uv) * 0.16;
    const vec2 offs[12] = vec2[12](
        vec2( 0.45,  0.00), vec2(-0.45,  0.00),
        vec2( 0.00,  0.45), vec2( 0.00, -0.45),
        vec2( 0.72,  0.52), vec2(-0.72,  0.52),
        vec2( 0.72, -0.52), vec2(-0.72, -0.52),
        vec2( 1.00,  0.00), vec2(-1.00,  0.00),
        vec2( 0.00,  1.00), vec2( 0.00, -1.00)
    );
    const float wts[12] = float[12](
        0.095, 0.095, 0.095, 0.095,
        0.068, 0.068, 0.068, 0.068,
        0.047, 0.047, 0.047, 0.047
    );
    for (int i = 0; i < 12; ++i) {
        acc += texture(u_tex, uv + offs[i] * step_uv) * wts[i];
    }
    return acc;
}

void main() {
    if (v_uv.x < u_reveal_u0 || v_uv.x > u_reveal_u1) {
        discard;
    }

    // Exact screen-space NDC from gl_FragCoord (immune to 3D tilted plane clip.w interpolation!)
    vec2 screen_ndc = (gl_FragCoord.xy / max(u_resolution, vec2(1.0))) * 2.0 - 1.0;

    float blur_r = u_extra_blur;
    if (u_dof_strength > 0.001) {
        // Vertical tilt-shift depth-of-field around active lyric line
        float dy = abs(v_uv.y - u_dof_focus_v);
        float coc = smoothstep(0.05, 0.30, dy);
        blur_r += coc * u_dof_strength;
    }

    vec4 tex = sample_dof(v_uv, blur_r);
    vec3 col = tex.rgb * u_tint.rgb;
    float a = tex.a * u_tint.a * u_alpha;

    // Blue-bar wipe inversion (Act 5): crisp transition from charcoal to pure white inside bar
    if (u_wipe_mode == 1) {
        float w_in = 1.0 - smoothstep(u_wipe_u_cut - 0.0025, u_wipe_u_cut + 0.0025, v_uv.x);
        col = mix(col, u_wipe_alt_col, w_in);
    }

    // Horizontal slit clip (Act 2 collapse) using exact screen NDC
    if (u_slit_enabled == 1) {
        float edge = 0.006;
        float slit_mask = 1.0 - smoothstep(u_slit_half_ndc - edge, u_slit_half_ndc + edge, abs(screen_ndc.y));
        a *= slit_mask;
    }

    // Circular iris mask with feathered edge (Act 1 open & close) using exact screen NDC
    if (u_iris_enabled == 1) {
        vec2 p = vec2(screen_ndc.x * u_aspect, screen_ndc.y);
        float d = length(p);
        float mask = 1.0 - smoothstep(u_iris_radius - u_iris_feather, u_iris_radius + u_iris_feather, d);
        a *= mask;
    }

    if (a < 0.002) discard;
    fragColor = vec4(col, a);
}
"""

# 3. Solid / Gradient 3D Rectangle Shader (Cobalt bands, script pill box, Act 5 blue inversion bar, soft shadow)
RECT_3D_VS = """
#version 330 core
in vec3 in_pos;
in vec2 in_uv;
uniform mat4 u_mvp;
out vec2 v_uv;
out vec2 v_ndc;
void main() {
    vec4 clip = u_mvp * vec4(in_pos, 1.0);
    gl_Position = clip;
    v_uv = in_uv;
    v_ndc = clip.xy / max(clip.w, 1e-5);
}
"""

RECT_3D_FS = """
#version 330 core
in vec2 v_uv;
in vec2 v_ndc;
out vec4 fragColor;

uniform vec3 u_col_top;
uniform vec3 u_col_bot;
uniform float u_alpha;
uniform float u_feather;     // >0 gives soft Gaussian-like drop-shadow quad
uniform float u_reveal_u0;
uniform float u_reveal_u1;
uniform int u_slit_enabled;
uniform float u_slit_half_ndc;
uniform vec2 u_resolution;

void main() {
    if (v_uv.x < u_reveal_u0 || v_uv.x > u_reveal_u1) discard;
    vec3 col = mix(u_col_top, u_col_bot, clamp(v_uv.y, 0.0, 1.0));
    float a = u_alpha;
    if (u_feather > 0.001) {
        vec2 d = min(v_uv, 1.0 - v_uv);
        float fx = smoothstep(0.0, u_feather, d.x);
        float fy = smoothstep(0.0, u_feather, d.y);
        a *= fx * fy;
    }
    if (u_slit_enabled == 1) {
        float screen_y = (gl_FragCoord.y / max(u_resolution.y, 1.0)) * 2.0 - 1.0;
        float edge = 0.006;
        a *= 1.0 - smoothstep(u_slit_half_ndc - edge, u_slit_half_ndc + edge, abs(screen_y));
    }
    if (a < 0.002) discard;
    fragColor = vec4(col, a);
}
"""

# 4. Analytical SDF 3D Star Shader
# Supports:
#   - u_star_type == 0: 4-point concave astroid sparkle (solid or outline + soft outer blue bloom!)
#   - u_star_type == 1: 5-point classic polygon star (solid with crisp AA or soft DoF blur + subtle shadow!)
STAR_3D_VS = """
#version 330 core
in vec3 in_pos;
in vec2 in_uv;
uniform mat4 u_mvp;
out vec2 v_uv;
void main() {
    gl_Position = u_mvp * vec4(in_pos, 1.0);
    v_uv = in_uv;
}
"""

STAR_3D_FS = """
#version 330 core
in vec2 v_uv;
out vec4 fragColor;

uniform int u_star_type;     // 0 = 4-point astroid, 1 = 5-point classic star
uniform int u_outline_mode;  // 0 = solid fill, 1 = thin outline
uniform float u_stroke_w;    // stroke thickness in local [-1..1] units (e.g. 0.055)
uniform float u_softness;    // edge blur (0.012 sharp .. 0.14 DoF bokeh)
uniform float u_bloom;       // subtle outer blue halo strength
uniform float u_shadow;      // subtle offset drop shadow strength
uniform vec3 u_col_top;
uniform vec3 u_col_bot;
uniform float u_alpha;

// Exact signed distance to a 4-point concave astroid/diamond star (Y2K sparkle)
float sdAstroid4(vec2 p, float r, float pinch) {
    p = abs(p);
    if (p.y > p.x) p = p.yx;
    float c = r * (1.0 + pinch);
    float rad = length(vec2(r - c, -c));
    vec2 q = p - vec2(c, c);
    if (q.x * (-c) - q.y * (r - c) <= 0.0) {
        return length(p - vec2(r, 0.0));
    }
    return rad - length(q);
}

// Exact signed distance to a regular 5-point star (Inigo Quilez exact formulation)
float sdStar5(vec2 p, float r, float rf) {
    const vec2 k1 = vec2(0.809016994375, -0.587785252292);
    const vec2 k2 = vec2(-k1.x, k1.y);
    p.x = abs(p.x);
    p -= 2.0 * max(dot(k1, p), 0.0) * k1;
    p -= 2.0 * max(dot(k2, p), 0.0) * k2;
    p.x = abs(p.x);
    p.y -= r;
    vec2 ba = rf * vec2(-k1.y, k1.x) - vec2(0.0, 1.0);
    float h = clamp(dot(p, ba) / dot(ba, ba), 0.0, r);
    return length(p - ba * h) * sign(p.y * ba.x - p.x * ba.y);
}

float eval_sdf(vec2 p) {
    if (u_star_type == 0) {
        // Crisp Y2K 4-point concave sparkle (slightly plump waist matching h06/h09/h11/h12)
        return sdAstroid4(p, 0.78, 0.22);
    } else {
        // Rotate so one tip points straight up
        vec2 q = vec2(p.x, -p.y);
        return sdStar5(q, 0.80, 0.44);
    }
}

void main() {
    vec2 p = (v_uv - 0.5) * 2.0;
    float d = eval_sdf(p);
    float aa = max(fwidth(d) * 1.25, u_softness);
    vec3 col = mix(u_col_top, u_col_bot, clamp(v_uv.y, 0.0, 1.0));

    float shape_a = 0.0;
    float glow_a = 0.0;
    if (u_outline_mode == 1) {
        float dist_line = abs(d);
        shape_a = 1.0 - smoothstep(u_stroke_w - aa, u_stroke_w + aa, dist_line);
        if (u_bloom > 0.001) {
            glow_a = exp(-max(dist_line - u_stroke_w * 0.5, 0.0) * 11.5) * u_bloom;
        }
    } else {
        shape_a = 1.0 - smoothstep(-aa * 0.5, aa, d);
        if (u_bloom > 0.001) {
            glow_a = exp(-max(d, 0.0) * 9.0) * u_bloom;
        }
    }

    // Subtle soft drop shadow underneath star (gives crisp paper-pop elevation)
    float sh_a = 0.0;
    if (u_shadow > 0.001) {
        float d_sh = eval_sdf(p - vec2(0.032, 0.042));
        if (u_outline_mode == 1) {
            sh_a = (1.0 - smoothstep(u_stroke_w, u_stroke_w + 0.075, abs(d_sh))) * u_shadow;
        } else {
            sh_a = (1.0 - smoothstep(-0.02, 0.085, d_sh)) * u_shadow;
        }
    }

    vec3 glow_col = mix(col, vec3(0.44, 0.50, 0.96), 0.35);
    vec3 sh_col = vec3(0.16, 0.19, 0.44);

    // Composite shadow -> outer bloom -> crisp shape
    float a_bg = clamp(sh_a + glow_a * (1.0 - sh_a), 0.0, 1.0);
    vec3 c_bg = (sh_col * sh_a + glow_col * glow_a * (1.0 - sh_a)) / max(a_bg, 1e-5);

    float out_a = shape_a + a_bg * (1.0 - shape_a);
    vec3 out_col = (col * shape_a + c_bg * a_bg * (1.0 - shape_a)) / max(out_a, 1e-5);

    out_a *= u_alpha;
    if (out_a < 0.002) discard;
    fragColor = vec4(out_col, out_a);
}
"""

# 5. Procedural Anti-Aliased Ribbon Shader (Smooth Rounded-Cap Polyline SDF in Screen Space)
# Used for Act 2 Double-Helix Sine Ribbons AND Act 4 Thick S-Curve Cobalt Spline Ribbon!
RIBBON_FS = """
#version 330 core
in vec2 v_uv;
out vec4 fragColor;

uniform int u_count;
uniform vec2 u_pts[48];
uniform float u_half_w;
uniform float u_aspect;
uniform vec3 u_col_top;
uniform vec3 u_col_bot;
uniform float u_alpha;
uniform float u_shadow;
uniform int u_slit_enabled;
uniform float u_slit_half_ndc;

float sdSegment(vec2 p, vec2 a, vec2 b) {
    vec2 pa = p - a;
    vec2 ba = b - a;
    float h = clamp(dot(pa, ba) / max(dot(ba, ba), 1e-8), 0.0, 1.0);
    return length(pa - ba * h);
}

void main() {
    if (u_count < 2) discard;
    vec2 ndc = v_uv * 2.0 - 1.0;
    if (u_slit_enabled == 1) {
        if (abs(ndc.y) > u_slit_half_ndc + 0.01) discard;
    }

    vec2 p = vec2(ndc.x * u_aspect, ndc.y);
    float d = 1e6;
    float d_sh = 1e6;
    vec2 p_sh = p - vec2(0.012, -0.016);

    for (int i = 0; i < 47; ++i) {
        if (i >= u_count - 1) break;
        vec2 a = u_pts[i];
        vec2 b = u_pts[i + 1];
        d = min(d, sdSegment(p, a, b));
        if (u_shadow > 0.001) {
            d_sh = min(d_sh, sdSegment(p_sh, a, b));
        }
    }

    float aa = 0.0038;
    float body_a = 1.0 - smoothstep(u_half_w - aa, u_half_w + aa, d);
    float sh_a = 0.0;
    if (u_shadow > 0.001) {
        sh_a = (1.0 - smoothstep(u_half_w - 0.005, u_half_w + 0.032, d_sh)) * u_shadow;
    }

    // Subtle shading across ribbon body for tactile editorial richness
    vec3 col = mix(u_col_top, u_col_bot, clamp(1.0 - v_uv.y, 0.0, 1.0));
    float inner_hi = clamp(1.0 - d / max(u_half_w, 1e-4), 0.0, 1.0);
    col = mix(col, col * 1.06 + vec3(0.02, 0.02, 0.04), inner_hi * 0.25);

    vec3 sh_col = vec3(0.14, 0.17, 0.42);
    float out_a = body_a + sh_a * (1.0 - body_a);
    vec3 out_col = (col * body_a + sh_col * sh_a * (1.0 - body_a)) / max(out_a, 1e-5);

    if (u_slit_enabled == 1) {
        float slit_m = 1.0 - smoothstep(u_slit_half_ndc - 0.006, u_slit_half_ndc + 0.006, abs(ndc.y));
        out_a *= slit_m;
    }

    out_a *= u_alpha;
    if (out_a < 0.002) discard;
    fragColor = vec4(out_col, out_a);
}
"""

# 6. Subframe Accumulation & Final Resolve Shaders
ACCUM_FS = """
#version 330 core
in vec2 v_uv;
out vec4 fragColor;
uniform sampler2D u_subframe;
uniform float u_weight;
void main() {
    vec4 c = texture(u_subframe, v_uv);
    fragColor = vec4(c.rgb * u_weight, u_weight);
}
"""

RESOLVE_FS = """
#version 330 core
in vec2 v_uv;
out vec4 fragColor;
uniform sampler2D u_accum;
void main() {
    // Flip Y on final output so OpenGL read() returns top-down RGB24 directly for FFmpeg
    vec4 c = texture(u_accum, vec2(v_uv.x, 1.0 - v_uv.y));
    vec3 rgb = c.rgb / max(c.a, 1e-5);
    fragColor = vec4(clamp(rgb, 0.0, 1.0), 1.0);
}
"""


class GLRenderer:
    """OpenGL 3.3 Core renderer with 4x MSAA subframe FBO + float16 temporal shutter accumulator."""

    def __init__(self, width: int, height: int):
        self.width = int(width)
        self.height = int(height)
        self.aspect = self.width / float(self.height)
        self.ctx = moderngl.create_standalone_context(require=330)
        self.ctx.enable(moderngl.BLEND)
        self.ctx.blend_func = (moderngl.SRC_ALPHA, moderngl.ONE_MINUS_SRC_ALPHA)

        # MSAA 4x render target -> resolved subframe texture -> float16 accumulation FBO -> uint8 output FBO
        samples = 4
        try:
            self.msaa_color = self.ctx.renderbuffer((self.width, self.height), components=4, samples=samples, dtype="f1")
            self.msaa_fbo = self.ctx.framebuffer(color_attachments=[self.msaa_color])
            self.use_msaa = True
        except Exception:
            self.msaa_color = None
            self.msaa_fbo = None
            self.use_msaa = False

        self.sub_tex = self.ctx.texture((self.width, self.height), 4, dtype="f1")
        self.sub_tex.filter = (moderngl.LINEAR, moderngl.LINEAR)
        self.sub_fbo = self.ctx.framebuffer(color_attachments=[self.sub_tex])

        self.accum_tex = self.ctx.texture((self.width, self.height), 4, dtype="f2")
        self.accum_tex.filter = (moderngl.LINEAR, moderngl.LINEAR)
        self.accum_fbo = self.ctx.framebuffer(color_attachments=[self.accum_tex])

        self.out_tex = self.ctx.texture((self.width, self.height), 3, dtype="f1")
        self.out_fbo = self.ctx.framebuffer(color_attachments=[self.out_tex])

        # Compile programs
        self.paper_prog = self.ctx.program(vertex_shader=FULLSCREEN_VS, fragment_shader=PAPER_BG_FS)
        self.quad_prog = self.ctx.program(vertex_shader=QUAD_3D_VS, fragment_shader=QUAD_3D_FS)
        self.rect_prog = self.ctx.program(vertex_shader=RECT_3D_VS, fragment_shader=RECT_3D_FS)
        self.star_prog = self.ctx.program(vertex_shader=STAR_3D_VS, fragment_shader=STAR_3D_FS)
        self.ribbon_prog = self.ctx.program(vertex_shader=FULLSCREEN_VS, fragment_shader=RIBBON_FS)
        self.accum_prog = self.ctx.program(vertex_shader=FULLSCREEN_VS, fragment_shader=ACCUM_FS)
        self.resolve_prog = self.ctx.program(vertex_shader=FULLSCREEN_VS, fragment_shader=RESOLVE_FS)

        # Fullscreen quad VBO
        fs_verts = np.array([
            -1.0, -1.0,
             1.0, -1.0,
            -1.0,  1.0,
             1.0,  1.0,
        ], dtype="f4")
        self.fs_vbo = self.ctx.buffer(fs_verts.tobytes())
        self.paper_vao = self.ctx.simple_vertex_array(self.paper_prog, self.fs_vbo, "in_pos")
        self.ribbon_vao = self.ctx.simple_vertex_array(self.ribbon_prog, self.fs_vbo, "in_pos")
        self.accum_vao = self.ctx.simple_vertex_array(self.accum_prog, self.fs_vbo, "in_pos")
        self.resolve_vao = self.ctx.simple_vertex_array(self.resolve_prog, self.fs_vbo, "in_pos")

        # Unit 3D quad centered at origin: x in [-0.5, 0.5], y in [-0.5, 0.5], z = 0
        # UV: top-left (0,0) -> bottom-right (1,1) matching PIL top-down image layout!
        q_verts = np.array([
            -0.5, -0.5, 0.0,  0.0, 1.0,
             0.5, -0.5, 0.0,  1.0, 1.0,
            -0.5,  0.5, 0.0,  0.0, 0.0,
             0.5,  0.5, 0.0,  1.0, 0.0,
        ], dtype="f4")
        self.quad_vbo = self.ctx.buffer(q_verts.tobytes())
        self.quad_vao = self.ctx.simple_vertex_array(self.quad_prog, self.quad_vbo, "in_pos", "in_uv")
        self.rect_vao = self.ctx.simple_vertex_array(self.rect_prog, self.quad_vbo, "in_pos", "in_uv")
        self.star_vao = self.ctx.simple_vertex_array(self.star_prog, self.quad_vbo, "in_pos", "in_uv")

        self._textures: List[moderngl.Texture] = []
        self._proj_default = perspective_matrix(45.0, self.aspect, 0.05, 50.0)

    def upload_texture(self, asset: TextureAsset, mipmap: bool = True) -> moderngl.Texture:
        tex = self.ctx.texture((asset.width, asset.height), 4, data=asset.rgba.tobytes())
        if mipmap:
            tex.build_mipmaps()
            tex.filter = (moderngl.LINEAR_MIPMAP_LINEAR, moderngl.LINEAR)
            try:
                tex.anisotropy = 8.0
            except Exception:
                pass
        else:
            tex.filter = (moderngl.LINEAR, moderngl.LINEAR)
        tex.repeat_x = False
        tex.repeat_y = False
        self._textures.append(tex)
        return tex

    def begin_frame_accum(self):
        self.accum_fbo.use()
        self.ctx.viewport = (0, 0, self.width, self.height)
        self.ctx.clear(0.0, 0.0, 0.0, 0.0)

    def begin_subframe(self):
        if self.use_msaa and self.msaa_fbo is not None:
            self.msaa_fbo.use()
        else:
            self.sub_fbo.use()
        self.ctx.viewport = (0, 0, self.width, self.height)
        self.ctx.enable(moderngl.BLEND)
        self.ctx.blend_func = (moderngl.SRC_ALPHA, moderngl.ONE_MINUS_SRC_ALPHA)
        self.ctx.clear(1.0, 1.0, 1.0, 1.0)

    def commit_subframe(self, weight: float):
        if self.use_msaa and self.msaa_fbo is not None:
            self.ctx.copy_framebuffer(self.sub_fbo, self.msaa_fbo)
        self.accum_fbo.use()
        self.ctx.viewport = (0, 0, self.width, self.height)
        self.ctx.enable(moderngl.BLEND)
        self.ctx.blend_func = (moderngl.ONE, moderngl.ONE)
        self.sub_tex.use(0)
        self.accum_prog["u_subframe"].value = 0
        self.accum_prog["u_weight"].value = float(weight)
        self.accum_vao.render(moderngl.TRIANGLE_STRIP)

    def resolve_frame_rgb24(self) -> bytes:
        self.out_fbo.use()
        self.ctx.viewport = (0, 0, self.width, self.height)
        self.ctx.disable(moderngl.BLEND)
        self.accum_tex.use(0)
        self.resolve_prog["u_accum"].value = 0
        self.resolve_vao.render(moderngl.TRIANGLE_STRIP)
        return self.out_fbo.read(components=3, alignment=1)

    def draw_paper_bg(
        self,
        center_rgb: Tuple[float, float, float],
        edge_rgb: Tuple[float, float, float],
        corner_rgb: Tuple[float, float, float],
    ):
        self.ctx.disable(moderngl.BLEND)
        self.paper_prog["u_center_col"].value = center_rgb
        self.paper_prog["u_edge_col"].value = edge_rgb
        self.paper_prog["u_corner_col"].value = corner_rgb
        self.paper_prog["u_aspect"].value = self.aspect
        self.paper_vao.render(moderngl.TRIANGLE_STRIP)
        self.ctx.enable(moderngl.BLEND)
        self.ctx.blend_func = (moderngl.SRC_ALPHA, moderngl.ONE_MINUS_SRC_ALPHA)

    def draw_quad(
        self,
        tex: moderngl.Texture,
        mvp: Sequence[float],
        alpha: float = 1.0,
        tint: Tuple[float, float, float, float] = (1.0, 1.0, 1.0, 1.0),
        dof_strength: float = 0.0,
        dof_focus_v: float = 0.45,
        extra_blur: float = 0.0,
        iris_radius: Optional[float] = None,
        iris_feather: float = 0.025,
        slit_half_ndc: Optional[float] = None,
        reveal_u0: float = 0.0,
        reveal_u1: float = 1.0,
        wipe_u_cut: Optional[float] = None,
        wipe_alt_col: Tuple[float, float, float] = (1.0, 1.0, 1.0),
    ):
        if alpha <= 0.002:
            return
        tex.use(0)
        p = self.quad_prog
        p["u_tex"].value = 0
        p["u_mvp"].write(np.array(mvp, dtype="f4").tobytes())
        p["u_tint"].value = tint
        p["u_alpha"].value = float(alpha)
        p["u_aspect"].value = self.aspect
        p["u_resolution"].value = (float(self.width), float(self.height))
        p["u_dof_strength"].value = float(dof_strength)
        p["u_dof_focus_v"].value = float(dof_focus_v)
        p["u_extra_blur"].value = float(extra_blur)
        p["u_texel_size"].value = (1.0 / max(tex.width, 1), 1.0 / max(tex.height, 1))
        if iris_radius is not None:
            p["u_iris_enabled"].value = 1
            p["u_iris_radius"].value = float(iris_radius)
            p["u_iris_feather"].value = float(iris_feather)
        else:
            p["u_iris_enabled"].value = 0
            p["u_iris_radius"].value = 3.0
            p["u_iris_feather"].value = 0.02
        if slit_half_ndc is not None:
            p["u_slit_enabled"].value = 1
            p["u_slit_half_ndc"].value = float(slit_half_ndc)
        else:
            p["u_slit_enabled"].value = 0
            p["u_slit_half_ndc"].value = 2.0
        p["u_reveal_u0"].value = float(reveal_u0)
        p["u_reveal_u1"].value = float(reveal_u1)
        if wipe_u_cut is not None:
            p["u_wipe_mode"].value = 1
            p["u_wipe_u_cut"].value = float(wipe_u_cut)
            p["u_wipe_alt_col"].value = wipe_alt_col
        else:
            p["u_wipe_mode"].value = 0
            p["u_wipe_u_cut"].value = -1.0
            p["u_wipe_alt_col"].value = wipe_alt_col
        self.quad_vao.render(moderngl.TRIANGLE_STRIP)

    def draw_rect(
        self,
        mvp: Sequence[float],
        col_top: Tuple[float, float, float],
        col_bot: Optional[Tuple[float, float, float]] = None,
        alpha: float = 1.0,
        feather: float = 0.0,
        reveal_u0: float = 0.0,
        reveal_u1: float = 1.0,
        slit_half_ndc: Optional[float] = None,
    ):
        if alpha <= 0.002:
            return
        p = self.rect_prog
        p["u_mvp"].write(np.array(mvp, dtype="f4").tobytes())
        p["u_col_top"].value = col_top
        p["u_col_bot"].value = col_bot if col_bot is not None else col_top
        p["u_alpha"].value = float(alpha)
        p["u_feather"].value = float(feather)
        p["u_reveal_u0"].value = float(reveal_u0)
        p["u_reveal_u1"].value = float(reveal_u1)
        p["u_resolution"].value = (float(self.width), float(self.height))
        if slit_half_ndc is not None:
            p["u_slit_enabled"].value = 1
            p["u_slit_half_ndc"].value = float(slit_half_ndc)
        else:
            p["u_slit_enabled"].value = 0
            p["u_slit_half_ndc"].value = 2.0
        self.rect_vao.render(moderngl.TRIANGLE_STRIP)

    def draw_star(
        self,
        mvp: Sequence[float],
        col_top: Tuple[float, float, float],
        col_bot: Optional[Tuple[float, float, float]] = None,
        alpha: float = 1.0,
        star_type: int = 0,
        outline: bool = False,
        stroke_w: float = 0.052,
        softness: float = 0.012,
        bloom: float = 0.0,
        shadow: float = 0.0,
    ):
        if alpha <= 0.002:
            return
        p = self.star_prog
        p["u_mvp"].write(np.array(mvp, dtype="f4").tobytes())
        p["u_star_type"].value = int(star_type)
        p["u_outline_mode"].value = 1 if outline else 0
        p["u_stroke_w"].value = float(stroke_w)
        p["u_softness"].value = float(softness)
        p["u_bloom"].value = float(bloom)
        p["u_shadow"].value = float(shadow)
        p["u_col_top"].value = col_top
        p["u_col_bot"].value = col_bot if col_bot is not None else col_top
        p["u_alpha"].value = float(alpha)
        self.star_vao.render(moderngl.TRIANGLE_STRIP)

    def draw_ribbon(
        self,
        pts_aspect_ndc: Sequence[Tuple[float, float]],
        half_w: float,
        col_top: Tuple[float, float, float],
        col_bot: Optional[Tuple[float, float, float]] = None,
        alpha: float = 1.0,
        shadow: float = 0.16,
        slit_half_ndc: Optional[float] = None,
    ):
        n = min(48, len(pts_aspect_ndc))
        if n < 2 or alpha <= 0.002:
            return
        arr = np.zeros((48, 2), dtype="f4")
        for i in range(n):
            arr[i, 0] = float(pts_aspect_ndc[i][0])
            arr[i, 1] = float(pts_aspect_ndc[i][1])
        p = self.ribbon_prog
        p["u_count"].value = int(n)
        p["u_pts"].write(arr.tobytes())
        p["u_half_w"].value = float(half_w)
        p["u_aspect"].value = self.aspect
        p["u_col_top"].value = col_top
        p["u_col_bot"].value = col_bot if col_bot is not None else col_top
        p["u_alpha"].value = float(alpha)
        p["u_shadow"].value = float(shadow)
        if slit_half_ndc is not None:
            p["u_slit_enabled"].value = 1
            p["u_slit_half_ndc"].value = float(slit_half_ndc)
        else:
            p["u_slit_enabled"].value = 0
            p["u_slit_half_ndc"].value = 2.0
        self.ribbon_vao.render(moderngl.TRIANGLE_STRIP)

    def release(self):
        for t in self._textures:
            try:
                t.release()
            except Exception:
                pass
        self._textures.clear()
        for obj in (
            self.paper_vao, self.ribbon_vao, self.accum_vao, self.resolve_vao,
            self.quad_vao, self.rect_vao, self.star_vao,
            self.fs_vbo, self.quad_vbo,
            self.paper_prog, self.quad_prog, self.rect_prog, self.star_prog,
            self.ribbon_prog, self.accum_prog, self.resolve_prog,
            self.msaa_fbo, self.msaa_color, self.sub_fbo, self.sub_tex,
            self.accum_fbo, self.accum_tex, self.out_fbo, self.out_tex,
        ):
            if obj is not None:
                try:
                    obj.release()
                except Exception:
                    pass
        try:
            self.ctx.release()
        except Exception:
            pass
