#!/usr/bin/env python3
"""A snowman patiently queuing for the one drink that could melt him.

Stdlib-only deterministic flat illustration: rendered at 2x into an RGB
framebuffer, box-downscaled, and written as a 1024x1024 PNG to
$MAKEFUN_OUTPUT_DIR/entry.png (default /output/entry.png).  No Pillow,
no fonts, no files read -- the grader's pinned python3.13 image has
none of those to offer.
"""
import math
import os
import struct
import zlib

S = 2
W = H = 1024 * S
FB = bytearray(W * H * 3)

INK = (43, 52, 69)
CREAM = (250, 238, 214)
WALL = (250, 226, 190)
WALL2 = (244, 205, 155)
TEAL = (35, 110, 116)
TEAL_D = (24, 82, 90)
WOOD = (146, 90, 52)
WOOD_D = (110, 64, 36)
RED = (205, 62, 58)
RED_D = (165, 42, 44)
ORANGE = (238, 126, 38)
SNOW = (252, 253, 255)
SNOW_SH = (203, 224, 242)
GOLD = (244, 183, 64)
BROWN = (92, 58, 38)
PINK = (244, 160, 140)


def _span(y, x0, x1, c):
    if y < 0 or y >= H:
        return
    x0 = max(0, x0)
    x1 = min(W - 1, x1)
    if x1 < x0:
        return
    o = (y * W + x0) * 3
    FB[o:o + (x1 - x0 + 1) * 3] = bytes(c) * (x1 - x0 + 1)


def rect(x0, y0, x1, y1, c):
    for y in range(int(y0 * S), int(y1 * S) + 1):
        _span(y, int(x0 * S), int(x1 * S), c)


def ellipse(x0, y0, x1, y1, c, outline=None, ow=3):
    if outline:
        ellipse(x0 - ow, y0 - ow, x1 + ow, y1 + ow, outline)
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    rx, ry = max(1.0, (x1 - x0) / 2), max(1.0, (y1 - y0) / 2)
    for yy in range(int(y0 * S), int(y1 * S) + 1):
        t = ((yy / S) - cy) / ry
        if abs(t) > 1:
            continue
        dx = rx * math.sqrt(1 - t * t)
        _span(yy, int((cx - dx) * S), int((cx + dx) * S), c)


def circle(cx, cy, r, c, outline=None, ow=3):
    ellipse(cx - r, cy - r, cx + r, cy + r, c, outline, ow)


def poly(pts, c, outline=None, ow=3):
    ys = [p[1] for p in pts]
    for yy in range(int(min(ys) * S), int(max(ys) * S) + 1):
        y = yy / S
        xs = []
        for i in range(len(pts)):
            x1, y1 = pts[i]
            x2, y2 = pts[(i + 1) % len(pts)]
            if (y1 <= y < y2) or (y2 <= y < y1):
                xs.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            _span(yy, int(xs[i] * S), int(xs[i + 1] * S), c)
    if outline:
        for i in range(len(pts)):
            line([pts[i], pts[(i + 1) % len(pts)]], outline, ow)


def line(pts, c, w):
    r = w / 2
    for i in range(len(pts) - 1):
        x1, y1 = pts[i]
        x2, y2 = pts[i + 1]
        steps = max(2, int(math.hypot(x2 - x1, y2 - y1) * S / 2))
        for k in range(steps + 1):
            t = k / steps
            circle(x1 + (x2 - x1) * t, y1 + (y2 - y1) * t, r, c)


def arc(cx, cy, rx, ry, a0, a1, c, w):
    pts = []
    for i in range(41):
        a = math.radians(a0 + (a1 - a0) * i / 40)
        pts.append((cx + rx * math.cos(a), cy + ry * math.sin(a)))
    line(pts, c, w)


