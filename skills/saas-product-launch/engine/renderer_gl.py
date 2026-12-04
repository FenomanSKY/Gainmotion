# [Modified by Gemini - 2026-12-05] Hardware-accelerated OpenGL 3.3 Core (ModernGL) renderer with 4x MSAA, 8x float16 tent-weighted shutter blur, 3D phone mesh, barrel-lens map, and CRT halation
from __future__ import annotations

import math
from typing import Any

import moderngl
import numpy as np
from PIL import Image


_QUAD_VERT = """
#version 330 core
in vec2 in_pos;
in vec2 in_uv;
out vec2 v_uv;
void main() {
    v_uv = in_uv;
    gl_Position = vec4(in_pos, 0.0, 1.0);
}
"""

_STUDIO_BG_FRAG = """
#version 330 core
in vec2 v_uv;
out vec4 fragColor;

uniform vec3 u_top;
uniform vec3 u_mid;
uniform vec3 u_cloud;
uniform float u_time;

void main() {
    // v_uv.y: 0 = top of screen, 1 = bottom of screen
    vec2 uv = v_uv;
    // Ultra-gentle studio ambient cloud breathing (calm & steady, zero flicker)
    float drift_x = sin(u_time * 0.22) * 0.014;
    float drift_y = cos(u_time * 0.17) * 0.010;

    // Base soft studio vertical gradient
    vec3 col = mix(u_top, u_mid, smoothstep(0.0, 1.0, uv.y * 0.85 + uv.x * 0.15));

    // Soft bright radial studio key lobes (upper-left & lower-right)
    vec2 aspect = vec2(1.7778, 1.0);
    float d_key1 = length((uv - vec2(0.24 + drift_x, 0.14 + drift_y)) * aspect);
    float d_key2 = length((uv - vec2(0.78 - drift_x, 0.84 - drift_y)) * aspect);
    float key_mask = exp(-d_key1 * d_key1 * 2.4) * 0.55 + exp(-d_key2 * d_key2 * 2.8) * 0.45;
    col = mix(col, u_top, clamp(key_mask, 0.0, 0.72));

    // Soft cool ambient cloud shadow lobes (upper-right & lower-left)
    float d_sh1 = length((uv - vec2(0.79 + drift_x * 0.7, 0.30 - drift_y * 0.6)) * aspect);
    float d_sh2 = length((uv - vec2(0.20 - drift_x * 0.6, 0.76 + drift_y * 0.7)) * aspect);
    float sh_mask = exp(-d_sh1 * d_sh1 * 2.1) * 0.52 + exp(-d_sh2 * d_sh2 * 2.3) * 0.48;
    col = mix(col, u_cloud, clamp(sh_mask, 0.0, 0.65));

    // Gentle diagonal studio sweep
    float diag = smoothstep(-0.3, 1.2, uv.x * 0.5 + uv.y * 0.5);
    col = mix(col, u_mid, diag * 0.14);

    // Keep within soft studio bounds (never flat #FFFFFF -> white_gt242_frames == 0)
    col = clamp(col, vec3(0.0), vec3(0.955));
    fragColor = vec4(col, 1.0);
}
"""

_SPRITE_VERT = """
#version 330 core
in vec2 in_pos;   // [-0.5, +0.5] quad
in vec2 in_uv;    // [0, 1]

uniform vec2 u_res;
uniform vec2 u_center;
uniform vec2 u_size;
uniform float u_rot;

out vec2 v_uv;
out vec2 v_screen_px;

void main() {
    vec2 local = in_pos * u_size;
    float c = cos(u_rot);
    float s = sin(u_rot);
    vec2 rot_p = vec2(local.x * c - local.y * s, local.x * s + local.y * c);
    vec2 px = u_center + rot_p;
    v_screen_px = px;
    v_uv = in_uv;
    // Y-down NDC so GL row 0 == top of video frame
    vec2 ndc = (px / u_res) * 2.0 - 1.0;
    gl_Position = vec4(ndc, 0.0, 1.0);
}
"""

_SPRITE_FRAG = """
#version 330 core
in vec2 v_uv;
in vec2 v_screen_px;
out vec4 fragColor;

uniform sampler2D u_tex;
uniform vec2 u_tex_size;
uniform float u_alpha;
uniform float u_blur_px;
uniform float u_h_blur_px;
uniform vec3 u_tint;
uniform int u_use_tint;

// Optional rounded-rect clip in screen pixel space (for Scene 8 overflow:hidden!)
uniform int u_clip_enabled;
uniform vec4 u_clip_rect;   // cx, cy, half_w, half_h
uniform float u_clip_radius;

float roundedBoxSDF(vec2 p, vec2 b, float r) {
    vec2 q = abs(p) - b + vec2(r);
    return length(max(q, 0.0)) + min(max(q.x, q.y), 0.0) - r;
}

vec4 sampleTex(vec2 uv) {
    if (uv.x < 0.0 || uv.x > 1.0 || uv.y < 0.0 || uv.y > 1.0) {
        return vec4(0.0);
    }
    vec4 s = texture(u_tex, uv);
    // Premultiply for halo-free Gaussian blur blending
    return vec4(s.rgb * s.a, s.a);
}

void main() {
    vec4 accum = vec4(0.0);
    vec2 inv_sz = 1.0 / max(u_tex_size, vec2(1.0));

    if (u_h_blur_px > 0.35) {
        // Horizontal directional motion/CRT smear
        float wsum = 0.0;
        for (int i = -6; i <= 6; ++i) {
            float fi = float(i) / 6.0;
            float w = exp(-2.2 * fi * fi);
            vec2 off = vec2(fi * u_h_blur_px * 2.4 * inv_sz.x, 0.0);
            accum += sampleTex(v_uv + off) * w;
            wsum += w;
        }
        accum /= max(wsum, 1e-5);
    } else if (u_blur_px > 0.25) {
        // Smooth 25-tap Gaussian defocus blur (sigma = u_blur_px)
        float wsum = 0.0;
        float step_px = u_blur_px * 0.92;
        for (int iy = -2; iy <= 2; ++iy) {
            for (int ix = -2; ix <= 2; ++ix) {
                vec2 o = vec2(float(ix), float(iy));
                float r2 = dot(o, o);
                float w = exp(-0.42 * r2);
                accum += sampleTex(v_uv + o * step_px * inv_sz) * w;
                wsum += w;
            }
        }
        accum /= max(wsum, 1e-5);
    } else {
        accum = sampleTex(v_uv);
    }

    float a = accum.a * u_alpha;
    if (a <= 0.0005) discard;
    vec3 rgb = accum.rgb / max(accum.a, 1e-5);
    if (u_use_tint == 1) {
        rgb = u_tint;
    }

    if (u_clip_enabled == 1) {
        float d = roundedBoxSDF(v_screen_px - u_clip_rect.xy, u_clip_rect.zw, u_clip_radius);
        float clip_a = 1.0 - smoothstep(-1.0, 1.0, d);
        a *= clip_a;
        if (a <= 0.0005) discard;
    }

    fragColor = vec4(rgb, a);
}
"""

