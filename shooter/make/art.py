#!/usr/bin/env python3
"""Draw everything in Hollow Moon.

    python3 shooter/make/art.py [--look]

HOLLOW.SL2      the sheet: 64 sprites, then the tiles, as a PMODE 5 screen
HOLTITLE.SL2    the title, a PMODE 5 screen
HOLBACK1.SL2 to HOLBACK4.SL2    the pictures behind the land, PMODE 6 screens
HOLLOW.PAL      the colours, as text: the first colour's number, then red,
                green and blue (0 to 7) for each

Each picture is drawn in full colour, then brought down to its own few
colours. The Next can show 256 at a time, and this is who has which:

    0          see-through
    1 to 15    the Dragon's, and D32BASIC's standard ones
    16 to 95   the land: 16 for each of the five stages
    96 to 111  things that stand on the land
    112 to 127 words, the fuel bar
    128 to 159 sprites
    160 to 207 the picture behind stages 1, 3 and 5
    208 to 255 the picture behind stages 2 and 4 (the title uses 160 to 255)

--look also saves everything as .png in build/shots. It needs Python's Pillow and
numpy.
"""
import math, os, random, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

GAME = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SHOTS = os.path.join(os.path.dirname(GAME), 'build', 'shots')
FONT = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
S = 8                                       # sprites are drawn eight times as big
palette = np.zeros((256, 3), int)           # 0 to 7 each


# ---- colours -------------------------------------------------------------------

def nearest(rgb, colours):
    """For each point (0 to 7, not rounded), which of these colours is closest."""
    flat = rgb.reshape(-1, 3)
    out = np.empty(len(flat), int)
    for i in range(0, len(flat), 20000):
        d = (flat[i:i + 20000, None, :] - colours[None]) * (1, 1.3, .8)
        out[i:i + 20000] = (d ** 2).sum(2).argmin(1)
    return out.reshape(rgb.shape[:-1])


def choose(rgb, count):
    """The best few of the Next's 512 colours for these points."""
    flat = np.rint(rgb.reshape(-1, 3)).astype(int)
    colours, n = np.unique(flat, axis=0, return_counts=True)
    n = np.sqrt(n)                          # small bright things matter too
    best = [colours[n.argmax()]]
    while len(best) < min(count, len(colours)):
        d = ((colours[:, None] - np.array(best)[None]) ** 2).sum(2).min(1)
        best.append(colours[(d * n).argmax()])
    return np.array(best)


def reduce(pictures, first, count):
    """Give RGBA pictures (0 to 255) colours first, first+1... Returns colour numbers."""
    points = np.concatenate([p[p[..., 3] > 127][:, :3] for p in pictures]) / 255 * 7
    colours = choose(points, count)
    palette[first:first + len(colours)] = colours
    out = []
    for p in pictures:
        c = nearest(p[..., :3] / 255 * 7, colours) + first
        c[p[..., 3] < 128] = 0
        out.append(c)
    return out


BAYER = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16 - .47


# For pictures that scroll. A pattern of single points looks the same one point to the left as one
# to the right, so when it moves a point at a time the eye can see it go backwards. These are whole
# rows, which look the same however far they have moved
STRIPES = np.array([[0], [2], [1], [3]]) / 4 - .375


