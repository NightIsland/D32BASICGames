#!/usr/bin/env python3
"""Draw Trinket's three pictures.

    python3 match3/make/art.py

match3/TRINKART.SL2   the pieces, the sprites, the big numbers and the tiles
match3/TRINKBRD.SL2   the frame round the board. The board itself is colour 0,
                      see-through, so that the tiles show behind it
match3/TRINKTTL.SL2   the title picture

They are PMODE 6 screens: 320 columns of 256 points, a byte each, RRRGGGBB.
Colours 1 to 8 are left alone, as D32BASIC makes them the Dragon's. The same
pictures are saved as PNGs in build/art/, to look at.

The sheet, in cells of 32 by 32:
    rows 0 to 2   trinkets 1 to 7 at 32, 64 ... 224: plain, blazing, crossed
    row 3         the dragon's eye, then four pictures of a trinket vanishing
    y 128         sprites, 16 by 16: box, pointer, chosen box, star, no star,
                  a sparkle, and at 128 two stars of 8 by 8
    y 160         the numbers 0 to 9, 16 by 24
    row 6         the board's cells: two plain, a gold plate, a thick gold plate
"""
import math, os, random
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
GAME = os.path.dirname(HERE)
LOOK = os.path.join(GAME, '..', 'build', 'art')
W, H = 320, 256
S = 8                       # everything is drawn this much bigger, then reduced
FONT = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'


def rgb(c):
    return tuple(int(round(v)) for v in ((c >> 5) * 255 / 7, (c >> 2 & 7) * 255 / 7, (c & 3) * 255 / 3))


OURS = [c for c in range(9, 256)]
near = {}


def colour(p):              # the nearest colour that isn't 0 to 8
    if p not in near:
        near[p] = min(OURS, key=lambda c: sum(k * (a - b) ** 2 for k, a, b in zip((3, 4, 2), rgb(c), p)))
    return near[p]


def save(name, px):
    """px is rows of colour numbers. The Next keeps this screen in columns."""
    flat = bytes(px[y][x] for x in range(W) for y in range(H))
    assert not any(1 <= c <= 8 for c in flat), name
    open(os.path.join(GAME, name + '.SL2'), 'wb').write(flat)
    os.makedirs(LOOK, exist_ok=True)
    im = Image.new('RGB', (W, H))
    im.putdata([rgb(c) for row in px for c in row])
    im.save(os.path.join(LOOK, name + '.png'))


def blank():
    return [[0] * W for _ in range(H)]


def put(px, pic, x0, y0):
    for y, row in enumerate(pic):
        for x, c in enumerate(row):
            px[y0 + y][x0 + x] = c


def reduce(im, w, h):       # a big RGBA picture to rows of colours, 0 where it is empty
    im = im.resize((w, h), Image.BOX)
    out = []
    for y in range(h):
        row = []
        for x in range(w):
            r, g, b, a = im.getpixel((x, y))
            row.append(colour((r, g, b)) if a > 127 else 0)
        out.append(row)
    return out


# ---- the trinkets ----

def ring(n, r=1, turn=0, sx=1, sy=1):
    return [(math.sin(2 * math.pi * (i + turn) / n) * r * sx, -math.cos(2 * math.pi * (i + turn) / n) * r * sy)
            for i in range(n)]


def heart():
    pts = []
    for i in range(24):
        t = 2 * math.pi * i / 24
        pts.append((math.sin(t) ** 3 * 1.0,
                    -(13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)) / 16.2 - .06))
    return pts


