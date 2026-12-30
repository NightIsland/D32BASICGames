#!/usr/bin/env python3
"""Make Brock's pictures and colours.

    python3 digger/make/art.py [--look DIR]     (--look also saves .png files to look at)

sprites.txt and what is drawn below  ->  BROCKART.SL2   the sheet: tunnels, things, sprites
drawn below                          ->  BROCKBG.SL2    earth, the whole screen of it
drawn below                          ->  BROCKTTL.SL2   the title picture
drawn below                          ->  BROCK.PAL      the colours

An .SL2 file for PMODE 6 is 320 by 256 points, a byte each, down each column in turn.
The title uses the Next's standard colours, RRRGGGBB. The other two use colours 16 to 95 as
BROCK.PAL sets them: 16 to 47 are different in each of the four parts of the hill, and 48 to 95
always the same. BROCK.PAL has a line for each part, then one for the rest: three digits a colour.

The creatures have other colours in parts 2 to 4. Their pictures don't change: ZXSPRITE's b moves all colours of a
sprite on by b blocks of 16. So BROCK.PAL ends with a line for each of blocks 4, 5 and 6, the colours 54 to 64 of
sprites.txt moved on by 64, 80 and 96.
"""
import os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
GAME = os.path.dirname(HERE)
FONT = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
rng = np.random.default_rng(1983)

# ---- colours ----
EARTH, TUNNEL, STONE, ROOT = 16, 24, 28, 36         # 8, 4, 8 and 4 of them
# For each part of the hill: the darkest and lightest earth, tunnel, stone and root
PARTS = [
    ((2, 1, 0), (6, 4, 2), (0, 0, 0), (1, 1, 1), (1, 1, 2), (5, 5, 6), (1, 2, 0), (4, 5, 1)),   # garden
    ((2, 0, 0), (7, 3, 1), (0, 0, 1), (1, 1, 2), (1, 1, 1), (6, 5, 4), (2, 1, 0), (6, 4, 1)),   # clay
    ((0, 1, 2), (3, 5, 6), (0, 0, 0), (1, 0, 1), (2, 1, 2), (6, 5, 7), (0, 2, 1), (2, 6, 3)),   # blue cave
    ((1, 0, 2), (5, 2, 6), (0, 0, 0), (0, 1, 1), (0, 1, 1), (3, 6, 5), (3, 1, 0), (7, 3, 2)),   # deep
]
FIXED = {'K': (0, 0, 0), 'D': (1, 1, 1), 'd': (2, 2, 3), 'G': (4, 4, 4), 'L': (5, 5, 6), 'W': (7, 7, 7),
         'N': (3, 1, 1), 'P': (7, 4, 4),
         '1': (3, 1, 0), '2': (4, 2, 0), '3': (6, 3, 1), '4': (7, 6, 4), 'R': (7, 0, 0),
         '5': (1, 1, 3), '6': (0, 3, 4), '7': (1, 6, 5), '8': (6, 2, 1),
         'g': (2, 5, 1), 'e': (1, 3, 0)}
RAMPS = {'amber': [(3, 1, 0), (5, 2, 0), (6, 3, 0), (7, 4, 0), (7, 5, 1), (7, 6, 2), (7, 7, 4), (7, 7, 7)],
         'rock': [(1, 1, 1), (2, 1, 1), (2, 2, 2), (3, 3, 2), (4, 4, 3), (5, 5, 4), (6, 6, 5), (7, 7, 6)],
         'puff': [(2, 1, 2), (3, 2, 3), (4, 3, 4), (5, 4, 5), (6, 5, 6), (7, 6, 6), (7, 7, 7)],
         'wood': [(1, 0, 0), (2, 1, 0), (3, 2, 0), (4, 2, 1), (5, 3, 1), (6, 4, 2)]}