def dither(rgb, first, count, strength=.8, pattern=BAYER):
    """The same for a whole picture, mixing two colours in a pattern for those between."""
    h, w = rgb.shape[:2]
    ph, pw = pattern.shape
    want = np.clip(rgb / 255 * 7 + np.tile(pattern, (h // ph, w // pw))[..., None] * strength, 0, 7)
    colours = choose(want, count)
    palette[first:first + len(colours)] = colours
    return nearest(want, colours) + first


# ---- sprites and things on the land --------------------------------------------

def draw(size, paint):
    """paint(d) draws on a canvas S times too big, in points of the finished one."""
    w, h = size
    im = Image.new('RGBA', (w * S, h * S))
    d = Pen(im)
    paint(d)
    a = np.asarray(im).astype(float).reshape(h, S, w, S, 4)
    alpha = a[..., 3:].sum((1, 3))
    colour = (a[..., :3] * a[..., 3:]).sum((1, 3)) / np.maximum(alpha, 1)
    return np.dstack([colour, alpha[..., 0] / S / S])


class Pen:
    def __init__(self, im):
        self.d = ImageDraw.Draw(im)

    def poly(self, c, *p):
        self.d.polygon([(x * S, y * S) for x, y in p], fill=c)

    def oval(self, c, x, y, rx, ry=None):
        ry = ry or rx
        self.d.ellipse([(x - rx) * S, (y - ry) * S, (x + rx) * S, (y + ry) * S], fill=c)

    def box(self, c, x, y, x2, y2):
        self.d.rectangle([x * S, y * S, x2 * S - 1, y2 * S - 1], fill=c)

    def line(self, c, w, *p):
        self.d.line([(x * S, y * S) for x, y in p], fill=c, width=int(w * S), joint='curve')


WHITE, PALE, STEEL, DARK = (255, 255, 255), (206, 218, 236), (120, 136, 170), (52, 58, 88)
ORANGE, GOLD, RED, BLUE = (255, 130, 20), (255, 214, 60), (226, 36, 40), (60, 150, 255)


def ship(d):                                # 32 across: the tail is the left half
    d.poly(DARK, (3, 1), (8, 1), (14, 7), (6, 8))                       # fin
    d.poly(ORANGE, (4, 1.5), (7.5, 1.5), (12, 6.5), (7, 7))
    d.poly(STEEL, (5, 6), (17, 4.5), (25, 6.5), (31.5, 9.6), (26, 12), (10, 13), (5, 11.5))
    d.poly(PALE, (6, 6), (17, 4.7), (25, 6.6), (31, 9.3), (20, 9), (6, 8.6))
    d.poly(BLUE, (17, 5), (21, 5.2), (26, 7.6), (18, 8))                # window
    d.poly(WHITE, (18, 5.3), (20, 5.4), (22, 6.4), (18.6, 6.6))
    d.poly(DARK, (8, 10), (21, 10.4), (15, 14.6), (9, 14.6))            # wing, bombs
    d.poly(ORANGE, (9, 10.4), (19, 10.8), (14.6, 13.4), (10, 13.4))
    d.box(DARK, 3.6, 6.8, 5.6, 11.6)


def flame(n):
    def paint(d):
        ship(d)
        d.poly(ORANGE, (4, 7.4), (3.2 - n * 2.4, 9.2), (4, 11))
        d.poly(GOLD, (4, 8.2), (2.6 - n, 9.2), (4, 10.4))
    return paint


def shot(d):
    d.oval(ORANGE, 8, 7.5, 7, 1.6)
    d.oval(GOLD, 9.5, 7.5, 5.5, 1.2)
    d.oval(WHITE, 12, 7.5, 3, 1)


def bomb(angle):
    def paint(d):
        c, s = math.cos(math.radians(angle)), math.sin(math.radians(angle))
        def at(*p): return [(8 + x * c - y * s, 8 + x * s + y * c) for x, y in p]
        d.poly(DARK, *at((-5.5, -3), (-2.5, -3), (-2.5, 3), (-5.5, 3)))
        d.poly(PALE, *at((-4, -1.8), (2, -2.6), (5, 0), (2, 2.6), (-4, 1.8)))
        d.poly(RED, *at((2, -2.4), (5.2, 0), (2, 2.4)))
    return paint


def rocket(d, x=8, top=0, fire=-1):         # standing, 16 high
    d.poly(RED, (x - 3, top + 9), (x - 6, top + 14), (x - 2, top + 13))
    d.poly((150, 16, 40), (x + 3, top + 9), (x + 6, top + 14), (x + 2, top + 13))
    d.poly(PALE, (x, top), (x + 3, top + 5), (x + 3, top + 13), (x - 3, top + 13), (x - 3, top + 5))
    d.poly(STEEL, (x + .6, top + .4), (x + 3, top + 5), (x + 3, top + 13), (x + .6, top + 13))
    d.poly(RED, (x, top - .4), (x + 2.6, top + 4), (x - 2.6, top + 4))
    d.box(DARK, x - 1, top + 6, x + 1, top + 8)
    if fire >= 0:
        d.poly(ORANGE, (x - 2.4, top + 13), (x, top + 15 + fire), (x + 2.4, top + 13))
        d.poly(GOLD, (x - 1.2, top + 13), (x, top + 14 + fire), (x + 1.2, top + 13))


def saucer(n):
    def paint(d):
        d.oval((70, 230, 190), 8, 6.5, 4, 4)
        d.oval(WHITE, 6.8, 4.6, 1.2)
        d.oval((96, 32, 130), 8, 9.4, 7.8, 3.4)
        d.oval((190, 90, 226), 8, 8.4, 7.4, 2.2)
        for i in range(4):
            on = (i + n) % 3 == 0
            d.oval(GOLD if on else (120, 40, 60), 2.6 + i * 3.6, 9.6, 1.1)
    return paint


def meteor(n):
    def paint(d):
        for i, c in enumerate((RED, ORANGE, GOLD)):
            d.poly(c, (6, 3 + i), (15.6 - i * 2.4 - n, 6 + n + i * .4), (12 - i, 8), (15.4 - i * 2 + n * .4, 11 - n), (6, 13 - i))
        d.oval((92, 56, 50), 5.6, 8, 5.2)
        d.oval((166, 110, 84), 4.8, 7.2, 3.8)
        d.oval((92, 56, 50), 4 + n * 2, 6.4 + n, 1.2)
    return paint


def shell(d):
    d.oval(RED, 8, 8, 3.4)
    d.oval(GOLD, 7.6, 7.6, 2.2)
    d.oval(WHITE, 7.2, 7.2, 1)


def bang(n):
    def paint(d):
        rnd = random.Random(n)
        r = (3.5, 5.5, 7, 7.4, 7.2)[n]
        for i in range(9 if n else 5):
            a = i * 2.4 + n
            k = r * (.55 if n < 3 else .75)
            for c, z in (((190, 40, 20), 1), (ORANGE, .72), (GOLD, .5), (WHITE, .3)):
                if n > 2 and c in (GOLD, WHITE):
                    continue
                q = (r - k) * (1 if n < 3 else .7 if n == 3 else .4) * rnd.uniform(.8, 1.2)
                d.oval(c, 8 + math.cos(a) * k, 8 + math.sin(a) * k, max(.5, q * z))
        if n < 3:
            d.oval(GOLD, 8, 8, r * .55)
            d.oval(WHITE, 8, 8, r * .38)
    return paint


def tank(d):
    d.box(DARK, 1, 13, 15, 16)
    d.poly((20, 110, 70), (1, 5), (3, 2), (13, 2), (15, 5), (15, 14), (1, 14))
    d.poly((60, 214, 120), (1.6, 5), (3.4, 2.6), (9, 2.6), (9, 14), (1.6, 14))
    d.box(GOLD, 1, 6, 15, 11)
    d.poly((40, 30, 60), (8.6, 6.4), (5.4, 9.2), (7.6, 9.2), (6.8, 10.8), (10.4, 8), (8.2, 8))
    d.box(PALE, 6, .4, 10, 2.4)


def dish(d):
    d.poly(STEEL, (7, 9), (9, 9), (12, 16), (4, 16))
    d.poly(DARK, (8, 9), (9, 9), (12, 16), (8.5, 16))
    d.poly(PALE, (2, .5), (13, 8), (9, 11), (4, 9), (1.4, 5))
    d.poly(STEEL, (2, .5), (13, 8), (7, 6.4))
    d.line(WHITE, .8, (7, 5), (10.5, 1.5))
    d.oval(RED, 11, 1.6, 1.5)


def gun(d):
    d.line(DARK, 4.4, (8, 9.6), (1.6, 3.4))
    d.line(PALE, 2.4, (8, 9.6), (2, 3.8))
    d.oval((150, 50, 160), 8.6, 10, 5.4)
    d.oval((210, 110, 220), 7.6, 9, 3.4)
    d.box(DARK, 1, 12.6, 16, 16)
    d.box(STEEL, 1, 12.6, 16, 14)


def heart(d):                               # 32 by 32
    d.box((60, 20, 50), 0, 28, 32, 32)
    for x in (2, 25):
        d.box((92, 40, 80), x, 4, x + 5, 32)
        d.box((150, 80, 130), x, 4, x + 2, 32)
    for y in (4, 28):
        d.box((150, 80, 130), 1, y, 31, y + 2)
    d.oval((120, 0, 40), 16, 17, 10)
    d.oval((214, 16, 50), 16, 17, 8.6)
    d.oval((255, 120, 60), 15, 16, 6)
    d.oval((255, 226, 130), 14, 15, 3.6)
    d.oval(WHITE, 13, 14, 1.6)


def puff(n):
    def paint(d):
        if n == 0:
            bang(2)(d)
            d.oval(ORANGE, 4, 12, 3.6)
            d.oval(ORANGE, 12, 12, 3.6)
        else:
            bang(4)(d)
    return paint


# ---- the land ------------------------------------------------------------------

LAND = [  # edge, crust, body, deep, spark
    ((236, 232, 250), (166, 158, 196), (104, 96, 140), (52, 46, 84), (74, 66, 112)),        # ridge: dusty rock
    ((150, 240, 190), (60, 150, 120), (118, 82, 56), (58, 36, 34), (88, 58, 44)),           # caverns: moss on clay
    ((220, 230, 250), (110, 130, 166), (72, 88, 122), (34, 42, 70), (255, 190, 60)),        # works: plates and lamps
    ((240, 255, 255), (120, 226, 250), (50, 140, 210), (22, 50, 120), (90, 190, 240)),      # vault: crystal
    ((255, 180, 150), (222, 70, 80), (140, 24, 64), (62, 8, 44), (190, 30, 70)),            # heart: alive
]


def mix(a, b, t):
    t = max(0, min(1, t))
    return tuple(p + (q - p) * t for p, q in zip(a, b))


def land(style):
    """Eleven tiles: 0-2 inside, 3 just under the top, 4-5 the top, 6 going up, 7 going
    down, 8 the roof's edge, 9 roof coming down, 10 roof going up."""
    edge, crust, body, deep, spark = LAND[style]
    rnd = random.Random(style + 3)
    grain = [[rnd.random() for _ in range(24)] for _ in range(8)]

    def inside(x, y, c):                    # what the rock is made of
        if style == 2:                      # plates, a lit window now and then
            if y == 7 or x % 8 == 7:
                return mix(c, (0, 0, 0), .35)
            if x in (10, 11, 13, 14) and y in (2, 3, 4):
                return spark
            return c
        if style == 3:                      # facets
            return mix(c, spark, .8 if (x + y) % 8 == 0 else .3 if (x - y) % 8 < 3 else 0)
        if style == 4:                      # veins
            return mix(c, spark, .8 if abs((x + round(2 * math.sin(y * math.pi / 4))) % 12 - 5) < 1 else 0)
        g = grain[y][x]
        return spark if g > .86 else mix(c, (0, 0, 0), .3) if g < .1 else c

    def at(depth, x, y, roof=False):
        if depth < 0:
            return (0, 0, 0, 0)
        if roof:                            # lit from below, so darker
            c = crust if depth < 1 else mix(body, deep, depth / 7)
            c = mix(c, deep, .25)
        elif style == 2:
            c = edge if depth < 1 else crust if depth < 3 else mix(body, deep, (depth - 3) / 11)
        else:
            wob = grain[3][x % 24] * 2
            c = edge if depth < 1 else crust if depth < 2 + wob else mix(body, deep, (depth - 2) / 12)
        return (*(inside(x, y, c) if depth > 2 else c), 255)

    def tile(depth, col=0, roof=False):
        return np.array([[at(depth(x, y), x + col * 8, y, roof) for x in range(8)] for y in range(8)], float)
    return [tile(lambda x, y: 99, 0), tile(lambda x, y: 99, 1), tile(lambda x, y: 99, 2),
            tile(lambda x, y: y + 8, 0), tile(lambda x, y: y, 0), tile(lambda x, y: y, 2),
            tile(lambda x, y: y - 7 + x), tile(lambda x, y: y - x),
            tile(lambda x, y: 7 - y, 0, True), tile(lambda x, y: x - y, 0, True), tile(lambda x, y: 7 - x - y, 0, True)]


# ---- the sheet -------------------------------------------------------------------

def sheet():
    out = np.zeros((192, 256), int)

    def put(n, c):                          # tile n: rows of 32 under the sprites
        out[64 + n // 32 * 8:72 + n // 32 * 8, n % 32 * 8:n % 32 * 8 + 8] = c

    a, b = draw((32, 16), flame(0)), draw((32, 16), flame(1))
    pics = [a[:, 16:], a[:, :16], b[:, :16]]
    pics += [draw((16, 16), p) for p in (
        shot, bomb(0), bomb(45), bomb(90), lambda d: rocket(d, fire=0), lambda d: rocket(d, fire=1),
        saucer(0), saucer(1), saucer(2), meteor(0), meteor(1), shell, *[bang(i) for i in range(5)])]
    for n, c in enumerate(reduce(pics, 128, 32)):
        out[n // 16 * 16:n // 16 * 16 + 16, n % 16 * 16:n % 16 * 16 + 16] = c
    out[16:32, 128:144] = 32                # picture 24: the black sides
    palette[32] = 0
    for i in range(5):
        tiles = land(i)
        if i == 4:                          # the heart, tiles 1 to 16, has the last land's colours
            h = draw((32, 32), heart)
            tiles += [h[y:y + 8, x:x + 8] for y in range(0, 32, 8) for x in range(0, 32, 8)]
        done = reduce(tiles, 17 + i * 16, 15)
        for k, c in enumerate(done[:11]):
            put(97 + i * 11 + k, c)
        for k, c in enumerate(done[11:]):
            put(1 + k, c)
    things = [draw((16, 16), p) for p in (tank, rocket, dish, gun, puff(0), puff(1))]
    for k, c in enumerate(reduce(things, 97, 15)):
        for q in range(4):
            put(152 + k * 4 + q, c[q // 2 * 8:q // 2 * 8 + 8, q % 2 * 8:q % 2 * 8 + 8])
    # The fuel bar: tiles 17 to 25 are 0 to 8 points full. 26 a ship, 27 and 28 the way
    palette[113:128] = [(1, 1, 2), (7, 5, 1), (7, 3, 0), (5, 1, 0), (2, 2, 4), (6, 6, 7), (7, 4, 1), (2, 4, 7),
                        (0, 6, 4), (0, 3, 2), (4, 4, 5), (7, 0, 0), (3, 3, 3), (5, 5, 5), (7, 7, 7)]
    for k in range(9):
        c = np.full((8, 8), 113)
        c[0] = c[7] = 117
        for y, shade in zip(range(1, 7), (114, 114, 115, 115, 116, 116)):
            c[y, :k] = shade
        put(17 + k, c)
    put(26, np.array([[0 if p == '.' else 116 + int(p) for p in r] for r in
                      ('........', '33......', '.332....', '.2222544', '22222222', '.33322..', '..33....', '........')]))
    for k, shade in enumerate((117, 121)):
        c = np.zeros((8, 8), int)
        c[2:6, 1:7] = shade
        c[2, 1:7] = shade if k == 0 else 118
        put(27 + k, c)
    return out


# ---- the pictures behind ----------------------------------------------------------
# Each has three bands that scroll at their own speeds: rows 0 to 95, 96 to 167 and 168
# to 231. So no shape may cross from one to the next, and where two bands meet
# there must be only plain rows. Each also has to join up with itself, 320 points on.

W, H = 320, 256
TOP, MID, LOW = 96, 168, 232


def waves(seed, terms):
    """A line of hills that repeats every 320 points. terms: (waves across, height)."""
    rnd = random.Random(seed)
    x = np.arange(W)
    return sum(a * np.sin(2 * math.pi * k * x / W + rnd.uniform(0, 6.28)) for k, a in terms)


def jagged(seed, n, low, high):
    rnd = random.Random(seed)
    xs = [i * W / n + rnd.uniform(-.3, .3) * W / n for i in range(n)]
    ys = [rnd.uniform(low, high) if i % 2 else rnd.uniform(low, low + (high - low) * .4) for i in range(n)]
    return np.interp(np.arange(W), [x - W for x in xs] + xs + [x + W for x in xs], ys * 3)


def rows(stops):
    """Plain rows shading from colour to colour: (row, colour)..."""
    y = np.arange(H)
    cols = [np.interp(y, [s[0] for s in stops], [s[1][i] for s in stops]) for i in range(3)]
    return np.repeat(np.stack(cols, 1)[:, None], W, 1)


def hills(a, top, bottom, light, dark, shade=None):
    """Fill from the line down to the row bottom, light at the line and dark below."""
    y = np.arange(H)[:, None]
    d = y - top[None]
    t = np.clip(d / np.maximum(bottom - top[None], 1), 0, 1)[..., None]
    c = np.array(light) * (1 - t) + np.array(dark) * t
    if shade is not None:
        c = c * shade[None, :, None] ** (1 - t)
    a[:] = np.where(((d >= 0) & (y < bottom))[..., None], c, a)


def slopes(line):
    """Sides of hills that face left catch the light."""
    return np.where(np.roll(line, -1) < line, 1.35, .8)


def paint(a, what):
    im = Image.fromarray(np.uint8(np.clip(a, 0, 255)))
    what(ImageDraw.Draw(im))
    a[:] = np.asarray(im)


def ridge():
    far = (70, 52, 116)
    a = rows([(0, (4, 4, 22)), (60, (18, 12, 58)), (MID - 40, (66, 44, 116)), (MID - 8, far), (H, far)])
    rnd = random.Random(2)

    def sky(d):
        for _ in range(110):
            x, y, b = rnd.randrange(W), int(rnd.random() ** 1.3 * 92), rnd.choice((110, 150, 200, 255))
            d.point((x, y), (b, b, min(255, b + 30)))
        for r in range(34, 0, -1):          # the planet the moon goes round
            t = r / 34
            d.ellipse([226 - r + (34 - r) * -.35, 48 - r + (34 - r) * -.3, 226 + r + (34 - r) * -.35, 48 + r + (34 - r) * -.3],
                      fill=(int(60 + 190 * (1 - t)), int(90 + 120 * (1 - t)), int(150 + 90 * (1 - t))))
    paint(a, sky)
    line = 142 - jagged(5, 26, 0, 40)
    hills(a, line, MID, (112, 84, 158), far, slopes(line))
    a[MID - 6:LOW] = far
    line = 206 - jagged(9, 18, 0, 32)
    hills(a, line, LOW, (62, 40, 98), (26, 18, 50), slopes(line))
    return a


def cavern():
    dark = (16, 30, 36)
    a = rows([(0, (8, 8, 14)), (50, (14, 30, 38)), (120, (30, 76, 80)), (150, (24, 56, 62)), (MID - 8, dark), (H, dark)])

    def teeth(d, base, sign, n, long, c, seed):
        rnd = random.Random(seed)
        for i in range(n):
            x, w, l = i * W / n + rnd.uniform(-6, 6), rnd.uniform(8, 17), rnd.uniform(.35, 1) * long
            for off in (-W, 0, W):
                d.polygon([(x + off - w, base), (x + off, base + sign * l), (x + off + w, base)], fill=c)
                d.polygon([(x + off - w * .7, base), (x + off, base + sign * l), (x + off - w * .1, base)],
                          fill=tuple(int(v * 1.5) for v in c))
    paint(a, lambda d: (teeth(d, 0, 1, 12, 84, (16, 32, 42), 4), teeth(d, 0, 1, 15, 46, (10, 18, 26), 5)))
    paint(a, lambda d: teeth(d, MID, -1, 13, 56, (18, 42, 48), 6))
    a[MID - 3:LOW] = dark
    paint(a, lambda d: (teeth(d, LOW, -1, 11, 54, (10, 20, 24), 7),
                        [d.ellipse([x, y, x + 2, y + 1], fill=(120, 230, 170)) for x, y in
                         [(random.Random(i).randrange(W), 200 + i * 7 % 30) for i in range(26)]]))
    a[LOW - 2:LOW] = (10, 20, 24)
    return a


def works():
    dark = (34, 30, 52)
    a = rows([(0, (10, 12, 30)), (70, (48, 34, 62)), (130, (150, 74, 60)), (150, (120, 60, 62)), (MID - 6, dark), (H, dark)])
    rnd = random.Random(8)

    def gantry(d):                          # pipes and girders overhead
        for y, w in ((12, 7), (30, 4)):
            d.rectangle([0, y, W, y + w], fill=(36, 34, 62))
            d.line([0, y + 1, W, y + 1], fill=(84, 78, 120))
        for x in range(0, W, 40):
            d.rectangle([x, 0, x + 4, 88 if x % 80 else 56], fill=(28, 28, 52))
            d.line([x + 5, 34, x + 38, 12], fill=(44, 42, 74), width=2)
        for x in range(20, W, 80):          # lamps
            d.ellipse([x - 3, 34, x + 3, 40], fill=(255, 220, 130))

    def city(d, base, low, high, c, lit, step):
        x = 0
        while x < W - 6:
            w = min(rnd.randrange(step, step * 2), W - x)
            h = rnd.randrange(low, high)
            d.rectangle([x, base - h, x + w - 3, base], fill=c)
            d.line([x, base - h, x, base], fill=tuple(int(v * 1.6) for v in c))
            if rnd.random() < .4:
                d.rectangle([x + w // 3, base - h - 9, x + w // 3 + 3, base - h], fill=c)
            for wy in range(base - h + 4, base - 6, 6):
                for wx in range(x + 3, x + w - 7, 5):
                    if rnd.random() < .33:
                        d.rectangle([wx, wy, wx + 1, wy + 2], fill=lit)
            x += w
    paint(a, gantry)
    paint(a, lambda d: city(d, MID, 14, 56, (66, 42, 66), (255, 200, 90), 14))
    a[MID - 4:LOW] = dark
    paint(a, lambda d: city(d, LOW, 10, 46, (20, 20, 38), (110, 200, 220), 24))
    return a


def core():
    dark = (52, 6, 32)
    a = rows([(0, (20, 0, 16)), (60, (66, 6, 34)), (120, (170, 40, 40)), (140, (150, 30, 40)), (MID - 6, dark), (H, dark)])

    def strands(d, y0, y1, n, c, seed, w):
        rnd = random.Random(seed)
        for i in range(n):
            x, bend, k = i * W / n + rnd.uniform(-9, 9), rnd.uniform(-16, 16), rnd.uniform(.6, 1.4)
            for off in (-W, 0, W):
                for y in range(y0, y1):
                    t = (y - y0) / (y1 - y0)
                    q = w * k * (.4 + 1.6 * (2 * t - 1) ** 2)
                    m = x + off + bend * math.sin(t * math.pi)
                    d.line([m - q, y, m + q, y], fill=c)
                    d.line([m - q, y, m - q * .5, y], fill=tuple(int(v * 1.6) for v in c))
    paint(a, lambda d: strands(d, 0, TOP - 14, 9, (46, 4, 32), 3, 6))
    a[TOP - 14:TOP] = rows([(0, (20, 0, 16)), (60, (66, 6, 34)), (120, (170, 40, 40)), (H, dark)])[TOP - 14:TOP]
    line = 150 + waves(4, ((3, 6), (7, 5), (12, 3)))
    hills(a, line, MID, (112, 14, 48), dark, slopes(line))
    a[MID - 4:LOW] = dark
    line = 206 + waves(6, ((4, 8), (9, 6), (17, 3)))
    hills(a, line, LOW, (86, 4, 44), (24, 0, 18), slopes(line))
    return a


def tint(first, count, to):
    """The caverns' picture again for the vault, only in other colours."""
    p = palette[first:first + count]
    light = (p * (.3, .5, .2)).sum(1, keepdims=True) / 7
    return np.rint(np.clip(np.array(to[0]) * (1 - light) * light * 3 + np.array(to[1]) * light ** 1.2, 0, 7)).astype(int)


# ---- the title --------------------------------------------------------------------

def title():
    k, w, h = 4, 256, 192
    im = Image.new('RGB', (w * k, h * k), (4, 4, 18))
    d = ImageDraw.Draw(im)
    rnd = random.Random(11)
    for _ in range(150):
        x, y, b = rnd.randrange(w), rnd.randrange(h), rnd.choice((90, 140, 200, 255))
        d.rectangle([x * k, y * k, x * k + k - 1, y * k + k - 1], fill=(b, b, min(255, b + 40)))

    def disc(x, y, r, c):
        d.ellipse([(x - r) * k, (y - r) * k, (x + r) * k, (y + r) * k], fill=c)
    mx, my = 186, 118                       # the moon, with a hole in it
    for r in range(70, 0, -1):
        t = 1 - r / 70
        disc(mx - t * 22, my - t * 24, r, tuple(int(v) for v in mix((44, 40, 82), (206, 200, 226), t ** .7)))
    for x, y, r in ((160, 74, 7), (214, 80, 9), (226, 118, 6), (148, 110, 5), (190, 62, 4), (206, 164, 8), (146, 142, 7)):
        disc(x, y, r, (92, 86, 130))
        disc(x + 1.2, y + 1.4, r * .82, (150, 144, 180))
    hole = [(math.cos(i * .35) * rnd.uniform(27, 35), math.sin(i * .35) * rnd.uniform(24, 32)) for i in range(18)]
    for t, c in ((1, (60, 20, 50)), (.9, (110, 20, 50)), (.76, (176, 40, 44)), (.6, (236, 90, 40)), (.42, (255, 170, 70)), (.24, (255, 240, 180))):
        d.polygon([((mx - 2 + x * t) * k, (my + 6 + y * t) * k) for x, y in hole], fill=c)
    for i in range(7):                      # machines round the edge of it
        a = i * .9 + .2
        x, y = mx - 2 + math.cos(a) * 31, my + 6 + math.sin(a) * 28
        d.rectangle([(x - 3) * k, (y - 5) * k, (x + 3) * k, (y + 3) * k], fill=(38, 36, 62))
        d.rectangle([(x - 1) * k, (y - 3) * k, (x + 1) * k, (y - 2) * k], fill=(255, 214, 90))
    big = Image.new('RGBA', (32 * 12, 16 * 12))
    pen = Pen(big)
    global S
    keep, S = S, 12                         # the ship, bigger
    flame(1)(pen)
    S = keep
    big = big.rotate(-14, Image.BICUBIC, expand=True)
    for i in range(5):                      # its trail, on from the flame and in line with the ship
        d.line([((3 + abs(i - 2) * 5) * k, (77 + i * 2.4) * k), (42 * k, (89.5 + i * .8) * k)], fill=tuple(map(int, mix(ORANGE, GOLD, i / 4))), width=k)
    im.paste(big, (34 * k, 64 * k), big)
    im = im.resize((w, h), Image.LANCZOS)
    font = ImageFont.truetype(FONT, 37)
    mask = Image.new('L', (w, h))
    m = ImageDraw.Draw(mask)
    for text, x, y in (('HOLLOW', 10, 2), ('MOON', 10, 126)):
        m.text((x, y), text, font=font, fill=255)
    im.paste((30, 8, 50), (0, 0), mask.filter(ImageFilter.MaxFilter(5)))
    grad = np.zeros((h, w, 3))
    for y in range(h):
        grad[y] = mix((255, 250, 220), (255, 110, 40), ((y - 10) % 124) / 30)
    im.paste(Image.fromarray(np.uint8(grad)), (0, 0), mask)
    a = np.asarray(im).astype(float)
    a[169:] = (4, 4, 18)                    # a plain strip for two lines of words
    return a


def show(name, c):
    os.makedirs(SHOTS, exist_ok=True)
    im = Image.fromarray(np.uint8(palette[c] * 255 // 7))
    im.resize((im.width * 3, im.height * 3), Image.NEAREST).save(os.path.join(SHOTS, name + '.png'))


def main():
    look = '--look' in sys.argv
    lines = []

    def save(name, c, columns=False):       # PMODE 6 keeps its screens column by column
        open(os.path.join(GAME, name + '.SL2'), 'wb').write(np.uint8(c.T if columns else c).tobytes())
        if look:
            show(name, c)

    def colours(first, count, values=None):
        v = palette[first:first + count] if values is None else values
        lines.append('%03d' % first + ''.join('%d%d%d' % tuple(p) for p in v))
    save('HOLLOW', sheet())
    for first in range(16, 160, 48):
        colours(first, 48)
    backs = []
    for i, scene in enumerate((ridge, cavern, works, core)):
        a = scene()
        a[LOW:] = 0
        first = 208 if i == 1 else 160
        c = dither(a[:LOW], first, 48, .5, STRIPES)
        c = np.vstack([c, np.zeros((H - LOW, W), int)])
        save('HOLBACK%d' % (i + 1), c, True)
        backs.append(palette[first:first + 48].copy())
        if i == 1:
            backs.append(tint(208, 48, ((0, 1, 4), (3, 5, 7))))
            if look:
                keep = palette.copy()
                palette[208:256] = backs[2]
                show('HOLBACK-vault', c)
                palette[:] = keep
    for i, p in enumerate((backs[0], backs[1], backs[3], backs[2], backs[4])):   # in the stages' order
        colours(208 if i in (1, 3) else 160, 48, p)
    save('HOLTITLE', dither(title(), 160, 96, .6))
    colours(160, 48)
    colours(208, 48)
    open(os.path.join(GAME, 'HOLLOW.PAL'), 'w', newline='\n').write('\n'.join(lines) + '\n')
    print('wrote HOLLOW, HOLTITLE, HOLBACK1 to 4 and HOLLOW.PAL')


if __name__ == '__main__':
    main()
