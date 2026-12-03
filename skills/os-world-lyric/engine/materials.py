# [Modified by Gemini - 2026-12-03] Native-scale app chrome and tactile print surfaces for Gainmotion Skill #04 (os-world-lyric)
"""Native-scale app chrome and print surfaces; moving content is drawn in scenes.py."""
import calendar
import math
import sys
from pathlib import Path

_ENGINE_DIR = Path(__file__).resolve().parent
if str(_ENGINE_DIR) not in sys.path:
    sys.path.insert(0, str(_ENGINE_DIR))

from PIL import Image, ImageDraw
import numpy as np
from art import PAPER, GOLD, label, plate, rgba, rgb, background, spark


def traffic(d, x, y):
    for i, c in enumerate(["#ff615a", "#ffbd46", "#2bc84f"]):
        d.ellipse((x + 25 * i, y, x + 15 + 25 * i, y + 15), fill=c)


def pill(d, xy, text, fill, fg=PAPER, sz=16):
    x, y, x2, y2 = xy
    d.rounded_rectangle(xy, (y2 - y) / 2, fill=fill)
    label(d, ((x + x2) / 2, (y + y2) / 2 - 1), text, sz, fg, "bold", "mm")


def stars_icon():
    n = 160
    im = rgba((n, n))
    d = ImageDraw.Draw(im)
    for i in range(73, 0, -1):
        p = i / 73
        col = tuple(int(v) for v in (rgb("#ffe4ae") * (1 - p) + rgb("#cf805d") * p))
        d.ellipse((80 - i, 80 - i, 80 + i, 80 + i), fill=col)
    d.ellipse((11, 11, 149, 149), outline="#ffe9b8", width=3)
    star = [
        (
            80 + math.sin(i * math.pi / 5) * (38 if i % 2 == 0 else 16),
            80 - math.cos(i * math.pi / 5) * (38 if i % 2 == 0 else 16),
        )
        for i in range(10)
    ]
    d.polygon(star, fill="#fffae3")
    return im


def editor(s):
    im = plate((970, 604), ["#19191e", "#27262a", "#201e23"], 22, "#776463")
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((2, 2, 967, 56), 20, fill="#332f33")
    d.rectangle((2, 34, 967, 61), fill="#332f33")
    traffic(d, 24, 20)
    label(d, (485, 30), s["project"], 16, "#c7bcbb", "ui", "mm")
    d.rectangle((2, 61, 967, 106), fill="#252328")
    d.rectangle((17, 61, 281, 105), fill="#1d1c21")
    d.line((18, 62, 280, 62), fill=GOLD, width=3)
    label(d, (35, 76), "JS", 16, "#e4ce64", "bold")
    label(d, (73, 75), s["file"], 19, PAPER, "ui")
    label(d, (266, 81), "×", 17, "#91888a", "ui", "mm")
    d.line((14, 107, 955, 107), fill="#443c40")
    label(d, (36, 128), s.get("folder", "src") + "   ›   " + s["file"], 16, "#aaa0a4", "mono")
    for i in range(len(s["code"])):
        label(d, (40, 177 + i * 59), str(i + 1), 28, "#91898e", "mono")
    d.line((84, 170, 84, 463), fill="#39343a")
    d.line((138, 232, 138, 393), fill="#39343a")
    d.line((17, 493, 950, 493), fill="#453a3e")
    d.rounded_rectangle((2, 567, 967, 602), 15, fill="#393039")
    d.rectangle((2, 566, 967, 581), fill="#393039")
    label(d, (22, 574), "⑂  main", 15, "#e9d6ca", "mono")
    label(d, (945, 581), "UTF-8     JavaScript", 15, "#d2c5bf", "mono", "rm")
    return im


def bubble(size, outgoing):
    w, h = size
    im = rgba(size)
    color = ["#ad664d", "#efac79", "#c07a58"] if outgoing else ["#50434a", "#645157", "#504348"]
    body = plate((w - 13, h - 6), color, 36, "#ffce8f" if outgoing else "#796169")
    im.alpha_composite(body, (0 if outgoing else 13, 0))
    d = ImageDraw.Draw(im)
    if outgoing:
        d.polygon([(w - 42, h - 35), (w - 19, h - 18), (w - 1, h - 5), (w - 23, h - 7), (w - 43, h - 15)], fill="#bc7656")
    else:
        d.polygon([(23, h - 39), (17, h - 21), (1, h - 6), (25, h - 8), (42, h - 21)], fill="#58484f")
    return im


