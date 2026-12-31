#!/usr/bin/env python3
"""Draw Lantern's pictures: python3 lightship/make/art.py

LANMOTH.SL2   PMODE 6: 80 cells of 32x32. 0-31 small moth, wings open, 32 ways round;
              32-63 the same, wings half shut; 64-79 a lost boat, 16 ways round
LANQUEEN.SL2  PMODE 6: 40 cells of 32x32: 0-31 the dusk moth, 32 its eyes, 33-38 a burst;
              below them 24 cells of 40x40: the queen, 24 ways round
LANSPR.SL2    PMODE 5: sprite pictures, 16 to a row
LANTITLE.SL2  PMODE 6: the title
Way 0 points up, and the rest go round clockwise. Colour 0 is see-through; 1 to 8 are not used.
"""
import math, os, random
from PIL import Image, ImageDraw, ImageFilter, ImageFont
OUT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
Z = 12      # drawn this many times too big, then made smaller


def colour(r, g, b):
    c = (min(7, round(r / 36.4)) << 5) | (min(7, round(g / 36.4)) << 2) | min(3, round(b / 85))
    return {0: 32, 1: 9, 2: 9, 3: 11, 4: 40, 5: 41, 6: 42, 7: 47, 8: 12}.get(c, c)


def shrink(im, n):
    """n x n colour numbers from a big RGBA picture."""
    s = im.resize((n, n), Image.LANCZOS)
    return [[0 if s.getpixel((x, y))[3] < 120 else colour(*s.getpixel((x, y))[:3]) for x in range(n)] for y in range(n)]


def turned(draw, n, ways, w, light=.28):
    """One figure, w steps of a full turn/ways clockwise, lit from the top left of the SCREEN."""
    im = Image.new('RGBA', (n * Z, n * Z))
    draw(ImageDraw.Draw(im), n * Z / 2, Z)
    im = im.rotate(-360 * w / ways, Image.BICUBIC)
    a = im.getchannel('A')
    soft = a.filter(ImageFilter.GaussianBlur(Z * 1.6))
    px, sp = im.load(), soft.load()
    for y in range(0, n * Z):
        for x in range(0, n * Z):
            r, g, b, al = px[x, y]
            if al:
                q = sp[min(n * Z - 1, x + Z * 2), min(n * Z - 1, y + Z * 2)] - sp[max(0, x - Z * 2), max(0, y - Z * 2)]
                f = 1 + light * q / 90
                px[x, y] = tuple(int(max(0, min(255, v * f))) for v in (r, g, b)) + (al,)
    return shrink(im, n)


def mirror(d, c, pts, fill):
    for s in (-1, 1):
        d.polygon([(c + s * x * Z, c + y * Z) for x, y in pts], fill=fill)


def oval(d, c, x, y, rx, ry, fill):
    d.ellipse([c + (x - rx) * Z, c + (y - ry) * Z, c + (x + rx) * Z, c + (y + ry) * Z], fill=fill)


def moth(wing, dark, body, eye, open_, size=1.0):
    def draw(d, c, z):
        k = size
        w = open_ * k
        mirror(d, c, [(1 * k, -4 * k), (8 * w, -10 * k), (14 * w, -8 * k), (12 * w, 0), (6 * w, 3 * k), (1 * k, 2 * k)], wing)
        mirror(d, c, [(1 * k, 0), (8 * w, 3 * k), (9 * w, 9 * k), (5 * w, 12 * k), (1 * k, 6 * k)], dark)
        mirror(d, c, [(3 * w, -4 * k), (8 * w, -8 * k), (11 * w, -6 * k), (7 * w, -2 * k)], dark)
        for s in (-1, 1):
            oval(d, c, s * 9 * w, -5 * k, 1.8 * k, 1.8 * k, eye)
            d.line([c + s * z * k, c - 8 * z * k, c + s * 4 * z * k, c - 13 * z * k], fill=body, width=int(z * 1.1))
        oval(d, c, 0, 1 * k, 2.3 * k, 9 * k, body)
        oval(d, c, 0, -7 * k, 2.6 * k, 2.6 * k, dark)
        for s in (-1, 1):
            oval(d, c, s * 1.5 * k, -8 * k, .9 * k, .9 * k, eye)
    return draw


def boat(d, c, z):
    d.polygon([(c + x * z, c + y * z) for x, y in [(0, -11), (4, -5), (4.6, 5), (3, 9), (-3, 9), (-4.6, 5), (-4, -5)]], fill=(150, 90, 40, 255))
    d.polygon([(c + x * z, c + y * z) for x, y in [(0, -7), (2.4, -3), (2.7, 4), (-2.7, 4), (-2.4, -3)]], fill=(80, 45, 20, 255))
    d.polygon([(c + x * z, c + y * z) for x, y in [(-8, -2), (8, -2), (6, 1.5), (-6, 1.5)]], fill=(225, 225, 205, 255))
    oval(d, c, 0, 6, 1.7, 1.7, (90, 240, 200, 255))


