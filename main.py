#!/usr/bin/env python3
"""One Image: The Cat Is Innocent.

Draws a single-frame visual gag with the standard library only:
a prim, haloed cat sits perfectly still while a trail of blue
pawprints leads from a toppled paint can straight to its one
paint-soaked paw; the other paw hides the brush behind its back.
Writes /output/entry.png (1024x1024).
"""
import math
import os
import struct
import zlib

W = H = 1024
px = bytearray(W * H * 3)


def put(x, y, c):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        px[i:i + 3] = bytes(c)


def blend(x, y, c, a):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        for k in range(3):
            px[i + k] = int(px[i + k] * (1 - a) + c[k] * a)


def rect(x0, y0, x1, y1, c):
    for y in range(max(0, y0), min(H, y1)):
        row = y * W * 3
        for x in range(max(0, x0), min(W, x1)):
            i = row + x * 3
            px[i:i + 3] = bytes(c)


def ellipse(cx, cy, rx, ry, c, rot=0.0, a=1.0):
    cr, sr = math.cos(rot), math.sin(rot)
    R = int(max(rx, ry)) + 2
    for y in range(int(cy - R), int(cy + R) + 1):
        for x in range(int(cx - R), int(cx + R) + 1):
            dx, dy = x - cx, y - cy
            u = (dx * cr + dy * sr) / rx
            v = (-dx * sr + dy * cr) / ry
            if u * u + v * v <= 1.0:
                if a >= 1.0:
                    put(x, y, c)
                else:
                    blend(x, y, c, a)


