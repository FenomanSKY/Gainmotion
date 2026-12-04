# [Modified by Gemini - 2026-12-04] Portable cross-OS font discovery and OpenGL 3.3 compositor for Gainmotion Skill #05 (social-ui-edit)
"""Design-space OpenGL compositor. Coordinates, radii and camera targets are in 960 x 720 units."""
import math
import os
import platform
import sys
from contextlib import contextmanager
from functools import lru_cache
from pathlib import Path

import numpy as np
from PIL import Image, ImageColor, ImageDraw, ImageFont

runtime = Path(__file__).resolve().parent / ".runtime"
if runtime.is_dir():
    sys.path.insert(0, str(runtime))
import moderngl as gl


VERTEX = """#version 330
in vec2 corner;
uniform vec4 bounds, camera;
uniform vec4 local; // roll, yaw, shared perspective pivot x / y in scene units
out vec2 st;
void main(){
    st=corner;
    vec2 q=(corner-.5)*bounds.zw;
    float a=local.x;
    vec2 world=mat2(cos(a),sin(a),-sin(a),cos(a))*q+bounds.xy;
    vec2 plane=world-local.zw;
    float w=max(.55,1.+sin(local.y)*plane.x/950.);
    world=local.zw+vec2(cos(local.y)*plane.x,plane.y)/w;
    vec2 delta=world-camera.xy;
    a=camera.w;
    vec2 centered=mat2(cos(a),sin(a),-sin(a),cos(a))*delta*camera.z;
    gl_Position=vec4(centered*w/vec2(480.,360.),0.,w);
}"""
FRAG = """#version 330
in vec2 st; out vec4 pixel;
uniform sampler2D layer;
uniform vec4 uvbox, ink, shape, effect;
uniform vec2 size;
uniform float radial, warmGrade;
void main(){
    vec2 uv=uvbox.xy+st*uvbox.zw;
    uv=1.-abs(mod(uv,2.)-1.);
    vec4 tex=texture(layer,uv);
    if(radial>0.){
        vec2 stepUV=(uv-.5)*radial;
        tex=(tex+texture(layer,uv-stepUV)+texture(layer,uv-2.*stepUV)+
             texture(layer,uv-3.*stepUV)+texture(layer,uv-4.*stepUV))*.2;
    }
    float rad=min(shape.x,min(size.x,size.y)*.5);
    vec2 q=abs((st-.5)*size)-size*.5+rad;
    float d=length(max(q,0.))+min(max(q.x,q.y),0.)-rad;
    float aa=max(.30,fwidth(d));
    float coverage=rad>0. ? 1.-smoothstep(-aa*.52,aa*.52,d) : 1.;
    // Dissolve vertical edges into an extended photographic background when requested.
    if(shape.y>0.) coverage*=smoothstep(0.,shape.y,min(st.x,1.-st.x));
    if(shape.z<1.) coverage*=1.-smoothstep(shape.z,shape.z+shape.w,st.x);
    vec3 rgb=tex.rgb*ink.rgb;
    if(warmGrade>0.){
        // Violet spotlights spill into skin shadows. Neutralize blue excess
        // before applying a modest amber lift while preserving color separation.
        float spill=smoothstep(.015,.46,rgb.b-min(rgb.r,rgb.g));
        float light=dot(rgb,vec3(.2126,.7152,.0722));
        vec3 neutral=mix(rgb,vec3(light),.38*spill);
        vec3 warm=neutral*vec3(1.045,1.018,.885)+vec3(.024,.010,.001);
        warm+=spill*vec3(.078,.030,-.060);
        rgb=mix(rgb,clamp(warm,0.,1.),warmGrade);
    }
    float lum=dot(rgb,vec3(.2126,.7152,.0722));
    rgb=mix(rgb,vec3(lum),effect.x);
    rgb=clamp((rgb-.5)*effect.y+.5,0.,1.);
    rgb=mix(rgb,1.-rgb,effect.z);
    if(effect.w>0.) rgb*=1.-effect.w*smoothstep(.05,.78,length(st-vec2(.52,.43)));
    float alpha=tex.a*ink.a*coverage;
    pixel=vec4(rgb*alpha,alpha);
}"""
SCREEN = """#version 330
in vec2 corner;out vec2 uv;
void main(){uv=corner;gl_Position=vec4(corner*2.-1.,0.,1.);}
"""
RESOLVE = """#version 330
in vec2 uv;out vec4 color;uniform sampler2D a,b,c,d;
uniform int count;uniform vec2 frameAspect;
void main(){
    vec2 coord=(uv-.5)*frameAspect+.5;
    bool outside=any(lessThan(coord,vec2(0)))||any(greaterThan(coord,vec2(1)));
    coord=1.-abs(mod(coord,2.)-1.);
    vec3 rgb=texture(a,coord).rgb;
    if(count==4)rgb=(rgb+texture(b,coord).rgb+texture(c,coord).rgb+texture(d,coord).rgb)*.25;
    color=vec4(outside?rgb*.36:rgb,1.);
}"""