_PILL_CARD_FRAG = """
#version 330 core
in vec2 v_uv;
in vec2 v_screen_px;
out vec4 fragColor;

uniform vec2 u_center;
uniform vec2 u_half_size;
uniform float u_radius;
uniform vec3 u_color;
uniform float u_alpha;
uniform float u_shadow_alpha;

float roundedBoxSDF(vec2 p, vec2 b, float r) {
    vec2 q = abs(p) - b + vec2(r);
    return length(max(q, 0.0)) + min(max(q.x, q.y), 0.0) - r;
}

void main() {
    vec2 p = v_screen_px - u_center;
    float d = roundedBoxSDF(p, u_half_size, u_radius);

    // Subtle soft ambient drop shadow below pill
    float d_sh = roundedBoxSDF(p - vec2(0.0, 10.0), u_half_size * 0.985, u_radius);
    float sh_a = exp(-max(d_sh, 0.0) * 0.068) * u_shadow_alpha * (1.0 - smoothstep(-2.0, 0.5, -d));

    // Crisp anti-aliased pill fill with delicate 2.5% top-to-bottom studio sheen
    float fill_a = 1.0 - smoothstep(-1.1, 1.1, d);
    float y_grad = clamp((p.y + u_half_size.y) / max(2.0 * u_half_size.y, 1.0), 0.0, 1.0);
    vec3 col = mix(u_color * 1.022, u_color * 0.982, y_grad);
    // Tiny specular hairline along top rim
    float rim = exp(-abs(d + 1.5) * 1.4) * (1.0 - y_grad) * 0.04;
    col = clamp(col + vec3(rim), 0.0, 1.0);

    vec3 out_rgb = mix(vec3(0.08, 0.10, 0.16), col, fill_a / max(fill_a + sh_a * (1.0 - fill_a), 1e-5));
    float out_a = (fill_a + sh_a * (1.0 - fill_a)) * u_alpha;
    if (out_a <= 0.0005) discard;
    fragColor = vec4(out_rgb, out_a);
}
"""

_MAP_LENS_FRAG = """
#version 330 core
in vec2 v_uv;
out vec4 fragColor;

uniform sampler2D u_map_tex;
uniform vec2 u_res;
uniform float u_zoom;
uniform float u_barrel;        // 0.0..0.28 optical barrel curvature
uniform float u_iris_radius;   // pixels from center; >1500 means full screen
uniform float u_iris_ring_w;   // glowing sonar border width in px
uniform vec3 u_ring_color;
uniform float u_scanline_amt;  // 0..1 fine horizontal scanlines
uniform float u_vignette;      // 0..1 corner lens vignette
uniform int u_glitch_mode;     // 0=normal, 1=dark neon invert (f038), 2=CRT smash (f039)
uniform float u_alpha;

void main() {
    vec2 px = v_uv * u_res;
    vec2 center = u_res * 0.5;
    vec2 delta = px - center;
    float dist_px = length(delta);

    // Normalized coords [-1, 1] with aspect ratio
    vec2 p = (v_uv - 0.5) * 2.0;
    float r2 = dot(p, p);

    // Optical barrel-lens distortion (wide-angle curved globe feel on Everywhere map!)
    vec2 p_dist = p * (1.0 + u_barrel * r2 * 0.65);
    vec2 map_uv = p_dist / max(u_zoom, 0.2) * 0.5 + 0.5;

    // Slight zoom-edge safety clamp
    vec2 clamped_uv = clamp(map_uv, vec2(0.002), vec2(0.998));
    vec3 col = texture(u_map_tex, clamped_uv).rgb;

    if (u_glitch_mode == 1) {
        // Dark neon inverted map smash (matches f038)
        vec3 inv = vec3(1.0) - col;
        // Boost roads/rivers into vivid neon magenta/red/indigo against near-black background
        float lum = dot(col, vec3(0.299, 0.587, 0.114));
        float dark_bg = smoothstep(0.92, 0.55, lum);
        vec3 neon = vec3(
            pow(clamp(inv.r * 1.65 + inv.b * 0.35, 0.0, 1.0), 1.3),
            pow(clamp(inv.g * 0.55, 0.0, 1.0), 1.6),
            pow(clamp(inv.b * 1.45 + inv.r * 0.45, 0.0, 1.0), 1.25)
        );
        col = mix(vec3(0.035, 0.03, 0.055), neon * 1.35, dark_bg);
        // Subtle horizontal digital glitch slice offset
        float slice = step(0.86, fract(sin(floor(px.y / 28.0) * 91.7) * 43758.5));
        col += vec3(0.18, 0.03, 0.10) * slice;
    } else if (u_glitch_mode == 2) {
        // High-contrast horizontal CRT scanline smash (matches f039)
        vec3 col_r = texture(u_map_tex, clamp(clamped_uv + vec2(0.012, 0.0), 0.002, 0.998)).rgb;
        vec3 col_b = texture(u_map_tex, clamp(clamped_uv - vec2(0.012, 0.0), 0.002, 0.998)).rgb;
        col = vec3(col_r.r, col.g, col_b.b);
        float scan_bar = 0.5 + 0.5 * sin(px.y * 3.14159 * 0.42);
        col = mix(col * 0.18, min(col * 1.22 + 0.08, vec3(1.0)), smoothstep(0.25, 0.75, scan_bar));
    }

    // Fine horizontal CRT/monitor scanlines across curved map
    if (u_scanline_amt > 0.001) {
        float sc = 0.5 + 0.5 * sin(px.y * 3.14159265 / 2.65);
        col *= mix(1.0, 0.905 + 0.095 * sc, u_scanline_amt);
    }

    // Smooth optical corner vignette
    if (u_vignette > 0.001) {
        float vig = smoothstep(0.42, 1.55, length(p * vec2(1.02, 0.96)));
        col *= (1.0 - vig * 0.34 * u_vignette);
    }

    // Sonar iris circular mask + glowing blurred blue/violet ring
    float map_a = 1.0;
    vec3 out_rgb = col;
    float out_a = 1.0;
    if (u_iris_radius < 1400.0) {
        float feather = max(12.0, u_iris_ring_w * 0.35);
        map_a = 1.0 - smoothstep(u_iris_radius - feather, u_iris_radius + feather * 0.6, dist_px);

        // Glowing thick sonar iris ring centered on u_iris_radius
        float ring_dist = abs(dist_px - u_iris_radius);
        float ring_core = exp(-(ring_dist * ring_dist) / max(u_iris_ring_w * u_iris_ring_w * 0.24, 1.0));
        float ring_halo = exp(-(ring_dist * ring_dist) / max(u_iris_ring_w * u_iris_ring_w * 1.45, 1.0)) * 0.42;
        float ring_a = clamp(ring_core * 0.96 + ring_halo, 0.0, 1.0);

        // Composite glowing ring over circular map
        out_a = clamp(map_a + ring_a * (1.0 - map_a), 0.0, 1.0);
        vec3 ring_col = mix(u_ring_color, vec3(0.85, 0.95, 1.0), ring_core * 0.22);
        out_rgb = mix(col, ring_col, clamp(ring_a / max(out_a, 1e-4), 0.0, 1.0));
    }

    out_a *= u_alpha;
    if (out_a <= 0.0005) discard;
    fragColor = vec4(out_rgb, out_a);
}
"""

