"""OpenGL 3.3 GPU Darkroom Studio.
[Modified by Gemini - 2026-12-05] Extended with 5 new plates + 35mm optical uniforms (blurVec, splitPrism, letterbox, irisVignette, warmth, gateWeave)."""
from pathlib import Path

import cv2
import moderngl as gl
import numpy as np
from PIL import Image

from plates import NAMES, matte
from score import evaluate
from typography import Typesetter


HERE = Path(__file__).resolve().parent
FULLSCREEN = """#version 330
out vec2 uv;
void main(){
  vec2 p=vec2((gl_VertexID<<1)&2, gl_VertexID&2);
  uv=p; gl_Position=vec4(p*2.-1.,0.,1.);
}"""
GLYPH_VERT = """#version 330
in vec2 pos,tex; in float alpha;
out vec2 uv; out float coverage; uniform vec2 size;
void main(){uv=tex;coverage=alpha;gl_Position=vec4(pos/size*2.-1.,0.,1.);}"""
GLYPH_FRAG = """#version 330
in vec2 uv; in float coverage; out vec4 color; uniform sampler2D atlas;
void main(){float a=texture(atlas,uv).r*coverage; color=vec4(a,0.,0.,a);}"""
GAUSS = """#version 330
in vec2 uv; out vec4 color; uniform sampler2D source; uniform vec2 delta;
void main(){
 float g=texture(source,uv).r*.227027;
 g+=(texture(source,uv+delta*1.384615).r+texture(source,uv-delta*1.384615).r)*.316216;
 g+=(texture(source,uv+delta*3.230769).r+texture(source,uv-delta*3.230769).r)*.070270;
 color=vec4(g,0,0,1);
}"""
PACK = """#version 330
out vec4 bytes;uniform sampler2D source;uniform ivec2 size;
float channel(vec3 c,int plane){
 float y=dot(c,vec3(.2126,.7152,.0722));
 if(plane==0) return (16.+219.*y)/255.;
 return (128.+224.*(plane==1?(c.b-y)/1.8556:(c.r-y)/1.5748))/255.;
}
float sampleAt(int n){
 int area=size.x*size.y;
 if(n<area) return channel(texelFetch(source,ivec2(n%size.x,n/size.x),0).rgb,0);
 n-=area; int plane=(n>=area/4)?2:1; n%=area/4;
 ivec2 p=ivec2(n%(size.x/2),n/(size.x/2));
 return channel(texture(source,(vec2(p)*2.+1.)/vec2(size)).rgb,plane);
}
void main(){
 ivec2 at=ivec2(gl_FragCoord.xy);
 if((size.x & 7)==0 && (size.y & 3)==0){
  ivec2 p=ivec2(at.x*4,at.y);
  if(p.y<size.y){
   for(int k=0;k<4;k++) bytes[k]=channel(texelFetch(source,p+ivec2(k,0),0).rgb,0);
  }else{
   int vStart=size.y+size.y/4;
   int plane=p.y<vStart?1:2;
   int row=2*(p.y-(plane==1?size.y:vStart));
   if(p.x>=size.x/2){row++;p.x-=size.x/2;}
   vec2 st=(vec2(p.x,row)*2.+1.)/vec2(size);
   for(int k=0;k<4;k++) bytes[k]=channel(texture(source,st+vec2(float(k*2)/float(size.x),0.)).rgb,plane);
  }
  return;
 }
 int offset=(int(gl_FragCoord.y)*((size.x+3)/4)+int(gl_FragCoord.x))*4;
 bytes=vec4(sampleAt(offset),sampleAt(offset+1),sampleAt(offset+2),sampleAt(offset+3));
}"""


def rgb(value):
    return tuple(int(value[i:i + 2], 16) / 255 for i in (1, 3, 5))


def lerp_rgb(a, b, u):
    u = max(0.0, min(1.0, u))
    return tuple(a[i] * (1.0 - u) + b[i] * u for i in range(3))


PROCEDURAL_PLATES = {1, 6, 8, 9, 13, 14}