# outline, how big the flat top is, and dark, middle, light, pale
KINDS = {
    1: (heart(), .55, ((90, 0, 0), (215, 15, 30), (255, 90, 80), (255, 215, 200))),
    2: ([(-.45, -1), (.45, -1), (.8, -.65), (.8, .65), (.45, 1), (-.45, 1), (-.8, .65), (-.8, -.65)], .55,
        ((0, 60, 10), (0, 160, 40), (70, 230, 90), (215, 255, 200))),
    3: ([(-.62, -.72), (.62, -.72), (1, -.2), (0, 1), (-1, -.2)], .5,
        ((0, 20, 110), (20, 80, 235), (80, 175, 255), (220, 245, 255))),
    4: (ring(28, .95), .7, ((110, 60, 0), (240, 170, 0), (255, 225, 40), (255, 255, 190))),
    5: ([(0, -.98), (.2, -.85), (1, .6), (.88, .8), (-.88, .8), (-1, .6), (-.2, -.85)], .45,
        ((60, 0, 90), (150, 30, 210), (210, 110, 255), (250, 215, 255))),
    6: (ring(28, .92), 0, ((95, 85, 115), (190, 185, 205), (240, 235, 245), (255, 255, 255))),
    7: ([(0, -1), (.95, 0), (0, 1), (-.95, 0)], .5,
        ((110, 30, 0), (240, 100, 0), (255, 165, 40), (255, 235, 185))),
}


def mix(ramp, t):
    t = max(0, min(.999, t)) * 3
    i = int(t)
    return tuple(int(a + (b - a) * (t - i)) for a, b in zip(ramp[i], ramp[i + 1])) + (255,)


def trinket(d, kind, cx, cy, r, line=1.2):
    """Draw trinket `kind` round cx,cy. line is the outline's width."""
    pts, flat, ramp = KINDS[kind]
    edge = tuple(int(c * .45) for c in ramp[0]) + (255,)
    at = lambda k, dx=0, dy=0: [(cx + (x * k + dx) * r, cy + (y * k + dy) * r) for x, y in pts]
    big = [(cx + x * (r + line * S / 2), cy + y * (r + line * S / 2)) for x, y in pts]
    d.polygon(big, fill=edge)
    d.line(big + big[:2], fill=edge, width=int(line * S), joint='curve')
    if kind == 6:                               # a pearl: rings of light
        for i in range(24):
            k = 1 - i / 24
            q = r * .92 * k
            o = r * .32 * (1 - k)
            d.ellipse([cx - o - q, cy - o - q, cx - o + q, cy - o + q], fill=mix(ramp, .12 + .9 * (1 - k)))
        d.ellipse([cx - r * .5, cy - r * .55, cx - r * .15, cy - r * .22], fill=(255, 255, 255, 255))
        d.arc([cx - r * .7, cy - r * .7, cx + r * .7, cy + r * .7], 20, 80, fill=(255, 205, 225, 255), width=int(r * .12))
        return
    outer, inner = at(1), at(flat, 0, -.04)
    n = len(pts)
    for i in range(n):                          # the sides, each lit by the way it faces
        j = (i + 1) % n
        ex, ey = pts[j][0] - pts[i][0], pts[j][1] - pts[i][1]
        k = math.hypot(ex, ey) or 1
        lit = (ey * -.5 + -ex * -.85) / k
        d.polygon([outer[i], outer[j], inner[j], inner[i]], fill=mix(ramp, .36 + lit * .42))
    d.polygon(inner, fill=mix(ramp, .5))
    if kind == 4:                               # a coin, with a dragon's claw mark
        d.polygon(at(.62, 0, -.04), fill=mix(ramp, .36))
        for a in (-.32, 0, .32):
            d.polygon([(cx + (a - .1) * r, cy - .4 * r), (cx + (a + .12) * r, cy - .4 * r),
                       (cx + (a * .5 - .04) * r, cy + .42 * r)], fill=mix(ramp, .08))
    else:                                       # light across the flat top
        xs, ys = [p[0] for p in inner], [p[1] for p in inner]
        m = Image.new('L', d.im.size, 0)
        ImageDraw.Draw(m).polygon(inner, fill=255)
        w = max(xs) - min(xs)
        shine = Image.new('L', d.im.size, 0)
        ImageDraw.Draw(shine).polygon([(min(xs), min(ys)), (min(xs) + w * .75, min(ys)), (min(xs), min(ys) + w * .8)], fill=255)
        both = Image.composite(shine, Image.new('L', d.im.size, 0), m)
        d._image.paste(mix(ramp, .78), (0, 0), both)
    x, y = cx - r * .36, cy - r * .5
    if kind != 4:
        d.ellipse([x - r * .13, y - r * .1, x + r * .13, y + r * .1], fill=mix(ramp, 1))


