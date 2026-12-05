"""Manifest loading and editorial cues. Time is in absolute song seconds.
[Modified by Gemini - 2026-12-05] Extended with 6 original 35mm darkroom choreography segment types."""
from dataclasses import dataclass
import json
import math
from pathlib import Path
import re

from plates import NAMES
from typography import add_word, random_ranks


COLORS = dict(bg_hex="#0D0E0E", text_hex="#FDFCFA", halation_hex="#7DE3CC",
              burn_warm_hex="#CBB8AE", clip_tint_hex="#5B706B", eye_tint_hex="#B8AEA8")
KINDS = {
    "beat_flash": "words",
    "split_glide": "words",
    "whip_pan": "words",
    "stacked_waterfall": "lines",
    "scattered_finale": "lines",
    "step_push": "steps",
    "hero_flashback": None,
    "eye_scramble": None,
    "dark_breath": None,
    # [Modified by Gemini - 2026-12-05] 6 original extended creative segment types
    "projector_roll": "words",
    "darkroom_interlude": None,
    "duet_echo": "lines",
    "crescendo_strobe": "beats",
    "editorial_spread": None,
    "silver_coda": None,
}


def asset(manifest, filename):
    path = Path(filename).expanduser()
    return path if path.is_absolute() else (manifest.parent / path).resolve()


def _validate_clip(path, clip):
    if clip.get("footage_path"):
        clip["footage_path"] = str(asset(path, clip["footage_path"]))
        if not Path(clip["footage_path"]).is_file():
            raise FileNotFoundError(clip["footage_path"])
    elif clip.get("plate") is not None and clip.get("plate") not in NAMES:
        raise ValueError(f"Unknown plate: {clip.get('plate')}")


def load_score(path, previews=False):
    path = Path(path).resolve()
    cfg = json.loads(path.read_text(encoding="utf-8-sig"))
    for key, default in (("width", 1440), ("height", 1080), ("fps", 60)):
        value = cfg.setdefault(key, default)
        if type(value) is not int or value < 1 or (key != "fps" and (value < 4 or value % 2)):
            raise ValueError(f"Invalid {key}: {value}")
    duration = cfg["duration_s"]
    if not math.isfinite(duration) or duration <= 0 or abs(duration * cfg["fps"] - round(duration * cfg["fps"])) > 1e-5:
        raise ValueError("Duration must end on a frame boundary")
    theme = cfg["theme"] = {**COLORS, "grain_amount": .022, "halation_strength": 1., **cfg.get("theme", {})}
    if not all(re.fullmatch(r"#[0-9a-fA-F]{6}", theme[k]) for k in COLORS):
        raise ValueError("Expected six-digit theme colors")
    if not cfg.get("segments"):
        raise ValueError("Empty timeline")

    def readable_text(item, key="text", indices="swash_indices"):
        txt = item[key]
        if not txt.strip() or any(not c.isprintable() for c in txt):
            raise ValueError("Expected printable text")
        if any(type(i) is not int or not 0 <= i < len(txt) for i in item.get(indices, [])):
            raise ValueError(f"Invalid swash index in {txt}")

    last = -1.
    for seg in cfg["segments"]:
        start, end = seg["start_s"], seg["end_s"]
        if not 0 <= start < end <= duration + .00001 or start < last:
            raise ValueError(f"Invalid segment times: {seg.get('id')}")
        last = start
        kind = seg["type"]
        if kind not in KINDS:
            raise ValueError(f"Unknown segment type: {kind}")
        collection = KINDS[kind]
        if collection:
            if not seg.get(collection):
                raise ValueError(f"{kind} requires {collection}")
            for item in seg[collection]:
                if item.get("text"):
                    readable_text(item)
                if "start_s" in item and item["start_s"] >= item["end_s"]:
                    raise ValueError("Invalid word interval")
                if item.get("plate") or item.get("footage_path"):
                    _validate_clip(path, item)
        if kind in ("hero_flashback", "editorial_spread"):
            readable_text(seg, "hero_text", "hero_swash_indices")
            for item in seg.get("satellites", []):
                readable_text(item)
            for item in seg.get("ribbons", []):
                readable_text(item)
        if kind in ("eye_scramble", "silver_coda"):
            readable_text(seg)
        if kind == "darkroom_interlude":
            for cap in seg.get("captions", []):
                readable_text(cap)
        if seg.get("plate") or seg.get("footage_path"):
            _validate_clip(path, seg)
        for clip in seg.get("clips", []):
            _validate_clip(path, clip)
        if kind == "eye_scramble" and not seg.get("footage_path") and seg.get("plate") not in NAMES:
            raise ValueError("Unknown plate")
    if not previews:
        cfg["audio_path"] = str(asset(path, cfg["audio_path"]))
        if not Path(cfg["audio_path"]).is_file():
            raise FileNotFoundError(cfg["audio_path"])
    return cfg