_RIBBON_VERT = """
#version 330 core
in vec2 in_pos;   // screen pixels
in float in_side; // -1..+1 across ribbon thickness

uniform vec2 u_res;
out float v_side;

void main() {
    v_side = in_side;
    vec2 ndc = (in_pos / u_res) * 2.0 - 1.0;
    gl_Position = vec4(ndc, 0.0, 1.0);
}
"""

_RIBBON_FRAG = """
#version 330 core
in float v_side;
out vec4 fragColor;

uniform vec3 u_color;
uniform float u_alpha;

void main() {
    // Sub-pixel smooth anti-aliased edge across ribbon width
    float a = 1.0 - smoothstep(0.76, 1.0, abs(v_side));
    a *= u_alpha;
    if (a <= 0.001) discard;
    // Slight cylindrical highlight along ribbon center
    vec3 col = mix(u_color, min(u_color * 1.12 + 0.04, vec3(1.0)), (1.0 - abs(v_side)) * 0.24);
    fragColor = vec4(col, a);
}
"""

_DARK_CRT_FRAG = """
#version 330 core
in vec2 v_uv;
out vec4 fragColor;

uniform vec2 u_res;
uniform vec3 u_dark_bg;
uniform vec2 u_glow_center;   // normalized [0,1]
uniform vec2 u_glow_radii;    // normalized rx, ry
uniform float u_glow_strength;
uniform float u_scan_period;  // px (default 10.0)
uniform float u_time;
uniform float u_alpha;

void main() {
    vec2 px = v_uv * u_res;
    // [Modified by Gemini - 2026-12-05] Calibrated Scene 6 dark CRT halation and scanline contrast
    vec2 d = (v_uv - u_glow_center) / max(u_glow_radii, vec2(0.01));
    float r2 = dot(d, d);
    float halo_wide = exp(-r2 * 0.72) * 0.17 * u_glow_strength;
    float halo_core = exp(-r2 * 2.5) * 0.14 * u_glow_strength;
    float band_y = exp(-pow((v_uv.y - u_glow_center.y) / max(u_glow_radii.y * 0.56, 0.01), 2.0));
    float band_x = exp(-pow((v_uv.x - u_glow_center.x) / max(u_glow_radii.x * 1.25, 0.01), 2.0));
    float streak = band_y * band_x * 0.11 * u_glow_strength;
    float amb = 0.028 * u_glow_strength;

    vec3 base = u_dark_bg + vec3(amb + halo_wide + halo_core + streak);

    // Authentic CRT horizontal scanlines with crisp dark-band modulation
    float phase = 3.14159265 * 2.0 * (px.y + u_time * 92.0) / max(u_scan_period, 2.0);
    float scan = 0.5 + 0.5 * sin(phase);
    float scan_shaped = mix(0.28, 1.24, smoothstep(0.16, 0.84, scan));
    vec2 vig_p = (v_uv - 0.5) * 2.0;
    float vig = 1.0 - smoothstep(0.62, 1.55, length(vig_p)) * 0.58;

    vec3 col = clamp(base * scan_shaped * vig, vec3(0.014), vec3(1.0));
    fragColor = vec4(col, u_alpha);
}
"""

_PHONE3D_VERT = """
#version 330 core
in vec3 in_pos;
in vec3 in_norm;
in vec2 in_uv;
in float in_part; // 0=titanium body, 1=front screen, 2=bezel glass rim

uniform mat4 u_mvp;
uniform mat3 u_norm_mat;

out vec3 v_norm;
out vec2 v_uv;
out float v_part;
out vec3 v_local_pos;

void main() {
    v_norm = normalize(u_norm_mat * in_norm);
    v_uv = in_uv;
    v_part = in_part;
    v_local_pos = in_pos;
    gl_Position = u_mvp * vec4(in_pos, 1.0);
}
"""