def ring(cx, cy, rx, ry, thick, c):
    R = int(max(rx, ry)) + thick + 2
    for y in range(int(cy - R), int(cy + R) + 1):
        for x in range(int(cx - R), int(cx + R) + 1):
            d = math.sqrt(((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2)
            if abs(d - 1.0) * min(rx, ry) <= thick:
                put(x, y, c)


def poly(points, c):
    xs = [p[0] for p in points]
    ys = [p[1] for p in points]
    for y in range(max(0, int(min(ys))), min(H, int(max(ys)) + 1)):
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
                put(x, y, c)


def line(x1, y1, x2, y2, thick, c):
    steps = int(max(abs(x2 - x1), abs(y2 - y1))) + 1
    for s in range(steps + 1):
        t = s / steps
        ellipse(x1 + (x2 - x1) * t, y1 + (y2 - y1) * t, thick, thick, c)


def arc(cx, cy, r, a0, a1, thick, c):
    steps = 90
    for s in range(steps + 1):
        t = a0 + (a1 - a0) * s / steps
        ellipse(cx + r * math.cos(t), cy + r * math.sin(t), thick, thick, c)


# palette
WALL = (250, 238, 214)
WALL2 = (244, 224, 188)
FLOOR = (196, 138, 92)
FLOOR2 = (178, 120, 76)
RUG = (214, 84, 84)
RUG2 = (190, 64, 70)
CREAM = (255, 248, 235)
INK = (52, 44, 48)
ORANGE = (245, 150, 60)
ORANGE_D = (222, 118, 42)
PINK = (250, 160, 170)
BLUE = (28, 96, 220)
BLUE_D = (18, 70, 175)
GOLD = (252, 196, 52)
GREY = (150, 152, 160)

# room: wall, wainscot line, floor boards
rect(0, 0, W, 640, WALL)
for x in range(0, W, 128):
    rect(x, 0, x + 4, 640, WALL2)
rect(0, 628, W, 644, (206, 170, 128))
rect(0, 644, W, H, FLOOR)
for i, y in enumerate(range(644, H, 64)):
    rect(0, y, W, y + 5, FLOOR2)
    rect((i * 173) % W, y, (i * 173) % W + 5, y + 64, FLOOR2)
# picture frame on wall, crooked, with a blue pawprint on it
poly([(96, 120), (330, 92), (352, 300), (118, 330)], (140, 96, 60))
poly([(118, 142), (312, 118), (330, 282), (138, 306)], CREAM)
ellipse(224, 196, 44, 34, BLUE, rot=-0.4)
for dx, dy in [(-52, -42), (-18, -58), (20, -56), (54, -36)]:
    ellipse(224 + dx, 196 + dy, 15, 20, BLUE, rot=-0.4)

# rug under the cat
ellipse(512, 880, 400, 118, RUG)
ellipse(512, 880, 348, 94, RUG2)
ellipse(512, 880, 300, 74, RUG)

# toppled paint can, left foreground, paint spilling out
ellipse(196, 856, 128, 40, BLUE, a=0.92)
ellipse(150, 842, 60, 22, BLUE)
ellipse(262, 872, 52, 18, BLUE_D)
poly([(120, 742), (268, 716), (292, 830), (146, 858)], GREY)
poly([(120, 742), (268, 716), (276, 752), (128, 778)], BLUE)
ellipse(206, 788, 62, 34, CREAM, rot=-0.16)
ellipse(206, 788, 34, 20, BLUE, rot=-0.16)
ellipse(282, 772, 26, 56, (110, 112, 120), rot=0.1)
ellipse(282, 772, 16, 42, BLUE_D, rot=0.1)
line(150, 730, 96, 664, 7, GREY)  # handle sprung up

# pawprint trail: from the spill, arcing to the cat's paw
def paw(cx, cy, s, rot):
    ellipse(cx, cy, 30 * s, 24 * s, BLUE, rot=rot)
    cr, sr = math.cos(rot), math.sin(rot)
    for dx, dy in [(-38, -26), (-14, -40), (14, -40), (38, -24)]:
        ellipse(cx + (dx * cr - dy * sr) * s, cy + (dx * sr + dy * cr) * s,
                11 * s, 15 * s, BLUE, rot=rot)

# (trail itself is drawn last, in the foreground, below)

# ---- the cat: sitting primly, centre ----
CX = 560
# tail curled around the side, tip dipped in blue
for s in range(41):
    t = s / 40
    ang = math.pi * (0.95 - 0.85 * t)
    ellipse(CX + 235 * math.cos(ang), 838 + 62 * math.sin(ang) * -1 + 40 * t,
            30, 26, ORANGE)
ellipse(CX + 238, 884, 34, 28, ORANGE)
ellipse(CX + 252, 892, 20, 16, BLUE)  # paint on the tail tip
# haunches and body
ellipse(CX - 150, 800, 105, 120, ORANGE)
ellipse(CX + 150, 800, 105, 120, ORANGE)
ellipse(CX, 700, 185, 215, ORANGE)
ellipse(CX, 745, 118, 150, CREAM)  # chest
# stripes on the back sides
for dy in (-120, -70, -20):
    arc(CX - 150, 700 + dy, 42, 2.6, 3.9, 9, ORANGE_D)
    arc(CX + 150, 700 + dy, 42, -0.75, 0.55, 9, ORANGE_D)
# front legs straight down, paws together like a statue
rect(CX - 86, 760, CX - 18, 902, ORANGE)
rect(CX + 18, 760, CX + 86, 902, ORANGE)
ellipse(CX - 52, 908, 52, 26, ORANGE)
ellipse(CX + 52, 908, 52, 26, ORANGE)
# the guilty paw: left front paw soaked in blue paint
ellipse(CX - 52, 908, 52, 26, BLUE)
for dx in (-30, 0, 30):
    ellipse(CX - 52 + dx, 890, 13, 16, BLUE)
ellipse(CX - 70, 862, 16, 22, BLUE)  # splashes up the leg
ellipse(CX - 38, 838, 11, 15, BLUE)
# toe lines on the clean paw
for dx in (-18, 18):
    line(CX + 52 + dx, 892, CX + 52 + dx, 916, 4, ORANGE_D)
# brush hidden behind the back, peeking out on the right
line(CX + 196, 700, CX + 286, 596, 13, (150, 96, 52))
poly([(CX + 272, 622), (CX + 322, 556), (CX + 356, 586), (CX + 306, 650)], BLUE)
poly([(CX + 300, 596), (CX + 322, 556), (CX + 356, 586), (CX + 332, 624)], BLUE_D)
ellipse(CX + 196, 700, 34, 30, ORANGE)  # paw gripping it

# bow tie: dressed for the alibi
poly([(CX, 556), (CX - 78, 522), (CX - 78, 592)], (40, 160, 120))
poly([(CX, 556), (CX + 78, 522), (CX + 78, 592)], (40, 160, 120))
ellipse(CX, 556, 20, 20, (28, 128, 96))

# head
ellipse(CX, 408, 168, 148, ORANGE)
# ears
poly([(CX - 150, 330), (CX - 128, 196), (CX - 40, 282)], ORANGE)
poly([(CX + 150, 330), (CX + 128, 196), (CX + 40, 282)], ORANGE)
poly([(CX - 128, 316), (CX - 116, 238), (CX - 66, 288)], PINK)
poly([(CX + 128, 316), (CX + 116, 238), (CX + 66, 288)], PINK)
# forehead stripes
for dx in (-52, 0, 52):
    line(CX + dx, 272, CX + dx, 316, 9, ORANGE_D)
# muzzle
ellipse(CX, 478, 92, 62, CREAM)
# eyes shut in serene innocence
arc(CX - 72, 404, 34, 0.25, math.pi - 0.25, 8, INK)
arc(CX + 72, 404, 34, 0.25, math.pi - 0.25, 8, INK)
# raised, blameless brows
arc(CX - 72, 352, 36, math.pi + 0.5, 2 * math.pi - 0.5, 7, ORANGE_D)
arc(CX + 72, 352, 36, math.pi + 0.5, 2 * math.pi - 0.5, 7, ORANGE_D)
# nose and tiny smug mouth
poly([(CX - 20, 452), (CX + 20, 452), (CX, 474)], PINK)
arc(CX - 22, 476, 22, 0.15, math.pi * 0.85, 6, INK)
arc(CX + 22, 476, 22, 0.15, math.pi * 0.85, 6, INK)
# whiskers, one tipped blue
for sgn in (-1, 1):
    for dy, tilt in [(-16, -14), (2, 0), (20, 14)]:
        line(CX + sgn * 70, 466 + dy, CX + sgn * 196, 466 + dy + tilt, 4, INK)
ellipse(CX - 196, 452, 12, 9, BLUE)
# blue smudge on one cheek
ellipse(CX - 128, 500, 24, 15, BLUE, rot=0.5, a=0.85)
# halo, slightly tilted, hovering above
ring(CX + 6, 168, 104, 30, 11, GOLD)
ring(CX + 6, 168, 104, 30, 4, (255, 226, 130))

# pawprint trail in the foreground: spill -> ... -> the guilty paw
paw(268, 946, 1.0, 0.55)
paw(386, 982, 1.0, -0.3)
paw(492, 956, 1.0, 0.4)
ellipse(196, 856, 128, 40, BLUE, a=0.35)

# sparkles of innocence
for sx, sy, s in [(330, 250, 26), (820, 210, 32), (884, 420, 22), (250, 470, 20)]:
    poly([(sx, sy - s), (sx + s // 4, sy - s // 4), (sx + s, sy),
          (sx + s // 4, sy + s // 4), (sx, sy + s), (sx - s // 4, sy + s // 4),
          (sx - s, sy), (sx - s // 4, sy - s // 4)], GOLD)


def write_png(path):
    raw = bytearray()
    for y in range(H):
        raw.append(0)
        raw += px[y * W * 3:(y + 1) * W * 3]
    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)
    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
           + chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(png)


if __name__ == "__main__":
    out = os.environ.get("OUTPUT_DIR", "/output")
    os.makedirs(out, exist_ok=True)
    write_png(os.path.join(out, "entry.png"))
