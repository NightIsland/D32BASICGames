#!/usr/bin/env python3
"""Make Cinder's two pictures from their sources.

    python3 maze/make/art.py

maze/art/sprites.txt  ->  maze/CINDER.SL2     the sprites and tiles
drawn below           ->  maze/CINTITLE.SL2   the title picture

An .SL2 file is a PMODE 5 screen: 192 rows of 256 points, a byte each,
RRRGGGBB. Colours 0 and 1 to 8 are left alone: 0 is see-through and D32BASIC
gives 1 to 8 the Dragon's colours.
"""
import math, os, random, re
from PIL import Image, ImageDraw, ImageFilter, ImageFont

GAME = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# Letters in sprites.txt. 33 to 38 have their real colours set by ZXPALETTE in
# the game: 33 to 36 are the dragon, 37 and 38 a frightened knight.
COLOURS = {'.': 0, 'd': 33, 'g': 34, 'G': 35, 'y': 36, 'b': 37, 'B': 38,
           'w': 255, 'k': 32, 'h': 246, 'o': 168, 'O': 236,
           'M': 109, 'm': 219, 's': 255, 'W': 255, 'R': 224, 'r': 128,
           'Y': 252, 'j': 208, 'P': 0, 'p': 0, 'c': 159, 'C': 27, 'v': 195,
           'n': 140, 'N': 213, 'L': 28, 'l': 16, 'T': 182, 't': 73, 'K': 32,
           'u': 43, 'U': 55}
# The knights are drawn once, in these colours of block 4 (64 to 79). Rush shows them as they are.
# The game moves Vesper's on by 2 blocks of 16, Basil's by 4 and Plod's by 6, to 96, 128 and 160 and on, and
# ZXPALETTE has put the colours of each in the same places there. These seven places in the four
# blocks are free: nothing else in the game uses them, and the title keeps off them.
KNIGHT = {'p': 66, 'P': 67, 'M': 70, 'm': 71, 'k': 74, 's': 75, 'W': 75, 'Y': 79, '.': 0}
TAKEN = {block * 16 + c % 16 for block in (4, 6, 8, 10) for c in KNIGHT.values() if c}

FONT = {'0': ('###', '#.#', '#.#', '#.#', '###'), '1': ('.#.', '##.', '.#.', '.#.', '###'),
        '2': ('###', '..#', '###', '#..', '###'), '3': ('###', '..#', '.##', '..#', '###'),
        '4': ('#.#', '#.#', '###', '..#', '..#'), '5': ('###', '#..', '###', '..#', '###'),
        '6': ('###', '#..', '###', '#.#', '###'), '7': ('###', '..#', '.#.', '.#.', '.#.'),
        '8': ('###', '#.#', '###', '#.#', '###')}
POINTS = [200, 400, 800, 1600, 100, 300, 500, 700, 1000, 2000, 3000, 5000]

# Tiles 1 to 4: a coin, a pepper, the portcullis, a life. Each has colours from
# one block of 16: 240 for gold, 224 for reds, 16 for walls, 32 for the dragon.
TILES = [
    (240, ["00000000", "00000000", "000CC000", "00CFFC00", "00CCC400", "000C4000", "00000000", "00000000"]),
    (224, ["01100000", "00110000", "00333000", "03C33300", "03C33330", "00333330", "00003333", "00000330"]),
    (16, ["00000000", "00000000", "00000000", "00000000", "77777777", "06700670", "06700670", "06700670"]),
    (32, ["01000010", "01222210", "12222221", "12F22F21", "12222221", "02244220", "01244210", "00111100"]),
]


def points(n):
    """A number in letters 3 points wide, white with a dark edge, as a 16x16 picture."""
    s = str(n)
    g = [[0] * 16 for _ in range(16)]
    x0 = (17 - 4 * len(s)) // 2
    for i, c in enumerate(s):
        for y, row in enumerate(FONT[c]):
            for x, p in enumerate(row):
                if p == '#':
                    g[5 + y][x0 + i * 4 + x] = 252 if n in POINTS[4:] else 159
    return g