_PHONE3D_FRAG = """
#version 330 core
in vec3 v_norm;
in vec2 v_uv;
in float v_part;
in vec3 v_local_pos;
out vec4 fragColor;

uniform sampler2D u_screen_tex;
uniform float u_alpha;

void main() {
    vec3 N = normalize(v_norm);
    vec3 L1 = normalize(vec3(-0.55, 0.72, 0.88));
    vec3 L2 = normalize(vec3(0.75, -0.25, 0.60));
    vec3 V = vec3(0.0, 0.0, 1.0);

    float diff1 = max(dot(N, L1), 0.0);
    float diff2 = max(dot(N, L2), 0.0);
    vec3 H1 = normalize(L1 + V);
    float spec1 = pow(max(dot(N, H1), 0.0), 42.0);
    vec3 H2 = normalize(L2 + V);
    float spec2 = pow(max(dot(N, H2), 0.0), 28.0);
    float fresnel = pow(1.0 - max(dot(N, V), 0.0), 3.0);

    if (v_part > 0.5 && v_part < 1.5) {
        // Active OLED screen display with rounded corner clip + subtle glass sheen
        vec2 p = v_uv - 0.5;
        vec2 half_b = vec2(0.5, 0.5);
        // Aspect-corrected rounded screen mask (phone aspect ~0.462)
        vec2 asp = vec2(0.462, 1.0);
        vec2 q = abs(p * asp) - (half_b * asp - vec2(0.068));
        float sd = length(max(q, 0.0)) + min(max(q.x, q.y), 0.0) - 0.068;
        float screen_mask = 1.0 - smoothstep(-0.0025, 0.0025, sd);

        vec3 scr = texture(u_screen_tex, v_uv).rgb;
        // Subtle diagonal studio glass reflection driven by 3D normal
        float sheen_pos = v_uv.x * 0.7 + v_uv.y * 0.45 - 0.52 + N.x * 0.45;
        float glass_sheen = exp(-sheen_pos * sheen_pos * 28.0) * 0.095 + spec1 * 0.08;
        vec3 screen_col = clamp(scr + vec3(glass_sheen), 0.0, 1.0);

        // Glossy black bezel border outside OLED active area
        vec3 bezel_col = vec3(0.045, 0.048, 0.056) + vec3(spec1 * 0.24 + fresnel * 0.14);
        vec3 col = mix(bezel_col, screen_col, screen_mask);
        fragColor = vec4(col, u_alpha);
    } else if (v_part >= 1.5) {
        // Metallic titanium bezel rim around front face
        vec3 base = vec3(0.14, 0.15, 0.175);
        vec3 col = base * (0.55 + 0.55 * diff1 + 0.25 * diff2) + vec3(0.85, 0.88, 0.95) * (spec1 * 0.55 + spec2 * 0.22 + fresnel * 0.30);
        fragColor = vec4(clamp(col, 0.0, 1.0), u_alpha);
    } else {
        // Extruded brushed dark-titanium side rails & rear housing
        vec3 base = vec3(0.13, 0.14, 0.165);
        // Subtle metallic vertical sheen band along curved edge
        float metallic = 0.55 + 0.60 * diff1 + 0.35 * diff2;
        vec3 col = base * metallic + vec3(0.82, 0.85, 0.92) * (spec1 * 0.65 + spec2 * 0.32 + fresnel * 0.28);
        fragColor = vec4(clamp(col, 0.0, 1.0), u_alpha);
    }
}
"""

_ACCUM_FRAG = """
#version 330 core
in vec2 v_uv;
out vec4 fragColor;

uniform sampler2D u_tex;
uniform float u_weight;
uniform float u_radial_blur; // 0 = off, >0 = radial zoom burst (Scene 8 exit!)

void main() {
    if (u_radial_blur > 0.001) {
        vec2 dir = v_uv - vec2(0.5, 0.5);
        vec3 col = vec3(0.0);
        float wsum = 0.0;
        for (int i = 0; i < 16; ++i) {
            float f = float(i) / 15.0;
            float w = 1.0 - f * 0.45;
            vec2 suv = vec2(0.5, 0.5) + dir * (1.0 - f * u_radial_blur * 0.42);
            col += texture(u_tex, clamp(suv, 0.0, 1.0)).rgb * w;
            wsum += w;
        }
        col /= max(wsum, 1e-5);
        fragColor = vec4(col * u_weight, u_weight);
    } else {
        vec3 col = texture(u_tex, v_uv).rgb;
        fragColor = vec4(col * u_weight, u_weight);
    }
}
"""

_RESOLVE_FRAG = """
#version 330 core
in vec2 v_uv;
out vec4 fragColor;

uniform sampler2D u_accum_tex;
uniform vec2 u_res;
uniform float u_seed;

float hash12(vec2 p) {
    vec3 p3 = fract(vec3(p.xyx) * 0.1031);
    p3 += dot(p3, p3.yzx + 33.33);
    return fract((p3.x + p3.y) * p3.z);
}

void main() {
    vec4 acc = texture(u_accum_tex, v_uv);
    vec3 col = acc.rgb / max(acc.a, 1e-5);
    // Triangular-PDF 8-bit micro-dither (+/-0.5 LSB) eliminates studio gradient banding completely
    vec2 px = v_uv * u_res;
    float d = (hash12(px + vec2(u_seed * 13.7, u_seed * 7.3)) - hash12(px + vec2(u_seed * 5.1, 19.3))) / 255.0;
    col = clamp(col + vec3(d * 0.65), 0.0, 1.0);
    fragColor = vec4(col, 1.0);
}
"""


