#!/usr/bin/env python3
"""A snowman patiently queuing for the one drink that could melt him.

Deterministic flat illustration drawn with Pillow at 2x and downscaled
to a single 1024x1024 PNG at /output/entry.png.
"""
import math
import os
import random

from PIL import Image, ImageDraw, ImageFilter, ImageFont

S = 2  # supersampling factor
W = H = 1024 * S


def sc(v):
    return int(round(v * S))


def box(x0, y0, x1, y1):
    return [sc(x0), sc(y0), sc(x1), sc(y1)]


def font(size, bold=True):
    names = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold
        else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf" if bold
        else "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
    ]
    for name in names:
        if os.path.exists(name):
            return ImageFont.truetype(name, sc(size))
    try:
        return ImageFont.load_default(size=sc(size))
    except TypeError:
        return ImageFont.load_default()


# palette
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


def rr(d, xy, r, **kw):
    d.rounded_rectangle(box(*xy), radius=sc(r), **kw)


def ell(d, xy, **kw):
    d.ellipse(box(*xy), **kw)


def line(d, pts, fill, width):
    d.line([(sc(x), sc(y)) for x, y in pts], fill=fill, width=sc(width), joint="curve")


def poly(d, pts, **kw):
    d.polygon([(sc(x), sc(y)) for x, y in pts], **kw)


def text(d, xy, s, size, fill, anchor="mm", bold=True):
    d.text((sc(xy[0]), sc(xy[1])), s, font=font(size, bold), fill=fill, anchor=anchor)


def steam(d, x, y, scale=1.0, color=(255, 255, 255)):
    for dx, ph in ((-14, 0.0), (0, 1.4), (14, 2.6)):
        pts = []
        for i in range(25):
            t = i / 24
            pts.append((x + dx * scale + math.sin(ph + t * 5.2) * 7 * scale,
                        y - t * 52 * scale))
        line(d, pts, color, max(2, int(4 * scale)))


def cup(d, x, y, s=1.0, sleeve=RED):
    """Takeaway cup centred at (x, y)."""
    w, h = 34 * s, 52 * s
    poly(d, [(x - w / 2, y - h / 2), (x + w / 2, y - h / 2),
             (x + w / 2 - 5 * s, y + h / 2), (x - w / 2 + 5 * s, y + h / 2)],
         fill=(255, 252, 246), outline=INK, width=sc(3))
    poly(d, [(x - w / 2 + 2 * s, y - 6 * s), (x + w / 2 - 2 * s, y - 6 * s),
             (x + w / 2 - 4 * s, y + 14 * s), (x - w / 2 + 4 * s, y + 14 * s)],
         fill=sleeve)
    rr(d, (x - w / 2 - 3 * s, y - h / 2 - 9 * s, x + w / 2 + 3 * s, y - h / 2 + 2 * s),
       4 * s, fill=BROWN, outline=INK, width=sc(3))
    ell(d, (x - 6 * s, y - 1 * s, x + 6 * s, y + 11 * s), fill=(255, 240, 214))


