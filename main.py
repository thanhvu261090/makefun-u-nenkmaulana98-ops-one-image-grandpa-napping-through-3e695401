#!/usr/bin/env python3
"""One image: grandpa napping through his own surprise birthday party.

Pure standard-library procedural illustration, 1024x1024 PNG.
The joke in one glance: a calm sleeper in the middle, a celebration
frozen mid-shout all around him. No text in the image:
even the cat on the rug is asleep in its own party hat.
Writes entry.png into $MAKEFUN_OUTPUT_DIR (default /output).
"""
import math
import os
import struct
import zlib

W = H = 1024
px = bytearray(W * H * 3)


def blend(x, y, color, alpha=1.0):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        if alpha >= 1.0:
            px[i], px[i + 1], px[i + 2] = color
        else:
            px[i] = int(px[i] * (1 - alpha) + color[0] * alpha)
            px[i + 1] = int(px[i + 1] * (1 - alpha) + color[1] * alpha)
            px[i + 2] = int(px[i + 2] * (1 - alpha) + color[2] * alpha)


def rect(x0, y0, x1, y1, color, alpha=1.0):
    for y in range(max(0, y0), min(H, y1)):
        for x in range(max(0, x0), min(W, x1)):
            blend(x, y, color, alpha)


def ellipse(cx, cy, rx, ry, color, alpha=1.0, rot=0.0):
    r = int(math.hypot(rx, ry)) + 2
    c, s = math.cos(rot), math.sin(rot)
    for y in range(max(0, cy - r), min(H, cy + r + 1)):
        for x in range(max(0, cx - r), min(W, cx + r + 1)):
            dx, dy = x - cx, y - cy
            u = dx * c + dy * s
            v = -dx * s + dy * c
            if (u / rx) ** 2 + (v / ry) ** 2 <= 1.0:
                blend(x, y, color, alpha)


def circle(cx, cy, r, color, alpha=1.0):
    ellipse(cx, cy, r, r, color, alpha)


def poly(points, color, alpha=1.0):
    ys = [p[1] for p in points]
    for y in range(max(0, min(ys)), min(H, max(ys) + 1)):
        nodes = []
        n = len(points)
        for i in range(n):
            x1, y1 = points[i]
            x2, y2 = points[(i + 1) % n]
            if (y1 <= y < y2) or (y2 <= y < y1):
                nodes.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
        nodes.sort()
        for i in range(0, len(nodes) - 1, 2):
            for x in range(max(0, int(nodes[i])), min(W, int(nodes[i + 1]) + 1)):
                blend(x, y, color, alpha)


def line(x1, y1, x2, y2, width, color, alpha=1.0):
    steps = max(2, int(math.hypot(x2 - x1, y2 - y1) * 2))
    for i in range(steps + 1):
        t = i / steps
        circle(int(x1 + (x2 - x1) * t), int(y1 + (y2 - y1) * t),
               max(1, int(width / 2)), color, alpha)


def arc(cx, cy, rx, ry, a0, a1, width, color, alpha=1.0):
    steps = 160
    prev = None
    for i in range(steps + 1):
        a = a0 + (a1 - a0) * i / steps
        p = (int(cx + rx * math.cos(a)), int(cy + ry * math.sin(a)))
        if prev:
            line(prev[0], prev[1], p[0], p[1], width, color, alpha)
        prev = p


def curve(points, width, color, alpha=1.0):
    for a, b in zip(points, points[1:]):
        line(a[0], a[1], b[0], b[1], width, color, alpha)


def rrect(x0, y0, x1, y1, r, color, alpha=1.0):
    rect(x0 + r, y0, x1 - r, y1, color, alpha)
    rect(x0, y0 + r, x1, y1 - r, color, alpha)
    for cx, cy in ((x0 + r, y0 + r), (x1 - r, y0 + r),
                   (x0 + r, y1 - r), (x1 - r, y1 - r)):
        circle(cx, cy, r, color, alpha)