# 5x7 bitmap font, rows top-to-bottom, '#' = ink
FONT = {
    "A": ".###.#...##...#######...##...##...#", "B": "####.#...##...#####.#...##...#####.",
    "C": ".#####....#....#....#....#.....####", "D": "###..#..#.#...##...##...##..#.###..",
    "E": "######....#....####.#....#....#####", "F": "######....#....####.#....#....#....",
    "G": ".#####....#....#.####...##...#.###.", "H": "#...##...##...#######...##...##...#",
    "I": ".###...#....#....#....#....#...###.", "J": "..###...#....#....#....#.#..#..##..",
    "K": "#...##..#.#.#..##...#.#..#..#.#...#", "L": "#....#....#....#....#....#....#####",
    "M": "#...###.###.#.##.#.##...##...##...#", "N": "#...###..##.#.##..###...##...##...#",
    "O": ".###.#...##...##...##...##...#.###.", "P": "####.#...##...#####.#....#....#....",
    "Q": ".###.#...##...##...##.#.##..#..##.#", "R": "####.#...##...#####.#.#..#..#.#...#",
    "S": ".#####....#.....###.....#....#####.", "T": "#####..#....#....#....#....#....#..",
    "U": "#...##...##...##...##...##...#.###.", "V": "#...##...##...##...##...#.#.#...#..",
    "W": "#...##...##...##.#.##.#.###.###...#", "X": "#...#.#.#...#....#....#...#.#.#...#",
    "Y": "#...##...#.#.#...#....#....#....#..", "Z": "#####....#...#...#...#...#....#####",
    "0": ".###.#..###.#.###..##...##...#.###.", "1": "..#...##..#.#....#....#....#...###.",
    "2": ".###.#...#....#...#...#...#...#####", "3": "#####...#...#.....#.....##...#.###.",
    "4": "...#...##..#.#.#..#.#####...#....#.", "5": "######....####.....#....##...#.###.",
    "6": ".###.#....#....####.#...##...#.###.", "7": "#####....#...#....#...#....#....#..",
    "8": ".###.#...##...#.###.#...##...#.###.", "9": ".###.#...##...#.####.....#....###..",
    "!": "..#....#....#....#....#.........#..", "?": ".###.#...#....#...#...#.........#..",
    ".": "................................#..", "'": "..#....#...#.......................",
    "-": "...............#####...............", " ": "...................................",
}


def text(cx, cy, s, size, c):
    """Centred text; size = glyph height in scene units."""
    u = size / 7.0
    total = len(s) * 6 * u - u
    x = cx - total / 2
    for ch in s.upper():
        g = FONT.get(ch, FONT[" "])
        for row in range(7):
            for col in range(5):
                if g[row * 5 + col] == "#":
                    rect(x + col * u, cy - size / 2 + row * u,
                         x + (col + 1) * u - 0.6, cy - size / 2 + (row + 1) * u - 0.6, c)
        x += 6 * u


def steam(x, y, scale=1.0, c=(255, 255, 255)):
    for dx, ph in ((-14, 0.0), (0, 1.4), (14, 2.6)):
        pts = [(x + dx * scale + math.sin(ph + (i / 24) * 5.2) * 7 * scale,
                y - (i / 24) * 52 * scale) for i in range(25)]
        line(pts, c, max(2, 4 * scale))


def cup(x, y, s=1.0, sleeve=RED):
    w, h = 34 * s, 52 * s
    poly([(x - w / 2, y - h / 2), (x + w / 2, y - h / 2),
          (x + w / 2 - 5 * s, y + h / 2), (x - w / 2 + 5 * s, y + h / 2)],
         (255, 252, 246), INK, 3)
    poly([(x - w / 2 + 2 * s, y - 6 * s), (x + w / 2 - 2 * s, y - 6 * s),
          (x + w / 2 - 4 * s, y + 14 * s), (x - w / 2 + 4 * s, y + 14 * s)], sleeve)
    rect(x - w / 2 - 3 * s, y - h / 2 - 9 * s, x + w / 2 + 3 * s, y - h / 2 + 2 * s, BROWN)
    line([(x - w / 2 - 3 * s, y - h / 2 - 9 * s), (x + w / 2 + 3 * s, y - h / 2 - 9 * s)], INK, 3)
    ellipse(x - 6 * s, y - 1 * s, x + 6 * s, y + 11 * s, (255, 240, 214))