def _build_phone_3d_mesh() -> np.ndarray:
    """Build a watertight 3D rounded-rectangle smartphone mesh (width=1.0, height=2.04, depth=0.095).

    Vertex format: (x, y, z, nx, ny, nz, u, v, part_id) -> 9 float32 per vertex.
    """
    hw = 0.50
    hh = 1.02
    hz = 0.048
    cr = 0.145
    arc_steps = 12

    # Build CCW rounded-rectangle perimeter in XY
    corners = [
        (hw - cr, hh - cr, 0.0, math.pi * 0.5),
        (-hw + cr, hh - cr, math.pi * 0.5, math.pi),
        (-hw + cr, -hh + cr, math.pi, math.pi * 1.5),
        (hw - cr, -hh + cr, math.pi * 1.5, math.pi * 2.0),
    ]
    ring: list[tuple[float, float, float, float]] = []
    for cx, cy, a0, a1 in corners:
        for k in range(arc_steps):
            a = a0 + (a1 - a0) * (k / float(arc_steps))
            nx, ny = math.cos(a), math.sin(a)
            ring.append((cx + nx * cr, cy + ny * cr, nx, ny))

    verts: list[tuple[float, float, float, float, float, float, float, float, float]] = []

    def _add_tri(v0, v1, v2):
        verts.extend([v0, v1, v2])

    n_pts = len(ring)

    # 1. Extruded 3D titanium side wall (front z=+hz to back z=-hz)
    for i in range(n_pts):
        x0, y0, nx0, ny0 = ring[i]
        x1, y1, nx1, ny1 = ring[(i + 1) % n_pts]
        f0 = (x0, y0, hz, nx0, ny0, 0.0, 0.0, 0.0, 0.0)
        f1 = (x1, y1, hz, nx1, ny1, 0.0, 0.0, 0.0, 0.0)
        b0 = (x0, y0, -hz, nx0, ny0, 0.0, 0.0, 0.0, 0.0)
        b1 = (x1, y1, -hz, nx1, ny1, 0.0, 0.0, 0.0, 0.0)
        _add_tri(f0, b0, b1)
        _add_tri(f0, b1, f1)

    # 2. Chamfered metallic titanium front bezel ring (outer -> inner screen face)
    inset = 0.955
    for i in range(n_pts):
        x0, y0, nx0, ny0 = ring[i]
        x1, y1, nx1, ny1 = ring[(i + 1) % n_pts]
        o0 = (x0, y0, hz, nx0 * 0.45, ny0 * 0.45, 0.89, 0.0, 0.0, 2.0)
        o1 = (x1, y1, hz, nx1 * 0.45, ny1 * 0.45, 0.89, 0.0, 0.0, 2.0)
        i0 = (x0 * inset, y0 * inset, hz + 0.008, 0.0, 0.0, 1.0, 0.0, 0.0, 2.0)
        i1 = (x1 * inset, y1 * inset, hz + 0.008, 0.0, 0.0, 1.0, 0.0, 0.0, 2.0)
        _add_tri(o0, o1, i1)
        _add_tri(o0, i1, i0)

    # 3. Front display screen fan (inner bezel, UV mapped [0, 1] top-to-bottom!)
    sw = hw * inset * 0.945
    sh = hh * inset * 0.965
    center_f = (0.0, 0.0, hz + 0.009, 0.0, 0.0, 1.0, 0.5, 0.5, 1.0)
    for i in range(n_pts):
        x0, y0, _, _ = ring[i]
        x1, y1, _, _ = ring[(i + 1) % n_pts]
        px0, py0 = x0 * inset, y0 * inset
        px1, py1 = x1 * inset, y1 * inset
        u0 = (px0 / (2.0 * sw)) + 0.5
        v0 = 0.5 - (py0 / (2.0 * sh))  # +Y is top of phone -> v=0
        u1 = (px1 / (2.0 * sw)) + 0.5
        v1 = 0.5 - (py1 / (2.0 * sh))
        _add_tri(
            center_f,
            (px0, py0, hz + 0.009, 0.0, 0.0, 1.0, u0, v0, 1.0),
            (px1, py1, hz + 0.009, 0.0, 0.0, 1.0, u1, v1, 1.0),
        )

    # 4. Back housing plate (z = -hz)
    center_b = (0.0, 0.0, -hz, 0.0, 0.0, -1.0, 0.5, 0.5, 0.0)
    for i in range(n_pts):
        x0, y0, _, _ = ring[i]
        x1, y1, _, _ = ring[(i + 1) % n_pts]
        _add_tri(
            center_b,
            (x1, y1, -hz, 0.0, 0.0, -1.0, 0.0, 0.0, 0.0),
            (x0, y0, -hz, 0.0, 0.0, -1.0, 0.0, 0.0, 0.0),
        )

    # 5. Subtle 3D side hardware buttons (Volume Up/Down on left, Power on right)
    def _add_box(bx0, bx1, by0, by1, bz0, bz1):
        faces = [
            ((bx0, by0, bz1), (bx1, by0, bz1), (bx1, by1, bz1), (bx0, by1, bz1), (0, 0, 1)),
            ((bx1, by0, bz0), (bx0, by0, bz0), (bx0, by1, bz0), (bx1, by1, bz0), (0, 0, -1)),
            ((bx0, by0, bz0), (bx0, by0, bz1), (bx0, by1, bz1), (bx0, by1, bz0), (-1, 0, 0)),
            ((bx1, by0, bz1), (bx1, by0, bz0), (bx1, by1, bz0), (bx1, by1, bz1), (1, 0, 0)),
            ((bx0, by1, bz1), (bx1, by1, bz1), (bx1, by1, bz0), (bx0, by1, bz0), (0, 1, 0)),
            ((bx0, by0, bz0), (bx1, by0, bz0), (bx1, by0, bz1), (bx0, by0, bz1), (0, -1, 0)),
        ]
        for p0, p1, p2, p3, n in faces:
            v0 = (*p0, *n, 0.0, 0.0, 0.0)
            v1 = (*p1, *n, 0.0, 0.0, 0.0)
            v2 = (*p2, *n, 0.0, 0.0, 0.0)
            v3 = (*p3, *n, 0.0, 0.0, 0.0)
            _add_tri(v0, v1, v2)
            _add_tri(v0, v2, v3)

    _add_box(-hw - 0.016, -hw + 0.004, 0.34, 0.50, -0.016, 0.016)   # Vol Up
    _add_box(-hw - 0.016, -hw + 0.004, 0.14, 0.30, -0.016, 0.016)   # Vol Down
    _add_box(-hw - 0.014, -hw + 0.004, 0.56, 0.64, -0.015, 0.015)   # Action button
    _add_box(hw - 0.004, hw + 0.016, 0.22, 0.44, -0.016, 0.016)     # Power button

    return np.array(verts, dtype=np.float32)


def _perspective_y_down(fov_y_deg: float, aspect: float, near: float, far: float) -> np.ndarray:
    """OpenGL perspective matrix with Y-axis flipped so +Y maps to top of video frame (GL row 0)."""
    f = 1.0 / math.tan(math.radians(fov_y_deg) * 0.5)
    m = np.zeros((4, 4), dtype=np.float32)
    m[0, 0] = f / aspect
    m[1, 1] = -f  # Flip Y so +Y in 3D = top of screen in Y-down framebuffer!
    m[2, 2] = (far + near) / (near - far)
    m[2, 3] = (2.0 * far * near) / (near - far)
    m[3, 2] = -1.0
    return m


def _mat4_translate(tx: float, ty: float, tz: float) -> np.ndarray:
    m = np.eye(4, dtype=np.float32)
    m[0, 3] = tx
    m[1, 3] = ty
    m[2, 3] = tz
    return m


def _mat4_scale(sx: float, sy: float, sz: float) -> np.ndarray:
    m = np.eye(4, dtype=np.float32)
    m[0, 0] = sx
    m[1, 1] = sy
    m[2, 2] = sz
    return m


def _mat4_rot_x(rad: float) -> np.ndarray:
    c, s = math.cos(rad), math.sin(rad)
    m = np.eye(4, dtype=np.float32)
    m[1, 1], m[1, 2] = c, -s
    m[2, 1], m[2, 2] = s, c
    return m


