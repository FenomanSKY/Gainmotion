"""[Modified by Gemini - 2026-12-05] OpenGL 3.3 3D One-Take Darkroom Studio v2:
4x MSAA + 4x-6x Float16 Temporal Shutter + 14-Slice Thin-Bevel Metallic 3D Typography +
3D Darkroom Silver Dust Motes + Full-Bleed Camera-Coupled Real Footage/Photography + GPU BT.709 Pack."""
from pathlib import Path
import math

import cv2
import moderngl as gl
import numpy as np
from PIL import Image

from layout2d import evaluate_2d
from plates import NAMES, matte
from score import World3D
from typography import Typesetter


HERE = Path(__file__).resolve().parent

FULLSCREEN = """#version 330
out vec2 uv;
void main(){
  vec2 p=vec2((gl_VertexID<<1)&2, gl_VertexID&2);
  uv=p; gl_Position=vec4(p*2.-1.,0.,1.);
}"""

# Crisp flat orthographic 2D glyph renderer used strictly during real-footage moments (ZERO 3D bevel/slant!)
GLYPH2D_VERT = """#version 330
in vec2 pos;
in vec2 tex;
in float alpha;
out vec2 v_uv;
out float v_alpha;
uniform vec2 size;
void main(){
  v_uv = tex;
  v_alpha = alpha;
  gl_Position = vec4(pos / size * 2.0 - 1.0, 0.0, 1.0);
}"""

GLYPH2D_FRAG = """#version 330
in vec2 v_uv;
in float v_alpha;
out vec4 outCol;
uniform sampler2D atlas;
void main(){
  float cov = texture(atlas, v_uv).r * v_alpha;
  if(cov < 0.003) discard;
  // Pure flat 2D darkroom ink: R = crisp ivory face, G = 0.0 (zero 3D metallic bevel), B = 0.0, A = cov
  outCol = vec4(cov, 0.0, 0.0, cov);
}"""

# True 3D perspective glyph renderer supporting 24-slice thin-bevel metallic dark-silver extrusion + monumental sculptural glyphs + DoF
GLYPH3D_VERT = """#version 330
in vec3 pos3d;
in vec2 tex;
in float alpha;
in float sliceFrac;   // 0.0 = luminous front face, (0..1] = metallic dark-silver extruded side wall
in float rimLight;
in float cocVal;
in float faceGain;    // 1.0 = radiant ivory lyric face, < 0.9 = brushed pewter sculptural monolith/portal
out vec2 v_uv;
out float v_alpha;
out float v_slice;
out float v_rim;
out float v_coc;
out float v_faceGain;
uniform mat4 u_vp;
void main(){
  v_uv = tex;
  v_alpha = alpha;
  v_slice = sliceFrac;
  v_rim = rimLight;
  v_coc = cocVal;
  v_faceGain = faceGain;
  gl_Position = u_vp * vec4(pos3d, 1.0);
}"""

GLYPH3D_FRAG = """#version 330
in vec2 v_uv;
in float v_alpha;
in float v_slice;
in float v_rim;
in float v_coc;
in float v_faceGain;
out vec4 outCol;
uniform sampler2D atlas;
void main(){
  float mask = texture(atlas, v_uv).r;
  float cov = mask * v_alpha;
  if(cov < 0.003) discard;
  if(v_slice < 0.001){
    if(v_faceGain >= 0.90){
      // Radiant glow-in-the-dark front ivory face -> R drives cyan-mint halation + DoF bokeh in B
      float sharp = cov * (1.0 - 0.50 * v_coc);
      float bokeh = cov * (0.16 + 0.84 * v_coc);
      outCol = vec4(sharp, 0.0, bokeh, cov);
    }else{
      // Architectural dark brushed-titanium monumental glyph / portal face with gleaming silver-cyan bevels
      float fg = clamp(v_faceGain, 0.04, 0.89);
      float sharp = cov * fg * 0.65 * (1.0 - 0.35 * v_coc);
      float metal = cov * (0.14 + 0.24 * v_rim) * (0.55 + 0.45 * fg);
      float bokeh = cov * fg * (0.08 + 0.36 * v_coc);
      outCol = vec4(sharp, metal, bokeh, cov);
    }
  }else{
    // Sculpted thin-bevel metallic dark-silver 3D wall:
    // dark chamfer crease right behind face -> gleaming brushed silver ridge -> deep obsidian back
    float crease = smoothstep(0.02, 0.18, v_slice);
    float ridge = pow(max(0.0, 1.0 - abs(v_slice - 0.34) * 1.45), 1.35);
    float tail = 1.0 - 0.55 * smoothstep(0.55, 1.0, v_slice);
    float wallBoost = v_faceGain < 0.90 ? 1.18 : 1.0;
    float shade = clamp((0.16 + 0.74 * ridge * crease) * tail * v_rim * wallBoost, 0.08, 1.0);
    float softCov = cov * (1.0 - 0.22 * v_coc);
    outCol = vec4(0.0, shade * softCov, softCov * v_coc * 0.22, softCov);
  }
}"""