def person(x, ground, h, coat, skin, hair, hat=None):
    head_r = h * 0.105
    head_y = ground - h + head_r
    line([(x - h * 0.03, ground - h * 0.34), (x - h * 0.07, ground - 4)], INK, h * 0.075)
    line([(x + h * 0.05, ground - h * 0.34), (x + h * 0.10, ground - 4)], INK, h * 0.075)
    ellipse(x - h * 0.13, ground - 9, x - h * 0.01, ground + 2, INK)
    ellipse(x + h * 0.04, ground - 9, x + h * 0.17, ground + 2, INK)
    poly([(x - h * 0.16, ground - h * 0.30), (x - h * 0.13, head_y + head_r * 0.75),
          (x + h * 0.14, head_y + head_r * 0.75), (x + h * 0.18, ground - h * 0.30)],
         coat, INK, 3)
    line([(x - h * 0.155, ground - h * 0.44), (x + h * 0.175, ground - h * 0.44)], INK, 5)
    for by in (0.62, 0.54):
        circle(x + h * 0.02, ground - h * by, 4, INK)
    # arm hanging patiently, scarf at the neck
    line([(x + h * 0.10, head_y + head_r * 1.5), (x + h * 0.17, ground - h * 0.42)], coat, h * 0.07)
    circle(x + h * 0.17, ground - h * 0.40, h * 0.035, skin, INK, 2)
    rect(x - h * 0.11, head_y + head_r * 0.72, x + h * 0.13, head_y + head_r * 1.05, RED)
    # head, hair, patient face looking right toward the counter
    circle(x, head_y, head_r, skin, INK, 3)
    arc(x, head_y, head_r, head_r, 180, 360, hair, head_r * 0.55)
    circle(x + head_r * 0.38, head_y - 2, 3.5, INK)
    arc(x + head_r * 0.35, head_y + head_r * 0.28, head_r * 0.32, head_r * 0.24,
        15, 150, INK, 3)
    ellipse(x + head_r * 0.45, head_y + head_r * 0.18,
            x + head_r * 0.85, head_y + head_r * 0.48, PINK)
    if hat:
        rect(x - head_r * 1.05, head_y - head_r * 1.02, x + head_r * 1.05,
             head_y - head_r * 0.62, hat)
        rect(x - head_r * 0.78, head_y - head_r * 1.45, x + head_r * 0.78,
             head_y - head_r * 0.95, hat)
        circle(x, head_y - head_r * 1.5, head_r * 0.22, CREAM)


def snowman(cx, ground):
    # melt puddle he is politely ignoring
    ellipse(cx - 150, ground - 22, cx + 160, ground + 14, (170, 205, 235))
    ellipse(cx - 110, ground - 14, cx + 120, ground + 6, (195, 222, 245))
    # three snowballs, shaded on the left
    ellipse(cx - 128, ground - 210, cx + 128, ground + 4, SNOW, INK, 4)
    arc(cx, ground - 103, 108, 88, 115, 245, SNOW_SH, 20)
    ellipse(cx - 96, ground - 356, cx + 96, ground - 168, SNOW, INK, 4)
    arc(cx, ground - 262, 78, 76, 115, 245, SNOW_SH, 16)
    ellipse(cx - 74, ground - 492, cx + 74, ground - 344, SNOW, INK, 4)
    arc(cx, ground - 418, 58, 56, 115, 245, SNOW_SH, 13)
    # buttons
    for by in (-300, -252, -150, -96):
        circle(cx + 6, ground + by, 8, INK)
    # twig arms: one down, one raised hopefully toward the counter
    line([(cx - 82, ground - 300), (cx - 168, ground - 238)], BROWN, 9)
    line([(cx - 140, ground - 262), (cx - 172, ground - 300)], BROWN, 6)
    line([(cx + 82, ground - 306), (cx + 176, ground - 392)], BROWN, 9)
    line([(cx + 146, ground - 364), (cx + 182, ground - 366)], BROWN, 6)
    line([(cx + 158, ground - 376), (cx + 176, ground - 414)], BROWN, 6)
    # scarf
    rect(cx - 78, ground - 362, cx + 78, ground - 322, RED)
    line([(cx - 78, ground - 362), (cx + 78, ground - 362)], INK, 3)
    line([(cx - 78, ground - 322), (cx + 78, ground - 322)], INK, 3)
    poly([(cx + 30, ground - 330), (cx + 74, ground - 330),
          (cx + 66, ground - 238), (cx + 26, ground - 246)], RED_D, INK, 3)
    for i in range(4):
        line([(cx + 30 + i * 10, ground - 242), (cx + 30 + i * 10, ground - 226)], GOLD, 4)
    # top hat, tilted with anticipation
    poly([(cx - 52, ground - 462), (cx + 44, ground - 478),
          (cx + 34, ground - 556), (cx - 40, ground - 542)], INK)
    rect(cx - 44, ground - 484, cx + 46, ground - 462, RED)
    ellipse(cx - 86, ground - 474, cx + 86, ground - 442, INK)
    # face: coal eyes glancing right, carrot nose, patient hopeful smile
    circle(cx + 8, ground - 428, 7, INK)
    circle(cx + 44, ground - 430, 7, INK)
    circle(cx + 10, ground - 431, 2.2, SNOW)
    circle(cx + 46, ground - 433, 2.2, SNOW)
    poly([(cx + 24, ground - 416), (cx + 108, ground - 404), (cx + 24, ground - 398)],
         ORANGE, INK, 3)
    arc(cx + 26, ground - 392, 34, 24, 10, 150, INK, 5)
    ellipse(cx - 52, ground - 402, cx - 16, ground - 378, PINK)
    ellipse(cx + 48, ground - 398, cx + 76, ground - 378, PINK)
    # one brave drip
    ellipse(cx + 62, ground - 372, cx + 76, ground - 344, (170, 205, 235))