def wall(mask):
    """A wall tile. Bits 1, 2, 4 and 8 of mask say which quarters are stone:
    top left, top right, bottom left, bottom right. The game works out the mask."""
    def solid(x, y):
        x, y = min(7, max(0, x)), min(7, max(0, y))
        return mask >> ((x > 3) + 2 * (y > 3)) & 1
    g = [[0] * 8 for _ in range(8)]
    for y in range(8):
        for x in range(8):
            if not solid(x, y):
                if solid(x - 1, y) or solid(x, y - 1) or solid(x - 1, y - 1):
                    g[y][x] = 17                                  # the shadow it throws
                continue
            up, left = not solid(x, y - 1), not solid(x - 1, y)
            down, right = not solid(x, y + 1), not solid(x + 1, y)
            c = 19
            if y == 7 or x == (7 if y < 4 else 3):
                c = 18                                            # mortar between the stones
            if down or right or not solid(x + 1, y + 1):
                c = 18
            if up or left:
                c = 21 if not (down or right) else 20
            elif not solid(x - 1, y - 1):
                c = 20
            g[y][x] = c
            if (up or down) and (left or right):
                g[y][x] = 18                                      # round the corner off
    return g


def sheet():
    out = bytearray(256 * 192)
    pics, n = {}, None
    for line in open(os.path.join(GAME, 'art', 'sprites.txt')):
        line = line.rstrip('\n')
        if line.startswith('='):
            n = int(line.split()[1])
            pics[n] = []
        elif line and not line.startswith('#'):
            pics[n].append(line)

    def put(n, g):
        assert len(g) == 16 and all(len(r) == 16 for r in g), \
            'picture %d is not 16x16: %s' % (n, [len(r) for r in g])
        for y, row in enumerate(g):
            for x, c in enumerate(row):
                out[(n // 16 * 16 + y) * 256 + n % 16 * 16 + x] = c

    for n, rows in pics.items():
        if n < 100:
            put(n, [[COLOURS[c] for c in r] for r in rows])
            continue
        empty = ['.' * 16] * 12                         # a knight has 4 empty rows on top, a crest 12 below
        if n < 110:                                     # 100 to 105: a knight, pictures 16 to 21
            put(n - 84, [[KNIGHT[c] for c in r] for r in empty[:4] + rows])
        else:                                           # 110 to 123: the crests, 22 to 29: side, front for each
            put(22 + n % 10 * 2 + (n >= 120), [[KNIGHT[c] for c in r] for r in rows + empty])
    for i, p in enumerate(POINTS):
        put(48 + i, points(p))

    def tile(x0, y0, g):
        for y, row in enumerate(g):
            for x, c in enumerate(row):
                out[(y0 + y) * 256 + x0 + x] = c
    for t, (block, rows) in enumerate(TILES):
        tile(t * 8 + 8, 184, [[block + int(c, 16) if c != '0' else 0 for c in r] for r in rows])
    for m in range(16):
        tile(m * 8, 176, wall(m))
    return bytes(out)


def rgb332(im):
    """Reduce a picture to RRRGGGBB with ordered dither, avoiding 0 to 8."""
    bayer = [0, 8, 2, 10, 12, 4, 14, 6, 3, 11, 1, 9, 15, 7, 13, 5]
    out = bytearray()
    for i, (r, g, b) in enumerate(zip(*[iter(im.convert('RGB').tobytes())] * 3)):
        d = (bayer[(i // 256 % 4) * 4 + i % 4] + .5) / 16
        c = min(7, int(r / 255 * 7 + d)) << 5 | min(7, int(g / 255 * 7 + d)) << 2 | min(3, int(b / 255 * 3 + d))
        out.append(c if c > 8 or c == 0 else (0 if c < 4 else 9))
    # 11 is for the words, and the knights' colours are changed by the game: take the colour next to them
    return bytes(10 if c == 11 else c - 1 if c - 1 not in TAKEN and c in TAKEN else c + 1 if c in TAKEN else c for c in out)


def title():
    W, H, S = 256, 192, 4
    im = Image.new('RGB', (W * S, H * S))
    d = ImageDraw.Draw(im)
    rnd = random.Random(7)
    for y in range(H * S):                                  # dusk
        t = y / (H * S)
        d.line([(0, y), (W * S, y)], fill=(int(24 + 190 * t ** 1.6), int(12 + 70 * t ** 2), int(70 + 20 * t)))

    def box(a, b, c, e, f):
        d.rectangle([a * S, b * S, c * S - 1, e * S - 1], fill=f)

    def oval(x, y, rx, ry, f, o=None, w=1):
        d.ellipse([(x - rx) * S, (y - ry) * S, (x + rx) * S, (y + ry) * S], fill=f, outline=o, width=int(w * S))

    def poly(p, f, o=None):
        q = [(x * S, y * S) for x, y in p]
        d.polygon(q, fill=f)
        if o:
            d.line(q + q[:1], fill=o, width=S, joint='curve')
    for _ in range(60):
        x, y = rnd.randrange(W), rnd.randrange(70)
        box(x, y, x + 1, y + 1, (230, 230, 255))
    stone = (44, 26, 66)                                    # the castle behind
    box(0, 112, 256, 192, stone)
    for x in range(0, 256, 12):
        box(x, 106, x + 7, 113, stone)
    for x, top, w in ((6, 62, 34), (216, 62, 34), (46, 84, 24), (186, 84, 24)):
        box(x, top, x + w, 192, stone)
        for i in range(0, w, 8):
            box(x + i, top - 5, x + i + 5, top + 1, stone)
        box(x + w // 2 - 2, top + 12, x + w // 2 + 3, top + 22, (255, 200, 70))
    line, dark, mid, light = (14, 40, 26), (24, 104, 50), (52, 168, 74), (130, 226, 110)
    for s in (-1, 1):                                       # wings
        def X(x): return 128 + s * x
        poly([(X(20), 118), (X(46), 74), (X(88), 84), (X(80), 98), (X(84), 118), (X(66), 114), (X(58), 130),
              (X(44), 122), (X(30), 136)], (206, 84, 40), (96, 28, 20))
        for tip in ((80, 98), (66, 114), (44, 122)):
            d.line([(X(46) * S, 76 * S), (X(tip[0]) * S, tip[1] * S)], fill=(140, 44, 26), width=S)
    oval(128, 142, 34, 34, mid, line, 1.5)                  # body, belly
    oval(128, 148, 22, 27, (250, 226, 130))
    for i in range(5):
        d.arc([108 * S, (112 + i * 9) * S, 148 * S, (130 + i * 9) * S], 25, 155, fill=(206, 164, 70), width=S)
    for s in (-1, 1):
        def X(x): return 128 + s * x
        poly([(X(16), 82), (X(30), 60), (X(26), 88)], (250, 236, 190), (120, 90, 50))    # horns
        oval(X(30), 150, 9, 6, light, line)                 # arms
    oval(128, 98, 33, 25, mid, line, 1.5)                   # head
    oval(128, 90, 25, 14, light)
    oval(128, 109, 24, 14, light, line)
    for s in (-1, 1):
        def X(x): return 128 + s * x
        oval(X(14), 90, 9, 10, (255, 255, 255), line)
        oval(X(12), 92, 5, 7, (10, 10, 20))
        oval(X(10), 89, 2, 2, (255, 255, 255))
        oval(X(7), 106, 2, 2, line)
    d.arc([112 * S, 102 * S, 144 * S, 118 * S], 20, 160, fill=line, width=int(1.5 * S))
    poly([(118, 116), (121, 116), (119.5, 120)], (255, 255, 255))
    poly([(135, 116), (138, 116), (136.5, 120)], (255, 255, 255))
    for i in range(900):                                    # the hoard
        a = rnd.uniform(-1, 1)
        x = 128 + a * 122
        top = 156 + 26 * a * a
        y = top + (192 - top) * (i / 900) + rnd.uniform(-1, 3)
        c = rnd.choice([(255, 214, 50), (246, 186, 30), (255, 236, 120)])
        oval(x, y, 4.2, 2.6, c, (150, 90, 10), .7)
    for x, y, c in ((70, 173, (230, 30, 60)), (182, 170, (60, 160, 255)), (150, 181, (60, 220, 120)), (98, 184, (220, 90, 255))):
        poly([(x - 5, y), (x - 2, y - 4), (x + 3, y - 4), (x + 6, y), (x, y + 7)], c, (255, 255, 255))
    im = im.resize((W, H), Image.LANCZOS)

    font = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf', 46)
    d = ImageDraw.Draw(im)
    l, t, r, b = d.textbbox((0, 0), 'CINDER', font=font)
    x, y = (W - (r - l)) // 2 - l, 6 - t
    mask = Image.new('L', (W, H))
    ImageDraw.Draw(mask).text((x, y), 'CINDER', font=font, fill=255)
    im.paste((40, 0, 16), (0, 0), mask.filter(ImageFilter.MaxFilter(5)))
    grad = Image.new('RGB', (W, H))
    g = ImageDraw.Draw(grad)
    for yy in range(H):
        k = max(0, min(1, (yy - 6) / 34))
        g.line([(0, yy), (W, yy)], fill=(255, int(244 - 190 * k), int(130 * (1 - k))))
    im.paste(grad, (0, 0), mask)
    return rgb332(im)


if __name__ == '__main__':
    open(os.path.join(GAME, 'CINDER.SL2'), 'wb').write(sheet())
    open(os.path.join(GAME, 'CINTITLE.SL2'), 'wb').write(title())
    print('wrote CINDER.SL2 and CINTITLE.SL2')
