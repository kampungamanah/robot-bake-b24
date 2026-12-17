#!/usr/bin/env python3
"""Robot Bake - a tiny earnest kitchen robot, flour-dusted, proudly
presenting a hilariously lopsided sourdough loaf.

Pure Python stdlib. Draws a deterministic 1024x1024 scene into an RGB
pixel buffer with hand-rolled shape primitives (ellipses, rounded
rectangles, thick lines, polygons, alpha blends), then encodes a PNG
with zlib/struct. No third-party code, no randomness, no assets.

Scene inventory (one clear comic idea, readable at thumbnail size):
  1  round robot head with a dark face screen
  2  big glossy proud eyes looking toward the tall side of the loaf
  3  wide proud grin, rosy cheek lights, raised brows
  4  tilted chef hat with three puffs
  5  flour puffs on hat, cheek, arms, apron and in the air (14 clusters)
  6  teal apron with a heart pocket and a flour hand-smear
  7  two stubby arms holding a silver tray forward, ta-da style
  8  sourdough loaf: one huge tall dome on the left
  9  the other side collapsed flat, drooping over the tray edge
 10  three pale score slashes, flour dusting and a crack on the crust
 11  warm kitchen: arched window with morning light and curtains
 12  hanging pans and a shelf of jars
 13  wooden counter, flour sack with a spill, rolling pin
 14  heart-shaped steam curl and gold sparkles over the loaf
"""
import os
import struct
import sys
import zlib

W = H = 1024
buf = bytearray(W * H * 3)


def clamp(v, lo=0, hi=255):
    return lo if v < lo else hi if v > hi else int(v)


def put(x, y, c):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        buf[i], buf[i + 1], buf[i + 2] = c[0], c[1], c[2]


def blend(x, y, c, a):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        buf[i] = clamp(buf[i] * (1 - a) + c[0] * a)
        buf[i + 1] = clamp(buf[i + 1] * (1 - a) + c[1] * a)
        buf[i + 2] = clamp(buf[i + 2] * (1 - a) + c[2] * a)


def fill(c):
    row = bytes(c) * W
    for y in range(H):
        buf[y * W * 3:(y + 1) * W * 3] = row


def vgrad(y0, y1, top, bot):
    for y in range(max(0, y0), min(H, y1)):
        t = (y - y0) / max(1, y1 - y0)
        c = tuple(clamp(top[i] + (bot[i] - top[i]) * t) for i in range(3))
        row = bytes(c) * W
        buf[y * W * 3:(y + 1) * W * 3] = row


def rect(x0, y0, x1, y1, c):
    x0, x1 = max(0, int(x0)), min(W, int(x1))
    for y in range(max(0, int(y0)), min(H, int(y1))):
        i = (y * W + x0) * 3
        buf[i:i + (x1 - x0) * 3] = bytes(c) * (x1 - x0)


def ellipse(cx, cy, rx, ry, c, a=1.0):
    x0, x1 = int(cx - rx), int(cx + rx) + 1
    y0, y1 = int(cy - ry), int(cy + ry) + 1
    for y in range(max(0, y0), min(H, y1)):
        dy = (y - cy) / ry
        if dy * dy >= 1:
            continue
        dx = rx * (1 - dy * dy) ** 0.5
        xs, xe = int(cx - dx), int(cx + dx)
        if a >= 1.0:
            xs, xe = max(0, xs), min(W - 1, xe)
            i = (y * W + xs) * 3
            buf[i:i + (xe - xs + 1) * 3] = bytes(c) * (xe - xs + 1)
        else:
            for x in range(max(0, xs), min(W, xe + 1)):
                blend(x, y, c, a)