# palette
INK = (74, 48, 38)
SKIN = (246, 196, 152)
SKIN_D = (232, 168, 122)
WHITE = (255, 252, 244)
RED = (222, 74, 74)
TEAL = (52, 160, 158)
YELLOW = (250, 196, 64)
PINK = (244, 130, 168)
PURPLE = (146, 104, 196)
GREEN = (96, 184, 104)
BLUE = (84, 140, 220)
ORANGE = (244, 146, 62)


def background():
    for y in range(H):
        if y < 780:
            t = y / 780
            c = tuple(int(a + (b - a) * t) for a, b in
                      zip((252, 236, 204), (246, 214, 168)))
        else:
            c = (182, 122, 74)
        rect(0, y, W, y + 1, c)
    rect(0, 756, W, 782, (255, 248, 230))
    for y in (852, 928):
        rect(0, y, W, y + 5, (152, 96, 54), 0.55)
    # rug under the chair
    ellipse(512, 916, 430, 96, (198, 84, 76))
    ellipse(512, 916, 388, 80, (238, 176, 118))
    ellipse(512, 916, 330, 62, (250, 226, 178))
    # bunting across the top, sagging in two swags
    cols = [RED, YELLOW, TEAL, PINK, PURPLE, GREEN, ORANGE, BLUE]
    for swag, (x0, x1) in enumerate(((0, 512), (512, 1024))):
        pts = []
        for i in range(41):
            t = i / 40
            x = int(x0 + (x1 - x0) * t)
            y = int(18 + 92 * math.sin(math.pi * t))
            pts.append((x, y))
        curve(pts, 5, (150, 104, 70))
        for k in range(8):
            t = (k + 0.5) / 8
            x = int(x0 + (x1 - x0) * t)
            y = int(18 + 92 * math.sin(math.pi * t))
            poly([(x - 34, y), (x + 34, y), (x, y + 66)],
                 cols[(k + swag * 3) % len(cols)])


