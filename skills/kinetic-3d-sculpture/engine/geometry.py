# [Modified by Gemini - 2026-12-04] Gainmotion Skill #06 (kinetic-3d-sculpture) — SDF Glyph Atlas, Extruded 3D Contour Walls & Anticipation Wave Reveal
"""Glyph signed distance fields, extruded triangular contour walls, and word-synced reveal timings."""
import math

import cv2
import numpy as np
from PIL import Image, ImageDraw

from scene import rgb


CELL = 320
PAD = 24
QUAD = [0, 1, 2, 0, 2, 3]


def build_glyphs(scene):
    font = scene.font
    chars = sorted({ch for p in scene.planes for ch in p.text if not ch.isspace()})
    textures, glyphs = [], {}
    for index, ch in enumerate(chars):
        l, t, r, b = font.getbbox(ch, anchor="ls")
        width, height = r - l + 2 * PAD, b - t + 2 * PAD
        if max(width, height) > CELL:
            raise ValueError(f"Glyph {ch!r} exceeds the atlas cell")
        im = Image.new("L", (CELL, CELL))
        ImageDraw.Draw(im).text((PAD - l, PAD - t), ch, font=font, anchor="ls", fill=255)
        alpha = np.asarray(im)
        mask = (alpha >= 128).astype("uint8")
        sdf = cv2.distanceTransform(mask, cv2.DIST_L2, 5) - cv2.distanceTransform(1 - mask, cv2.DIST_L2, 5)
        sdf += (alpha.astype("f4") / 255.0 - 0.5) * 0.7
        textures.append(np.uint8(np.clip(128 + 4 * sdf, 0, 255)))
        contours, _ = cv2.findContours(mask, cv2.RETR_LIST, cv2.CHAIN_APPROX_SIMPLE)
        rings = [cv2.approxPolyDP(c, 0.68, True).reshape(-1, 2).astype(float) for c in contours if len(c) >= 3]
        glyphs[ch] = (index, l - PAD, t - PAD, width, height, rings)
    return np.stack(textures), glyphs


def reveal_times(p):
    words = p.text.split()
    times = p.data.get("words")
    if not times:
        weights = np.cumsum([0] + [len(w) + 1 for w in words])
        edges = p.data["start"] + weights / weights[-1] * (p.data["end"] - p.data["start"])
        times = [dict(start=s, end=e) for s, e in zip(edges, edges[1:])]
    if len(times) != len(words):
        raise ValueError(f"word timing count does not match {p.text!r}")
    result = []
    for word_index, (word, stamp) in enumerate(zip(words, times)):
        span = stamp["end"] - stamp["start"]
        if span <= 0:
            raise ValueError(f"Invalid word duration in {p.text!r}")
        # Start the wave 80-160 ms ahead on the incoming camera swing and stretch
        # letter completion across the vocal span so no dead gap forms.
        lead = min(0.16, max(0.08, 0.07 + 0.13 * span))
        first = stamp["start"] - lead
        finish = stamp["start"] + 0.92 * span
        if word_index == len(words) - 1:
            phrase_finish = p.data["start"] + 0.95 * (p.data["end"] - p.data["start"])
            finish = max(stamp["start"] + 0.72 * span, min(finish, phrase_finish))
        spread = min(0.84 * span, max(0.72 * span, finish - first - 0.44))
        rise = min(0.44, finish - first - spread) if len(word) > 1 else finish - first
        for i in range(len(word)):
            result.append((first + spread * i / max(len(word) - 1, 1), rise))
    return result


