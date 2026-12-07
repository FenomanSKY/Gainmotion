# [Modified by Gemini - 2026-12-08] Gainmotion Skill #12 — Portable OpenGL 3.3 Scrapbook Voyage Edit Engine (5 Tactile Collage Worlds, 16 Fast-Tempo Beats, Camera-Locked Ending Lyrics & Pre-Bundled Default Soundtrack)
import argparse
import json
import math
import pathlib
import random
import sys
import time
import moderngl
import numpy as np
from PIL import Image, ImageDraw

ENGINE_DIR = pathlib.Path(__file__).resolve().parent
DEFAULT_CONFIG = ENGINE_DIR / "songs" / "default_voyage.json"
DEFAULT_AUDIO = ENGINE_DIR / "audio" / "somebody_to_you_44p5s.flac"
DEFAULT_FEATURES = ENGINE_DIR / "audio" / "voyage_audio_features_60fps.json"
if str(ENGINE_DIR) not in sys.path:
    sys.path.insert(0, str(ENGINE_DIR))

from assets import (
    make_3d_cutout_sticker,
    make_collage_clouds_pack,
    make_collage_delivery_envelope_kit,
    make_collage_desk_props,
    make_collage_fountain_pen,
    make_collage_hot_air_balloon,
    make_collage_lighthouse,
    make_collage_love_letter,
    make_collage_ocean_waves,
    make_collage_origami_plane,
    make_collage_popup_city,
    make_collage_sailboat,
    make_contact_strip_texture,
    make_finale_stamp_banner,
    make_kinetic_word_tex,
    make_live_ink_line,
    make_marker_strokes,
    make_procedural_fallback_photo,
    make_stage_checker_floor,
    make_stage_curtains_and_chandelier,
    make_story_photo_card,
    make_torn_portal_halves,
    make_voyage_particles,
    make_voyage_zine_clippings,
    make_washi_tape_pack,
    make_zone_board_tile,
)
from camera_rig import (
    PchipTrack,
    clamp,
    ease_out_cubic,
    ease_out_expo,
    gl_mat4_bytes,
    look_at,
    model_matrix,
    perspective,
    smoothstep,
    smootherstep,
)
from fonts import get_font, pil_to_gl_texture
from gl_base import GLRendererBase, QUAD_VERT
from video_io import VideoWriter


REVEAL_QUAD_FRAG = """
#version 330 core
in vec2 v_uv;
uniform sampler2D u_tex;
uniform float u_alpha;
uniform vec3 u_tint;
uniform float u_emissive;
uniform vec2 u_uv_scale;
uniform vec2 u_uv_offset;
uniform float u_reveal_x;
out vec4 f_color;
void main() {
    if (v_uv.x > u_reveal_x) discard;
    float edge_soft = 1.0 - smoothstep(max(0.0, u_reveal_x - 0.045), u_reveal_x, v_uv.x);
    float mask = (u_reveal_x >= 0.995) ? 1.0 : edge_soft;
    vec2 uv = v_uv * u_uv_scale + u_uv_offset;
    vec4 tex = texture(u_tex, uv);
    float a = tex.a * u_alpha * mask;
    if (a < 0.003) discard;
    vec3 col = tex.rgb * u_tint * (1.0 + u_emissive);
    f_color = vec4(col, a);
}
"""


def _tex_info(ctx, im: Image.Image, repeat: bool = False):
    tex = pil_to_gl_texture(ctx, im, flip_y=True, mipmaps=True)
    tex.repeat_x = bool(repeat)
    tex.repeat_y = bool(repeat)
    return {"tex": tex, "w": im.width, "h": im.height, "aspect": im.width / max(1, im.height)}


def _thread_segment_matrix(p0, p1, z: float, thickness: float = 0.10) -> np.ndarray:
    x0, y0 = p0
    x1, y1 = p1
    dx, dy = x1 - x0, y1 - y0
    length = max(0.01, math.hypot(dx, dy))
    ang_deg = math.degrees(math.atan2(dy, dx))
    return model_matrix(((x0 + x1) * 0.5, (y0 + y1) * 0.5, z), (0.0, 0.0, ang_deg), (length, thickness, 1.0))


def _hinged_flap_matrix(hinge_pos, flap_w: float, flap_h: float, open_deg: float, rot_z: float = 0.0) -> np.ndarray:
    """Flips envelope top triangular flap open upward around its top horizontal hinge edge!"""
    hx, hy, hz = hinge_pos
    ang = math.radians(open_deg)
    ca, sa = math.cos(ang), math.sin(ang)
    # Closed (open_deg=0): center is (0, -flap_h/2, 0). Open 180 deg: center is (0, +flap_h/2, 0).
    local_y = -0.5 * flap_h
    wy = hy + local_y * ca
    wz = hz - local_y * sa
    return model_matrix((hx, wy, wz), (open_deg, 0.0, rot_z), (flap_w, flap_h, 1.0))


def _mix_vec3(a, b, u: float):
    u = clamp(u, 0.0, 1.0)
    return (a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u, a[2] + (b[2] - a[2]) * u)


def _bounce_fall_y(u: float, drop_h: float = 2.0) -> float:
    u = clamp(u, 0.0, 1.0)
    if u < 0.72:
        x = u / 0.72
        return drop_h * (1.0 - x * x)
    x = (u - 0.72) / 0.28
    return drop_h * 0.085 * math.sin(x * math.pi) * (1.0 - 0.5 * x)


def _pop_scale(u: float, overshoot: float = 1.14) -> float:
    u = clamp(u, 0.0, 1.0)
    if u < 0.52:
        return overshoot * ease_out_cubic(u / 0.52)
    return overshoot + (1.0 - overshoot) * smoothstep(0.0, 1.0, (u - 0.52) / 0.48)