def build():
    # cafe wall and floor
    rect(0, 0, 1024, 1024, WALL)
    rect(0, 0, 1024, 150, TEAL_D)
    rect(0, 150, 1024, 166, GOLD)
    rect(0, 800, 1024, 1024, (196, 150, 104))
    for i in range(9):
        line([(0, 824 + i * 24), (1024, 824 + i * 24)], (172, 126, 82), 3)
    rect(0, 788, 1024, 802, WOOD_D)
    # hanging sign
    line([(392, 0), (392, 34)], INK, 5)
    line([(632, 0), (632, 34)], INK, 5)
    rect(330, 34, 694, 118, CREAM)
    line([(330, 34), (694, 34), (694, 118), (330, 118), (330, 34)], INK, 5)
    text(512, 76, "HOT COFFEE", 40, RED_D)
    # snowy window, left: where he came from
    rect(36, 196, 268, 470, (176, 214, 240))
    ellipse(60, 400, 250, 486, SNOW)
    ellipse(150, 382, 290, 486, SNOW)
    for sx, sy in ((80, 240), (140, 300), (210, 232), (110, 360), (230, 330), (70, 320)):
        circle(sx, sy, 6, SNOW)
        line([(sx - 11, sy), (sx + 11, sy)], SNOW, 3)
        line([(sx, sy - 11), (sx, sy + 11)], SNOW, 3)
    line([(36, 196), (268, 196), (268, 470), (36, 470), (36, 196)], WOOD_D, 10)
    line([(152, 196), (152, 470)], WOOD_D, 7)
    line([(36, 333), (268, 333)], WOOD_D, 7)
    # menu board
    rect(596, 196, 760, 372, TEAL_D)
    line([(596, 196), (760, 196), (760, 372), (596, 372), (596, 196)], WOOD_D, 8)
    text(678, 232, "MENU", 34, GOLD)
    text(678, 282, "HOT", 28, CREAM)
    text(678, 322, "COFFEE", 26, CREAM)
    # string lights
    pts = [(i * 16, 178 + math.sin(i / 64 * math.pi * 4) * 12) for i in range(65)]
    line(pts, INK, 3)
    for i in range(1, 16):
        x = i * 64
        y = 178 + math.sin(i / 16 * math.pi * 4) * 12
        circle(x, y + 14, 9, GOLD if i % 2 else RED, INK, 2)
    # counter, right
    rect(700, 470, 1024, 806, WOOD)
    rect(684, 446, 1024, 486, WOOD_D)
    for i in range(5):
        rect(724 + i * 60, 540, 764 + i * 60, 756, WOOD_D)
    # pastry shelf + espresso machine
    rect(700, 448, 824, 472, WOOD)
    for px, pc in ((728, (232, 164, 92)), (766, (214, 120, 90)), (800, (238, 190, 110))):
        ellipse(px - 17, 420, px + 17, 450, pc, BROWN, 3)
        arc(px, 435, 12, 11, 200, 340, BROWN, 3)
    rect(884, 352, 992, 472, (176, 186, 196))
    line([(884, 352), (992, 352), (992, 472), (884, 472), (884, 352)], INK, 4)
    rect(900, 368, 976, 404, (70, 84, 98))
    circle(930, 386, 8, RED)
    circle(954, 386, 8, GOLD)
    rect(926, 404, 950, 434, (70, 84, 98))
    cup(938, 452, 0.8)
    steam(938, 414, 0.75, (240, 248, 255))
    # barista behind the counter
    poly([(820, 470), (834, 398), (936, 398), (950, 470)], TEAL, INK, 4)
    poly([(852, 470), (862, 404), (908, 404), (918, 470)], CREAM)
    line([(838, 420), (792, 452)], TEAL, 17)
    circle(790, 452, 12, (244, 196, 160), INK, 3)
    circle(885, 363, 33, (244, 196, 160), INK, 4)
    arc(885, 355, 37, 37, 180, 360, (74, 48, 34), 20)
    circle(885, 319, 19, (74, 48, 34))
    circle(872, 362, 5, INK)
    circle(898, 362, 5, INK)
    arc(885, 375, 14, 13, 15, 165, INK, 4)
    ellipse(856, 368, 876, 384, PINK)
    # counter sign + the finished cup, steam curling
    rect(788, 522, 992, 572, CREAM)
    line([(788, 522), (992, 522), (992, 572), (788, 572), (788, 522)], INK, 3)
    text(890, 547, "NEXT PLEASE!", 19, RED_D)
    cup(958, 438, 1.15, TEAL)
    steam(958, 398, 0.95, (240, 248, 255))
    # queue rope guiding the line
    for px in (120, 470):
        ellipse(px - 26, 872, px + 26, 892, INK)
        line([(px, 880), (px, 742)], (90, 100, 116), 10)
        circle(px, 729, 13, GOLD, INK, 3)
    rope = [(120 + i * 7, 736 + math.sin(i / 50 * math.pi) * 34) for i in range(51)]
    line(rope, RED_D, 13)
    line(rope, RED, 8)
    # the line: two patient humans ahead of him
    person(618, 806, 318, (96, 128, 178), (160, 104, 72), (40, 32, 28))
    person(512, 856, 348, (214, 150, 52), (244, 196, 160), (120, 70, 40), TEAL)
    # the snowman, third in line and glowing about it
    snowman(292, 958)
    # thought bubble: the hot coffee he is dreaming about
    circle(428, 356, 13, SNOW, INK, 3)
    circle(458, 322, 19, SNOW, INK, 3)
    ellipse(452, 196, 612, 318, SNOW, INK, 4)
    cup(532, 280, 1.2)
    steam(532, 240, 0.9, (150, 175, 195))
    # sparkles of anticipation near his raised twig
    for sx, sy, sr in ((548, 430, 15), (580, 492, 11), (522, 522, 9)):
        poly([(sx, sy - sr), (sx + sr * 0.28, sy - sr * 0.28), (sx + sr, sy),
              (sx + sr * 0.28, sy + sr * 0.28), (sx, sy + sr),
              (sx - sr * 0.28, sy + sr * 0.28), (sx - sr, sy),
              (sx - sr * 0.28, sy - sr * 0.28)], GOLD)


