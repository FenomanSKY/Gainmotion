"""[Modified by Gemini - 2026-12-06] Crisp orthographic 2D darkroom typography layout used exclusively during real-footage moments."""
import math

from plates import NAMES
from score import Look, ease, ease_out_cubic, unit
from typography import random_ranks


def add_word_2d(vertices, word, center, scale, reveal=1.0, rank=None, count=None,
                softness=0.70, opacity=1.0, reverse_reveal=False):
    if reveal <= 0.0 and not reverse_reveal:
        return
    if opacity <= 0.002:
        return
    cx, cy = center
    sx, sy = scale
    total = count or len(word.glyphs)
    for i, (box, uv, _) in enumerate(word.glyphs):
        k = rank[i] if rank is not None else i
        if reverse_reveal:
            alpha = 1.0 - min(1.0, max(0.0, (reveal * (total - 1 + softness) - k) / softness))
        else:
            alpha = min(1.0, max(0.0, (reveal * (total - 1 + softness) - k) / softness))
        alpha *= opacity
        if alpha <= 0.004:
            continue
        x0, y0, x1, y1 = cx + box[0] * sx, cy + box[1] * sy, cx + box[2] * sx, cy + box[3] * sy
        u0, v0, u1, v1 = uv
        vertices += (
            (x0, y0, u0, v0, alpha), (x1, y0, u1, v0, alpha), (x1, y1, u1, v1, alpha),
            (x0, y0, u0, v0, alpha), (x1, y1, u1, v1, alpha), (x0, y1, u0, v1, alpha),
        )