class Studio:
    def __init__(self, cfg):
        self.cfg = cfg
        self.w, self.h = cfg["width"], cfg["height"]
        self.size = (self.w, self.h)
        self.ctx = c = gl.create_standalone_context(require=330)
        self.types = Typesetter(c, *self.size)
        self.glyph = c.program(vertex_shader=GLYPH_VERT, fragment_shader=GLYPH_FRAG)
        self.glyph["size"].value = self.size
        self.buf = c.buffer(reserve=65536, dynamic=True)
        self.glyphs = c.vertex_array(self.glyph, [(self.buf, "2f 2f 1f", "pos", "tex", "alpha")])

        def fullscreen(frag):
            p = c.program(vertex_shader=FULLSCREEN, fragment_shader=frag)
            return p, c.vertex_array(p, [])

        self.gauss, self.gauss_quad = fullscreen(GAUSS)
        self.plate, self.plate_quad = fullscreen((HERE / "plate.frag").read_text())
        self.opt, self.opt_quad = fullscreen((HERE / "optics.frag").read_text())
        self.pack, self.pack_quad = fullscreen(PACK)
        self.pack["size"].value = self.size
        self.opt["size"].value = self.size
        theme = cfg["theme"]
        for u, k in [("bg", "bg_hex"), ("ink", "text_hex"), ("halation", "halation_hex"), ("warm", "burn_warm_hex")]:
            self.opt[u].value = rgb(theme[k])
        self.opt["grain"].value = theme["grain_amount"]
        self.opt["strength"].value = theme["halation_strength"]
        for i, k in enumerate(("letters", "haloNear", "haloFar", "cinema", "stockNoise")):
            self.opt[k].value = i
        noise = np.random.default_rng(3501).integers(0, 256, (256, 256), dtype=np.uint8)
        self.stock_noise = c.texture((256, 256), 1, noise.tobytes())

        def target(size, n):
            tex = c.texture(size, n)
            tex.repeat_x = tex.repeat_y = False
            return c.framebuffer([tex])

        self.letters = target(self.size, 1)
        self.blooms = []
        for div in (4, 12):
            size = (max(1, self.w // div), max(1, self.h // div))
            self.blooms.append([target(size, 1), target(size, 1)])
        self.cinema = target(self.size, 4)
        self.output = target(self.size, 4)
        pack_width = (self.w + 3) // 4
        self.nbytes = self.w * self.h * 3 // 2
        self.yuv = target((pack_width, (self.nbytes + pack_width * 4 - 1) // (pack_width * 4)), 4)
        self.mattes = {}
        self.media = {}
        self.blank = c.texture((1, 1), 3, bytes(3))
        self.last_vertices = None

    def external(self, path, age, offset_s=0.0, speed=1.0):
        # [Modified by Gemini - 2026-12-05] Native full-res real photo & real video cinema playback
        ext = Path(path).suffix.lower()
        if ext in (".jpg", ".jpeg", ".png", ".webp", ".bmp"):
            if path not in self.media:
                with Image.open(path) as im:
                    im = im.convert("RGB")
                    sw, sh = im.size
                    aspect = self.w / self.h
                    cw, ch = min(sw, round(sh * aspect)), min(sh, round(sw / aspect))
                    x, y = (sw - cw) // 2, (sh - ch) // 2
                    im = im.crop((x, y, x + cw, y + ch)).resize(self.cinema.size, Image.Resampling.LANCZOS)
                    tex = self.ctx.texture(self.cinema.size, 3, im.tobytes(), alignment=1)
                    tex.repeat_x = tex.repeat_y = False
                    self.media[path] = [None, tex, 0]
            return self.media[path][1]
        if path not in self.media:
            cap = cv2.VideoCapture(path)
            if not cap.isOpened():
                raise ValueError(f"Unreadable footage: {path}")
            self.media[path] = [cap, None, -1]
        entry = self.media[path]
        cap, texture, last = entry
        fps_in = cap.get(cv2.CAP_PROP_FPS) or 24.0
        total = max(1, int(cap.get(cv2.CAP_PROP_FRAME_COUNT)))
        raw_idx = int(max(0.0, offset_s + age * speed) * fps_in)
        if total > 2:
            # Smooth ping-pong cycle so real footage never hard-jumps on loop
            period = (total - 1) * 2
            pos = raw_idx % period
            index = pos if pos < total else period - pos
        else:
            index = 0
        if index != last:
            if index != last + 1:
                cap.set(cv2.CAP_PROP_POS_FRAMES, index)
            ok, frame = cap.read()
            if not ok:
                cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
                ok, frame = cap.read()
                if not ok:
                    raise ValueError(f"Footage decode failed: {path} frame {index}")
            sh, sw = frame.shape[:2]
            aspect = self.w / self.h
            cw, ch = min(sw, round(sh * aspect)), min(sh, round(sw / aspect))
            x, y = (sw - cw) // 2, (sh - ch) // 2
            data = cv2.cvtColor(cv2.resize(frame[y:y + ch, x:x + cw], self.cinema.size, interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2RGB)
            if texture is None:
                texture = self.ctx.texture(self.cinema.size, 3)
            texture.write(data.tobytes(), alignment=1)
            texture.repeat_x = texture.repeat_y = False
            entry[1:] = [texture, index]
        return entry[1]

    def render(self, index, preview=False):
        t = index / self.cfg["fps"]
        vertices, look = evaluate(self.cfg, self.types, t)
        data = np.asarray(vertices, np.float32).tobytes()
        redraw = data != self.last_vertices
        if redraw:
            self.letters.use()
            self.letters.clear()
            self.last_vertices = data
        if vertices and redraw:
            if len(data) > self.buf.size:
                self.buf.orphan(len(data))
            self.buf.write(data)
            self.types.atlas.use(0)
            self.ctx.enable(gl.BLEND)
            self.ctx.blend_func = gl.ONE, gl.ONE_MINUS_SRC_ALPHA
            self.glyphs.render(vertices=len(vertices))
            self.ctx.disable(gl.BLEND)
        source = self.letters.color_attachments[0]
        for i, (horizontal, vertical) in enumerate(self.blooms):
            if not redraw:
                continue
            if not vertices:
                vertical.use()
                vertical.clear()
                continue
            tex = source if i == 0 else self.blooms[0][1].color_attachments[0]
            radius = (.0039 if i == 0 else .0135) * self.h
            for target, delta in ((horizontal, (radius / self.w, 0)), (vertical, (0, radius / self.h))):
                target.use()
                self.gauss["delta"].value = delta
                tex.use(0)
                self.gauss_quad.render(vertices=3)
                tex = target.color_attachments[0]
        if look.plate >= 0:
            self.cinema.use()
            if look.footage:
                tex = self.external(look.footage, look.age, look.footage_offset_s, look.footage_speed)
            elif look.plate in PROCEDURAL_PLATES:
                tex = self.blank
            else:
                if look.plate not in self.mattes:
                    arr = matte(NAMES[look.plate])
                    tex = self.ctx.texture((arr.shape[1], arr.shape[0]), 3, arr.tobytes())
                    tex.repeat_x = tex.repeat_y = False
                    self.mattes[look.plate] = tex
                tex = self.mattes[look.plate]
            tex.use(0)
            base_tint = rgb(self.cfg["theme"]["eye_tint_hex" if (look.plate in (8, 9) or look.use_eye_tint) else "clip_tint_hex"])
            if look.warmth > 0.01:
                plate_tint = lerp_rgb(base_tint, (0.76, 0.56, 0.54), look.warmth * 0.65)
            elif look.warmth < -0.01:
                plate_tint = lerp_rgb(base_tint, (0.44, 0.54, 0.66), (-look.warmth) * 0.55)
            else:
                plate_tint = base_tint
            for name, val in (
                ("clock", t), ("age", look.age), ("plate", look.plate), ("tint", plate_tint),
                ("footageGain", float(look.footage_gain)), ("footageCrop", tuple(look.footage_crop)),
            ):
                self.plate[name].value = val
            self.plate_quad.render(vertices=3)
        self.output.use()
        for i, fb in enumerate((self.letters, self.blooms[0][1], self.blooms[1][1], self.cinema)):
            fb.color_attachments[0].use(i)
        self.stock_noise.use(4)
        for name, val in (
            ("clock", t), ("frame", float(index)), ("hasPlate", int(look.plate >= 0)),
            ("blurVec", (float(look.blur), float(look.blur_y))),
            ("wrapText", int(look.wrap)), ("gain", float(look.gain)), ("white", float(look.white)),
            ("inverse", int(look.inverse)), ("breath", float(look.breath)),
            ("burn", float(look.burn)), ("burnDir", float(look.burn_dir)),
            ("splitPrism", float(look.split_prism)), ("letterbox", float(look.letterbox)),
            ("irisVignette", float(look.iris_vignette)), ("warmth", float(look.warmth)),
            ("gateWeave", float(look.gate_weave)),
        ):
            self.opt[name].value = val
        self.opt_quad.render(vertices=3)
        if preview:
            return Image.frombytes("RGB", self.size, self.output.read(components=3, alignment=1))
        self.yuv.use()
        self.output.color_attachments[0].use(0)
        self.pack_quad.render(vertices=3)
        return self.yuv.read(components=4, alignment=1)[:self.nbytes]

    def close(self):
        for cap, _, _ in self.media.values():
            if cap is not None:
                cap.release()
        self.ctx.release()