def ship(lit):
    """The lightship from above: a round brass gallery, a glass lamp, a keel and two paddle boxes."""
    def draw(d, c, z):
        brass, deep, steel = (215, 150, 50, 255), (130, 75, 25, 255), (120, 135, 150, 255)
        d.polygon([(c + x * z, c + y * z) for x, y in [(0, -15.5), (3.5, -8), (3.5, 12), (0, 15), (-3.5, 12), (-3.5, -8)]], fill=steel)
        for s in (-1, 1):
            d.rounded_rectangle([c + min(s * 9, s * 14) * z, c - 5 * z, c + max(s * 9, s * 14) * z, c + 8 * z], 2 * z, fill=deep)
            for y in (-3, 0, 3, 6):
                d.line([c + s * 9.5 * z, c + y * z, c + s * 13.5 * z, c + y * z], fill=brass, width=int(z))
        oval(d, c, 0, 1, 10, 10, brass)
        oval(d, c, 0, 1, 7.6, 7.6, deep)
        for k in range(8):
            a = k * math.pi / 4
            d.line([c, c + z, c + 9 * z * math.sin(a), c + z - 9 * z * math.cos(a)], fill=brass, width=int(z * .9))
        oval(d, c, 0, 1, 4.8, 4.8, (255, 245, 170, 255) if lit else (90, 170, 190, 255))
        oval(d, c, -1.2, -.4, 1.8, 1.8, (255, 255, 255, 255) if lit else (190, 230, 240, 255))
    return draw


