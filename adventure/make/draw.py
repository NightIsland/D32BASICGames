#!/usr/bin/env python3
"""Draw what no pack had: the outside of the cottage, the creatures, lamps, the bell and some things to carry.

    python3 adventure/make/draw.py

Each is drawn eight times too big, and made smaller, which smooths its edges.
"""
import os, random
import numpy as np
from PIL import Image, ImageDraw

ART = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'art')
K = 8


def finish(im, name):
    w, h = im.width // K, im.height // K
    a = np.array(im.convert('RGBa').resize((w, h), Image.BOX).convert('RGBA'))
    a[..., 3] = np.where(a[..., 3] > 110, 255, 0)
    a[a[..., 3] == 0] = 0
    Image.fromarray(a).save(os.path.join(ART, name + '.png'))


def cottage():
    """A box 2 across for 1 down, its long side facing down and left, with a thatched roof."""
    W, H = 112, 110
    im = Image.new('RGBA', (W * K, H * K)); d = ImageDraw.Draw(im)
    rnd = random.Random(4)
    P = lambda *p: [(x * K, y * K) for x, y in p]
    # corners on the ground: left A, front B, right C
    A, B, C = (10, 80), (64, 107), (102, 88)
    up = 34
    at = lambda p, q, t, h: (p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t - h)
    d.polygon(P(A, B, (B[0], B[1] - up), (A[0], A[1] - up)), fill=(238, 220, 178))
    top = at(B, C, .5, up + 28)
    d.polygon(P(B, C, (C[0], C[1] - up), top, (B[0], B[1] - up)), fill=(196, 170, 126))
    beam, dark = (112, 68, 34), (84, 50, 26)
    def line(p, q, c, w=3): d.line(P(p, q), fill=c, width=w * K)
    for t in (0, .3, .62, 1): line(at(A, B, t, 0), at(A, B, t, up), beam)
    line(at(A, B, 0, 16), at(A, B, .3, 16), beam, 2); line(at(A, B, .62, 16), at(A, B, 1, 16), beam, 2)
    for t in (0, .5, 1): line(at(B, C, t, 0), at(B, C, t, up + (20 if t == .5 else 0)), dark)
    line(at(B, C, 0, 18), at(B, C, 1, 18), dark, 2); line(at(B, C, 0, up), at(B, C, 1, up), dark, 2)
    # stones along the foot
    for p, q, c in ((A, B, (150, 146, 140)), (B, C, (116, 112, 110))):
        d.polygon(P(at(p, q, 0, 0), at(p, q, 1, 0), at(p, q, 1, 4), at(p, q, 0, 4)), fill=c)
    # the door, and windows with a light in them
    def quad(p, q, t0, t1, h0, h1, c): d.polygon(P(at(p, q, t0, h0), at(p, q, t1, h0), at(p, q, t1, h1), at(p, q, t0, h1)), fill=c)
    quad(A, B, .34, .58, 0, 30, (70, 40, 20)); quad(A, B, .37, .555, 0, 28, (150, 82, 40))
    for t in (.43, .49): line(at(A, B, t, 1), at(A, B, t, 27), (118, 62, 30), 1)
    x, y = at(A, B, .53, 13); d.ellipse([(x - 1) * K, (y - 1) * K, (x + 1) * K, (y + 1) * K], fill=(250, 210, 90))
    for a, b in ((.08, .22), (.72, .9)):
        quad(A, B, a, b, 12, 24, beam); quad(A, B, a + .02, b - .02, 13.5, 22.5, (255, 224, 120))
        m = (a + b) / 2; line(at(A, B, m, 13), at(A, B, m, 23), beam, 1)
    quad(B, C, .16, .38, 20, 30, dark); quad(B, C, .19, .35, 21.5, 28.5, (232, 190, 92))
    # thatch: the side you see, hanging over the wall
    a0, b0 = at(A, B, -.07, up - 6), at(A, B, 1.06, up - 6)
    r1 = (top[0] + 2, top[1] - 5); r0 = (r1[0] - (b0[0] - a0[0]), r1[1] - (b0[1] - a0[1]))
    d.polygon(P(a0, b0, r1, r0), fill=(204, 158, 70))
    n = 9
    for i in range(n):
        for j in range(60):
            t = j / 59 + rnd.uniform(-.01, .01); f = (i + rnd.random()) / n
            p = lambda f_: (a0[0] + (b0[0] - a0[0]) * t + (r0[0] - a0[0]) * f_, a0[1] + (b0[1] - a0[1]) * t + (r0[1] - a0[1]) * f_)
            if 0 <= t <= 1: d.line(P(p(f), p(min(1, f + .13))), fill=rnd.choice([(226, 184, 96), (178, 130, 52), (238, 200, 116), (190, 142, 60)]), width=K)
    d.line(P(a0, b0), fill=(140, 96, 36), width=2 * K)
    d.line(P(r0, r1), fill=(150, 106, 44), width=3 * K)
    # the far slope's edge
    c1 = at(B, C, 1.08, up - 5)
    d.polygon(P(r1, (r1[0] + 3, r1[1] + 1), (c1[0] + 2, c1[1]), (c1[0] - 1, c1[1] + 4)), fill=(150, 106, 44))
    d.polygon(P(r1, (b0[0], b0[1]), (b0[0] + 3, b0[1] + 1), (r1[0] + 2, r1[1] + 5)), fill=(160, 114, 48))
    # the chimney
    x, y = r0[0] + 14, r0[1] + 8
    d.polygon(P((x, y), (x + 6, y + 3), (x + 6, y - 11), (x, y - 14)), fill=(168, 160, 150)); d.polygon(P((x + 6, y + 3), (x + 11, y), (x + 11, y - 14), (x + 6, y - 11)), fill=(118, 112, 108))
    d.polygon(P((x, y - 14), (x + 6, y - 11), (x + 11, y - 14), (x + 5, y - 17)), fill=(60, 54, 54))
    finish(im, 'cottage')