def _mat4_rot_y(rad: float) -> np.ndarray:
    c, s = math.cos(rad), math.sin(rad)
    m = np.eye(4, dtype=np.float32)
    m[0, 0], m[0, 2] = c, s
    m[2, 0], m[2, 2] = -s, c
    return m


def _mat4_rot_z(rad: float) -> np.ndarray:
    c, s = math.cos(rad), math.sin(rad)
    m = np.eye(4, dtype=np.float32)
    m[0, 0], m[0, 1] = c, -s
    m[1, 0], m[1, 1] = s, c
    return m


class GLStudioRenderer:
    """Self-contained ModernGL 3.3 GPU renderer with 4x MSAA and 8x float16 tent-weighted shutter blur."""

    def __init__(self, width: int = 1920, height: int = 1080, msaa_samples: int = 4):
        self.width = int(width)
        self.height = int(height)
        self.ctx = moderngl.create_standalone_context(require=330)
        self.ctx.enable(moderngl.BLEND)
        self.ctx.blend_func = moderngl.SRC_ALPHA, moderngl.ONE_MINUS_SRC_ALPHA

        # Framebuffers: 4x MSAA float16 -> resolved float16 -> shutter accum float16 -> RGBA8 output
        self.msaa_color = self.ctx.renderbuffer((self.width, self.height), components=4, samples=msaa_samples, dtype="f2")
        self.msaa_depth = self.ctx.depth_renderbuffer((self.width, self.height), samples=msaa_samples)
        self.msaa_fbo = self.ctx.framebuffer(color_attachments=[self.msaa_color], depth_attachment=self.msaa_depth)

        self.resolve_tex = self.ctx.texture((self.width, self.height), 4, dtype="f2")
        self.resolve_tex.filter = (moderngl.LINEAR, moderngl.LINEAR)
        self.resolve_fbo = self.ctx.framebuffer(color_attachments=[self.resolve_tex])

        self.accum_tex = self.ctx.texture((self.width, self.height), 4, dtype="f2")
        self.accum_tex.filter = (moderngl.NEAREST, moderngl.NEAREST)
        self.accum_fbo = self.ctx.framebuffer(color_attachments=[self.accum_tex])

        self.out_tex = self.ctx.texture((self.width, self.height), 4, dtype="f1")
        self.out_fbo = self.ctx.framebuffer(color_attachments=[self.out_tex])

        # Compile shaders
        self.studio_bg_prog = self.ctx.program(vertex_shader=_QUAD_VERT, fragment_shader=_STUDIO_BG_FRAG)
        self.sprite_prog = self.ctx.program(vertex_shader=_SPRITE_VERT, fragment_shader=_SPRITE_FRAG)
        self.pill_prog = self.ctx.program(vertex_shader=_SPRITE_VERT, fragment_shader=_PILL_CARD_FRAG)
        self.map_prog = self.ctx.program(vertex_shader=_QUAD_VERT, fragment_shader=_MAP_LENS_FRAG)
        self.ribbon_prog = self.ctx.program(vertex_shader=_RIBBON_VERT, fragment_shader=_RIBBON_FRAG)
        self.dark_crt_prog = self.ctx.program(vertex_shader=_QUAD_VERT, fragment_shader=_DARK_CRT_FRAG)
        self.phone3d_prog = self.ctx.program(vertex_shader=_PHONE3D_VERT, fragment_shader=_PHONE3D_FRAG)
        self.accum_prog = self.ctx.program(vertex_shader=_QUAD_VERT, fragment_shader=_ACCUM_FRAG)
        self.resolve_prog = self.ctx.program(vertex_shader=_QUAD_VERT, fragment_shader=_RESOLVE_FRAG)

        # Fullscreen quad VBO (Y-down: y=-1 -> uv.y=0 top, y=+1 -> uv.y=1 bottom)
        fs_data = np.array(
            [
                -1.0, -1.0, 0.0, 0.0,
                 1.0, -1.0, 1.0, 0.0,
                 1.0,  1.0, 1.0, 1.0,
                -1.0, -1.0, 0.0, 0.0,
                 1.0,  1.0, 1.0, 1.0,
                -1.0,  1.0, 0.0, 1.0,
            ],
            dtype=np.float32,
        )
        self.fs_vbo = self.ctx.buffer(fs_data.tobytes())
        self.fs_studio_vao = self.ctx.vertex_array(self.studio_bg_prog, [(self.fs_vbo, "2f 2f", "in_pos", "in_uv")])
        self.fs_map_vao = self.ctx.vertex_array(self.map_prog, [(self.fs_vbo, "2f 2f", "in_pos", "in_uv")])
        self.fs_dark_vao = self.ctx.vertex_array(self.dark_crt_prog, [(self.fs_vbo, "2f 2f", "in_pos", "in_uv")])
        self.fs_accum_vao = self.ctx.vertex_array(self.accum_prog, [(self.fs_vbo, "2f 2f", "in_pos", "in_uv")])
        self.fs_resolve_vao = self.ctx.vertex_array(self.resolve_prog, [(self.fs_vbo, "2f 2f", "in_pos", "in_uv")])

        # Unit centered quad VBO [-0.5, +0.5] for sprites & pills
        sp_data = np.array(
            [
                -0.5, -0.5, 0.0, 0.0,
                 0.5, -0.5, 1.0, 0.0,
                 0.5,  0.5, 1.0, 1.0,
                -0.5, -0.5, 0.0, 0.0,
                 0.5,  0.5, 1.0, 1.0,
                -0.5,  0.5, 0.0, 1.0,
            ],
            dtype=np.float32,
        )
        self.sp_vbo = self.ctx.buffer(sp_data.tobytes())
        self.sprite_vao = self.ctx.vertex_array(self.sprite_prog, [(self.sp_vbo, "2f 2f", "in_pos", "in_uv")])
        self.pill_vao = self.ctx.vertex_array(self.pill_prog, [(self.sp_vbo, "2f 2f", "in_pos", "in_uv")])

        # Dynamic ribbon vertex buffer (max 2048 vertices = 1024 segments)
        self.ribbon_vbo = self.ctx.buffer(reserve=2048 * 3 * 4)
        self.ribbon_vao = self.ctx.vertex_array(self.ribbon_prog, [(self.ribbon_vbo, "2f 1f", "in_pos", "in_side")])

        # 3D Smartphone mesh VBO
        phone_verts = _build_phone_3d_mesh()
        self.phone_vbo = self.ctx.buffer(phone_verts.tobytes())
        self.phone_vao = self.ctx.vertex_array(
            self.phone3d_prog,
            [(self.phone_vbo, "3f 3f 2f 1f", "in_pos", "in_norm", "in_uv", "in_part")],
        )

        self._textures: list[moderngl.Texture] = []

    def upload_image(self, img: Image.Image, mipmap: bool = True) -> moderngl.Texture:
        rgba = img.convert("RGBA")
        tex = self.ctx.texture(rgba.size, 4, rgba.tobytes())
        tex.repeat_x = False
        tex.repeat_y = False
        if mipmap:
            tex.build_mipmaps()
            tex.filter = (moderngl.LINEAR_MIPMAP_LINEAR, moderngl.LINEAR)
            tex.anisotropy = 8.0
        else:
            tex.filter = (moderngl.LINEAR, moderngl.LINEAR)
        self._textures.append(tex)
        return tex

    def begin_accum(self) -> None:
        self.accum_fbo.use()
        self.ctx.disable(moderngl.DEPTH_TEST)
        self.ctx.clear(0.0, 0.0, 0.0, 0.0)

    def begin_subframe(self) -> None:
        self.msaa_fbo.use()
        self.ctx.viewport = (0, 0, self.width, self.height)
        self.ctx.disable(moderngl.DEPTH_TEST)
        self.ctx.enable(moderngl.BLEND)
        self.ctx.blend_func = moderngl.SRC_ALPHA, moderngl.ONE_MINUS_SRC_ALPHA
        self.ctx.clear(0.93, 0.93, 0.94, 1.0, depth=1.0)

    def end_subframe_and_accumulate(self, weight: float, radial_blur: float = 0.0) -> None:
        # Resolve 4x MSAA float16 -> resolve_fbo
        self.ctx.copy_framebuffer(self.resolve_fbo, self.msaa_fbo)
        # Additive weighted accumulation into float16 accum_fbo
        self.accum_fbo.use()
        self.ctx.disable(moderngl.DEPTH_TEST)
        self.ctx.enable(moderngl.BLEND)
        self.ctx.blend_func = moderngl.ONE, moderngl.ONE
        self.resolve_tex.use(location=0)
        self.accum_prog["u_tex"].value = 0
        self.accum_prog["u_weight"].value = float(weight)
        self.accum_prog["u_radial_blur"].value = float(radial_blur)
        self.fs_accum_vao.render(moderngl.TRIANGLES)

    def resolve_to_rgb24(self, frame_idx: int) -> bytes:
        self.out_fbo.use()
        self.ctx.disable(moderngl.DEPTH_TEST)
        self.ctx.disable(moderngl.BLEND)
        self.accum_tex.use(location=0)
        self.resolve_prog["u_accum_tex"].value = 0
        self.resolve_prog["u_res"].value = (float(self.width), float(self.height))
        self.resolve_prog["u_seed"].value = float((frame_idx % 1024) + 1)
        self.fs_resolve_vao.render(moderngl.TRIANGLES)
        return self.out_fbo.read(components=3, alignment=1)

    # ---- High-level Draw Primitives (called during active msaa_fbo subframe) ----

    def draw_studio_bg(
        self,
        top_rgb: tuple[float, float, float],
        mid_rgb: tuple[float, float, float],
        cloud_rgb: tuple[float, float, float],
        t: float,
    ) -> None:
        self.ctx.disable(moderngl.DEPTH_TEST)
        self.ctx.disable(moderngl.BLEND)
        self.studio_bg_prog["u_top"].value = top_rgb
        self.studio_bg_prog["u_mid"].value = mid_rgb
        self.studio_bg_prog["u_cloud"].value = cloud_rgb
        self.studio_bg_prog["u_time"].value = float(t)
        self.fs_studio_vao.render(moderngl.TRIANGLES)
        self.ctx.enable(moderngl.BLEND)
        self.ctx.blend_func = moderngl.SRC_ALPHA, moderngl.ONE_MINUS_SRC_ALPHA

    def draw_sprite(
        self,
        tex: moderngl.Texture,
        cx: float,
        cy: float,
        w: float,
        h: float,
        rot_deg: float = 0.0,
        alpha: float = 1.0,
        blur_px: float = 0.0,
        h_blur_px: float = 0.0,
        tint_rgb: tuple[float, float, float] | None = None,
        clip_rect: tuple[float, float, float, float, float] | None = None,
    ) -> None:
        if alpha <= 0.001 or w <= 0.1 or h <= 0.1:
            return
        self.ctx.disable(moderngl.DEPTH_TEST)
        tex.use(location=0)
        p = self.sprite_prog
        p["u_tex"].value = 0
        p["u_res"].value = (float(self.width), float(self.height))
        p["u_center"].value = (float(cx), float(cy))
        p["u_size"].value = (float(w), float(h))
        p["u_rot"].value = math.radians(float(rot_deg))
        p["u_tex_size"].value = (float(tex.width), float(tex.height))
        p["u_alpha"].value = float(alpha)
        p["u_blur_px"].value = float(max(0.0, blur_px))
        p["u_h_blur_px"].value = float(max(0.0, h_blur_px))
        if tint_rgb is not None:
            p["u_use_tint"].value = 1
            p["u_tint"].value = tint_rgb
        else:
            p["u_use_tint"].value = 0
            p["u_tint"].value = (1.0, 1.0, 1.0)
        if clip_rect is not None:
            p["u_clip_enabled"].value = 1
            p["u_clip_rect"].value = (float(clip_rect[0]), float(clip_rect[1]), float(clip_rect[2]), float(clip_rect[3]))
            p["u_clip_radius"].value = float(clip_rect[4])
        else:
            p["u_clip_enabled"].value = 0
        self.sprite_vao.render(moderngl.TRIANGLES)

    def draw_pill_card(
        self,
        cx: float,
        cy: float,
        w: float,
        h: float,
        radius: float,
        rgb: tuple[float, float, float],
        alpha: float = 1.0,
        shadow_alpha: float = 0.12,
    ) -> None:
        if alpha <= 0.001:
            return
        self.ctx.disable(moderngl.DEPTH_TEST)
        pad = 64.0
        p = self.pill_prog
        p["u_res"].value = (float(self.width), float(self.height))
        p["u_center"].value = (float(cx), float(cy))
        p["u_size"].value = (float(w + 2.0 * pad), float(h + 2.0 * pad))
        p["u_rot"].value = 0.0
        p["u_half_size"].value = (float(w * 0.5), float(h * 0.5))
        p["u_radius"].value = float(radius)
        p["u_color"].value = rgb
        p["u_alpha"].value = float(alpha)
        p["u_shadow_alpha"].value = float(shadow_alpha)
        self.pill_vao.render(moderngl.TRIANGLES)

    def draw_map_lens(
        self,
        map_tex: moderngl.Texture,
        zoom: float = 1.0,
        barrel: float = 0.18,
        iris_radius_px: float = 2000.0,
        iris_ring_w_px: float = 65.0,
        ring_rgb: tuple[float, float, float] = (0.3, 0.65, 1.0),
        scanline_amt: float = 0.0,
        vignette: float = 0.0,
        glitch_mode: int = 0,
        alpha: float = 1.0,
    ) -> None:
        if alpha <= 0.001:
            return
        self.ctx.disable(moderngl.DEPTH_TEST)
        map_tex.use(location=0)
        p = self.map_prog
        p["u_map_tex"].value = 0
        p["u_res"].value = (float(self.width), float(self.height))
        p["u_zoom"].value = float(zoom)
        p["u_barrel"].value = float(barrel)
        p["u_iris_radius"].value = float(iris_radius_px)
        p["u_iris_ring_w"].value = float(iris_ring_w_px)
        p["u_ring_color"].value = ring_rgb
        p["u_scanline_amt"].value = float(scanline_amt)
        p["u_vignette"].value = float(vignette)
        p["u_glitch_mode"].value = int(glitch_mode)
        p["u_alpha"].value = float(alpha)
        self.fs_map_vao.render(moderngl.TRIANGLES)

    def draw_bezier_ribbon(
        self,
        points_screen: list[tuple[float, float]],
        width_px: float,
        rgb: tuple[float, float, float],
        alpha: float = 1.0,
    ) -> None:
        """Render a smooth anti-aliased Bezier ribbon as a GPU triangle strip."""
        n = len(points_screen)
        if n < 2 or alpha <= 0.001:
            return
        pts = np.asarray(points_screen, dtype=np.float32)
        tangents = np.zeros_like(pts)
        tangents[0] = pts[1] - pts[0]
        tangents[-1] = pts[-1] - pts[-2]
        if n > 2:
            tangents[1:-1] = pts[2:] - pts[:-2]
        norms = np.hypot(tangents[:, 0], tangents[:, 1])[:, None]
        tangents = tangents / np.maximum(norms, 1e-5)
        normals = np.stack([-tangents[:, 1], tangents[:, 0]], axis=-1)

        half_w = float(width_px) * 0.5
        left = pts + normals * half_w
        right = pts - normals * half_w

        # Interleave left/right vertices into triangle strip (x, y, side)
        strip = np.empty((n * 2, 3), dtype=np.float32)
        strip[0::2, 0:2] = left
        strip[0::2, 2] = -1.0
        strip[1::2, 0:2] = right
        strip[1::2, 2] = 1.0

        self.ribbon_vbo.write(strip.tobytes())
        self.ctx.disable(moderngl.DEPTH_TEST)
        self.ribbon_prog["u_res"].value = (float(self.width), float(self.height))
        self.ribbon_prog["u_color"].value = rgb
        self.ribbon_prog["u_alpha"].value = float(alpha)
        self.ribbon_vao.render(moderngl.TRIANGLE_STRIP, vertices=n * 2)

    def draw_dark_crt_bg(
        self,
        dark_rgb: tuple[float, float, float],
        glow_cx_norm: float,
        glow_cy_norm: float,
        glow_rx: float,
        glow_ry: float,
        glow_strength: float,
        scan_period_px: float,
        t: float = 0.0,
        alpha: float = 1.0,
    ) -> None:
        if alpha <= 0.001:
            return
        self.ctx.disable(moderngl.DEPTH_TEST)
        p = self.dark_crt_prog
        p["u_res"].value = (float(self.width), float(self.height))
        p["u_dark_bg"].value = dark_rgb
        p["u_glow_center"].value = (float(glow_cx_norm), float(glow_cy_norm))
        p["u_glow_radii"].value = (float(glow_rx), float(glow_ry))
        p["u_glow_strength"].value = float(glow_strength)
        p["u_scan_period"].value = float(scan_period_px)
        p["u_time"].value = float(t)
        p["u_alpha"].value = float(alpha)
        self.fs_dark_vao.render(moderngl.TRIANGLES)

    def draw_phone_3d(
        self,
        screen_tex: moderngl.Texture,
        tx: float,
        ty: float,
        tz: float,
        yaw_deg: float,
        pitch_deg: float,
        roll_deg: float,
        scale: float = 1.0,
        alpha: float = 1.0,
    ) -> None:
        """Render true 3D perspective smartphone mesh with depth testing and studio titanium rim lighting."""
        if alpha <= 0.001:
            return
        # Note: begin_subframe() already clears depth=1.0; do NOT call ctx.clear(depth=1.0) here
        # because ModernGL's ctx.clear() also clears color to black and would wipe the studio backdrop & orbit icons!
        self.ctx.enable(moderngl.DEPTH_TEST)

        proj = _perspective_y_down(34.0, self.width / float(self.height), 0.2, 40.0)
        rot = _mat4_rot_z(math.radians(roll_deg)) @ _mat4_rot_y(math.radians(yaw_deg)) @ _mat4_rot_x(math.radians(pitch_deg))
        model = _mat4_translate(tx, ty, tz) @ rot @ _mat4_scale(scale, scale, scale)
        mvp = proj @ model
        norm_mat = rot[:3, :3].astype(np.float32)

        screen_tex.use(location=0)
        p = self.phone3d_prog
        p["u_screen_tex"].value = 0
        # OpenGL expects column-major matrices -> transpose row-major numpy matrices
        p["u_mvp"].write(mvp.T.astype(np.float32).tobytes())
        p["u_norm_mat"].write(norm_mat.T.astype(np.float32).tobytes())
        p["u_alpha"].value = float(alpha)
        self.phone_vao.render(moderngl.TRIANGLES)
        self.ctx.disable(moderngl.DEPTH_TEST)

    def release(self) -> None:
        for tex in self._textures:
            tex.release()
        self._textures.clear()
        self.msaa_fbo.release()
        self.msaa_color.release()
        self.msaa_depth.release()
        self.resolve_fbo.release()
        self.resolve_tex.release()
        self.accum_fbo.release()
        self.accum_tex.release()
        self.out_fbo.release()
        self.out_tex.release()
        self.ctx.release()
