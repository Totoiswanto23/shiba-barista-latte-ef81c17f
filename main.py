#!/usr/bin/env python3
"""Shiba Barista Latte Art Sprint — pure-stdlib procedural picture.

Draws a focused Shiba Inu barista pouring latte art into a ceramic cup
at 2x supersampling with span-fill shapes, box-downsamples to 1024x1024,
and writes a PNG with a hand-rolled zlib/struct encoder.
Output: $MAKEFUN_OUTPUT_DIR/entry.png (default /output/entry.png).
"""
import math
import os
import struct
import zlib

SS = 2
W = H = 1024
SW, SH = W * SS, H * SS
px = bytearray(SW * SH * 3)

# palette
INK = (74, 42, 28)
CREAM = (255, 243, 214)
WALL = (246, 205, 155)
WALL2 = (232, 164, 110)
TEAL = (38, 112, 110)
TEAL_D = (27, 82, 84)
ORANGE = (222, 133, 54)
ORANGE_D = (190, 101, 38)
ORANGE_L = (240, 166, 82)
CHEEK = (255, 236, 196)
PINK = (244, 150, 150)
RED = (190, 58, 48)
BROWN = (112, 66, 38)
WOOD = (146, 90, 52)
WOOD_D = (108, 62, 34)
STEEL = (196, 208, 214)
STEEL_D = (128, 146, 156)
WHITE = (255, 252, 244)
COFFEE = (122, 72, 36)
COFFEE_D = (88, 48, 24)
MILK = (255, 240, 205)
GOLD = (245, 184, 74)


def _row(y, x0, x1, c):
    if y < 0 or y >= SH:
        return
    x0 = max(0, x0); x1 = min(SW - 1, x1)
    if x1 < x0:
        return
    i = (y * SW + x0) * 3
    n = x1 - x0 + 1
    px[i:i + n * 3] = bytes(c) * n


def rect(x, y, w, h, c):
    x0, y0 = int(x * SS), int(y * SS)
    x1, y1 = int((x + w) * SS) - 1, int((y + h) * SS) - 1
    for yy in range(max(0, y0), min(SH, y1 + 1)):
        _row(yy, x0, x1, c)


def ellipse(cx, cy, rx, ry, c):
    cx, cy, rx, ry = cx * SS, cy * SS, rx * SS, ry * SS
    y0, y1 = int(cy - ry), int(cy + ry)
    for yy in range(max(0, y0), min(SH, y1 + 1)):
        t = (yy + 0.5 - cy) / ry
        if abs(t) >= 1:
            continue
        dx = rx * math.sqrt(1 - t * t)
        _row(yy, int(cx - dx), int(cx + dx), c)


def poly(points, c):
    pts = [(x * SS, y * SS) for x, y in points]
    ys = [p[1] for p in pts]
    y0, y1 = int(min(ys)), int(max(ys))
    n = len(pts)
    for yy in range(max(0, y0), min(SH, y1 + 1)):
        yc = yy + 0.5
        xs = []
        for i in range(n):
            x1, y1p = pts[i]
            x2, y2p = pts[(i + 1) % n]
            if (y1p <= yc < y2p) or (y2p <= yc < y1p):
                xs.append(x1 + (yc - y1p) * (x2 - x1) / (y2p - y1p))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            _row(yy, int(xs[i]), int(xs[i + 1]), c)


def line(x1, y1, x2, y2, w, c):
    dx, dy = x2 - x1, y2 - y1
    ln = math.hypot(dx, dy) or 1
    nx, ny = -dy / ln * w / 2, dx / ln * w / 2
    poly([(x1 + nx, y1 + ny), (x2 + nx, y2 + ny),
          (x2 - nx, y2 - ny), (x1 - nx, y1 - ny)], c)
    ellipse(x1, y1, w / 2, w / 2, c)
    ellipse(x2, y2, w / 2, w / 2, c)


def path(points, w, c):
    for a, b in zip(points, points[1:]):
        line(a[0], a[1], b[0], b[1], w, c)


def bez(p0, p1, p2, p3, steps=28):
    out = []
    for i in range(steps + 1):
        t = i / steps; u = 1 - t
        out.append((u**3 * p0[0] + 3 * u * u * t * p1[0] + 3 * u * t * t * p2[0] + t**3 * p3[0],
                    u**3 * p0[1] + 3 * u * u * t * p1[1] + 3 * u * t * t * p2[1] + t**3 * p3[1]))
    return out


def rrect(x, y, w, h, r, c):
    rect(x + r, y, w - 2 * r, h, c)
    rect(x, y + r, w, h - 2 * r, c)
    for cx, cy in ((x + r, y + r), (x + w - r, y + r), (x + r, y + h - r), (x + w - r, y + h - r)):
        ellipse(cx, cy, r, r, c)