def huno():
    """A woolly ball in a nightcap. 24x40 pictures: down-left, down-right, up-left, up-right, 2 steps each."""
    out = Image.new('RGBA', (24 * 8 * K, 40 * K))
    wool, light, shade, line = (172, 150, 214), (208, 192, 240), (122, 98, 172), (72, 54, 112)
    for way in range(4):
        for step in range(2):
            im = Image.new('RGBA', (24 * K, 40 * K)); d = ImageDraw.Draw(im)
            e = lambda x, y, rx, ry, c: d.ellipse([(x - rx) * K, (y - ry) * K, (x + rx) * K, (y + ry) * K], fill=c)
            y = 28 - step * 1.5
            for x, s in ((8, step), (15, 1 - step)): e(x, 36.5 - s * 1.5, 2.8, 1.8, line)
            for c, g in ((line, 1), (shade, 0)):
                for i in range(12):
                    a = i * np.pi / 6
                    e(12 + np.cos(a) * 7, y + np.sin(a) * 5.4, 2.6 + g, 2.6 + g, c)
                e(12, y, 8 + g * .6, 6.4 + g * .6, c)
            e(11, y - 1, 7.6, 5.6, wool); e(9.5, y - 3, 4.4, 2.8, light)
            if way < 2:                     # its face looks down and to the left
                for x in (5.6, 11):
                    e(x, y + .4, 2, 2, (255, 255, 255)); d.pieslice([(x - 2) * K, (y - 1.6) * K, (x + 2) * K, (y + 2.4) * K], 180, 360, fill=shade)
                    e(x - .5, y + 1.3, .9, .8, (30, 20, 50))
                e(8, y + 4, 1.4, 1, line)
            # the nightcap, which hangs behind
            d.polygon([(p * K, q * K) for p, q in ((4.5, y - 4), (17, y - 4.5), (18.5, y - 13), (10, y - 11))], fill=(214, 70, 84))
            d.polygon([(p * K, q * K) for p, q in ((14, y - 5), (17, y - 4.5), (18.5, y - 13), (15, y - 11))], fill=(160, 40, 62))
            d.line([(4 * K, (y - 4) * K), (17.5 * K, (y - 4.6) * K)], fill=(250, 240, 230), width=int(2.6 * K))
            e(20, y - 9 + step * 1.5, 2.2, 2.2, (250, 240, 230)); d.line([(18 * K, (y - 12.5) * K), (20 * K, (y - 9) * K)], fill=(214, 70, 84), width=2 * K)
            if way % 2: im = im.transpose(Image.FLIP_LEFT_RIGHT)
            out.paste(im, ((way * 2 + step) * 24 * K, 0))
    finish(out, 'huno')



