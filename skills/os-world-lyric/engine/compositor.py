# [Modified by Gemini - 2026-12-03] OpenGL 3.3 perspective sprite compositor with 6x subframe shutter resolve for Gainmotion Skill #04 (os-world-lyric)
"""Perspective sprite compositor. All scene coordinates use a 1080-unit square."""
import sys
from pathlib import Path

_ENGINE_DIR = Path(__file__).resolve().parent
if str(_ENGINE_DIR) not in sys.path:
    sys.path.insert(0, str(_ENGINE_DIR))
_LOCAL_RUNTIME = _ENGINE_DIR / ".runtime"
if _LOCAL_RUNTIME.is_dir() and str(_LOCAL_RUNTIME) not in sys.path:
    sys.path.insert(0, str(_LOCAL_RUNTIME))

import moderngl as gl
import numpy as np
from PIL import Image
from art import text_image, rgb

SPRITE = """#version 330
in vec2 corner;
uniform vec4 box;  // center xy and extent
uniform vec4 local;  // z, rotation, fraction exposed, vertical texture offset
uniform vec4 cam;  // target x, target y, zoom, roll
uniform vec4 tilt; // yaw, pitch, screen offset x and y
uniform vec2 aspect;
out vec2 uv;
void main(){
    uv = corner;
    uv.x *= local.z;
    uv.y += local.w;
    vec2 xy=(vec2(corner.x*local.z,corner.y)-0.5)*box.zw;
    float co=cos(local.y), si=sin(local.y);
    xy=vec2(co*xy.x-si*xy.y,si*xy.x+co*xy.y)+box.xy-cam.xy;
    float ca=cos(tilt.x), sa=sin(tilt.x),cb=cos(tilt.y),sb=sin(tilt.y);
    vec3 p=vec3(ca*xy.x+sa*local.x,xy.y,-sa*xy.x+ca*local.x);
    p=vec3(p.x,cb*p.y-sb*p.z,sb*p.y+cb*p.z);
    float w=max(.2,1.-p.z/1850.);
    mat2 rz=mat2(cos(cam.w),sin(cam.w),-sin(cam.w),cos(cam.w));
    vec2 clip=(rz*p.xy*cam.z/540.+tilt.zw*w/540.)*aspect;
    gl_Position=vec4(clip,0,w);
}"""

COLOR = """#version 330
uniform sampler2D layer;
uniform vec4 tint;
in vec2 uv; out vec4 color;
void main(){vec4 c=texture(layer,uv);color=vec4(c.rgb*tint.rgb,c.a)*tint.a;}
"""

SCREEN = """#version 330
in vec2 corner; out vec2 uv;
void main(){uv=corner;gl_Position=vec4(corner*2.-1.,0.,1.);}
"""

BLEND = """#version 330
uniform sampler2D a,b;
uniform float progress;
uniform int effect;
in vec2 uv;out vec4 color;
void main(){
  vec4 aa=texture(a,uv), bb=texture(b,uv);
  float p=progress;
  float coord=effect==2 ? (1.-uv.y) : (effect==1 ? (uv.x+.58*uv.y)/1.58 : uv.x);
  float front=mix(-.20,1.20,p);
  if(effect==5){
    coord=length((uv-vec2(.50,.43))*vec2(1.,1.04));
    front=mix(-.21,1.08,p);
  }
  float w=effect==4 ? smoothstep(.05,.95,p) : 1.-smoothstep(front-.12,front+.12,coord);
  vec3 c=mix(aa.rgb,bb.rgb,w);
  if(effect==1 || effect==3){
    float dist=abs(coord-front);
    float s=exp(-dist*(effect==1?26.:8.));
    c+=vec3(1.,.62,.36)*s*(effect==1?.79:.63)*sin(3.14159*p);
    if(effect==1)c+=vec3(1.,.91,.66)*exp(-dist*420.)*.92;
  }
  if(effect==5){
    float halo=exp(-abs(coord-front)*6.5);
    float glint=exp(-abs(coord-front)*53.);
    c+=vec3(.95,.62,.39)*(halo*.95+glint*.40)*sin(3.14159*p);
  }
  color=vec4(c,1.);
}"""

RESOLVE = """#version 330
uniform sampler2D x0,x1,x2,x3,x4,x5;
uniform int count;in vec2 uv;out vec4 color;
void main(){vec3 c=texture(x0,uv).rgb;if(count==6){
  c=(c+texture(x1,uv).rgb+texture(x2,uv).rgb+texture(x3,uv).rgb+
  texture(x4,uv).rgb+texture(x5,uv).rgb)/6.;}color=vec4(c,1.);}
"""