def paw(cx, cy, s, c):
    ellipse(cx, cy + 8 * s, 20 * s, 15 * s, c)
    for dx, dy in ((-24, -8), (-8, -18), (9, -18), (24, -7)):
        ellipse(cx + dx * s, cy + dy * s, 8 * s, 11 * s, c)


def bean(cx, cy, ang, s=1.0):
    # coffee bean: rotated ellipse approximated by stacked spans via polygon
    pts = []
    for i in range(24):
        t = i / 24 * 2 * math.pi
        ex, ey = math.cos(t) * 17 * s, math.sin(t) * 11 * s
        pts.append((cx + ex * math.cos(ang) - ey * math.sin(ang),
                    cy + ex * math.sin(ang) + ey * math.cos(ang)))
    poly(pts, COFFEE_D)
    dx, dy = math.cos(ang), math.sin(ang)
    path(bez((cx - 13 * s * dx, cy - 13 * s * dy),
             (cx - 4 * s * dx - 5 * s * dy, cy - 4 * s * dy + 5 * s * dx),
             (cx + 4 * s * dx + 5 * s * dy, cy + 4 * s * dy - 5 * s * dx),
             (cx + 13 * s * dx, cy + 13 * s * dy), 16), 3.5 * s, (150, 96, 54))


def draw():
    # ---- cafe background: warm wall gradient ----
    for yy in range(SH):
        t = yy / SH
        c = tuple(int(WALL[i] + (WALL2[i] - WALL[i]) * t) for i in range(3))
        _row(yy, 0, SW - 1, c)
    # arched window, left
    ellipse(150, 240, 118, 150, INK)
    rect(32, 240, 236, 300, INK)
    ellipse(150, 240, 104, 136, (255, 226, 170))
    rect(46, 240, 208, 286, (255, 226, 170))
    ellipse(105, 205, 42, 42, GOLD)                     # sun
    poly([(46, 430), (130, 330), (205, 430)], (214, 150, 96))
    poly([(130, 430), (215, 345), (254, 430)], (190, 122, 76))
    rect(142, 104, 16, 422, INK)
    rect(46, 300, 208, 14, INK)
    # menu board, right
    rrect(742, 74, 238, 252, 18, INK)
    rrect(756, 88, 210, 224, 12, (52, 70, 66))
    paw(861, 150, 1.15, CREAM)
    for i, w in enumerate((150, 118, 138)):
        rrect(786, 205 + i * 34, w, 13, 6, (238, 222, 186))
    bean(918, 272, 0.6, 0.9)
    # shelf with cups, centre-top
    rect(356, 168, 330, 16, WOOD_D)
    for i, col in enumerate((RED, TEAL, GOLD, WHITE)):
        x = 382 + i * 78
        poly([(x, 118), (x + 52, 118), (x + 46, 166), (x + 6, 166)], INK)
        poly([(x + 5, 122), (x + 47, 122), (x + 42, 162), (x + 10, 162)], col)
        path(bez((x + 50, 128), (x + 68, 130), (x + 68, 152), (x + 45, 154), 14), 7, INK)
    # hanging lamps
    for x in (330, 690):
        rect(x - 3, 0, 6, 74, INK)
        poly([(x - 52, 128), (x + 52, 128), (x + 20, 70), (x - 20, 70)], INK)
        poly([(x - 44, 124), (x + 44, 124), (x + 17, 76), (x - 17, 76)], TEAL)
        ellipse(x, 132, 30, 13, (255, 214, 120))

    # ---- Shiba body (behind counter) ----
    # torso: teal shirt
    poly([(210, 1024), (232, 640), (300, 540), (470, 540), (548, 650), (566, 1024)], INK)
    poly([(226, 1024), (246, 648), (308, 556), (462, 556), (532, 656), (550, 1024)], TEAL)
    # apron
    poly([(300, 1024), (318, 640), (452, 640), (478, 1024)], INK)
    poly([(314, 1024), (330, 654), (440, 654), (464, 1024)], (250, 238, 208))
    rect(322, 640, 128, 26, BROWN)                       # apron strap band
    rrect(348, 706, 82, 70, 10, INK)                     # pocket, above counter
    rrect(356, 714, 66, 54, 8, (238, 220, 182))
    paw(389, 742, 0.58, BROWN)
    # name tag
    rrect(452, 690, 74, 40, 8, INK)
    rrect(458, 696, 62, 28, 6, GOLD)
    paw(489, 710, 0.42, INK)
    # red neckerchief
    poly([(318, 548), (452, 548), (386, 646)], INK)
    poly([(330, 554), (440, 554), (386, 630)], RED)
    ellipse(386, 560, 20, 16, (160, 40, 34))

    # ---- head ----
    # ears (triangles with dark outline + pink inner)
    poly([(238, 330), (252, 128), (392, 238)], INK)
    poly([(540, 330), (528, 128), (390, 238)], INK)
    poly([(258, 312), (268, 162), (372, 242)], ORANGE)
    poly([(522, 312), (514, 162), (408, 242)], ORANGE)
    poly([(282, 282), (288, 196), (342, 244)], PINK)
    poly([(498, 282), (494, 196), (438, 244)], PINK)
    # barista cap between ears
    path(bez((300, 238), (330, 168), (452, 168), (482, 238), 24), 34, INK)
    path(bez((302, 234), (334, 178), (448, 178), (480, 234), 24), 22, TEAL)
    paw(391, 196, 0.55, CREAM)
    # face
    ellipse(390, 392, 190, 172, INK)
    ellipse(390, 392, 178, 160, ORANGE)
    ellipse(390, 318, 150, 92, ORANGE_L)                 # forehead light
    # cream cheeks / muzzle (shiba urajiro)
    ellipse(300, 468, 96, 82, CHEEK)
    ellipse(480, 468, 96, 82, CHEEK)
    ellipse(390, 492, 104, 78, CHEEK)
    poly([(390, 380), (330, 500), (450, 500)], CHEEK)   # blaze up the nose
    # cheek blush
    ellipse(262, 452, 30, 17, (246, 170, 140))
    ellipse(518, 452, 30, 17, (246, 170, 140))
    # focused brows, angled down toward centre
    line(278, 356, 344, 380, 17, INK)
    line(502, 356, 436, 380, 17, INK)
    # eyes looking down-right at the cup: white, then pupil shifted that way
    ellipse(316, 410, 28, 32, WHITE)
    ellipse(464, 410, 28, 32, WHITE)
    ellipse(327, 419, 21, 25, INK)
    ellipse(475, 419, 21, 25, INK)
    ellipse(334, 428, 7, 8, WHITE)
    ellipse(482, 428, 7, 8, WHITE)
    ellipse(322, 408, 5, 6, WHITE)
    ellipse(470, 408, 5, 6, WHITE)
    # nose + mouth + tiny tongue of concentration
    ellipse(390, 478, 34, 24, INK)
    ellipse(378, 470, 11, 7, (150, 120, 110))
    path(bez((390, 500), (390, 518), (372, 528), (356, 518), 14), 8, INK)
    path(bez((390, 500), (390, 518), (408, 528), (424, 518), 14), 8, INK)
    poly([(404, 522), (436, 522), (432, 556), (408, 556)], INK)
    poly([(409, 526), (431, 526), (428, 550), (412, 550)], PINK)
    line(420, 530, 420, 546, 4, (214, 110, 120))
    # sweat drop of concentration
    poly([(588, 300), (566, 348), (610, 348)], INK)
    poly([(588, 312), (574, 344), (602, 344)], (140, 205, 235))
    ellipse(588, 350, 20, 16, INK)
    ellipse(588, 350, 15, 12, (140, 205, 235))

    # ---- counter ----
    rect(0, 792, 1024, 232, WOOD)
    rect(0, 792, 1024, 26, WOOD_D)
    rect(0, 818, 1024, 10, (176, 118, 72))
    for x in (90, 300, 520, 760, 940):
        line(x, 850, x - 40, 1010, 7, (128, 78, 44))
    # beans + croissant plate on counter, left
    bean(120, 880, 0.5); bean(168, 902, -0.4); bean(96, 922, 1.1)
    ellipse(196, 958, 104, 26, INK)
    ellipse(196, 954, 96, 22, WHITE)
    for dx, r in ((-52, 30), (-18, 40), (20, 40), (54, 30)):
        ellipse(196 + dx, 936 - (r - 30) // 2, r, r - 8, INK)
        ellipse(196 + dx, 934 - (r - 30) // 2, r - 6, r - 14, (226, 160, 84))
    line(160, 918, 176, 946, 6, BROWN); line(212, 914, 226, 944, 6, BROWN)

    # ---- arm reaching to pitcher ----
    path(bez((520, 648), (640, 640), (720, 616), (782, 592), 24), 92, INK)
    path(bez((520, 648), (640, 640), (720, 616), (782, 592), 24), 76, TEAL)
    # cuff
    path(bez((716, 620), (744, 608), (766, 598), (784, 590), 12), 84, INK)
    path(bez((718, 618), (744, 608), (766, 598), (782, 591), 12), 68, CREAM)

    # ---- big ceramic cup on counter, right foreground ----
    ellipse(752, 946, 218, 40, INK)                      # saucer shadow edge
    ellipse(752, 940, 208, 36, WHITE)
    ellipse(752, 938, 150, 24, (232, 222, 204))
    # handle
    path(bez((918, 742), (992, 752), (992, 858), (906, 874), 26), 40, INK)
    path(bez((918, 742), (978, 752), (978, 850), (908, 866), 26), 24, WHITE)
    # cup body
    poly([(566, 700), (938, 700), (896, 918), (610, 918)], INK)
    poly([(580, 712), (924, 712), (886, 906), (620, 906)], WHITE)
    poly([(580, 712), (924, 712), (918, 762), (586, 762)], (255, 246, 226))
    # teal band + paw logo on cup
    poly([(596, 812), (908, 812), (900, 856), (604, 856)], TEAL)
    paw(752, 832, 0.72, CREAM)
    # coffee surface
    ellipse(752, 706, 186, 52, INK)
    ellipse(752, 704, 174, 45, COFFEE)
    ellipse(752, 700, 150, 36, (140, 88, 46))
    # latte art: separated rosetta leaves (coffee gaps between) + clear heart
    for dx, dy, rx in ((-104, 10, 26), (-72, 2, 30), (-40, -4, 32),
                       (40, -4, 32), (72, 2, 30), (104, 10, 26)):
        ellipse(752 + dx, 706 + dy, rx, 10, MILK)
    for dx in (-88, -56, -24, 24, 56, 88):               # coffee cuts between leaves
        ellipse(752 + dx, 704, 7, 12, COFFEE)
    # heart, centre, with a coffee outline so it reads at thumbnail size
    ellipse(728, 694, 27, 17, COFFEE_D)
    ellipse(776, 694, 27, 17, COFFEE_D)
    poly([(704, 698), (800, 698), (752, 736)], COFFEE_D)
    ellipse(728, 694, 22, 13, MILK)
    ellipse(776, 694, 22, 13, MILK)
    poly([(710, 698), (794, 698), (752, 730)], MILK)
    # steam curls, clear of the pitcher (drawn before it, kept to the sides)
    for x in (622,):
        path(bez((x, 646), (x - 24, 604), (x + 24, 570), (x - 4, 530), 24), 11, (255, 248, 232))

    # ---- steel milk pitcher, tilted, held by paw ----
    # body (tilted trapezoid), spout at lower-left toward cup centre
    poly([(700, 470), (848, 408), (896, 540), (760, 616)], INK)
    poly([(714, 474), (840, 420), (882, 536), (764, 600)], STEEL)
    poly([(714, 474), (790, 442), (820, 574), (764, 600)], (222, 232, 238))
    # milk surface inside rim
    poly([(714, 474), (840, 420), (856, 452), (738, 508)], MILK)
    # spout lip pointing down-left
    poly([(700, 470), (742, 520), (688, 540)], INK)
    poly([(706, 480), (734, 516), (696, 530)], STEEL_D)
    # handle on right
    path(bez((862, 440), (936, 452), (936, 540), (878, 556), 22), 30, INK)
    path(bez((864, 448), (922, 458), (922, 532), (878, 548), 22), 16, STEEL_D)
    # paw gripping the pitcher's lower-right side, clear of the spout
    ellipse(798, 588, 54, 42, INK)
    ellipse(798, 588, 44, 33, ORANGE)
    ellipse(782, 606, 30, 20, CHEEK)
    for dx in (-26, 0, 26):
        line(798 + dx, 560, 798 + dx, 580, 7, INK)
    # milk stream: thin, from spout tip to latte heart
    path(bez((694, 534), (706, 600), (730, 656), (750, 696), 24), 13, INK)
    path(bez((694, 534), (706, 600), (730, 656), (750, 696), 24), 8, MILK)
    ellipse(752, 700, 20, 7, MILK)
    # a few milk droplets
    for x, y, r in ((716, 618, 7), (736, 662, 6), (700, 578, 5)):
        ellipse(x, y, r, r + 3, MILK)


def downsample():
    out = bytearray(W * H * 3)
    for y in range(H):
        r0 = (2 * y) * SW * 3
        r1 = (2 * y + 1) * SW * 3
        o = y * W * 3
        for x in range(W):
            i0 = r0 + 2 * x * 3
            i1 = r1 + 2 * x * 3
            j = o + x * 3
            out[j] = (px[i0] + px[i0 + 3] + px[i1] + px[i1 + 3]) >> 2
            out[j + 1] = (px[i0 + 1] + px[i0 + 4] + px[i1 + 1] + px[i1 + 4]) >> 2
            out[j + 2] = (px[i0 + 2] + px[i0 + 5] + px[i1 + 2] + px[i1 + 5]) >> 2
    return bytes(out)


def write_png(path, rgb):
    raw = b"".join(b"\x00" + rgb[y * W * 3:(y + 1) * W * 3] for y in range(H))

    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data
                + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))

    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(raw, 9))
           + chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(png)
    return len(png)


def main():
    draw()
    rgb = downsample()
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.png")
    size = write_png(path, rgb)
    assert size <= 1024 * 1024, size
    print(f"wrote {path} {W}x{H} {size} bytes")


if __name__ == "__main__":
    main()