def glim():
    """A pale moth that follows light: left with its wings up and down, then right."""
    out = Image.new('RGBA', (24 * 4 * K, 40 * K))
    for i in range(4):
        im = Image.new('RGBA', (24 * K, 40 * K)); d = ImageDraw.Draw(im); up = i % 2 == 0
        e = lambda x, y, rx, ry, c: d.ellipse([(x - rx) * K, (y - ry) * K, (x + rx) * K, (y + ry) * K], fill=c)
        p = lambda c, *q: d.polygon([(x * K, y * K) for x, y in q], fill=c)
        e(12, 37.5, 4, 1.4, (40, 50, 40))                               # its shadow: it flies
        edge, wing, eye = (150, 90, 40), (252, 226, 140), (214, 120, 60)
        if up:
            p(edge, (11, 23), (2, 9), (12, 11), (15, 22)); p(wing, (11, 22), (4, 10.5), (11, 12.5), (14, 21))
            p(edge, (13, 23), (14, 9), (22, 11), (17, 24)); p(wing, (14, 22), (15, 11), (20, 12.5), (16, 22)); e(8, 14.5, 1.6, 1.6, eye); e(17.5, 14.5, 1.5, 1.5, eye)
        else:
            p(edge, (11, 22), (1, 24), (4, 32), (14, 26)); p(wing, (11, 23), (3, 25), (5, 30.5), (13, 25.5))
            p(edge, (13, 22), (21, 18), (23, 26), (16, 26)); p(wing, (14, 23), (20.5, 19.5), (21.5, 25), (16, 25)); e(6.5, 27, 1.6, 1.6, eye); e(19, 22.3, 1.5, 1.5, eye)
        d.line([(16 * K, 27 * K), (8 * K, 22 * K)], fill=(120, 84, 60), width=4 * K); e(7.6, 21.6, 2.8, 2.6, (170, 126, 90)); e(6.6, 21.4, .9, 1, (30, 20, 30))
        for a, b in ((4, 16.5), (8, 16)): d.line([(7 * K, 20 * K), (a * K, b * K)], fill=(120, 84, 60), width=K)
        out.paste(im if i < 2 else im.transpose(Image.FLIP_LEFT_RIGHT), (i * 24 * K, 0))
    finish(out, 'glim')


def grumm():
    """A shaggy thing that can't sleep: 2 steps to the left, 2 to the right, then curled up with its eyes shut."""
    out = Image.new('RGBA', (24 * 5 * K, 40 * K)); rnd = random.Random(8)
    fur, light, shade, line = (118, 140, 84), (162, 184, 110), (78, 98, 62), (38, 48, 36)
    for i in range(5):
        im = Image.new('RGBA', (24 * K, 40 * K)); d = ImageDraw.Draw(im); step, asleep = i % 2, i == 4
        e = lambda x, y, rx, ry, c: d.ellipse([(x - rx) * K, (y - ry) * K, (x + rx) * K, (y + ry) * K], fill=c)
        y, tall = (30, 7.5) if asleep else (25 - step, 11)
        if not asleep:
            for x, s in ((7, step), (17, 1 - step)): e(x, 36 - s * 1.5, 3.6, 2.4, line)
        e(12, y, 11.5, tall, line); e(12, y, 10.4, tall - 1.1, fur); e(9.5, y - tall * .35, 6.5, tall * .5, light)
        for _ in range(46):
            a, q = rnd.uniform(0, 6.3), rnd.random() ** .5; x, z = 12 + np.cos(a) * 9.6 * q, y + np.sin(a) * (tall - 2) * q
            d.line([(x * K, z * K), ((x - .8) * K, (z + 2.2) * K)], fill=rnd.choice([shade, light, fur]), width=K)
        for x, s in ((5, -1), (17, 1)):                                 # horns
            d.polygon([(q * K, z * K) for q, z in ((x - 1.6, y - tall + 2.6), (x + 1.8, y - tall + 1.8), (x + s * 2.5, y - tall - 4.5))], fill=(232, 220, 186))
        if asleep:
            for x in (6, 12): d.arc([(x - 2) * K, (y - 2) * K, (x + 2) * K, (y + 1.5) * K], 10, 170, fill=line, width=int(1.3 * K))
        else:
            for x, s in ((5.5, 1), (11.5, -1)):
                e(x, y - 1, 2.3, 2.3, (255, 250, 220)); e(x - .7, y - .4, 1, 1.1, (150, 30, 20))
                d.line([((x - 2.6) * K, (y - 2.2 - s * 1.5) * K), ((x + 2.6) * K, (y - 2.2 + s * 1.5) * K)], fill=line, width=int(1.8 * K))
            d.line([(5 * K, (y + 5) * K), (7 * K, (y + 3.8) * K), (10 * K, (y + 3.8) * K), (12 * K, (y + 5) * K)], fill=line, width=int(1.4 * K))
        out.paste(im.transpose(Image.FLIP_LEFT_RIGHT) if i in (2, 3) else im, (i * 24 * K, 0))
    finish(out, 'grumm')