def clip(x):
    return max(0.0, min(1.0, x))


def ease(x):
    x = clip(x)
    return x * x * (3.0 - 2.0 * x)


def ramp(t, a, b):
    return ease((t - a) / max(0.00001, b - a))


def mix(a, b, w):
    return a + (b - a) * w


class Canvas:
    def __init__(self, w, h):
        self.w, self.h = w, h
        self.ctx = gl.create_standalone_context(require=330)
        self.quad = self.ctx.buffer(np.float32([(0, 0), (1, 0), (0, 1), (1, 1)]).tobytes())
        self.sprite, self.va = self.program(SPRITE, COLOR)
        self.blend, self.bva = self.program(SCREEN, BLEND)
        self.resolve, self.rva = self.program(SCREEN, RESOLVE)
        self.sprite["aspect"] = (min(1.0, h / w), min(1.0, w / h))
        self.sprite["layer"] = 0
        self.blend["a"], self.blend["b"] = 0, 1
        for i in range(6):
            self.resolve["x" + str(i)] = i
        self.assets = {}
        self.texts = {}
        self.scenes = [self.target() for _ in range(2)]
        self.sub = [self.target() for _ in range(6)]
        self.output = self.target()
        self.ctx.blend_func = gl.ONE, gl.ONE_MINUS_SRC_ALPHA
        self.add("pixel", Image.new("RGBA", (2, 2), "white"))

    def program(self, v, f):
        program = self.ctx.program(vertex_shader=v, fragment_shader=f)
        return program, self.ctx.vertex_array(program, [(self.quad, "2f", "corner")])

    def target(self):
        tex = self.ctx.texture((self.w, self.h), 4)
        tex.filter = (gl.LINEAR, gl.LINEAR)
        return self.ctx.framebuffer(color_attachments=[tex])

    def add(self, key, im):
        if key in self.assets:
            return key
        pixels = np.array(im.convert("RGBa"))
        tex = self.ctx.texture(im.size, 4, pixels.tobytes())
        tex.build_mipmaps()
        tex.filter = (gl.LINEAR_MIPMAP_LINEAR, gl.LINEAR)
        tex.repeat_x = False
        tex.repeat_y = False
        self.assets[key] = (tex, *im.size)
        return key

    def camera(self, cam):
        self.sprite["cam"] = tuple(cam[:4])
        self.sprite["tilt"] = tuple(cam[4:])

    def draw(self, key, x, y, w=None, h=None, z=0, rot=0, opacity=1, crop=1, tint=None):
        if opacity <= 0 or crop <= 0:
            return
        tex, iw, ih = self.assets[key]
        w = iw if w is None else w
        h = w * ih / iw if h is None else h
        self.sprite["box"] = (x + w / 2, y + h / 2, w, h)
        self.sprite["local"] = (z, rot, min(1.0, crop), 0.0)
        self.sprite["tint"] = (*(tint or (1.0, 1.0, 1.0)), clip(opacity))
        tex.use(0)
        self.va.render(gl.TRIANGLE_STRIP)

    def glyphs(self, txt, size, face):
        key = (txt, size, face)
        if key not in self.texts:
            self.texts[key] = self.add(key, text_image(txt, size, face, "#ffffff"))
        return self.texts[key]

    def text(self, txt, x, y, size, face="ui", color="#fff0d9", z=0, opacity=1, crop=1, center=False, maxw=0, rot=0):
        key = self.glyphs(txt, size, face)
        _, w, h = self.assets[key]
        scale = min(1, maxw / w) if maxw else 1.0
        w *= scale
        h *= scale
        self.draw(key, x - w / 2 if center else x, y, w, h, z, rot, opacity, crop, tuple(rgb(color) / 255.0))
        return w

    def rect(self, x, y, w, h, color, z=0, opacity=1, rot=0):
        self.draw("pixel", x, y, w, h, z, rot, opacity, tint=tuple(rgb(color) / 255.0))

    def composite(self, dest, p, effect):
        dest.use()
        self.ctx.disable(gl.BLEND)
        for i, fb in enumerate(self.scenes):
            fb.color_attachments[0].use(i)
        self.blend["progress"] = p
        self.blend["effect"] = effect
        self.bva.render(gl.TRIANGLE_STRIP)

    def finish(self, n):
        self.ctx.disable(gl.BLEND)
        self.output.use()
        for i in range(6):
            self.sub[i if n == 6 else 0].color_attachments[0].use(i)
        self.resolve["count"] = n
        self.rva.render(gl.TRIANGLE_STRIP)
        return self.output.read(components=3, alignment=1)