def clamp(x):
    return min(1., max(0., x))


def smooth(a, b, t):
    x = clamp((t - a) / (b - a))
    return x * x * (3. - 2. * x)


def spring(t, speed=10):
    x = max(0., t) * speed
    return 1. - math.exp(-x) * math.cos(x * 1.48)


def lerp(a, b, p):
    return a + (b - a) * p


def expo(x):
    x = clamp(x)
    return (1 - 2 ** (-8 * x)) / (1 - 2 ** -8)


def ease_in_out(x, power=4):
    x = clamp(x)
    return (2 * x) ** power / 2 if x < .5 else 1 - (2 - 2 * x) ** power / 2


@lru_cache(maxsize=512)
def color(value):
    return tuple(k / 255 for k in ImageColor.getrgb(value)[:3])


# Cross-platform font candidates ordered by OS fidelity (Windows preserved verbatim,
# followed by native macOS and standard Linux DejaVu/Liberation/Noto equivalents).
FONT_CANDIDATES = {
    "ui": [
        "segoeui.ttf", "SFNS.ttf", "HelveticaNeue.ttc", "Arial.ttf",
        "LiberationSans-Regular.ttf", "NotoSans-Regular.ttf", "DejaVuSans.ttf",
    ],
    "bold": [
        "segoeuib.ttf", "SFNSDisplay-Bold.otf", "Arial Bold.ttf", "arialbd.ttf",
        "LiberationSans-Bold.ttf", "NotoSans-Bold.ttf", "DejaVuSans-Bold.ttf",
    ],
    "light": [
        "segoeuil.ttf", "HelveticaNeue-Thin.otf", "SFNSDisplay-Thin.otf",
        "LiberationSans-Regular.ttf", "NotoSans-Light.ttf", "DejaVuSans-ExtraLight.ttf", "DejaVuSans.ttf",
    ],
    "mono": [
        "consola.ttf", "Menlo.ttc", "SFNSMono.ttf", "JetBrainsMono-Regular.ttf",
        "LiberationMono-Regular.ttf", "DejaVuSansMono.ttf",
    ],
    "serif": [
        "georgia.ttf", "Georgia.ttf", "Palatino.ttc", "Times.ttc",
        "LiberationSerif-Regular.ttf", "NotoSerif-Regular.ttf", "DejaVuSerif.ttf",
    ],
    "italic": [
        "georgiai.ttf", "Georgia Italic.ttf", "Times Italic.ttf",
        "LiberationSerif-Italic.ttf", "NotoSerif-Italic.ttf", "DejaVuSerif-Italic.ttf",
    ],
    "marker": [
        "MISTRAL.TTF", "MarkerFelt.ttc", "ChalkboardSE.ttc", "segoesc.ttf",
        "Caveat-Bold.ttf", "ComicNeue-Bold.ttf", "DejaVuSans-BoldOblique.ttf", "DejaVuSans-Bold.ttf",
    ],
    "script": [
        "BRUSHSCI.TTF", "SnellRoundhand.ttc", "Brush Script.ttf", "segoepr.ttf",
        "Pacifico-Regular.ttf", "DejaVuSerif-Italic.ttf", "DejaVuSans-Oblique.ttf", "DejaVuSans.ttf",
    ],
    "clock": [
        "ARIALN.TTF", "HelveticaNeue-CondensedBold.ttf", "DINCondensed-Bold.ttf", "Impact.ttf",
        "LiberationSansNarrow-Regular.ttf", "DejaVuSansCondensed.ttf", "DejaVuSans.ttf",
    ],
}