def lamps():
    """A lantern on a post, dark and lit, and a torch for a wall."""
    for name, lit in (('lamp-off', 0), ('lamp-on', 1)):
        im = Image.new('RGBA', (22 * K, 50 * K)); d = ImageDraw.Draw(im); r = lambda a, b, c, e, f: d.rectangle([a * K, b * K, c * K, e * K], fill=f)
        if lit: d.ellipse([K, 3 * K, 21 * K, 23 * K], fill=(255, 214, 110))
        r(9.5, 20, 12.5, 48, (74, 44, 26)); r(9.5, 20, 10.6, 48, (120, 76, 44)); r(7, 46, 15, 49, (90, 84, 80))
        r(6, 7, 16, 21, (50, 44, 52)); r(7.4, 9, 14.6, 19.6, (255, 246, 190) if lit else (84, 92, 110)); r(10.5, 9, 11.5, 19.6, (50, 44, 52))
        d.polygon([(5 * K, 8 * K), (17 * K, 8 * K), (11 * K, 2 * K)], fill=(70, 62, 72))
        finish(im, name)
    im = Image.new('RGBA', (12 * K, 24 * K)); d = ImageDraw.Draw(im)
    d.polygon([(4.5 * K, 11 * K), (7.5 * K, 11 * K), (6.6 * K, 23 * K), (5.4 * K, 23 * K)], fill=(96, 58, 34)); d.rectangle([3.5 * K, 10 * K, 8.5 * K, 13 * K], fill=(60, 54, 66))
    for c, w, h in (((226, 84, 36), 4, 11), ((250, 166, 50), 2.8, 8), ((255, 240, 160), 1.5, 5)): d.polygon([((6 - w) * K, 9 * K), (6 * K, (11 - h) * K), ((6 + w) * K, 9 * K), (6 * K, 11.4 * K)], fill=c)
    finish(im, 'torch')


def bell():
    """The bell in its frame, without its clapper and with it, and its rope."""
    for name, whole, swing in (('bell-dumb', 0, 0), ('bell-hung', 1, 0), ('bell-left', 1, -11), ('bell-right', 1, 11)):
        W, H = 96, 100; im = Image.new('RGBA', (W * K, H * K)); d = ImageDraw.Draw(im); p = lambda c, *q: d.polygon([(x * K, y * K) for x, y in q], fill=c)
        dark, mid, lit = (70, 42, 28), (112, 70, 42), (158, 104, 60)
        for x, y in ((8, 74), (82, 90)):                                # two posts with feet, and the beam
            p(dark, (x - 6, y + 4), (x + 1, y + 8), (x + 9, y + 3), (x + 1, y - 1))
            p(mid, (x - 3, y + 3), (x + 1, y + 5), (x + 1, y - 66), (x - 3, y - 68)); p(dark, (x + 1, y + 5), (x + 5, y + 3), (x + 5, y - 68), (x + 1, y - 66))
        p(mid, (0, 6), (90, 26), (90, 34), (0, 14)); p(lit, (0, 6), (4, 3), (94, 23), (90, 26)); p(dark, (90, 26), (94, 23), (94, 31), (90, 34))
        frame, im = im, Image.new('RGBA', im.size); d = ImageDraw.Draw(im)       # what swings is drawn by itself, and turned
        bronze, shade, shine, edge = (196, 142, 56), (134, 88, 36), (246, 214, 124), (70, 42, 20)
        if whole: d.line([(46 * K, 60 * K), (46 * K, 82 * K)], fill=(60, 56, 70), width=3 * K); d.ellipse([41 * K, 76 * K, 51 * K, 86 * K], fill=(96, 92, 110)); d.ellipse([42.5 * K, 77 * K, 46 * K, 81 * K], fill=(170, 168, 190))
        shape = [(41, 24), (51, 24), (60, 32), (63, 50), (66, 62), (72, 72), (72, 75), (20, 75), (20, 72), (26, 62), (29, 50), (32, 32)]
        p(edge, *[(46 + (x - 46) * 1.05, 50 + (y - 50) * 1.05) for x, y in shape]); p(bronze, *shape)
        p(shade, (51, 24), (60, 32), (63, 50), (66, 62), (72, 72), (72, 75), (56, 75), (56, 60), (54, 40)); p(shine, (36, 31), (40, 30), (36, 52), (32, 66), (28, 70), (32, 52))
        for y in (36, 60): d.arc([(28 - (y - 36) / 6) * K, (y - 6) * K, (64 + (y - 36) / 6) * K, (y + 6) * K], 10, 170, fill=edge, width=K)
        d.ellipse([20 * K, 70 * K, 72 * K, 80 * K], outline=edge, width=int(1.5 * K), fill=None); p(edge, (42, 17), (50, 19), (50, 26), (42, 26))
        frame.alpha_composite(im.rotate(swing, Image.BICUBIC, center=(46 * K, 19 * K))); finish(frame, name)
    im = Image.new('RGBA', (6 * K, 64 * K)); d = ImageDraw.Draw(im)
    for i in range(30): x = 3 + np.sin(i / 4) * 1.4; d.ellipse([(x - 1.3) * K, i * 2 * K, (x + 1.3) * K, (3.4 + i * 2) * K], fill=(222, 196, 140) if i % 2 else (176, 144, 92))
    finish(im, 'bellrope')