def canvas(w, h, back=(0, 0, 0, 0)):
    im = Image.new('RGBA', (w * S, h * S), back)
    d = ImageDraw.Draw(im)
    d._image = im
    return im, d


def star_points(cx, cy, n, r1, r2, turn=0):
    return [(cx + math.sin(math.pi * (i + turn) / n) * (r1 if i % 2 == 0 else r2),
             cy - math.cos(math.pi * (i + turn) / n) * (r1 if i % 2 == 0 else r2)) for i in range(2 * n)]


def cell(kind, special):
    im, d = canvas(32, 32)
    c = 16 * S
    if special == 1:                            # blazing: a burst of flame behind it
        d.polygon(star_points(c, c, 11, 15.9 * S, 11 * S), fill=(200, 40, 0, 255))
        d.polygon(star_points(c, c, 11, 14.6 * S, 10 * S), fill=(255, 220, 0, 255))
        trinket(d, kind, c, c, 9.4 * S)
    elif special == 2:                          # crossed: arrows of light four ways
        for grow, ink in ((0, (30, 90, 160, 255)), (1.2, (225, 255, 255, 255))):
            for ux, uy in ((0, -1), (1, 0), (0, 1), (-1, 0)):
                tip, back, wide = 16 - grow * 1.2, 9.5, 6.5 - grow
                d.polygon([(c + ux * tip * S, c + uy * tip * S),
                           (c + (ux * back - uy * wide) * S, c + (uy * back + ux * wide) * S),
                           (c + (ux * back + uy * wide) * S, c + (uy * back - ux * wide) * S)], fill=ink)
        trinket(d, kind, c, c, 9.4 * S)
    else:
        trinket(d, kind, c, c, 12.8 * S)
    return reduce(im, 32, 32)


def eye(d, cx, cy, r, slit=.2):
    """A dragon's eye in a ring of gold."""
    for k, ink in ((1.0, (70, 35, 0)), (.94, (255, 200, 30)), (.84, (150, 85, 0)), (.78, (10, 40, 20))):
        d.ellipse([cx - r * k, cy - r * k, cx + r * k, cy + r * k], fill=ink + (255,))
    for i in range(40):                         # the iris, brighter to the middle
        k = .74 * (1 - i / 40)
        t = i / 40
        d.ellipse([cx - r * k, cy - r * k, cx + r * k, cy + r * k],
                  fill=(int(20 + 235 * t), int(150 + 100 * t), int(60 - 40 * t), 255))
    d.polygon([(cx, cy - r * .74), (cx + r * slit, cy), (cx, cy + r * .74), (cx - r * slit, cy)], fill=(10, 20, 10, 255))
    d.ellipse([cx - r * .45, cy - r * .5, cx - r * .15, cy - r * .22], fill=(255, 255, 255, 255))


def pop(i):                 # a ring that grows and breaks into sparks
    im, d = canvas(32, 32)
    c = 16 * S
    if i == 0:
        d.ellipse([c - 11 * S, c - 11 * S, c + 11 * S, c + 11 * S], fill=(255, 240, 120, 255))
        d.ellipse([c - 8 * S, c - 8 * S, c + 8 * S, c + 8 * S], fill=(255, 255, 255, 255))
    elif i == 1:
        d.polygon(star_points(c, c, 8, 15 * S, 8 * S), fill=(255, 215, 60, 255))
        d.polygon(star_points(c, c, 8, 10 * S, 6 * S), fill=(255, 255, 255, 255))
    else:
        for k in range(8):
            a = math.pi * k / 4 + (.2 if i == 3 else 0)
            far, big = ((10.5, 3.6), (13, 2.2))[i - 2]
            if k % 2:
                far *= .8
            x, y = c + math.sin(a) * far * S, c - math.cos(a) * far * S
            d.polygon(star_points(x, y, 4, big * S, big * .45 * S), fill=(255, 240, 150, 255) if i == 2 else (255, 200, 60, 255))
    return reduce(im, 32, 32)


