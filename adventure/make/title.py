"""Draws art/title.png from the game's own art. python3 adventure/make/title.py, then rooms.py"""
import os
from PIL import Image, ImageDraw, ImageFont
A = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'art')
g = lambda n: Image.open(os.path.join(A, n + '.png')).convert('RGBA')
im = Image.new('RGBA', (320, 256)); d = ImageDraw.Draw(im)
sky = [(24, 24, 64), (32, 36, 88), (40, 56, 104), (56, 80, 120), (84, 108, 136)]
for y in range(256):                            # night over the wood; the shades run into each other
    for x in range(320):
        k = min(y / 45, 3.99) + (((x & 1) * 2 + (y & 1) * 3) % 4) / 4 - .4
        im.putpixel((x, y), sky[max(0, min(4, int(k)))] + (255,))
for i in range(40): im.putpixel((i * 97 % 320, i * 53 % 110), (248, 240, 208, 255))
d.ellipse((60, 110, 420, 420), (44, 84, 48, 255)); d.ellipse((-120, 150, 220, 420), (60, 108, 52, 255))
def put(n, x, y, flip=0):
    p = g(n); im.alpha_composite(p, (x - p.width // 2, y - p.height))
def cell(n, w, h, i, x, y, z=1):
    p = g(n); p = p.crop((i % (p.width // w) * w, i // (p.width // w) * h, i % (p.width // w) * w + w, i // (p.width // w) * h + h)).resize((w * z, h * z), 0)
    im.alpha_composite(p, (x, y))
for n, x, y in (('pine', 196, 152), ('elm', 300, 150), ('door-shut', 246, 172), ('pine', 24, 168), ('oak', 60, 188), ('cottage', 70, 212), ('poplar', 14, 214), ('beech', 304, 212), ('yellow', 188, 206), ('blue', 238, 214), ('pink', 160, 190)): put(n, x, y)
cell('tansy', 24, 40, 5, 150, 136, 2); cell('huno', 24, 40, 1, 214, 180)
def word(t, y, size, fill):
    f = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf', size); m = Image.new('L', (320, 256)); q = ImageDraw.Draw(m); q.fontmode = '1'
    q.text((160, y), t, 255, f, 'mt')
    for c, dx, dy in (((16, 24, 40, 255), 2, 2), ((16, 24, 40, 255), -1, 0), ((16, 24, 40, 255), 1, 0), ((16, 24, 40, 255), 0, -1), (fill, 0, 0)): im.paste(c, (dx, dy), m)
word('TANSY', 14, 50, (248, 208, 96, 255)); word('The Bell Under the Hill', 66, 20, (248, 240, 208, 255))
im.convert('RGB').save(os.path.join(A, 'title.png'))