@lru_cache(None)
def _font_search_dirs():
    system = platform.system()
    roots = []
    if system == "Windows":
        windir = Path(os.environ.get("WINDIR", "C:/Windows"))
        roots.extend([windir / "Fonts", Path.home() / "AppData/Local/Microsoft/Windows/Fonts"])
    elif system == "Darwin":
        roots.extend([
            Path("/System/Library/Fonts"),
            Path("/System/Library/Fonts/Supplemental"),
            Path("/Library/Fonts"),
            Path.home() / "Library/Fonts",
        ])
    else:
        roots.extend([
            Path("/usr/share/fonts"),
            Path("/usr/local/share/fonts"),
            Path.home() / ".local/share/fonts",
            Path.home() / ".fonts",
        ])
    return [r for r in roots if r.is_dir()]


@lru_cache(None)
def _resolve_font_path(role):
    candidates = FONT_CANDIDATES.get(role, FONT_CANDIDATES["ui"])
    dirs = _font_search_dirs()
    for name in candidates:
        for d in dirs:
            direct = d / name
            if direct.is_file():
                return str(direct)
    lower_index = {}
    for d in dirs:
        for p in d.rglob("*"):
            if p.is_file() and p.suffix.lower() in {".ttf", ".otf", ".ttc"}:
                lower_index.setdefault(p.name.lower(), str(p))
    for name in candidates:
        hit = lower_index.get(name.lower())
        if hit:
            return hit
    return None


@lru_cache(maxsize=256)
def font(role, size):
    px = max(1, int(size))
    resolved = _resolve_font_path(role)
    if resolved:
        try:
            return ImageFont.truetype(resolved, px)
        except OSError:
            pass
    for fallback in FONT_CANDIDATES.get(role, FONT_CANDIDATES["ui"]) + [
        "DejaVuSans-Bold.ttf" if role == "bold" else "DejaVuSans.ttf"
    ]:
        try:
            return ImageFont.truetype(fallback, px)
        except OSError:
            continue
    return ImageFont.load_default()


def lettering(text, size, role, glass=False):
    scale = 2
    ft = font(role, int(size * scale))
    left, top, right, bottom = ft.getbbox(text)
    pad = 10 if glass else 4
    mask = Image.new("L", (max(2, right - left + 2 * pad), max(2, bottom - top + 2 * pad)))
    ImageDraw.Draw(mask).text((pad - left, pad - top), text, fill=255, font=ft, stroke_width=0)
    if glass:
        from PIL import ImageFilter
        raw = np.asarray(mask, dtype=np.float32) / 255.
        core = np.asarray(mask.filter(ImageFilter.GaussianBlur(4)), dtype=np.float32) / 255.
        gy, gx = np.gradient(core)
        rim = np.clip(np.hypot(gx, gy) * 7., 0, 1)
        spec = np.clip((-gx - gy) * 7 + .43, 0, 1)
        y, x = np.mgrid[:raw.shape[0], :raw.shape[1]]
        shine = .45 + .47 * np.sin(x * .022 + y * .019)
        rgb = np.clip(144 + 95 * shine + rim * (spec - .38) * 205, 0, 255)
        alpha = np.clip(raw * (79 + 52 * shine) + rim * (53 + 135 * spec), 0, 255)
        return Image.fromarray(np.uint8(np.stack((rgb * .92, rgb * .96, rgb, alpha), axis=-1)))
    img = Image.new("RGBA", mask.size, "white")
    img.putalpha(mask)
    return img