def ellipse_grad(cx, cy, rx, ry, light, dark, lx=-0.35, ly=-0.45):
    """Ellipse shaded from a light direction (soft 3D form)."""
    x0, x1 = int(cx - rx), int(cx + rx) + 1
    y0, y1 = int(cy - ry), int(cy + ry) + 1
    for y in range(max(0, y0), min(H, y1)):
        dy = (y - cy) / ry
        if dy * dy >= 1:
            continue
        dx = rx * (1 - dy * dy) ** 0.5
        for x in range(max(0, int(cx - dx)), min(W, int(cx + dx) + 1)):
            nx = (x - cx) / rx
            ny = dy
            d = (nx - lx) ** 2 + (ny - ly) ** 2
            t = min(1.0, d ** 0.5 * 0.85)
            c = tuple(clamp(light[i] + (dark[i] - light[i]) * t) for i in range(3))
            put(x, y, c)


def ellipse_outline(cx, cy, rx, ry, c, thick=7):
    ellipse(cx, cy, rx, ry, c)
    # inner fill happens in caller order; this helper only stamps rim dots
    steps = max(48, int(2 * 3.14159 * max(rx, ry) / 3))
    for s in range(steps):
        ang = 2 * 3.14159 * s / steps
        x = cx + rx * _cos(ang)
        y = cy + ry * _sin(ang)
        ellipse(x, y, thick / 2, thick / 2, c)


def _sin(v):
    # small deterministic trig via math would be fine; keep stdlib math
    import math
    return math.sin(v)


def _cos(v):
    import math
    return math.cos(v)


def rrect(x0, y0, x1, y1, r, c, a=1.0):
    rect(x0 + r, y0, x1 - r, y1, c) if a >= 1 else None
    if a >= 1.0:
        rect(x0, y0 + r, x1, y1 - r, c)
        for cx, cy in ((x0 + r, y0 + r), (x1 - r, y0 + r), (x0 + r, y1 - r), (x1 - r, y1 - r)):
            ellipse(cx, cy, r, r, c)
    else:
        for y in range(max(0, int(y0)), min(H, int(y1))):
            for x in range(max(0, int(x0)), min(W, int(x1))):
                # corner test
                ccx = x0 + r if x < x0 + r else x1 - r if x > x1 - r else x
                ccy = y0 + r if y < y0 + r else y1 - r if y > y1 - r else y
                if (x - ccx) ** 2 + (y - ccy) ** 2 <= r * r or (x0 + r <= x <= x1 - r or y0 + r <= y <= y1 - r):
                    blend(x, y, c, a)


def rrect_outline(x0, y0, x1, y1, r, c, thick=7):
    rrect(x0, y0, x1, y1, r, c)
    # caller draws inner rrect after; outline = difference


def polygon(pts, c, a=1.0):
    ys = [p[1] for p in pts]
    y0, y1 = int(min(ys)), int(max(ys)) + 1
    n = len(pts)
    for y in range(max(0, y0), min(H, y1)):
        xs = []
        for i in range(n):
            x1, yy1 = pts[i]
            x2, yy2 = pts[(i + 1) % n]
            if (yy1 <= y < yy2) or (yy2 <= y < yy1):
                xs.append(x1 + (y - yy1) * (x2 - x1) / (yy2 - yy1))
        xs.sort()
        for k in range(0, len(xs) - 1, 2):
            xs0, xs1 = int(xs[k]), int(xs[k + 1])
            if a >= 1.0:
                xs0, xs1 = max(0, xs0), min(W - 1, xs1)
                if xs1 >= xs0:
                    i = (y * W + xs0) * 3
                    buf[i:i + (xs1 - xs0 + 1) * 3] = bytes(c) * (xs1 - xs0 + 1)
            else:
                for x in range(max(0, xs0), min(W, xs1 + 1)):
                    blend(x, y, c, a)


def line(x0, y0, x1, y1, c, thick=6, a=1.0):
    import math
    dist = max(1, int(math.hypot(x1 - x0, y1 - y0)))
    for s in range(dist + 1):
        t = s / dist
        ellipse(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, thick / 2, thick / 2, c, a)