def build_text(scene, glyphs):
    mesh, ends, starts = [], [], []
    ink_bounds, ink_timing = [], []
    for p in scene.planes:
        faces, walls = [], []
        role = p.data.get("role", "primary")
        color = rgb(scene.cfg["theme"].get(role, role))
        onset = reveal_times(p)
        starts.append(min(t for t, _ in onset))
        bbox = scene.font.getbbox(p.text, anchor="ls")
        base = (bbox[1] + bbox[3]) * 0.5 / scene.font.size * p.em
        ratio = p.em / scene.font.size
        prefix = ""
        glyph_index = 0
        for ch in p.text:
            prefix += ch
            if ch.isspace():
                continue
            left = (scene.font.getlength(prefix) - scene.font.getlength(ch)) * ratio - p.width / 2
            layer, l, t, width, height, rings = glyphs[ch]
            cx, cy = l + width / 2, t + height / 2
            uv = np.array([[0, 0], [width / CELL, 0], [width / CELL, height / CELL], [0, height / CELL]])
            coords = np.array([[-width, height], [width, height], [width, -height], [-width, -height]]) * 0.5
            start, dur = onset[glyph_index]
            glyph_index += 1
            for row in range(p.rows):
                offset = row - (p.rows - 1) / 2
                local = [left + ratio * cx, base - ratio * cy + offset * 0.88 * p.em, offset * 0.11 * p.em]
                pivot = p.center + p.axes @ local
                half_ink = np.array([max(0, width / 2 - PAD), max(0, height / 2 - PAD)]) * ratio
                corners = np.array([[-1, -1], [-1, 1], [1, -1], [1, 1]]) * half_ink
                ink_bounds.append(pivot + corners @ p.axes[:, :2].T)
                ink_timing.append([start + row * 0.015, dur, p.data["end"]])

                def vertex(x, y, z, u, v, material):
                    delta = p.axes @ [x * ratio, y * ratio, z * p.em]
                    return [
                        *pivot,
                        *delta,
                        *p.axes[:, 2],
                        u,
                        v,
                        layer,
                        start + row * 0.015,
                        dur,
                        p.em,
                        p.data["end"],
                        *material,
                    ]

                for z, shade in [(-0.044, 0.91), (0.0, 1.0)]:
                    quad = [vertex(x, y, z, u, v, color * shade) for (x, y), (u, v) in zip(coords, uv)]
                    faces.extend(quad[n] for n in QUAD)
                for ring in rings:
                    for a, b in zip(ring, np.roll(ring, -1, axis=0)):
                        dx, dy = b - a
                        light = (dy - 0.45 * dx) / max(1.0, math.hypot(dx, dy))
                        shade = 0.53 + 0.13 * light
                        quad = [
                            vertex(point[0] - width / 2, height / 2 - point[1], z, -1, -1, color * shade)
                            for point, z in [(a, 0.0), (b, 0.0), (b, -0.044), (a, -0.044)]
                        ]
                        walls.extend(quad[n] for n in QUAD)
        mesh.extend(walls)
        mesh.extend(faces)
        ends.append(len(mesh))
    records = np.ascontiguousarray(mesh, dtype="f4")
    unique, indices = np.unique(
        records.view(np.dtype((np.void, records.strides[0]))).ravel(),
        return_inverse=True,
    )
    starts = np.minimum.accumulate(starts[::-1])[::-1]
    scene.frame_ink(np.asarray(ink_bounds), np.asarray(ink_timing))
    return unique.tobytes(), indices.astype("u4").tobytes(), ends, starts


def build_dust(scene):
    rng = np.random.default_rng(scene.cfg.get("seed", 730))
    count = scene.cfg.get("particle_count", 234)
    colors = [rgb(c) for c in scene.cfg["theme"]["dust"]]
    particles = []
    for i in range(count):
        point = rng.uniform(-7.5, 7.5, 3)
        orb = i % 7 == 0
        radius = rng.uniform(0.22, 0.59) if orb else rng.uniform(0.040, 0.18)
        color = colors[(i % 2 - 2) if orb and len(colors) >= 2 else i % min(4, len(colors))]
        particles.append([*point, radius, *color, rng.uniform(0.28, 0.63) if orb else rng.uniform(0.5, 1.0), orb])
    return np.array(particles, dtype="f4")