class Canvas:
    def __init__(self, width, height):
        self.ctx = gl.create_standalone_context(require=330)
        self.quad = self.ctx.buffer(np.float32([(0, 0), (1, 0), (0, 1), (1, 1)]).tobytes())
        self.program = self.ctx.program(vertex_shader=VERTEX, fragment_shader=FRAG)
        self.va = self.ctx.vertex_array(self.program, [(self.quad, "2f", "corner")])
        self.resolve = self.ctx.program(vertex_shader=SCREEN, fragment_shader=RESOLVE)
        self.end_va = self.ctx.vertex_array(self.resolve, [(self.quad, "2f", "corner")])
        self.ctx.blend_func = gl.ONE, gl.ONE_MINUS_SRC_ALPHA

        def target():
            tex = self.ctx.texture((width, height), 4)
            tex.filter = gl.LINEAR, gl.LINEAR
            return self.ctx.framebuffer([tex])

        self.targets = [target() for _ in range(4)]
        self.output = target()
        for idx, key in enumerate("abcd"):
            self.resolve[key] = idx
        aspect = width / height / (4 / 3)
        self.resolve["frameAspect"] = (max(1, aspect), max(1, 1 / aspect))
        self.assets = {}
        self.transform = (0., 0., 1., 0.)
        self.projection = (0., 0., 0.)
        self.opacity = 1.
        self.add("white", Image.new("RGBA", (2, 2), "white"))
        self.camera()

    def add(self, key, image):
        if key not in self.assets:
            tex = self.ctx.texture(image.size, 4, image.convert("RGBA").tobytes())
            tex.build_mipmaps()
            tex.filter = (gl.LINEAR_MIPMAP_LINEAR, gl.LINEAR)
            tex.repeat_x = tex.repeat_y = False
            self.assets[key] = (tex, *image.size)
        return key

    def camera(self, x=480, y=360, zoom=1, roll=0):
        self.program["camera"] = (x, y, zoom, math.radians(roll))

    @contextmanager
    def group(self, x=0, y=0, scale=1, angle=0, pivot=(0, 0), alpha=1, yaw=0):
        """Place a child layout using a uniform scale and roll about a named pivot."""
        ox, oy, os, oa = previous = self.transform
        ca, sa = math.cos(math.radians(angle)), math.sin(math.radians(angle))
        px, py = pivot
        dx = x + px - scale * (ca * px - sa * py)
        dy = y + py - scale * (sa * px + ca * py)
        ca, sa = math.cos(math.radians(oa)), math.sin(math.radians(oa))
        self.transform = (ox + os * (ca * dx - sa * dy), oy + os * (sa * dx + ca * dy), os * scale, oa + angle)
        previous_opacity = self.opacity
        previous_projection = self.projection
        if yaw:
            self.projection = (math.radians(yaw), ox + os * (ca * (x + px) - sa * (y + py)), oy + os * (sa * (x + px) + ca * (y + py)))
        self.opacity *= alpha
        try:
            yield
        finally:
            self.transform = previous
            self.opacity = previous_opacity
            self.projection = previous_projection

    def draw(self, key, x, y, w, h, r=0, angle=0, alpha=1, ink="white", uv=(0, 0, 1, 1),
             feather=0, wipe=1, gray=0, contrast=1, invert=0, vignette=0, radial=0,
             wipe_softness=.15, warm_grade=0):
        alpha *= self.opacity
        if w <= .05 or h <= .05 or alpha <= 0:
            return
        ox, oy, k, rotation = self.transform
        ca, sa = math.cos(math.radians(rotation)), math.sin(math.radians(rotation))
        x, y = ox + k * (ca * x - sa * y), oy + k * (sa * x + ca * y)
        w, h, r, angle = w * k, h * k, r * k, angle + rotation
        p = self.program
        p["bounds"] = (x, y, w, h)
        p["local"] = (math.radians(angle), *self.projection)
        p["size"] = (w, h)
        p["radial"] = radial
        p["warmGrade"] = warm_grade
        p["uvbox"] = uv
        p["ink"] = (*color(ink), clamp(alpha))
        p["shape"] = (r, feather, wipe, wipe_softness)
        p["effect"] = (gray, contrast, invert, vignette)
        self.assets[key][0].use(0)
        self.va.render(gl.TRIANGLE_STRIP)

    def box(self, x, y, w, h, ink, r=0, **kw):
        self.draw("white", x, y, w, h, r, ink=ink, **kw)

    def text(self, txt, x, y, size, role="ui", ink="#17191D", align="left", maxw=None,
             glass=False, **kw):
        if not txt:
            return 0
        key = ("type", txt, size, role, glass)
        if key not in self.assets:
            self.add(key, lettering(txt, size, role, glass))
        _, w, h = self.assets[key]
        factor = min(.5, maxw / w) if maxw else .5
        w, h = w * factor, h * factor
        center = x + w / 2 if align == "left" else x - w / 2 if align == "right" else x
        self.draw(key, center, y, w, h, ink=ink, **kw)
        return w

    def start(self, idx):
        self.targets[idx].use()
        self.targets[idx].clear(0, 0, 0, 1)
        self.ctx.enable(gl.BLEND)
        self.camera()

    def finish(self, count):
        self.output.use()
        self.ctx.disable(gl.BLEND)
        for i in range(4):
            self.targets[i if count == 4 else 0].color_attachments[0].use(i)
        self.resolve["count"] = count
        self.end_va.render(gl.TRIANGLE_STRIP)
        return self.output.read(components=3, alignment=1)
