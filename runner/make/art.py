#!/usr/bin/env python3
"""Draw every picture in Wren.

    python3 runner/make/art.py

runner/WREN.SL2               the sheet: sprites, then tiles
runner/WREN1.SL2 to WREN4     the view behind each place. Its left edge meets its right
runner/WRENTTL.SL2            the title
runner/WRENEND.SL2            the end: the beacon is lit

All are PMODE 6 screens: 320 columns of 256 points, a byte each, RRRGGGBB. Colours 1 to 8
are left alone, as D32BASIC makes them the Dragon's, and the game makes 9 black. 160 to 175 and 192 to 207 are for the
tiles, and the game gives them new colours in each place. The King's men are drawn in 17 to 31 only,
and 49 to 63 are for the same pictures in other coats. --colours prints the tables of all these, to
put in the listing's DATA. PNGs to look at go in build/art/, the men in their yellow coats.

The sheet, in cells of 16 by 16, 20 to a row: pictures 0 to 47, always the same; then from
64 + 16 * place, the 16 of that place's opponents. From y=128, the tiles, 8 by 8: 48 for each
place in turn, 40 to a row, and the five for the score line.
"""
import math, os, random, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
import figures

HERE = os.path.dirname(os.path.abspath(__file__))
GAME = os.path.dirname(HERE)
LOOK = os.path.join(GAME, '..', 'build', 'art')
W, H = 320, 256
FONT = '/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf'
GROUND, THINGS = 160, 192               # the tiles' two blocks of colours
SPLIT = (0, 120, 164)                   # where the three parts of a view start