def things():
    """More to carry, 16x16: planks, a flute, a cup of tea, a bell's clapper, a rope and an oil can."""
    out = Image.new('RGBA', (96 * K, 16 * K)); d = ImageDraw.Draw(out)
    def at(n): return lambda *q: [((n * 16 + x) * K, y * K) for x, y in q]
    p = at(0)
    for i, c in enumerate(((150, 92, 50), (196, 132, 76), (228, 170, 104))): d.polygon(p((1, 10 + i * 0 - i * 3 + 3), (12, 4 - i * 0 + 3 - i * 3 + 3), (15, 6 + 3 - i * 3 + 3), (4, 12 - i * 3 + 3)), fill=c, outline=(80, 44, 24), width=K)
    p = at(1); d.line(p((2, 13), (14, 3)), fill=(80, 44, 24), width=5 * K); d.line(p((2.5, 12.6), (13.5, 3.4)), fill=(224, 176, 96), width=3 * K)
    for t in (.3, .45, .6, .8): x, y = 2.5 + 11 * t, 12.6 - 9.2 * t; d.ellipse(p((x - .8, y - .8), (x + .8, y + .8)), fill=(80, 44, 24))
    p = at(2); d.ellipse(p((10, 6), (15, 12)), outline=(90, 110, 160), width=int(1.6 * K)); d.polygon(p((2, 6), (12, 6), (11, 14), (3, 14)), fill=(240, 244, 252), outline=(90, 110, 160), width=K); d.ellipse(p((2, 4.6), (12, 7.6)), fill=(176, 104, 40), outline=(90, 110, 160), width=K)
    for x in (5, 9): d.line(p((x, 3.6), (x + 1, 2), (x, .6)), fill=(220, 226, 236), width=K)
    p = at(3); d.line(p((8, 1), (8, 10)), fill=(60, 56, 70), width=int(3.4 * K)); d.line(p((7.6, 1), (7.6, 10)), fill=(140, 138, 160), width=int(1.4 * K)); d.ellipse(p((3.5, 7), (12.5, 15.5)), fill=(60, 56, 70)); d.ellipse(p((4.5, 8), (11.5, 14.5)), fill=(120, 118, 140)); d.ellipse(p((5.5, 8.8), (8.5, 11.5)), fill=(214, 212, 230))
    p = at(4)
    for i in range(3): d.ellipse(p((1 + i * .4, 3 + i * 2.6), (14 - i * .4, 9 + i * 2.6)), outline=(92, 62, 30), width=int(2.8 * K)); d.ellipse(p((1.6 + i * .4, 3.5 + i * 2.6), (13.4 - i * .4, 8.5 + i * 2.6)), outline=(226, 190, 122), width=int(1.5 * K))
    p, tin, dark = at(5), (92, 150, 170), (34, 54, 74)                  # an oil can, and a drop
    d.line(p((9, 7), (14, 2.5)), fill=dark, width=int(2.4 * K)); d.polygon(p((1.5, 15), (12, 15), (9, 6), (4.5, 6)), fill=tin, outline=dark, width=K); d.rectangle(p((5, 4), (8.5, 6.4)), fill=dark)
    d.polygon(p((3.8, 13.6), (5.6, 13.6), (6.6, 7.4), (5.6, 7.4)), fill=(190, 226, 236)); d.ellipse(p((13, 4.6), (15.4, 7.6)), fill=(240, 190, 60))
    finish(out, 'things')


cottage(); huno(); glim(); grumm(); lamps(); bell(); things()
