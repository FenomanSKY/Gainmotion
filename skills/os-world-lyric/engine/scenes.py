# [Modified by Gemini - 2026-12-03] 10-scene interactive 3D OS choreography for Gainmotion Skill #04 (os-world-lyric)
"""Choreography of the ten interactive OS surfaces. Song copy and cue indices come from JSON."""
import math
import random
import sys
from pathlib import Path

_ENGINE_DIR = Path(__file__).resolve().parent
if str(_ENGINE_DIR) not in sys.path:
    sys.path.insert(0, str(_ENGINE_DIR))

from art import font, GOLD, PAPER, ROSE, MUTED
from compositor import clip, ease, mix, ramp


def width(txt, size, face):
    return font(face, size).getlength(txt)


def slice_words(lines, row):
    return lines[row[0]]["words"][row[1]:row[2]]


def typing(word, t):
    if t < word["start"]:
        return 0.0
    n = len(word["word"])
    # Make the leading consonant visible on its cue. Long vowels get a reading hold.
    p = clip((t - word["start"]) / max(0.03, (word["end"] - word["start"]) * 0.71))
    return min(n, 1 + int(p * n)) / max(n, 1)


class Scene:
    def __init__(self, c, s, song, i):
        self.c, self.s, self.song, self.i = c, s, song, i
        self.lines = song["lyrics"]
        self.prefix = str(i) + "/"
        self.a, self.b = s["start"], s["end"]
        rand = random.Random(song["seed"] + i * 71)
        self.particles = [(rand.random(), rand.random(), rand.random(), rand.random()) for _ in range(42)]

    def draw(self, k, *args, **kw):
        self.c.draw(self.prefix + k, *args, **kw)

    def row(self, words, x, y, size, face, t, color=PAPER, other=None, maxw=850, mode="type", z=40, center=False):
        total = width(" ".join(w["word"] for w in words), size, face)
        size = max(9, int(size * min(1, maxw / max(1, total))))
        total = width(" ".join(w["word"] for w in words), size, face)
        if center:
            x -= total / 2
        right = x
        for w in words:
            word = w["word"]
            advance = width(word, size, face)
            frac = typing(w, t)
            if other:
                self.c.text(word, x, y, size, face, other, z)
            if frac:
                ink = color
                if mode == "karaoke" and t >= w["end"]:
                    ink = PAPER
                real_frac = len(word) if frac >= 1 else round(frac * len(word))
                shown = word[:real_frac] if mode == "type" else word
                self.c.text(shown, x, y, size, face, ink, z)
                right = x + (width(shown, size, face) if shown else 0)
            x += advance + width(" ", size, face)
        return right

    def image(self, key, x, y, w, h=None, **kw):
        self.c.draw(key, x, y, w, h, **kw)

    def sparkle(self, x, y, sz, t, z=32):
        self.image("spark", x - sz * 0.5, y - sz * 0.5, sz, z=z, rot=0.08 * math.sin(t), opacity=0.69 + 0.29 * math.sin(t * 2 + x))

    def stars(self, t, count=20):
        for i, (a, b, d, f) in enumerate(self.particles[:count]):
            xx = (a * 1190 + 23 * math.sin(t * 0.23 + f * 6)) - 40
            yy = (b * 1150 - 9 * t * (0.4 + d)) % 1140 - 30
            sz = 4 + 11 * d
            self.sparkle(xx, yy, sz, t + f * 4, 20 + 100 * d)

    def panel(self, x, y, w, z=0, key="panel"):
        h = self.c.assets[self.prefix + key][2] / self.c.assets[self.prefix + key][1] * w
        self.image("shadow", x - w * 0.12, y + h * 0.12, w * 1.25, h * 1.12, z=z - 7, opacity=0.87)
        self.draw(key, x, y, w, z=z)

    def match(self, x, y, z=0, opacity=1):
        self.image("aura", x - 43, y - 43, 171, z=z, opacity=0.70 * opacity)
        self.image("starbutton", x, y, 86, z=z, opacity=opacity)

    def code_progress(self, t):
        s = self.s
        anchors = [w["start"] for w in self.lines[s["line"]]["words"]] + [self.lines[s["line"]]["end"]]
        start = min(self.a, anchors[0])
        if t < start:
            return 0, 0
        for j, r in enumerate(s["code"]):
            a, b = r["beats"]
            ta = anchors[a] if a < len(anchors) else anchors[-1]
            tb = anchors[b] if b < len(anchors) else self.b - 0.13
            if t < tb or j == len(s["code"]) - 1:
                count = sum(len(token[0]) for token in r["tokens"])
                return j, int(count * clip((t - ta) / max(0.01, tb - ta)))
        return len(s["code"]) - 1, 1000

    def camera(self, t, offset, enter, match=False):
        s = self.s
        dur = self.b - self.a
        q = clip((t - self.a) / dur)
        name = s["type"]
        # Three overlapping camera arcs engage around 72% of the preceding arc.
        A = ramp(q, -0.22, 0.42)
        B = ramp(q, 0.24, 0.76)
        C = ramp(q, 0.61, 1.17)
        x = 536 + 23 * A - 19 * B + 14 * C + 11 * math.sin(t * 0.83)
        y = 538 - 25 * A + 22 * B - 11 * C + 9 * math.cos(t * 0.74)
        zoom = 0.93 + 0.068 * A + 0.036 * B - 0.042 * C + 0.013 * math.sin(t * 0.91)
        roll = -0.032 + 0.044 * math.sin(t * 0.39 + self.i)
        yaw = 0.10 * math.sin(t * 0.41 + 0.8 * self.i)
        pitch = 0.072 * math.cos(t * 0.51 + self.i)
        if name == "vscode_3d":
            wds = self.lines[s["line"]]["words"]
            follow = sum(ramp(t, w["start"] - 0.23, w["end"] + 0.18) for w in wds) / len(wds)
            # Track continuous caret targets across line returns; glyph visibility is discrete.
            beats = [w["start"] for w in wds] + [wds[-1]["end"], self.b]
            caret = baseline = 0.0
            for i, line in enumerate(s["code"]):
                a, b = line["beats"]
                ta, tb = beats[a], beats[b]
                span = sum(len(piece) for piece, _ in line["tokens"])
                caret += span * ramp(t, ta - 0.12, tb + 0.15) * (1 - ramp(t, tb - 0.13, tb + 0.32))
                if i:
                    baseline += ramp(t, ta - 0.16, ta + 0.35)
            x += -25 + 1.25 * caret + 12 * math.sin(follow * math.pi * 3)
            y += -44 + 21 * baseline
            zoom -= 0.032
            roll -= 0.024
            yaw -= 0.045
        if name == "imessage_chat":
            words = slice_words(self.lines, s["groups"][1])
            pan = ramp(t, words[0]["start"] - 0.28, words[0]["start"] + 0.28)
            x += -93 + 178 * pan
            y += -47 + 104 * pan
            zoom += 0.066
            roll += 0.031
        if name == "pages_document":
            x += -23 + 40 * B
            y += -39 + 99 * (0.55 * B + 0.45 * C)
            zoom += 0.034
        if name == "apple_notes":
            y -= 35 - 63 * B
            zoom += 0.05
        if name == "vinyl_player":
            x += -23 + 36 * B
            roll -= 0.018
            zoom -= 0.045
        if name == "symbolic_poster":
            zoom += 0.09 - 0.11 * B
            y += -27 + 42 * C
        if name == "lock_screen_outro":
            zoom += 0.07 - 0.10 * B
            y -= 21 - 38 * C
        if name in {"calendar_card", "control_center_bento"} and match:
            if name == "calendar_card":
                f = ramp(t, self.b - 1.07, self.b - 0.055)
                tx, ty = 832, 568
            else:
                f = 1 - ramp(t, self.a + 0.055, self.a + 0.99)
                tx, ty = 233, 357
            x = mix(x, tx, f)
            y = mix(y, ty, f)
            zoom = mix(zoom, 3.75, f)
            roll *= 1 - f
            yaw *= 1 - f
            pitch *= 1 - f
        dx, dy = offset
        yaw += 0.68 * dx / 1080
        pitch -= 0.5 * dy / 1080
        return (x, y, zoom, roll + dx * 0.00016, yaw, pitch, dx, dy)

    def paint(self, t, offset=(0, 0), enter=False, match=False):
        c = self.c
        c.camera((540, 540, 1, 0, 0, 0, 0, 0))
        # Cover arbitrary aspect ratios with a continuous material.
        wide = max(1, c.w / c.h)
        tall = max(1, c.h / c.w)
        bw = 1390 * wide
        bh = 1390 * tall
        self.draw("bg", 540 - bw / 2 + 12 * math.sin(0.37 * t), 540 - bh / 2 + 14 * math.cos(0.27 * t), bw, bh)
        if self.s["type"] in {"title_card", "symbolic_poster", "lock_screen_outro"}:
            self.stars(t)
        c.camera(self.camera(t, offset, enter, match))
        getattr(self, self.s["type"])(t)

    def title_card(self, t):
        c = self.c
        s = self.s
        p = clip((t - self.a) / (self.b - self.a))
        zoom = 1 + 0.045 * ease(p)
        self.image("orbit", 75, 173, 930, 468, z=-32, rot=-0.27)
        self.image("aura", 174, 15, 740, 650, z=-25, opacity=0.54)
        self.image("shadow", 254, 133, 622, 579, z=0)
        self.image("cover", 540 - 205 * zoom, 99, 410 * zoom, z=24, rot=-0.021 + 0.016 * p)
        self.sparkle(325 + 403 * p, 131 + 218 * p, 83, t, 46)
        c.text(self.song["title"].upper(), 540, 553, 135, "bold", PAPER, z=28, center=True, maxw=920)
        c.rect(124, 762, 188, 2, GOLD, 10)
        c.rect(769, 762, 187, 2, GOLD, 10)
        c.text(self.song["artist"].upper(), 540, 738, 32, "caps", GOLD, z=18, center=True, maxw=420)
        c.text(s["edition"], 540, 824, 28, "italic", "#ddbaaa", z=18, center=True, maxw=760)

    def vscode_3d(self, t):
        c = self.c
        s = self.s
        x, y = 55, 216
        self.panel(x, y, 970)
        idx, n = self.code_progress(t)
        palette = {
            "keyword": "#569CD6",
            "function": "#DCDCAA",
            "type": "#4EC9B0",
            "string": "#CE9178",
            "control": "#C586C0",
            "accent": "#F44747",
            "plain": "#D4D4D4",
        }
        for i, r in enumerate(s["code"]):
            if i > idx:
                break
            pos = x + 99
            yy = y + 153 + i * 59
            count = n if i == idx else 100000
            for value, kind in r["tokens"]:
                piece = value[:max(0, count)]
                if piece:
                    c.text(piece, pos, yy, 32, "monob", palette[kind], z=3)
                pos += width(piece, 32, "monob")
                count -= len(value)
            if i == idx:
                c.rect(pos + 6, yy + 11, 3, 37, "#fff4d9", z=4, opacity=0.8 + 0.18 * math.cos(t * 9))
        self.row(self.lines[s["line"]]["words"], x + 46, y + 504, 28, "mono", t, "#ffcf9a", z=4)
        self.sparkle(x + 918, y + 35, 15, t, 8)

    def imessage_chat(self, t):
        s = self.s
        c = self.c
        self.panel(130, 146, 820)
        for i, (group, base_x, yy) in enumerate(zip(s["groups"], [176, 373], [412, 575])):
            words = slice_words(self.lines, group)
            beg = words[0]["start"]
            p = ramp(t, beg - 0.32, beg + 0.15)
            if not i and t < beg:
                for j in range(3):
                    self.image("round", 211 + j * 23, yy + 46 + 4 * math.sin(t * 6 + j), 10, z=13, opacity=0.65 * (1 - p))
            if p <= 0:
                continue
            xx = base_x + (-1 if i == 0 else 1) * 85 * (1 - p)
            y = yy + 20 * (1 - p)
            self.draw("outgoing" if i else "incoming", xx, y, 521, 110, z=12, opacity=p)
            self.row(words, xx + (24 if i else 39), y + 18, 43, "bold", t, "#342127" if i else PAPER, maxw=440, z=13)
            if i:
                c.text(s["receipt"], xx + 372, y + 119, 18, "ui", MUTED, z=15, opacity=ramp(t, beg + 0.3, beg + 0.8))

    def pages_document(self, t):
        s = self.s
        c = self.c
        self.panel(82, 104, 916)
        for j, g in enumerate(s["groups"]):
            words = slice_words(self.lines, g)
            yy = 315 + j * 101
            italic = j in s["emphasis"]
            end = self.row(words, 150, yy, 59, "italic" if italic else "serif", t, "#9c5552" if italic else "#493437", maxw=766, z=5)
            if italic and end > 153:
                c.rect(153, yy + 72, end - 153, 2, "#b16c5b", z=6)
        for i, (a, b, dep, f) in enumerate(self.particles[:22]):
            u = t - self.a
            yy = (b * 1320 + u * (54 + 56 * dep)) % 1320 - 120
            xx = a * 1200 - 85 + 41 * math.sin(u * 0.73 + f * 10) + 18 * u
            sz = 13 + 29 * dep
            if i % 4 == 0:
                self.sparkle(xx, yy, sz * 0.68, t + f, 49 + dep * 110)
            else:
                self.image("petal", xx, yy, sz * (0.38 + 0.62 * abs(math.cos(u * 0.9 + f * 6))), sz, z=48 + dep * 110, rot=u * 0.78 + f * 12, opacity=0.77)

    def apple_notes(self, t):
        s = self.s
        c = self.c
        self.panel(159, 106, 762)
        for j, g in enumerate(s["groups"]):
            words = slice_words(self.lines, g)
            yy = 360 + j * 103
            if t < words[0]["start"] and j:
                continue
            end = self.row(words, 214, yy, 69, "bold", t, PAPER, maxw=660, z=9)
            nxt = slice_words(self.lines, s["groups"][j + 1])[0]["start"] if j + 1 < len(s["groups"]) else self.b + 1
            if t < nxt:
                c.rect(end + 6, yy + 17, 4, 72, GOLD, z=10, opacity=0.77 + 0.23 * math.sin(t * 9))
        c.text(s["signature"], 221, 708, 27, "italic", "#d7ae82", z=8, opacity=ramp(t, self.a + 1, self.a + 1.8))

    def vinyl_player(self, t):
        s = self.s
        c = self.c
        self.panel(56, 182, 440)
        self.image("disc", 88, 257, 377, z=12, rot=(t - self.a) * 0.77)
        c.text(s["lyrics_label"], 558, 266, 24, "caps", GOLD, z=17)
        c.rect(560, 324, 412, 2, "#a77b6d", z=12)
        idx = s["line"]
        if idx:
            c.text(self.lines[idx - 1]["text"], 557, 353, 27, "ui", MUTED, z=17, maxw=420)
        for j, g in enumerate(s["groups"]):
            self.row(slice_words(self.lines, g), 552, 435 + j * 72, 55, "bold", t, GOLD, "#927578", maxw=455, mode="karaoke", z=17)
        if idx + 1 < len(self.lines):
            c.text(self.lines[idx + 1]["text"], 557, 685, 26, "ui", MUTED, z=17, maxw=428)
        for j in range(40):
            v = self.song["amplitude"](t - 0.009 * (39 - j))
            h = 5 + (14 + 31 * (0.5 + 0.5 * math.sin(j * 0.75 + t * 5))) * v
            c.rect(88 + j * 9.5, 781 - h, 5.5, h, "#ffc393", z=10)
        progress = clip(t / self.song["duration"])
        c.rect(87, 806, 378 * progress, 3, GOLD, z=9)
        c.text(f"{int(t) // 60}:{int(t) % 60:02}", 86, 815, 16, "mono", MUTED, z=8)
        c.text(self.song["artist"], 555, 757, 20, "caps", "#c9a99b", z=12)

    def calendar_card(self, t):
        s = self.s
        c = self.c
        self.panel(40, 123, 1000)
        p = ramp(t, self.a - 0.08, self.a + 0.84)
        yy = 454 + (1 - p) * 188
        self.panel(177, yy, 728, z=0, key="event")
        self.image("sitterDark", 650, yy - 85, 120, z=0)
        line = s["line"]
        if "next_line" in s and t >= self.lines[s["next_line"]]["start"]:
            line = s["next_line"]
        words = self.lines[line]["words"]
        self.row(words, 218, yy + 157, 23, "ui", t, "#845049", maxw=578, z=1)
        # Anchor and star diameter are shared with the first control tile.
        v = ramp(t, self.b - 1.85, self.b - 1.12)
        if v:
            self.match(789, 525, 0, v)

    def control_center_bento(self, t):
        s = self.s
        c = self.c
        self.panel(119, 248, 411, key="main")
        self.panel(119, 595, 411, key="focus")
        self.panel(119, 761, 411, key="lower")
        self.panel(554, 248, 393, key="now")
        self.match(190, 314, 0)
        for x, mark, col in [(302, "◉", "#ae7775"), (395, "♬", "#715b72")]:
            self.image("round", x, 332, 52, tint=None, z=1)
            c.text(mark, x + 26, 337, 24, "symbol", col, z=2, center=True)
        c.text(s["connection"], 155, 440, 36, "bold", PAPER, z=4, maxw=345)
        c.text(s["connection_detail"], 158, 501, 21, "ui", MUTED, z=4, maxw=335)
        c.text("☾", 148, 630, 43, "symbol", GOLD, z=3)
        c.text("Focus", 223, 616, 23, "ui", MUTED, z=4)
        c.text(s["focus"], 220, 649, 34, "bold", PAPER, z=4, maxw=285)
        current = s["lines"][1] if t >= self.lines[s["lines"][1]]["start"] else s["lines"][0]
        ln = self.lines[current]
        self.row(ln["words"], 145, 792, 27, "bold", t, GOLD, "#a38c88", maxw=345, mode="karaoke", z=4)
        self.image("cover", 578, 272, 95, z=3)
        c.text(self.song["title"], 687, 273, 27, "bold", PAPER, z=4, maxw=235)
        c.text(self.song["artist"], 688, 316, 18, "ui", MUTED, z=4, maxw=225)
        c.rect(580, 381, 326, 2, "#876761", z=1)
        c.rect(580, 380, 326 * t / self.song["duration"], 3, GOLD, z=2)
        for i, sl in enumerate(s["sliders"]):
            x = 572 + i * 196
            y = 452
            self.draw("track", x, y, 156, 354, z=0)
            words = self.lines[sl["line"]]["words"]
            low = sl["from"]
            hold = words[-1]["start"] + min(0.24, words[-1]["end"] - words[-1]["start"])
            amount = mix(low, sl["target"], ramp(t, words[sl["word"]]["start"], hold))
            h = 322 * amount / 100
            self.draw(str(i), x + 6, y + 344 - h, 144, h, z=1)
            # The number stays legible on either material.
            c.text(str(round(amount)) + "%", x + 78, y + 222, 37, "bold", "#302530" if h > 139 else PAPER, z=3, center=True, maxw=135)
            c.text(sl["label"], x + 78, y + 371, 23, "caps", PAPER, z=2, center=True, maxw=176)

    def symbolic_poster(self, t):
        c = self.c
        s = self.s
        u = t - self.a
        q = clip(u / (self.b - self.a))
        self.image("aura", 102, -6, 900, 830, z=-32, opacity=0.53 + 0.14 * math.sin(u * 1.5))
        c.text(s["headline"][0], 540, 103, 156, "cond", "#d49c83", z=-102, center=True, maxw=1000)
        c.text(s["headline"][1], 540, 250, 153, "cond", "#b87d71", z=-92, center=True, maxw=990)
        self.image("orbit", 102, 327, 880, 353, z=-13, rot=-0.155 - 0.06 * math.sin(u * 0.59))
        scale = 333 + 17 * math.sin(u * 1.35) + 13 * q
        hx = 540 - scale / 2
        hy = 324 + 12 * math.cos(u * 0.83)
        self.image("heart", hx, hy, scale, z=36, rot=0)
        # A chain of diagonal golden kintsugi stitches draws across an intact enamel heart.
        for j in range(9 if s.get("stitches", True) else 0):
            f = j / 8
            vx = hx + scale * (0.34 + 0.33 * f)
            vy = hy + scale * (0.62 - 0.27 * f + 0.019 * math.sin(f * 6))
            ink = ramp(u, j * 0.25 - 0.24, j * 0.25 + 0.54)
            if ink:
                c.rect(vx, vy, 4, scale * 0.067 * ink, "#fff0b8", z=37, rot=-0.62)
            if ink and j % 3 == 0:
                self.sparkle(vx, vy, 11 + 7 * ink, t + j, 38)
        self.image("pair", 425, 693, 226, z=12)
        c.rect(267, 832, 547, 2, "#b48c73", z=11)
        idx = s["lines"][1] if t >= self.lines[s["lines"][1]]["start"] else s["lines"][0]
        self.row(self.lines[idx]["words"], 540, 859, 49, "italic", t, GOLD, other="#926e69", mode="karaoke", center=True, maxw=920, z=24)

    def lock_screen_outro(self, t):
        s = self.s
        c = self.c
        u = t - self.a
        self.image("orbit", 12, 193, 1043, 552, z=-104, rot=-0.36)
        self.image("aura", 235, 310, 617, 435, z=-23, opacity=0.32 + 0.15 * math.sin(u * 0.84))
        c.text(s["date"], 540, 131, 27, "ui", PAPER, z=12, center=True)
        c.text(s["clock"], 540, 170, 173, "light", PAPER, z=18, center=True, maxw=804)
        c.text(s["lead"], 540, 441, 43, "serif", "#f7d7bb", z=17, center=True, maxw=900)
        ln = self.lines[s["line"]]
        p = ramp(t, ln["start"] - 0.03, ln["start"] + 0.44)
        if p:
            self.image("aura", 268, 476, 544, 135, z=18, opacity=0.64 * p)
            c.text(ln["text"], 540, 504 + (1 - p) * 18, 95, "italic", GOLD, z=24, center=True, opacity=p, maxw=886)
        yy = 773 + 8 * math.sin(u * 0.88)
        self.panel(147, yy, 782, key="player")
        self.image("cover", 165, yy + 17, 111, z=3)
        c.text(self.song["title"], 304, yy + 19, 35, "bold", PAPER, z=5, maxw=452)
        c.text(self.song["artist"], 306, yy + 82, 22, "caps", MUTED, z=5, maxw=476)
        self.image("play", 817, yy + 32, 79, z=4)
        self.image("sitter", 681, yy - 86, 120, z=0)
        self.image("heart", 776, yy - 56 + 5 * math.cos(u * 1.2), 37, z=3)
        c.rect(456, 994, 168, 5, "#efcbac", z=2, opacity=0.85)
