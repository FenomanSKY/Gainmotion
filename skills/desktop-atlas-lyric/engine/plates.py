# [Modified by Gemini - 2026-12-05] Hybrid HiDPI plate builder: Codex's Ref-faithful proportions fused with Gemini's pure PIL vector icons (zero Unicode glyph boxes), rich cartography, Blood-Moon / Brutalist monument art, & 6 chiaroscuro living photos
"""HiDPI windows, cartographic atlases, and printed broadsheets shared with the 3D camera."""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from PIL import Image, ImageColor, ImageDraw, ImageOps

from art import (
    album_cover_art,
    draw_vector_icon,
    fitted,
    font,
    living_photo,
    map_plate,
    material,
    mix,
    monument_art,
    portrait,
    wallpaper,
)


class Canvas:
    def __init__(self, size: tuple[int, int], bg: tuple[int, int, int], scale: float = 1.35) -> None:
        self.s = scale
        self.im = Image.new("RGBA", (round(size[0] * scale), round(size[1] * scale)), bg)
        self.d = ImageDraw.Draw(self.im, "RGBA")

    def box(
        self,
        coords: tuple[float, float, float, float],
        fill: tuple[int, int, int] | tuple[int, int, int, int],
        r: float = 0,
        stroke: tuple[int, int, int] | None = None,
        width: float = 1,
    ) -> None:
        pts = tuple(round(n * self.s) for n in coords)
        self.d.rounded_rectangle(
            pts,
            radius=round(r * self.s),
            fill=fill,
            outline=stroke,
            width=max(1, round(width * self.s)),
        )

    def line(self, coords: tuple[float, ...], col: tuple[int, int, int], width: float = 1) -> None:
        self.d.line(tuple(round(n * self.s) for n in coords), fill=col, width=max(1, round(width * self.s)))

    def icon(
        self,
        name: str,
        cx: float,
        cy: float,
        sz: float,
        col: tuple[int, int, int],
        *,
        accent: tuple[int, int, int] | None = None,
        width: float | None = None,
    ) -> None:
        draw_vector_icon(
            self.d,
            name,
            cx * self.s,
            cy * self.s,
            sz * self.s,
            col,
            accent=accent,
            w=(width * self.s if width is not None else None),
        )

    def txt(
        self,
        x: float,
        y: float,
        s: str,
        size: float,
        c: tuple[int, int, int],
        kind: str = "ui",
        anchor: str = "lt",
        width: float | None = None,
    ) -> None:
        f = font(kind, round(size * self.s))
        if width and f.getlength(s) > width * self.s:
            f = font(kind, max(1, int(f.size * width * self.s / max(1.0, f.getlength(s)))))
        self.d.text((round(x * self.s), round(y * self.s)), s, font=f, fill=c, anchor=anchor)

    def lines(
        self,
        x: float,
        y: float,
        s: str,
        w: float,
        size: float,
        col: tuple[int, int, int],
        kind: str = "ui",
        leading: float = 1.22,
    ) -> float:
        rows = wrap(s, w, size, kind)
        for j, row in enumerate(rows):
            self.txt(x, y + j * size * leading, row, size, col, kind)
        return y + len(rows) * size * leading

    def pic(self, im: Image.Image, box: tuple[float, float, float, float]) -> None:
        x, y, w, h = box
        wh = (max(1, round(w * self.s)), max(1, round(h * self.s)))
        self.im.paste(ImageOps.fit(im, wh, method=Image.Resampling.LANCZOS), (round(x * self.s), round(y * self.s)))


def wrap(s: str, w: float, size: float, kind: str) -> list[str]:
    f = font(kind, int(size * 2))
    rows: list[str] = []
    row = ""
    for token in s.split():
        proposed = (row + " " + token).strip()
        if row and f.getlength(proposed) / 2.0 > w:
            rows.append(row)
            row = token
        else:
            row = proposed
    return rows + [row]


