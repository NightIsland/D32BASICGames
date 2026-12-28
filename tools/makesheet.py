#!/usr/bin/env python3
"""Make Talking Android Attack's two pictures from their sources.

    python3 tools/makesheet.py

android/art/sprites.txt  ->  android/ANDROID.SL2    the sprite sheet
drawn below              ->  android/ANDTITLE.SL2   the title picture

An .SL2 file is a PMODE 5 screen: 192 rows of 256 points, a byte each,
RRRGGGBB. Colours 0 and 1 to 8 are left alone: 0 is see-through and D32BASIC
gives 1 to 8 the Dragon's colours.
"""
import os
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GAME = os.path.join(HERE, 'android')

COLOURS = {'.': 0, 'W': 255, 'S': 246, 'H': 100, 'B': 31, 'b': 38, 'G': 182,
           'K': 37, 'd': 48, 'm': 49, 'l': 50, 'e': 51, '1': 52, '2': 53,
           '3': 54, 'Y': 252, 'y': 208, 'R': 224, 'O': 236}

# Tiles, 8x8, on the sheet's bottom row. A tile's colours are one block of 16:
# the wall block and the door that shuts behind you use 17 dark to 20 bright,
# the unit of energy and the piece of the time bar 244 (gold) to 255 (white).
TILES = [
    ["33333331", "32222221", "32444421", "32422421",
     "32422421", "32444421", "32222221", "11111111"],
    ["44444444", "41111114", "41444414", "41444414",
     "41444414", "41444414", "41111114", "44444444"],
    ["0004CC00", "004CC000", "04CC0000", "4CFFCC00",
     "004CC000", "04CC0000", "04C00000", "04000000"],
    ["00000000", "CCCCCCC0", "FFFFFFC0", "CCCCCCC0",
     "CCCCCCC0", "44444440", "00000000", "00000000"],
]
TILE_BLOCK = [16, 16, 240, 240]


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
    for n, rows in pics.items():
        assert len(rows) == 16 and all(len(r) == 16 for r in rows), \
            'sprite %d is not 16x16: %s' % (n, [len(r) for r in rows])
        for y, row in enumerate(rows):
            for x, c in enumerate(row):
                out[(n // 16 * 16 + y) * 256 + n % 16 * 16 + x] = COLOURS[c]
    for t, rows in enumerate(TILES):
        for y, row in enumerate(rows):
            for x, c in enumerate(row):
                out[(184 + y) * 256 + t * 8 + x] = TILE_BLOCK[t] + int(c, 16) if c != '0' else 0
    return bytes(out)


def rgb332(im):
    """Reduce a picture to RRRGGGBB with ordered dither, avoiding 0 to 8."""
    bayer = [0, 8, 2, 10, 12, 4, 14, 6, 3, 11, 1, 9, 15, 7, 13, 5]
    out = bytearray()
    for i, (r, g, b) in enumerate(zip(*[iter(im.convert("RGB").tobytes())] * 3)):
        d = (bayer[(i // 256 % 4) * 4 + i % 4] + .5) / 16
        r = min(7, int(r / 255 * 7 + d))
        g = min(7, int(g / 255 * 7 + d))
        b = min(3, int(b / 255 * 3 + d))
        c = r << 5 | g << 2 | b
        out.append(c if c > 8 or c == 0 else (0 if c < 4 else 9))
    return bytes(out)


def title():
    W, H, S = 256, 192, 4
    im = Image.new('RGB', (W * S, H * S))
    d = ImageDraw.Draw(im)
    for y in range(H * S):                      # a night sky, red at the horizon
        t = y / (H * S)
        d.line([(0, y), (W * S, y)], fill=(int(20 + 150 * t ** 2), int(12 * t), int(50 + 50 * t)))
    hy = 132 * S                                # the floor, in perspective
    d.rectangle([0, hy, W * S, H * S], fill=(24, 0, 48))
    for i in range(-16, 17):
        d.line([(W * S // 2 + i * 14 * S, hy), (W * S // 2 + i * 70 * S, H * S)], fill=(160, 0, 160), width=3)
    y, step = hy, 3 * S
    while y < H * S:
        d.line([(0, y), (W * S, y)], fill=(200, 0, 180), width=3)
        y += step
        step = int(step * 1.45)

    def box(a, b, c, e, f, o=(16, 16, 32)):
        d.rounded_rectangle([a * S, b * S, c * S, e * S], 3 * S, fill=f, outline=o, width=S)

    def android(cx, top, k, hot):
        light, mid, dark = (190, 200, 220), (120, 130, 160), (60, 66, 100)
        def b(x0, y0, x1, y1, f):
            box(cx + x0 * k, top + y0 * k, cx + x1 * k, top + y1 * k, f)
        b(-3, -12, 3, 2, mid)
        d.ellipse([(cx - 4 * k) * S, (top - 18 * k) * S, (cx + 4 * k) * S, (top - 10 * k) * S], fill=hot)
        b(-40, 58, -28, 100, dark); b(28, 58, 40, 100, dark)
        b(-28, 52, 28, 110, mid); b(-22, 60, 22, 78, dark)
        for i in range(4):
            b(-18 + i * 10, 64, -12 + i * 10, 72, hot if i % 2 else (250, 220, 60))
        b(-34, 0, 34, 50, light); b(-29, 8, 29, 30, dark)
        for s in (-1, 1):
            d.ellipse([(cx + (s * 15 - 8) * k) * S, (top + 11 * k) * S, (cx + (s * 15 + 8) * k) * S, (top + 27 * k) * S], fill=hot)
            d.ellipse([(cx + (s * 15 - 3) * k) * S, (top + 15 * k) * S, (cx + (s * 15 + 3) * k) * S, (top + 21 * k) * S], fill=(255, 255, 220))
        for i in range(6):
            b(-20 + i * 7, 36, -15 + i * 7, 44, dark)

    android(44, 92, .62, (255, 40, 30))
    android(212, 92, .62, (255, 40, 30))
    android(128, 84, .95, (255, 60, 30))
    im = im.resize((W, H), Image.LANCZOS)

    font = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 34)
    small = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 15)
    d = ImageDraw.Draw(im)
    for text, y, f, top, bot in (('TALKING', 3, small, (255, 255, 255), (120, 220, 255)),
                                 ('ANDROID', 17, font, (255, 250, 120), (255, 60, 0)),
                                 ('ATTACK', 48, font, (255, 250, 120), (255, 60, 0))):
        l, t, r, b = d.textbbox((0, 0), text, font=f)
        x = (W - (r - l)) // 2 - l
        mask = Image.new('L', (W, H))
        ImageDraw.Draw(mask).text((x, y), text, font=f, fill=255)
        edge = mask.filter(ImageFilter.MaxFilter(5))
        im.paste((16, 0, 40), (0, 0), edge)
        grad = Image.new('RGB', (W, H))
        g = ImageDraw.Draw(grad)
        for yy in range(y + t, y + b + 1):
            k = (yy - y - t) / max(1, b - t)
            g.line([(0, yy), (W, yy)], fill=tuple(int(p + (q - p) * k) for p, q in zip(top, bot)))
        im.paste(grad, (0, 0), mask)
    return rgb332(im)


if __name__ == '__main__':
    open(os.path.join(GAME, 'ANDROID.SL2'), 'wb').write(sheet())
    open(os.path.join(GAME, 'ANDTITLE.SL2'), 'wb').write(title())
    print('wrote ANDROID.SL2 and ANDTITLE.SL2')