def person(d, x, ground, h, coat, skin, hair, hat=None, cup_in_hand=False):
    """Simple side-on queuer facing right, feet at `ground`, height h."""
    head_r = h * 0.105
    head_y = ground - h + head_r
    # legs
    line(d, [(x - h * 0.03, ground - h * 0.34), (x - h * 0.07, ground - 4)], INK, h * 0.075)
    line(d, [(x + h * 0.05, ground - h * 0.34), (x + h * 0.10, ground - 4)], INK, h * 0.075)
    ell(d, (x - h * 0.13, ground - 9, x - h * 0.01, ground + 2), fill=INK)
    ell(d, (x + h * 0.04, ground - 9, x + h * 0.17, ground + 2), fill=INK)
    # coat body
    poly(d, [(x - h * 0.16, ground - h * 0.30), (x - h * 0.13, head_y + head_r * 0.75),
             (x + h * 0.14, head_y + head_r * 0.75), (x + h * 0.18, ground - h * 0.30)],
         fill=coat, outline=INK, width=sc(3))
    rr(d, (x - h * 0.16, ground - h * 0.36, x + h * 0.18, ground - h * 0.28), 6, fill=coat)
    # belt, buttons and a winter scarf so the queuers read as people, not blocks
    line(d, [(x - h * 0.155, ground - h * 0.44), (x + h * 0.175, ground - h * 0.44)],
         INK, 5)
    for by in (0.62, 0.54):
        ell(d, (x + h * 0.10, ground - h * by, x + h * 0.135, ground - h * by + h * 0.035),
            fill=INK)
    rr(d, (x - h * 0.13, head_y + head_r * 0.72, x + h * 0.15, head_y + head_r * 1.18),
       8, fill=RED if hat else GOLD, outline=INK, width=sc(2))
    # arm reaching forward
    line(d, [(x + h * 0.08, head_y + head_r * 1.5),
             (x + h * 0.24, ground - h * 0.52)], coat, h * 0.085)
    ell(d, (x + h * 0.21, ground - h * 0.56, x + h * 0.29, ground - h * 0.48), fill=skin,
        outline=INK, width=sc(2))
    if cup_in_hand:
        cup(d, x + h * 0.27, ground - h * 0.60, s=h / 300)
        steam(d, x + h * 0.27, ground - h * 0.70, scale=h / 340)
    # head, profile-ish
    ell(d, (x - head_r, head_y - head_r, x + head_r, head_y + head_r),
        fill=skin, outline=INK, width=sc(3))
    ell(d, (x + head_r * 0.55, head_y - head_r * 0.05,
            x + head_r * 0.82, head_y + head_r * 0.22), fill=INK)  # eye
    d.arc(box(x + head_r * 0.25, head_y + head_r * 0.15,
              x + head_r * 0.85, head_y + head_r * 0.65),
          start=15, end=105, fill=INK, width=sc(3))
    ell(d, (x + head_r * 0.35, head_y + head_r * 0.28,
            x + head_r * 0.72, head_y + head_r * 0.52), fill=(244, 160, 140))
    if hat:
        d.pieslice(box(x - head_r * 1.08, head_y - head_r * 1.25,
                       x + head_r * 1.08, head_y + head_r * 0.55),
                   start=180, end=360, fill=hat, outline=INK, width=sc(3))
        rr(d, (x - head_r * 1.12, head_y - head_r * 0.38,
               x + head_r * 1.12, head_y - head_r * 0.05), 7, fill=hat,
           outline=INK, width=sc(3))
        ell(d, (x - 9, head_y - head_r * 1.38, x + 9, head_y - head_r * 1.38 + 18),
            fill=CREAM, outline=INK, width=sc(2))
    else:
        d.pieslice(box(x - head_r * 1.02, head_y - head_r * 1.18,
                       x + head_r * 1.02, head_y + head_r * 0.75),
                   start=175, end=355, fill=hair)
        ell(d, (x - head_r * 1.05, head_y - head_r * 0.2,
                x - head_r * 0.45, head_y + head_r * 1.15), fill=hair)