def balloon(cx, cy, rx, ry, color, dark):
    # string first, wavy down
    pts = [(cx, cy + ry + 12)]
    for i in range(1, 7):
        pts.append((cx + int(16 * math.sin(i * 1.4)), cy + ry + 12 + i * 34))
    curve(pts, 4, (140, 110, 84))
    poly([(cx - 10, cy + ry - 2), (cx + 10, cy + ry - 2), (cx, cy + ry + 16)], dark)
    ellipse(cx, cy, rx, ry, color)
    ellipse(cx - rx // 3, cy - ry // 3, rx // 4, ry // 3, WHITE, 0.55, rot=-0.5)


def balloons():
    balloon(84, 238, 62, 78, RED, (178, 52, 52))
    balloon(168, 180, 54, 68, TEAL, (36, 122, 120))
    balloon(66, 392, 48, 60, YELLOW, (206, 154, 36))
    balloon(940, 238, 62, 78, PURPLE, (112, 76, 160))
    balloon(856, 180, 54, 68, PINK, (206, 96, 136))
    balloon(958, 392, 48, 60, GREEN, (66, 144, 76))


def party_hat(cx, cy, w, h, color, stripe, tilt=0.0):
    # cone with stripes and a pompom; tilt shifts the tip sideways
    tip = (cx + int(tilt), cy - h)
    poly([(cx - w, cy), (cx + w, cy), tip], color)
    for f in (0.32, 0.58, 0.82):
        y = int(cy - h * f)
        half = int(w * (1 - f))
        tx = int(cx + tilt * f)
        line(tx - half, y, tx + half, y, 9, stripe, 0.9)
    circle(tip[0], tip[1], 15, WHITE)
    ellipse(cx, cy, w, 10, stripe)


def armchair():
    # big squashy chair, centre stage
    ellipse(512, 900, 300, 44, (90, 52, 30), 0.30)
    rrect(318, 300, 706, 800, 96, (146, 66, 58))          # back, dark rim
    rrect(336, 318, 688, 792, 84, (186, 92, 76))          # back
    rrect(368, 350, 656, 700, 70, (204, 112, 92))         # inner back
    for dx in (-120, 0, 120):                              # tuft buttons
        for dy in (430, 540):
            circle(512 + dx, dy, 9, (160, 76, 62))
    rrect(352, 660, 672, 812, 48, (196, 102, 84))         # seat cushion
    rrect(352, 660, 672, 716, 40, (216, 128, 104))
    # rolled arms
    for sx in (-1, 1):
        cx = 512 + sx * 196
        rrect(cx - 62, 560, cx + 62, 830, 56, (160, 76, 64))
        ellipse(cx, 566, 66, 48, (196, 104, 86))
        ellipse(cx, 560, 44, 30, (220, 138, 112))
    # little wooden feet
    for fx in (380, 612):
        poly([(fx, 826), (fx + 34, 826), (fx + 28, 876), (fx + 6, 876)],
             (122, 76, 44))


def grandpa():
    cx = 512
    # legs: thighs out over the seat edge, shins down, slippers up (seated!)
    for sx in (-1, 1):
        poly([(cx + sx * 20, 706), (cx + sx * 132, 700),
              (cx + sx * 148, 766), (cx + sx * 34, 778)], (96, 110, 140))
        poly([(cx + sx * 84, 752), (cx + sx * 148, 752),
              (cx + sx * 146, 858), (cx + sx * 88, 858)], (86, 100, 130))
        ellipse(cx + sx * 120, 868, 54, 26, (150, 88, 60), rot=sx * 0.2)
        ellipse(cx + sx * 142, 855, 30, 18, (196, 128, 88), rot=sx * 0.2)
    # round belly in a cosy cardigan
    ellipse(cx, 612, 148, 152, (84, 138, 118))
    ellipse(cx, 636, 118, 122, (104, 162, 136))
    line(cx, 500, cx, 742, 7, (62, 110, 92))
    for by in (560, 616, 672):
        circle(cx, by, 9, (240, 220, 170))
    # arms folded, hands resting clasped on the belly
    for sx in (-1, 1):
        curve([(cx + sx * 128, 540), (cx + sx * 150, 640),
               (cx + sx * 66, 700)], 56, (76, 128, 108))
    ellipse(cx - 30, 698, 42, 26, SKIN, rot=0.4)
    ellipse(cx + 30, 698, 42, 26, SKIN_D, rot=-0.4)
    for i in range(4):
        line(cx - 52 + i * 16, 686, cx - 46 + i * 16, 710, 5, SKIN_D)
    # head tilted to his left, fast asleep
    hx, hy = cx - 26, 408
    ellipse(hx, hy + 66, 44, 30, SKIN_D)                    # neck/chin shadow
    circle(hx - 88, hy + 6, 24, SKIN)                       # ears
    circle(hx + 88, hy + 6, 24, SKIN)
    ellipse(hx, hy, 92, 98, SKIN)
    # white hair: puffs at the sides, bald on top
    for dx, dy, r in ((-84, -34, 34), (-92, 14, 30), (84, -34, 34),
                      (92, 14, 30), (-58, -72, 26), (58, -72, 26)):
        circle(hx + dx, hy + dy, r, WHITE)
    ellipse(hx, hy - 62, 62, 40, SKIN)                      # bald dome
    # party hat slipped right down over his forehead, tip flopped
    party_hat(hx + 30, hy - 52, 56, 104, RED, YELLOW, tilt=64)
    # bushy white eyebrows, peacefully raised
    for sx in (-1, 1):
        arc(hx + sx * 38, hy - 6, 30, 16, math.radians(195),
            math.radians(345), 13, WHITE)
    # closed eyes: calm downward curves
    for sx in (-1, 1):
        arc(hx + sx * 38, hy + 14, 26, 16, math.radians(15),
            math.radians(165), 8, INK)
    # big nose, rosy cheeks
    ellipse(hx, hy + 40, 20, 26, SKIN_D)
    ellipse(hx - 62, hy + 44, 24, 15, PINK, 0.5)
    ellipse(hx + 62, hy + 44, 24, 15, PINK, 0.5)
    # white moustache + small open snoring mouth under it
    ellipse(hx - 30, hy + 72, 38, 17, WHITE, rot=0.35)
    ellipse(hx + 30, hy + 72, 38, 17, WHITE, rot=-0.35)
    ellipse(hx, hy + 92, 15, 19, (128, 62, 58))
    ellipse(hx, hy + 100, 9, 9, (196, 110, 110))
    # Zzz drifting up from his head (drawn as letterforms, no other text)
    def zed(x, y, s, color):
        line(x, y, x + s, y, 9, color)
        line(x + s, y, x, y + s, 9, color)
        line(x, y + s, x + s, y + s, 9, color)
    zed(hx + 116, hy - 58, 34, (110, 130, 190))
    zed(hx + 162, hy - 122, 48, (92, 114, 182))
    zed(hx + 224, hy - 206, 66, (74, 98, 174))


def face(hx, hy, r, look=1, mouth="o"):
    # wide startled eyes glancing toward grandpa (look = direction)
    for sx in (-1, 1):
        ex = hx + sx * int(r * 0.38)
        ellipse(ex, hy - int(r * 0.08), int(r * 0.20), int(r * 0.24), WHITE)
        circle(ex + look * int(r * 0.08), hy - int(r * 0.08),
               max(4, int(r * 0.09)), INK)
        arc(ex, hy - int(r * 0.34), int(r * 0.22), int(r * 0.14),
            math.radians(200), math.radians(340), 7, INK)
    ellipse(hx, hy + int(r * 0.16), int(r * 0.10), int(r * 0.14), SKIN_D)
    ellipse(hx - int(r * 0.58), hy + int(r * 0.30), int(r * 0.20),
             int(r * 0.12), PINK, 0.55)
    ellipse(hx + int(r * 0.58), hy + int(r * 0.30), int(r * 0.20),
             int(r * 0.12), PINK, 0.55)
    if mouth == "o":
        ellipse(hx, hy + int(r * 0.52), int(r * 0.14), int(r * 0.18),
                 (128, 62, 58))
    elif mouth == "grin":
        arc(hx, hy + int(r * 0.34), int(r * 0.30), int(r * 0.26),
            math.radians(15), math.radians(165), 8, INK)


def cake(cx, cy):
    # tray held out toward grandpa, two layers, lit candles
    ellipse(cx, cy + 96, 118, 20, (196, 200, 208))
    ellipse(cx, cy + 90, 118, 20, (228, 232, 238))
    rrect(cx - 92, cy + 30, cx + 92, cy + 92, 14, (246, 168, 190))
    rrect(cx - 92, cy + 30, cx + 92, cy + 52, 12, WHITE)
    for dx in (-70, -35, 0, 35, 70):  # icing drips
        ellipse(cx + dx, cy + 56, 13, 16, WHITE)
    rrect(cx - 64, cy - 26, cx + 64, cy + 34, 14, (250, 196, 120))
    rrect(cx - 64, cy - 26, cx + 64, cy - 6, 12, (244, 130, 168))
    for dx in (-46, -16, 16, 46):
        ellipse(cx + dx, cy - 2, 11, 14, (244, 130, 168))
    for dx, col in ((-40, TEAL), (-14, RED), (14, PURPLE), (40, BLUE)):
        rect(cx + dx - 5, cy - 66, cx + dx + 5, cy - 24, col)
        ellipse(cx + dx, cy - 80, 9, 15, (252, 176, 52))
        ellipse(cx + dx, cy - 76, 4, 8, (255, 232, 150))
    for dx in (-78, 78):  # cherries
        circle(cx + dx, cy + 24, 12, (206, 44, 62))
        circle(cx + dx - 4, cy + 19, 4, WHITE, 0.8)


def woman_with_cake():
    hx, hy = 196, 452
    # dress
    poly([(hx - 46, hy + 78), (hx + 52, hy + 78),
          (hx + 96, hy + 372), (hx - 92, hy + 372)], PURPLE)
    poly([(hx - 46, hy + 78), (hx + 52, hy + 78),
          (hx + 70, hy + 240), (hx - 64, hy + 240)], (164, 126, 212))
    for dx, dy in ((-40, 300), (24, 330), (-6, 262), (48, 282)):
        circle(hx + dx, hy + dy, 10, (226, 206, 250), 0.8)
    # legs + shoes peeking under the dress
    for sx in (-1, 1):
        rect(hx + sx * 34 - 13, hy + 366, hx + sx * 34 + 13, hy + 428, SKIN)
        ellipse(hx + sx * 38, hy + 436, 30, 14, (120, 70, 140))
    # both arms stretched out under the tray, holding the cake to grandpa
    curve([(hx + 36, hy + 128), (hx + 104, hy + 214), (hx + 150, hy + 262)],
          32, SKIN_D)
    curve([(hx + 44, hy + 104), (hx + 122, hy + 190), (hx + 196, hy + 254)],
          32, SKIN)
    curve([(hx + 40, hy + 112), (hx + 88, hy + 156)], 46, PURPLE)
    ellipse(hx + 158, hy + 266, 24, 15, SKIN_D, rot=0.3)
    ellipse(hx + 208, hy + 258, 24, 15, SKIN, rot=-0.2)
    # hair: brown bob
    circle(hx, hy - 8, 76, (110, 66, 42))
    ellipse(hx - 66, hy + 44, 26, 58, (110, 66, 42))
    ellipse(hx + 66, hy + 44, 26, 58, (110, 66, 42))
    circle(hx, hy, 64, SKIN)
    arc(hx, hy - 18, 62, 52, math.radians(180), math.radians(360), 30,
        (110, 66, 42))
    party_hat(hx - 22, hy - 62, 44, 88, TEAL, YELLOW, tilt=-26)
    face(hx, hy, 64, look=1, mouth="o")
    cake(hx + 142, hy + 168)
    # fingertips curled under the tray edge, so the hold reads
    ellipse(hx + 92, hy + 272, 26, 14, SKIN_D, rot=0.25)
    ellipse(hx + 196, hy + 272, 26, 14, SKIN, rot=-0.25)


def man_shushing():
    hx, hy = 828, 452
    # trousers + shoes
    for sx in (-1, 1):
        poly([(hx + sx * 8, hy + 250), (hx + sx * 62, hy + 250),
              (hx + sx * 66, hy + 424), (hx + sx * 16, hy + 424)],
             (70, 84, 116))
        ellipse(hx + sx * 46, hy + 436, 34, 15, (84, 54, 40))
    # shirt
    rrect(hx - 78, hy + 70, hx + 78, hy + 268, 36, BLUE)
    rrect(hx - 78, hy + 70, hx + 78, hy + 130, 36, (108, 162, 232))
    for by in (150, 196, 242):
        circle(hx, hy + by, 7, WHITE)
    # far arm thrown up mid-cheer, frozen
    curve([(hx + 66, hy + 104), (hx + 126, hy + 40), (hx + 138, hy - 44)],
          38, SKIN)
    curve([(hx + 66, hy + 104), (hx + 102, hy + 66)], 48, BLUE)
    circle(hx + 140, hy - 56, 22, SKIN)
    for dx in (-14, 0, 14):
        line(hx + 140 + dx, hy - 70, hx + 142 + dx, hy - 96, 9, SKIN)
    # near arm bent up: finger pressed to lips, SHHH
    curve([(hx - 66, hy + 110), (hx - 108, hy + 200)], 48, BLUE)
    curve([(hx - 108, hy + 200), (hx - 36, hy + 78)], 34, SKIN)
    # head
    circle(hx - 62, hy + 4, 18, SKIN)
    circle(hx + 62, hy + 4, 18, SKIN)
    circle(hx, hy, 66, SKIN)
    arc(hx, hy - 14, 64, 56, math.radians(185), math.radians(355), 34,
        (58, 44, 38))
    party_hat(hx + 24, hy - 64, 44, 88, ORANGE, TEAL, tilt=28)
    face(hx, hy, 66, look=-1, mouth="none")
    # the shushing hand over the mouth, one finger up (outlined to read)
    ellipse(hx - 14, hy + 52, 32, 26, SKIN_D, rot=0.3)
    ellipse(hx - 14, hy + 50, 27, 21, SKIN, rot=0.3)
    line(hx - 20, hy + 58, hx - 24, hy + 2, 19, SKIN_D)
    line(hx - 20, hy + 58, hx - 24, hy + 2, 13, SKIN)
    circle(hx - 24, hy, 10, SKIN_D)
    circle(hx - 24, hy, 7, SKIN)
    for i in range(3):  # curled fingers
        arc(hx - 2 + i * 13, hy + 58, 8, 10, math.radians(0),
            math.radians(180), 5, SKIN_D)


def kid_left():
    hx, hy = 142, 806
    poly([(hx - 34, hy + 52), (hx + 38, hy + 52),
          (hx + 66, hy + 168), (hx - 64, hy + 168)], GREEN)
    for sx in (-1, 1):
        ellipse(hx + sx * 34, hy + 178, 26, 13, RED)
    # arms up, both hands clamped over the mouth
    curve([(hx - 44, hy + 84), (hx - 70, hy + 40), (hx - 26, hy + 30)],
          28, SKIN)
    curve([(hx + 46, hy + 84), (hx + 68, hy + 38), (hx + 26, hy + 30)],
          28, SKIN)
    circle(hx, hy, 54, SKIN)
    arc(hx, hy - 12, 52, 44, math.radians(180), math.radians(360), 28,
        (70, 46, 30))
    party_hat(hx + 16, hy - 50, 38, 76, YELLOW, RED, tilt=22)
    face(hx, hy, 54, look=1, mouth="none")
    ellipse(hx - 16, hy + 34, 24, 18, SKIN, rot=0.4)
    ellipse(hx + 16, hy + 34, 24, 18, SKIN_D, rot=-0.4)
    for i in range(3):
        line(hx - 30 + i * 13, hy + 24, hx - 26 + i * 13, hy + 44, 4, SKIN_D)


def kid_right():
    hx, hy = 882, 806
    poly([(hx - 38, hy + 52), (hx + 34, hy + 52),
          (hx + 64, hy + 168), (hx - 66, hy + 168)], RED)
    for sx in (-1, 1):
        ellipse(hx + sx * 34, hy + 178, 26, 13, BLUE)
    # arm holding a party horn to the lips, about to blow it at grandpa
    curve([(hx - 46, hy + 84), (hx - 72, hy + 44), (hx - 30, hy + 34)],
          28, SKIN)
    curve([(hx + 46, hy + 84), (hx + 76, hy + 30)], 28, SKIN)
    circle(hx + 80, hy + 22, 16, SKIN)
    circle(hx, hy, 54, SKIN)
    # curly hair puffs
    for dx, dy in ((-40, -30), (-14, -46), (16, -46), (42, -28)):
        circle(hx + dx, hy + dy, 22, (44, 34, 30))
    party_hat(hx - 14, hy - 56, 38, 76, PINK, TEAL, tilt=-24)
    face(hx, hy, 54, look=-1, mouth="none")
    # puffed cheeks + horn pointing at grandpa, unblown
    ellipse(hx - 34, hy + 32, 22, 18, SKIN)
    ellipse(hx + 30, hy + 34, 18, 15, SKIN)
    ellipse(hx - 8, hy + 36, 10, 8, (150, 84, 72))
    poly([(hx - 14, hy + 30), (hx - 14, hy + 44),
          (hx - 104, hy + 66), (hx - 104, hy + 8)], YELLOW)
    poly([(hx - 58, hy + 20), (hx - 44, hy + 22),
          (hx - 44, hy + 52), (hx - 58, hy + 54)], RED)
    ellipse(hx - 104, hy + 37, 10, 30, ORANGE)
    circle(hx - 26, hy + 40, 15, SKIN)


def sleeping_cat():
    # second joke, noticed later: the cat is asleep too, in a party hat
    cx, cy = 512, 946
    ellipse(cx, cy + 26, 104, 30, (90, 52, 30), 0.25)
    ellipse(cx, cy, 96, 40, ORANGE)
    ellipse(cx - 6, cy - 8, 78, 30, (246, 168, 80))
    for dx in (-52, -20, 14, 46):
        line(cx + dx, cy - 34, cx + dx + 6, cy - 12, 8, (196, 102, 28), 0.8)
    # tail curled round the front
    arc(cx, cy - 2, 102, 42, math.radians(20), math.radians(160), 20,
        (232, 138, 46))
    # head resting on paws, eyes shut
    hx, hy = cx - 88, cy - 14
    poly([(hx - 30, hy - 18), (hx - 38, hy - 52), (hx - 6, hy - 34)], ORANGE)
    poly([(hx + 26, hy - 22), (hx + 30, hy - 54), (hx + 44, hy - 24)], ORANGE)
    circle(hx, hy, 40, (246, 168, 80))
    party_hat(hx + 10, hy - 36, 30, 62, TEAL, PINK, tilt=20)
    for sx in (-1, 1):
        arc(hx + sx * 17, hy + 2, 12, 8, math.radians(15),
            math.radians(165), 5, INK)
    poly([(hx - 6, hy + 14), (hx + 6, hy + 14), (hx, hy + 21)],
         (226, 104, 118))
    ellipse(hx - 20, hy + 36, 26, 13, (255, 243, 214))
    ellipse(hx + 28, hy + 36, 26, 13, (255, 243, 214))


def confetti():
    # frozen mid-air all around the chair, none of it landing on grandpa
    cols = [RED, YELLOW, TEAL, PINK, PURPLE, GREEN, BLUE, ORANGE]
    spots = [(268, 300), (330, 212), (430, 168), (618, 158), (712, 224),
             (764, 318), (238, 560), (786, 566), (300, 688), (724, 692),
             (196, 330), (832, 338), (386, 252), (656, 262), (512, 196),
             (262, 452), (762, 452), (350, 806), (676, 810), (452, 852),
             (588, 848), (160, 640), (864, 644), (540, 128), (404, 118)]
    for i, (x, y) in enumerate(spots):
        c = cols[i % len(cols)]
        if i % 3 == 0:
            circle(x, y, 8, c)
        elif i % 3 == 1:
            a = i * 0.9
            line(int(x - 13 * math.cos(a)), int(y - 13 * math.sin(a)),
                 int(x + 13 * math.cos(a)), int(y + 13 * math.sin(a)), 9, c)
        else:
            poly([(x, y - 11), (x + 10, y + 8), (x - 10, y + 8)], c)


def draw():
    background()
    balloons()
    armchair()
    grandpa()
    woman_with_cake()
    man_shushing()
    kid_left()
    kid_right()
    sleeping_cat()
    confetti()


def write_png(path):
    raw = bytearray()
    stride = W * 3
    for y in range(H):
        raw.append(0)
        raw.extend(px[y * stride:(y + 1) * stride])

    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data
                + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))

    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
           + chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(png)


def main():
    out = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out, exist_ok=True)
    draw()
    path = os.path.join(out, "entry.png")
    write_png(path)
    print("wrote", path)


if __name__ == "__main__":
    main()