# ---- the small things ----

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


def box(corner, ink, dark):
    """Shown at twice the size, so it goes round a whole cell."""
    out = [[0] * 16 for _ in range(16)]
    for y in range(16):
        for x in range(16):
            e, f = min(x, 15 - x), min(y, 15 - y)
            if min(e, f) == 0 and max(e, f) < corner:
                out[y][x] = ink
            elif min(e, f) == 1 and max(e, f) < corner:
                out[y][x] = dark
    return out


def small_star(size, points, light, dark):
    im, d = canvas(size, size)
    c = size * S / 2
    d.polygon(star_points(c, c + size * .04 * S, points, c * 1.02, c * (.46 if points == 5 else .22)), fill=dark)
    d.polygon(star_points(c, c + size * .04 * S, points, c * .78, c * (.36 if points == 5 else .16)), fill=light)
    return reduce(im, size, size)


def number(n):
    im, d = canvas(16, 24, (28, 20, 60, 255))
    f = ImageFont.truetype(FONT, 21 * S)
    l, t, r, b = d.textbbox((0, 0), str(n), font=f)
    x, y = 8 * S - (l + r) / 2, 12 * S - (t + b) / 2
    d.text((x + S, y + S), str(n), font=f, fill=(0, 0, 0, 255))
    d.text((x, y), str(n), font=f, fill=(255, 220, 80, 255))
    return reduce(im, 16, 24)


def tiles(kind):
    """A cell of the board. A tile's colours must all come from one block of 16,
    and the first of the block is see-through, so these are given by number."""
    block = [32, 32, 96, 160][kind]
    c = lambda g, b: block | g << 2 | b
    out = []
    for y in range(32):
        row = []
        for x in range(32):
            e = min(x, y, 31 - x, 31 - y)
            top = min(x, y) < min(31 - x, 31 - y)
            if kind < 2:                        # stone, lighter and darker by turns
                v = [c(1, 1), c(0, 1)][kind]
                if e == 0:
                    v = c(0, 1) if kind == 0 else c(1, 1) if top else c(0, 1)
            else:                               # gold plates; the thick one has rivets
                v = c(2, 0)
                if e == 0:
                    v = c(1, 0)
                elif e == 1:
                    v = c(3, 0) if top else c(1, 0)
                elif kind == 3 and e == 4:
                    v = c(1, 0) if top else c(3, 0)
                elif (x - 4 if x < 16 else 27 - x) in (0, 1) and (y - 4 if y < 16 else 27 - y) in (0, 1):
                    v = c(3, 1) if kind == 3 else c(1, 0)
            row.append(v)
        out.append(row)
    return out


def sheet():
    px = blank()
    for k in KINDS:
        for s in range(3):
            put(px, cell(k, s), k * 32, s * 32)
    im, d = canvas(32, 32)
    eye(d, 16 * S, 16 * S, 15 * S)
    put(px, reduce(im, 32, 32), 0, 96)
    for i in range(4):
        put(px, pop(i), 32 + i * 32, 96)
    gold, grey, gdark = (255, 220, 40, 255), (110, 105, 130, 255), (60, 55, 80, 255)
    key = {'.': 0, 'L': 255, 'd': 9}
    for i, pic in enumerate([box(5, 255, 9), [[key[c] for c in r] for r in POINTER], box(16, 252, 160),
                             small_star(16, 5, gold, (120, 70, 0, 255)), small_star(16, 5, grey, gdark),
                             small_star(16, 4, (255, 255, 255, 255), (255, 230, 140, 255))]):
        put(px, pic, i * 16, 128)
    put(px, small_star(8, 5, gold, gold), 128, 128)
    put(px, small_star(8, 5, grey, grey), 136, 128)
    for n in range(10):
        put(px, number(n), n * 16, 160)
    for k in range(4):
        put(px, tiles(k), k * 32, 192)
    save('TRINKART', px)


# ---- the frame ----

GOLD = [(70, 35, 0), (170, 100, 10), (245, 185, 40), (255, 240, 150), (170, 100, 10), (70, 35, 0)]
PANEL = (28, 20, 60, 255)