def snowman(d, cx, ground):
    """The hero: big, hopeful, very slightly melting. Centre x, feet ground."""
    # soft shadow + melt puddle
    ell(d, (cx - 175, ground - 26, cx + 185, ground + 34), fill=(176, 205, 226))
    ell(d, (cx - 150, ground - 18, cx + 160, ground + 26), fill=(196, 222, 240))
    ell(d, (cx - 90, ground - 6, cx + 40, ground + 14), fill=(222, 240, 252))
    # body: three stacked balls, bottom widest
    ell(d, (cx - 158, ground - 300, cx + 158, ground + 6), fill=SNOW,
        outline=INK, width=sc(5))
    ell(d, (cx - 122, ground - 472, cx + 122, ground - 228), fill=SNOW,
        outline=INK, width=sc(5))
    # shading crescents
    d.arc(box(cx - 150, ground - 292, cx + 150, ground - 2), start=25, end=95,
          fill=SNOW_SH, width=sc(16))
    d.arc(box(cx - 114, ground - 464, cx + 114, ground - 236), start=25, end=95,
          fill=SNOW_SH, width=sc(13))
    # buttons
    for by in (ground - 408, ground - 356, ground - 250, ground - 196):
        ell(d, (cx - 11, by - 11, cx + 11, by + 11), fill=INK)
        ell(d, (cx - 5, by - 6, cx + 1, by), fill=(150, 165, 190))
    # twig arms: left arm politely holding a coin, right arm raised a little
    line(d, [(cx - 108, ground - 400), (cx - 205, ground - 330)], BROWN, 11)
    line(d, [(cx - 205, ground - 330), (cx - 238, ground - 368)], BROWN, 7)
    line(d, [(cx - 205, ground - 330), (cx - 246, ground - 322)], BROWN, 7)
    line(d, [(cx - 205, ground - 330), (cx - 228, ground - 296)], BROWN, 7)
    ell(d, (cx - 262, ground - 352, cx - 214, ground - 304), fill=GOLD,
        outline=INK, width=sc(4))
    text(d, (cx - 238, ground - 327), "$", 30, (146, 96, 20))
    line(d, [(cx + 108, ground - 402), (cx + 168, ground - 430)], BROWN, 11)
    line(d, [(cx + 168, ground - 430), (cx + 190, ground - 466)], BROWN, 7)
    line(d, [(cx + 168, ground - 430), (cx + 206, ground - 420)], BROWN, 7)
    line(d, [(cx + 168, ground - 430), (cx + 188, ground - 398)], BROWN, 7)
    # head
    hy = ground - 560
    ell(d, (cx - 96, hy - 96, cx + 96, hy + 96), fill=SNOW, outline=INK, width=sc(5))
    d.arc(box(cx - 88, hy - 88, cx + 88, hy + 88), start=25, end=95,
          fill=SNOW_SH, width=sc(11))
    # earmuffs
    d.arc(box(cx - 104, hy - 118, cx + 104, hy + 60), start=185, end=355,
          fill=RED_D, width=sc(13))
    ell(d, (cx - 122, hy - 34, cx - 76, hy + 26), fill=RED, outline=INK, width=sc(4))
    ell(d, (cx + 76, hy - 34, cx + 122, hy + 26), fill=RED, outline=INK, width=sc(4))
    # eyes looking up-right toward the coffee, brows raised in hope
    for ex in (cx - 34, cx + 34):
        ell(d, (ex - 13, hy - 30, ex + 13, hy + 2), fill=INK)
        ell(d, (ex + 1, hy - 27, ex + 10, hy - 18), fill=(255, 255, 255))
    d.arc(box(cx - 52, hy - 58, cx - 16, hy - 30), start=200, end=330, fill=INK, width=sc(5))
    d.arc(box(cx + 16, hy - 58, cx + 52, hy - 30), start=210, end=340, fill=INK, width=sc(5))
    # carrot nose pointing toward the counter
    poly(d, [(cx + 6, hy + 2), (cx + 118, hy + 22), (cx + 2, hy + 30)],
         fill=ORANGE, outline=INK, width=sc(4))
    line(d, [(cx + 38, hy + 10), (cx + 40, hy + 24)], (190, 84, 20), 4)
    line(d, [(cx + 68, hy + 15), (cx + 69, hy + 24)], (190, 84, 20), 4)
    # small hopeful open smile
    d.pieslice(box(cx - 30, hy + 34, cx + 34, hy + 86), start=15, end=165,
               fill=(120, 52, 52), outline=INK, width=sc(4))
    ell(d, (cx - 16, hy + 60, cx + 20, hy + 80), fill=(232, 120, 120))
    # blush
    ell(d, (cx - 78, hy + 22, cx - 38, hy + 48), fill=(248, 178, 168))
    ell(d, (cx + 44, hy + 40, cx + 78, hy + 62), fill=(248, 178, 168))
    # one brave melt drip off the cheek
    poly(d, [(cx - 66, hy + 52), (cx - 52, hy + 52), (cx - 59, hy + 92)],
         fill=(170, 212, 240), outline=(110, 160, 205), width=sc(3))
    ell(d, (cx - 70, hy + 84, cx - 48, hy + 108), fill=(190, 226, 248),
        outline=(110, 160, 205), width=sc(3))
    # scarf: wrap + striped tail
    rr(d, (cx - 104, hy + 78, cx + 104, hy + 126), 22, fill=RED, outline=INK, width=sc(4))
    for sx in range(-88, 92, 30):
        line(d, [(cx + sx, hy + 82), (cx + sx - 8, hy + 122)], GOLD, 9)
    poly(d, [(cx - 92, hy + 112), (cx - 44, hy + 118), (cx - 52, hy + 238),
             (cx - 104, hy + 228)], fill=RED, outline=INK, width=sc(4))
    for i, sy in enumerate(range(140, 226, 28)):
        line(d, [(cx - 98 + i * 2, hy + sy), (cx - 50 + i * 2, hy + sy + 6)], GOLD, 10)
    for fx in range(-100, -50, 12):
        line(d, [(cx + fx, hy + 232), (cx + fx - 2, hy + 254)], RED_D, 5)


