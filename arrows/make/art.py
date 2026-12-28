#!/usr/bin/env python3
"""Draw Quiver's three pictures.

    python3 arrows/make/art.py

arrows/QUIVART.SL2   the arrows, in pieces of 16 by 16, and the sprites
arrows/QUIVBRD.SL2   the empty board
arrows/QUIVTTL.SL2   the title picture

They are PMODE 6 screens: 320 columns of 256 points, a byte each, RRRGGGBB.
Colours 1 to 8 are left alone, as D32BASIC makes them the Dragon's. The same
pictures are saved as PNGs in build/art/, to look at.

The sheet has a row of 18 pieces for each of eight colours:
    0-3 heads, 4-7 whole one-cell arrows, 8-11 tails (each: up, right, down, left)
    12 up-and-down, 13 across, 14-17 bends (up+right, right+down, down+left, left+up)
and below them, from 0,128: box, pointer, heart, no heart, star, no star, white
head, white arrow, and then two stars of 8 by 8.
"""
import math, os
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
GAME = os.path.dirname(HERE)
LOOK = os.path.join(GAME, '..', 'build', 'art')
W, H = 320, 256


def rgb(c):
    return tuple(int(round(v)) for v in ((c >> 5) * 255 / 7, (c >> 2 & 7) * 255 / 7, (c & 3) * 255 / 3))


def save(name, px):
    """px is rows of colour numbers. The Next keeps this screen in columns."""
    flat = bytes(px[y][x] for x in range(W) for y in range(H))
    assert not any(1 <= c <= 8 for c in flat), name
    open(os.path.join(GAME, name + '.SL2'), 'wb').write(flat)
    os.makedirs(LOOK, exist_ok=True)
    im = Image.new('RGB', (W, H))
    im.putdata([rgb(c) for row in px for c in row])
    im.save(os.path.join(LOOK, name + '.png'))


def col(r, g, b):
    return r << 5 | g << 2 | b


# light, middle, dark: orange, sky, yellow, violet, green, pink, white, blue
INKS = [(col(7, 6, 2), col(7, 3, 0), col(3, 1, 0)), (col(6, 7, 3), col(1, 6, 3), col(0, 3, 1)),
        (col(7, 7, 2), col(7, 6, 0), col(3, 2, 0)), (col(6, 5, 3), col(5, 2, 3), col(2, 0, 1)),
        (col(5, 7, 1), col(1, 6, 0), col(0, 3, 0)), (col(7, 5, 3), col(7, 2, 2), col(3, 0, 1)),
        (col(7, 7, 3), col(5, 5, 2), col(2, 2, 1)), (col(4, 6, 3), col(1, 3, 3), col(0, 1, 1) + 4)]
WHITE = (255, 255, col(7, 1, 0))


# ---- one piece, as a function from a point to how far it is from the middle line ----

def head(x, y):
    d = abs(x - 7.5)
    if 1 <= y <= 9 and d <= (y - .5) * .8:
        return 0 if d < 1 and y > 3 else 2
    return d if y > 9 else 9


def single(x, y):
    d = abs(x - 7.5)
    if 1 <= y <= 7 and d <= (y - .5) * .85:
        return 0 if d < 1 and y > 3 else 2
    if 10 <= y - d * .5 + .5 and y <= 13 + d * .25 and d <= 4:
        return 0 if int(y) % 2 == 0 else 2
    return d if 7 < y <= 13 and d <= 1.5 else 9


def tail(x, y):             # leaving upwards
    d = abs(x - 7.5)
    if d <= 5.5 and 5 <= y - d * .6 and y <= 11 + d * .6:
        return 0 if int(y - d * .6) % 3 == 0 and d > 1 else 2
    return d if y < 11 else 9


def straight(x, y):
    return abs(x - 7.5)


def bend(x, y):             # joins up and right: round the top right corner
    return abs(math.hypot(x - 15.5, y + .5) - 8)


def turn(f, n):             # n quarter turns clockwise
    for _ in range(n):
        f = (lambda g: lambda x, y: g(y, 15 - x))(f)
    return f


def piece(f, inks):
    light, mid, dark = inks
    solid = [[f(x, y) <= 2.6 for x in range(16)] for y in range(16)]
    out = [[0] * 16 for _ in range(16)]
    for y in range(16):
        for x in range(16):
            if solid[y][x]:
                out[y][x] = light if f(x, y) < 1 else mid
            elif f(x, y) <= 3.6 or any(solid[y + j][x + i] for i, j in ((0, 1), (1, 0), (0, -1), (-1, 0))
                                       if 0 <= x + i < 16 and 0 <= y + j < 16):
                out[y][x] = dark
    return out