def icon(d, which, x, y):       # 24 by 24 buttons
    q = lambda *v: [(x + a) * S if i % 2 == 0 else (y + a) * S for i, a in enumerate(v)]
    d.rounded_rectangle(q(0, 0, 24, 24), 4 * S, fill=(70, 35, 0, 255))
    d.rounded_rectangle(q(1, 1, 23, 23), 3 * S, fill=(245, 185, 40, 255))
    d.rounded_rectangle(q(2, 2, 23, 23), 3 * S, fill=(200, 120, 10, 255))
    ink = (50, 20, 0, 255)
    if which == 0:              # a question mark
        f = ImageFont.truetype(FONT, 19 * S)
        l, t, r, b = d.textbbox((0, 0), '?', font=f)
        d.text(((x + 12.3) * S - (l + r) / 2, (y + 12) * S - (t + b) / 2), '?', font=f, fill=ink)
    elif which == 1:            # round again
        d.arc(q(5, 5, 19, 19), -20, 270, fill=ink, width=3 * S)
        d.polygon([((x + 11) * S, (y + 1.5) * S), ((x + 11) * S, (y + 11.5) * S), ((x + 17.5) * S, (y + 6.5) * S)], fill=ink)
    else:                       # a list
        for i in range(3):
            d.rectangle(q(6, 6 + i * 5, 18, 8 + i * 5), fill=ink)