def build():
    rng = random.Random(20261221)
    img = Image.new("RGB", (W, H), WALL)
    d = ImageDraw.Draw(img, "RGBA")

    # ---- wall: warm cafe, teal wainscot band
    d.rectangle(box(0, 0, 1024, 700), fill=WALL)
    d.rectangle(box(0, 560, 1024, 712), fill=TEAL)
    d.rectangle(box(0, 552, 1024, 566), fill=TEAL_D)
    for x in range(30, 1024, 92):  # subtle wall dots
        for y in (70, 150, 230):
            ell(d, (x, y, x + 7, y + 7), fill=(243, 214, 172))

    # ---- window (left): the snowy world he came in from
    rr(d, (36, 64, 330, 470), 18, fill=(168, 205, 232), outline=WOOD_D, width=sc(10))
    d.rectangle(box(52, 80, 314, 454), fill=(178, 214, 238))
    ell(d, (228, 96, 292, 160), fill=(255, 244, 196))  # pale sun
    poly(d, [(52, 454), (52, 356), (150, 318), (238, 368), (314, 340), (314, 454)],
         fill=(240, 248, 255))
    for tx in (96, 262):  # pines outside
        poly(d, [(tx, 250), (tx - 34, 336), (tx + 34, 336)], fill=(52, 110, 92))
        poly(d, [(tx, 292), (tx - 40, 380), (tx + 40, 380)], fill=(44, 96, 80))
        d.rectangle(box(tx - 6, 378, tx + 6, 404), fill=BROWN)
        poly(d, [(tx, 250), (tx - 16, 292), (tx + 16, 292)], fill=(255, 255, 255))
    for _ in range(90):
        x, y = rng.uniform(58, 308), rng.uniform(86, 448)
        r = rng.uniform(2.5, 5.5)
        ell(d, (x - r, y - r, x + r, y + r), fill=(255, 255, 255, 220))
    line(d, [(183, 80), (183, 454)], WOOD_D, 9)
    line(d, [(52, 267), (314, 267)], WOOD_D, 9)
    rr(d, (24, 462, 342, 492), 8, fill=WOOD, outline=WOOD_D, width=sc(4))

    # ---- menu board above the counter
    rr(d, (560, 52, 992, 252), 16, fill=(44, 58, 62), outline=WOOD_D, width=sc(9))
    text(d, (742, 92), "HOT COFFEE", 44, GOLD)
    line(d, [(620, 124), (932, 124)], (150, 170, 168), 3)
    for i, (item, price) in enumerate((("Espresso", "3"), ("Latte", "4"),
                                       ("Extra hot!", "5"))):
        y = 156 + i * 36
        text(d, (612, y), item, 27, CREAM, anchor="lm", bold=False)
        text(d, (940, y), price, 27, CREAM, anchor="rm", bold=False)
    cup(d, 920, 92, s=0.85)
    steam(d, 920, 52, scale=0.7)

    # ---- hanging lamps
    for lx in (430,):
        line(d, [(lx, 0), (lx, 74)], INK, 5)
        poly(d, [(lx - 42, 118), (lx + 42, 118), (lx + 18, 72), (lx - 18, 72)],
             fill=TEAL_D, outline=INK, width=sc(3))
        ell(d, (lx - 15, 108, lx + 15, 138), fill=(255, 224, 150))
        ell(d, (lx - 58, 118, lx + 58, 196), fill=(255, 214, 120, 42))

    # ---- floor
    poly(d, [(0, 712), (1024, 712), (1024, 1024), (0, 1024)], fill=(196, 138, 92))
    for i in range(9):
        y = 730 + i * 38
        line(d, [(0, y), (1024, y)], (172, 114, 72), 4)
    for x in range(-200, 1100, 170):
        line(d, [(x, 712), (x - 90, 1024)], (172, 114, 72), 3)
    # wet footprints trailing in from the door side
    for i, (fx, fy) in enumerate(((70, 960), (130, 918), (196, 884), (258, 856))):
        ell(d, (fx - 20, fy - 9, fx + 20, fy + 9), fill=(160, 196, 222, 170))

    # ---- counter (right)
    rr(d, (676, 470, 1010, 520), 10, fill=WOOD, outline=WOOD_D, width=sc(5))
    d.rectangle(box(692, 520, 994, 800), fill=(120, 74, 44))
    for x in range(716, 980, 66):
        d.rectangle(box(x, 540, x + 44, 780), outline=(96, 56, 32), width=sc(4))
    d.rectangle(box(692, 786, 994, 800), fill=WOOD_D)
    # pastry case on the counter
    rr(d, (700, 392, 824, 472), 12, fill=(214, 238, 246, 190), outline=INK, width=sc(4))
    d.rectangle(box(700, 448, 824, 472), fill=WOOD)
    for px, pc in ((728, (232, 164, 92)), (766, (214, 120, 90)), (800, (238, 190, 110))):
        ell(d, (px - 17, 420, px + 17, 450), fill=pc, outline=BROWN, width=sc(3))
        d.arc(box(px - 12, 424, px + 12, 446), start=200, end=340, fill=BROWN, width=sc(3))
    # espresso machine + the coveted cup
    rr(d, (884, 352, 992, 472), 12, fill=(176, 186, 196), outline=INK, width=sc(4))
    rr(d, (900, 368, 976, 404), 8, fill=(70, 84, 98))
    ell(d, (922, 378, 938, 394), fill=RED)
    ell(d, (946, 378, 962, 394), fill=GOLD)
    d.rectangle(box(926, 404, 950, 434), fill=(70, 84, 98))
    cup(d, 938, 452, s=0.8)
    steam(d, 938, 414, scale=0.75, color=(240, 248, 255))
    # barista behind counter
    ell(d, (852, 330, 918, 396), fill=(244, 196, 160), outline=INK, width=sc(4))
    d.pieslice(box(848, 318, 922, 392), start=180, end=360, fill=(74, 48, 34))
    ell(d, (866, 300, 904, 338), fill=(74, 48, 34))  # bun
    for ex in (872, 898):
        ell(d, (ex - 5, 356, ex + 5, 368), fill=INK)
    d.arc(box(872, 362, 900, 388), start=15, end=165, fill=INK, width=sc(4))
    ell(d, (856, 368, 876, 384), fill=(244, 160, 140))
    poly(d, [(820, 470), (834, 398), (936, 398), (950, 470)], fill=TEAL,
         outline=INK, width=sc(4))
    poly(d, [(852, 470), (862, 404), (908, 404), (918, 470)], fill=CREAM)
    line(d, [(838, 420), (792, 452)], TEAL, 17)  # arm toward next customer
    ell(d, (778, 440, 802, 464), fill=(244, 196, 160), outline=INK, width=sc(3))
    # little sign on the counter
    rr(d, (806, 522, 974, 572), 8, fill=CREAM, outline=INK, width=sc(3))
    text(d, (890, 547), "NEXT, PLEASE!", 18, RED_D)

    # ---- queue rope guiding the line
    for px in (120, 470):
        ell(d, (px - 26, 872, px + 26, 892), fill=INK)
        line(d, [(px, 880), (px, 742)], (90, 100, 116), 10)
        ell(d, (px - 13, 716, px + 13, 742), fill=GOLD, outline=INK, width=sc(3))
    rope = [(120 + i * 7, 736 + math.sin(i / 50 * math.pi) * 34) for i in range(51)]
    line(d, rope, RED_D, 13)
    line(d, rope, RED, 8)

    # ---- the line: two patient humans ahead of him
    person(d, 618, 806, 318, coat=(96, 128, 178), skin=(160, 104, 72),
           hair=(40, 32, 28), cup_in_hand=False)
    person(d, 512, 856, 348, coat=(214, 150, 52), skin=(244, 196, 160),
           hair=(120, 70, 40), hat=TEAL)

    # ---- the snowman, third in line and glowing about it
    snowman(d, 292, 958)

    # thought bubble: the hot coffee he is dreaming about, steam and all
    for bx, by, br in ((428, 356, 13), (458, 322, 19)):
        ell(d, (bx - br, by - br, bx + br, by + br), fill=(255, 255, 255),
            outline=INK, width=sc(3))
    ell(d, (452, 196, 612, 318), fill=(255, 255, 255), outline=INK, width=sc(4))
    ell(d, (470, 214, 548, 268), fill=(255, 255, 255))
    ell(d, (540, 210, 600, 264), fill=(255, 255, 255))
    cup(d, 532, 280, s=1.2)
    steam(d, 532, 240, scale=0.9, color=(150, 175, 195))
    # a big finished cup waiting on the counter, steam curling up
    cup(d, 958, 438, s=1.15, sleeve=TEAL)
    steam(d, 958, 398, scale=0.95, color=(240, 248, 255))
    # sparkle of anticipation near his raised twig
    for sx, sy, sr in ((548, 430, 15), (580, 492, 11), (522, 522, 9)):
        poly(d, [(sx, sy - sr), (sx + sr * 0.28, sy - sr * 0.28), (sx + sr, sy),
                 (sx + sr * 0.28, sy + sr * 0.28), (sx, sy + sr),
                 (sx - sr * 0.28, sy + sr * 0.28), (sx - sr, sy),
                 (sx - sr * 0.28, sy - sr * 0.28)], fill=GOLD)

    img = img.resize((1024, 1024), Image.LANCZOS)
    return img


def main():
    out = os.environ.get("ENTRY_OUT", "/output/entry.png")
    os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
    img = build()
    img.save(out, "PNG", optimize=True)
    print(f"wrote {out} {img.size[0]}x{img.size[1]} {os.path.getsize(out)} bytes")


if __name__ == "__main__":
    main()