# The creatures in each part: weasel 1 2 3 4 and eye R, beetle 5 6 7 and horns 8. Weasels are always warm colours
# and beetles cold ones, so that you know which is which in a new part. The first are those of FIXED
CREATURES = [
    None,
    ((3, 0, 2), (5, 1, 3), (7, 2, 4), (7, 6, 6), (7, 7, 0), (0, 2, 1), (0, 4, 1), (2, 7, 2), (6, 6, 1)),    # rose, emerald
    ((3, 0, 0), (5, 0, 0), (7, 2, 0), (7, 5, 2), (7, 7, 0), (0, 2, 4), (1, 5, 6), (5, 7, 7), (7, 7, 7)),    # scarlet, ice
    ((3, 2, 1), (5, 4, 2), (7, 6, 4), (7, 7, 7), (7, 0, 0), (1, 1, 5), (2, 3, 7), (4, 6, 7), (6, 6, 7)),    # cream, blue
]
BLOCKS = [0, 4, 5, 6]                               # b for each part. Line 3910 of BROCK.BAS has the same
FIRST = 54                                          # the lowest colour that the creatures use: their nose, N
fixed, INK, RAMP = [], {'.': 0, ' ': 0}, {}
for k, v in FIXED.items():
    INK[k] = 48 + len(fixed)
    fixed.append(v)
for k, vs in RAMPS.items():
    RAMP[k] = 48 + len(fixed)
    fixed += vs


def between(a, b, n):
    return [tuple(int(round(p + (q - p) * i / (n - 1))) for p, q in zip(a, b)) for i in range(n)]


def part_colours(p):
    c = between(p[0], p[1], 8) + between(p[2], p[3], 4) + between(p[4], p[5], 8) + between(p[6], p[7], 4)
    return c + [(0, 0, 0)] * (32 - len(c))


def palette():
    rows = [part_colours(p) for p in PARTS] + [fixed] + [[FIXED['N'], FIXED['P']] + list(c) for c in CREATURES[1:]]
    return ''.join(''.join('%d%d%d' % c for c in r) + '\r\n' for r in rows)


# ---- small tools ----
BAYER = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]])