class Plates:
    """Pre-renders all static HiDPI desktop, browser, IDE, map, social & broadsheet plates."""

    def __init__(self, m: dict[str, Any]) -> None:
        self.m = m
        self.p = {k: ImageColor.getrgb(v) for k, v in m["palette"].items()}
        self.s = list(m["scenes"].values())
        self.meta = m["meta"]
        self.media = m["media"]
        self.u = json.loads(Path(__file__).with_name("ui.json").read_text(encoding="utf-8-sig")) | m.get("ui", {})
        p = self.p
        theme = self.media.get("procedural_theme", self.meta["id"])
        mono = self.meta.get("monogram", "AW")
        self.white = p["map_day_road"]
        self.ink = p["paper_ink"]

        def slot(name: str, fallback, n: int = 960) -> Image.Image:
            path = self.media.get(name)
            return fitted(path, (n, n)) if path else fallback()

        self.land = slot("monument_path", lambda: monument_art(900, p, theme, monochrome=False))
        self.land_mono = ImageOps.colorize(ImageOps.grayscale(self.land), self.ink, mix(p["paper_bg"], self.white, 0.35))
        self.cover = slot("album_cover_path", lambda: album_cover_art(840, p, theme, mono))
        self.avatar = slot("avatar_path", lambda: portrait(840, p, theme))
        self.scenery = [self.land, self.avatar, self.cover]
        self.wall = slot("wallpaper_path", lambda: wallpaper(1120, p, theme))

        news = self.media.get("news_photos") or []
        self.photos = (
            [ImageOps.colorize(ImageOps.grayscale(fitted(q, (760, 760))), self.ink, p["paper_bg"]) for q in news]
            if news
            else [living_photo(i, p, theme, mono, (760, 760)) for i in range(6)]
        )
        self.paper = material(880, p, False, theme)
        self.wood = material(1380, p, True, theme)
        labels = self.s[4]["map_labels"] + self.s[5]["poi_labels"]
        self.maps = {mode: map_plate(p, mode, labels, theme, n=1600) for mode in ("day", "night", "teal")}

        self.ide_y = 354
        self.lyric_y = 453
        self.built: dict[str, Image.Image] = {}
        for name in (
            "desktop",
            "album",
            "editor",
            "google",
            "explorer",
            "vlc",
            "ide",
            "quick",
            "place",
            "columns",
            "social",
            "lyrics",
            "broadsheet",
            "taskbar",
        ):
            self.built[name] = getattr(self, name)().im

    def desktop(self) -> Canvas:
        c = Canvas((1100, 1060), self.ink)
        c.pic(self.wall, (0, 0, 1100, 1060))
        for i, title in enumerate(self.s[0]["desktop_icons"]):
            x = 330 + (i % 4) * 116
            y = 662 + (i // 4) * 112
            color = list(self.p.values())[(i * 7 + 1) % len(self.p)]
            c.box((x - 24, y, x + 24, y + 46), mix(color, self.ink, 0.32), 9, color, 2)
            c.txt(x, y + 9, title[:2], 22, self.white, "bold", "mt")
            c.txt(x, y + 54, title, 16, self.white, "ui", "mt", 105)
        return c

    def taskbar(self) -> Canvas:
        p = self.p
        c = Canvas((1000, 51), p["quick_bg"])
        c.line((0, 0, 1000, 0), p["quick_tile"], 2)
        icons = [
            ("win_logo", p["quick_accent"]),
            ("search", self.white),
            ("folder_mini", p["folder_blue"]),
            ("browser", p["spotify_album_top"]),
            ("terminal", p["vlc_orange"]),
        ]
        for i, (ico, col) in enumerate(icons):
            c.icon(ico, 420 + i * 42, 25, 24, col, accent=p["quick_accent"])
        c.icon("wifi", 896, 25, 18, self.white)
        c.icon("volume", 918, 25, 18, self.white)
        c.txt(982, 16, self.s[6]["clock_text"], 13, self.white, "ui", "rt")
        return c

    def album(self) -> Canvas:
        p = self.p
        u = self.u
        s = self.s[0]
        c = Canvas((940, 685), p["spotify_album_bot"])
        c.box((0, 0, 940, 58), p["social_bg"])
        c.icon("spotify", 32, 29, 28, p["map_night_accent"], accent=p["map_night_accent"])
        c.txt(56, 16, u["player"], 23, self.white, "bold")
        c.box((266, 10, 660, 48), p["quick_tile"], 21)
        c.icon("search", 290, 29, 18, mix(self.white, p["quick_tile"], 0.25))
        c.txt(312, 19, u["search_player"], 15, self.white)
        c.box((10, 70, 94, 612), p["social_bg"], 10)
        for i in range(6):
            c.pic(self.scenery[i % 3], (27, 90 + 81 * i, 49, 49))
        for i in range(242):
            c.line((106, 68 + i, 928, 68 + i), mix(p["spotify_album_top"], p["spotify_album_bot"], i / 280.0), 2)
        c.pic(self.cover, (130, 91, 192, 192))
        c.txt(346, 125, u["collection"], 15, self.white, "bold")
        c.txt(342, 161, self.meta["album"], 64, self.white, "black", width=544)
        c.txt(346, 254, self.meta["album_meta"], 16, self.white, width=542)
        c.box((138, 324, 190, 376), p["map_night_accent"], 27)
        c.icon("pause", 164, 350, 24, self.ink)
        c.icon("shuffle", 232, 350, 22, self.white)
        c.icon("plus_circle", 280, 350, 22, self.white)
        c.icon("download", 328, 350, 22, self.white)
        c.icon("dots", 376, 350, 22, self.white)
        c.txt(141, 402, "#       " + u["song"], 15, self.white)
        c.txt(693, 402, u["plays"], 15, self.white)
        c.line((135, 427, 900, 427), p["quick_tile"])
        for i, tr in enumerate(s["tracks"][:4]):
            y = 444 + i * 50
            c.txt(144, y, tr["num"], 16, self.white)
            c.txt(186, y, tr["title"], 19, self.white, "bold", width=449)
            c.txt(187, y + 23, tr["artist"], 12, mix(self.white, p["quick_tile"], 0.34), width=449)
            c.txt(693, y + 5, tr["plays"], 14, self.white)
            c.txt(872, y + 5, tr["dur"], 14, self.white, "ui", "rt")
        c.line((0, 619, 940, 619), p["quick_tile"])
        c.txt(36, 640, self.meta["title"], 16, self.white, "bold")
        c.icon("prev", 426, 646, 18, self.white)
        c.icon("pause", 470, 646, 20, self.white)
        c.icon("next", 514, 646, 18, self.white)
        c.line((344, 668, 596, 668), p["quick_tile"], 3)
        return c

    def editor(self) -> Canvas:
        p = self.p
        c = Canvas((960, 670), p["explorer_bg"])
        c.box((0, 0, 960, 40), p["google_surface"])
        c.txt(22, 10, self.u["editor_panels"], 16, self.white)
        c.txt(728, 57, self.u["preview"], 14, self.white)
        c.pic(self.wall, (303, 82, 430, 325))
        for j in range(9):
            c.txt(21, 83 + 29 * j, self.s[0]["desktop_icons"][j % len(self.s[0]["desktop_icons"])], 14, self.white)
        c.txt(30, 446, self.u["timeline"], 16, self.white, "bold")
        for j in range(6):
            c.line((0, 478 + j * 27, 960, 478 + j * 27), p["google_pill"])
            c.box((100 + j * 43, 481 + j * 27, 530 + j * 51, 499 + j * 27), mix(p["desktop_accent"], p["spotify_album_top"], j / 6.0), 2)
        c.line((582, 454, 582, 656), self.white)
        return c

    def google(self) -> Canvas:
        p = self.p
        s = self.s[1]
        c = Canvas((1200, 990), p["google_bg"], 1.55)
        c.box((0, 0, 1200, 73), p["google_surface"])
        c.box((80, 18, 1105, 53), p["google_pill"], 19)
        c.txt(104, 25, s.get("url", self.u["google_url"]), 17, self.white)
        c.txt(1164, 101, self.u["google_menu"], 16, self.white, "ui", "rt")
        c.txt(600, 305, s["brand_logo"], 106, self.white, "ui", "mt")
        c.box((145, 450, 1055, 538), p["google_pill"], 44, mix(p["google_pill"], self.white, 0.12))
        c.txt(186, 469, "+", 40, self.white, "ui", "mt")
        c.icon("search", 1004, 494, 28, mix(self.white, p["google_pill"], 0.18))
        for x in (353, 608):
            c.box((x, 569, x + 236, 645), p["google_surface"], 15, mix(p["google_surface"], self.white, 0.15))
        c.txt(600, 710, s["sub_link"], 22, p["google_link"], "ui", "mt")
        return c

    def explorer(self) -> Canvas:
        p = self.p
        u = self.u
        c = Canvas((1100, 940), p["explorer_bg"])
        c.box((0, 0, 1100, 60), p["google_surface"])
        c.icon("folder_mini", 42, 30, 24, p["folder_blue"])
        c.txt(68, 16, u["explorer"], 23, self.white)
        c.box((85, 76, 1040, 123), p["google_surface"], 10)
        c.icon("home", 116, 99, 20, self.white)
        c.icon("chevron_right", 146, 99, 14, mix(self.white, p["google_surface"], 0.35))
        c.txt(166, 88, u["page"], 19, self.white)
        c.txt(30, 155, u["toolbar"], 19, self.white)
        c.line((0, 196, 1100, 196), p["google_pill"])
        c.line((226, 196, 226, 940), p["google_pill"])
        for j, name in enumerate(u["directories"]):
            c.icon("folder_mini", 44, 257 + j * 60, 18, mix(self.white, p["folder_blue"], 0.45))
            c.txt(66, 245 + j * 60, name, 21, mix(self.white, p["folder_blue"], 0.18))
        c.icon("chevron_down", 272, 254, 18, self.white)
        c.txt(296, 237, u["quick_access"], 29, self.white, "bold")
        return c

    def vlc(self) -> Canvas:
        p = self.p
        c = Canvas((620, 650), p["explorer_bg"])
        c.box((1, 1, 619, 649), p["explorer_bg"], 18, p["google_pill"], 2)
        c.pic(self.land, (36, 36, 548, 321))
        c.box((36, 357, 584, 385), self.white)
        c.box((37, 539, 212, 608), p["google_surface"], 12)
        c.icon("share", 72, 573, 22, self.white)
        c.txt(98, 557, self.u["share"], 25, self.white)
        return c

    def ide(self) -> Canvas:
        p = self.p
        s = self.s[3]
        c = Canvas((1490, 1040), p["vscode_bg"], 1.35)
        side = mix(p["vscode_bg"], p["paper_ink"], 0.36)
        c.box((0, 0, 1490, 59), side)
        c.box((0, 59, 213, 1040), side)
        c.txt(25, 16, self.u["editor_menu"], 18, p["vscode_code_dim"])
        c.txt(26, 104, self.u["outline"], 17, p["vscode_code_dim"], "mono")
        c.icon("chevron_down", 34, 188, 14, self.white)
        c.txt(52, 177, s["filename"], 16, self.white, width=152)
        c.icon("code_file", 252, 99, 22, p["vscode_code_main"])
        c.txt(278, 85, s["filename"], 24, self.white, "mono")
        c.line((214, 139, 1490, 139), p["vscode_active_line"], 2)
        self.ide_y = 230 + len(s["code_top"]) * 62
        end = self.ide_y + 70 + len(s["code_bottom"]) * 53
        for i, line in enumerate(s["code_top"] + [""] + s["code_bottom"]):
            y = 230 + i * 62 if i <= len(s["code_top"]) else self.ide_y + 79 + (i - len(s["code_top"]) - 1) * 53
            c.txt(247, y, str(i + 1), 22, p["vscode_code_dim"], "mono", "rt")
            if line:
                col = p["vscode_code_dim"] if i % 2 else mix(self.white, p["vscode_code_main"], 0.44)
                c.txt(282, y, line, 29, col, "mono", width=1165)
        c.box((263, self.ide_y - 14, 1490, self.ide_y + 47), p["vscode_active_line"])
        c.line((215, end + 57, 1490, end + 57), p["vscode_code_dim"])
        c.txt(244, end + 79, self.u["terminal"], 15, p["vscode_code_dim"], "mono")
        for j, l in enumerate(s["code_bottom"][:2]):
            c.txt(249, end + 123 + j * 28, l, 17, p["vscode_code_dim"], "mono")
        c.txt(1452, 1004, self.u["editor_status"], 16, p["vscode_code_dim"], "mono", "rt")
        return c

    def quick(self) -> Canvas:
        p = self.p
        s = self.s[6]
        c = Canvas((790, 775), p["quick_bg"])
        c.box((1, 1, 789, 774), p["quick_bg"], 22, p["google_pill"], 2)
        tile_icons = ("wifi", "bluetooth", "airplane", "shield", "sun", "captions")
        for j, label in enumerate(s["tiles"]):
            x = 40 + (j % 3) * 244
            y = 48 + (j // 3) * 167
            fill = p["quick_accent"] if j == 0 else p["quick_tile"]
            c.box((x, y, x + 218, y + 87), fill, 12, p["google_pill"])
            icon_col = self.ink if j == 0 else self.white
            c.icon(tile_icons[j % len(tile_icons)], x + 92, y + 43, 36, icon_col)
            if label == s["highlight_tile"] or j < 2:
                c.icon("chevron_right", x + 184, y + 43, 22, icon_col)
            c.txt(x + 110, y + 105, label, 22, self.white, "ui", "mt", 218)
        c.line((0, 390, 790, 390), p["quick_tile"], 2)
        for j, ico in enumerate(("sun", "volume")):
            y = 487 + 111 * j
            c.icon(ico, 66, y + 4, 28, self.white)
            c.box((109, y, 713, y + 8), p["google_pill"], 4)
        c.line((0, 671, 790, 671), p["quick_tile"], 2)
        c.icon("battery", 62, 718, 24, self.white)
        c.txt(88, 706, s["battery_pct"], 21, self.white)
        c.txt(740, 706, s["clock_text"], 21, self.white, "ui", "rt")
        return c

    def place(self) -> Canvas:
        p = self.p
        s = self.s[7]
        c = Canvas((695, 875), p["map_card_bg"])
        c.pic(self.land, (0, 0, 695, 240))
        c.txt(30, 256, self.u["place"], 18, p["map_card_blue"], "bold")
        end = c.lines(31, 290, s["card_title"], 630, 34, self.ink, "bold", 1.12)
        # Drawn 5-star rating row (zero Unicode glyph boxes!)
        ry = end + 12
        c.txt(31, ry, self.u.get("rating", "4.8"), 19, (214, 144, 22), "bold")
        for si in range(5):
            c.icon("star", 80 + si * 21, ry + 11, 18, (232, 166, 24))
        c.txt(190, ry, self.u.get("review_count", "(1,420)"), 18, mix(self.ink, p["map_card_bg"], 0.36))
        c.txt(31, ry + 30, s["card_subtitle"], 20, mix(self.ink, p["map_card_bg"], 0.35), width=632)
        c.box((30, 474, 664, 550), p["map_card_blue"], 38)
        c.icon("arrow_right", 148, 512, 24, self.white)
        c.txt(362, 497, s["card_pill_text"], 26, self.white, "bold", "mt", 540)
        c.txt(32, 582, self.u["reviews"], 19, self.ink, "bold")
        c.pic(self.land, (31, 632, 303, 198))
        c.pic(self.cover, (351, 632, 313, 198))
        return c

    def copy(self, c: Canvas, x: float, y: float, w: float, h: float, offset: int = 0, size: float = 12) -> None:
        cursor = y
        for j in range(100):
            body = self.u["body"][(j + offset) % len(self.u["body"])]
            for row in wrap(body, w, size, "serif"):
                if cursor + size > y + h:
                    return
                c.txt(x, cursor, row, size, mix(self.ink, self.p["paper_bg"], 0.12), "serif")
                cursor += size * 1.22
            cursor += size * 0.55

    def columns(self) -> Canvas:
        s = self.s[8]
        c = Canvas((1900, 1060), self.p["paper_bg"], 1.15)
        c.pic(self.paper, (0, 0, 1900, 1060))
        for i in range(2):
            x = 950 * i
            c.txt(x + 43, 32, self.s[11]["masthead"], 30, self.ink, "mast")
            c.txt(x + 899, 41, self.u["folio"], 13, self.ink, "mono", "rt")
            c.line((x + 36, 80, x + 910, 80), self.ink, 3)
            c.line((x + 36, 88, x + 910, 88), self.ink)
            c.line((x + 36, 257, x + 910, 257), self.ink, 2)
            c.line((x + 36, 754, x + 910, 754), self.ink, 3)
            c.line((x + 923, 20, x + 923, 1032), mix(self.ink, self.p["paper_bg"], 0.48))
        for x, phrase in [(40, s["col1_pull_left"]), (697, s["col1_pull_right"])]:
            b = c.lines(x, 283, phrase, 172, 27, self.ink, "headline", 1.08)
            self.copy(c, x, b + 24, 175, 724 - b - 24)
        c.pic(self.land_mono, (238, 283, 432, 442))
        c.txt(41, 785, s["col1_footer"], 29, self.ink, "cond", width=590)
        for j in range(3):
            self.copy(c, 42 + j * 288, 840, 259, 181, j)
        c.pic(self.photos[2 % len(self.photos)], (1338, 283, 492, 442))
        b = c.lines(992, 288, s["col2_quote"], 306, 31, self.ink, "mast")
        self.copy(c, 991, b + 30, 307, 710 - b - 30, 1)
        c.txt(991, 784, s["col2_caption"], 32, self.ink, "headline", width=808)
        for j in range(3):
            self.copy(c, 992 + j * 288, 841, 258, 180, j + 1)
        return c

    def social(self) -> Canvas:
        p = self.p
        s = self.s[9]
        c = Canvas((1130, 1020), p["social_bg"])
        c.box((0, 0, 1130, 70), p["quick_bg"])
        c.txt(40, 24, self.u["feed"], 23, self.white, "bold")
        c.pic(self.cover, (40, 111, 399, 791))
        c.box((461, 113, 1093, 604), mix(p["google_surface"], p["social_bg"], 0.45), 14)
        c.pic(self.avatar, (493, 151, 76, 76))
        c.txt(596, 151, s["author_name"], 32, self.white, "bold", width=463)
        c.txt(598, 198, s["handle"], 23, mix(self.white, p["social_bg"], 0.31), width=455)
        c.icon("music", 506, 460, 20, self.white)
        c.txt(528, 447, s["sound_label"], 23, self.white, "bold", width=526)
        st = s["stats"]
        c.icon("heart", 506, 532, 20, (244, 63, 94))
        c.txt(524, 521, st["likes"], 19, self.white, width=120)
        c.icon("comment", 654, 532, 20, self.white)
        c.txt(674, 521, st["comments"], 19, self.white, width=110)
        c.icon("repost", 796, 532, 20, self.white)
        c.txt(816, 521, st["reposts"], 19, self.white, width=230)
        c.line((471, 654, 1091, 654), p["google_pill"])
        c.txt(491, 689, f"{self.u['comments']}  ({st['comments']})", 23, self.white, "bold")
        c.box((482, 779, 1070, 841), p["google_surface"], 30)
        c.txt(516, 798, self.u["comment_placeholder"], 19, self.white)
        return c

    def lyrics(self) -> Canvas:
        p = self.p
        s = self.s[10]
        c = Canvas((1480, 1050), p["spotify_lyrics_bg"])
        c.box((0, 0, 1480, 85), p["spotify_album_bot"])
        c.icon("spotify", 56, 42, 32, p["map_night_accent"], accent=p["map_night_accent"])
        c.txt(86, 25, self.u["player"], 30, self.white, "bold")
        c.txt(1230, 30, self.u["lyrics"], 20, self.white, "ui", "rt")
        self.lyric_y = 217 + s["active_index"] * 118
        for i, line in enumerate(s["lines"]):
            c.txt(126, 217 + 118 * i, line, 66, p["spotify_lyrics_dim"], "black", width=1250)
        c.box((0, 954, 1480, 1050), p["spotify_album_bot"])
        c.pic(self.cover, (20, 968, 64, 64))
        c.txt(100, 971, self.meta["title"], 20, self.white, "bold")
        c.txt(100, 1001, self.meta["artist"], 14, self.white)
        c.icon("prev", 672, 1001, 20, self.white)
        c.icon("pause", 720, 1001, 22, self.white)
        c.icon("next", 768, 1001, 20, self.white)
        return c

    def broadsheet(self) -> Canvas:
        s = self.s[11]
        c = Canvas((760, 1030), self.p["paper_bg"], 1.5)
        c.pic(self.paper, (0, 0, 760, 1030))
        c.txt(29, 24, self.u["issue"], 11, self.ink, "mono")
        c.txt(730, 24, self.u["wire"], 11, self.ink, "mono", "rt")
        c.line((28, 48, 731, 48), self.ink, 2)
        c.txt(380, 61, s["masthead"], 61, self.ink, "mast", "mt", 702)
        c.txt(380, 134, s["subhead"], 12, self.ink, "bold", "mt", 672)
        c.line((28, 156, 731, 156), self.ink, 3)
        c.line((28, 162, 731, 162), self.ink)
        c.line((28, 323, 731, 323), self.ink)
        for i, (x, title) in enumerate(((28, s["side_left_title"]), (568, s["side_right_title"]))):
            b = c.lines(x, 345, title, 158, 24, self.ink, "headline", 1.03)
            c.line((x, b + 12, x + 156, b + 12), self.ink)
            self.copy(c, x, b + 24, 155, 740 - b - 25, i, 11)
        c.line((28, 759, 731, 759), self.ink, 2)
        for j in range(3):
            x = 28 + j * 183
            c.txt(x, 781, [self.u["source"], self.u["folio"], self.u["wire"]][j], 12, self.ink, "bold")
            self.copy(c, x, 808, 162, 175, j, 11)
        c.pic(self.photos[0], (573, 785, 157, 158))
        c.line((28, 989, 731, 989), self.ink)
        c.txt(380, 1000, self.meta["album_meta"], 9, self.ink, "mono", "mt", 675)
        return c
