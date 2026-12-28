#!/usr/bin/env python3
"""Draw what no pack had: the outside of the cottage, and the nod.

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


def nod():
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
    finish(out, 'nod')


cottage(); nod()