# Delicate 3D darkroom silver dust motes floating in world space for subtle depth cues during dark acts
DUST3D_VERT = """#version 330
in vec3 center3d;
in vec2 corner;
in float radius;
out vec2 v_c;
out float v_fade;
uniform mat4 u_vp;
uniform vec3 u_right, u_up, u_camPos, u_camFwd;
void main(){
  float z = dot(center3d - u_camPos, u_camFwd);
  v_c = corner;
  v_fade = smoothstep(0.45, 1.35, z) * smoothstep(11.5, 4.0, z);
  vec3 wp = center3d + (u_right * corner.x + u_up * corner.y) * radius;
  gl_Position = u_vp * vec4(wp, 1.0);
}"""

DUST3D_FRAG = """#version 330
in vec2 v_c;
in float v_fade;
out vec4 outCol;
void main(){
  float r = length(v_c);
  if(r > 1.0 || v_fade < 0.01) discard;
  float glow = smoothstep(1.0, 0.05, r);
  float intensity = glow * glow * v_fade * 0.26;
  // Write only into B (soft darkroom bokeh light) with zero alpha occlusion so dust never covers text!
  outCol = vec4(0.0, 0.0, intensity, 0.0);
}"""

ACCUM_FRAG = """#version 330
in vec2 uv;
out vec4 outCol;
uniform sampler2D source;
uniform float weight;
void main(){
  outCol = texture(source, uv) * weight;
}"""

# Extract halation source (front face R + out-of-focus 3D bokeh B) into single-channel blur pipeline
BLOOM_EXTRACT = """#version 330
in vec2 uv;
out vec4 outCol;
uniform sampler2D source;
void main(){
  vec4 s = texture(source, uv);
  float e = clamp(s.r + s.b * 0.62, 0.0, 1.5);
  outCol = vec4(e, 0.0, 0.0, 1.0);
}"""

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


def rgb(value: str):
    return tuple(int(value[i:i + 2], 16) / 255.0 for i in (1, 3, 5))


def lerp_rgb(a, b, u):
    u = max(0.0, min(1.0, u))
    return tuple(a[i] * (1.0 - u) + b[i] * u for i in range(3))


PROCEDURAL_PLATES = {1, 6, 8, 9, 13, 14}
LIGHT_DIR = np.array([-0.34, 0.52, 0.78], dtype=np.float32)
LIGHT_DIR /= float(np.linalg.norm(LIGHT_DIR))