def frame():
    im, d = canvas(W, H, (12, 8, 30, 255))
    rnd = random.Random(3)
    for y in range(-8, H, 16):              # dragon's scales behind everything
        for x in range(-16, W, 16):
            ox = x + (8 if (y // 16) % 2 else 0)
            v = rnd.randint(0, 5)
            d.ellipse([ox * S, y * S, (ox + 17) * S, (y + 24) * S], fill=(20 + v, 50 + v, 50 + v, 255), outline=(8, 24, 24, 255), width=S)
    for i, g in enumerate(GOLD):            # the gold frame, light on its ridge
        d.rounded_rectangle([(1 + i) * S, (17 + i) * S, (271 - i) * S, (255 - i) * S], (7 - i) * S, fill=g + (255,))
    d.rounded_rectangle([2 * S, 1 * S, 318 * S, 15 * S], 4 * S, fill=(170, 100, 10, 255))
    d.rounded_rectangle([3 * S, 2 * S, 317 * S, 14 * S], 3 * S, fill=PANEL)
    d.rounded_rectangle([272 * S, 17 * S, 320 * S, 143 * S], 4 * S, fill=(170, 100, 10, 255))
    d.rounded_rectangle([273 * S, 18 * S, 319 * S, 142 * S], 3 * S, fill=PANEL)
    for i in range(3):
        icon(d, i, 270, 156 + 32 * i)
    px = reduce(im, W, H)
    for y in range(24, 248):
        for x in range(8, 264):
            px[y][x] = 0
    save('TRINKBRD', px)


# ---- the title ----

def rgb332(im):
    """Reduce a picture to RRRGGGBB with ordered dither, avoiding 0 to 8."""
    bayer = [0, 8, 2, 10, 12, 4, 14, 6, 3, 11, 1, 9, 15, 7, 13, 5]
    out = []
    for y in range(H):
        row = []
        for x in range(W):
            r, g, b = im.getpixel((x, y))[:3]
            k = (bayer[y % 4 * 4 + x % 4] + .5) / 16
            c = min(7, int(r / 255 * 7 + k)) << 5 | min(7, int(g / 255 * 7 + k)) << 2 | min(3, int(b / 255 * 3 + k))
            row.append(9 if 1 <= c <= 8 else c)
        out.append(row)
    return out


def title():
    global S
    keep, S = S, 4
    im, d = canvas(W, H, (6, 10, 22, 255))
    rnd = random.Random(8)
    for y in range(-8, 190, 14):            # the dragon's scales, lit round its eye
        for x in range(-20, W, 20):
            ox = x + (10 if (y // 14) % 2 else 0)
            far = math.hypot(ox + 10 - 160, (y + 10 - 118) * 1.2)
            v = max(0, 1 - far / 190) + rnd.random() * .08
            d.ellipse([ox * S, y * S, (ox + 21) * S, (y + 24) * S],
                      fill=(int(10 + 40 * v), int(20 + 120 * v), int(30 + 60 * v), 255), outline=(4, 12, 16, 255), width=S)
    cx, cy = 160 * S, 122 * S
    lid = lambda k: [(cx + 88 * k * S * math.cos(t), cy - (46 if math.sin(t) > 0 else 40) * k * S * math.copysign(abs(math.sin(t)) ** 1.25, math.sin(t)))
                     for t in [2 * math.pi * i / 80 for i in range(80)]]
    d.polygon(lid(1.13), fill=(4, 14, 14, 255))
    d.polygon(lid(1.05), fill=(40, 110, 60, 255))
    shape = Image.new('L', im.size, 0)
    ImageDraw.Draw(shape).polygon(lid(.97), fill=255)
    ball, bd = canvas(W, H, (90, 40, 0, 255))
    for i in range(60):                     # fire from the middle out
        k = 88 * (1 - i / 60) * S
        t = i / 60
        bd.ellipse([cx - k, cy - k, cx + k, cy + k], fill=(int(120 + 135 * min(1, t * 1.6)), int(40 + 200 * t), int(10 + 40 * t * t), 255))
    for i in range(70):                     # streaks in the iris
        a = i * 2 * math.pi / 70
        k1, k2 = 18 * S, (34 + rnd.random() * 26) * S
        bd.line([cx + math.cos(a) * k1, cy + math.sin(a) * k1, cx + math.cos(a) * k2, cy + math.sin(a) * k2], fill=(200, 80, 0, 255), width=S)
    bd.polygon([(cx, cy - 46 * S), (cx + 10 * S, cy), (cx, cy + 42 * S), (cx - 10 * S, cy)], fill=(10, 4, 4, 255))
    bd.ellipse([cx - 32 * S, cy - 26 * S, cx - 18 * S, cy - 14 * S], fill=(255, 255, 235, 255))
    im.paste(ball, (0, 0), shape)
    heap = []                               # the hoard, the furthest first
    for i in range(150):
        x = rnd.uniform(-5, 325)
        top = 190 - 26 * abs(x - 160) / 160
        y = rnd.uniform(top, 262)
        heap.append((y, x))
    for i, (y, x) in enumerate(sorted(heap)):
        k = rnd.choice([4, 4, 4, 1, 2, 3, 5, 6, 7])
        trinket(d, k, x * S, y * S, rnd.uniform(10, 14) * S)
    f = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf', 58 * S)
    l, t, r, b = d.textbbox((0, 0), 'TRINKET', font=f)
    x, y = 160 * S - (l + r) / 2, 34 * S - (t + b) / 2
    mask = Image.new('L', im.size, 0)
    ImageDraw.Draw(mask).text((x, y), 'TRINKET', font=f, fill=255)
    dark = Image.new('L', im.size, 0)
    ImageDraw.Draw(dark).text((x, y + 2 * S), 'TRINKET', font=f, fill=255, stroke_width=3 * S)
    im.paste((20, 6, 0, 255), (0, 0), dark)
    shade = Image.new('RGBA', im.size)
    sd = ImageDraw.Draw(shade)
    for yy in range(im.size[1]):
        k = max(0, min(1, (yy / S - 12) / 44))
        g = (255, int(245 - 120 * k), int(170 - 170 * k)) if k < .5 else (int(255 - 60 * (k - .5)), int(225 - 130 * k), int(10))
        sd.line([(0, yy), (im.size[0], yy)], fill=g + (255,))
    im.paste(shade, (0, 0), mask)
    small = im.resize((W, H), Image.BOX)
    ImageDraw.Draw(small).rectangle([70, 240, 249, 253], fill=(28, 20, 60, 255))
    save('TRINKTTL', rgb332(small))
    S = keep


if __name__ == '__main__':
    sheet()
    frame()
    title()