def chat(s):
    im = plate((820, 756), ["#211c26", "#352a32", "#2f242b"], 45, "#86665d")
    d = ImageDraw.Draw(im)
    d.line((20, 143, 800, 143), fill="#5a454b")
    label(d, (41, 55), "‹", 52, GOLD, "light")
    d.ellipse((380, 14, 440, 74), fill="#a76d5a", outline="#e8b393", width=2)
    label(d, (410, 44), s["contact"][:1], 32, "#fff3d6", "serif", "mm")
    label(d, (410, 101), s["contact"] + "  ›", 22, PAPER, "bold", "mm")
    label(d, (410, 191), s["timestamp"], 18, "#b7a1a1", "ui", "mm")
    d.rounded_rectangle((86, 673, 777, 730), 29, outline="#71585c", width=2)
    d.ellipse((26, 679, 72, 725), outline="#705c5e", width=2)
    label(d, (49, 700), "+", 31, PAPER, "light", "mm")
    label(d, (115, 692), "iMessage", 21, "#b8a0a3")
    return im


def document(s):
    im = plate((916, 872), ["#f5e9d6", "#fff5e4", "#e4caaf"], 18, "#eed7bc")
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((1, 1, 914, 72), 17, fill="#e8d6c3")
    d.rectangle((2, 35, 913, 72), fill="#e8d6c3")
    traffic(d, 23, 25)
    label(d, (458, 37), s["document"], 20, "#675448", "bold", "mm")
    label(d, (868, 37), "Aa", 20, "#725d50", "serif", "mm")
    d.line((65, 154, 850, 154), fill="#ba9a7c", width=2)
    label(d, (66, 114), s["section"], 19, "#8a5c51", "caps")
    label(d, (847, 126), "¶", 25, "#92675b", "serif", "rm")
    d.line((65, 779, 850, 779), fill="#bf9c7d")
    label(d, (67, 806), s["signature"], 26, "#784c48", "italic")
    # Copperplate botanical ornament on the lower right margin.
    for k in range(3):
        xo = 727 + k * 24
        yo = 715 + k * 8
        pts = [(xo + 19 * math.sin(u * 2.6 + k) + u * (21 + k * 5), yo - u * (100 + k * 12)) for u in np.linspace(0, 1, 60)]
        d.line(pts, fill="#b49273", width=2)
        for j in range(3):
            x, y = pts[14 + 12 * j]
            sign = 1 if (j + k) % 2 else -1
            d.line([(x, y), (x + sign * 16, y - 13), (x + sign * 20, y - 24), (x + sign * 7, y - 18), (x, y)], fill="#bb9678", width=2)
    return im


def notes(s):
    im = plate((762, 842), ["#221e21", "#353031", "#292224"], 48, "#75675d")
    d = ImageDraw.Draw(im)
    label(d, (49, 36), s["clock"], 22, PAPER, "bold")
    label(d, (708, 39), "LTE  ▰", 17, PAPER, "bold", "rt")
    label(d, (43, 103), "‹ Notes", 29, "#f1c16d", "bold")
    label(d, (712, 105), "Done", 26, "#f1c16d", "bold", "rt")
    d.line((44, 165, 717, 165), fill="#594a45")
    label(d, (381, 206), s["date"], 19, "#bda99b", "ui", "mm")
    for yy in range(290, 690, 79):
        d.line((51, yy + 43, 709, yy + 43), fill="#3c3333")
    d.line((46, 737, 714, 737), fill="#594a45")
    label(d, (51, 770), "☷", 30, GOLD, "symbol")
    label(d, (665, 779), "Aa", 23, GOLD, "serif")
    return im


def player(s, title, artist):
    im = plate((440, 685), ["#312027", "#6c433c", "#39272d"], 35, "#ad7c63")
    d = ImageDraw.Draw(im)
    label(d, (30, 33), s["label"], 18, "#f0c698", "caps")
    d.ellipse((384, 36, 394, 46), fill="#ffc387")
    label(d, (32, 465), title, 35, PAPER, "bold")
    label(d, (33, 514), artist, 21, "#d1afa1", "caps")
    d.line((31, 624, 409, 624), fill="#785a55", width=3)
    return im