def unit(t):
    return min(1., max(0., t))


def ease(t):
    t = unit(t)
    return t * t * (3. - 2. * t)


def ease_out_cubic(t):
    u = 1. - unit(t)
    return 1. - u * u * u


@dataclass
class Look:
    plate: int = -1
    footage: str = ""
    footage_offset_s: float = 0.0
    footage_speed: float = 1.0
    footage_gain: float = 1.0
    footage_crop: tuple = (0.5, 0.5, 1.0)
    use_eye_tint: bool = False
    age: float = 0.
    white: float = 0.
    inverse: int = 0   # 1 whole, 2 left, 3 right, 4 top, 5 bottom, 6 radial iris
    gain: float = 1.
    burn: float = 0.
    burn_dir: int = 1
    blur: float = 0.       # horizontal blur px (legacy compatibility)
    blur_y: float = 0.     # vertical blur px (35mm projector roll / diagonal)
    wrap: int = 0          # 0 none, 1 horizontal wrap, 2 vertical wrap
    breath: float = 0.
    split_prism: float = 0.
    letterbox: float = 0.
    iris_vignette: float = 0.
    warmth: float = 0.     # -1 icy slate .. 0 default cyan .. +1 champagne rose ember
    gate_weave: float = 0.


def evaluate(cfg, types, t):
    w, h = cfg["width"], cfg["height"]
    vertices, look = [], Look()
    active = [s for s in cfg["segments"] if s["start_s"] <= t < s["end_s"]]
    if not active:
        return vertices, look
    seg = active[-1]
    kind = seg["type"]
    age = t - seg["start_s"]
    span = seg["end_s"] - seg["start_s"]
    phase = unit(age / span)

    # Optional segment-level optics defaults
    look.warmth = float(seg.get("warmth", 0.0))
    look.iris_vignette = float(seg.get("iris_vignette", 0.0))
    look.gate_weave = float(seg.get("gate_weave", 0.0))

    def draw(item, pos=(.5, .5), zoom=1., reveal=1., style="serif_swash", stretch=(1., 1.),
             rank=None, count=None, opacity=1.0, tracking_extra=0.0, reverse_reveal=False, softness=.70, max_w_frac=0.0):
        word = types.word(item["text"], tuple(item.get("swash_indices", [])),
                          item.get("font_style", style), item.get("size_rel", .10),
                          float(item.get("tracking_extra", tracking_extra)))
        if max_w_frac > 0.0 and word.width > 1.0:
            max_px = max_w_frac * w
            eff_w = word.width * zoom * stretch[0]
            if eff_w > max_px:
                zoom *= max_px / eff_w
        xy = (pos[0] * w, pos[1] * h)
        add_word(vertices, word, xy, (zoom * stretch[0], zoom * stretch[1]),
                 reveal, rank, count, softness=softness, opacity=opacity, reverse_reveal=reverse_reveal)
        return word

    def set_plate(clip, start_key="start_s"):
        look.age = max(0.0, t - clip.get(start_key, seg["start_s"]))
        look.footage = clip.get("footage_path", "")
        if look.footage:
            look.plate = 99
            look.footage_offset_s = float(clip.get("footage_offset_s", 0.0))
            look.footage_speed = float(clip.get("footage_speed", 1.0))
            look.footage_gain = float(clip.get("footage_gain", 1.0))
            crop = clip.get("footage_crop", [0.5, 0.5, 1.0])
            look.footage_crop = (float(crop[0]), float(crop[1]), float(crop[2]))
            look.use_eye_tint = bool(clip.get("use_eye_tint", kind == "eye_scramble"))
        elif clip.get("plate"):
            look.plate = NAMES.index(clip["plate"])

    if kind in ("beat_flash", "whip_pan", "split_glide", "step_push"):
        key = "steps" if kind == "step_push" else "words"
        if seg.get("plate") or seg.get("footage_path"):
            set_plate(seg)
        for idx, item in enumerate(seg[key]):
            start, end = item["start_s"], item["end_s"]
            if not start <= t < end:
                continue
            dt = t - start
            u = unit(dt / (end - start))
            x, reveal, zoom = .5, 1., 1. + .045 * ease(u)
            if kind == "beat_flash":
                fw = item.get("flash_white_s", 0.)
                look.white = float(dt < fw)
                look.inverse = int(fw <= dt < fw + item.get("invert_s", 0.))
            elif kind == "split_glide":
                zoom *= 1.27
                reveal = unit(dt / max(.001, item.get("reveal_dur_s", .22))) if idx == 0 else 1.
                if dt < item.get("enter_invert_s", 0.):
                    look.inverse, reveal = 1, 1.
                entry = max(.025, item.get("reveal_dur_s", .18))
                if idx:
                    x += .66 * (1. - ease(dt / entry))
                x += .12 * (1. - ease(dt / (entry * 2.15)))
                glide = item.get("glide_out_s", 0.)
                if glide:
                    x -= .82 * ease(1. - (end - t) / glide) + .095 * ease(1. - (end - t) / (glide * 3.8))
                split = item.get("split_invert")
                if split and 0 <= t - split["start_s"] < split["dur_s"]:
                    first = t - split["start_s"] < split["dur_s"] / 3
                    look.inverse = 2 if first == (split["order"] == "left_then_right") else 3
            elif kind == "whip_pan":
                a = 1. - ease(dt / max(.001, item.get("whip_in_s", 0.)))
                b = 1. - ease((end - t) / max(.001, item.get("whip_out_s", 0.)))
                x += 1.12 * (a - b)
                zoom *= 1.11
                look.white = float(dt < item.get("flash_start_s", 0.) or end - t <= item.get("flash_end_s", 0.))
                look.wrap = 1 if item.get("wrap_tile", False) else 0
                look.blur = item.get("blur_px", 100.) * (a + b) ** .66 * w / 1440
            elif kind == "step_push":
                snap = item.get("snap_blur_s", 0.)
                blur = 1. - ease(dt / max(.001, snap))
                zoom = 1.25 * (1. - .22 * blur) * (1. + (item.get("growth_end", 1.) - 1.) * ease(u))
                look.blur = blur * .025 * w
            offsets = (-1., 0., 1.) if look.wrap == 1 else (0.,)
            for offset in offsets:
                draw(item, (x + offset, .5), zoom, reveal, "sans_bold" if kind == "step_push" else "serif_swash")

    elif kind == "stacked_waterfall":
        if seg.get("plate") or seg.get("footage_path"):
            set_plate(seg)
        z = seg.get("zoom_start", .86) * (seg.get("zoom_end", 1.48) / seg.get("zoom_start", .86)) ** ease(phase)
        lines = seg["lines"]
        entered = [ease((t - l["reveal_start_s"]) / max(.001, l.get("reveal_dur_s", .25))) for l in lines]
        anchor = sum(l.get("y_rel", .5) * e for l, e in zip(lines, entered)) / max(.001, sum(entered))
        final_anchor = sum(l.get("y_rel", .5) for l in lines) / len(lines)
        for row, line in enumerate(lines):
            u = unit((t - line["reveal_start_s"]) / max(.001, line.get("reveal_dur_s", .25)))
            y = .5 + (line.get("y_rel", .5) - .5 + final_anchor - anchor) * z
            x = .5 + line.get("x_offset_rel", 0.) * z
            if line.get("align") in ("left", "right"):
                word = types.word(line["text"], tuple(line.get("swash_indices", [])),
                                  line.get("font_style", "serif_swash"), line["size_rel"])
                x += (1 if line["align"] == "left" else -1) * word.width * z / (2 * w)
            depth = row / max(1, len(lines) - 1)
            stretch = (1.02 + .13 * phase, .99 + phase * (depth - .46) * .74)
            draw(line, (x + .10 * (1. - ease(u)), y + .108 * (1. - ease(u))), z, u, stretch=stretch)

    elif kind == "hero_flashback":
        hero = {"text": seg["hero_text"], "swash_indices": seg.get("hero_swash_indices", []),
                "font_style": seg.get("hero_font_style", "hero_sans_swash"), "size_rel": seg["hero_size_rel"]}
        draw(hero, pos=(.5, .495), zoom=.84 + .021 * ease(phase), reveal=ease(age / .36))
        for item in seg.get("satellites", []):
            style = item.get("style", "sans_upper")
            obj = types.word(item["text"], (), style, item["size_rel"])
            desired = item.get("width_rel", obj.width / w) * w
            sx = desired / max(1., obj.width)
            draw(item, (item["x_rel"] + desired / (2 * w) - .045 if style == "sans_justified" else item["x_rel"] - .026,
                        item["y_rel"] - .036 if style == "sans_upper" else item["y_rel"] + .009),
                 reveal=unit((t - item["reveal_start_s"]) / max(.001, item["reveal_dur_s"])), style=style, stretch=(sx, 1.))
        for clip in seg.get("clips", []):
            if clip["start_s"] <= t < clip["end_s"]:
                set_plate(clip)
                look.white = float(look.age < clip.get("flash_s", 0.))
        climax = seg.get("exit_climax", {})
        white = climax.get("white_s", 0.)
        if span - age <= white:
            look.white = 1.
        elif span - age <= white + climax.get("invert_s", 0.):
            look.inverse = 1

    elif kind in ("eye_scramble", "scattered_finale"):
        if kind == "eye_scramble" or seg.get("plate") or seg.get("footage_path"):
            set_plate(seg)
        lines = [seg] if kind == "eye_scramble" else seg["lines"]
        counts = [sum(not ch.isspace() for ch in line["text"]) for line in lines]
        total = sum(counts)
        order = random_ranks(total, seg.get("seed", 0))
        u = unit((t - seg.get("scramble_start_s", seg["start_s"])) / max(.001, seg.get("scramble_dur_s", .4)))
        offset = 0
        climax = seg.get("climax_invert")
        punch = 1. + 1.25 * ease((t - climax["start_s"] + .052) / .084) if climax else 1.
        if climax:
            widest = max(types.word(l["text"], tuple(l.get("swash_indices", ())),
                                    l.get("font_style", "sans_bold"), l["size_rel"]).width for l in lines)
            punch = min(punch, .94 * w / max(1., widest))
        for line, n in zip(lines, counts):
            z = 1.32 if kind == "eye_scramble" else punch
            draw(line, (.5, .5 + (line.get("y_rel", .5) - .5) * z), zoom=z, reveal=u,
                 style="sans_bold", rank=order[offset:offset + n], count=total)
            offset += n
        for event in seg.get("flickers", []):
            if 0 <= t - event["t"] < event["dur_s"]:
                look.gain = event["gain"]
        if seg.get("fade_out_s"):
            look.gain *= ease((span - age) / seg["fade_out_s"])
        if climax and t >= climax["start_s"]:
            if t < climax["start_s"] + climax["dur_s"]:
                look.inverse = 1
            elif climax.get("clear_after", True):
                vertices.clear()

    elif kind == "dark_breath":
        look.breath = 1.

    # =========================================================================
    # [Modified by Gemini - 2026-12-05] 6 ORIGINAL EXTENDED CREATIVE SEGMENTS
    # =========================================================================
    elif kind == "projector_roll":
        # 35mm vertical film-gate slip roll: words cascade down with vertical motion blur
        if seg.get("plate") or seg.get("footage_path"):
            set_plate(seg)
        direction = float(seg.get("direction", 1.0))  # +1 falls downward ("passed out on the floor")
        look.gate_weave = float(seg.get("gate_weave", 0.35))
        for item in seg["words"]:
            start, end = item["start_s"], item["end_s"]
            if not start <= t < end:
                continue
            dt = t - start
            u = unit(dt / (end - start))
            rin = 1. - ease_out_cubic(dt / max(.001, item.get("roll_in_s", 0.14)))
            rout = 1. - ease_out_cubic((end - t) / max(.001, item.get("roll_out_s", 0.10)))
            y = .5 + direction * (-0.95 * rin + 0.95 * rout)
            zoom = (1.06 + 0.08 * ease(u)) * item.get("zoom_mul", 1.0)
            look.blur_y = item.get("blur_px", 128.0) * (rin + rout) ** 0.72 * h / 1080
            look.wrap = 2 if item.get("wrap_tile", False) else 0
            if item.get("plate") or item.get("footage_path"):
                set_plate(item)
            if dt < item.get("flash_s", 0.0):
                look.white = 0.85
            inv_mode = item.get("invert_mode", 0)
            if inv_mode and dt < item.get("invert_s", 0.04):
                look.inverse = int(inv_mode)
            y_offsets = (-1., 0., 1.) if look.wrap == 2 else (0.,)
            for oy in y_offsets:
                draw(item, (item.get("x_rel", .5), y + oy), zoom=zoom, reveal=1.0,
                     style=item.get("font_style", "serif_swash"))

    elif kind == "darkroom_interlude":
        # Pure atmospheric 35mm filmstrip montage for instrumental passages (zero dead black!)
        lb_start = float(seg.get("letterbox_start", 0.105))
        lb_end = float(seg.get("letterbox_end", 0.115))
        look.letterbox = lb_start + (lb_end - lb_start) * ease(phase)
        look.gate_weave = float(seg.get("gate_weave", 0.65))
        look.iris_vignette = float(seg.get("iris_vignette", 0.42))
        pulse = 0.04 * math.sin(2.0 * math.pi * float(seg.get("pulse_hz", 0.42)) * age)
        look.gain = float(seg.get("base_gain", 0.96)) + pulse
        for clip in seg.get("clips", []):
            if clip["start_s"] <= t < clip["end_s"]:
                set_plate(clip)
                if clip.get("warmth") is not None:
                    look.warmth = float(clip["warmth"])
                if look.age < clip.get("flash_s", 0.0):
                    look.white = 0.72 * (1.0 - look.age / max(.001, clip.get("flash_s", 0.034)))
                # Soft darkroom exposure dip at clip boundary for organic splice feel
                cdur = clip["end_s"] - clip["start_s"]
                fade_in = ease(look.age / max(.001, clip.get("fade_in_s", 0.25)))
                fade_out = ease((cdur - look.age) / max(.001, clip.get("fade_out_s", 0.25)))
                look.gain *= 0.42 + 0.58 * min(fade_in, fade_out)
        for cap in seg.get("captions", []):
            if cap["start_s"] <= t < cap["end_s"]:
                cdt = t - cap["start_s"]
                cspan = cap["end_s"] - cap["start_s"]
                cu = unit(cdt / cspan)
                fade = min(ease(cdt / max(.001, cap.get("fade_in_s", 0.45))),
                           ease((cspan - cdt) / max(.001, cap.get("fade_out_s", 0.45))))
                drift_x = cap.get("x_rel", .5) + cap.get("drift_x", 0.0) * (cu - 0.5)
                drift_y = cap.get("y_rel", .5) + cap.get("drift_y", 0.0) * (cu - 0.5)
                draw(cap, (drift_x, drift_y), zoom=1.0 + 0.04 * cu, reveal=ease(cdt / max(.001, cap.get("reveal_dur_s", 0.55))),
                     style=cap.get("font_style", "sans_upper"), opacity=fade * float(cap.get("opacity", 0.88)),
                     tracking_extra=float(cap.get("tracking_extra", 0.26)))

    elif kind == "duet_echo":
        # Intimate confessional duet: crisp foreground lyric + drifting split-prism ghost echo
        lb0 = float(seg.get("letterbox_start", 0.115))
        lb1 = float(seg.get("letterbox_end", 0.0))
        look.letterbox = lb0 + (lb1 - lb0) * ease(phase)
        look.iris_vignette = float(seg.get("iris_vignette", 0.34)) * (1.0 - 0.5 * phase)
        look.split_prism = float(seg.get("split_prism", 0.48))
        if seg.get("plate") or seg.get("footage_path"):
            set_plate(seg)
        for clip in seg.get("clips", []):
            if clip["start_s"] <= t < clip["end_s"]:
                set_plate(clip)
                if clip.get("warmth") is not None:
                    look.warmth = float(clip["warmth"])
        for line in seg["lines"]:
            start, end = line["start_s"], line["end_s"]
            if not start <= t < end:
                continue
            dt = t - start
            lspan = end - start
            lu = unit(dt / lspan)
            fade_out = ease((end - t) / max(.001, line.get("fade_out_s", 0.22)))
            rev = ease_out_cubic(dt / max(.001, line.get("reveal_dur_s", 0.34)))
            if line.get("split_prism") is not None:
                look.split_prism = float(line["split_prism"]) * (0.65 + 0.35 * math.sin(lu * math.pi))
            if line.get("warmth") is not None:
                look.warmth = float(line["warmth"])
            if line.get("plate") or line.get("footage_path"):
                set_plate(line)
            x0 = float(line.get("x_rel", 0.50))
            y0 = float(line.get("y_rel", 0.50))
            dx = float(line.get("drift_x", 0.03)) * (lu - 0.5)
            # Ghosted large echo trailing behind foreground text (softly framed inside 92% width)
            echo_op = float(line.get("echo_opacity", 0.16)) * fade_out * ease(dt / 0.45)
            if echo_op > 0.01:
                echo_sc = float(line.get("echo_scale", 1.20)) + 0.05 * lu
                echo_dx = float(line.get("echo_dx", -0.028)) * (0.4 + 0.8 * lu)
                echo_dy = float(line.get("echo_dy", -0.020))
                draw(line, (x0 + echo_dx, y0 + echo_dy), zoom=echo_sc, reveal=1.0,
                     style=line.get("font_style", "serif_swash"), opacity=echo_op, max_w_frac=0.92)
            # Foreground sharp vocal line (guaranteed safe inside 84% width margin!)
            zoom = 1.0 + 0.06 * ease(lu)
            draw(line, (x0 + dx, y0), zoom=zoom, reveal=rev,
                 style=line.get("font_style", "serif_swash"), opacity=fade_out, max_w_frac=0.84)
            # Optional quiet subtitle / second voice reply beneath
            if line.get("sub_text"):
                sub_start = float(line.get("sub_start_s", start + 0.35))
                if t >= sub_start:
                    sdt = t - sub_start
                    sub_item = {"text": line["sub_text"], "swash_indices": line.get("sub_swash_indices", []),
                                "font_style": line.get("sub_style", "sans_upper"),
                                "size_rel": line.get("sub_size_rel", 0.028)}
                    draw(sub_item, (x0 - dx * 0.5, y0 + float(line.get("sub_dy", 0.115))),
                         zoom=1.02 + 0.03 * lu, reveal=ease(sdt / 0.28),
                         style=sub_item["font_style"], opacity=0.86 * fade_out,
                         tracking_extra=float(line.get("sub_tracking", 0.24)), max_w_frac=0.82)

    elif kind == "crescendo_strobe":
        # Full-band bridge explosion: monumental kinetic punches + rapid darkroom plate cutaways + 6-axis inversions
        for beat in seg["beats"]:
            start, end = beat["start_s"], beat["end_s"]
            if not start <= t < end:
                continue
            dt = t - start
            bu = unit(dt / (end - start))
            if beat.get("plate") or beat.get("footage_path"):
                set_plate(beat)
            if beat.get("warmth") is not None:
                look.warmth = float(beat["warmth"])
            if beat.get("split_prism") is not None:
                look.split_prism = float(beat["split_prism"])
            fw = beat.get("flash_white_s", 0.0)
            if dt < fw:
                look.white = 1.0
            inv_s = beat.get("invert_s", 0.0)
            if fw <= dt < fw + inv_s:
                look.inverse = int(beat.get("invert_mode", 1))
            # Optional mid-beat split-invert punctuation
            mid_inv = beat.get("mid_invert")
            if mid_inv and 0 <= t - mid_inv["start_s"] < mid_inv["dur_s"]:
                look.inverse = int(mid_inv.get("mode", 2))
            # Directional slam entry blur (horizontal / vertical / diagonal)
            snap_s = beat.get("snap_blur_s", 0.09)
            b_env = 1.0 - ease_out_cubic(dt / max(.001, snap_s))
            b_px = float(beat.get("blur_px", 76.0)) * b_env
            b_dir = beat.get("blur_dir", "x")
            if b_dir == "y":
                look.blur_y = b_px * h / 1080
            elif b_dir == "xy":
                look.blur = b_px * 0.72 * w / 1440
                look.blur_y = b_px * 0.72 * h / 1080
            else:
                look.blur = b_px * w / 1440
            # Zoom punch: settles sharply from large or grows smoothly toward camera
            z0 = float(beat.get("zoom_start", 1.24))
            z1 = float(beat.get("zoom_end", 1.06))
            zoom = z0 + (z1 - z0) * ease_out_cubic(bu)
            if beat.get("text"):
                draw(beat, (beat.get("x_rel", .5), beat.get("y_rel", .5)), zoom=zoom,
                     reveal=1.0 if beat.get("instant", True) else ease(dt / max(.001, beat.get("reveal_dur_s", 0.16))),
                     style=beat.get("font_style", "serif_swash"), max_w_frac=0.86)
            if beat.get("sub_text"):
                sub = {"text": beat["sub_text"], "swash_indices": beat.get("sub_swash_indices", []),
                       "font_style": beat.get("sub_style", "sans_bold"), "size_rel": beat.get("sub_size_rel", 0.036)}
                draw(sub, (beat.get("x_rel", .5), beat.get("y_rel", .5) + beat.get("sub_dy", 0.125)),
                     zoom=1.0 + 0.05 * bu, reveal=ease(dt / 0.14), style=sub["font_style"],
                     tracking_extra=float(beat.get("sub_tracking", 0.16)), max_w_frac=0.82)

    elif kind == "editorial_spread":
        # Grand Final Chorus cinema spread: monumental hero + counter-sliding ribbons + satellite lines + living plates
        if seg.get("plate") or seg.get("footage_path"):
            set_plate(seg)
        for clip in seg.get("clips", []):
            if clip["start_s"] <= t < clip["end_s"]:
                set_plate(clip)
                if clip.get("warmth") is not None:
                    look.warmth = float(clip["warmth"])
                if look.age < clip.get("flash_s", 0.0):
                    look.white = 1.0
        look.split_prism = float(seg.get("split_prism", 0.0)) * math.sin(phase * math.pi)
        # Counter-sliding architectural typography ribbons (upper & lower editorial bands)
        for rib in seg.get("ribbons", []):
            if rib.get("start_s", seg["start_s"]) <= t < rib.get("end_s", seg["end_s"]):
                rdt = t - rib.get("start_s", seg["start_s"])
                rspan = rib.get("end_s", seg["end_s"]) - rib.get("start_s", seg["start_s"])
                ru = unit(rdt / max(.001, rspan))
                slide = float(rib.get("slide_dx", 0.12)) * (ru - 0.5)
                rfade = min(ease(rdt / 0.22), ease((rspan - rdt) / 0.22))
                draw(rib, (rib.get("x_rel", .5) + slide, rib.get("y_rel", .22)),
                     zoom=1.0, reveal=ease(rdt / max(.001, rib.get("reveal_dur_s", 0.28))),
                     style=rib.get("font_style", "sans_upper"), opacity=rfade * float(rib.get("opacity", 0.80)),
                     tracking_extra=float(rib.get("tracking_extra", 0.28)))
        # Monumental Hero Calligraphic Centerpiece
        hero = {"text": seg["hero_text"], "swash_indices": seg.get("hero_swash_indices", []),
                "font_style": seg.get("hero_font_style", "hero_sans_swash"), "size_rel": seg["hero_size_rel"]}
        hz0 = float(seg.get("hero_zoom_start", 0.88))
        hz1 = float(seg.get("hero_zoom_end", 1.08))
        draw(hero, pos=(seg.get("hero_x_rel", .5), seg.get("hero_y_rel", .50)),
             zoom=hz0 + (hz1 - hz0) * ease(phase), reveal=ease(age / max(.001, seg.get("hero_reveal_s", 0.34))))
        # Satellite editorial captions
        for item in seg.get("satellites", []):
            if t < item.get("reveal_start_s", seg["start_s"]):
                continue
            style = item.get("style", "sans_upper")
            obj = types.word(item["text"], tuple(item.get("swash_indices", [])), style, item["size_rel"])
            desired = item.get("width_rel", obj.width / w) * w
            sx = desired / max(1., obj.width)
            draw(item, (item["x_rel"], item["y_rel"]),
                 reveal=unit((t - item["reveal_start_s"]) / max(.001, item.get("reveal_dur_s", 0.28))),
                 style=style, stretch=(sx, 1.))
        # Optional mid-spread radial / split invert punctuation
        for inv in seg.get("inversions", []):
            if 0 <= t - inv["start_s"] < inv["dur_s"]:
                look.inverse = int(inv.get("mode", 6))
        climax = seg.get("exit_climax", {})
        white = climax.get("white_s", 0.)
        if span - age <= white:
            look.white = 1.
        elif span - age <= white + climax.get("invert_s", 0.):
            look.inverse = int(climax.get("invert_mode", 1))

    elif kind == "silver_coda":
        # Poetic ring-out resolution: slow pull-back over frozen moonlit lake, reverse-scramble evaporation
        if seg.get("plate") or seg.get("footage_path"):
            set_plate(seg)
        look.letterbox = float(seg.get("letterbox_start", 0.0)) + (float(seg.get("letterbox_end", 0.11)) - float(seg.get("letterbox_start", 0.0))) * ease(phase)
        look.iris_vignette = 0.25 + 0.42 * ease(phase)
        look.gate_weave = 0.35
        look.split_prism = 0.26 * math.sin(phase * math.pi)
        # Keep tail gently illuminated (> luma 14, NEVER dead black < 10!)
        look.gain = 1.0 - 0.36 * ease(unit((phase - 0.52) / 0.48))
        total_chars = sum(not ch.isspace() for ch in seg["text"])
        order = random_ranks(total_chars, seg.get("seed", 9021))
        evap_start = float(seg.get("evap_start_s", seg["start_s"] + span * 0.35))
        evap_dur = float(seg.get("evap_dur_s", span * 0.50))
        evap_u = unit((t - evap_start) / max(.001, evap_dur))
        zoom = 1.10 - 0.14 * ease(phase)
        # Main closing title gently evaporating letter-by-letter into winter mist
        draw(seg, (.5, seg.get("y_rel", .49)), zoom=zoom, reveal=evap_u,
             style=seg.get("font_style", "serif_swash"), rank=order, count=total_chars,
             softness=1.25, opacity=1.0 - 0.25 * evap_u, reverse_reveal=True)
        # Whispered epilogue subtitle settling quietly below
        if seg.get("epilogue"):
            ep_start = float(seg.get("epilogue_start_s", seg["start_s"] + 0.55))
            if t >= ep_start:
                ep_dt = t - ep_start
                ep_fade = ease(ep_dt / 0.65) * (1.0 - 0.45 * ease(unit((phase - 0.72) / 0.28)))
                ep_item = {"text": seg["epilogue"], "swash_indices": [], "font_style": "sans_upper", "size_rel": 0.022}
                draw(ep_item, (.5, .62), zoom=1.0, reveal=ease(ep_dt / 0.75),
                     style="sans_upper", opacity=0.72 * ep_fade, tracking_extra=0.34)

    for layer in active:
        burn = layer.get("exit_burn")
        if burn and burn["start_s"] <= t < burn["end_s"]:
            peak = burn["peak_s"]
            ratio = (t - burn["start_s"]) / (peak - burn["start_s"]) if t <= peak else (burn["end_s"] - t) / (burn["end_s"] - peak)
            look.burn = ease(ratio)
            look.burn_dir = 1 if burn.get("direction") == "right_to_left" else -1
    return vertices, look