class Sheet:
    def __init__(self, w, h):
        self.w, self.h, self.p = w, h, bytearray(w * h)

    def put(self, g, x, y):
        for j, row in enumerate(g):
            for i, c in enumerate(row):
                self.p[(y + j) * self.w + x + i] = c

    def save(self, name):
        if self.w == 256:
            data = bytes(self.p)
        else:       # PMODE 6 pictures are kept column by column
            data = bytes(self.p[y * self.w + x] for x in range(self.w) for y in range(self.h))
        open(os.path.join(OUT, name), 'wb').write(data)
        full = Image.new('RGB', (self.w, self.h))
        full.putdata([((c >> 5) * 255 // 7, (c >> 2 & 7) * 255 // 7, (c & 3) * 85) for c in self.p])
        os.makedirs(os.path.join(OUT, 'build'), exist_ok=True)
        full.save(os.path.join(OUT, 'build', name.replace('.SL2', '.png')))


def burst(n):
    r = random.Random(n)
    im = Image.new('RGBA', (32 * Z, 32 * Z))
    d = ImageDraw.Draw(im)
    cols = [(255, 255, 230, 255), (255, 220, 90, 255), (240, 130, 40, 255), (150, 60, 40, 255)]
    for k in range(26 - n * 2):
        a, q = r.random() * 6.283, (2 + n * 2.3) * (.4 + .6 * r.random())
        s = max(.6, 3.6 - n * .5)
        oval(d, 16 * Z, q * math.sin(a), q * math.cos(a), s, s, cols[min(3, max(0, n // 2 + r.randint(0, 1)))])
    return shrink(im, 32)


def small(fn):
    im = Image.new('RGBA', (16 * Z, 16 * Z))
    fn(ImageDraw.Draw(im), 8 * Z)
    return shrink(im, 16)


def dots(pts):
    g = [[0] * 16 for _ in range(16)]
    for x, y, c in pts:
        g[y][x] = c
    return g


def main():
    a = Sheet(320, 256)
    for op, base in ((1.0, 0), (.68, 32)):
        f = moth((165, 150, 120, 255), (110, 90, 70, 255), (200, 185, 160, 255), (255, 200, 60, 255), op)
        for w in range(32):
            c = base + w
            a.put(turned(f, 32, 32, w), c % 10 * 32, c // 10 * 32)
    for w in range(16):
        a.put(turned(boat, 32, 16, w), (64 + w) % 10 * 32, (64 + w) // 10 * 32)
    a.save('LANMOTH.SL2')
    b = Sheet(320, 256)
    f = moth((90, 60, 150, 255), (60, 40, 105, 255), (150, 110, 200, 255), (255, 70, 90, 255), 1.0)
    for w in range(32):
        b.put(turned(f, 32, 32, w), w % 10 * 32, w // 10 * 32)
    b.put(small_eyes(), 2 * 32, 96)
    for n in range(6):
        b.put(burst(n), (33 + n) % 10 * 32, 96)
    q = moth((190, 60, 50, 255), (120, 30, 60, 255), (235, 190, 120, 255), (120, 250, 150, 255), 1.0, 1.36)
    for w in range(24):
        b.put(turned(q, 40, 24, w), w % 8 * 40, 128 + w // 8 * 40)
    b.save('LANQUEEN.SL2')
    s = Sheet(256, 192)
    for n, lit in ((0, 0), (4, 1)):
        g = turned(ship(lit), 32, 1, 0)
        for k in range(4):
            s.put([r[k % 2 * 16:k % 2 * 16 + 16] for r in g[k // 2 * 16:k // 2 * 16 + 16]], (n + k) * 16, 0)
    flame = lambda n: small(lambda d, c: (oval(d, c, 0, -2 + n, 2.6, 5 + n, (255, 140, 40, 255)), oval(d, c, 0, -4, 1.4, 3 + n, (255, 245, 180, 255))))
    pics = [flame(0), flame(2),
            dots([(8, 8, 255), (7, 8, 146), (9, 8, 146), (8, 7, 146), (8, 9, 146)]), dots([(8, 8, 146)]), dots([(8, 8, 119)]),
            small(lambda d, c: (oval(d, c, 0, 0, 3.2, 3.2, (255, 170, 40, 255)), oval(d, c, 0, 0, 1.7, 1.7, (255, 255, 220, 255)))),
            small(lambda d, c: (oval(d, c, 0, 0, 3, 3, (190, 80, 220, 255)), oval(d, c, 0, 0, 1.4, 1.4, (255, 200, 255, 255)))),
            small(lambda d, c: d.polygon([(c, c - 5 * Z), (c + 4 * Z, c), (c, c + 5 * Z), (c - 4 * Z, c)], fill=(90, 240, 200, 255))),
            small(lambda d, c: oval(d, c, 0, 0, 1.8, 1.8, (230, 60, 60, 255))),
            dots([(8, 8, 252), (7, 8, 208), (8, 7, 208), (9, 8, 208), (8, 9, 208)])]
    for n, g in enumerate(pics):
        s.put(g, (8 + n) % 16 * 16, (8 + n) // 16 * 16)
    s.save('LANSPR.SL2')
    title()


def small_eyes():
    g = [[0] * 32 for _ in range(32)]
    for x in (12, 19):
        for y, x2, c in ((15, 0, 224), (15, 1, 224), (16, 0, 224), (16, 1, 160)):
            g[y][x + x2] = c
    return g


def title():
    W, H, k = 320, 256, 4
    im = Image.new('RGB', (W * k, H * k))
    d = ImageDraw.Draw(im)
    r = random.Random(7)
    for _ in range(150):
        x, y, v = r.randrange(W), r.randrange(H), r.choice((90, 140, 220))
        d.rectangle([x * k, y * k, x * k + k - 1, y * k + k - 1], fill=(v, v, min(255, v + 30)))
    glow = Image.new('RGB', im.size)
    g = ImageDraw.Draw(glow)
    for i, c in enumerate(((46, 30, 0), (95, 62, 10), (160, 115, 30))):
        w = 70 - i * 22
        g.polygon([(160 * k, 172 * k), ((160 - w) * k, 70 * k), ((160 + w) * k, 70 * k)], fill=c)
    im = Image.composite(glow, im, glow.convert('L').point(lambda v: 255 if v else 0))
    d = ImageDraw.Draw(im)
    font = ImageFont.truetype(next(p for p in FONTS if os.path.exists(p)), 50 * k)
    t = 'LANTERN'
    x = (W * k - d.textlength(t, font=font)) / 2
    d.text((x + 3 * k, 11 * k), t, font=font, fill=(110, 55, 20))
    d.text((x, 8 * k), t, font=font, fill=(255, 215, 90))
    small_ = im.resize((W, H), Image.LANCZOS)
    s = Sheet(W, H)
    s.p = bytearray(colour(*p) if sum(p) > 50 else 0 for p in
                    (small_.getpixel((x, y)) for y in range(H) for x in range(W)))

    def big(f, n, x, y, w, ways=32):
        z = turned(f, n, ways, w)
        for j in range(n):
            for i in range(n):
                if z[j][i]:
                    s.p[(y + j) * W + x + i] = z[j][i]
    big(ship(1), 32, 144, 158, 0)
    big(moth((165, 150, 120, 255), (110, 90, 70, 255), (200, 185, 160, 255), (255, 200, 60, 255), 1), 32, 66, 104, 7)
    big(moth((165, 150, 120, 255), (110, 90, 70, 255), (200, 185, 160, 255), (255, 200, 60, 255), .68), 32, 226, 92, 21)
    big(moth((90, 60, 150, 255), (60, 40, 105, 255), (150, 110, 200, 255), (255, 70, 90, 255), 1), 32, 250, 140, 26)
    big(boat, 32, 40, 150, 3, 16)
    s.save('LANTITLE.SL2')


FONTS = ['/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf', '/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf',
         '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf']
if __name__ == '__main__':
    main()