def calendar_grid(s):
    im = plate((1000, 820), ["#efe3cd", "#fff7e3", "#e7cdb7"], 23, "#ead4c0")
    d = ImageDraw.Draw(im)
    traffic(d, 24, 23)
    label(d, (946, 33), "‹     Today     ›", 21, "#735a52", "ui", "rm")
    year, month, day = s["date"]
    label(d, (37, 84), calendar.month_name[month], 64, "#9b5447", "serif")
    label(d, (953, 126), str(year), 38, "#866d5d", "light", "rm")
    names = list(calendar.day_abbr)
    x0, y0, cw, ch = 28, 208, 135, 92
    for i, n in enumerate(names):
        label(d, (x0 + i * cw + 8, 180), n.upper(), 17, "#805f57", "caps")
    for i, week in enumerate(calendar.monthcalendar(year, month)):
        d.line((x0, y0 + i * ch, 973, y0 + i * ch), fill="#cdb9a3")
        for j, num in enumerate(week):
            x, y = x0 + j * cw, y0 + i * ch
            d.line((x, y, x, y + ch), fill="#dacaba")
            if num:
                if num == day:
                    d.ellipse((x + 6, y + 7, x + 40, y + 41), fill="#a65d4a")
                label(d, (x + 13, y + 13), str(num), 18, PAPER if num == day else "#644f4a", "ui")
    return im


def event(s):
    im = plate((728, 294), ["#fff0d8", "#fff8e5", "#ead5ba"], 25, "#b87a5e")
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((18, 4, 709, 9), 3, fill="#d68669")
    pill(d, (28, 23, 186, 55), s["status"], "#f1d7b9", "#885645", 16)
    label(d, (38, 82), s["event"], 40, "#4e3033", "serif")
    label(d, (40, 132), s["detail"], 18, "#81665b", "ui")
    d.line((31, 202, 697, 202), fill="#ceb49d")
    label(d, (37, 234), "Going?", 22, "#795f52", "ui")
    pill(d, (372, 224, 475, 266), "    Yes", "#ac6951", "#fff6da", 19)
    d.line([(386, 245), (391, 250), (400, 238)], fill="#fff6da", width=3)
    label(d, (513, 235), "No", 19, "#7b655c")
    label(d, (606, 235), "Maybe", 19, "#7b655c")
    return im


def bento(size):
    return plate(size, ["#382a32", "#574049", "#393039"], 32, "#8e706c")


def orbit():
    im = rgba((880, 420))
    d = ImageDraw.Draw(im)
    for x, y, w, h in [(30, 101, 808, 213), (60, 69, 780, 275), (17, 118, 838, 182)]:
        d.ellipse((x, y, x + w, y + h), outline="#b98b70", width=2)
    for x, y, r in [(132, 239, 8), (629, 106, 10), (574, 284, 5), (296, 131, 4)]:
        spark(d, x, y, r, "#ffddb1")
    return im


def register(c, s, song, index):
    name = s["type"]
    prefix = str(index) + "/"

    def add(k, im):
        c.add(prefix + k, im)

    bg = s["background"]
    add("bg", background(bg, song["seed"] + index, name in {"title_card", "symbolic_poster", "lock_screen_outro"}))
    if name == "vscode_3d":
        add("panel", editor(s))
    if name == "imessage_chat":
        add("panel", chat(s))
        add("incoming", bubble((540, 114), False))
        add("outgoing", bubble((540, 114), True))
    if name == "pages_document":
        add("panel", document(s))
    if name == "apple_notes":
        add("panel", notes(s))
    if name == "vinyl_player":
        add("panel", player(s, song["title"], song["artist"]))
    if name == "calendar_card":
        add("panel", calendar_grid(s))
        add("event", event(s))
    if name == "control_center_bento":
        for key, size in [("main", (411, 325)), ("focus", (411, 144)), ("now", (393, 169)), ("lower", (411, 125))]:
            add(key, bento(size))
        add("track", plate((156, 354), ["#2d252b", "#42353c", "#35292e"], 49, "#826866"))
        for i, colors in enumerate([["#d09264", "#f8d199", "#b97961"], ["#c88883", "#efb3a0", "#b77879"]]):
            add(str(i), plate((146, 334), colors, 40, "#f7cfb0"))
    if name == "lock_screen_outro":
        add("player", plate((782, 146), ["#342b30", "#674b49", "#45363c"], 30, "#a88879"))