def downscale():
    out = bytearray(1024 * 1024 * 3)
    for y in range(1024):
        r0 = (2 * y) * W * 3
        r1 = r0 + W * 3
        o = y * 1024 * 3
        for x in range(1024):
            a = r0 + x * 6
            b = r1 + x * 6
            out[o] = (FB[a] + FB[a + 3] + FB[b] + FB[b + 3]) >> 2
            out[o + 1] = (FB[a + 1] + FB[a + 4] + FB[b + 1] + FB[b + 4]) >> 2
            out[o + 2] = (FB[a + 2] + FB[a + 5] + FB[b + 2] + FB[b + 5]) >> 2
            o += 3
    return out


def png_bytes(rgb):
    raw = bytearray()
    stride = 1024 * 3
    for y in range(1024):
        raw.append(0)
        raw += rgb[y * stride:(y + 1) * stride]

    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data
                + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))

    ihdr = struct.pack(">IIBBBBB", 1024, 1024, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(bytes(raw), 6)) + chunk(b"IEND", b""))


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(out_dir, exist_ok=True)
    build()
    data = png_bytes(downscale())
    out = os.path.join(out_dir, "entry.png")
    with open(out, "wb") as fh:
        fh.write(data)
    print(f"wrote {out} 1024x1024 {len(data)} bytes")


if __name__ == "__main__":
    main()
