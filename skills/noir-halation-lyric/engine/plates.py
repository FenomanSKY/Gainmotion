"""Authored darkroom mattes. Depth-separated elements are developed and moved in GLSL.
[Modified by Gemini - 2026-12-05] Extended with 5 original December darkroom cinema plates."""
import math
import random
from functools import lru_cache

import cv2
import numpy as np


NAMES = (
    "silhouette_foliage", "ocean_waves", "reaching_hands", "backlit_couple",
    "winter_streetlight", "snow_pines", "rain_window", "bare_branches",
    "macro_eye", "macro_eye_winter",
    # [Modified by Gemini - 2026-12-05] 5 original extended cinema plates
    "ballroom_chandelier", "rose_doorway", "empty_hallway_floor",
    "contact_sheet_memories", "frozen_lake_moon",
)
W, H = 960, 720


def contour(canvas, points, shade=255, smooth=2):
    p = np.array(points, np.float32)
    for _ in range(smooth):
        q = np.roll(p, -1, axis=0)
        p = np.stack((p * .75 + q * .25, p * .25 + q * .75), 1).reshape(-1, 2)
    cv2.fillPoly(canvas, [(p * [W, H]).astype(np.int32)], shade, cv2.LINE_AA)


def twig(canvas, rng, x, y, length, angle, depth, leafy):
    bend = rng.uniform(-.16, .16)
    ex = x + length * math.cos(angle + bend)
    ey = y + length * math.sin(angle + bend)
    mid = (int(x + length * .5 * math.cos(angle)), int(y + length * .5 * math.sin(angle)))
    weight = max(1, int(length * (.065 if leafy else .045)))
    cv2.polylines(canvas, [np.int32([[x, y], mid, [ex, ey]])], False, rng.randint(188, 255), weight, cv2.LINE_AA)
    if depth:
        twig(canvas, rng, ex, ey, length * rng.uniform(.65, .82), angle + rng.uniform(-.54, .16), depth - 1, leafy)
        twig(canvas, rng, ex, ey, length * rng.uniform(.6, .76), angle + rng.uniform(.20, .66), depth - 1, leafy)
    if leafy and depth <= 2:
        for _ in range(11):
            lx, ly = ex + rng.gauss(0, length * .52), ey + rng.gauss(0, length * .35)
            cv2.ellipse(canvas, (int(lx), int(ly)), (rng.randint(4, 10), rng.randint(1, 4)),
                        rng.randrange(180), 0, 360, rng.randint(140, 255), -1, cv2.LINE_AA)


def pines(canvas, rng, depth):
    for _ in range(47 if depth else 27):
        x = rng.randrange(-50, W + 50)
        root = H * (.86 if depth else 1.05) + rng.uniform(-20, 65)
        h = rng.uniform(.17, .54) * H if depth else rng.uniform(.28, .80) * H
        tip = root - h
        shade = rng.randint(160, 235)
        cv2.line(canvas, (x, int(tip)), (x, int(root)), shade, max(1, int(h * .008)), cv2.LINE_AA)
        for k in range(1, 42):
            s = k / 42
            for side in (-1, 1):
                length = h * s * rng.uniform(.082, .201)
                top = tip + h * s + rng.uniform(-.012, .012) * h
                tilt = rng.uniform(.15, .46) * length
                end = (int(x + side * length), int(top + tilt))
                cv2.line(canvas, (x, int(top)), end, shade, max(1, int(h * .006 * s)), cv2.LINE_AA)
                for j in range(1, 8):
                    u = j / 8
                    bx = x + side * length * u
                    by = top + tilt * u
                    fan = length * (1. - .64 * u) * rng.uniform(.13, .30)
                    tri = np.int32([
                        (bx, by - 2),
                        (bx + side * fan * .91, by + fan * .44),
                        (bx + side * fan * .44, by + fan * 1.30),
                        (bx - fan * .12, by + fan * .74),
                    ])
                    cv2.fillPoly(canvas, [tri], min(255, shade + rng.randrange(-30, 20)), cv2.LINE_AA)