def shade(v, base, n, rough=.5):
    """Brightness 0 to 1 to one of n colours from base, with a little dither."""
    h, w = v.shape
    d = (np.tile(BAYER, (h // 4 + 1, w // 4 + 1))[:h, :w] / 16 - .47) * rough
    return (base + np.clip(np.round(v * (n - 1) + d), 0, n - 1)).astype(np.uint8)


def noise(h, w, size, wrap=True):
    g = rng.random((h // size + 2, w // size + 2))
    im = Image.fromarray((g * 255).astype(np.uint8)).resize((w + 2 * size, h + 2 * size), Image.BICUBIC)
    return np.asarray(im)[:h, :w] / 255


def ball(cx, cy, rx, ry, base, n, bumps=None, light=(-.45, -.6, .66), lo=.1, rough=.5):
    """A round thing lit from the top left."""
    out = np.zeros((16, 16), np.uint8)
    y, x = np.mgrid[0:16, 0:16]
    u, v = (x - cx) / rx, (y - cy) / ry
    r2 = u * u + v * v
    z = np.sqrt(np.clip(1 - r2, 0, 1))
    lit = np.clip(u * light[0] + v * light[1] + z * light[2], 0, 1)
    b = lo + (1 - lo) * lit ** 1.1
    if bumps is not None:
        b = b + bumps
    out[r2 <= 1] = shade(np.clip(b, 0, 1), base, n, rough)[r2 <= 1]
    return out


# ---- the ground ----
def earth():
    """Soil with stones, lighter and darker bands, and crumbs."""
    h, w = 256, 320
    v = .42 + .30 * (noise(h, w, 24) - .5) + .30 * (noise(h, w, 7) - .5) + .34 * (noise(h, w, 3) - .5)
    y, x = np.mgrid[0:h, 0:w]
    v += .05 * np.sin(y / 9 + 2 * noise(h, w, 40) * 3)
    for _ in range(420):                    # small stones, each with a light top and a dark foot
        cx, cy, r = rng.integers(0, w), rng.integers(18, h), rng.uniform(.9, 2.5)
        d = ((x - cx) / (r * 1.3)) ** 2 + ((y - cy) / r) ** 2
        v[d <= 1] = .66 - .16 * (y - cy)[d <= 1] / r
        foot = (d > 1) & (((x - cx) / (r * 1.3)) ** 2 + ((y - cy - 1) / r) ** 2 <= 1)
        v[foot] = .1
    out = shade(np.clip(v, 0, 1), EARTH, 8, .8)
    wall = stone()                          # the wall round every level is always there
    for r in range(1, 16):
        for c in range(20):
            if r in (1, 15) or c in (0, 19):
                out[r * 16:r * 16 + 16, c * 16:c * 16 + 16] = wall
    out[:16] = 0
    return out


def tunnel(mask):
    """A dug cell. Bits of mask: earth to the right 1, below 2, left 4, above 8."""
    v = .35 + .5 * (np.random.default_rng(7).random((16, 16)) - .5)
    out = shade(v, TUNNEL, 4, .3)
    r = np.random.default_rng(40 + mask)
    wob = [np.round(1.6 + 1.1 * np.sin(np.arange(16) * .8 + k) + r.random(16) * .8).astype(int) for k in (0, 2, 4, 1)]
    crumbs = np.random.default_rng(3).random((16, 16))

    def edge(depth, d, lit):
        return np.where(d < depth, EARTH + lit + (crumbs * 2).astype(int), -1)
    y, x = np.mgrid[0:16, 0:16]
    for bit, d, along, lit in ((8, y, x, 0), (4, x, y, 1), (1, 15 - x, y, 1), (2, 15 - y, x, 4)):
        if mask & bit:
            depth = wob[(1, 2, 4, 8).index(bit)][along]
            e = edge(depth, d, lit)
            out = np.where(e >= 0, e, out)
            if bit != 2:                    # shadow
                out = np.where((d >= depth) & (d < depth + 1), TUNNEL, out)
    if mask & 12 == 12:                     # round the corners
        out[(x + y) < 5] = EARTH
    if mask & 9 == 9:
        out[(15 - x + y) < 5] = EARTH
    if mask & 6 == 6:
        out[(x + 15 - y) < 5] = EARTH + 3
    if mask & 3 == 3:
        out[(30 - x - y) < 5] = EARTH + 3
    return out.astype(np.uint8)


# ---- the things in the ground ----
def boulder():
    b = .30 * (np.random.default_rng(11).random((16, 16)) - .5)
    y, x = np.mgrid[0:16, 0:16]
    for cx, cy, r in ((5, 5, 2.2), (10.5, 7.5, 1.8), (6.5, 11, 1.7)):
        d = np.hypot(x - cx, y - cy)
        b[d < r] -= .16
        b[(d >= r) & (d < r + 1) & (x - cx + y - cy > 0)] += .16
    out = ball(7.5, 7.7, 7.9, 7.6, RAMP['rock'], 8, b, lo=.14)
    return out


def amber(glow=0):
    """A drop of amber, cut like a gem so that it doesn't look like a boulder."""
    im = Image.new('L', (16 * 8, 16 * 8), 0)
    d = ImageDraw.Draw(im)
    P = lambda *p: [(a * 8, b * 8) for a, b in p]
    d.polygon(P((8, .6), (14.6, 6), (14.6, 10), (8, 15.4), (1.4, 10), (1.4, 6)), fill=90)
    d.polygon(P((8, .6), (14.6, 6), (8, 5)), fill=190)
    d.polygon(P((8, .6), (1.4, 6), (8, 5)), fill=235)
    d.polygon(P((1.4, 6), (8, 5), (4.8, 9), (1.4, 10)), fill=200)
    d.polygon(P((14.6, 6), (8, 5), (11.2, 9), (14.6, 10)), fill=120)
    d.polygon(P((8, 5), (11.2, 9), (4.8, 9)), fill=250 if glow else 170)
    d.polygon(P((4.8, 9), (11.2, 9), (8, 15.4)), fill=130)
    d.polygon(P((4.8, 9), (1.4, 10), (8, 15.4)), fill=90)
    d.polygon(P((11.2, 9), (14.6, 10), (8, 15.4)), fill=60)
    a = np.asarray(im.resize((16, 16), Image.LANCZOS)) / 255
    m = Image.new('L', (128, 128), 0)
    ImageDraw.Draw(m).polygon(P((8, .6), (14.6, 6), (14.6, 10), (8, 15.4), (1.4, 10), (1.4, 6)), fill=255)
    m = np.asarray(m.resize((16, 16), Image.LANCZOS)) > 120
    return np.where(m, shade(a, RAMP['amber'], 8, .3), 0).astype(np.uint8)


def puffball():
    b = np.zeros((16, 16))
    y, x = np.mgrid[0:16, 0:16]
    for cx, cy, r in ((5, 4.5, 1.2), (9.5, 3.6, 1), (11.6, 7.6, 1.2), (7, 8.5, 1.3), (3.2, 8.5, .9)):
        b[np.hypot(x - cx, y - cy) < r] -= .4
    out = ball(7.5, 7.2, 7.4, 6.8, RAMP['puff'], 7, b, lo=.25)
    out[13:16, 5:11] = np.where(out[13:16, 5:11] > 0, out[13:16, 5:11], RAMP['puff'] + 2)
    out[15, 4:12] = INK['e']
    out[14, 3:5] = out[14, 11:13] = INK['g']
    return out


def root():
    """Tangled roots: they stop Brock and boulders alike."""
    im = Image.new('L', (128, 128), 0)
    d = ImageDraw.Draw(im)
    for pts, w in (([(0, 30), (40, 44), (84, 20), (128, 34)], 20), ([(0, 92), (44, 78), (88, 104), (128, 88)], 22),
                   ([(28, 0), (44, 44), (30, 84), (44, 128)], 18), ([(96, 0), (84, 44), (100, 88), (88, 128)], 18)):
        d.line(pts, fill=70, width=w + 8, joint='curve')
        d.line(pts, fill=170, width=w, joint='curve')
        d.line([(a - 3, b - 4) for a, b in pts], fill=250, width=w // 3, joint='curve')
    a = np.asarray(im.resize((16, 16), Image.LANCZOS)) / 255
    return np.where(a > .16, shade(a, ROOT, 4, .3), 0).astype(np.uint8)


def stone():
    y, x = np.mgrid[0:16, 0:16]
    v = .5 + .35 * (np.random.default_rng(5).random((16, 16)) - .5)
    row = y // 8
    bx = (x + row * 8) % 16
    by = y % 8
    v[by == 0] = .85
    v[bx == 0] = .75
    v[by == 7] = .08
    v[bx == 15] = .15
    return shade(v, STONE, 8, .5)


def door(is_open):
    out = np.zeros((16, 16), np.uint8)
    y, x = np.mgrid[0:16, 0:16]
    arch = (np.hypot((x - 7.5) / 7.9, (y - 7.5) / 7.6) <= 1) | ((y >= 8) & (x >= 0) & (x <= 15))
    inner = (np.hypot((x - 7.5) / 5.6, (y - 7.8) / 5.6) <= 1) | ((y >= 8) & (abs(x - 7.5) < 5.7))
    out[arch] = shade(.45 + .4 * (((x + y) % 5) < 2) - .2 * (x > 8), STONE, 8, .4)[arch]
    if is_open:
        glow = 1 - np.hypot(x - 7.5, y - 11) / 9
        out[inner] = shade(np.clip(glow + .25, 0, 1), RAMP['amber'], 8, .6)[inner]
    else:
        out[inner] = shade(.55 + .25 * ((x % 3) == 0) - .45 * ((x % 3) == 2), RAMP['wood'], 6, .2)[inner]
        out[(y == 6) & inner] = INK['d']
        out[(y == 12) & inner] = INK['d']
        out[9:11, 10:12] = RAMP['amber'] + 5
    return out


def puff(n):
    """The cloud when a puffball bursts, in four pictures."""
    r = np.random.default_rng(60 + n)
    y, x = np.mgrid[0:16, 0:16]
    v = np.zeros((16, 16))
    for _ in range(9 - n):
        a, d = r.random() * 6.3, r.random() * (2 + 1.5 * n)
        cx, cy, s = 7.5 + d * np.cos(a), 7.5 + d * np.sin(a), (5.2, 5.6, 4.0, 2.4)[n]
        k = 1 - ((x - cx) ** 2 + (y - cy) ** 2) / s ** 2
        v = np.maximum(v, np.where(k > 0, .35 + .65 * k - .02 * (y - cy) - .1 * n, 0))
    return np.where(v > .15, shade(v, RAMP['puff'], 7, .8), 0).astype(np.uint8)


def spark(n):
    out = np.zeros((16, 16), np.uint8)
    y, x = np.mgrid[0:16, 0:16]
    dx, dy = abs(x - 7.5) - .5, abs(y - 7.5) - .5
    s = (3, 6.5, 4)[n]
    arm = ((dx < 1) & (dy < s)) | ((dy < 1) & (dx < s))
    out[arm] = RAMP['amber'] + (6 if n == 1 else 5)
    if n == 2:
        out[(dx < 2) & (dy < 2)] = 0
    out[(dx < (n == 1) + .1) & (dy < (n == 1) + .1)] = RAMP['amber'] + 7
    return out


def box():
    out = np.zeros((16, 16), np.uint8)
    for i in range(16):
        c = 255 if i // 2 % 2 else 252
        if i < 5 or i > 10:
            out[0, i] = out[15, i] = out[i, 0] = out[i, 15] = c
            if 0 < i < 15:
                out[1, i] = out[14, i] = out[i, 1] = out[i, 14] = INK['K']
    return out


def pointer():
    out = np.zeros((16, 16), np.uint8)
    for y in range(11):
        out[y, :max(1, y * 2 // 3 + 1)] = 255
        out[y, 0] = out[y, max(0, y * 2 // 3)] = INK['K']
    out[11, :4] = INK['K']
    return out


def icon(kind):
    """The editor's buttons."""
    im = Image.new('L', (128, 128), 0)
    d = ImageDraw.Draw(im)
    f = lambda s: ImageFont.truetype(FONT, s)
    if kind == 'try':
        d.polygon([(28, 16), (112, 64), (28, 112)], fill=255)
    elif kind == 'save':
        d.polygon([(12, 12), (100, 12), (116, 28), (116, 116), (12, 116)], fill=255)
        d.rectangle([36, 12, 88, 48], fill=0)
        d.rectangle([66, 18, 80, 42], fill=255)
        d.rectangle([28, 68, 100, 106], fill=0)
    elif kind == 'clear':
        d.line([(22, 22), (106, 106)], fill=255, width=22)
        d.line([(106, 22), (22, 106)], fill=255, width=22)
    elif kind == 'exit':
        d.rectangle([12, 10, 70, 118], outline=255, width=12)
        d.line([(46, 64), (100, 64)], fill=255, width=14)
        d.polygon([(86, 36), (122, 64), (86, 92)], fill=255)
    elif kind == 'name':
        d.text((64, 62), 'Ab', font=f(84), fill=255, anchor='mm')
    elif kind == 'lamp':
        d.arc([44, 4, 84, 44], 180, 360, fill=255, width=10)
        d.rectangle([32, 28, 96, 42], fill=255)
        d.rectangle([24, 104, 104, 120], fill=255)
        d.rectangle([32, 42, 96, 104], outline=255, width=9)
        d.ellipse([50, 54, 78, 96], fill=255)
    elif kind == 'hill':
        d.pieslice([4, 24, 124, 200], 180, 360, fill=255)
        d.polygon([(0, 104), (128, 104), (128, 128), (0, 128)], fill=0)
    a = np.asarray(im.resize((16, 16), Image.LANCZOS))
    out = np.zeros((16, 16), np.uint8)
    out[a > 40] = INK['G']
    out[a > 120] = 252 if kind == 'lamp' else INK['W']
    if kind == 'hill':
        y = np.mgrid[0:16, 0:16][0]
        out = np.where(a > 100, EARTH + 1 + (y // 2) % 6, 0).astype(np.uint8)
        out[(a > 100) & (y < 5)] = INK['g']
    if kind == 'need':
        out = amber()
        out[10:15, 11] = out[12, 9:14] = 255
    return out


# ---- putting them together ----
def sprites():
    pics, n = {}, None
    for line in open(os.path.join(HERE, 'sprites.txt')):
        line = line.rstrip('\n')
        if line.startswith('='):
            n = int(line.split()[1])
            pics[n] = []
        elif line and not line.startswith('#'):
            pics[n].append(line)
    for n, rows in pics.items():
        assert len(rows) == 16 and all(len(r) == 16 for r in rows), 'sprite %d is not 16x16' % n
    pics = {n: np.array([[INK[c] for c in r] for r in rows], np.uint8) for n, rows in pics.items()}
    pics.update({12: amber(), 13: boulder(), 14: puffball(), 16: box(), 17: pointer()})
    for i in range(4):
        pics[18 + i] = puff(i)
    for i in range(3):
        pics[22 + i] = spark(i)
    pics[25] = amber(1)
    return pics


def sheet():
    """y=0: 16 tunnel cells. y=16: a picture for each number on the map, then the editor's
    buttons. From y=32: the sprites, 20 to a row. y=64: beetle and weasel in the colours of each part."""
    s = np.zeros((256, 320), np.uint8)
    pics = sprites()

    def put(x, y, a):
        s[y:y + 16, x:x + 16] = a
    for m in range(16):
        put(m * 16, 0, tunnel(m))
    things = [None, shade(.45 + .5 * (np.random.default_rng(2).random((16, 16)) - .5), EARTH, 8), amber(), boulder(), puffball(),
              root(), stone(), door(0), door(1), pics[2], pics[9], pics[7]] + \
             [icon(k) for k in ('need', 'lamp', 'name', 'hill', 'try', 'save', 'clear', 'exit')]
    for i, a in enumerate(things):
        if a is not None:
            put(i * 16, 16, a)
    for n, a in pics.items():
        put(n % 20 * 16, 32 + n // 20 * 16, a)
    for i, b in enumerate(BLOCKS):
        for j, n in enumerate((9, 7)):
            put(i * 32 + j * 16, 64, np.where(pics[n] > 0, pics[n] + b * 16, 0))
    return s


def rgb332(im):
    """To the Next's standard colours with dither, leaving out 0 to 8."""
    a = np.asarray(im.convert('RGB')).astype(float)
    d = (np.tile(BAYER, (64, 80)) + .5) / 16
    r = np.minimum(7, (a[..., 0] / 255 * 7 + d).astype(int))
    g = np.minimum(7, (a[..., 1] / 255 * 7 + d).astype(int))
    b = np.minimum(3, (a[..., 2] / 255 * 3 + d).astype(int))
    c = r << 5 | g << 2 | b
    return np.where(c > 8, c, np.where(c < 4, 0, 9)).astype(np.uint8)


def title():
    S, W, H = 3, 320, 256
    im = Image.new('RGB', (W * S, H * S))
    d = ImageDraw.Draw(im)
    for y in range(96 * S):                             # dusk
        t = y / (96 * S)
        d.line([(0, y), (W * S, y)], fill=(int(14 + 215 * t ** 2.2), int(16 + 90 * t ** 2), int(66 + 40 * t)))
    r = np.random.default_rng(5)
    for _ in range(60):
        x, y = r.integers(0, W * S), r.integers(0, 50 * S)
        d.ellipse([x, y, x + S, y + S], fill=(230, 230, 255))
    E = lambda x0, y0, x1, y1, f, **k: d.ellipse([x0 * S, y0 * S, x1 * S, y1 * S], fill=f, **k)
    Pg = lambda pts, f: d.polygon([(a * S, b * S) for a, b in pts], fill=f)
    E(258, 12, 288, 42, (255, 244, 200)); E(250, 8, 279, 37, (22, 24, 74))
    E(-60, 66, 200, 200, (22, 40, 46)); E(130, 72, 400, 210, (18, 34, 42))
    hill = [(0, 104)] + [(x, 96 - 14 * np.sin(x / 320 * np.pi) + 1.5 * np.sin(x / 9)) for x in range(0, 321, 4)] + [(320, 256), (0, 256)]
    soil = Image.fromarray(np.uint8(np.clip(noise(256, 320, 20) * 70 + noise(256, 320, 5) * 60 + noise(256, 320, 2) * 40, 0, 255)))
    tex = np.asarray(soil.resize((W * S, H * S), Image.BICUBIC)).astype(float) / 170
    yy = np.linspace(1.15, .45, H * S)[:, None]
    dirt = np.stack([np.clip(tex * yy * c, 0, 255) for c in (150, 88, 44)], -1).astype(np.uint8)
    mask = Image.new('L', im.size, 0)
    ImageDraw.Draw(mask).polygon([(a * S, b * S) for a, b in hill], fill=255)
    im.paste(Image.fromarray(dirt), (0, 0), mask)
    d = ImageDraw.Draw(im)
    d.line([(a * S, b * S) for a, b in hill[1:82]], fill=(70, 130, 40), width=5 * S)
    for x in range(0, 320, 3):
        y = 96 - 14 * np.sin(x / 320 * np.pi)
        d.line([(x * S, y * S), ((x + r.integers(-2, 3)) * S, (y - r.integers(3, 8)) * S)], fill=(90, 160, 50), width=S)
    # the tunnel, with the light of a lamp in it
    cave = Image.new('L', im.size, 0)
    c = ImageDraw.Draw(cave)
    c.line([(76 * S, 112 * S), (84 * S, 130 * S), (120 * S, 178 * S), (200 * S, 188 * S), (324 * S, 180 * S)], fill=255, width=56 * S, joint='curve')
    for x, y, rr in ((84, 130, 28), (120, 178, 34), (170, 184, 46), (232, 184, 38)):
        c.ellipse([(x - rr) * S, (y - rr) * S, (x + rr) * S, (y + rr) * S], fill=255)
    rim = cave.filter(ImageFilter.MaxFilter(9))
    im.paste((52, 26, 14), (0, 0), rim)
    gy, gx = np.mgrid[0:H * S, 0:W * S]
    lamp = np.clip(1 - np.hypot(gx / S - 214, gy / S - 188) / 130, 0, 1) ** 1.4
    glow = np.stack([20 + 190 * lamp, 12 + 100 * lamp, 14 + 16 * lamp], -1).astype(np.uint8)
    im.paste(Image.fromarray(glow), (0, 0), cave)
    d = ImageDraw.Draw(im)

    def rock(x, y, q):
        E(x - q, y - q, x + q, y + q, (60, 56, 52)); E(x - q * .94, y - q * .97, x + q * .8, y + q * .75, (118, 112, 104))
        E(x - q * .75, y - q * .85, x + q * .3, y + q * .25, (172, 166, 154)); E(x - q * .55, y - q * .7, x - q * .1, y - q * .25, (214, 208, 196))
        E(x + q * .1, y - q * .1, x + q * .45, y + q * .2, (84, 80, 74)); E(x - q * .4, y + q * .3, x - q * .1, y + q * .55, (84, 80, 74))

    def gem(x, y, q):
        Pg([(x, y - q), (x + q * .9, y - q * .3), (x + q * .9, y + q * .3), (x, y + q), (x - q * .9, y + q * .3), (x - q * .9, y - q * .3)], (190, 90, 0))
        Pg([(x, y - q), (x - q * .9, y - q * .3), (x, y - q * .35)], (255, 236, 150)); Pg([(x, y - q), (x + q * .9, y - q * .3), (x, y - q * .35)], (255, 200, 60))
        Pg([(x - q * .9, y - q * .3), (x, y - q * .35), (x - q * .4, y + q * .15), (x - q * .9, y + q * .3)], (255, 196, 50))
        Pg([(x, y - q * .35), (x + q * .4, y + q * .15), (x - q * .4, y + q * .15)], (255, 224, 110)); Pg([(x - q * .4, y + q * .15), (x + q * .4, y + q * .15), (x, y + q)], (232, 130, 10))
    rock(120, 128, 17); rock(286, 128, 20); rock(36, 176, 15); rock(300, 232, 18)
    for x, y, q in ((258, 206, 10), (278, 212, 7), (242, 213, 6), (30, 226, 8), (92, 236, 7), (236, 130, 8), (152, 244, 6), (14, 132, 6), (236, 242, 8)):
        gem(x, y, q)
    # Brock: body, legs, then the striped head
    B, G2, L2, Wh, Kk = (70, 72, 84), (120, 124, 136), (168, 172, 182), (250, 248, 240), (20, 18, 26)
    E(118, 206, 146, 222, Kk); E(172, 206, 200, 222, Kk)
    E(108, 150, 206, 218, B); E(110, 148, 200, 208, G2); E(118, 150, 184, 186, L2)
    E(98, 176, 122, 194, G2)
    E(186, 200, 216, 222, Kk); E(128, 206, 158, 224, (34, 32, 44))
    E(172, 134, 186, 150, Kk); E(214, 132, 228, 148, Kk); E(175, 137, 184, 147, Wh); E(217, 135, 226, 145, Wh)
    E(170, 136, 232, 190, Wh); Pg([(178, 168), (226, 166), (214, 200), (200, 204), (188, 198)], Wh); E(186, 180, 218, 206, Wh)
    Pg([(178, 140), (192, 137), (198, 168), (194, 190), (185, 178), (178, 160)], Kk)
    Pg([(212, 136), (225, 140), (225, 158), (218, 177), (210, 189), (206, 168)], Kk)
    E(184, 158, 194, 168, Wh); E(210, 157, 220, 167, Wh); E(187, 160, 194, 168, (40, 20, 10)); E(212, 159, 219, 167, (40, 20, 10)); E(188, 161, 191, 164, Wh); E(213, 160, 216, 163, Wh)
    E(194, 192, 212, 204, (50, 26, 30)); E(197, 193, 204, 197, (150, 110, 110))
    # his lamp
    d.arc([222 * S, 188 * S, 238 * S, 204 * S], 180, 360, fill=(220, 220, 220), width=S * 2)
    d.rectangle([221 * S, 197 * S, 239 * S, 200 * S], fill=(110, 110, 120)); d.rectangle([222 * S, 200 * S, 238 * S, 216 * S], fill=(255, 220, 90))
    E(226, 202, 234, 215, (255, 255, 220)); d.rectangle([220 * S, 216 * S, 240 * S, 220 * S], fill=(110, 110, 120))
    im = im.resize((W, H), Image.LANCZOS)
    big, small = ImageFont.truetype(FONT, 58), ImageFont.truetype(FONT, 13)
    for text, y, f, a, b, e in (('BROCK', 8, big, (255, 246, 170), (240, 120, 0), 7), ):
        m = Image.new('L', (W, H))
        ImageDraw.Draw(m).text((W // 2, y), text, font=f, fill=255, anchor='mt')
        im.paste((24, 10, 30), (0, 0), m.filter(ImageFilter.MaxFilter(e)))
        g = np.linspace(0, 1, 46)[:, None]
        grad = np.zeros((H, W, 3), np.uint8)
        grad[y:y + 46] = (np.array(a) * (1 - g) + np.array(b) * g)[:, None, :]
        im.paste(Image.fromarray(grad), (0, 0), m)
    return rgb332(im)


def save(name, a):
    open(os.path.join(GAME, name), 'wb').write(a.T.tobytes())


def look(a, pal, name):
    rgb = np.array(pal, np.uint8)[a]
    Image.fromarray(rgb).resize((a.shape[1] * 3, a.shape[0] * 3), Image.NEAREST).save(name)


if __name__ == '__main__':
    s, e, t = sheet(), earth(), title()
    save('BROCKART.SL2', s); save('BROCKBG.SL2', e); save('BROCKTTL.SL2', t)
    open(os.path.join(GAME, 'BROCK.PAL'), 'w', newline='').write(palette())
    if '--look' in sys.argv:
        out = sys.argv[sys.argv.index('--look') + 1]
        std = [((c >> 5) * 36, (c >> 2 & 7) * 36, (c & 3) * 85) for c in range(256)]
        look(t, std, os.path.join(out, 'title.png'))
        for n, p in enumerate(PARTS):
            pal = list(std)
            for i, c in enumerate(part_colours(p) + fixed):
                pal[16 + i] = tuple(v * 36 for v in c)
            for b, cs in zip(BLOCKS[1:], CREATURES[1:]):
                for i, c in enumerate(cs):
                    pal[FIRST + 2 + i + b * 16] = tuple(v * 36 for v in c)
            both = e.copy()
            both[24:24 + 96] = np.where(s[:96] > 0, s[:96], both[24:120])
            look(both[:176], pal, os.path.join(out, 'sheet%d.png' % n))
    print(len(fixed), 'fixed colours. Wrote BROCKART.SL2, BROCKBG.SL2, BROCKTTL.SL2 and BROCK.PAL')