class Studio:
    def __init__(self, cfg: dict):
        self.cfg = cfg
        self.w, self.h = cfg["width"], cfg["height"]
        self.size = (self.w, self.h)
        self.aspect = self.w / self.h
        self.slices = max(6, min(28, int(cfg.get("extrude_slices", 20))))
        self.ctx = c = gl.create_standalone_context(require=330)
        self.types = Typesetter(c, *self.size)
        self.world = World3D(cfg, self.types)

        # Crisp 2D orthographic glyph shader + dynamic VBO (strictly active during real-footage moments!)
        self.glyph2d = c.program(vertex_shader=GLYPH2D_VERT, fragment_shader=GLYPH2D_FRAG)
        self.glyph2d["size"].value = self.size
        self.buf2d = c.buffer(reserve=65536, dynamic=True)
        self.glyphs2d = c.vertex_array(self.glyph2d, [(self.buf2d, "2f 2f 1f", "pos", "tex", "alpha")])

        # 3D Glyph shader + dynamic VBO (strictly active during darkroom empty-void moments!)
        self.glyph3d = c.program(vertex_shader=GLYPH3D_VERT, fragment_shader=GLYPH3D_FRAG)
        self.buf = c.buffer(reserve=262144, dynamic=True)
        self.glyphs = c.vertex_array(
            self.glyph3d,
            [(self.buf, "3f 2f 1f 1f 1f 1f 1f", "pos3d", "tex", "alpha", "sliceFrac", "rimLight", "cocVal", "faceGain")],
        )

        # 3D Dust motes shader + static VBO
        self.dust_prog = c.program(vertex_shader=DUST3D_VERT, fragment_shader=DUST3D_FRAG)
        self.dust_count = len(self.world.dust)
        self.dust_vao = None
        if self.dust_count > 0:
            corners = np.array([[-1, -1], [1, -1], [1, 1], [-1, -1], [1, 1], [-1, 1]], dtype=np.float32)
            verts = np.empty((self.dust_count * 6, 6), dtype=np.float32)
            for i, d in enumerate(self.world.dust):
                verts[i * 6:(i + 1) * 6, 0:3] = d[0:3]
                verts[i * 6:(i + 1) * 6, 3:5] = corners
                verts[i * 6:(i + 1) * 6, 5] = d[3]
            self.dust_buf = c.buffer(verts.tobytes())
            self.dust_vao = c.vertex_array(self.dust_prog, [(self.dust_buf, "3f 2f 1f", "center3d", "corner", "radius")])

        def fullscreen(frag):
            p = c.program(vertex_shader=FULLSCREEN, fragment_shader=frag)
            return p, c.vertex_array(p, [])

        self.accum_prog, self.accum_quad = fullscreen(ACCUM_FRAG)
        self.extract_prog, self.extract_quad = fullscreen(BLOOM_EXTRACT)
        self.gauss, self.gauss_quad = fullscreen(GAUSS)
        self.plate, self.plate_quad = fullscreen((HERE / "plate.frag").read_text(encoding="utf-8"))
        self.opt, self.opt_quad = fullscreen((HERE / "optics.frag").read_text(encoding="utf-8"))
        self.pack, self.pack_quad = fullscreen(PACK)

        self.pack["size"].value = self.size
        self.opt["size"].value = self.size
        self.plate["aspect"].value = float(self.aspect)
        theme = cfg["theme"]
        for u, k in [("bg", "bg_hex"), ("ink", "text_hex"), ("halation", "halation_hex"), ("warm", "burn_warm_hex")]:
            self.opt[u].value = rgb(theme[k])
        self.opt["grain"].value = theme["grain_amount"]
        self.opt["strength"].value = theme["halation_strength"]
        for i, k in enumerate(("letters", "haloNear", "haloFar", "cinema", "stockNoise")):
            self.opt[k].value = i

        noise = np.random.default_rng(3501).integers(0, 256, (256, 256), dtype=np.uint8)
        self.stock_noise = c.texture((256, 256), 1, noise.tobytes())

        def target(size, n, dtype="f1"):
            tex = c.texture(size, n, dtype=dtype)
            tex.repeat_x = tex.repeat_y = False
            return c.framebuffer([tex])

        # 4x MSAA 3D letter FBO + resolve FBO + Float16 temporal shutter accumulation FBO
        msaa_samples = min(4, int(c.info.get("GL_MAX_SAMPLES", 4)))
        if msaa_samples >= 2:
            rb = c.renderbuffer(self.size, 4, samples=msaa_samples, dtype="f2")
            self.letters_msaa = c.framebuffer([rb])
        else:
            self.letters_msaa = None
        self.letters_single = target(self.size, 4, dtype="f2")
        self.letters_accum = target(self.size, 4, dtype="f2")
        self.bloom_src = target((max(1, self.w // 2), max(1, self.h // 2)), 1, dtype="f2")

        self.blooms = []
        for div in (4, 12):
            size = (max(1, self.w // div), max(1, self.h // div))
            self.blooms.append([target(size, 1, dtype="f2"), target(size, 1, dtype="f2")])

        self.cinema = target(self.size, 4)
        self.output = target(self.size, 4)
        pack_width = (self.w + 3) // 4
        self.nbytes = self.w * self.h * 3 // 2
        self.yuv = target((pack_width, (self.nbytes + pack_width * 4 - 1) // (pack_width * 4)), 4)
        self.mattes = {}
        self.media = {}
        self.blank = c.texture((1, 1), 3, bytes(3))

    def external(self, path: str, age: float, offset_s: float = 0.0, speed: float = 1.0):
        ext = Path(path).suffix.lower()
        if ext in (".jpg", ".jpeg", ".png", ".webp", ".bmp"):
            if path not in self.media:
                with Image.open(path) as im:
                    im = im.convert("RGB")
                    sw, sh = im.size
                    cw, ch = min(sw, round(sh * self.aspect)), min(sh, round(sw / self.aspect))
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
            cw, ch = min(sw, round(sh * self.aspect)), min(sh, round(sw / self.aspect))
            x, y = (sw - cw) // 2, (sh - ch) // 2
            data = cv2.cvtColor(cv2.resize(frame[y:y + ch, x:x + cw], self.cinema.size, interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2RGB)
            if texture is None:
                texture = self.ctx.texture(self.cinema.size, 3)
            texture.write(data.tobytes(), alignment=1)
            texture.repeat_x = texture.repeat_y = False
            entry[1:] = [texture, index]
        return entry[1]

    def _build_3d_vertices(self, cam, items) -> np.ndarray:
        """Emit back-to-front multi-slice thin-bevel metallic 3D glyph vertices for all visible 3D words & monoliths."""
        if not items:
            return np.zeros((0, 10), dtype=np.float32)
        scale_w = self.world.world_per_px
        n_slices = self.slices
        chunks = []

        for it in items:
            word = it.word
            glyphs = word.glyphs
            n_g = it.rank_count or len(glyphs)
            m = it.model
            # View-angle metallic Fresnel & key-light shading for thin-bevel sides
            view_dir = cam.pos - it.center
            vn = float(np.linalg.norm(view_dir))
            if vn > 1e-6:
                view_dir = view_dir / vn
            ndotl = abs(float(np.dot(it.normal, LIGHT_DIR)))
            fresnel = 1.0 - min(1.0, abs(float(np.dot(it.normal, view_dir))))
            rim = float(np.clip(0.58 + 0.34 * ndotl + 0.42 * fresnel, 0.45, 1.25))

            # Collect active glyph quads in local 3D word-plane coordinates
            active_quads = []
            for gi, (box, uv, _) in enumerate(glyphs):
                k = it.rank[gi] if it.rank is not None else gi
                if it.reverse_reveal:
                    a = 1.0 - min(1.0, max(0.0, (it.reveal * (n_g - 1 + it.softness) - k) / it.softness))
                else:
                    a = min(1.0, max(0.0, (it.reveal * (n_g - 1 + it.softness) - k) / it.softness))
                alpha = a * it.opacity
                if alpha <= 0.004:
                    continue
                # Flip PIL top-down y0/y1 into +Y up 3D coordinates!
                x0, x1 = box[0] * scale_w, box[2] * scale_w
                y_top, y_bot = -box[1] * scale_w, -box[3] * scale_w
                u0, v0, u1, v1 = uv
                active_quads.append((x0, y_top, x1, y_bot, u0, v0, u1, v1, alpha))
            if not active_quads:
                continue

            q = np.asarray(active_quads, dtype=np.float32)  # (G, 9)
            g_cnt = len(q)
            # Base local quad corners (G, 6, 2) + UVs (G, 6, 2)
            # Tri 1: TL, TR, BR ; Tri 2: TL, BR, BL
            lx = np.stack([q[:, 0], q[:, 2], q[:, 2], q[:, 0], q[:, 2], q[:, 0]], axis=1)
            ly = np.stack([q[:, 1], q[:, 1], q[:, 3], q[:, 1], q[:, 3], q[:, 3]], axis=1)
            tu = np.stack([q[:, 4], q[:, 6], q[:, 6], q[:, 4], q[:, 6], q[:, 4]], axis=1)
            tv = np.stack([q[:, 5], q[:, 5], q[:, 7], q[:, 5], q[:, 7], q[:, 7]], axis=1)
            al = np.repeat(q[:, 8:9], 6, axis=1)

            # Determine slice order back-to-front relative to camera side
            front_facing = float(np.dot(view_dir, it.normal)) >= 0.0
            slice_indices = range(n_slices - 1, -1, -1) if front_facing else range(0, n_slices)

            # Transform all slices in vectorized numpy for high FPS!
            rot_x = m[:3, 0]
            rot_y = m[:3, 1]
            rot_z = m[:3, 2]
            trans = m[:3, 3]

            # Base plane world positions (G*6, 3)
            flat_lx = lx.reshape(-1, 1)
            flat_ly = ly.reshape(-1, 1)
            base_wp = flat_lx * rot_x + flat_ly * rot_y + trans
            flat_tu = tu.reshape(-1)
            flat_tv = tv.reshape(-1)
            flat_al = al.reshape(-1)
            n_v = len(flat_tu)

            word_buf = np.empty((n_slices * n_v, 10), dtype=np.float32)
            cursor = 0
            fg = float(getattr(it, "face_gain", 1.0))
            for s_idx in slice_indices:
                s_frac = float(s_idx) / max(1, n_slices - 1)
                z_off = -s_frac * it.depth
                wp = base_wp + z_off * rot_z
                sl = word_buf[cursor:cursor + n_v]
                sl[:, 0:3] = wp
                sl[:, 3] = flat_tu
                sl[:, 4] = flat_tv
                sl[:, 5] = flat_al
                sl[:, 6] = s_frac
                sl[:, 7] = rim
                sl[:, 8] = it.coc
                sl[:, 9] = fg
                cursor += n_v
            chunks.append(word_buf)

        if not chunks:
            return np.zeros((0, 10), dtype=np.float32)
        return np.concatenate(chunks, axis=0)

    def _render_subframe_3d(self, t_sub: float):
        """Render one 3D subframe (dust + 14-slice extruded glyphs) into 4x MSAA and resolve to letters_single."""
        cam, items = self.world.evaluate_3d(t_sub)
        target_fbo = self.letters_msaa if self.letters_msaa is not None else self.letters_single
        target_fbo.use()
        target_fbo.clear(0.0, 0.0, 0.0, 0.0)

        vp_bytes = np.ascontiguousarray(cam.vp.T, dtype=np.float32).tobytes()

        self.ctx.enable(gl.BLEND)
        # 1. Subtle 3D silver dust motes (additive into B channel only -> zero occlusion)
        if self.dust_vao is not None:
            self.ctx.blend_func = gl.ONE, gl.ONE
            self.dust_prog["u_vp"].write(vp_bytes)
            self.dust_prog["u_right"].value = tuple(float(x) for x in cam.right)
            self.dust_prog["u_up"].value = tuple(float(x) for x in cam.up)
            self.dust_prog["u_camPos"].value = tuple(float(x) for x in cam.pos)
            self.dust_prog["u_camFwd"].value = tuple(float(x) for x in cam.fwd)
            self.dust_vao.render(gl.TRIANGLES)

        # 2. Back-to-front 14-slice thin-bevel metallic 3D extruded typography
        verts = self._build_3d_vertices(cam, items)
        if len(verts) > 0:
            data = verts.tobytes()
            if len(data) > self.buf.size:
                self.buf.orphan(len(data))
            else:
                self.buf.orphan(self.buf.size)
            self.buf.write(data)
            self.glyph3d["u_vp"].write(vp_bytes)
            self.types.atlas.use(0)
            self.ctx.blend_func = gl.ONE, gl.ONE_MINUS_SRC_ALPHA
            self.glyphs.render(vertices=len(verts))
        self.ctx.disable(gl.BLEND)

        if self.letters_msaa is not None:
            self.ctx.copy_framebuffer(self.letters_single, self.letters_msaa)
        return cam

    def _render_frame_2d(self, vertices_2d):
        """Render pure flat 2D darkroom typography (zero 3D bevel, zero dust) into letters_accum."""
        target_fbo = self.letters_msaa if self.letters_msaa is not None else self.letters_single
        target_fbo.use()
        target_fbo.clear(0.0, 0.0, 0.0, 0.0)
        if vertices_2d:
            data = np.asarray(vertices_2d, dtype=np.float32).tobytes()
            if len(data) > self.buf2d.size:
                self.buf2d.orphan(len(data))
            else:
                self.buf2d.orphan(self.buf2d.size)
            self.buf2d.write(data)
            self.types.atlas.use(0)
            self.ctx.enable(gl.BLEND)
            self.ctx.blend_func = gl.ONE, gl.ONE_MINUS_SRC_ALPHA
            self.glyphs2d.render(vertices=len(vertices_2d))
            self.ctx.disable(gl.BLEND)
        if self.letters_msaa is not None:
            self.ctx.copy_framebuffer(self.letters_single, self.letters_msaa)
        self.letters_accum.use()
        self.letters_accum.clear(0.0, 0.0, 0.0, 0.0)
        self.letters_single.color_attachments[0].use(0)
        self.accum_prog["weight"].value = 1.0
        self.accum_quad.render(vertices=3)

    def render(self, index: int, preview: bool = False):
        fps = float(self.cfg["fps"])
        t = index / fps
        look = self.world.evaluate_look(t)
        use_2d = bool(
            (self.cfg.get("camera_mode") == "2d_classic")
            or (self.cfg.get("hybrid_2d_on_footage", True) and look.plate >= 0)
        )

        if use_2d:
            # STRICT 2D MODE ON FOOTAGE: razor-crisp flat 2D typography + calm organic 35mm cinema framing!
            verts_2d, look = evaluate_2d(self.cfg, self.types, t)
            self._render_frame_2d(verts_2d)
            plate_parallax = (
                0.010 * math.sin(look.age * 0.65),
                0.007 * math.cos(look.age * 0.55),
            )
            plate_roll = 0.0
            plate_zoom = 1.05 + 0.022 * math.sin(look.age * 0.45)
        else:
            # FULL 3D ONE-TAKE MODE IN DARKROOM VOID: 20-slice silver bevel + 3D dust + C1 PCHIP + 12x shutter!
            cam_center = self.world.rig.sample(t)
            if preview:
                n_sub = 1
            elif cam_center.speed > 4.2:
                n_sub = 12
            elif cam_center.speed > 1.8:
                n_sub = 8
            else:
                n_sub = 4
            shutter_span = 0.44 / fps

            self.letters_accum.use()
            self.letters_accum.clear(0.0, 0.0, 0.0, 0.0)
            if n_sub == 1:
                self._render_subframe_3d(t)
                self.letters_accum.use()
                self.letters_single.color_attachments[0].use(0)
                self.accum_prog["weight"].value = 1.0
                self.accum_quad.render(vertices=3)
            else:
                offsets = np.linspace(-0.5, 0.5, n_sub)
                weights = 1.0 - 0.55 * np.abs(offsets) * 2.0
                weights /= float(np.sum(weights))
                for off, w_sub in zip(offsets, weights):
                    t_sub = max(0.0, min(self.cfg["duration_s"] - 1e-5, t + float(off) * shutter_span))
                    self._render_subframe_3d(t_sub)
                    self.letters_accum.use()
                    self.ctx.enable(gl.BLEND)
                    self.ctx.blend_func = gl.ONE, gl.ONE
                    self.letters_single.color_attachments[0].use(0)
                    self.accum_prog["weight"].value = float(w_sub)
                    self.accum_quad.render(vertices=3)
                    self.ctx.disable(gl.BLEND)
            plate_parallax = cam_center.parallax_uv
            plate_roll = float(cam_center.bg_roll)
            plate_zoom = float(cam_center.bg_zoom)

        # Extract halation + out-of-focus 3D bokeh into dual-tier separable Gaussian bloom
        self.bloom_src.use()
        self.letters_accum.color_attachments[0].use(0)
        self.extract_quad.render(vertices=3)

        source = self.bloom_src.color_attachments[0]
        for i, (horizontal, vertical) in enumerate(self.blooms):
            tex = source if i == 0 else self.blooms[0][1].color_attachments[0]
            radius = (0.0040 if i == 0 else 0.0140) * self.h
            for target_fb, delta in ((horizontal, (radius / self.w, 0.0)), (vertical, (0.0, radius / self.h))):
                target_fb.use()
                self.gauss["delta"].value = delta
                tex.use(0)
                self.gauss_quad.render(vertices=3)
                tex = target_fb.color_attachments[0]

        # Full-bleed real cinema footage / photo graded & coupled synchronously to 3D camera parallax & roll!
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
                ("camParallax", plate_parallax), ("camRoll", plate_roll),
                ("camZoom", plate_zoom),
            ):
                self.plate[name].value = val
            self.plate_quad.render(vertices=3)

        # Final 35mm darkroom optics composite
        self.output.use()
        for i, fb in enumerate((self.letters_accum, self.blooms[0][1], self.blooms[1][1], self.cinema)):
            fb.color_attachments[0].use(i)
        self.stock_noise.use(4)
        for name, val in (
            ("clock", t), ("frame", float(index)), ("hasPlate", int(look.plate >= 0)),
            ("plateAlpha", float(look.plate_alpha)),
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