class ScrapbookVoyageFastEngine:
    """
    Theme 1E: 3D Punk-Zine Scrapbook VOYAGE — Fast-Tempo Story Edition.
    Combines Theme 1B's rich tactile punk-zine scrapbook craft, dense zine clippings,
    35mm filmstrips, bold torn-paper 3D kinetic typography, 3D cutout stage depth layering,
    high-speed 7x motion-blur whip transitions, and Grand Crane Pull-Out with 5 distinct
    happy-vibes voyage worlds and 8 pure creative story beats (NO photo spam!).
    """

    def __init__(
        self,
        config_path: pathlib.Path | None = None,
        photos_dir: pathlib.Path | None = None,
        audio_override: pathlib.Path | None = None,
        width: int | None = None,
        height: int | None = None,
    ):
        self.config_path = pathlib.Path(config_path or DEFAULT_CONFIG).resolve()
        self.config_dir = self.config_path.parent
        self.cfg = json.loads(self.config_path.read_text(encoding="utf-8"))
        self.proj = self.cfg.get("project", {})
        self.width = int(width or self.proj.get("width", 1920))
        self.height = int(height or self.proj.get("height", 1080))
        self.fps = int(self.proj.get("fps", 60))
        self.duration_s = float(self.proj.get("duration_s", 44.5))
        self.num_frames = int(self.proj.get("num_frames", round(self.duration_s * self.fps)))

        self.photos_dir = self._resolve_optional_path(photos_dir if photos_dir is not None else self.cfg.get("photos_dir"))
        self.audio_path = self._resolve_audio_path(audio_override)

        feat_p = self._resolve_optional_path(self.cfg.get("audio", {}).get("features_path"))
        if not (feat_p and feat_p.is_file()) and DEFAULT_FEATURES.is_file():
            feat_p = DEFAULT_FEATURES
        if feat_p and feat_p.is_file():
            af = json.loads(feat_p.read_text(encoding="utf-8"))
            self.rms_60 = np.asarray(af.get("rms_60fps", [0.45] * self.num_frames), dtype=np.float32)
        else:
            self.rms_60 = np.full(self.num_frames, 0.45, dtype=np.float32)

        self.gl = GLRendererBase(width=self.width, height=self.height, msaa=4)
        self.prog_reveal = self.gl.ctx.program(vertex_shader=QUAD_VERT, fragment_shader=REVEAL_QUAD_FRAG)
        self.vao_reveal = self.gl.ctx.simple_vertex_array(self.prog_reveal, self.gl.vbo_quad, "in_pos", "in_uv")

        self._build_world()
        self._build_camera_and_vehicles()

    def _resolve_optional_path(self, raw) -> pathlib.Path | None:
        if raw is None:
            return None
        s = str(raw).strip()
        if not s:
            return None
        p = pathlib.Path(s)
        if not p.is_absolute():
            p = (self.config_dir / p).resolve()
        return p

    def _resolve_audio_path(self, audio_override: pathlib.Path | None) -> pathlib.Path:
        if audio_override is not None:
            p = pathlib.Path(audio_override).resolve()
            if p.is_file():
                return p
            raise FileNotFoundError(f"Audio override not found: {p}")
        audio_cfg = self.cfg.get("audio", {})
        raw = audio_cfg.get("wav_path") or audio_cfg.get("audio_path")
        p = self._resolve_optional_path(raw)
        if p and p.is_file():
            return p
        if DEFAULT_AUDIO.is_file():
            return DEFAULT_AUDIO
        raise FileNotFoundError(f"Default audio track not found: {p or DEFAULT_AUDIO}")

    def _rms(self, t: float) -> float:
        fi = max(0, min(len(self.rms_60) - 1, int(round(t * self.fps))))
        return float(self.rms_60[fi])

    def _resolve_curated_photos(self, photo_specs: dict) -> dict[str, pathlib.Path | Image.Image]:
        cp = self.cfg.get("curated_photos", {})
        keys = ["desk_smile", "sky_heart", "sky_glam", "ocean_wink", "city_marquee", "finale_heart"]
        fallback_files = []
        if self.photos_dir and self.photos_dir.is_dir():
            fallback_files = sorted([
                p for p in self.photos_dir.glob("*")
                if p.suffix.lower() in (".jpg", ".jpeg", ".png", ".webp") and "cutout" not in p.name.lower()
            ])
        out = {}
        for i, k in enumerate(keys):
            cap, _sty, _dt, acc, sd = photo_specs[k]
            chosen = None
            if self.photos_dir and k in cp and cp[k]:
                cand = self.photos_dir / cp[k]
                if cand.is_file():
                    chosen = cand
            if chosen is None and fallback_files:
                chosen = fallback_files[i % len(fallback_files)]
            if chosen is None:
                chosen = make_procedural_fallback_photo(k, cap, accent_hex=acc, seed=sd)
            out[k] = chosen
        return out

    # -----------------------------------------------------------------------
    # Build All 5 Tactile Collage Worlds, Props, Photos & 58 Kinetic Words
    # -----------------------------------------------------------------------

    def _build_world(self):
        t0 = time.perf_counter()
        ctx = self.gl.ctx

        default_photo_specs = {
            "desk_smile":   ("wake each day",     "polaroid",      "07:00",  "#E63946", 1),
            "sky_heart":    ("see your face",     "postage_stamp", "AIR 01", "#2B6CB0", 2),
            "sky_glam":     ("your photograph",   "magazine_torn", "AIR 02", "#E63946", 3),
            "ocean_wink":   ("look at me now",    "magazine_torn", "PIER 9", "#1D7896", 4),
            "city_marquee": ("keeps shaking",     "polaroid",      "DUSK",   "#E76F51", 5),
            "finale_heart": ("somebody to you ♥", "postage_stamp", "TO YOU", "#E63946", 6),
        }
        custom_cards = self.cfg.get("photo_cards", {})
        photo_specs = {}
        for key, (cap, sty, dt, acc, sd) in default_photo_specs.items():
            ov = custom_cards.get(key, {}) if isinstance(custom_cards, dict) else {}
            photo_specs[key] = (
                str(ov.get("caption", cap)),
                str(ov.get("style", sty)),
                str(ov.get("date_mark", dt)),
                str(ov.get("accent_hex", acc)),
                sd,
            )

        p_map = self._resolve_curated_photos(photo_specs)
        p_list = list(p_map.values())

        # 1. Five Rich Tactile Collage Zone Boards
        self.bg_tiles = {
            "desk":     _tex_info(ctx, make_zone_board_tile(1024, 1024, "desk",     101), repeat=True),
            "cobalt":   _tex_info(ctx, make_zone_board_tile(1024, 1024, "cobalt",   102), repeat=True),
            "nautical": _tex_info(ctx, make_zone_board_tile(1024, 1024, "nautical", 103), repeat=True),
            "sunset":   _tex_info(ctx, make_zone_board_tile(1024, 1024, "sunset",   104), repeat=True),
            "stage":    _tex_info(ctx, make_zone_board_tile(1024, 1024, "stage",    105), repeat=True),
        }

        # 2. Dense Scrapbook Clutter (Washi, Travel Zine Clippings, 35mm Strips)
        self.washi_tex = [_tex_info(ctx, im) for im in make_washi_tape_pack()]
        self.clipping_tex = [_tex_info(ctx, im) for im in make_voyage_zine_clippings()]
        self.strip_tex = _tex_info(ctx, make_contact_strip_texture(p_list), repeat=True)
        self.markers = {k: _tex_info(ctx, v) for k, v in make_marker_strokes().items()}
        self.particles_tex = {k: _tex_info(ctx, v) for k, v in make_voyage_particles().items()}
        pl, pr = make_torn_portal_halves()
        self.portal_l = _tex_info(ctx, pl)
        self.portal_r = _tex_info(ctx, pr)

        # 3. Tactile Voyage Story Props (Heavy paper & torn-edge craft)
        recip = str(self.proj.get("recipient_label", "Dear You,"))
        letter_lines = self.proj.get("letter_lines") or [
            "I used to run around,",
            "didn't wanna settle down...",
            "sending this across the sky!",
        ]
        self.letter_tex = _tex_info(ctx, make_collage_love_letter(recip))
        self.pen_tex = _tex_info(ctx, make_collage_fountain_pen())
        self.ink_l1 = _tex_info(ctx, make_live_ink_line(str(letter_lines[0]), (30, 42, 74, 255), 62))
        self.ink_l2 = _tex_info(ctx, make_live_ink_line(str(letter_lines[1] if len(letter_lines) > 1 else ""), (196, 36, 52, 255), 60))
        self.ink_l3 = _tex_info(ctx, make_live_ink_line(str(letter_lines[2] if len(letter_lines) > 2 else ""), (34, 52, 82, 245), 54))

        dprops = make_collage_desk_props()
        self.desk_props = {k: _tex_info(ctx, v) for k, v in dprops.items()}

        self.plane_tex = _tex_info(ctx, make_collage_origami_plane())
        self.clouds_tex = [_tex_info(ctx, im) for im in make_collage_clouds_pack()]
        self.waves_tex = [_tex_info(ctx, im) for im in make_collage_ocean_waves()]
        self.sailboat_tex = _tex_info(ctx, make_collage_sailboat())
        lh_t, lh_b = make_collage_lighthouse()
        self.lighthouse_tex = _tex_info(ctx, lh_t)
        self.lightbeam_tex = _tex_info(ctx, lh_b)
        self.city_far = _tex_info(ctx, make_collage_popup_city(tier=0))
        self.city_front = _tex_info(ctx, make_collage_popup_city(tier=1))
        self.balloon_tex = _tex_info(ctx, make_collage_hot_air_balloon())

        env_to = str(self.proj.get("envelope_to_label", "To: Somebody Special"))
        env_kit = make_collage_delivery_envelope_kit(env_to)
        self.env = {k: _tex_info(ctx, v) for k, v in env_kit.items()}

        # Golden Velvet Stage
        self.stage_floor = _tex_info(ctx, make_stage_checker_floor())
        cl, cr, chd = make_stage_curtains_and_chandelier()
        self.curtain_l = _tex_info(ctx, cl)
        self.curtain_r = _tex_info(ctx, cr)
        self.chandelier = _tex_info(ctx, chd)

        # 4. Curated Story Photo Cards + Optional 3D Vinyl Cutout (6 Photos + 1 Cutout)
        self.photos = {}
        for key, (cap, sty, dt, acc, sd) in photo_specs.items():
            self.photos[key] = _tex_info(ctx, make_story_photo_card(p_map[key], cap, style=sty, date_mark=dt, accent_hex=acc, seed=sd))

        cutout_p = None
        cutout_name = self.cfg.get("cutout_file")
        if self.photos_dir and self.photos_dir.is_dir():
            if cutout_name:
                cand = self.photos_dir / str(cutout_name)
                if cand.is_file():
                    cutout_p = cand
            if cutout_p is None:
                auto_cuts = sorted([p for p in self.photos_dir.glob("*.png") if "cutout" in p.name.lower()])
                if auto_cuts:
                    cutout_p = auto_cuts[0]
        if cutout_p is not None and cutout_p.is_file():
            self.cutout_tex = _tex_info(ctx, make_3d_cutout_sticker(cutout_p))
        else:
            self.cutout_tex = self.photos["desk_smile"]

        song_title = str(self.proj.get("song_title", "SOMEBODY TO YOU"))
        fin_head = str(self.proj.get("finale_headline", "TO YOU!"))
        fin_sub = str(self.proj.get("finale_subline", f"{song_title.lower()} · air mail delivered"))
        self.finale_banner = _tex_info(ctx, make_finale_stamp_banner(fin_head, fin_sub))

        # 5. Giant 3D Diegetic Kinetic Typography Actors (Word-by-word punch across all 16 fast beats!)
        self.typo_actors = []
        self.cam_typo_actors = []

        def add_word(key, text, style, fsize, t_start, pos, rot_z=0.0, scale_h=0.68, anim="pop", stretch_x=1.0, seed=1):
            ti = _tex_info(ctx, make_kinetic_word_tex(text, style=style, font_size=fsize, seed=seed))
            w_world = scale_h * ti["aspect"] * stretch_x
            self.typo_actors.append({
                "key": key, "ti": ti, "t_start": t_start,
                "pos": pos, "rot_z": rot_z, "w": w_world, "h": scale_h,
                "anim": anim,
            })

        def add_cam_word(key, text, style, fsize, t_start, t_end, pos, rot_z=0.0, scale_h=0.82, anim="pop", stretch_x=1.0, seed=1):
            """Camera-space 3D foreground lyric plaque (stays razor-sharp & centered while the 5-world collage whips behind!)."""
            ti = _tex_info(ctx, make_kinetic_word_tex(text, style=style, font_size=fsize, seed=seed))
            w_cam = scale_h * ti["aspect"] * stretch_x
            self.cam_typo_actors.append({
                "key": key, "ti": ti, "t_start": t_start, "t_end": t_end,
                "pos": pos, "rot_z": rot_z, "w": w_cam, "h": scale_h,
                "anim": anim,
            })

        # --- B01 (-11.8, +5.2): "I used to run around" (Pure Letter Desk — NO PHOTO!) ---
        add_word("b01_used",   "I USED TO",  "script_ink",    86,  0.22, (-9.95, +6.28, +0.44), +2.5, 0.48, "slide_r", seed=1)
        add_word("b01_run",    "RUN",        "crimson_stamp",142,  1.05, (-9.95, +5.48, +0.52), -4.0, 0.84, "stamp",   seed=2)
        add_word("b01_around", "AROUND",     "punk_yellow",  130,  1.65, (-9.80, +4.54, +0.56), +3.0, 0.78, "stamp",   seed=3)

        # --- B02 (-5.8, +5.2): "I didn't wanna settle down" (Pure Letter + Airplane Launch — NO PHOTO!) ---
        add_word("b02_didnt",  "DIDN'T WANNA", "ransom_dark",   86,  2.75, (-4.90, +6.36, +0.44), -2.0, 0.46, "slide_l", seed=4)
        add_word("b02_settle", "SETTLE",       "dark_cutout",  122,  3.55, (-4.65, +5.52, +0.52), +3.5, 0.74, "stamp",   seed=5)
        add_word("b02_down",   "DOWN",         "crimson_stamp",126,  4.10, (-4.55, +4.62, +0.58), -3.5, 0.76, "drop",    seed=6)
        add_word("b02_no",     "NO!",          "punk_yellow",  120,  4.62, (-3.15, +6.10, +0.64), +8.0, 0.68, "stamp",   seed=7)

        # --- B03 (-0.6, +5.2): "But now I wake each day" (Photo #1 Polaroid + Portal Burst!) ---
        add_word("b03_now",    "BUT NOW",    "script_ink",    86,  6.15, (-2.15, +6.28, +0.46), -3.5, 0.48, "slide_l", seed=8)
        add_word("b03_wake",   "I WAKE",     "punk_yellow",  134,  6.80, (-2.05, +5.38, +0.54), +2.5, 0.80, "stamp",   seed=9)
        add_word("b03_day",    "EACH DAY",   "dark_cutout",  120,  7.45, (-1.95, +4.42, +0.58), -2.5, 0.72, "pop",     seed=10)

        # --- B04 (+5.4, +5.4): "Looking for a way that I can see your face" (Cobalt Sky + Airplane + Photo #2!) ---
        add_word("b04_look",   "LOOKING FOR A WAY", "ransom_dark",   84,  8.35, (+4.85, +6.62, +0.46), -1.5, 0.46, "slide_l", seed=11)
        add_word("b04_see",    "SEE YOUR",          "ocean_navy",   118,  9.35, (+3.70, +5.45, +0.54), +3.0, 0.72, "pop",     seed=12)
        add_word("b04_face",   "FACE",              "crimson_stamp",142,  9.95, (+3.85, +4.48, +0.62), -3.5, 0.88, "stamp",   seed=13)

        # --- B05 (+11.4, +5.4): "I've got your photograph" (Cobalt Sky + Giant Gold PHOTOGRAPH + Photo #3!) ---
        add_word("b05_ivegot", "I'VE GOT YOUR", "script_ink",    88, 11.45, (+10.10, +6.48, +0.48), -2.5, 0.50, "slide_l", seed=14)
        add_word("b05_photo",  "PHOTOGRAPH",    "gold_ballroom",148, 12.10, (+10.85, +4.25, +0.66), +1.8, 0.92, "stamp",   seed=15)

        # --- B06 (+16.2, +2.4): "But baby, I need more than that" (PURE AIRPLANE CLOUD DIVE — NO PHOTO!) ---
        add_word("b06_baby",   "BUT BABY,",  "script_ink",    92, 13.98, (+14.65, +3.62, +0.46), -8.0, 0.52, "slide_l", seed=16)
        add_word("b06_need",   "I NEED",     "dark_cutout",  126, 14.55, (+17.55, +3.45, +0.54), -7.0, 0.76, "pop",     seed=17)
        add_word("b06_more",   "MORE",       "punk_yellow",  158, 15.10, (+15.40, +1.28, +0.66), -10.5, 1.02, "stamp",  seed=18)
        add_word("b06_than",   "THAN THAT!", "crimson_stamp",128, 15.72, (+17.75, +1.05, +0.72), -8.5, 0.80, "stamp",   seed=19)

        # --- B07 (+15.6, -2.8): "I need to know your lips" (PURE OCEAN & SAILBOAT — NO PHOTO!) ---
        add_word("b07_need",   "I NEED TO",  "ransom_dark",   86, 16.85, (+14.05, -1.62, +0.48), -2.5, 0.46, "slide_r", seed=20)
        add_word("b07_know",   "KNOW",       "ocean_navy",   128, 17.48, (+14.05, -2.42, +0.56), +3.0, 0.76, "stamp",   seed=21)
        add_word("b07_lips",   "YOUR LIPS",  "crimson_stamp",130, 18.08, (+17.05, -1.82, +0.62), -3.5, 0.78, "stamp",   seed=22)

        # --- B08 (+10.2, -5.2): "Nothing ever mattered to me more than that" (PURE LIGHTHOUSE & WAVES — NO PHOTO!) ---
        add_word("b08_noth",   "NOTHING EVER MATTERED", "ransom_dark",   78, 19.35, (+9.05, -3.72, +0.48), -1.5, 0.44, "slide_r", seed=23)
        add_word("b08_more",   "MORE",                  "punk_yellow",  144, 20.30, (+8.35, -4.55, +0.58), +3.0, 0.86, "stamp",   seed=24)
        add_word("b08_than",   "THAN THAT!",            "gold_ballroom",132, 20.85, (+8.85, -5.45, +0.64), -2.5, 0.80, "stamp",   seed=25)

        # --- B09 (+4.2, -5.2): "Look at me now, I'm falling" (Dutch-Roll -11 deg Gravity Drop + Photo #4!) ---
        add_word("b09_look",   "LOOK AT ME NOW,", "script_ink",    86, 21.82, (+5.35, -3.95, +0.48), -10.5, 0.48, "drop",  seed=26)
        add_word("b09_im",     "I'M",             "dark_cutout",  126, 22.72, (+4.85, -4.85, +0.56), -11.5, 0.76, "drop",  seed=27)
        add_word("b09_fall",   "FALLING!",        "crimson_stamp",148, 23.28, (+5.45, -5.85, +0.66), -11.0, 0.94, "drop",  seed=28)

        # --- B10 (-2.0, -5.2): "Can't even talk, still stuttering" (PURE POP-UP SUNSET CITY & BALLOON — NO PHOTO!) ---
        add_word("b10_cant",   "CAN'T EVEN TALK,", "ransom_dark",   86, 24.85, (-1.65, -3.72, +0.48), +2.0, 0.48, "slide_r", seed=29)
        add_word("b10_still",  "STILL",            "punk_yellow",  126, 25.85, (-2.85, -4.60, +0.56), -4.0, 0.76, "pop",     seed=30)
        add_word("b10_stut",   "STUTTERING!",      "dark_cutout",  134, 26.38, (-0.55, -4.65, +0.62), +3.5, 0.84, "stretch", stretch_x=1.10, seed=31)

        # --- B11 (-8.4, -5.0): "This ground of mine keeps shaking" (Sunset Ridge + Balloon + Photo #5!) ---
        add_word("b11_ground", "THIS GROUND OF MINE", "script_ink",    82, 27.80, (-8.05, -3.56, +0.48), -1.8, 0.45, "slide_r", seed=32)
        add_word("b11_keeps",  "KEEPS",               "punk_yellow",  128, 28.90, (-9.75, -4.65, +0.58), +4.5, 0.78, "stamp",   seed=33)
        add_word("b11_shake",  "SHAKING!",            "crimson_stamp",144, 29.52, (-9.55, -5.65, +0.66), -5.0, 0.90, "stamp",   seed=34)

        # --- B12 (-11.8, -0.2): "Oh, oh, oh, now!" (ULTRA-FAST 1.95s EXPLOSION — NO PHOTO!) ---
        add_word("b12_oh1",    "OH!",  "punk_yellow",  150, 31.18, (-13.45, -0.92, +0.52), -8.0, 0.92, "stamp", seed=35)
        add_word("b12_oh2",    "OH!",  "crimson_stamp",156, 31.58, (-12.15, +0.20, +0.58), +6.5, 0.98, "stamp", seed=36)
        add_word("b12_oh3",    "OH!",  "dark_cutout",  160, 31.98, (-10.65, -0.62, +0.64), -5.0, 1.00, "stamp", seed=37)
        add_word("b12_now",    "NOW!", "gold_ballroom",176, 32.32, (-11.65, +0.98, +0.74), +3.5, 1.18, "stamp", seed=38)

        # --- B13 (+0.8, +0.0): "All I wanna be, yeah all I ever wanna be" (01b SIGNATURE 3D CUTOUT STAGE!) ---
        add_word("b13_alli",   "ALL I",              "ransom_dark",   96, 33.04, (-1.25, +1.28, +0.52), -3.5, 0.56, "slide_l", seed=39)
        # Wide giant gold text behind 3D cutout (Z = +0.18 vs cutout Z = +0.70!)
        add_word("b13_wanna",  "WANNA       BE",     "gold_ballroom",156, 33.62, (+0.85, +0.28, +0.18), -1.0, 1.24, "stamp",   seed=40)
        add_word("b13_yeah",   "YEAH ALL I",         "script_ink",    88, 34.45, (+2.95, +1.25, +0.54), +3.5, 0.50, "pop",     seed=41)
        add_word("b13_ever",   "EVER WANNA BE",      "punk_yellow",  126, 35.10, (+0.85, -1.42, +0.94), +1.5, 0.72, "drop",    seed=42)

        # --- B14 (+7.8, +0.0): "Is somebody to you" (AIR-MAIL ENVELOPE DELIVERY CLIMAX!) ---
        add_word("b14_is",     "IS",        "punk_yellow",  106, 36.85, (+5.60, +1.50, +0.62), -4.5, 0.58, "pop",   seed=43)
        add_word("b14_some",   "SOMEBODY",  "crimson_stamp",128, 37.18, (+7.95, +1.62, +0.66), +2.0, 0.76, "stamp", seed=44)
        add_word("b14_toyou",  "TO YOU!",   "gold_ballroom",140, 37.85, (+8.15, -1.68, +0.76), -2.0, 0.84, "stamp", seed=45)

        # --- B15 (Camera-Locked 3D Foreground Stage during 7x Hyper-Whip Recap): "All I wanna be, yeah all I ever wanna be" ---
        # Stays razor-sharp & framed while the 5-world scrapbook wall whips at 7x motion blur behind!
        add_cam_word("b15_alli",  "ALL I",          "dark_cutout",  136, 38.82, 40.32, (-1.42, +0.60, -4.90), -3.2, 0.80, "slide_l", seed=46)
        add_cam_word("b15_wanna", "WANNA BE,",      "punk_yellow",  152, 39.26, 40.32, (+0.26, -0.34, -4.84), +2.0, 1.06, "stamp",   seed=47)
        add_cam_word("b15_yeah",  "YEAH ALL I",     "crimson_stamp",130, 40.22, 42.06, (-0.98, +0.64, -4.90), +2.4, 0.78, "pop",     seed=48)
        add_cam_word("b15_ever",  "EVER WANNA BE!", "punk_yellow",  144, 40.76, 42.06, (+0.04, -0.32, -4.84), -1.8, 0.96, "stamp",   seed=49)

        # --- B16 (Camera-Locked 3D Finale Lockup during Grand Crane Pull-Out): "Is somebody to you" ---
        add_cam_word("b16_is",    "IS",             "punk_yellow",  126, 42.20, 99.0,  (-1.60, +1.58, -4.86), -4.5, 0.66, "pop",     seed=50)
        add_cam_word("b16_some",  "SOMEBODY",       "crimson_stamp",146, 42.50, 99.0,  (+0.50, +1.56, -4.82), +1.6, 0.88, "stamp",   seed=51)

        # 6. Pre-generate 220 Dense 01b-Style Scrapbook Clippings + 65 Washi Tapes across the entire persistent world!
        rng = random.Random(202612071)
        self.bg_clutter = []
        for i in range(220):
            cx = rng.uniform(-16.5, +21.0)
            cy = rng.uniform(-9.2, +9.2)
            cz = rng.uniform(-1.95, -0.58)
            ti = self.clipping_tex[i % len(self.clipping_tex)]
            h = rng.uniform(1.12, 2.25)
            w = h * ti["aspect"]
            rot = rng.uniform(-19.0, 19.0)
            # Subtle zone-matched color harmony so clutter enriches each world without fighting foreground!
            if cx > 1.5 and cy > 1.5:
                tint = (0.84, 0.92, 1.00)   # Cobalt Sky cool tint
            elif cx > 7.0 and cy <= 1.0:
                tint = (0.76, 0.88, 0.95)   # Deep Indigo Ocean tint
            elif cx < 2.0 and cy < -2.2:
                tint = (0.98, 0.86, 0.78)   # Warm Sunset tint
            else:
                tint = (0.95, 0.92, 0.88)   # Warm Craft Desk & Stage
            self.bg_clutter.append((ti, (cx, cy, cz), rot, (w, h), tint))

        self.wall_tapes = []
        for i in range(65):
            cx = rng.uniform(-15.0, +19.5)
            cy = rng.uniform(-8.2, +8.2)
            cz = rng.uniform(-0.50, -0.28)
            ti = self.washi_tex[i % len(self.washi_tex)]
            h = rng.uniform(0.24, 0.36)
            w = h * ti["aspect"]
            rot = rng.uniform(-38.0, 38.0)
            self.wall_tapes.append((ti, (cx, cy, cz), rot, (w, h)))

        # Floating 3D thematic particles (birds in sky/ocean, gold sparkles on stage, hearts & confetti everywhere!)
        self.particles = []
        for i in range(38):
            self.particles.append({
                "kind": "bird",
                "x0": rng.uniform(2.0, 19.0), "y0": rng.uniform(-3.0, 7.5), "z": rng.uniform(0.5, 2.2),
                "sz": rng.uniform(0.18, 0.30), "vx": rng.uniform(0.30, 0.65), "vy": rng.uniform(-0.08, 0.14),
                "spin": 0.0, "phase": rng.uniform(0, 6.28),
            })
        for i in range(55):
            self.particles.append({
                "kind": "gold_sparkle",
                "x0": rng.uniform(-14.0, 18.0), "y0": rng.uniform(-7.0, 7.0), "z": rng.uniform(0.6, 6.2),
                "sz": rng.uniform(0.11, 0.24), "vx": rng.uniform(-0.14, 0.14), "vy": rng.uniform(0.12, 0.28),
                "spin": rng.uniform(-55.0, 55.0), "phase": rng.uniform(0, 6.28),
            })
        for i in range(48):
            self.particles.append({
                "kind": "heart" if i % 2 == 0 else "paper_scrap",
                "x0": rng.uniform(-14.0, 17.0), "y0": rng.uniform(-7.0, 7.0), "z": rng.uniform(0.7, 6.5),
                "sz": rng.uniform(0.14, 0.28), "vx": rng.uniform(-0.20, 0.22), "vy": rng.uniform(-0.36, 0.24),
                "spin": rng.uniform(-75.0, 75.0), "phase": rng.uniform(0, 6.28),
            })

        # Persistent Crimson-Gold Memory Yarn connecting ALL 5 Worlds clockwise (drawn live via u_reveal_x!)
        self.thread_nodes = [
            (-11.4, +5.2),  # B01 Desk
            (-6.2,  +5.2),  # B02 Launch
            (-0.6,  +5.2),  # B03 Wake
            (+5.4,  +5.4),  # B04 Sky Face
            (+11.4, +5.4),  # B05 Photograph
            (+16.2, +2.4),  # B06 Airplane Dive
            (+15.6, -2.8),  # B07 Ocean Sailboat
            (+10.2, -5.2),  # B08 Lighthouse
            (+4.2,  -5.2),  # B09 Falling
            (-2.0,  -5.2),  # B10 Sunset City
            (-8.4,  -5.0),  # B11 Ground Shaking
            (-11.8, -0.2),  # B12 OH OH NOW
            (+0.8,  +0.0),  # B13 Stage Cutout
            (+7.8,  +0.0),  # B14 Envelope Delivered
            (-11.4, +5.2),  # Grand Loop Close!
        ]
        self.thread_times = [0.2, 2.8, 5.8, 8.3, 11.2, 14.0, 16.9, 19.4, 21.9, 24.9, 27.8, 31.1, 33.1, 36.9, 41.2]

        print(f"[ScrapbookVoyage] Built 5-zone tactile scrapbook voyage & {len(self.typo_actors)} kinetic actors in {time.perf_counter()-t0:.2f}s")

    # -----------------------------------------------------------------------
    # Fast-Tempo 16-Beat Roller-Coaster Camera & Vehicle Flight Paths
    # -----------------------------------------------------------------------

    def _build_camera_and_vehicles(self):
        """
        16 Rapid-Fire Story Beats across 44.50s (average 2.78s/beat!) with blazing 0.38-0.52s
        roller-coaster whip sweeps across 5.5-9.0 world units triggering real 7x shutter motion blur!
        pose = [eye_x, eye_y, eye_z, tgt_x, tgt_y, tgt_z, roll_deg, fov_deg]
        """
        kf = [
            # --- B01 (0.00-2.78s): Live Love Letter ("I used to run around") ---
            (0.00,  [-12.45, +5.30, +5.15,  -12.05, +5.20, 0.0,  -2.2, 46.8]),
            (1.25,  [-12.10, +5.22, +4.65,  -12.00, +5.18, 0.0,  -0.4, 45.8]),
            (2.38,  [-11.80, +5.18, +4.48,  -11.85, +5.18, 0.0,  +1.2, 45.8]),

            # --- B02 (2.78-5.75s): Fast Whip Right -> Settle Down + Airplane Launch! ---
            (2.86,  [-5.95,  +5.25, +5.15,  -5.70,  +5.20, 0.0,  +2.0, 46.8]),
            (4.15,  [-5.70,  +5.20, +4.95,  -5.62,  +5.18, 0.0,  +0.2, 46.5]),
            (5.32,  [-5.18,  +5.22, +4.78,  -4.95,  +5.20, 0.0,  -1.8, 47.5]),

            # --- TORN PAPER PORTAL BURST (5.65-6.15s) -> B03 (5.75-8.25s): Wake Each Day (Photo #1) ---
            (5.85,  [-2.80,  +5.22, +4.20,  -1.40,  +5.20, 0.0,  -2.8, 50.5]),
            (6.28,  [-0.85,  +5.22, +4.80,  -0.60,  +5.18, 0.0,  -1.2, 46.5]),
            (7.85,  [-0.35,  +5.20, +4.38,  -0.45,  +5.18, 0.0,  +1.4, 45.8]),

            # --- B04 (8.25-11.20s): Blazing Whip UP-RIGHT -> Cobalt Sky + Airplane + Photo #2 ---
            (8.38,  [+5.05,  +5.48, +5.05,  +5.35,  +5.42, 0.0,  +6.5, 48.0]),
            (9.65,  [+5.45,  +5.42, +4.68,  +5.40,  +5.38, 0.0,  +2.8, 46.5]),
            (10.75, [+5.85,  +5.42, +4.48,  +5.65,  +5.38, 0.0,  -1.0, 46.5]),

            # --- B05 (11.20-13.95s): Fast Sky Whip -> Giant Gold PHOTOGRAPH + Photo #3 ---
            (11.30, [+11.10, +5.45, +5.05,  +11.35, +5.40, 0.0,  -2.2, 47.0]),
            (12.60, [+11.48, +5.40, +4.65,  +11.40, +5.38, 0.0,  +0.8, 46.2]),
            (13.52, [+11.85, +5.25, +4.50,  +11.65, +5.20, 0.0,  +2.5, 47.0]),

            # --- B06 (13.95-16.85s): PURE AIRPLANE CLOUD DIVE (-10 deg Dutch Roll!) ---
            (14.08, [+15.90, +2.65, +5.05,  +16.15, +2.45, 0.0,  -9.5, 48.5]),
            (15.35, [+16.25, +2.42, +4.68,  +16.20, +2.38, 0.0, -10.5, 47.5]),
            (16.40, [+16.35, +2.05, +4.48,  +16.25, +1.95, 0.0,  -7.5, 48.5]),

            # --- B07 (16.85-19.35s): FAST PLUNGE -> Deep Indigo Ocean & Sailboat! ---
            (16.98, [+15.75, -2.65, +5.00,  +15.60, -2.78, 0.0,  +2.0, 47.5]),
            (18.15, [+15.55, -2.78, +4.62,  +15.55, -2.82, 0.0,  -1.2, 46.5]),
            (18.92, [+15.10, -2.95, +4.55,  +15.05, -2.98, 0.0,  -2.4, 47.0]),

            # --- B08 (19.35-21.85s): Fast Sea Whip -> Striped Collage Lighthouse! ---
            (19.48, [+10.55, -5.05, +5.08,  +10.25, -5.15, 0.0,  -2.2, 47.2]),
            (20.65, [+10.18, -5.18, +4.68,  +10.15, -5.20, 0.0,  +1.0, 46.5]),
            (21.40, [+9.75,  -5.20, +4.62,  +9.70,  -5.20, 0.0,  +2.4, 47.0]),

            # --- B09 (21.85-24.85s): Dramatic -11 deg Dutch-Roll Gravity Drop (Photo #4)! ---
            (22.02, [+4.65,  -4.95, +5.10,  +4.35,  -5.15, 0.0,  -8.5, 48.5]),
            (23.35, [+4.22,  -5.18, +4.72,  +4.20,  -5.22, 0.0, -11.2, 47.5]),
            (24.38, [+3.85,  -5.22, +4.65,  +3.85,  -5.22, 0.0,  -9.8, 47.8]),

            # --- B10 (24.85-27.80s): Fast Sweep Left -> Terracotta Sunset Pop-Up City & Balloon! ---
            (25.02, [-1.65,  -5.10, +5.15,  -1.95,  -5.18, 0.0,  +2.2, 47.5]),
            (26.35, [-2.05,  -5.15, +4.75,  -2.02,  -5.18, 0.0,  -0.8, 46.8]),
            (27.32, [-2.55,  -5.12, +4.68,  -2.50,  -5.15, 0.0,  -2.2, 47.2]),

            # --- B11 (27.80-31.10s): Sunset Ridge + Balloon + Ground Shaking (Photo #5)! ---
            (27.98, [-8.05,  -4.95, +5.12,  -8.35,  -5.00, 0.0,  -2.5, 47.2]),
            (29.40, [-8.42,  -5.00, +4.72,  -8.40,  -5.02, 0.0,  +2.2, 46.5]),
            (30.65, [-8.85,  -4.80, +4.58,  -8.80,  -4.82, 0.0,  +3.5, 47.5]),

            # --- B12 (31.10-33.05s): ULTRA-FAST 1.95s "OH! OH! OH! NOW!" EXPLOSION! ---
            (31.22, [-11.85, -0.35, +5.25,  -11.80, -0.15, 0.0,  -4.2, 48.0]),
            (32.05, [-11.75, -0.08, +4.85,  -11.75, -0.08, 0.0,  +1.5, 48.0]),
            (32.56, [-11.55, +0.02, +4.65,  -11.45, +0.02, 0.0,  +3.0, 48.5]),
            (32.86, [-6.50,  +0.02, +4.35,  -3.20,  +0.02, 0.0,  +1.2, 51.5]),

            # --- B13 (33.05-36.85s): CHORUS DROP — 01b SIGNATURE 3D CUTOUT STAGE! ---
            (33.24, [+0.55,  +0.05, +5.05,  +0.80,  +0.00, 0.2,  -1.8, 47.5]),
            (34.85, [+0.85,  +0.02, +4.65,  +0.82,  +0.00, 0.2,  +0.8, 46.8]),
            (36.38, [+1.25,  +0.00, +4.52,  +1.05,  +0.00, 0.2,  +2.0, 47.2]),

            # --- B14 (36.85-38.80s): BLAZING WHIP RIGHT -> AIR-MAIL ENVELOPE DELIVERED (Photo #6)! ---
            (37.00, [+7.65,  +0.05, +5.45,  +7.80,  +0.00, 0.1,  -2.0, 47.5]),
            (37.95, [+7.85,  +0.02, +5.20,  +7.82,  +0.00, 0.1,  +0.6, 47.0]),
            (38.58, [+8.15,  -0.08, +5.30,  +8.00,  -0.06, 0.1,  +2.0, 48.0]),

            # --- B15 (38.80-41.35s): SIGNATURE 01b #11 BLAZING 5-WORLD HYPER-WHIP RECAP! ---
            (39.45, [+11.20, -3.20, +8.40,  +9.20,  -2.40, 0.0,  -4.5, 50.5]),
            (40.45, [-4.80,  +2.80, +10.40, -2.50,  +1.80, 0.0,  +3.8, 51.0]),
            (41.35, [+1.45,  +0.05, +11.80, +1.58,  +0.00, 0.0,  +0.4, 50.5]),

            # --- B16 (41.35-44.50s): ROCK-STEADY GRAND CRANE PULL-OUT PAYOFF! ---
            (42.45, [+1.58,  +0.00, +14.20, +1.60,  +0.00, 0.0,   0.0, 51.0]),
            (43.55, [+1.60,  +0.00, +15.65, +1.60,  +0.00, 0.0,   0.0, 51.5]),
            (44.50, [+1.60,  +0.00, +16.45, +1.60,  +0.00, 0.0,   0.0, 51.8]),
        ]
        self.cam_track = PchipTrack([k[0] for k in kf], [k[1] for k in kf])

        # Monotonic forward Origami Airplane trajectory:
        # Launches clearly in B02 -> stays in UPPER/LEFT SKY LANE (100% CLEAR OF FACES in B04 & B05!) -> HEROIC CENTER DIVE in B06!
        pkf = [
            (4.45,  [-5.10, +4.45, +0.72,  +12.0]),
            (5.10,  [-3.85, +5.15, +0.85,  +14.0]),
            (5.80,  [-2.60, +5.65, +0.92,  +10.0]),
            (8.30,  [+2.50, +6.15, +0.82,   +8.0]),
            (10.45, [+4.20, +6.05, +0.86,   +5.0]),
            (11.35, [+8.50, +6.35, +0.82,   +4.0]),
            (13.15, [+9.42, +5.58, +0.84,   -6.0]),
            (14.30, [+14.40,+3.20, +0.98,  -18.0]),
            (15.60, [+15.95,+2.38, +1.08,  -16.0]),
            (16.25, [+16.65,+2.05, +1.06,  -20.0]),
            (16.95, [+18.30,+1.15, +0.88,  -26.0]),
        ]
        self.plane_track = PchipTrack([k[0] for k in pkf], [k[1] for k in pkf])

    # -----------------------------------------------------------------------
    # Low-Level Draw Helpers
    # -----------------------------------------------------------------------

    def _draw_reveal(self, tex, mvp, alpha=1.0, tint=(1.0, 1.0, 1.0), emissive=0.0, uv_scale=(1.0, 1.0), uv_offset=(0.0, 0.0), reveal_x=1.0, depth_mask=True):
        self.gl.ctx.depth_mask = depth_mask
        self.gl.ctx.blend_func = (moderngl.SRC_ALPHA, moderngl.ONE_MINUS_SRC_ALPHA)
        tex.use(0)
        p = self.prog_reveal
        p["u_tex"].value = 0
        p["u_mvp"].write(gl_mat4_bytes(mvp))
        p["u_alpha"].value = float(alpha)
        p["u_tint"].value = tuple(float(c) for c in tint)
        p["u_emissive"].value = float(emissive)
        p["u_uv_scale"].value = tuple(float(c) for c in uv_scale)
        p["u_uv_offset"].value = tuple(float(c) for c in uv_offset)
        p["u_reveal_x"].value = float(clamp(reveal_x, 0.0, 1.0))
        self.vao_reveal.render()
        self.gl.ctx.depth_mask = True

    def _draw_plane(self, vp: np.ndarray, ti: dict, pos, rot_deg, scale_wh, alpha=1.0, tint=(1.0, 1.0, 1.0), emissive=0.0, uv_scale=(1.0, 1.0), uv_offset=(0.0, 0.0), reveal_x=1.0, depth_mask=True):
        M = model_matrix(pos, rot_deg, (scale_wh[0], scale_wh[1], 1.0))
        mvp = vp @ M
        if reveal_x < 0.999:
            self._draw_reveal(ti["tex"], mvp, alpha=alpha, tint=tint, emissive=emissive, uv_scale=uv_scale, uv_offset=uv_offset, reveal_x=reveal_x, depth_mask=depth_mask)
        else:
            self.gl.draw_quad(ti["tex"], mvp, alpha=alpha, tint=tint, emissive=emissive, uv_scale=uv_scale, uv_offset=uv_offset, depth_mask=depth_mask)

    # -----------------------------------------------------------------------
    # Scene Rendering for One Sub-Frame Timestamp
    # -----------------------------------------------------------------------

    def _render_subframe(self, t: float):
        pose = self.cam_track.eval(t)
        eye = pose[0:3]
        tgt = pose[3:6]
        roll = float(pose[6])
        fov = float(pose[7])

        P = perspective(fov, self.width / self.height, near=0.08, far=140.0)
        V = look_at(eye, tgt, up=(0.0, 1.0, 0.0), roll_deg=roll)
        vp = P @ V

        rms = self._rms(t)
        # Mood-reactive clear color (zero hard cuts)
        sky_w = smoothstep(8.0, 9.2, t) * (1.0 - smoothstep(16.4, 17.4, t))
        sea_w = smoothstep(16.5, 17.6, t) * (1.0 - smoothstep(23.8, 25.0, t))
        sun_w = smoothstep(24.4, 25.6, t) * (1.0 - smoothstep(32.6, 33.4, t))
        clear_col = _mix_vec3((0.14, 0.10, 0.07), (0.06, 0.13, 0.21), sky_w)
        clear_col = _mix_vec3(clear_col, (0.04, 0.09, 0.14), sea_w)
        clear_col = _mix_vec3(clear_col, (0.18, 0.09, 0.07), sun_w)
        self.gl.begin_scene_sample(clear_col)

        # Spotlight dim on persistent 5-zone wall during B15 Hyper-Whip Recap & B16 Grand Pull-Out so foreground lyrics & hero pop unmistakably!
        bg_dim = 1.0 - 0.42 * smoothstep(38.75, 39.25, t) - 0.10 * smoothstep(41.45, 42.35, t)
        bg_tint = (bg_dim, bg_dim, bg_dim)

        # -------------------------------------------------------------------
        # LAYER 0: Persistent Giant 5-Zone Scrapbook Wall (68 x 44 — ZERO voids!)
        # -------------------------------------------------------------------
        self._draw_plane(vp, self.bg_tiles["desk"],     (+2.0,  +0.0, -2.55), (0, 0, 0),  (68.0, 44.0), uv_scale=(11.0, 7.0), tint=bg_tint)
        # Zone 2: Cobalt Aviation Blueprint Sky (top-center to right)
        self._draw_plane(vp, self.bg_tiles["cobalt"],   (+11.2, +5.4, -2.46), (0, 0, +1), (20.5, 9.5),  alpha=0.95, uv_scale=(3.5, 1.8), tint=bg_tint, depth_mask=False)
        # Zone 3: Deep Indigo Nautical Chart Ocean (bottom-right)
        self._draw_plane(vp, self.bg_tiles["nautical"], (+12.8, -4.6, -2.44), (0, 0, -1), (18.5, 10.2), alpha=0.96, uv_scale=(3.2, 1.9), tint=bg_tint, depth_mask=False)
        # Zone 4: Terracotta Sunset Pop-Up City (bottom-left to center)
        self._draw_plane(vp, self.bg_tiles["sunset"],   (-5.4,  -4.8, -2.42), (0, 0, +1), (18.5, 9.6),  alpha=0.95, uv_scale=(3.2, 1.8), tint=bg_tint, depth_mask=False)
        # Zone 5: Golden Velvet Stage Center Patch
        self._draw_plane(vp, self.bg_tiles["stage"],    (+4.2,  +0.0, -2.40), (0, 0, 0),  (13.8, 5.8),  alpha=0.92, uv_scale=(2.4, 1.1), tint=bg_tint, depth_mask=False)

        # Conservative 2D world frustum bounds for culling completely off-screen clutter/tapes/particles (pixel-identical!)
        cam_dist_z = max(4.5, float(eye[2]) + 2.6)
        cull_cx, cull_cy = float(tgt[0]), float(tgt[1])
        cull_hx = cam_dist_z * 1.45 + 3.5
        cull_hy = cam_dist_z * 0.90 + 3.0

        # -------------------------------------------------------------------
        # LAYER 1: 220 Dense Punk-Zine Clippings + 4 Fast-Scrolling 35mm Strips + 65 Washi Tapes
        # -------------------------------------------------------------------
        for ti, pos, rot, wh, ztint in self.bg_clutter:
            if abs(pos[0] - cull_cx) > cull_hx or abs(pos[1] - cull_cy) > cull_hy:
                continue
            ct = (ztint[0] * bg_dim, ztint[1] * bg_dim, ztint[2] * bg_dim)
            self._draw_plane(vp, ti, pos, (0, 0, rot), wh, tint=ct)

        scroll_s = t * 0.16
        strips = [
            ((+2.2,  +8.45, -0.62), -1.4, (40.0, 1.32), (+scroll_s, 0.0)),
            ((+2.2,  -8.45, -0.62), +1.4, (40.0, 1.32), (-scroll_s * 1.15, 0.0)),
            ((+19.8, +0.0,  -0.66), 88.5, (22.0, 1.25), (+scroll_s * 0.95, 0.0)),
            ((-15.4, +0.0,  -0.66), -88.5,(22.0, 1.25), (-scroll_s * 0.95, 0.0)),
        ]
        for pos, rz, wh, uvo in strips:
            self._draw_plane(vp, self.strip_tex, pos, (0, 0, rz), wh, uv_scale=(wh[0] / 8.2, 1.0), uv_offset=uvo, tint=(0.94 * bg_dim, 0.92 * bg_dim, 0.88 * bg_dim))

        for ti, pos, rot, wh in self.wall_tapes:
            if abs(pos[0] - cull_cx) > cull_hx or abs(pos[1] - cull_cy) > cull_hy:
                continue
            self._draw_plane(vp, ti, pos, (0, 0, rot), wh, alpha=0.90, tint=bg_tint)

        # -------------------------------------------------------------------
        # LAYER 2: Twisted Crimson-Gold Memory Yarn Tracing All 16 Beats!
        # -------------------------------------------------------------------
        for i in range(len(self.thread_nodes) - 1):
            rev = smoothstep(self.thread_times[i], self.thread_times[i + 1], t)
            if rev > 0.005:
                M_th = _thread_segment_matrix(self.thread_nodes[i], self.thread_nodes[i + 1], z=-0.26, thickness=0.11)
                self._draw_reveal(self.markers["red_thread"]["tex"], vp @ M_th, alpha=0.92, tint=bg_tint, reveal_x=rev, depth_mask=False)

        # -------------------------------------------------------------------
        # LAYER 3: THE 5 VOYAGE STORY WORLDS (Persistent in 3D World Space!)
        # -------------------------------------------------------------------

        # === ZONE 1: B01 & B02 — Live Love Letter Writing Desk (-12.5.. -5.8, +5.2) — ZERO PHOTOS! ===
        # Main stationery letter at B01 (-12.85, +5.15) — cleanly framed with ZERO peek from B02!
        lh = 2.86
        lw = lh * self.letter_tex["aspect"]
        self._draw_plane(vp, self.letter_tex, (-12.85, +5.15, +0.04), (0, 0, +1.8), (lw, lh), tint=bg_tint)
        self._draw_plane(vp, self.washi_tex[1], (-14.05, +6.42, +0.18), (0, 0, -24), (1.06, 0.25), tint=bg_tint)
        self._draw_plane(vp, self.washi_tex[2], (-11.65, +3.86, +0.18), (0, 0, +20), (1.02, 0.24), tint=bg_tint)
        # Compass & Coffee Cup neatly framing B01 desk
        self._draw_plane(vp, self.desk_props["compass"], (-14.78, +6.25, +0.16), (0, 0, -14.0 + t * 5.0), (1.10, 1.10), tint=bg_tint)
        self._draw_plane(vp, self.desk_props["coffee"],  (-14.70, +4.10, +0.14), (0, 0, +18.0), (1.16, 1.16), tint=bg_tint)

        # Live ink writing Line 1 at B01 (0.32..2.25s)
        u_ink1 = smoothstep(0.32, 2.25, t)
        i1_w = 0.40 * self.ink_l1["aspect"]
        if u_ink1 > 0.005:
            self._draw_plane(vp, self.ink_l1, (-12.85, +5.18, +0.12), (0, 0, +1.8), (i1_w, 0.40), tint=bg_tint, reveal_x=u_ink1, depth_mask=False)
        # Red marker slash under "AROUND" at B01 (1.85..2.45s)
        rev_s1 = smoothstep(1.85, 2.45, t)
        if rev_s1 > 0.01:
            self._draw_plane(vp, self.markers["red_slash"], (-9.80, +4.08, +0.62), (0, 0, +3.0), (2.40, 0.34), tint=bg_tint, reveal_x=rev_s1, depth_mask=False)

        # Second compact letter card at B02 (-6.78, +5.15) — 100% INSIDE B02 frame with ZERO cutoff & ZERO bleed into B01!
        lh2 = 2.24
        lw2 = lh2 * self.letter_tex["aspect"]
        self._draw_plane(vp, self.letter_tex, (-6.78, +5.15, +0.04), (0, 0, -2.2), (lw2, lh2), tint=bg_tint)
        self._draw_plane(vp, self.washi_tex[0], (-7.72, +6.18, +0.18), (0, 0, -22), (0.94, 0.23), tint=bg_tint)
        u_ink2 = smoothstep(2.85, 4.40, t)
        i2_w = 0.30 * self.ink_l2["aspect"]
        if u_ink2 > 0.005:
            self._draw_plane(vp, self.ink_l2, (-6.78, +5.22, +0.12), (0, 0, -2.2), (i2_w, 0.30), tint=bg_tint, reveal_x=u_ink2, depth_mask=False)
        u_ink3 = smoothstep(4.25, 5.20, t)
        i3_w = 0.27 * self.ink_l3["aspect"]
        if u_ink3 > 0.005:
            self._draw_plane(vp, self.ink_l3, (-6.78, +4.72, +0.12), (0, 0, -2.2), (i3_w, 0.27), tint=bg_tint, reveal_x=u_ink3, depth_mask=False)
        # Red marker circle encircling "DOWN" at B02 (4.20..4.85s)
        rev_c2 = smoothstep(4.20, 4.85, t)
        if rev_c2 > 0.01:
            self._draw_plane(vp, self.markers["red_circle"], (-4.55, +4.62, +0.64), (0, 0, -3.5), (2.30, 1.02), tint=bg_tint, reveal_x=rev_c2, depth_mask=False)

        # Live Tactile Fountain Pen tracking the writing tip in B01 -> B02!
        if t < 5.55:
            if t < 2.65:
                nib_x = -12.85 - i1_w * 0.46 + u_ink1 * i1_w * 0.92
                nib_y = +5.18 + math.sin(u_ink1 * 28.0) * 0.04
            else:
                nib_x = -6.78 - i2_w * 0.46 + u_ink2 * i2_w * 0.92
                nib_y = +5.22 + math.sin(u_ink2 * 26.0) * 0.04
            pen_a = 1.0 - smoothstep(5.05, 5.50, t)
            self._draw_plane(vp, self.pen_tex, (nib_x + 0.56, nib_y + 0.56, +0.42), (0, 0, -4.0), (1.42, 1.42), alpha=pen_a, tint=bg_tint)

        # Torn-Paper Portal Burst between B02 & B03 (5.60..6.35s)!
        if 5.58 <= t <= 6.38:
            op = smootherstep(5.66, 6.18, t)
            sp = 0.55 + op * 3.35
            pa = smoothstep(5.58, 5.72, t) * (1.0 - smoothstep(6.12, 6.38, t))
            self._draw_plane(vp, self.portal_l, (-3.20 - sp, +5.22, +2.35), (0, 0, 0), (2.4, 4.4), alpha=pa)
            self._draw_plane(vp, self.portal_r, (-3.20 + sp, +5.22, +2.35), (0, 0, 0), (2.4, 4.4), alpha=pa)

        # === B03 (-0.6, +5.2): Photo #1 Polaroid ("But now I wake each day") ===
        p1 = self.photos["desk_smile"]
        self._draw_plane(vp, p1, (+0.65, +5.18, +0.06), (0, 0, +3.2), (2.78 * p1["aspect"], 2.78), tint=bg_tint)
        self._draw_plane(vp, self.washi_tex[1], (-0.12, +6.38, +0.18), (0, 0, -28), (1.08, 0.25), tint=bg_tint)
        self._draw_plane(vp, self.washi_tex[3], (+1.48, +3.96, +0.18), (0, 0, +24), (1.02, 0.24), tint=bg_tint)
        hs1 = 0.56 * (1.0 + 0.14 * rms)
        self._draw_plane(vp, self.markers["crimson_heart"], (+1.82, +6.25, +0.28), (0, 0, +14.0), (hs1, hs1), tint=bg_tint)

        # === ZONE 2: B04, B05, B06 — Cobalt Aviation Blueprint Sky (+5.4.. +16.2, +5.4..+2.4) ===
        # Spinning vintage sunburst badge in Cobalt Sky
        self._draw_plane(vp, self.desk_props["sun"], (+8.45, +6.85, -0.35), (0, 0, t * 14.0), (2.15, 2.15), tint=bg_tint)
        # Layered Torn-Paper Collage Clouds drifting gently across B04, B05, B06!
        cloud_layout = [
            (0, (+3.20,  +6.65, -0.25), 2.40, +0.12),
            (1, (+6.95,  +3.85, +0.25), 2.35, -0.10),
            (2, (+9.45,  +6.85, -0.18), 2.45, +0.14),
            (0, (+13.35, +4.05, +0.22), 2.55, -0.12),
            (1, (+14.30, +3.75, -0.20), 2.60, +0.15),
            (2, (+17.95, +2.95, +0.24), 2.50, -0.14),
            (0, (+15.80, +0.55, +0.34), 2.85, +0.10),
        ]
        for ci, (cx, cy, cz), cw_s, spd in cloud_layout:
            ct = self.clouds_tex[ci]
            dx_c = math.sin(t * 0.45 + ci * 2.1) * 0.35 * spd * 4.0
            self._draw_plane(vp, ct, (cx + dx_c, cy, cz), (0, 0, 0), (cw_s, cw_s / ct["aspect"]), tint=bg_tint)

        # B04 Photo #2 (Postage Stamp — "see your face")
        p2 = self.photos["sky_heart"]
        self._draw_plane(vp, p2, (+6.85, +5.25, +0.08), (0, 0, -3.5), (2.72 * p2["aspect"], 2.72), tint=bg_tint)
        self._draw_plane(vp, self.washi_tex[3], (+6.15, +6.48, +0.20), (0, 0, -24), (1.05, 0.24), tint=bg_tint)

        # B05 Photo #3 (Magazine Torn — "your photograph")
        p3 = self.photos["sky_glam"]
        self._draw_plane(vp, p3, (+12.45, +5.55, +0.10), (0, 0, +3.2), (2.70 * p3["aspect"], 2.70), tint=bg_tint)
        self._draw_plane(vp, self.washi_tex[2], (+13.15, +6.72, +0.22), (0, 0, +28), (1.08, 0.25), tint=bg_tint)

        # B06 PURE CREATIVE AIRPLANE CLOUD DIVE — NO PHOTO! Extra vintage compass & gold star burst!
        self._draw_plane(vp, self.desk_props["compass"], (+14.35, +1.85, -0.10), (0, 0, -t * 16.0), (1.55, 1.55), tint=bg_tint)
        gs6 = 0.62 * (1.0 + 0.16 * rms)
        self._draw_plane(vp, self.markers["gold_star"], (+17.85, +2.35, +0.42), (0, 0, t * 24.0), (gs6, gs6), tint=bg_tint)

        # Live Monotonic Origami Paper Airplane (B02 launch -> B04/B05 face-safe lane -> HEROIC B06 dive!)
        if t >= 4.45:
            tp = min(t, 16.95)
            px, py, pz, pr = self.plane_track.eval(tp)
            b06_boost = 1.0 + 0.28 * smoothstep(13.85, 14.55, t) * (1.0 - smoothstep(16.65, 17.15, t))
            p_sc = _pop_scale(clamp((t - 4.45) / 0.42, 0.0, 1.0)) * b06_boost * (1.0 - 0.14 * smoothstep(16.7, 17.6, t))
            pw = 1.88 * p_sc
            ph = pw / self.plane_tex["aspect"]
            self._draw_plane(vp, self.plane_tex, (px, py, pz), (0, 0, pr), (pw, ph), tint=bg_tint)

        # === ZONE 3: B07 & B08 — Deep Indigo Nautical Ocean, Sailboat & Lighthouse (+15.6..+10.2, -2.8..-5.2) — ZERO PHOTOS! ===
        # Dedicated B07 Sailboat Waves (back behind hull, front tucked cleanly across keel!)
        b07_waves = [
            (0, (+15.6, -3.55, -0.08), 8.6, 1.75, +0.55),
            (1, (+15.6, -4.18, +0.26), 8.8, 1.75, -0.68),
        ]
        for wi, (wx, wy, wz), ww, wh, wspd in b07_waves:
            ox = math.sin(t * 1.45 + wi * 1.9) * 0.42 * wspd
            oy = math.cos(t * 1.75 + wi * 1.3) * 0.07
            self._draw_plane(vp, self.waves_tex[wi], (wx + ox, wy + oy, wz), (0, 0, 0), (ww, wh), tint=bg_tint)

        # B07 Large Hero Paper-Craft Sailboat gliding briskly (+X) right through the waves!
        sail_u = smoothstep(16.7, 19.8, t)
        sb_x = 14.75 + sail_u * 1.85
        sb_y = -3.12 + math.sin(t * 3.2) * 0.10
        sb_r = math.sin(t * 2.6) * 4.5 - 2.0
        self._draw_plane(vp, self.sailboat_tex, (sb_x, sb_y, +0.10), (0, 0, sb_r), (3.02, 3.02), tint=bg_tint)

        # Dedicated B08 Lighthouse Ocean Waves (LOW at y=-6.25/-6.70 so the Tall Lighthouse towers boldly above!)
        b08_waves = [
            (0, (+10.3, -6.05, +0.02), 9.4, 1.75, +0.55),
            (2, (+10.3, -6.68, +0.34), 9.8, 1.85, -0.75),
        ]
        for wi, (wx, wy, wz), ww, wh, wspd in b08_waves:
            ox = math.sin(t * 1.35 + wi * 1.7) * 0.46 * wspd
            oy = math.cos(t * 1.65 + wi * 1.1) * 0.07
            self._draw_plane(vp, self.waves_tex[wi], (wx + ox, wy + oy, wz), (0, 0, 0), (ww, wh), tint=bg_tint)

        # B08 Giant Striped Collage Lighthouse towering cleanly at Z=+0.20 + Rotating Golden Beam!
        lh_x, lh_y = +12.05, -4.92
        beam_rot = math.sin(t * 1.6) * 15.0
        self._draw_plane(vp, self.lightbeam_tex, (lh_x, lh_y + 1.15, +0.14), (0, 0, beam_rot), (6.8, 2.75), alpha=0.86, tint=bg_tint, depth_mask=False)
        self._draw_plane(vp, self.lighthouse_tex, (lh_x, lh_y, +0.20), (0, 0, -1.5), (1.96, 3.55), tint=bg_tint)
        self._draw_plane(vp, self.desk_props["compass"], (+7.55, -5.82, +0.38), (0, 0, t * 18.0), (1.16, 1.16), tint=bg_tint)

        # === B09 (+4.2, -5.2): Dramatic Dutch-Roll Gravity Drop (Photo #4!) ===
        drop_u = smoothstep(21.85, 23.05, t)
        dy_p4 = _bounce_fall_y(drop_u, drop_h=1.65)
        p4 = self.photos["ocean_wink"]
        self._draw_plane(vp, p4, (+2.85, -5.05 + dy_p4, +0.10), (0, 0, -11.0), (2.74 * p4["aspect"], 2.74), tint=bg_tint)
        self._draw_plane(vp, self.washi_tex[1], (+2.15, -3.92 + dy_p4, +0.22), (0, 0, -34), (1.06, 0.25), tint=bg_tint)
        self._draw_plane(vp, self.markers["crimson_heart"], (+3.95, -6.12 + dy_p4, +0.28), (0, 0, -16), (0.58, 0.58), tint=bg_tint)

        # === ZONE 4: B10 & B11 — Terracotta Sunset Pop-Up Zine City & Patchwork Balloon (-2.0..-8.4, -5.2) ===
        # Two Parallax Torn-Paper Pop-Up City Skyline Layers!
        self._draw_plane(vp, self.city_far,   (-5.2, -5.35, -0.18), (0, 0, 0), (15.5, 4.95), tint=bg_tint)
        self._draw_plane(vp, self.city_front, (-5.2, -5.88, +0.14), (0, 0, 0), (15.8, 4.35), tint=bg_tint)

        # Patchwork Hot-Air Balloon 100% framed in B10 (-4.15, y=-4.6..-4.05, in front of far city tier!) + second rising balloon for B11/B12!
        bal1_y = -4.65 + smoothstep(24.6, 27.9, t) * 0.55 + math.sin(t * 2.2) * 0.06
        self._draw_plane(vp, self.balloon_tex, (-4.10, bal1_y, +0.26), (0, 0, math.sin(t * 1.8) * 3.5), (1.58, 2.08), tint=bg_tint)

        bal2_y = -4.80 + smoothstep(27.8, 32.8, t) * 4.25 + math.sin(t * 2.4 + 1.0) * 0.06
        self._draw_plane(vp, self.balloon_tex, (-10.65, bal2_y, +0.26), (0, 0, math.cos(t * 1.9) * 4.0), (1.56, 2.04), tint=bg_tint)

        # B11 Photo #5 (Polaroid on right of Sunset Ridge — "keeps shaking")
        p5 = self.photos["city_marquee"]
        self._draw_plane(vp, p5, (-6.85, -4.92, +0.22), (0, 0, +4.2), (2.68 * p5["aspect"], 2.68), tint=bg_tint)
        self._draw_plane(vp, self.washi_tex[2], (-6.22, -3.72, +0.34), (0, 0, +30), (1.08, 0.25), tint=bg_tint)
        self._draw_plane(vp, self.washi_tex[5], (-7.55, -6.10, +0.34), (0, 0, -24), (1.04, 0.24), tint=bg_tint)

        # === B12 (-11.8, -0.2): ULTRA-FAST 1.95s "OH! OH! OH! NOW!" EXPLOSION — ZERO PHOTO! ===
        burst_s = 0.85 * (1.0 + 0.22 * rms)
        self._draw_plane(vp, self.desk_props["sun"], (-11.8, -0.2, -0.15), (0, 0, t * 36.0), (3.15 * burst_s, 3.15 * burst_s), tint=bg_tint)
        self._draw_plane(vp, self.markers["gold_star"],     (-13.85, +0.85, +0.35), (0, 0, t * 48.0), (0.78, 0.78), tint=bg_tint)
        self._draw_plane(vp, self.markers["crimson_heart"], (-9.85,  +0.92, +0.35), (0, 0, -18.0),    (0.74, 0.74), tint=bg_tint)
        # Torn-Paper Portal Burst launching straight into CHORUS DROP (32.65..33.38s)!
        if 32.64 <= t <= 33.40:
            op2 = smootherstep(32.70, 33.18, t)
            sp2 = 0.50 + op2 * 3.45
            pa2 = smoothstep(32.64, 32.76, t) * (1.0 - smoothstep(33.12, 33.40, t))
            self._draw_plane(vp, self.portal_l, (-5.5 - sp2, +0.0, +2.35), (0, 0, 0), (2.4, 4.4), alpha=pa2)
            self._draw_plane(vp, self.portal_r, (-5.5 + sp2, +0.0, +2.35), (0, 0, 0), (2.4, 4.4), alpha=pa2)

        # === ZONE 5: B13 (+0.8, +0.0) — 01b SIGNATURE GOLDEN STAGE + 3D VINYL CUTOUT DEPTH LAYERING! ===
        self._draw_plane(vp, self.stage_floor, (+0.85, -1.62, +0.35), (-58.0, 0.0, 0.0), (6.1, 2.80), tint=bg_tint)
        curt_o = smoothstep(32.95, 33.85, t)
        self._draw_plane(vp, self.curtain_l, (-1.85 - curt_o * 0.48, +0.15, +0.30), (0, 0, 0), (1.78, 3.92), tint=bg_tint)
        self._draw_plane(vp, self.curtain_r, (+3.55 + curt_o * 0.48, +0.15, +0.30), (0, 0, 0), (1.78, 3.92), tint=bg_tint)
        self._draw_plane(vp, self.chandelier, (+0.85, +1.62, +0.42), (0, 0, math.sin(t * 2.4) * 3.5), (2.55, 1.42), tint=bg_tint)
        # 3D Vinyl Cutout popping in front of giant gold "WANNA    BE" (Z=+0.70 vs Z=+0.18!)
        cut_pop = _pop_scale(clamp((t - 33.05) / 0.48, 0.0, 1.0)) if t >= 33.05 else 0.95
        cut_lift = 0.04 * math.sin(t * 3.0) + 0.04 * rms
        self._draw_plane(vp, self.cutout_tex, (+0.85, -0.22 + cut_lift, +0.70), (0, 0, 0), (3.15 * self.cutout_tex["aspect"] * cut_pop, 3.15 * cut_pop), tint=bg_tint)
        gs13 = 0.50 * (1.0 + 0.14 * rms)
        self._draw_plane(vp, self.markers["gold_star"], (-0.52, +0.92, +0.76), (0, 0, t * 22.0), (gs13, gs13), tint=bg_tint)
        self._draw_plane(vp, self.markers["crimson_heart"], (+2.25, +0.85, +0.76), (0, 0, -14.0), (gs13 * 0.95, gs13 * 0.95), tint=bg_tint)

        # === ZONE 5B: B14 (+7.8, +0.0) — Interactive 3D Air-Mail Delivery Envelope + Photo #6 + DELIVERED Stamp! ===
        ex, ey, ez = +7.80, -0.76, +0.08
        ew, eh = 2.86, 2.86 / self.env["back"]["aspect"]
        self._draw_plane(vp, self.env["back"], (ex, ey, ez), (0, 0, 0), (ew, eh), tint=bg_tint)
        # Hinged triangular flap swings physically UP & cleanly tucks BEHIND the rising portrait (ez+0.02 vs p6 ez+0.12)!
        flap_u = smootherstep(36.85, 37.45, t)
        flap_deg = flap_u * 176.0
        flap_hz = (ez + 0.18) * (1.0 - smoothstep(0.35, 0.65, flap_u)) + (ez + 0.02) * smoothstep(0.35, 0.65, flap_u)
        fw_fl = ew * 0.94
        fh_fl = fw_fl / self.env["flap"]["aspect"]
        M_fl = _hinged_flap_matrix((ex, ey + eh * 0.44, flap_hz), fw_fl, fh_fl, open_deg=flap_deg)
        self.gl.draw_quad(self.env["flap"]["tex"], vp @ M_fl, tint=bg_tint)
        # Heart portrait rises cleanly IN FRONT OF open flap (ez+0.12) & ABOVE front V-notch so 100% of face & heart hands shine!
        rise_u = smootherstep(36.90, 37.72, t)
        p6 = self.photos["finale_heart"]
        self._draw_plane(vp, p6, (ex, ey + 0.36 + rise_u * 0.72, ez + 0.12), (0, 0, -2.0), (1.68 * p6["aspect"], 1.68), tint=bg_tint)
        # Front pocket in front of portrait bottom
        self._draw_plane(vp, self.env["front"], (ex, ey, ez + 0.17), (0, 0, 0), (ew, eh), tint=bg_tint)
        # Crimson DELIVERED rubber stamp slams cleanly onto envelope!
        if t >= 37.58:
            su = clamp((t - 37.58) / 0.32, 0.0, 1.0)
            ssc = 1.48 - 0.48 * ease_out_expo(su)
            st_w = 1.50 * ssc
            st_h = st_w / self.env["stamp"]["aspect"]
            self._draw_plane(vp, self.env["stamp"], (ex + 0.62, ey - 0.28, ez + 0.28), (0, 0, -10.5), (st_w, st_h), alpha=smoothstep(0.0, 0.15, su), tint=bg_tint)

        # -------------------------------------------------------------------
        # LAYER 4: 48 GIANT 3D DIEGETIC KINETIC TYPOGRAPHY ACTORS (Word-by-Word!)
        # -------------------------------------------------------------------
        for act in self.typo_actors:
            ts = act["t_start"]
            if t < ts:
                continue
            # Fade out B15 hyper-whip foreground words cleanly before B16 finale hero enters!
            if act["key"].startswith("b15_") and t > 41.65:
                continue
            dt = t - ts
            u = clamp(dt / 0.28, 0.0, 1.0)  # Snappier 0.28s punch (vs 0.34s in 01b)!
            px, py, pz = act["pos"]
            rz = act["rot_z"]
            w, h = act["w"], act["h"]
            anim = act["anim"]
            alpha = smoothstep(0.0, 0.12, u)
            if act["key"].startswith("b15_"):
                alpha *= 1.0 - smoothstep(41.05, 41.60, t)
            sx, sy = 1.0, 1.0

            if anim == "stamp":
                sc = 1.46 - 0.46 * ease_out_expo(u) if u < 0.72 else 1.0
                sx = sy = sc
            elif anim == "pop":
                sc = _pop_scale(u, 1.15)
                sx = sy = sc
            elif anim == "slide_l":
                px -= (1.0 - ease_out_cubic(u)) * 1.25
            elif anim == "slide_r":
                px += (1.0 - ease_out_cubic(u)) * 1.25
            elif anim == "stretch":
                sx = 0.52 + 0.48 * ease_out_cubic(u)
                sy = 1.14 - 0.14 * ease_out_cubic(u)
            elif anim == "drop":
                py += _bounce_fall_y(clamp(dt / 0.42, 0.0, 1.0), drop_h=1.75)
                rz += (1.0 - ease_out_cubic(u)) * 10.0

            # Energetic tilt pulse on "SHAKING!" word only (zero camera shake!)
            if act["key"] == "b11_shake":
                rz += math.sin(dt * 24.0) * 3.8 * math.exp(-dt * 1.2)

            emissive = 0.18 * max(0.0, 1.0 - dt / 0.9) + 0.04 * rms
            self._draw_plane(vp, act["ti"], (px, py, pz), (0, 0, rz), (w * sx, h * sy), alpha=alpha, tint=bg_tint, emissive=emissive)

        # -------------------------------------------------------------------
        # LAYER 5: B16 GRAND CRANE PULL-OUT FOREGROUND FINALE HERO (t >= 41.72s!)
        # -------------------------------------------------------------------
        if t >= 41.72:
            fin_u = smootherstep(41.75, 42.75, t)
            fin_a = smoothstep(41.72, 42.28, t)
            y_slide = (1.0 - fin_u) * -2.2

            # Left Foreground Hero: Open Air-Mail Envelope with FULL Heart Photo + DELIVERED Stamp!
            fx, fy, fz = -0.55, -0.78 + y_slide, +5.05
            fw, fh = 3.55, 3.55 / self.env["back"]["aspect"]
            self._draw_plane(vp, self.env["back"],  (fx, fy, fz),        (0, +4.0, -2.5), (fw, fh), alpha=fin_a)
            self._draw_plane(vp, p6,                (fx, fy + 1.32, fz + 0.10), (0, +4.0, -3.2), (2.22 * p6["aspect"], 2.22), alpha=fin_a)
            self._draw_plane(vp, self.env["front"], (fx, fy, fz + 0.18), (0, +4.0, -2.5), (fw, fh), alpha=fin_a)
            st_w = 1.82
            self._draw_plane(vp, self.env["stamp"], (fx + 0.72, fy - 0.30, fz + 0.28), (0, +4.0, -11.5), (st_w, st_w / self.env["stamp"]["aspect"]), alpha=fin_a)

            # Right Foreground Hero: Bold 3D Vinyl Cutout!
            self._draw_plane(
                vp, self.cutout_tex,
                (+3.85, -0.32 + y_slide * 0.85, +5.25),
                (0, -3.5, +1.2),
                (4.15 * self.cutout_tex["aspect"], 4.15),
                alpha=fin_a,
            )

        # -------------------------------------------------------------------
        # LAYER 6: FLOATING 3D PARTICLES (Birds, Gold Sparkles, Hearts, Paper Confetti)
        # -------------------------------------------------------------------
        for pt in self.particles:
            kind = pt["kind"]
            px = pt["x0"] + math.sin(t * 1.1 + pt["phase"]) * 0.55 + ((t * pt["vx"]) % 5.0) - 2.5
            py = pt["y0"] + ((t * pt["vy"]) % 5.5) - 2.75
            if abs(px - cull_cx) > cull_hx or abs(py - cull_cy) > cull_hy:
                continue
            rz = pt["phase"] * 57.3 + t * pt["spin"] if kind != "bird" else math.sin(t * 5.0 + pt["phase"]) * 12.0
            ti = self.particles_tex[kind]
            a = 0.82 if kind != "bird" else 0.78
            self._draw_plane(vp, ti, (px, py, pt["z"]), (0, 0, rz), (pt["sz"] * ti["aspect"], pt["sz"]), alpha=a, depth_mask=False)

        # -------------------------------------------------------------------
        # LAYER 7: CAMERA-LOCKED 3D FOREGROUND LYRICS & FINALE BANNER (B15 & B16!)
        # Razor-sharp & impossible to miss even during 7x hyper-whip & crane pull-out!
        # -------------------------------------------------------------------
        self.gl.ctx.disable(moderngl.DEPTH_TEST)
        for act in self.cam_typo_actors:
            ts = act["t_start"]
            te = act["t_end"]
            if t < ts or t > te:
                continue
            dt = t - ts
            u = clamp(dt / 0.26, 0.0, 1.0)
            cx, cy, cz = act["pos"]
            rz = act["rot_z"]
            w, h = act["w"], act["h"]
            anim = act["anim"]
            alpha = smoothstep(0.0, 0.14, u)
            sx, sy = 1.0, 1.0

            if anim == "stamp":
                sc = 1.42 - 0.42 * ease_out_expo(u) if u < 0.72 else 1.0
                sx = sy = sc
            elif anim == "pop":
                sc = _pop_scale(u, 1.14)
                sx = sy = sc
            elif anim == "slide_l":
                cx -= (1.0 - ease_out_cubic(u)) * 1.35

            # Clean exit lift & fade right before next burst enters
            if te < 90.0:
                ex = smoothstep(te - 0.26, te, t)
                alpha *= (1.0 - ex)
                cy += ex * 0.42
                sx *= (1.0 - 0.08 * ex)
                sy *= (1.0 - 0.08 * ex)

            # Gentle organic micro-float so plaques feel physically mounted on a floating 3D lens rig
            cy += math.sin(t * 2.4 + ts) * 0.025
            emissive = 0.20 * max(0.0, 1.0 - dt / 0.85) + 0.04 * rms
            self._draw_plane(P, act["ti"], (cx, cy, cz), (0, 0, rz), (w * sx, h * sy), alpha=alpha, tint=(1.0, 1.0, 1.0), emissive=emissive, depth_mask=False)

        # Grand "TO YOU!" Stamp Banner slams cleanly at bottom in camera space at 43.02s!
        if t >= 43.02:
            bu = clamp((t - 43.02) / 0.34, 0.0, 1.0)
            bsc = 1.34 - 0.34 * ease_out_expo(bu)
            bh = 1.08
            self._draw_plane(
                P, self.finale_banner,
                (0.0, -1.56, -4.82),
                (0, 0, -0.8),
                (bh * self.finale_banner["aspect"] * bsc, bh * bsc),
                alpha=smoothstep(0.0, 0.16, bu),
                tint=(1.0, 1.0, 1.0),
                emissive=0.16 * max(0.0, 1.0 - (t - 43.02) / 0.9),
                depth_mask=False,
            )
        self.gl.ctx.enable(moderngl.DEPTH_TEST)

    # -----------------------------------------------------------------------
    # Full Frame Render with Adaptive 3x-7x Float16 Shutter Motion Blur
    # -----------------------------------------------------------------------

    def render_frame(self, frame_idx: int) -> np.ndarray:
        t = frame_idx / float(self.fps)
        vel = float(np.linalg.norm(self.cam_track.deriv(t)[0:3]))
        if vel > 8.0:
            n_samples = 7
        elif vel > 3.0:
            n_samples = 5
        else:
            n_samples = 3
        shutter_span = (0.60 / self.fps) if n_samples >= 5 else (0.36 / self.fps)

        raw_w = [1.0 - abs(2.0 * (i + 0.5) / n_samples - 1.0) * 0.55 for i in range(n_samples)]
        w_sum = sum(raw_w)
        weights = [w / w_sum for w in raw_w]

        self.gl.begin_accum()
        for i in range(n_samples):
            frac = (i + 0.5) / n_samples - 0.5
            ts = clamp(t + frac * shutter_span, 0.0, self.duration_s)
            self._render_subframe(ts)
            self.gl.end_scene_sample(weights[i])

        # Energetic mood-evolving warm/sky/sunset color flare (01b craft!)
        sky_w = smoothstep(8.2, 9.4, t) * (1.0 - smoothstep(16.4, 17.4, t))
        sea_w = smoothstep(16.6, 17.8, t) * (1.0 - smoothstep(23.8, 25.0, t))
        sun_w = smoothstep(24.6, 25.8, t) * (1.0 - smoothstep(32.8, 33.6, t))
        chorus_w = smoothstep(33.0, 34.0, t)

        flare_col = (1.0, 0.80, 0.48)
        flare_col = _mix_vec3(flare_col, (0.56, 0.84, 1.0), clamp(sky_w + sea_w, 0.0, 1.0))
        flare_col = _mix_vec3(flare_col, (1.0, 0.52, 0.36), sun_w)
        flare_col = _mix_vec3(flare_col, (1.0, 0.82, 0.44), chorus_w)

        ca_amt = clamp(0.0012 + vel * 0.00048, 0.0012, 0.0072)
        self.gl.finish_post(
            t=t,
            ca=ca_amt,
            bloom=0.17 + 0.08 * chorus_w,
            vignette=0.22 + 0.04 * sea_w,
            grain=0.024,
            scanline=0.0,
            flare=0.12 + 0.06 * clamp(sun_w + chorus_w, 0.0, 1.0),
            flare_col=flare_col,
            exposure=1.04 + 0.02 * chorus_w,
            sat=1.10,
            letterbox=0.0,
        )
        return self.gl.read_rgb()

    # -----------------------------------------------------------------------
    # 16-Beat Story Previews & Master Video Export
    # -----------------------------------------------------------------------

    def render_story_previews(self, out_dir: pathlib.Path):
        out_dir.mkdir(parents=True, exist_ok=True)
        beats = [
            ("01 · LIVE LETTER (NO PHOTO)",       2.20),
            ("02 · SETTLE DOWN + PLANE (NO PH)",  5.05),
            ("03 · WAKE EACH DAY (PHOTO #1)",     7.75),
            ("04 · SKY + PLANE (PHOTO #2)",      10.45),
            ("05 · PHOTOGRAPH (PHOTO #3)",       13.15),
            ("06 · AIRPLANE DIVE (NO PHOTO)",    16.05),
            ("07 · OCEAN SAILBOAT (NO PHOTO)",   18.55),
            ("08 · LIGHTHOUSE BEAM (NO PHOTO)",  21.25),
            ("09 · DUTCH FALLING (PHOTO #4)",    24.10),
            ("10 · SUNSET CITY + BAL (NO PH)",   27.00),
            ("11 · GROUND SHAKING (PHOTO #5)",   30.25),
            ("12 · OH OH NOW BURST (NO PHOTO)",  32.50),
            ("13 · CHORUS 3D CUTOUT STAGE",      35.85),
            ("14 · ENVELOPE DELIVERED (PH #6)",  38.30),
            ("15 · 7X HYPER-WHIP RECAP (NO PH)", 40.05),
            ("16 · GRAND CRANE PULL-OUT",        43.80),
        ]
        tw, th = 480, 270
        cols, rows = 4, 4
        pad, hdr = 8, 54
        sheet = Image.new("RGB", (cols * tw + (cols + 1) * pad, hdr + rows * (th + 26) + pad), (14, 15, 20))
        d = ImageDraw.Draw(sheet)
        d.text((14, 14), "GAINMOTION #12: 3D SCRAPBOOK VOYAGE (FAST-TEMPO 16-BEAT ONE-TAKE PREVIEW)", font=get_font("sans_bold", 24), fill=(248, 246, 242))

        for idx, (label, ts) in enumerate(beats):
            fi = max(0, min(self.num_frames - 1, int(round(ts * self.fps))))
            rgb = self.render_frame(fi)
            im = Image.fromarray(rgb)
            im.save(out_dir / f"beat_{idx+1:02d}_{ts:05.2f}s.jpg", quality=92)
            r, c = divmod(idx, cols)
            x = pad + c * (tw + pad)
            y = hdr + r * (th + 26)
            sheet.paste(im.resize((tw, th), Image.Resampling.LANCZOS), (x, y + 22))
            d.text((x + 4, y + 3), f"{label} ({ts:5.2f}s)", font=get_font("mono_bold", 13), fill=(255, 214, 108))

        sheet_p = out_dir / "preview_16story_beats.jpg"
        sheet.save(sheet_p, quality=92)
        print(f"[ScrapbookVoyage] Saved 16-beat preview sheet: {sheet_p}")

        # 3 Key Fast-Motion Strips (Portal Burst 5.6..6.4s, Airplane->Ocean Plunge 16.2..17.6s, Hyper-Whip->Pull-Out 38.8..43.8s)
        sw, sh = 240, 135
        strips = [
            ("B02->B03 Torn Portal Whip (5.60s - 6.50s)",         [5.60 + i * 0.10 for i in range(10)]),
            ("B06->B07 Airplane Dive to Ocean (16.20s - 17.55s)", [16.20 + i * 0.15 for i in range(10)]),
            ("B15->B16 Hyper-Whip & Grand Pull-Out (38.8 - 43.8)",[38.80 + i * 0.55 for i in range(10)]),
        ]
        st_im = Image.new("RGB", (10 * sw + 11 * 6, hdr + 3 * (sh + 32) + 10), (14, 15, 20))
        sd = ImageDraw.Draw(st_im)
        sd.text((12, 14), "GAINMOTION #12: SCRAPBOOK VOYAGE — KEY ONE-TAKE MOTION STRIPS", font=get_font("sans_bold", 24), fill=(248, 246, 242))
        for r, (lbl, tlist) in enumerate(strips):
            y = hdr + r * (sh + 32)
            sd.text((10, y + 4), lbl, font=get_font("mono_bold", 15), fill=(116, 224, 255))
            for c, ts in enumerate(tlist):
                fi = max(0, min(self.num_frames - 1, int(round(ts * self.fps))))
                rgb = self.render_frame(fi)
                tile = Image.fromarray(rgb).resize((sw, sh), Image.Resampling.LANCZOS)
                x = 6 + c * (sw + 6)
                st_im.paste(tile, (x, y + 24))
                sd.rectangle((x, y + 24, x + 66, y + 42), fill=(0, 0, 0))
                sd.text((x + 4, y + 26), f"{ts:05.2f}s", font=get_font("mono_bold", 12), fill=(255, 255, 255))
        strip_p = out_dir / "preview_motion_strips.jpg"
        st_im.save(strip_p, quality=92)
        print(f"[ScrapbookVoyage] Saved motion strips: {strip_p}")

    def render_video(
        self,
        out_mp4: pathlib.Path,
        encoder: str = "libx264",
        crf: int = 18,
        preset: str = "medium",
        maxrate: str | None = None,
        bufsize: str | None = None,
        max_frames: int | None = None,
    ):
        t0 = time.perf_counter()
        n_frames = min(self.num_frames, int(max_frames)) if max_frames else self.num_frames
        writer = VideoWriter(
            out_path=out_mp4,
            audio_path=self.audio_path,
            width=self.width,
            height=self.height,
            fps=self.fps,
            num_frames=n_frames,
            encoder=encoder,
            crf=crf,
            preset=preset,
            maxrate=maxrate,
            bufsize=bufsize,
        )
        try:
            for fi in range(n_frames):
                rgb = self.render_frame(fi)
                writer.write_rgb_frame(rgb)
                if (fi + 1) % 300 == 0 or fi == n_frames - 1:
                    el = time.perf_counter() - t0
                    fps_eff = (fi + 1) / max(0.01, el)
                    print(f"[ScrapbookVoyage] Frame {fi+1}/{n_frames} ({100.0*(fi+1)/n_frames:5.1f}%) | {fps_eff:.1f} fps | elapsed {el:.1f}s", flush=True)
        finally:
            writer.close()
        print(f"[ScrapbookVoyage] Master saved: {out_mp4} ({out_mp4.stat().st_size / 1048576.0:.2f} MB) in {time.perf_counter()-t0:.1f}s")

    def release(self):
        self.gl.release()