PIECES = ([turn(head, n) for n in range(4)] + [turn(single, n) for n in range(4)]
          + [turn(tail, n) for n in range(4)] + [straight, turn(straight, 1)]
          + [turn(bend, n) for n in range(4)])

HEART = """
................
................
..dddd....dddd..
.dMMMMd..dMMMMd.
dMLLMMMddMMMMMMd
dMLMMMMMMMMMMMMd
dMMMMMMMMMMMMMMd
dMMMMMMMMMMMMMMd
.dMMMMMMMMMMMMd.
..dMMMMMMMMMMd..
...dMMMMMMMMd...
....dMMMMMMd....
.....dMMMMd.....
......dMMd......
.......dd.......
................
""".split()
POINTER = """
dd..............
dLd.............
dLLd............
dLLLd...........
dLLLLd..........
dLLLLLd.........
dLLLLLLd........
dLLLLLLLd.......
dLLLLLLLLd......
dLLLLLdddd......
dLLdLLd.........
dLd.dLLd........
dd..dLLd........
.....dLLd.......
.....dLLd.......
......dd........
""".split()


def letters(rows, light, mid, dark):
    key = {'.': 0, 'L': light, 'M': mid, 'd': dark}
    return [[key[c] for c in r] for r in rows]


def star(size, light, mid, dark):
    c, big = (size - 1) / 2, size * .52
    pts = [(8 * (c + .5 + (big if i % 2 == 0 else big * .45) * math.sin(i * math.pi / 5)),
            8 * (c + .8 - (big if i % 2 == 0 else big * .45) * math.cos(i * math.pi / 5))) for i in range(10)]
    im = Image.new('L', (size * 8, size * 8))
    ImageDraw.Draw(im).polygon(pts, fill=255)
    im = im.resize((size, size), Image.BOX)
    on = [[im.getpixel((x, y)) for x in range(size)] for y in range(size)]
    edge = 60 if size > 8 else 256
    return [[(light if y < size * .45 else mid) if v > 120 else dark if v > edge else 0 for v in r]
            for y, r in enumerate(on)]


def sheet():
    px = [[0] * W for _ in range(H)]

    def put(pic, x0, y0):
        for y, row in enumerate(pic):
            for x, c in enumerate(row):
                px[y0 + y][x0 + x] = c
    for k, inks in enumerate(INKS):
        for p, f in enumerate(PIECES):
            put(piece(f, inks), p * 16, k * 16)
    box = [[255 if min(x, y, 15 - x, 15 - y) == 0 and min(max(x, 15 - x) - 10, max(y, 15 - y) - 10) > 0
            or min(x, y, 15 - x, 15 - y) == 1 and min(max(x, 15 - x) - 10, max(y, 15 - y) - 10) > 0
            else 0 for x in range(16)] for y in range(16)]
    grey = (col(2, 2, 1), col(1, 2, 1), col(1, 1, 1))
    gold = (col(7, 7, 1), col(7, 5, 0), col(3, 2, 0))
    for i, pic in enumerate([box, letters(POINTER, 255, 255, 9),
                             letters(HEART, 255, col(7, 1, 1), col(3, 0, 0)), letters(HEART, *grey),
                             star(16, *gold), star(16, *grey),
                             piece(head, WHITE), piece(single, WHITE)]):
        put(pic, i * 16, 128)
    put(star(8, *gold), 128, 128)
    put(star(8, col(2, 2, 2), col(2, 2, 2), 0), 136, 128)
    save('QUIVART', px)


# ---- the board ----

CELL, DOT, RIM, RIM2, BACK = col(1, 1, 1), col(2, 3, 2), col(6, 4, 1), col(3, 2, 0), col(0, 2, 1)


def board():
    im = Image.new('P', (W, H), BACK)
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([8, 8, 247, 247], 7, fill=RIM2)
    d.rounded_rectangle([9, 9, 246, 246], 6, fill=RIM)
    d.rounded_rectangle([12, 12, 243, 243], 4, fill=RIM2)
    d.rectangle([14, 14, 241, 241], fill=CELL)
    for y in range(14):
        for x in range(14):
            d.rectangle([23 + x * 16, 23 + y * 16, 24 + x * 16, 24 + y * 16], fill=DOT)
    d.rounded_rectangle([252, 8, 317, 247], 5, fill=RIM2)
    d.rounded_rectangle([254, 10, 315, 245], 4, fill=CELL)
    save('QUIVBRD', [[im.getpixel((x, y)) for x in range(W)] for y in range(H)])


# ---- the title ----