RGB = np.array([((c >> 5) * 255 / 7, (c >> 2 & 7) * 255 / 7, (c & 3) * 255 / 3) for c in range(256)])
BLOCKS = (1, 3, 10, 12)                 # of 16 colours, that the game gives colours of its own
OURS = np.array([c for c in range(10, 256) if c // 16 not in BLOCKS])
FREE = np.arange(10, 256)               # for what goes in those blocks
BAYER = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16 - .47
ROWS = np.repeat([[-.375], [.125], [-.125], [.375]], 4, 1)      # the same all along a row: for what scrolls


def nearest(p, among=OURS):
    p = np.asarray(p, float).reshape(-1, 3)
    seen, back = np.unique(np.rint(p).astype(int), axis=0, return_inverse=True)
    out = np.empty(len(seen), int)
    for i in range(0, len(seen), 4096):
        d = ((seen[i:i + 4096, None] - RGB[among][None]) ** 2 * (3, 4, 2)).sum(2)
        out[i:i + 4096] = among[d.argmin(1)]
    return out[back.ravel()]


def plain(c):
    """The nearest colour of our own: a big area in it needs no dots, which would shimmer as it scrolls."""
    return tuple(int(round(v)) for v in RGB[nearest(c)[0]])


def reduce(im, scrolls):
    """A picture to colour numbers, mixing dots of near colours for the ones between. In the two
    nearer parts of one that scrolls whole rows take turns: single dots that move about a point a frame seem to flicker."""
    a = np.asarray(im.convert('RGB'), float)
    b = np.tile(BAYER, (H // 4, W // 4))
    if scrolls:
        b[SPLIT[1]:] = np.tile(ROWS, (H // 4, W // 4))[SPLIT[1]:]
        b[SPLIT[2] - 8:SPLIT[2]] = 0    # where hills fade into the mist, a row on its own would show as a line
    b = b[:, :, None] * (30, 30, 62)
    return nearest(np.clip(a + b, 0, 255)).reshape(H, W)


def save(name, px):
    px = np.asarray(px, np.uint8)
    assert px.shape == (H, W) and not ((px > 0) & (px < 9)).any(), name
    open(os.path.join(GAME, name + '.SL2'), 'wb').write(px.T.tobytes())     # by columns
    os.makedirs(LOOK, exist_ok=True)
    look = RGB.copy()
    look[MEN + 1:MEN + 5] = COATS['yellow, one blow']
    Image.fromarray(np.rint(look[px]).astype(np.uint8)).save(os.path.join(LOOK, name + '.png'))


# ---- the views --------------------------------------------------------------------------

def mix(a, b, t):
    return tuple(p + (q - p) * t for p, q in zip(a, b))


def ridge(seed, base, size, waves, sharp=False):
    """A line of hills that meets itself after 320 points."""
    r = random.Random(seed)
    parts = [(n, r.uniform(0, 6.28), size / n ** .8) for n in waves]
    out = []
    for x in range(W * 2):
        a = x * math.pi / W
        v = sum((2 / math.pi * math.asin(math.sin(n * a + p)) if sharp else math.sin(n * a + p)) * s for n, p, s in parts)
        out.append(base - v)
    return out


class View:
    """Drawn twice as big. Things near an edge are drawn at both edges."""
    def __init__(self, sky):
        self.im = Image.new('RGB', (W * 2, H * 2))
        self.d = ImageDraw.Draw(self.im)
        self.fade(0, SPLIT[1], sky)

    def fade(self, y0, y1, cs):
        n = (y1 - y0) * 2
        for y in range(n):
            t = y / max(1, n - 1) * (len(cs) - 1)
            i = min(int(t), len(cs) - 2)
            self.d.line([(0, y0 * 2 + y), (W * 2, y0 * 2 + y)], fill=tuple(map(int, mix(cs[i], cs[i + 1], t - i))))

    def hills(self, line, bottom, top, foot, rim=None):
        """Fill below the line. It fades to foot, so that the next part can start there."""
        for x, y in enumerate(line):
            y = int(y * 2)
            for yy in range(y, bottom * 2, 2):
                t = (yy - y) / max(1, bottom * 2 - y)
                self.d.line([(x, yy), (x, yy + 1)], fill=tuple(map(int, mix(top, foot, min(1, t * 1.15) ** 1.4))))
            if rim:
                self.d.line([(x, y), (x, y + 2)], fill=rim)

    def poly(self, pts, c):
        for o in (-W, 0, W):
            self.d.polygon([((x + o) * 2, y * 2) for x, y in pts], fill=c)

    def oval(self, x, y, rx, ry, c):
        for o in (-W, 0, W):
            self.d.ellipse([(x + o - rx) * 2, (y - ry) * 2, (x + o + rx) * 2, (y + ry) * 2], fill=c)

    def glow(self, x, y, r, c, core):
        """A sun or moon."""
        a = np.asarray(self.im, float).copy()
        yy, xx = np.mgrid[0:H * 2, 0:W * 2]
        d = np.hypot(xx - x * 2, yy - y * 2) / 2
        k = np.clip(1 - (d - r) / (r * 2.6), 0, 1)[:, :, None] ** 2 * .7
        k[SPLIT[1] * 2 - 24:] = 0
        a = a + (np.array(c) - a) * k
        a[d < r] = core
        self.im = Image.fromarray(a.astype(np.uint8))
        self.d = ImageDraw.Draw(self.im)

    def cloud(self, x, y, n, c, c2):
        r = random.Random(x * 7 + y)
        puffs = [(x + i * 9, y + r.uniform(-2, 2), r.uniform(8, 13), r.uniform(3, 6)) for i in range(n)]
        for px, py, rx, ry in puffs:
            self.oval(px, py + 1.5, rx, ry, c2)
        for px, py, rx, ry in puffs:
            self.oval(px, py - .5, rx * .9, ry * .8, c)

    def pine(self, x, y, h, c, lit, snow=None):
        self.poly([(x - 1, y), (x + 1, y), (x + 1, y - h * .3), (x - 1, y - h * .3)], tuple(int(a * .6) for a in c))
        for i in range(4):
            b, w = y - h * (.12 + i * .2), h * (.3 - i * .06)
            t = b - h * .32
            self.poly([(x - w, b), (x + w, b), (x, t)], tuple(map(int, c)))
            self.poly([(x - w, b), (x - w * .3, b), (x, t)], tuple(map(int, lit)))
            if snow:
                self.poly([(x - w * .55, b - h * .14), (x + w * .4, b - h * .16), (x, t)], snow)

    def done(self):
        return self.im.resize((W, H), Image.LANCZOS)

    def deep(self, c):
        """Below the ground. It shows down the holes."""
        self.d.rectangle([0, 208 * 2, W * 2, H * 2], fill=c)
        for i in range(24):
            self.d.line([(0, (209 + i) * 2), (W * 2, (209 + i) * 2)], fill=tuple(map(int, mix(mix(c, (90, 80, 130), .35), c, i / 24))), width=2)


def fields():
    haze, haze2 = plain((250, 190, 130)), plain((196, 170, 90))
    v = View([(70, 60, 130), (170, 80, 140), (250, 130, 90), (255, 200, 110), (255, 220, 150)])
    v.glow(228, 84, 15, (255, 240, 170), (255, 250, 210))
    for x, y, n in ((30, 34, 6), (150, 50, 5), (250, 26, 5), (90, 66, 4)):
        v.cloud(x, y, n, (255, 180, 140), (200, 100, 130))
    v.hills(ridge(1, 96, 8, (2, 3, 5)), 120, (140, 100, 150), haze)
    v.hills(ridge(2, 106, 5, (3, 4, 7)), 120, (170, 120, 130), haze)
    v.fade(120, 164, [haze, haze])
    v.hills(ridge(3, 140, 6, (1, 3, 4)), 164, (120, 140, 60), haze2, (210, 190, 90))
    for x, y in ((60, 153), (222, 151)):                       # windmills
        v.poly([(x - 6, y + 6), (x + 6, y + 6), (x + 3.6, y - 14), (x - 3.6, y - 14)], (236, 214, 180))
        v.poly([(x + 1, y + 6), (x + 6, y + 6), (x + 3.6, y - 14), (x + 1, y - 14)], (180, 140, 120))
        v.poly([(x - 5, y - 13), (x + 5, y - 13), (x, y - 19)], (170, 60, 40))
        for a in range(20, 380, 90):
            c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
            v.poly([(x, y - 13), (x + c * 15 - s * 3, y - 13 + s * 15 + c * 3), (x + c * 15, y - 13 + s * 15)], (255, 244, 214))
    for x in range(10, 320, 34):                                # small round trees
        y = 146 + x * 7 % 9
        v.oval(x, y, 6, 5, (70, 104, 44)); v.oval(x - 1.6, y - 1.6, 3.6, 2.8, (130, 150, 60))
    v.fade(164, 208, [haze2, haze2])
    v.hills(ridge(5, 184, 4, (2, 5)), 208, (76, 112, 44), (44, 70, 40), (150, 170, 60))
    for i, x in enumerate(range(16, 320, 61)):                  # oaks and a fence
        y = 190
        v.poly([(x - 2.5, y + 14), (x + 2.5, y + 14), (x + 1.6, y - 6), (x - 1.6, y - 6)], (84, 54, 40))
        for dx, dy, r in ((0, -12, 10), (-9, -6, 8), (9, -6, 8), (0, -5, 9)):
            v.oval(x + dx, y + dy + 1, r, r * .8, (40, 78, 40))
        for dx, dy, r in ((-2, -14, 7), (-10, -8, 5), (6, -9, 5)):
            v.oval(x + dx, y + dy, r, r * .7, (92, 130, 46))
    for x in range(0, 320, 10):
        v.poly([(x, 194), (x + 2, 193), (x + 2, 208), (x, 208)], (170, 116, 70))
    for y in (197, 202):
        v.poly([(-5, y), (325, y), (325, y + 1.6), (-5, y + 1.6)], (200, 146, 90))
    v.deep((40, 24, 40))
    return v.done()


def wood():
    haze, haze2 = plain((70, 150, 140)), plain((40, 100, 90))
    v = View([(14, 24, 60), (20, 50, 90), (36, 100, 120), haze])
    v.glow(90, 44, 14, (190, 240, 220), (240, 255, 235))
    r = random.Random(4)
    for _ in range(46):
        x, y = r.randrange(320), r.randrange(4, 70)
        v.oval(x, y, .7, .7, (170, 210, 220))
    for x, y, n in ((200, 40, 7), (20, 70, 5), (290, 62, 5)):
        v.cloud(x, y, n, (70, 130, 150), (40, 90, 120))
    for x in range(0, 320, 11):
        v.pine(x + r.randrange(5), 120, 22 + r.randrange(16), (44, 116, 116), (60, 138, 130))
    v.hills([112] * 640, 120, (56, 134, 126), haze)
    v.fade(120, 164, [haze, haze])
    for x in range(4, 320, 20):
        v.pine(x + r.randrange(8), 162, 28 + r.randrange(12), (24, 84, 74), (44, 116, 92))
    v.hills([152 + math.sin(x / 640 * 6.283 * 5) * 2 for x in range(640)], 164, (30, 90, 80), haze2)
    v.fade(164, 208, [haze2, haze2])
    for x in range(14, 320, 38):
        v.pine(x + r.randrange(10), 206, 34 + r.randrange(6), (12, 50, 44), (28, 84, 56))
    for x in range(0, 320, 7):                                  # ferns
        h = 8 + r.randrange(8)
        v.poly([(x - 5, 208), (x + 5, 208), (x + r.randrange(-6, 7), 208 - h)], (20, 66, 40))
        v.poly([(x - 1, 208), (x + 4, 208), (x + r.randrange(-4, 9), 209 - h * .8)], (50, 110, 50))
    for x, y in ((40, 188), (130, 194), (204, 186), (282, 192)):  # lights that may be eyes
        v.oval(x, y, 1.4, 1.2, (255, 240, 110)); v.oval(x + 5, y, 1.4, 1.2, (255, 240, 110))
    v.deep((8, 18, 34))
    return v.done()


def high():
    haze, haze2 = plain((150, 170, 220)), plain((190, 206, 236))
    v = View([(12, 14, 56), (30, 40, 110), (80, 90, 170), (150, 140, 200), haze])
    r = random.Random(9)
    for _ in range(90):
        x, y = r.randrange(320), r.randrange(2, 84)
        k = r.choice((.6, .6, .9)); v.oval(x, y, k, k, (230, 236, 255))
    v.glow(250, 30, 10, (200, 210, 255), (255, 255, 240)); v.oval(254.5, 28, 9, 9, (34, 46, 116))
    for x, h, w in ((40, 62, 56), (120, 44, 46), (196, 72, 60), (282, 50, 50)):   # peaks
        t = 120 - h
        v.poly([(x - w, 120), (x + w, 120), (x, t)], (84, 90, 150))
        v.poly([(x - w, 120), (x - w * .1, 120), (x + 3, t + h * .5), (x, t)], (130, 140, 200))
        v.poly([(x, t), (x - w * .4, t + h * .4), (x - w * .2, t + h * .34), (x - w * .06, t + h * .46), (x + w * .1, t + h * .32), (x + w * .24, t + h * .42), (x + w * .36, t + h * .36)], (236, 242, 255))
        v.poly([(x, t), (x + w * .06, t + h * .3), (x + w * .1, t + h * .32), (x + w * .24, t + h * .42), (x + w * .36, t + h * .36)], (170, 182, 230))
    v.hills([110] * 640, 120, (120, 130, 190), haze)
    v.fade(120, 164, [haze, haze])
    v.hills(ridge(12, 142, 7, (2, 3, 7), True), 164, (110, 124, 184), haze2, (240, 246, 255))
    for x in range(8, 320, 27):
        v.pine(x + r.randrange(9), 160, 20 + r.randrange(8), (60, 84, 130), (84, 110, 160), (232, 240, 255))
    v.hills([157] * 640, 164, (170, 186, 226), haze2)
    v.fade(164, 208, [haze2, haze2])
    for i, x in enumerate(range(6, 320, 45)):                   # crags
        h = (24, 34, 20, 30, 26, 36, 22)[i % 7]
        v.poly([(x - 16, 208), (x - 11, 208 - h * .6), (x - 3, 208 - h), (x + 6, 208 - h * .8), (x + 17, 208)], (62, 66, 112))
        v.poly([(x - 16, 208), (x - 11, 208 - h * .6), (x - 3, 208 - h), (x - 2, 208)], (96, 104, 156))
        v.poly([(x - 11, 208 - h * .6), (x - 3, 208 - h), (x + 6, 208 - h * .8), (x + 2, 212 - h * .8), (x - 4, 214 - h)], (248, 250, 255))
    v.hills(ridge(15, 202, 1.6, (3, 7)), 208, (226, 234, 250), (190, 200, 236))
    v.deep((20, 26, 70))
    return v.done()


def castle():
    haze, haze2 = plain((236, 150, 130)), plain((120, 84, 130))
    v = View([(24, 16, 60), (60, 34, 100), (140, 60, 120), (220, 100, 110), haze])
    r = random.Random(2)
    for _ in range(40):
        x, y = r.randrange(320), r.randrange(2, 50)
        v.oval(x, y, .7, .7, (220, 200, 240))
    for x, y, n in ((60, 60, 7), (230, 44, 6), (150, 78, 5)):
        v.cloud(x, y, n, (230, 120, 130), (130, 60, 120))

    def tower(x, w, top, base, c, lit, roof, win):
        v.poly([(x - w, base), (x + w, base), (x + w, top), (x - w, top)], c)
        v.poly([(x - w, base), (x - w * .4, base), (x - w * .4, top), (x - w, top)], lit)
        v.poly([(x - w - 2, top), (x + w + 2, top), (x + w + 2, top - 3), (x - w - 2, top - 3)], lit)
        if roof:
            v.poly([(x - w - 3, top - 3), (x + w + 3, top - 3), (x, top - 3 - w * 2.6)], roof)
            v.poly([(x - w - 3, top - 3), (x - w * .3, top - 3), (x, top - 3 - w * 2.6)], tuple(int(a * .6 + b * .4) for a, b in zip(roof, (255, 140, 130))))
        else:
            for i in range(-1, 2):
                v.poly([(x + i * w * .8 - 2, top - 3), (x + i * w * .8 + 2, top - 3), (x + i * w * .8 + 2, top - 7), (x + i * w * .8 - 2, top - 7)], lit)
        for yy in range(int(top) + 6, int(base) - 6, 13):
            v.poly([(x - 1, yy), (x + 1.4, yy), (x + 1.4, yy + 4.6), (x - 1, yy + 4.6)], win)
    far, farl = (110, 60, 116), (150, 80, 124)
    for x, w, t in ((30, 6, 84), (52, 9, 64), (74, 6, 88), (190, 7, 78), (214, 12, 44), (238, 7, 74), (300, 6, 90)):
        tower(x, w, t, 120, far, farl, (90, 40, 100) if w > 6 else None, (255, 200, 120))
    v.hills([106 + (3 if x // 12 % 2 else 0) for x in range(640)], 120, (126, 68, 120), haze)
    v.fade(120, 164, [haze, haze])
    for x, w, t in ((24, 9, 134), (118, 11, 128), (176, 8, 138), (262, 10, 132)):
        tower(x, w, t, 164, (84, 60, 110), (130, 90, 134), None, (255, 220, 120))
    v.hills([146 + (4 if x // 16 % 2 else 0) for x in range(640)], 164, (94, 66, 116), haze2, (170, 110, 140))
    v.fade(164, 208, [haze2, haze2])
    v.hills([184 + (6 if x // 20 % 2 else 0) for x in range(640)], 208, (74, 66, 104), (52, 46, 84), (150, 130, 170))
    for row, y in enumerate(range(193, 208, 5)):                # the stones of the wall
        v.poly([(0, y), (320, y), (320, y + .6), (0, y + .6)], (46, 40, 74))
        for x in range(row % 2 * 8, 320, 16):
            v.poly([(x, y), (x + .7, y), (x + .7, y + 5), (x, y + 5)], (46, 40, 74))
    for x in range(40, 320, 80):                                # banners and torches
        v.poly([(x - 5, 188), (x + 5, 188), (x + 5, 203), (x, 199), (x - 5, 203)], (180, 30, 50))
        v.oval(x, 193, 2.4, 2.4, (250, 210, 90))
        v.poly([(x + 38, 204), (x + 40, 204), (x + 41, 192), (x + 37, 192)], (90, 60, 50))
        v.oval(x + 39, 188, 2.6, 4.4, (255, 150, 40)); v.oval(x + 39, 189, 1.4, 2.6, (255, 245, 150))
    v.deep((22, 14, 40))
    return v.done()


# ---- the tiles --------------------------------------------------------------------------
# Each place has 15 colours for the ground and 15 for the things on it. In THING, 1 to 6 are
# rock, 7 to 10 the fire, which the game makes flicker, 11 to 15 iron and wood

LAND = [
    dict(top=[(60, 110, 30), (90, 150, 40), (140, 190, 50), (200, 220, 90), (40, 80, 30)],
         soil=[(70, 44, 34), (96, 60, 40), (124, 80, 48), (150, 100, 60), (180, 130, 80), (52, 32, 30)], kind='grass'),
    dict(top=[(20, 80, 50), (36, 116, 60), (80, 150, 70), (150, 200, 100), (16, 54, 44)],
         soil=[(44, 40, 44), (62, 52, 50), (84, 68, 58), (108, 86, 68), (140, 116, 84), (30, 28, 38)], kind='grass'),
    dict(top=[(170, 186, 230), (206, 218, 246), (232, 240, 255), (255, 255, 255), (130, 146, 204)],
         soil=[(60, 66, 110), (78, 86, 134), (100, 108, 160), (124, 134, 184), (156, 166, 210), (42, 46, 86)], kind='snow'),
    dict(top=[(110, 106, 130), (140, 136, 160), (170, 166, 190), (210, 206, 224), (80, 74, 104)],
         soil=[(58, 52, 80), (74, 68, 98), (92, 86, 116), (112, 106, 136), (140, 132, 160), (40, 34, 60)], kind='stone'),
]
ROCKS = [[(66, 60, 70), (96, 90, 98), (130, 124, 128), (166, 160, 158), (206, 200, 190), (40, 34, 48)],
         [(50, 70, 66), (70, 96, 84), (98, 128, 104), (134, 164, 126), (180, 204, 156), (28, 40, 46)],
         [(80, 110, 170), (110, 150, 206), (150, 190, 232), (194, 224, 250), (240, 250, 255), (50, 66, 126)],
         [(90, 64, 60), (124, 88, 76), (158, 116, 94), (190, 146, 116), (224, 186, 150), (54, 36, 46)]]
FIRE = [(255, 250, 170), (255, 200, 40), (255, 120, 0), (200, 40, 0)]
WOOD = [(60, 40, 36), (110, 74, 44), (164, 116, 66), (220, 180, 110), (30, 24, 34)]


def level(c):                   # to the 512 colours the Next has
    return tuple(int(round(v * 7 / 255)) for v in c)


def colours(p):
    """Place p's 30 colours, as levels 0 to 7."""
    land = LAND[p]['top'] + LAND[p]['soil'] + [(0, 0, 0)] * 4
    return [level(c) for c in land], [level(c) for c in ROCKS[p] + FIRE + WOOD]


def tiles(p):
    """Place p's 48 tiles:
    0-3 the top of the ground, 4-7 below it, 8-11 deeper. 12, 13, 14 the ground's end before a
    hole, 15, 16, 17 where it starts again. 18-26 a rock, 27-35 a fire, 36-47 a beacon, 2 by 6"""
    r = random.Random(p + 20)
    top, soil = [1, 2, 3, 4, 5], [6, 7, 8, 9, 10, 11]
    land = LAND[p]
    out = [[[0] * 8 for _ in range(8)] for _ in range(48)]

    def put(x, y, c, first, cols):
        if 0 <= x < cols * 8 and 0 <= y:
            out[first + y // 8 * cols + x // 8][y % 8][x % 8] = c
    G, T = GROUND, THINGS
    # The ground: 32 points across that meet themselves, 24 down
    for y in range(24):
        for x in range(32):
            if land['kind'] == 'stone':
                row = y // 8
                edge = y % 8 == 7 or (x + row * 8) % 16 == 15
                lit = y % 8 == 0 or (x + row * 8) % 16 == 0
                c = soil[5] if edge else (soil[4 - row] if lit else soil[2 - row // 2 + r.choice((0, 0, 0, 1)) * (row < 2)])
                if y == 0:
                    c = top[3]
                elif y < 3:
                    c = top[2 if y == 1 else 1]
                elif y == 7 and row == 0:
                    c = soil[5]
            else:
                c = soil[max(0, 2 - y // 9 + r.choice((-1, 0, 0, 0, 1)))]
                if y > 9 and r.random() < .04:
                    c = soil[3]
                deep = 4 + int(1.6 * math.sin(x * math.pi / 8) + 1.6 * math.sin(x * math.pi / 16 + 1))
                if y < deep:
                    c = top[(3, 2, 1, 0, 0, 4, 4, 4)[min(7, y)]] if r.random() < .8 else top[2 if y < 3 else 0]
                elif y < deep + 2:
                    c = soil[5]
            put(x, y, G + c, 0, 4)
    if land['kind'] != 'stone':                                 # some stones in the soil
        for cx, cy in ((6, 13), (19, 16), (27, 12), (12, 20)):
            for x in range(-3, 4):
                for y in range(-2, 3):
                    if (x / 3) ** 2 + (y / 2) ** 2 <= 1:
                        put((cx + x) % 32, cy + y, G + soil[4 if y < 0 else 3 if y == 0 else 0], 0, 4)
    # The ends: a ragged edge
    for side, first, src in ((0, 12, 1), (1, 15, 2)):
        for row in range(3):
            for y in range(8):
                e = (5, 5, 6, 5, 4, 5, 4, 4, 5, 4, 3, 4, 5, 4, 4, 3, 4, 5, 4, 5, 4, 3, 4, 4)[row * 8 + y]
                if land['kind'] == 'stone':
                    e = 5 if row == 1 else 6
                for x in range(8):
                    d = x if side == 0 else 7 - x
                    c = out[row * 4 + src][y][x]
                    out[first + row][y][x] = 0 if d > e else (G + (soil[5] if row or y > 2 else top[4]) if d == e else c)
    # A rock, 24 by 24, with cracks that say it will break
    im = Image.new('L', (24, 24))
    ImageDraw.Draw(im).polygon([(2, 23), (0, 15), (3, 7), (9, 1), (15, 1), (21, 6), (23, 14), (22, 23)], fill=255)
    for y in range(24):
        for x in range(24):
            if im.getpixel((x, y)):
                edge = any(not (0 <= a < 24 and 0 <= b < 24 and im.getpixel((a, b))) for a, b in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)))
                v = 3.7 - (x * .8 + y) / 12 + (((x * 5 + y * 3) % 11) / 11 - .5) * .8 + (1.2 if 5 < x + y < 17 and y < 11 else 0)
                put(x, y, T + (6 if edge else 1 + max(0, min(4, int(round(v))))), 18, 3)
    for x, y in ((12, 3), (11, 4), (12, 5), (13, 6), (12, 7), (11, 8), (10, 9), (11, 10), (12, 11), (14, 7), (15, 8), (16, 9), (9, 10), (8, 11), (7, 12), (12, 12), (13, 13), (13, 14)):
        put(x, y, T + 6, 18, 3)
        if x < 23:
            put(x + 1, y + 1, T + 5, 18, 3)
    # A fire on logs
    for y in range(24):
        for x in range(24):
            tongue = 10.4 - abs(x - 11.5) + 3.2 * math.sin(x * 1.25 + p)
            h = 20 - y
            k = tongue * 1.75 - h
            if 0 <= h and k > 0 and 1 < x < 22:
                put(x, y, T + (10 if k < 2.2 else 9 if k < 5.5 else 8 if k < 10 else 7), 27, 3)
    for x in range(1, 23):
        for y in range(19, 24):
            a, b = abs(y - (18.6 + x * .19)) < 1.3, abs(y - (22.8 - x * .19)) < 1.3
            if a or b:
                put(x, y, T + (13 if a and y < 18.6 + x * .19 else 12 if a else 11), 27, 3)
    # A beacon to run past at the end: a post and an iron basket, the fire in it
    for y in range(48):
        for x in range(16):
            c = 0
            if y > 20 and 6 <= x <= 9:
                c = (12, 14, 13, 11)[x - 6]
            if y > 43 and 3 <= x <= 12:
                c = 13 if y == 44 else 12
            if 14 <= y <= 21 and abs(x - 7.5) <= 7.5 - (y - 14) * .55:
                c = 15 if (x + y) % 4 and y not in (14, 15) else 14
            k = 6.8 - abs(x - 7.5) + 1.8 * math.sin(x * 1.7) - (13 - y) * .55
            if y < 14 and k > 0:
                c = 10 if k < 1.2 else 9 if k < 2.8 else 8 if k < 4.6 else 7
            if c:
                put(x, y, T + c, 36, 2)
    return out


# ---- the small sprites ------------------------------------------------------------------

def small():
    """Pictures 40 to 47: arrow, fire flying twice, crow twice, a piece of rock, a spark, the edge."""
    F, out = figures.Figure, []
    f = F(16, 16)
    f.limb([(3, 8), (15, 8)], .9, (236, 200, 130)); f.shape([(0, 8.5), (5, 5.4), (5, 11.6)], (200, 230, 255), light=(255, 255, 255))
    f.limb([(13, 6.4), (15, 6)], .9, (240, 60, 40)); f.limb([(13, 10.4), (15, 10.8)], .9, (240, 60, 40))
    out.append(f.done())
    for k in (0, 1):
        f = F(16, 16)
        f.ball(6.6, 8, 6, 6, (220, 60, 0), shade=(150, 20, 0))
        f.limb([(8, 5), (15, 3 + k * 2)], 1.8, (240, 90, 0), .6); f.limb([(8, 11), (15, 13 - k * 3)], 1.8, (240, 90, 0), .6)
        f.ball(6.2, 8, 4.4, 4.6, (255, 170, 20), shade=(255, 130, 0)); f.ball(5.4, 7.6, 2.5, 2.7, (255, 255, 190), shade=(255, 240, 110))
        out.append(f.done((90, 10, 20)))
    for k in (0, 1):
        f = F(16, 16)
        c, l = (50, 44, 80), (120, 116, 170)
        f.shape([(9, 7), (15.6, 6), (15, 10), (9, 10)], c)
        f.ball(7, 8.6, 5, 2.8, c, light=l); f.ball(3.2, 7.4, 2.3, 2.2, c, light=l)
        f.shape([(1.4, 7), (0, 9), (2, 8.8)], (250, 190, 40))
        f.shape([(5, 8), (10, 8), (12.6, 1)] if k == 0 else [(5, 8.6), (10.4, 8.6), (12, 15.4)], c, shade=l)
        f.dot(3, 7, (255, 80, 60))
        out.append(f.done())
    f = F(16, 16)
    f.shape([(3, 12), (3, 5), (8, 2), (13, 6), (12, 12), (7, 14)], (140, 128, 130), light=(214, 206, 200))
    out.append(f.done())
    f = F(16, 16)
    for a in range(0, 360, 45):
        n = 7.6 if a % 90 == 0 else 5
        f.limb([(8, 8), figures.bend(8, 8, a, n)], 1.5, (255, 236, 130), .5, shade=(255, 180, 40))
    f.ball(8, 8, 3, 3, (255, 255, 255), shade=(255, 250, 200))
    out.append(dict(f.px))
    out.append({(0, y): None for y in range(16)})               # black, one point wide: see DESIGN.md
    return out


# ---- the King's men's colours ---------------------------------------------------------------
# A man's picture has 15 colours, 17 to 31. The first four are his coat, from dark to light, and the
# other 11 are the rest of him, which each place has its own of. The game puts the coat and the rest
# together, once for each kind of coat, in blocks that are 16 apart: ZXSPRITE's b goes from one to the other
MEN, REST = 16, 11
COATS = {'yellow, one blow': [(146, 73, 0), (219, 146, 0), (255, 219, 0), (255, 255, 170)],
         'black, two blows': [(0, 0, 0), (73, 73, 85), (36, 36, 0), (255, 36, 0)]}


def is_coat(c):                 # figures.py draws coats in magenta, which nothing else is
    return c[0] == c[2] and c[1] == 0 and c[0] > 0


def rest(pics):
    """The 11 colours that do best for all of a man but his coat."""
    count = {}
    for pic in pics:
        for c in pic.values():
            if not is_coat(c):
                n = int(nearest(c, FREE)[0])
                count[n] = count.get(n, 0) + 1
    while len(count) > REST:    # the one that is missed least joins the one most like it
        cost, a, b = min((count[a] * ((RGB[a] - RGB[b]) ** 2).sum(), a, b) for a in count for b in count if a != b)
        count[b] += count.pop(a)
    return sorted(count, key=lambda n: RGB[n].sum())


def man(pic, cols):
    """The picture in colour numbers 17 to 31."""
    shades = sorted(figures.COAT_SHADES)
    return {at: MEN + (1 + min(range(4), key=lambda i: abs(shades[i] - c[0])) if is_coat(c) else 5 + cols.index(nearest(c, np.array(cols))[0]))
            for at, c in pic.items()}


def sheet():
    px = np.zeros((H, W), int)
    pics, bob = figures.wren()
    pics += small()
    assert len(pics) == 48
    pics = [{at: 9 if c is None else nearest(c)[0] for at, c in pic.items()} for pic in pics] + [{}] * 16
    for k in figures.KINDS:
        them = figures.foe(k)
        cols = rest(them)
        pics += [man(pic, cols) for pic in them]
    for i, pic in enumerate(pics):
        for (x, y), c in pic.items():
            px[i // 20 * 16 + y, i % 20 * 16 + x] = c
    n = 0
    for p in range(4):
        for t in tiles(p):
            px[128 + n // 40 * 8:136 + n // 40 * 8, n % 40 * 8:n % 40 * 8 + 8] = t
            n += 1
    for i, rows in enumerate(HUD):                              # tiles 1 to 5 of the game, after the places'
        for y, row in enumerate(rows):
            for x, c in enumerate(row):
                px[160 + y, 256 + i * 8 + x] = HUDC[c]
    return px, bob


# A heart, a lost heart, the road ahead, the road behind, and Wren on it
HUDC = {'.': 0, 'R': 225, 'P': 239, 'd': 146, 'W': 255, 'Y': 252, 'g': 246, 'b': 241}
HUD = [
    [".RR.RR..", "RPPRRRR.", "RPRRRRR.", "RRRRRRR.", ".RRRRR..", "..RRR...", "...R....", "........"],
    [".dd.dd..", "d..d..d.", "d.....d.", "d.....d.", ".d...d..", "..d.d...", "...d....", "........"],
    ["........", "........", "........", "b.b.b.b.", "........", "........", "........", "........"],
    ["........", "........", "YYYYYYYY", "YYYYYYYY", "gggggggg", "........", "........", "........"],
    ["...YY...", "..YWWY..", "YYWWWWYY", "YYWWWWYY", "ggYWWYgg", "...YY...", "........", "........"],
]


# ---- the title and the end ---------------------------------------------------------------

def big(im, px, x, y, k):
    for (a, b), c in px.items():
        c = tuple(np.rint(RGB[nearest(c)[0]]).astype(int).tolist())        # so that it stays plain
        im.paste(c, (x + a * k, y + b * k, x + a * k + k, y + b * k + k))


def words(im, text, y, size, top, bot, x=None):
    f = ImageFont.truetype(FONT, size)
    m = Image.new('L', im.size)
    d = ImageDraw.Draw(m)
    l, t, r, b = d.textbbox((0, 0), text, font=f)
    x = (W - r + l) // 2 - l if x is None else x
    d.text((x, y - t), text, font=f, fill=255)
    im.paste((20, 10, 40), (0, 0), m.filter(ImageFilter.MaxFilter(5)))
    g = Image.new('RGB', im.size)
    for yy in range(b - t + 1):
        ImageDraw.Draw(g).line([(0, y + yy), (W, y + yy)], fill=tuple(map(int, mix(top, bot, yy / (b - t)))))
    im.paste(g, (0, 0), m)


def wren_whole(body, a, b, k=0):
    px = dict(figures.wren_head(k))
    legs, _ = figures.wren_legs(a, b)
    for part, y0, y1 in ((body.done(), 16, 32), (legs, 32, 48)):
        px.update({p: c for p, c in part.items() if y0 <= p[1] < y1})
    return px


def title():
    im = fields()
    d = ImageDraw.Draw(im)
    for y in range(196, 256):
        d.line([(0, y), (W, y)], fill=tuple(map(int, mix((56, 96, 40), (20, 40, 30), (y - 196) / 60))))
    run = figures.RUN
    big(im, wren_whole(figures.wren_body(figures.SWING[0], figures.SWING[3], 'run'), run[0], run[3]), 28, 97, 3)
    words(im, 'WREN', 14, 66, (255, 250, 200), (255, 120, 40))
    words(im, 'THE BEACON ROAD', 78, 17, (255, 255, 255), (255, 214, 130))
    return im


def ending():
    im = castle()
    d = ImageDraw.Draw(im)
    a = np.asarray(im, float).copy()
    yy, xx = np.mgrid[0:H, 0:W]
    k = np.clip(1 - np.hypot(xx - 220, yy - 74) / 150, 0, 1)[:, :, None] ** 1.4
    im = Image.fromarray(np.clip(a + k * (130, 70, 10), 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(im)
    x0, x1, top = 176, 264, 120                                  # the Grey Tower's top
    d.rectangle([x0, top, x1, 255], fill=(96, 88, 120)); d.rectangle([x0, top, x0 + 26, 255], fill=(134, 122, 150))
    for y in range(top + 12, 256, 14):
        d.line([(x0, y), (x1, y)], fill=(66, 58, 92))
        for x in range(x0 + (y // 14 % 2) * 11, x1, 22):
            d.line([(x, y), (x, y + 14)], fill=(66, 58, 92))
    d.rectangle([x0 - 8, top - 6, x1 + 8, top + 6], fill=(160, 146, 170))
    for x in range(x0 - 8, x1, 20):
        d.rectangle([x, top - 16, x + 11, top - 6], fill=(150, 136, 164))
    for c, s in (((210, 50, 0), 1), ((255, 130, 0), .78), ((255, 210, 60), .55), ((255, 255, 210), .3)):
        pts = [(-30, 0), (-34, -18), (-20, -34), (-22, -52), (-6, -42), (2, -74), (12, -44), (24, -54), (22, -30), (34, -16), (28, 0)]
        d.polygon([(220 + x * s, 104 + y * s) for x, y in pts], fill=c)
    d.polygon([(188, 102), (252, 102), (242, 116), (198, 116)], fill=(50, 40, 60)); d.line([(188, 103), (252, 103)], fill=(150, 140, 170), width=2)
    d.rectangle([0, 214, W, H], fill=(44, 34, 66))
    body = figures.wren_body((150, 20), (-24, 20), None, 0)
    big(im, wren_whole(body, (8, 4), (-8, 4), 1), 60, 118, 2)
    words(im, 'THE BEACON IS LIT', 14, 23, (255, 250, 200), (255, 140, 40))
    return im


if __name__ == '__main__':
    if '--colours' in sys.argv:
        for p in range(4):
            print(','.join('"' + ''.join('%d%d%d' % c for c in block) + '"' for block in colours(p)))
        print('coats, and the rest of the men of each place')
        for what, cols in list(COATS.items()) + [(k['hat'], None) for k in figures.KINDS]:
            nums = nearest(cols, np.arange(256)) if cols else rest(figures.foe(next(k for k in figures.KINDS if k['hat'] == what)))
            print('"' + ''.join('%02X' % n for n in nums) + '"', what)
        sys.exit()
    px, bob = sheet()
    save('WREN', px)
    print('the run is above the ground by', bob)
    for name, im in (('WREN1', fields()), ('WREN2', wood()), ('WREN3', high()), ('WREN4', castle()), ('WRENTTL', title()), ('WRENEND', ending())):
        save(name, reduce(im, name[-1].isdigit()))
        print('wrote', name)