def parse_args():
    ap = argparse.ArgumentParser(description="Gainmotion Skill #12: 3D Punk-Zine Scrapbook Voyage Edit (60 fps BT.709)")
    ap.add_argument("--config", "--manifest", dest="config", type=pathlib.Path, default=DEFAULT_CONFIG,
                    help="Path to template manifest JSON (defaults to bundled default_voyage.json with pre-synced soundtrack)")
    ap.add_argument("--photos-dir", type=pathlib.Path, default=None,
                    help="Folder containing 1-6+ subject photos (.jpg/.png/.webp) and optional *cutout*.png; omit for procedural editorial fallback")
    ap.add_argument("--audio", type=pathlib.Path, default=None,
                    help="Optional audio override (advanced; keeping the bundled default soundtrack is recommended for exact 16-beat sync)")
    ap.add_argument("--out", "--output", dest="out", type=pathlib.Path, default=pathlib.Path("./scrapbook_voyage_60fps.mp4"))
    ap.add_argument("--width", type=int, default=None)
    ap.add_argument("--height", type=int, default=None)
    ap.add_argument("--encoder", choices=["libx264", "h264_amf"], default="libx264")
    ap.add_argument("--crf", type=int, default=18)
    ap.add_argument("--preset", default="medium")
    ap.add_argument("--maxrate", default=None)
    ap.add_argument("--bufsize", default=None)
    ap.add_argument("--max-frames", type=int, default=None, help="Optional cap for fast smoke tests")
    ap.add_argument("--previews-only", action="store_true")
    ap.add_argument("--preview-dir", "--previews", dest="preview_dir", type=pathlib.Path, default=pathlib.Path("./previews"))
    return ap.parse_args()


def main():
    args = parse_args()
    eng = ScrapbookVoyageFastEngine(
        config_path=args.config,
        photos_dir=args.photos_dir,
        audio_override=args.audio,
        width=args.width,
        height=args.height,
    )
    try:
        if args.previews_only:
            eng.render_story_previews(args.preview_dir)
        else:
            eng.render_video(
                args.out,
                encoder=args.encoder,
                crf=args.crf,
                preset=args.preset,
                maxrate=args.maxrate,
                bufsize=args.bufsize,
                max_frames=args.max_frames,
            )
    finally:
        eng.release()


if __name__ == "__main__":
    main()