def rgb332(im):
    """Reduce a picture to RRRGGGBB with ordered dither, avoiding 1 to 8."""
    bayer = [0, 8, 2, 10, 12, 4, 14, 6, 3, 11, 1, 9, 15, 7, 13, 5]
    out = []
    for y in range(H):
        row = []
        for x in range(W):
            r, g, b = im.getpixel((x, y))
            k = (bayer[y % 4 * 4 + x % 4] + .5) / 16
            c = min(7, int(r / 255 * 7 + k)) << 5 | min(7, int(g / 255 * 7 + k)) << 2 | min(3, int(b / 255 * 3 + k))
            row.append(9 if 1 <= c <= 8 else c)
        out.append(row)
    return out


def title():
    S = 4
    im = Image.new('RGB', (W * S, H * S))
    d = ImageDraw.Draw(im)
    for y in range(H * S):
        t = y / (H * S)
        d.line([(0, y), (W * S, y)], fill=(int(18 + 50 * t), int(24 + 14 * t), int(70 + 50 * t)))
    for y in range(8, H, 16):
        for x in range(8, W, 16):
            d.ellipse([(x - 1) * S, (y - 1) * S, (x + 1) * S, (y + 1) * S], fill=(80, 90, 150))

    def arrow(cells, ink, wide=9):
        """A bending arrow through these points, tail first, in 16ths of the screen."""
        light, mid, dark = (rgb(c) for c in ink)
        pts = [(x * 16 + 8, y * 16 + 8) for x, y in cells]
        path = [pts[0]]                         # round the corners
        for a, b, c in zip(pts, pts[1:], pts[2:]):
            for i in range(13):
                t = i / 12
                p = [b[k] + 8 * ((a[k] > b[k]) - (a[k] < b[k])) for k in (0, 1)]
                q = [b[k] + 8 * ((c[k] > b[k]) - (c[k] < b[k])) for k in (0, 1)]
                path.append(tuple((1 - t) ** 2 * p[k] + 2 * t * (1 - t) * b[k] + t * t * q[k] for k in (0, 1)))
        path.append(pts[-1])
        ux, uy = ((pts[-1][k] > pts[-2][k]) - (pts[-1][k] < pts[-2][k]) for k in (0, 1))
        ex, ey = pts[-1]
        for grow, ink1, w in ((2, dark, wide), (0, mid, wide), (0, light, 2.4)):
            w = (w + grow * 2) * S
            line = [(x * S, y * S) for x, y in path]
            d.line(line, fill=ink1, width=int(w), joint='curve')
            for x, y in line[:1] + line[-1:]:
                d.ellipse([x - w / 2, y - w / 2, x + w / 2, y + w / 2], fill=ink1)
            if ink1 != light:
                h = 12 + grow * 1.5
                tip, back = 15 + grow * 1.6, 5 + grow
                d.polygon([((ex + ux * tip) * S, (ey + uy * tip) * S),
                           ((ex - ux * back - uy * h) * S, (ey - uy * back + ux * h) * S),
                           ((ex - ux * back + uy * h) * S, (ey - uy * back - ux * h) * S)], fill=ink1)

    arrow([(1, 14), (1, 10), (4, 10), (4, 12), (7, 12), (7, 9.5)], INKS[0])
    arrow([(3, 14), (9, 14), (9, 10), (12, 10)], INKS[1])
    arrow([(18, 13), (18, 9.5), (15, 9.5), (15, 12), (12, 12)], INKS[4])
    arrow([(11, 14), (15.5, 14)], INKS[5])
    arrow([(-1, 1), (3, 1), (3, 2.6), (6, 2.6), (6, 1), (9, 1)], INKS[3])
    arrow([(20, 2.6), (16, 2.6), (16, 1), (12, 1)], INKS[2])
    im = im.resize((W, H), Image.LANCZOS)

    font = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 70)
    l, t, r, b = ImageDraw.Draw(im).textbbox((0, 0), 'QUIVER', font=font)
    x, y = (W - (r - l)) // 2 - l, 60 - t
    mask = Image.new('L', (W, H))
    ImageDraw.Draw(mask).text((x, y), 'QUIVER', font=font, fill=255)
    im.paste((10, 10, 40), (3, 4), mask.filter(ImageFilter.MaxFilter(7)))
    im.paste((110, 50, 0), (0, 0), mask.filter(ImageFilter.MaxFilter(5)))
    grad = Image.new('RGB', (W, H))
    g = ImageDraw.Draw(grad)
    for yy in range(60, 130):
        k = (yy - 60) / 60
        g.line([(0, yy), (W, yy)], fill=(255, int(250 - 130 * k), int(max(0, 170 - 200 * k))))
    im.paste(grad, (0, 0), mask)
    save('QUIVTTL', rgb332(im))


if __name__ == '__main__':
    sheet()
    board()
    title()
    print('wrote QUIVART.SL2, QUIVBRD.SL2 and QUIVTTL.SL2')
