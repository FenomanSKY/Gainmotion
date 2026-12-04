# [Modified by Gemini - 2026-12-04] Gainmotion Skill #06 (kinetic-3d-sculpture) — OpenGL 3.3 GLSL Shaders (SDF Typography, 3D Bokeh Dust, 6x Shutter Resolve & Optical Lens Flare)
"""OpenGL 3.3 materials and optical shutter resolve shaders."""

TEXT_VERTEX = """
#version 330
in vec3 pivot, delta, normal, material;
in vec2 atlas_uv;
in float layer, onset, rise, em, release_time;
uniform mat4 vp;
uniform mat3 read_zone;
uniform float seconds, read_end, read_weight;
out vec3 ink;
out vec3 uv;
out float opacity, em_world;
out vec3 reading;
out float history;
void main(){
    float u = clamp((seconds - onset) / rise, 0., 1.);
    float k = u * (2. - u);
    vec3 p = pivot + delta * k - normal * (1. - k) * .06 * em;
    gl_Position = seconds < onset ? vec4(3., 3., 3., 1.) : vp * vec4(p, 1.);
    reading = read_zone * gl_Position.xyw;
    history = read_weight * float(release_time < read_end - .001);
    if(abs(release_time - read_end) < .001) gl_Position.z -= .014 * gl_Position.w * read_weight;
    float fill = 1. - .42 * smoothstep(release_time + .05, release_time + .58, seconds);
    if(abs(release_time - read_end) < .001) fill = mix(fill, 1., read_weight);
    ink = material * fill;
    uv = vec3(atlas_uv, layer);
    opacity = smoothstep(0., .72, u);
    em_world = em;
}
"""

TEXT_FRAGMENT = """
#version 330
uniform sampler2DArray glyphs;
uniform float focus, height_px, history_fade;
in vec3 ink, uv;
in float opacity, em_world;
in vec3 reading;
in float history;
out vec4 frag;
void main(){
    float z = 1. / gl_FragCoord.w;
    float coc = clamp(.024 * abs(z - focus) / max(z, .12), 0., .15);
    float fog = 1. - .52 * smoothstep(focus * 1.06, focus * 2.75, z);
    float coverage = 1.;
    if(uv.x >= 0.){
        float sd = (texture(glyphs, uv).r * 255. - 128.) * .25;
        float aa = max(.66, .66 * fwidth(sd));
        float blur = min(21., coc * 130. / max(.3, em_world));
        float radius = max(aa, blur);
        coverage = smoothstep(-radius, radius, sd);
        coverage += .068 * exp(-max(-sd, 0.) / 3.2) * (1. - coverage);
    } else {
        coverage = 1. - smoothstep(.016, .08, coc) * .75;
    }
    float near_focus = smoothstep(.13, .66, z / focus);
    vec2 local = abs(reading.xy / max(abs(reading.z), .0001));
    float rim = length(max(local - vec2(.66, .58), 0.) / vec2(.48, .76));
    float attenuation = 1. - history_fade * history * (1. - smoothstep(.24, 1., rim));
    float a = coverage * opacity * near_focus * attenuation;
    if(a < .009) discard;
    frag = vec4(ink * fog * a, a);
}
"""

DUST_VERTEX = """
#version 330
in vec3 anchor, tint;
in float radius, brightness, orb;
uniform mat4 vp;
uniform vec3 volume_center;
uniform float height_px, seconds, focus;
out vec3 hue;
out float intensity, disc, softness;
void main(){
    vec3 drift = vec3(.13 * sin(seconds * .32 + anchor.z), .19 * sin(seconds * .38 + anchor.x), .10 * cos(seconds * .27 + anchor.y));
    vec3 cell = mod(anchor + drift - volume_center + 7.5, 15.) - 7.5;
    float border = max(max(abs(cell.x), abs(cell.y)), abs(cell.z));
    gl_Position = vp * vec4(volume_center + cell, 1.);
    float z = gl_Position.w;
    float coc = abs(z - focus) / max(.15, z);
    float scale = height_px / max(z, .25);
    gl_PointSize = clamp(radius * scale * (1. + .26 * min(coc, 3.)), 1.6, 145.);
    hue = tint;
    disc = orb;
    softness = clamp(.24 + .42 * coc, .24, .88);
    intensity = brightness * smoothstep(.30, 1.5, z) * (1. - .30 * smoothstep(8., 31., z)) * (1. - smoothstep(6.7, 7.5, border));
}
"""

DUST_FRAGMENT = """
#version 330
in vec3 hue;
in float intensity, disc, softness;
out vec4 frag;
void main(){
    float r = length(gl_PointCoord * 2. - 1.);
    float edge = 1. - smoothstep(1. - mix(softness, .21, disc), 1., r);
    float core = mix(.53 + .47 * exp(-3.6 * r * r), .76, disc);
    float a = edge * core * intensity;
    if(a < .003) discard;
    frag = vec4(hue * a, a);
}
"""

SCREEN_VERTEX = """
#version 330
out vec2 screen;
void main(){
    vec2 p = vec2((gl_VertexID << 1) & 2, gl_VertexID & 2);
    screen = p;
    gl_Position = vec4(p * 2. - 1., 0., 1.);
}
"""

RESOLVE = """
#version 330
in vec2 screen;
uniform sampler2D shots[SUBFRAMES];
uniform vec3 dome, dark, flare, warm, cool;
uniform vec4 lamp;
uniform vec2 size;
uniform float seconds, exposure;
out vec4 frag;
float bell(float x){ return exp(-x * x); }
float ghost(vec2 q, vec2 lens, float d, float r){
    float x = length(q + lens * d) / r;
    return (1. - smoothstep(.89, 1.07, x)) * (.64 + .36 * smoothstep(.64, 1.01, x));
}
void main(){
    vec2 uv = vec2(screen.x, 1. - screen.y);
    vec2 sensor = (uv - .5) * vec2(size.x / size.y, 1.);
    vec2 top = vec2(sensor.x, (uv.y - 1.13) * 1.04);
    vec3 bg = mix(dark, dome, exp(-dot(top, top) * 3.65));
    bg += vec3(.015, .012, .016) * exp(-2. * length(sensor));
    vec4 scene = vec4(0.);
    SAMPLES
    scene /= float(SUBFRAMES);
    vec3 col = scene.rgb + (1. - scene.a) * bg;
    if(lamp.z > .0001){
        vec2 lens = lamp.xy;
        vec2 q = sensor - lens;
        float r = length(q);
        float burn = exp(-r * r / .00034);
        float halo = .86 * exp(-r * r / .0053) + .34 * exp(-r * r / .018) + .112 * exp(-r * r / .135);
        float ring = .115 * bell((r - .19) / .010) + .027 * bell((r - .120) / .007);
        float streak = (.45 * bell(q.y / .0016) + .115 * bell(q.y / .0048)) * exp(-1.46 * abs(q.x));
        vec3 ghosts = .28 * warm * ghost(sensor, lens, 1.04, .051)
                    + .24 * cool * ghost(sensor, lens, .72, .041)
                    + .16 * warm * ghost(sensor, lens, .41, .026);
        col += lamp.z * (vec3(1.04, 1.04, .90) * burn + flare * (halo + ring + streak) + ghosts);
    }
    float noise = fract(52.9829189 * fract(dot(gl_FragCoord.xy + floor(seconds * 15.), vec2(.06711056, .00583715)))) - .5;
    frag = vec4(clamp(col * exposure + noise * .007, 0., 1.), 1.);
}
"""