@lru_cache(maxsize=16)
def matte(name):
    rng = random.Random(9761 + 61 * NAMES.index(name))
    a, b, c = [np.zeros((H, W), np.uint8) for _ in range(3)]
    if name == "silhouette_foliage":
        for i in range(7):
            twig(a, rng, W * (.43 + i * .125), -42, rng.uniform(100, 160), rng.uniform(.9, 2.2), 6, True)
        contour(b, [(.43, 1.04), (.44, .65), (.455, .58), (.50, .54), (.54, .51), (.54, .46),
                    (.65, .45), (.67, .51), (.75, .55), (.80, .60), (.84, .99), (.76, 1.03)])
        contour(c, [(.52, .37), (.53, .27), (.58, .23), (.64, .25), (.67, .29), (.68, .39), (.65, .46), (.62, .52), (.55, .49)])
        for _ in range(64):
            x = rng.uniform(.50, .69)
            cv2.ellipse(c, (int(W * x), int(H * rng.uniform(.27, .40))),
                        (rng.randint(3, 14), rng.randint(5, 17)), rng.randrange(180), 0, 360, rng.randint(110, 210), -1, cv2.LINE_AA)
    elif name == "backlit_couple":
        contour(a, [(-.10, 1.06), (.05, .91), (.23, .79), (.32, .72), (.37, .61), (.33, .52), (.28, .43), (.27, .30),
                    (.30, .18), (.36, .09), (.46, .073), (.54, .12), (.574, .19), (.575, .25), (.584, .278), (.581, .301),
                    (.597, .339), (.606, .351), (.603, .365), (.583, .369), (.584, .39), (.591, .398), (.584, .408),
                    (.59, .417), (.582, .426), (.58, .46), (.558, .48), (.511, .49), (.486, .536), (.493, .61),
                    (.56, .70), (.63, .83), (.67, 1.06)])
        contour(b, [(.70, 1.06), (.72, .87), (.78, .72), (.79, .61), (.75, .53), (.71, .48), (.672, .456), (.653, .418),
                    (.656, .392), (.649, .374), (.642, .362), (.649, .347), (.639, .337), (.638, .326), (.62, .313),
                    (.619, .299), (.641, .269), (.651, .229), (.643, .201), (.65, .157), (.643, .113), (.663, .049),
                    (.745, -.015), (.86, -.05), (.95, .037), (.99, .143), (1.01, .30), (.94, .43), (.915, .53),
                    (.947, .60), (1.04, .66), (1.1, 1.1)])
        for _ in range(165):
            start = (rng.uniform(.31, .43), rng.uniform(.19, .41))
            end = (rng.uniform(-.12, .29), rng.uniform(.56, .86))
            u = np.linspace(0, 1, 38)
            px = (start[0] * (1 - u) + end[0] * u + .022 * np.sin(6 * u)) * W
            py = (start[1] * (1 - u) + end[1] * u + .07 * np.sin(4 * u)) * H
            cv2.polylines(c, [np.int32(np.stack((px, py), 1))], False, rng.randrange(55, 220), rng.randrange(1, 5), cv2.LINE_AA)
    elif name == "reaching_hands":
        contour(a, [(-.12, .81), (.09, .66), (.21, .59), (.27, .54), (.31, .49), (.37, .473), (.449, .451), (.516, .419),
                    (.532, .419), (.533, .429), (.498, .453), (.429, .491), (.408, .512), (.457, .524), (.491, .521),
                    (.501, .529), (.491, .544), (.456, .552), (.40, .541), (.43, .562), (.465, .566), (.472, .575),
                    (.466, .584), (.428, .588), (.38, .567), (.411, .598), (.432, .606), (.431, .62), (.413, .625),
                    (.363, .604), (.331, .594), (.297, .612), (.239, .642), (.17, .71), (-.07, .99)], smooth=2)
        contour(b, [(1.10, .16), (.91, .281), (.817, .337), (.759, .344), (.705, .331), (.674, .34), (.645, .357),
                    (.598, .378), (.553, .401), (.541, .414), (.548, .421), (.574, .416), (.63, .401), (.669, .382),
                    (.681, .389), (.654, .417), (.633, .455), (.62, .471), (.621, .482), (.632, .486), (.653, .467),
                    (.683, .435), (.711, .41), (.693, .446), (.676, .48), (.679, .493), (.691, .493), (.712, .465),
                    (.734, .433), (.721, .466), (.712, .488), (.715, .499), (.727, .495), (.749, .465), (.779, .424),
                    (.822, .4), (.885, .393), (1.1, .363)])
    elif name == "winter_streetlight":
        cv2.line(a, (263, 724), (271, 241), 225, 11, cv2.LINE_AA)
        cv2.line(a, (271, 253), (316, 215), 220, 7, cv2.LINE_AA)
        contour(a, [(.29, .298), (.326, .273), (.355, .291), (.339, .337), (.308, .337)], smooth=0)
        contour(b, [(.30, .301), (.344, .298), (.333, .328), (.31, .33)], smooth=0)
        for i in range(7):
            twig(c, rng, 610 + i * 86, 790, rng.uniform(169, 245), rng.uniform(-2, -1.25), 5, False)
    elif name == "snow_pines":
        pines(a, rng, True)
        pines(b, rng, False)
    elif name == "bare_branches":
        for i in range(6):
            twig(a, rng, rng.randrange(W), H * 1.04, rng.uniform(120, 250), rng.uniform(-2.4, -.8), 7, False)
        twig(b, rng, -32, H * .83, 270, -.65, 8, False)
        twig(b, rng, W + 45, H * .21, 191, 3.24, 7, False)
    elif name == "ballroom_chandelier":
        # Channel A: wrought-iron chandelier silhouette & sweeping curved arms
        cx = W // 2
        cv2.line(a, (cx, -20), (cx, int(H * .44)), 235, 7, cv2.LINE_AA)
        for tier_y, span_x, n_arms in ((.24, .18, 5), (.34, .29, 7)):
            ty = int(H * tier_y)
            cv2.ellipse(a, (cx, ty), (int(W * span_x * .42), 14), 0, 0, 360, 220, 4, cv2.LINE_AA)
            for k in range(n_arms):
                frac = (k / max(1, n_arms - 1)) * 2.0 - 1.0
                ax = int(cx + frac * W * span_x)
                pts = []
                for s in np.linspace(0, 1, 20):
                    px = cx + (ax - cx) * s
                    py = ty + 38 * math.sin(s * math.pi) - 22 * s * s
                    pts.append([int(px), int(py)])
                cv2.polylines(a, [np.int32(pts)], False, 235, 4, cv2.LINE_AA)
                # Candle & glowing tip on Channel B
                cv2.rectangle(a, (ax - 4, int(ty - 32)), (ax + 4, int(ty - 10)), 215, -1)
                cv2.circle(b, (ax, int(ty - 38)), 16, 255, -1, cv2.LINE_AA)
                # Crystal garlands draped beneath
                for drop in range(3):
                    gx = int(cx + frac * W * span_x * (.45 + drop * .22))
                    gy = int(ty + 26 + abs(frac) * 18 + drop * 11)
                    cv2.circle(b, (gx, gy), rng.randint(4, 9), rng.randint(155, 240), -1, cv2.LINE_AA)
        b = cv2.GaussianBlur(b, (0, 0), 5.0)
        # Channel C: tall arched ballroom windows & flanking velvet curtains
        for wx in (.17, .83):
            x0, x1 = int(W * (wx - .08)), int(W * (wx + .08))
            cv2.rectangle(c, (x0, int(H * .24)), (x1, int(H * .82)), 210, -1)
            cv2.ellipse(c, (int(W * wx), int(H * .24)), (int(W * .08), int(H * .11)), 0, 180, 360, 210, -1, cv2.LINE_AA)
            # Mullion grid cuts
            cv2.line(c, (int(W * wx), int(H * .12)), (int(W * wx), int(H * .82)), 30, 5)
            for my in (.35, .52, .68):
                cv2.line(c, (x0, int(H * my)), (x1, int(H * my)), 30, 5)
        c = cv2.GaussianBlur(c, (0, 0), 4.0)
    elif name == "rose_doorway":
        # Channel A: tall dark architectural doorway jambs (door slightly ajar on left-center)
        contour(a, [(-.05, -.05), (.39, -.05), (.39, 1.05), (-.05, 1.05)], shade=245, smooth=0)
        contour(a, [(.66, -.05), (1.05, -.05), (1.05, 1.05), (.66, 1.05)], shade=245, smooth=0)
        # Slightly angled ajar door slab casting a tall bright sliver gap
        contour(a, [(.39, .08), (.52, .12), (.52, .94), (.39, 1.02)], shade=215, smooth=0)
        # Channel B: glowing doorway slit & dramatic oblique light trapezoid on floor
        contour(b, [(.52, .08), (.66, .08), (.66, .84), (.52, .84)], shade=255, smooth=0)
        contour(b, [(.52, .84), (.66, .84), (.92, 1.06), (.22, 1.06)], shade=195, smooth=1)
        b = cv2.GaussianBlur(b, (0, 0), 9.0)
        # Channel C: drifting dark rose petals & thorny stem silhouette crossing the light shaft
        for _ in range(28):
            px = int(W * rng.uniform(.26, .82))
            py = int(H * rng.uniform(.14, .88))
            rx, ry = rng.randint(6, 18), rng.randint(4, 11)
            cv2.ellipse(c, (px, py), (rx, ry), rng.randrange(180), 0, 360, rng.randint(150, 245), -1, cv2.LINE_AA)
        twig(c, rng, W * .20, H * .95, 190, -1.08, 4, True)
    elif name == "empty_hallway_floor":
        # Low-angle "passed out on the floor" POV: perspective floorboards + slanted window light
        vp_x, vp_y = int(W * .50), int(H * .44)
        # Channel A: receding floorboards & walls
        for k in range(-9, 10):
            bx = int(W * (.50 + k * .145))
            cv2.line(a, (vp_x, vp_y), (bx, H + 40), 195, 2, cv2.LINE_AA)
        for row in np.geomspace(18, H * .58, 12):
            y = int(vp_y + row)
            cv2.line(a, (0, y), (W, y), 130, 1, cv2.LINE_AA)
        # Distant doorway arch at vanishing point
        cv2.rectangle(a, (vp_x - 52, vp_y - 165), (vp_x + 52, vp_y), 255, -1)
        # Channel B: slanted cold moonlight window patch projected across floor
        contour(b, [(.18, .54), (.55, .51), (.88, .92), (.12, .98)], shade=235, smooth=1)
        # Dark window cross-bars bisecting floor light
        cv2.line(b, (int(W * .35), int(H * .51)), (int(W * .48), int(H * .99)), 15, 16, cv2.LINE_AA)
        cv2.line(b, (int(W * .15), int(H * .72)), (int(W * .76), int(H * .68)), 15, 14, cv2.LINE_AA)
        b = cv2.GaussianBlur(b, (0, 0), 8.0)
        # Channel C: dark foreground side walls framing the hallway
        contour(c, [(-.05, -.05), (.34, -.05), (.44, .44), (.20, 1.05), (-.05, 1.05)], shade=240, smooth=0)
        contour(c, [(.66, -.05), (1.05, -.05), (1.05, 1.05), (.80, 1.05), (.56, .44)], shade=240, smooth=0)
    return np.ascontiguousarray(np.dstack([a, b, c]))