def arc(cx, cy, rx, ry, a0, a1, c, thick=8):
    import math
    steps = max(24, int(abs(a1 - a0) * max(rx, ry)))
    for s in range(steps + 1):
        ang = a0 + (a1 - a0) * s / steps
        ellipse(cx + rx * math.cos(ang), cy + ry * math.sin(ang), thick / 2, thick / 2, c)


def sparkle(cx, cy, r, c):
    polygon([(cx, cy - r), (cx + r * 0.22, cy - r * 0.22), (cx + r, cy),
             (cx + r * 0.22, cy + r * 0.22), (cx, cy + r),
             (cx - r * 0.22, cy + r * 0.22), (cx - r, cy),
             (cx - r * 0.22, cy - r * 0.22)], c)


def heart(cx, cy, s, c):
    ellipse(cx - s * 0.45, cy - s * 0.2, s * 0.5, s * 0.5, c)
    ellipse(cx + s * 0.45, cy - s * 0.2, s * 0.5, s * 0.5, c)
    polygon([(cx - s * 0.92, cy - s * 0.05), (cx + s * 0.92, cy - s * 0.05), (cx, cy + s)], c)


def flour_puff(cx, cy, s, a=0.95):
    """Cluster of soft white blobs = a dusting of flour."""
    ellipse(cx, cy, s, s * 0.72, (250, 248, 240), a)
    ellipse(cx - s * 0.55, cy + s * 0.12, s * 0.55, s * 0.42, (250, 248, 240), a)
    ellipse(cx + s * 0.55, cy + s * 0.1, s * 0.5, s * 0.4, (250, 248, 240), a)
    ellipse(cx, cy - s * 0.3, s * 0.5, s * 0.38, (255, 253, 246), a)


INK = (74, 44, 28)          # warm brown outline
INK2 = (52, 34, 24)