def evaluate_2d(cfg, types, t: float):
    """Evaluate flat 2D typography quads + 35mm darkroom Look when real footage/photography is active."""
    w, h = cfg["width"], cfg["height"]
    vertices, look = [], Look()
    active = [s for s in cfg["segments"] if s["start_s"] <= t < s["end_s"]]
    if not active:
        return vertices, look
    seg = active[-1]
    kind = seg["type"]
    age = t - seg["start_s"]
    span = max(1e-4, seg["end_s"] - seg["start_s"])
    phase = unit(age / span)

    look.warmth = float(seg.get("warmth", 0.0))
    look.iris_vignette = float(seg.get("iris_vignette", 0.0))
    look.gate_weave = float(seg.get("gate_weave", 0.0))

    def draw(item, pos=(0.5, 0.5), zoom=1.0, reveal=1.0, style="serif_swash", stretch=(1.0, 1.0),
             rank=None, count=None, opacity=1.0, tracking_extra=0.0, reverse_reveal=False, softness=0.70, max_w_frac=0.0):
        word = types.word(
            item["text"],
            tuple(item.get("swash_indices", [])),
            item.get("font_style", style),
            item.get("size_rel", 0.10),
            float(item.get("tracking_extra", tracking_extra)),
        )
        if max_w_frac > 0.0 and word.width > 1.0:
            max_px = max_w_frac * w
            eff_w = word.width * zoom * stretch[0]
            if eff_w > max_px:
                zoom *= max_px / eff_w
        xy = (pos[0] * w, pos[1] * h)
        add_word_2d(
            vertices, word, xy, (zoom * stretch[0], zoom * stretch[1]),
            reveal, rank, count, softness=softness, opacity=opacity, reverse_reveal=reverse_reveal,
        )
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
        look.plate_alpha = 1.0

    if kind in ("beat_flash", "whip_pan", "split_glide", "step_push"):
        key = "steps" if kind == "step_push" else "words"
        if seg.get("plate") or seg.get("footage_path"):
            set_plate(seg)
        for idx, item in enumerate(seg[key]):
            start, end = item["start_s"], item["end_s"]
            if not start <= t < end:
                continue
            dt = t - start
            u = unit(dt / max(1e-4, end - start))
            x, reveal, zoom = 0.5, 1.0, 1.0 + 0.045 * ease(u)
            if kind == "beat_flash":
                fw = item.get("flash_white_s", 0.0)
                look.white = float(dt < fw)
                look.inverse = int(fw <= dt < fw + item.get("invert_s", 0.0))
            elif kind == "split_glide":
                zoom *= 1.24
                reveal = unit(dt / max(0.001, item.get("reveal_dur_s", 0.22))) if idx == 0 else 1.0
                if dt < item.get("enter_invert_s", 0.0):
                    look.inverse, reveal = 1, 1.0
                entry = max(0.025, item.get("reveal_dur_s", 0.18))
                if idx:
                    x += 0.66 * (1.0 - ease(dt / entry))
                x += 0.12 * (1.0 - ease(dt / (entry * 2.15)))
                glide = item.get("glide_out_s", 0.0)
                if glide:
                    x -= 0.82 * ease(1.0 - (end - t) / glide) + 0.095 * ease(1.0 - (end - t) / (glide * 3.8))
                split = item.get("split_invert")
                if split and 0 <= t - split["start_s"] < split["dur_s"]:
                    first = t - split["start_s"] < split["dur_s"] / 3.0
                    look.inverse = 2 if first == (split["order"] == "left_then_right") else 3
            elif kind == "whip_pan":
                a = 1.0 - ease(dt / max(0.001, item.get("whip_in_s", 0.0)))
                b = 1.0 - ease((end - t) / max(0.001, item.get("whip_out_s", 0.0)))
                x += 1.12 * (a - b)
                zoom *= 1.11
                look.white = float(dt < item.get("flash_start_s", 0.0) or end - t <= item.get("flash_end_s", 0.0))
                look.wrap = 1 if item.get("wrap_tile", False) else 0
                look.blur = item.get("blur_px", 100.0) * (a + b) ** 0.66 * w / 1440.0
            elif kind == "step_push":
                snap = item.get("snap_blur_s", 0.0)
                blur = 1.0 - ease(dt / max(0.001, snap))
                zoom = 1.25 * (1.0 - 0.22 * blur) * (1.0 + (item.get("growth_end", 1.0) - 1.0) * ease(u))
                look.blur = blur * 0.025 * w
            offsets = (-1.0, 0.0, 1.0) if look.wrap == 1 else (0.0,)
            for offset in offsets:
                draw(item, (x + offset, 0.5), zoom, reveal, "sans_bold" if kind == "step_push" else "serif_swash", max_w_frac=0.88)

    elif kind == "stacked_waterfall":
        if seg.get("plate") or seg.get("footage_path"):
            set_plate(seg)
        z0 = seg.get("zoom_start", 0.86)
        z1 = seg.get("zoom_end", 1.32)
        z = z0 * (z1 / max(0.1, z0)) ** ease(phase)
        lines = seg["lines"]
        entered = [ease((t - l["reveal_start_s"]) / max(0.001, l.get("reveal_dur_s", 0.25))) for l in lines]
        anchor = sum(l.get("y_rel", 0.5) * e for l, e in zip(lines, entered)) / max(0.001, sum(entered))
        final_anchor = sum(l.get("y_rel", 0.5) for l in lines) / len(lines)
        for row, line in enumerate(lines):
            u = unit((t - line["reveal_start_s"]) / max(0.001, line.get("reveal_dur_s", 0.25)))
            y = 0.5 + (line.get("y_rel", 0.5) - 0.5 + final_anchor - anchor) * z
            x = 0.5 + line.get("x_offset_rel", 0.0) * z
            depth = row / max(1, len(lines) - 1)
            stretch = (1.02 + 0.11 * phase, 0.99 + phase * (depth - 0.46) * 0.65)
            draw(line, (x + 0.09 * (1.0 - ease(u)), y + 0.09 * (1.0 - ease(u))), z, u, stretch=stretch, max_w_frac=0.88)

    elif kind == "hero_flashback":
        hero = {
            "text": seg["hero_text"],
            "swash_indices": seg.get("hero_swash_indices", []),
            "font_style": seg.get("hero_font_style", "hero_sans_swash"),
            "size_rel": seg["hero_size_rel"],
        }
        draw(hero, pos=(0.5, 0.495), zoom=0.84 + 0.028 * ease(phase), reveal=ease(age / 0.36))
        for item in seg.get("satellites", []):
            style = item.get("style", "sans_upper")
            obj = types.word(item["text"], (), style, item["size_rel"])
            desired = item.get("width_rel", obj.width / w) * w
            sx = desired / max(1.0, obj.width)
            sx_pos = item["x_rel"] + desired / (2.0 * w) - 0.045 if style == "sans_justified" else item["x_rel"] - 0.026
            sy_pos = item["y_rel"] - 0.056 if style == "sans_upper" else item["y_rel"] + 0.032
            draw(
                item,
                (sx_pos, sy_pos),
                reveal=unit((t - item["reveal_start_s"]) / max(0.001, item["reveal_dur_s"])),
                style=style,
                stretch=(sx, 1.0),
            )
        for clip in seg.get("clips", []):
            if clip["start_s"] <= t < clip["end_s"]:
                set_plate(clip)
                look.white = float(look.age < clip.get("flash_s", 0.0))
        climax = seg.get("exit_climax", {})
        white = climax.get("white_s", 0.0)
        if span - age <= white:
            look.white = 1.0
        elif span - age <= white + climax.get("invert_s", 0.0):
            look.inverse = 1

    elif kind in ("eye_scramble", "scattered_finale"):
        if kind == "eye_scramble" or seg.get("plate") or seg.get("footage_path"):
            set_plate(seg)
        lines = [seg] if kind == "eye_scramble" else seg["lines"]
        counts = [sum(not ch.isspace() for ch in line["text"]) for line in lines]
        total = sum(counts)
        order = random_ranks(total, seg.get("seed", 0))
        u = unit((t - seg.get("scramble_start_s", seg["start_s"])) / max(0.001, seg.get("scramble_dur_s", 0.4)))
        offset = 0
        climax = seg.get("climax_invert")
        punch = 1.0 + 1.25 * ease((t - climax["start_s"] + 0.052) / 0.084) if climax else 1.0
        if climax:
            widest = max(
                types.word(l["text"], tuple(l.get("swash_indices", ())), l.get("font_style", "sans_bold"), l["size_rel"]).width
                for l in lines
            )
            punch = min(punch, 0.94 * w / max(1.0, widest))
        for line, n in zip(lines, counts):
            z = (1.32 + 0.05 * ease(phase)) if kind == "eye_scramble" else punch
            draw(
                line,
                (0.5, 0.5 + (line.get("y_rel", 0.5) - 0.5) * z),
                zoom=z,
                reveal=u,
                style="sans_bold",
                rank=order[offset:offset + n],
                count=total,
                max_w_frac=0.90,
            )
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
        look.breath = 1.0

    elif kind == "projector_roll":
        if seg.get("plate") or seg.get("footage_path"):
            set_plate(seg)
        direction = float(seg.get("direction", 1.0))
        look.gate_weave = float(seg.get("gate_weave", 0.35))
        for item in seg["words"]:
            start, end = item["start_s"], item["end_s"]
            if not start <= t < end:
                continue
            dt = t - start
            u = unit(dt / max(1e-4, end - start))
            rin = 1.0 - ease_out_cubic(dt / max(0.001, item.get("roll_in_s", 0.14)))
            rout = 1.0 - ease_out_cubic((end - t) / max(0.001, item.get("roll_out_s", 0.10)))
            y = 0.5 + direction * (-0.95 * rin + 0.95 * rout)
            zoom = (1.06 + 0.08 * ease(u)) * item.get("zoom_mul", 1.0)
            look.blur_y = item.get("blur_px", 124.0) * (rin + rout) ** 0.72 * h / 1080.0
            look.wrap = 2 if item.get("wrap_tile", False) else 0
            if item.get("plate") or item.get("footage_path"):
                set_plate(item)
            if dt < item.get("flash_s", 0.0):
                look.white = 0.85
            inv_mode = item.get("invert_mode", 0)
            if inv_mode and dt < item.get("invert_s", 0.04):
                look.inverse = int(inv_mode)
            y_offsets = (-1.0, 0.0, 1.0) if look.wrap == 2 else (0.0,)
            for oy in y_offsets:
                draw(item, (item.get("x_rel", 0.5), y + oy), zoom=zoom, reveal=1.0,
                     style=item.get("font_style", "serif_swash"), max_w_frac=0.88)

    elif kind == "darkroom_interlude":
        lb_start = float(seg.get("letterbox_start", 0.105))
        lb_end = float(seg.get("letterbox_end", 0.115))
        look.letterbox = lb_start + (lb_end - lb_start) * ease(phase)
        look.gate_weave = float(seg.get("gate_weave", 0.65))
        look.iris_vignette = float(seg.get("iris_vignette", 0.42))
        look.gain = float(seg.get("base_gain", 0.96)) + 0.04 * math.sin(2.0 * math.pi * float(seg.get("pulse_hz", 0.42)) * age)
        for clip in seg.get("clips", []):
            if clip["start_s"] <= t < clip["end_s"]:
                set_plate(clip)
                if clip.get("warmth") is not None:
                    look.warmth = float(clip["warmth"])
                cdur = max(1e-4, clip["end_s"] - clip["start_s"])
                fade_in = ease(look.age / max(0.001, clip.get("fade_in_s", 0.25)))
                fade_out = ease((cdur - look.age) / max(0.001, clip.get("fade_out_s", 0.25)))
                look.gain *= 0.42 + 0.58 * min(fade_in, fade_out)
        for cap in seg.get("captions", []):
            if cap["start_s"] <= t < cap["end_s"]:
                cdt = t - cap["start_s"]
                cspan = max(1e-4, cap["end_s"] - cap["start_s"])
                cu = unit(cdt / cspan)
                fade = min(ease(cdt / max(0.001, cap.get("fade_in_s", 0.45))),
                           ease((cspan - cdt) / max(0.001, cap.get("fade_out_s", 0.45))))
                draw(
                    cap,
                    (cap.get("x_rel", 0.5) + cap.get("drift_x", 0.0) * (cu - 0.5),
                     cap.get("y_rel", 0.5) + cap.get("drift_y", 0.0) * (cu - 0.5)),
                    zoom=1.0 + 0.04 * cu,
                    reveal=ease(cdt / max(0.001, cap.get("reveal_dur_s", 0.55))),
                    style=cap.get("font_style", "sans_upper"),
                    opacity=fade * float(cap.get("opacity", 0.88)),
                    tracking_extra=float(cap.get("tracking_extra", 0.26)),
                )

    elif kind == "duet_echo":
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
        for line in seg["lines"]:
            start, end = line["start_s"], line["end_s"]
            if not start <= t < end:
                continue
            dt = t - start
            lu = unit(dt / max(1e-4, end - start))
            fade_out = ease((end - t) / max(0.001, line.get("fade_out_s", 0.22)))
            rev = ease_out_cubic(dt / max(0.001, line.get("reveal_dur_s", 0.34)))
            x0, y0 = float(line.get("x_rel", 0.50)), float(line.get("y_rel", 0.50))
            dx = float(line.get("drift_x", 0.03)) * (lu - 0.5)
            echo_op = float(line.get("echo_opacity", 0.16)) * fade_out * ease(dt / 0.45)
            if echo_op > 0.01:
                draw(line, (x0 - 0.025, y0 - 0.018), zoom=1.20 + 0.05 * lu, reveal=1.0,
                     style=line.get("font_style", "serif_swash"), opacity=echo_op, max_w_frac=0.92)
            draw(line, (x0 + dx, y0), zoom=1.0 + 0.06 * ease(lu), reveal=rev,
                 style=line.get("font_style", "serif_swash"), opacity=fade_out, max_w_frac=0.84)
            if line.get("sub_text"):
                sub_start = float(line.get("sub_start_s", start + 0.35))
                if t >= sub_start:
                    sub_item = {"text": line["sub_text"], "swash_indices": line.get("sub_swash_indices", []),
                                "font_style": line.get("sub_style", "sans_upper"),
                                "size_rel": line.get("sub_size_rel", 0.028)}
                    draw(sub_item, (x0 - dx * 0.5, y0 + float(line.get("sub_dy", 0.115))),
                         zoom=1.02 + 0.03 * lu, reveal=ease((t - sub_start) / 0.28),
                         style=sub_item["font_style"], opacity=0.86 * fade_out,
                         tracking_extra=float(line.get("sub_tracking", 0.24)), max_w_frac=0.82)

    elif kind == "crescendo_strobe":
        for beat in seg["beats"]:
            start, end = beat["start_s"], beat["end_s"]
            if not start <= t < end:
                continue
            dt = t - start
            bu = unit(dt / max(1e-4, end - start))
            if beat.get("plate") or beat.get("footage_path"):
                set_plate(beat)
            if beat.get("warmth") is not None:
                look.warmth = float(beat["warmth"])
            fw = beat.get("flash_white_s", 0.0)
            if dt < fw:
                look.white = 1.0
            if fw <= dt < fw + beat.get("invert_s", 0.0):
                look.inverse = int(beat.get("invert_mode", 1))
            mid_inv = beat.get("mid_invert")
            if mid_inv and 0 <= t - mid_inv["start_s"] < mid_inv["dur_s"]:
                look.inverse = int(mid_inv.get("mode", 2))
            zoom = float(beat.get("zoom_start", 1.20)) + (float(beat.get("zoom_end", 1.04)) - float(beat.get("zoom_start", 1.20))) * ease_out_cubic(bu)
            if beat.get("text"):
                draw(beat, (beat.get("x_rel", 0.5), beat.get("y_rel", 0.5)), zoom=zoom,
                     reveal=1.0 if beat.get("instant", True) else ease(dt / max(0.001, beat.get("reveal_dur_s", 0.16))),
                     style=beat.get("font_style", "serif_swash"), max_w_frac=0.86)

    elif kind == "editorial_spread":
        if seg.get("plate") or seg.get("footage_path"):
            set_plate(seg)
        for clip in seg.get("clips", []):
            if clip["start_s"] <= t < clip["end_s"]:
                set_plate(clip)
                if clip.get("warmth") is not None:
                    look.warmth = float(clip["warmth"])
                if look.age < clip.get("flash_s", 0.0):
                    look.white = 1.0
        for rib in seg.get("ribbons", []):
            if rib.get("start_s", seg["start_s"]) <= t < rib.get("end_s", seg["end_s"]):
                rdt = t - rib.get("start_s", seg["start_s"])
                rspan = max(1e-4, rib.get("end_s", seg["end_s"]) - rib.get("start_s", seg["start_s"]))
                ru = unit(rdt / rspan)
                rfade = min(ease(rdt / 0.22), ease((rspan - rdt) / 0.22))
                draw(rib, (rib.get("x_rel", 0.5) + float(rib.get("slide_dx", 0.12)) * (ru - 0.5), rib.get("y_rel", 0.22)),
                     zoom=1.0, reveal=ease(rdt / max(0.001, rib.get("reveal_dur_s", 0.28))),
                     style=rib.get("font_style", "sans_upper"), opacity=rfade * float(rib.get("opacity", 0.80)),
                     tracking_extra=float(rib.get("tracking_extra", 0.28)))
        hero = {"text": seg["hero_text"], "swash_indices": seg.get("hero_swash_indices", []),
                "font_style": seg.get("hero_font_style", "hero_sans_swash"), "size_rel": seg["hero_size_rel"]}
        hz0, hz1 = float(seg.get("hero_zoom_start", 0.88)), float(seg.get("hero_zoom_end", 1.06))
        draw(hero, pos=(seg.get("hero_x_rel", 0.5), seg.get("hero_y_rel", 0.50)),
             zoom=hz0 + (hz1 - hz0) * ease(phase), reveal=ease(age / max(0.001, seg.get("hero_reveal_s", 0.34))))
        for inv in seg.get("inversions", []):
            if 0 <= t - inv["start_s"] < inv["dur_s"]:
                look.inverse = int(inv.get("mode", 6))

    elif kind == "silver_coda":
        if seg.get("plate") or seg.get("footage_path"):
            set_plate(seg)
        look.letterbox = float(seg.get("letterbox_start", 0.0)) + (float(seg.get("letterbox_end", 0.115)) - float(seg.get("letterbox_start", 0.0))) * ease(phase)
        look.iris_vignette = 0.25 + 0.42 * ease(phase)
        look.gate_weave = 0.35
        look.split_prism = 0.24 * math.sin(phase * math.pi)
        look.gain = 1.0 - 0.36 * ease(unit((phase - 0.52) / 0.48))
        total_chars = sum(not ch.isspace() for ch in seg["text"])
        order = random_ranks(total_chars, seg.get("seed", 9021))
        evap_start = float(seg.get("evap_start_s", seg["start_s"] + span * 0.35))
        evap_dur = float(seg.get("evap_dur_s", span * 0.50))
        evap_u = unit((t - evap_start) / max(0.001, evap_dur))
        zoom = 1.08 - 0.12 * ease(phase)
        draw(seg, (0.5, seg.get("y_rel", 0.46)), zoom=zoom, reveal=evap_u,
             style=seg.get("font_style", "serif_swash"), rank=order, count=total_chars,
             softness=1.25, opacity=1.0 - 0.25 * evap_u, reverse_reveal=True)
        if seg.get("epilogue"):
            ep_start = float(seg.get("epilogue_start_s", seg["start_s"] + 0.55))
            if t >= ep_start:
                ep_dt = t - ep_start
                ep_fade = ease(ep_dt / 0.65) * (1.0 - 0.45 * ease(unit((phase - 0.72) / 0.28)))
                ep_item = {"text": seg["epilogue"], "swash_indices": [], "font_style": "sans_upper", "size_rel": 0.022}
                draw(ep_item, (0.5, 0.62), zoom=1.0, reveal=ease(ep_dt / 0.75),
                     style="sans_upper", opacity=0.74 * ep_fade, tracking_extra=0.34)

    elif kind == "editorial_2d_print":
        # Strictly flat 2D negative-space print typography on real cinema footage / photography
        if seg.get("plate") or seg.get("footage_path"):
            set_plate(seg)
        lb0 = float(seg.get("letterbox_start", 0.0))
        lb1 = float(seg.get("letterbox_end", 0.0))
        look.letterbox = lb0 + (lb1 - lb0) * ease(phase)
        look.iris_vignette = float(seg.get("iris_vignette", 0.14))
        look.gate_weave = float(seg.get("gate_weave", 0.24))
        for fl in seg.get("flashes", []):
            if 0.0 <= t - float(fl["t"]) < float(fl.get("dur_s", 0.034)):
                look.white = float(fl.get("strength", 1.0))
        if seg.get("tail_dim", 0.0) > 0.0:
            look.gain = 1.0 - float(seg["tail_dim"]) * ease(unit((phase - 0.58) / 0.42))
        for item in seg.get("lines", []):
            ls = float(item.get("start_s", seg["start_s"]))
            le = float(item.get("end_s", seg["end_s"]))
            if not ls <= t < le:
                continue
            dt = t - ls
            a_in = ease(dt / max(0.001, float(item.get("fade_in_s", 0.14))))
            f_out = float(item.get("fade_out_s", 0.14))
            a_out = ease((le - t) / f_out) if f_out > 0.005 else 1.0
            opacity = float(item.get("opacity", 1.0)) * min(a_in, a_out)
            if opacity <= 0.004:
                continue
            style = item.get("font_style", "serif_swash")
            tr = float(item.get("tracking_extra", 0.0))
            word = types.word(item["text"], tuple(item.get("swash_indices", [])), style, item.get("size_rel", 0.06), tr)
            if not word.glyphs:
                continue
            zoom = float(item.get("zoom", 1.0))
            max_w_frac = float(item.get("max_w_frac", 0.48))
            if max_w_frac > 0.0 and word.width * zoom > max_w_frac * w:
                zoom *= (max_w_frac * w) / max(1.0, word.width * zoom)
            align = item.get("align", "left")
            x_px = float(item.get("x_rel", 0.09)) * w
            if align == "left":
                cx = x_px + 0.5 * word.width * zoom
            elif align == "right":
                cx = x_px - 0.5 * word.width * zoom
            else:
                cx = x_px
            slide_px = float(item.get("slide_y_px", 14.0)) * (1.0 - ease_out_cubic(unit(dt / max(0.04, float(item.get("slide_dur_s", 0.28))))))
            cy = float(item.get("y_rel", 0.75)) * h + slide_px
            if item.get("evap_start_s") is not None:
                n_ch = len(word.glyphs)
                order = random_ranks(n_ch, int(item.get("seed", 9021)))
                ev_u = unit((t - float(item["evap_start_s"])) / max(0.001, float(item.get("evap_dur_s", 1.4))))
                add_word_2d(
                    vertices, word, (cx, cy), (zoom, zoom),
                    reveal=ev_u, rank=order, count=n_ch, softness=1.25,
                    opacity=opacity * (1.0 - 0.25 * ev_u), reverse_reveal=True,
                )
            else:
                rev = unit(dt / max(0.001, float(item.get("reveal_dur_s", 0.22))))
                add_word_2d(
                    vertices, word, (cx, cy), (zoom, zoom),
                    reveal=rev, softness=0.65, opacity=opacity,
                )

    for layer in cfg["segments"]:
        burn = layer.get("exit_burn")
        if burn and burn["start_s"] <= t < burn["end_s"]:
            peak = burn["peak_s"]
            ratio = (t - burn["start_s"]) / max(1e-4, peak - burn["start_s"]) if t <= peak else (burn["end_s"] - t) / max(1e-4, burn["end_s"] - peak)
            look.burn = max(look.burn, ease(ratio))
            look.burn_dir = 1 if burn.get("direction") == "right_to_left" else -1
    return vertices, look