def draw():
    # ---- warm kitchen wall -------------------------------------------
    vgrad(0, 800, (255, 226, 178), (247, 196, 138))
    # soft vignette glow behind robot
    ellipse(512, 430, 430, 380, (255, 238, 200), 0.55)
    ellipse(512, 430, 300, 270, (255, 244, 214), 0.5)

    # ---- arched window, morning light (upper left) -------------------
    rrect(66, 76, 322, 452, 120, INK)
    rrect(78, 88, 310, 440, 110, (255, 244, 196))
    # sky / sun / hills inside window (polygons clipped to the frame)
    ellipse(150, 170, 42, 42, (255, 205, 84))
    ellipse(150, 170, 30, 30, (255, 222, 120))
    polygon([(84, 436), (84, 360), (150, 318), (220, 344), (304, 310), (304, 436)], (168, 208, 128))
    polygon([(84, 436), (84, 396), (160, 366), (240, 392), (304, 374), (304, 436)], (146, 196, 110))
    rect(186, 96, 200, 436, (140, 92, 52))
    rect(82, 252, 306, 266, (140, 92, 52))
    # curtains
    polygon([(78, 92), (138, 92), (118, 300), (82, 300)], (216, 84, 74))
    polygon([(310, 92), (252, 92), (272, 300), (306, 300)], (216, 84, 74))
    for yy in (140, 200, 260):
        line(86, yy, 128, yy, (255, 236, 210), 5)
        line(300, yy, 260, yy, (255, 236, 210), 5)
    # light rays slanting in
    polygon([(322, 180), (560, 420), (500, 470), (322, 280)], (255, 246, 200), 0.28)
    polygon([(322, 300), (620, 560), (560, 600), (322, 390)], (255, 246, 200), 0.18)

    # ---- hanging pans + shelf (upper right) --------------------------
    rect(700, 96, 980, 110, (120, 76, 44))
    for cx, r, col in ((752, 46, (96, 104, 116)), (850, 56, (74, 82, 96)), (946, 40, (120, 128, 142))):
        line(cx, 110, cx, 140, INK, 6)
        ellipse(cx, 140 + r, r, r, INK)
        ellipse(cx, 140 + r, r - 7, r - 7, col)
        ellipse(cx - r * 0.3, 140 + r - r * 0.3, r * 0.3, r * 0.22, (200, 210, 224))
    # shelf with jars
    rect(694, 330, 984, 348, (146, 96, 56))
    for jx, jc, jh in ((724, (240, 214, 150), 64), (800, (226, 120, 92), 52), (872, (150, 196, 168), 70), (944, (244, 232, 190), 46)):
        rrect(jx - 26, 330 - jh, jx + 26, 330, 8, INK)
        rrect(jx - 20, 330 - jh + 6, jx + 20, 326, 6, jc)
        rect(jx - 22, 330 - jh - 10, jx + 22, 330 - jh + 2, (150, 96, 54))
    # little plant on shelf end
    ellipse(706, 300, 16, 22, (92, 160, 88))
    ellipse(690, 308, 14, 18, (110, 178, 100))

    # ---- counter and floor -------------------------------------------
    rect(0, 792, 1024, 830, (168, 108, 62))
    rect(0, 830, 1024, 1024, (196, 132, 80))
    for yy in (872, 918, 964):
        rect(0, yy, 1024, yy + 5, (164, 102, 58))
    for xx in (120, 420, 700, 920):
        rect(xx, 830, xx + 5, 1024, (164, 102, 58))
    rect(0, 792, 1024, 800, (214, 152, 96))

    # flour sack (left, on counter) + spill
    polygon([(96, 700), (196, 700), (210, 796), (82, 796)], INK)
    polygon([(104, 708), (188, 708), (200, 788), (92, 788)], (244, 232, 200))
    ellipse(146, 706, 48, 16, (255, 252, 242))
    ellipse(146, 748, 30, 20, (216, 120, 92))
    ellipse(146, 748, 18, 12, (244, 232, 200))
    flour_puff(240, 796, 26, 0.9)
    flour_puff(70, 800, 18, 0.85)

    # rolling pin (right, low on the counter, clear of the tray)
    line(828, 822, 958, 806, INK, 24)
    line(828, 822, 958, 806, (222, 170, 110), 16)
    line(810, 824, 834, 822, (150, 96, 54), 10)
    line(952, 807, 978, 805, (150, 96, 54), 10)

    # ---- robot shadow -------------------------------------------------
    ellipse(512, 934, 240, 40, (120, 70, 36), 0.35)

    # ---- robot legs / feet -------------------------------------------
    ellipse(440, 922, 52, 20, INK)
    ellipse(584, 922, 52, 20, INK)
    ellipse(440, 916, 46, 16, (232, 116, 76))
    ellipse(584, 916, 46, 16, (232, 116, 76))
    rect(428, 864, 452, 912, (150, 160, 176))
    rect(572, 864, 596, 912, (150, 160, 176))

    # ---- body ---------------------------------------------------------
    rrect(372, 560, 652, 886, 90, INK)
    rrect(382, 570, 642, 876, 82, (250, 244, 230))
    ellipse(512, 650, 120, 90, (255, 250, 238), 0.8)
    # belly panel + heart light
    ellipse(512, 612, 58, 40, (240, 226, 200))
    heart(512, 610, 20, (238, 96, 92))
    # apron
    polygon([(412, 640), (612, 640), (636, 872), (388, 872)], INK)
    polygon([(422, 650), (602, 650), (624, 862), (400, 862)], (66, 158, 152))
    rect(412, 640, 612, 662, (52, 128, 122))
    # apron pocket with heart (below the tray line so it stays visible)
    rrect(468, 806, 556, 862, 14, (52, 128, 122))
    heart(512, 832, 14, (255, 236, 200))
    # apron straps
    line(430, 646, 470, 586, (52, 128, 122), 14)
    line(594, 646, 554, 586, (52, 128, 122), 14)
    # flour smear + handprint-ish smudge on apron
    flour_puff(452, 706, 22, 0.85)
    flour_puff(572, 728, 16, 0.8)
    ellipse(512, 700, 34, 14, (250, 248, 240), 0.55)

    # ---- arms holding tray forward (elbows out, clear of the loaf) ---
    line(392, 624, 282, 692, INK, 48)
    line(282, 692, 302, 738, INK, 48)
    line(392, 624, 282, 692, (250, 244, 230), 36)
    line(282, 692, 302, 738, (250, 244, 230), 36)
    line(632, 624, 742, 692, INK, 48)
    line(742, 692, 722, 738, INK, 48)
    line(632, 624, 742, 692, (250, 244, 230), 36)
    line(742, 692, 722, 738, (250, 244, 230), 36)
    # orange cuffs
    ellipse(296, 714, 24, 24, (232, 116, 76))
    ellipse(728, 714, 24, 24, (232, 116, 76))
    # flour on arms
    flour_puff(322, 676, 15, 0.9)
    flour_puff(702, 676, 15, 0.9)

    # ---- head ----------------------------------------------------------
    # neck
    rect(482, 532, 542, 578, (150, 160, 176))
    # ear discs
    ellipse(318, 392, 34, 46, INK)
    ellipse(318, 392, 25, 37, (232, 116, 76))
    ellipse(706, 392, 34, 46, INK)
    ellipse(706, 392, 25, 37, (232, 116, 76))
    ellipse(318, 392, 10, 14, (255, 206, 130))
    ellipse(706, 392, 10, 14, (255, 206, 130))
    # head shell: big round cream dome
    ellipse(512, 396, 208, 186, INK)
    ellipse_grad(512, 396, 198, 176, (255, 252, 240), (238, 222, 192))
    # face screen
    rrect(372, 292, 652, 500, 84, INK2)
    rrect(380, 300, 644, 492, 78, (38, 52, 74))
    ellipse(512, 360, 120, 70, (58, 80, 108), 0.55)  # screen sheen
    # rosy cheek lights
    ellipse(420, 438, 30, 20, (255, 140, 150), 0.85)
    ellipse(604, 438, 30, 20, (255, 140, 150), 0.85)
    ellipse(420, 434, 16, 10, (255, 178, 184), 0.9)
    ellipse(604, 434, 16, 10, (255, 178, 184), 0.9)
    # big proud eyes, pupils glancing left toward the tall loaf side
    for ex in (462, 562):
        ellipse(ex, 386, 34, 42, (255, 255, 255))
        ellipse(ex - 9, 378, 19, 25, (30, 36, 52))
        ellipse(ex - 16, 366, 8, 10, (255, 255, 255))
        ellipse(ex - 2, 390, 4, 5, (255, 255, 255))
    # raised happy brows
    arc(462, 336, 34, 16, 3.4, 6.0, (255, 226, 170), 9)
    arc(562, 336, 34, 16, 3.4, 6.0, (255, 226, 170), 9)
    # wide proud open grin: white smile band with a small tongue
    arc(512, 428, 54, 42, 0.1, 3.05, (255, 255, 255), 14)
    ellipse(512, 458, 20, 7, (255, 150, 150))  # tongue hint
    # tiny nose dot light
    ellipse(512, 420, 7, 5, (255, 206, 130))

    # ---- chef hat, tilted, flour-dusted -------------------------------
    # band (tilted by drawing offset puffs; band as polygon)
    polygon([(404, 252), (640, 226), (646, 272), (410, 298)], INK)
    polygon([(412, 254), (632, 230), (637, 264), (417, 288)], (255, 253, 246))
    # three puffs
    ellipse(452, 216, 62, 52, INK)
    ellipse(452, 214, 54, 44, (255, 253, 246))
    ellipse(532, 188, 72, 60, INK)
    ellipse(532, 186, 64, 52, (255, 253, 246))
    ellipse(606, 210, 56, 48, INK)
    ellipse(606, 208, 48, 40, (255, 253, 246))
    ellipse(510, 170, 30, 20, (255, 255, 252))
    # flour on hat + one puff escaping
    flour_puff(470, 196, 20, 0.95)
    flour_puff(600, 182, 14, 0.9)
    flour_puff(660, 150, 16, 0.75)
    flour_puff(700, 122, 11, 0.6)

    # flour dust on head / cheek
    flour_puff(636, 330, 16, 0.9)
    flour_puff(390, 470, 13, 0.85)
    # floating flour specks in the air
    for sx, sy, sr in ((300, 240, 7), (340, 180, 5), (720, 280, 6), (760, 360, 5),
                       (270, 520, 6), (770, 540, 7), (660, 90, 5), (380, 120, 5)):
        ellipse(sx, sy, sr, sr, (255, 252, 240), 0.85)

    # ---- tray ----------------------------------------------------------
    ellipse(512, 762, 308, 44, INK)
    ellipse(512, 754, 300, 40, (188, 198, 212))
    ellipse(512, 748, 272, 30, (222, 230, 240))
    ellipse(430, 744, 90, 12, (244, 248, 252), 0.8)
    # hands gripping tray edge
    ellipse(300, 742, 26, 20, INK)
    ellipse(300, 740, 20, 15, (250, 244, 230))
    ellipse(724, 742, 26, 20, INK)
    ellipse(724, 740, 20, 15, (250, 244, 230))
    flour_puff(300, 730, 11, 0.9)
    flour_puff(724, 730, 11, 0.9)

    # ---- THE LOPSIDED LOAF --------------------------------------------
    # collapsed right side first: a flat puddle of dough, barely risen
    ellipse(656, 702, 146, 44, INK)
    ellipse_grad(656, 698, 138, 38, (232, 168, 92), (186, 116, 54), lx=0.2, ly=-0.5)
    # a small wavy droop spilling over the tray's front-right edge
    ellipse(778, 736, 30, 36, INK)
    ellipse(778, 734, 24, 30, (210, 138, 70))
    ellipse(766, 762, 14, 10, (196, 122, 60))
    ellipse(792, 764, 12, 9, (196, 122, 60))
    # smooth convex slope from the tall dome down to the flat side
    polygon([(500, 540), (545, 592), (585, 630), (620, 660), (652, 688), (660, 730),
             (480, 730), (430, 700), (450, 610)], INK)
    polygon([(502, 552), (542, 600), (580, 634), (612, 660), (640, 684), (646, 720),
             (488, 720), (446, 694), (462, 612)], (228, 162, 86))
    line(500, 544, 545, 594, INK, 9)
    line(545, 594, 585, 632, INK, 9)
    line(585, 632, 620, 660, INK, 9)
    line(620, 660, 652, 688, INK, 9)
    arc(560, 660, 70, 60, 3.6, 5.2, (240, 178, 98), 12)
    # huge tall dome on the left: wider than tall, flat base on the tray,
    # with an extra lopsided peak leaning left at the top
    ellipse(404, 628, 172, 128, INK)
    ellipse_grad(404, 624, 163, 120, (244, 186, 104), (196, 122, 56), lx=-0.3, ly=-0.55)
    ellipse_grad(348, 545, 88, 68, (248, 194, 112), (214, 142, 70), lx=-0.3, ly=-0.55)
    arc(348, 545, 88, 68, 3.3, 6.1, INK, 8)
    # crust shading bands on dome
    arc(404, 628, 148, 106, 2.6, 4.2, (214, 140, 66), 16)
    arc(404, 628, 124, 86, 2.8, 4.0, (232, 162, 82), 12)
    # pale score slashes (sourdough scoring) on the tall dome
    line(322, 552, 392, 516, (252, 234, 196), 15)
    line(350, 596, 424, 556, (252, 234, 196), 15)
    line(392, 638, 464, 600, (252, 234, 196), 14)
    line(322, 552, 392, 516, (255, 246, 220), 6)
    line(350, 596, 424, 556, (255, 246, 220), 6)
    # one sad score on the flat side
    line(616, 688, 684, 676, (252, 234, 196), 10)
    # flour dusting on crust
    ellipse(340, 512, 42, 17, (252, 246, 230), 0.75)
    ellipse(446, 568, 34, 15, (252, 246, 230), 0.65)
    ellipse(648, 686, 40, 11, (252, 246, 230), 0.6)
    # a crack + one proud bubble on the dome
    line(282, 648, 318, 622, (150, 88, 40), 6)
    line(318, 622, 312, 598, (150, 88, 40), 5)
    ellipse(466, 534, 20, 15, (250, 204, 130))
    ellipse(460, 528, 8, 6, (255, 232, 180))
    # tray front lip redrawn over the loaf base: flattens the dome's
    # bottom so the loaf sits ON the tray instead of floating as a ball
    ellipse(512, 780, 308, 34, INK)
    ellipse(512, 775, 300, 30, (188, 198, 212))
    ellipse(512, 770, 272, 22, (222, 230, 240))
    ellipse(500, 742, 240, 13, (140, 90, 44), 0.30)
    ellipse(430, 764, 90, 10, (244, 248, 252), 0.8)
    # mitten hands gripping the tray rim from the sides
    ellipse(262, 762, 28, 21, INK)
    ellipse(262, 760, 22, 16, (250, 244, 230))
    ellipse(728, 768, 28, 21, INK)
    ellipse(728, 766, 22, 16, (250, 244, 230))
    flour_puff(262, 746, 10, 0.9)
    flour_puff(728, 752, 10, 0.9)

    # ---- steam heart + sparkles (the ta-da moment) ---------------------
    # steam curl rising from the tall dome's left shoulder (clear of
    # the face), ending in a heart
    import math
    for s in range(46):
        t = s / 45
        sx = 298 + 26 * math.sin(t * 5.2)
        sy = 486 - t * 118
        ellipse(sx, sy, 9 - t * 3, 9 - t * 3, (255, 252, 244), 0.55)
    heart(300, 344, 23, (255, 150, 150))
    ellipse(293, 337, 6, 5, (255, 214, 214))
    # smaller steam wisp over the flat side, right of the face
    for s in range(30):
        t = s / 29
        sx = 706 + 24 * math.sin(t * 5.0 + 1.0)
        sy = 656 - t * 70
        ellipse(sx, sy, 7 - t * 2, 7 - t * 2, (255, 252, 244), 0.45)
    # gold sparkles around the loaf (kept off the face)
    sparkle(252, 560, 26, (255, 204, 84))
    sparkle(806, 600, 22, (255, 204, 84))
    sparkle(664, 540, 17, (255, 214, 110))
    sparkle(236, 420, 15, (255, 214, 110))
    sparkle(768, 470, 15, (255, 214, 110))

    # foreground flour puffs at feet
    flour_puff(392, 930, 20, 0.8)
    flour_puff(648, 936, 16, 0.75)


def encode_png(path):
    raw = bytearray()
    stride = W * 3
    for y in range(H):
        raw.append(0)
        raw += buf[y * stride:(y + 1) * stride]
    comp = zlib.compress(bytes(raw), 9)

    def chunk(tag, data):
        out = struct.pack(">I", len(data)) + tag + data
        out += struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)
        return out

    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
    png += chunk(b"IDAT", comp)
    png += chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)
    os.chmod(path, 0o644)
    return len(png)


def main():
    draw()
    candidates = []
    if os.path.isdir("/output"):
        candidates.append("/output/entry.png")
    candidates.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), "output", "entry.png"))
    candidates.append("/output/entry.png")
    written = []
    seen = set()
    for path in candidates:
        if path in seen:
            continue
        seen.add(path)
        try:
            os.makedirs(os.path.dirname(path), exist_ok=True)
            size = encode_png(path)
            written.append((path, size))
        except OSError:
            continue
    if not written:
        print("failed to write entry.png", file=sys.stderr)
        return 1
    print("wrote %s (%d bytes, %dx%d)" % (written[0][0], written[0][1], W, H))
    return 0


if __name__ == "__main__":
    sys.exit(main())
