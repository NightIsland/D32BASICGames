#!/usr/bin/env python3
"""Make the game's rooms, pictures and colours from make/rooms.txt and art/.

    python3 adventure/make/rooms.py [--look DIR]

For room 7 it writes T07.SL2, the picture; T07F.SL2, only what can hide you; and T07.TXT, everything
else. TANSYART.SL2 has the figures and what you carry, TANSY.PAL the colours. Then it plays the whole story through in every order that is
possible, and says so if you could get stuck. --look saves each room as a .png with its map.
"""
import copy, argparse, os, random, sys
from collections import deque
import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
GAME = os.path.dirname(HERE)
ART = os.path.join(GAME, 'art')
W, H, FULL = 320, 208, 256                      # the room, and the whole screen: the panel is below
WAYS = ['down', 'down-left', 'left', 'up-left', 'up', 'up-right', 'right', 'down-right']
WIDE, LINES = 37, 5                             # letters in a line of talk, and lines
PANEL = [(1, 1, 2), (4, 3, 5), (7, 7, 6), (5, 5, 6), (7, 6, 2)]    # colours 9 to 13: panel, its edge, words, faint words, gold

# How much ground a thing takes, half its width and height. The rest are walked over.
FOOT = {'pine': (14, 7), 'oak': (13, 6), 'beech': (14, 6), 'poplar': (10, 5), 'elm': (13, 6), 'ash': (12, 6), 'fern': (12, 5), 'palm': (12, 5),
        'reed': (8, 4), 'rock': (19, 8), 'crag': (25, 10), 'boulder': (19, 8), 'cairn': (22, 9), 'stump': (14, 6), 'dead': (12, 6), 'tomb': (11, 5),
        'column': (17, 9), 'table': (30, 13), 'stool': (8, 4), 'chair': (9, 5), 'dresser': (12, 7), 'shelf': (17, 9), 'plant': (8, 5),
        'gran': (8, 4), 'bram': (8, 4), 'nell': (8, 4), 'wil': (8, 4), 'wil-asleep': (18, 6),
        'menhir': (14, 7), 'menhir2': (11, 6), 'menhir3': (11, 6), 'fallen': (22, 11), 'slab': (16, 9), 'tree': (10, 5), 'willow': (10, 5), 'bluetree': (10, 5), 'bush': (8, 4),
        'dog': (9, 4), 'cow': (16, 6), 'hay': (18, 9), 'hay2': (18, 9), 'sign': (7, 3), 'pumpkin': (9, 4), 'corn': (6, 3), 'hen': (7, 3), 'hen2': (7, 3), 'lamp-off': (6, 3), 'lamp-on': (6, 3),
        'column2': (22, 11), 'rubble': (14, 7), 'urn': (10, 6), 'urn2': (7, 5), 'shards': (11, 5), 'chest-shut': (17, 9), 'chest-open': (17, 9), 'bell-dumb': (42, 14), 'bell-hung': (42, 14)}
FLAT = {'rug', 'pink', 'blue', 'yellow', 'tuft', 'bridge', 'toadstool', 'toadstool2', 'bird', 'crow', 'rabbit', 'bunny', 'butterfly', 'snail', 'nest', 'plot', 'rubble2'}
FOLK = ('gran', 'bram', 'nell', 'wil')
SLOPE = {'wall-left': -1, 'broken-left': -1, 'door-shut': -1, 'door-open': -1, 'wall-right': 1, 'broken-right': 1, 'hall-shut': 1, 'hall-open': 1, 'rail-up': -1, 'rail-down': 1}    # walls: which way they run


def fail(text): sys.exit('rooms.txt: ' + text)


TROUBLE = []
CORNER = {'cottage': [(-46, -28), (8, 1), (46, -20)], 'barn': [(-40, -19), (0, 1), (40, -19)], 'bed': [(-38, -12), (0, 6), (38, -12)], 'table': [(-38, -12), (0, 6), (38, -12)],
          'bell-dumb': [(-42, -19), (42, -3)], 'bell-hung': [(-42, -19), (42, -3)]}   # left, front and right, from where it stands
CUES = '*play*', '*ring*'         # at the start of a page: the ringers' tune, and the bell
def trouble(text): TROUBLE.append(text); print('  WRONG:', text)


def art(name): return Image.open(os.path.join(ART, name + '.png')).convert('RGBA')


ITEMS = open(os.path.join(ART, 'items.txt')).read().split()
OURS = ['planks', 'flute', 'tea', 'clapper', 'rope', 'oil']                  # in things.png


def item(name):
    if name in OURS: k = OURS.index(name); return art('things').crop((k * 16, 0, k * 16 + 16, 16))
    k = ITEMS.index(name)
    return art('items').crop((k * 16, 0, k * 16 + 16, 16))


# ---- read rooms.txt
class Room:
    def __init__(s, n, name):
        s.n, s.name = n, name
        s.lines, s.whens, s.spots, s.hunos, s.others, s.start = [], [], [], [], [], None


def read():
    flags, items, rooms, room, when, spot = {}, [], {}, None, None, None
    for raw in open(os.path.join(HERE, 'rooms.txt')):
        line = raw.split('#')[0].rstrip()
        if not line.strip(): continue
        w = line.split()
        if w[0] == 'items': items = w[1:]; flags.update({n: i + 1 for i, n in enumerate(items)}); continue
        if w[0] == 'events': flags.update({n: i + 20 for i, n in enumerate(w[1:])}); continue
        if w[0] == 'room':
            room = Room(int(w[1]), line.split('|')[1].strip()); rooms[room.n] = room; when = spot = None; continue
        if w[0] == 'when': when = (w[1], []); room.whens.append(when); spot = None; continue
        if w[0] == 'spot':
            i = w.index('bubble') if 'bubble' in w else 0
            spot = {'box': tuple(map(int, w[1:5])), 'auto': 'auto' in w, 'bubble': tuple(map(int, w[i + 1:i + 3])) if i else (999, 999), 'rules': []}
            room.spots.append(spot); when = None; continue
        if w[0] == '+':
            spot['rules'][-1]['pages'].append(' '.join(w[1:])); continue
        if spot is not None and ':' in w or line.strip().startswith(':'):
            head, text = line.split(':', 1)
            r = {'needs': [], 'unless': [], 'sets': [], 'clears': [], 'pages': [text.strip()]}; at = None
            for x in head.split():
                if x in r: at = x
                else:
                    if x not in flags: fail('room %d: no item or event is called %s' % (room.n, x))
                    r[at].append(x)
            if len(r['needs']) > 2 or len(r['unless']) > 1 or len(r['sets']) > 2 or len(r['clears']) > 1:
                # the first of several "unless" is what stops it; more only read well
                if len(r['needs']) > 2 or len(r['sets']) > 2 or len(r['clears']) > 1: fail('room %d: too much in one rule: %s' % (room.n, line))
            spot['rules'].append(r); continue
        if w[0] == 'huno': room.hunos.append((int(w[1]), int(w[2]), int(w[4]), int(w[5]))); continue
        if w[0] in ('glim', 'grumm'):               # glim x y range R lamp FLAG x y; grumm x y range R calm FLAG x y
            if w[6] not in flags: fail('room %d: no event is called %s' % (room.n, w[6]))
            room.others.append((1 if w[0] == 'glim' else 2, int(w[1]), int(w[2]), int(w[4]), flags[w[6]], int(w[7]), int(w[8]))); continue
        if w[0] == 'start': room.start = (int(w[1]), int(w[2]), WAYS.index(w[4])); continue
        (when[1] if when and raw.startswith('    ') else room.lines).append(w)
    return items, flags, rooms


# ---- paint a room
def rough(d, pts, width, fill, rnd, wob=2):
    """A wide line with an uneven edge, flattened as everything on the ground is."""
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        n = int(max(abs(x1 - x0), abs(y1 - y0)) / 3) + 1
        for i in range(n + 1):
            x, y = x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * i / n
            r = width + rnd.uniform(-wob, wob)
            d.ellipse([x - r, y - r / 2, x + r, y + r / 2], fill=fill)


def pairs(ws): return [tuple(map(int, p.split(','))) for p in ws]


def wood(room):
    rnd = random.Random(room.n)
    im = Image.new('RGBA', (W, H), (128, 172, 28, 255)); d = ImageDraw.Draw(im)
    for c, n, size in (((116, 160, 24), 34, 26), ((142, 186, 36), 40, 20), ((104, 148, 24), 16, 14), ((156, 196, 46), 20, 10)):
        for _ in range(n):
            x, y, r = rnd.randrange(W), rnd.randrange(H), rnd.uniform(size / 2, size)
            for _ in range(3):
                a, b = x + rnd.uniform(-r, r) * .6, y + rnd.uniform(-r, r) * .3
                d.ellipse([a - r * .6, b - r * .3, a + r * .6, b + r * .3], fill=c)
    for _ in range(170):
        x, y = rnd.randrange(W), rnd.randrange(H)
        c = rnd.choice([(92, 138, 20), (172, 210, 62)])
        d.line([x, y, x - 1, y - 3], fill=c); d.line([x + 2, y, x + 3, y - 2], fill=c)
    for w in room.lines:
        if w[0] == 'path':
            p, k = pairs(w[2:]), int(w[1])
            for c, extra, up, wob in (((92, 116, 30), 3, 0, 2), ((170, 116, 50), 1, 0, 2), ((216, 164, 84), 0, 1, 1.5)):
                r2 = random.Random(5); rough(d, [(x, y - up) for x, y in p], k + extra, c, r2, wob)
            for _ in range(60):
                (x0, y0), (x1, y1) = rnd.choice(list(zip(p, p[1:]))); t = rnd.random()
                x, y = x0 + (x1 - x0) * t + rnd.uniform(-k, k) * .7, y0 + (y1 - y0) * t + rnd.uniform(-k, k) * .3
                d.ellipse([x, y, x + rnd.choice([1, 2, 3]), y + 1], fill=rnd.choice([(236, 192, 116), (188, 134, 62)]))
        if w[0] == 'water':
            p, k = pairs(w[2:]), int(w[1])
            for c, extra, up in (((92, 116, 30), 4, 0), ((150, 104, 48), 2, 0), ((44, 110, 176), 0, 1), ((68, 160, 220), -4, 0)):
                r2 = random.Random(6); rough(d, [(x, y + 1 - up) for x, y in p], k + extra, c, r2, 1.5)
            for _ in range(36):
                (x0, y0), (x1, y1) = rnd.choice(list(zip(p, p[1:]))); t = rnd.random()
                x, y = x0 + (x1 - x0) * t + rnd.uniform(-k, k) * .6, y0 + (y1 - y0) * t + rnd.uniform(-k, k) * .25
                d.line([x, y, x + rnd.randrange(3, 9), y], fill=rnd.choice([(150, 216, 244), (110, 190, 236)]))
    return im


def cottage(room):
    im = Image.new('RGBA', (W, H), (26, 18, 34, 255)); d = ImageDraw.Draw(im)
    top, left, right, up = (160, 62), (25, 130), (295, 130), 54
    im.alpha_composite(art('planks'), (25, 62))
    low = (160, 198)
    for a, b, c in ((left, low, (92, 54, 30)), (low, right, (70, 40, 24))):
        d.polygon([a, b, (b[0], b[1] + 6), (a[0], a[1] + 6)], fill=c)
    at = lambda p, q, t, h: (p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t - h)
    def quad(p, q, t0, t1, h0, h1, c): d.polygon([at(p, q, t0, h0), at(p, q, t1, h0), at(p, q, t1, h1), at(p, q, t0, h1)], fill=c)
    for p, q, wall, beam in ((left, top, (222, 200, 158), (104, 64, 34)), (top, right, (240, 222, 184), (128, 80, 42))):
        quad(p, q, 0, 1, 0, up, wall); quad(p, q, 0, 1, 0, 5, beam); quad(p, q, 0, 1, up - 4, up, beam); quad(p, q, 0, 1, up, up + 3, (84, 50, 28))
        for t in (0, .25, .5, .75, .975): quad(p, q, t, t + .025, 0, up, beam)
    # the door out, in the left wall
    quad(left, top, .30, .56, 0, 48, (74, 42, 22)); quad(left, top, .33, .53, 0, 45, (156, 90, 46))
    for t in (.38, .43, .48): quad(left, top, t, t + .008, 1, 44, (120, 66, 32))
    for h in (10, 34): quad(left, top, .33, .53, h, h + 3, (96, 92, 100))
    x, y = at(left, top, .50, 20); d.ellipse([x - 1, y - 1, x + 2, y + 2], fill=(250, 214, 96))
    # a window
    quad(left, top, .66, .90, 20, 42, (84, 50, 28)); quad(left, top, .68, .88, 22, 40, (150, 210, 240)); quad(left, top, .68, .88, 22, 28, (128, 176, 70))
    quad(left, top, .775, .79, 22, 40, (84, 50, 28)); quad(left, top, .68, .88, 30, 32, (84, 50, 28))
    # the hearth
    quad(top, right, .42, .80, 0, up - 4, (146, 140, 136)); quad(top, right, .48, .74, 0, 26, (40, 30, 34))
    rnd = random.Random(3)
    for r in range(8):
        for i in range(6):
            t = .42 + i * .065 + (r % 2) * .03
            if t < .78 and not (r < 4 and .45 < t < .72): quad(top, right, t, min(.80, t + .055), r * 6 + 1, r * 6 + 5, rnd.choice([(168, 162, 156), (128, 122, 120), (156, 148, 140)]))
    for c, a, b, h in (((210, 70, 30), .51, .71, 18), ((246, 150, 40), .54, .68, 13), ((255, 230, 120), .58, .64, 8)):
        m = (a + b) / 2
        d.polygon([at(top, right, a, 1), at(top, right, b, 1), at(top, right, (m + b) / 2, h * .7), at(top, right, m, h), at(top, right, (a + m) / 2, h * .6)], fill=c)
    quad(top, right, .40, .82, 26, 30, (104, 64, 34))
    # light from the hearth on the floor, and a mat at the door
    glow = Image.new('RGBA', (W, H)); g = ImageDraw.Draw(glow)
    for r, a in ((56, 26), (42, 30), (28, 36)): g.ellipse([236 - r, 118 - r // 2, 236 + r, 118 + r // 2], fill=(255, 170, 60, a))
    mask = Image.new('L', (W, H)); ImageDraw.Draw(mask).polygon([top, right, low, left], fill=255)
    im.paste(Image.alpha_composite(im, glow), (0, 0), mask)
    d.polygon([(78, 112), (106, 98), (118, 104), (90, 118)], fill=(120, 60, 50)); d.polygon([(82, 112), (106, 100), (114, 104), (90, 116)], fill=(170, 92, 70))
    return im


def hall(room):
    """Paving under the hill, inside the shape that 'floor' gives, with light where 'glow' says."""
    im = Image.new('RGBA', (W, H), (20, 18, 36, 255)); rnd = random.Random(room.n)
    shape = [pairs(w[1:]) for w in room.lines if w[0] == 'floor'][0]
    floor = Image.new('RGBA', (W, H), (52, 78, 104, 255)); big, few = [art('paving%d' % i) for i in (1, 2)], [art('paving%d' % i) for i in (3, 4, 5)]
    for q in range(-1, 9):
        for i in range(-4, 5):
            x, y = 160 + i * 124 + (q % 2) * 62, 29 + q * 31
            if rnd.random() < .6: t = rnd.choice(big); floor.paste(t, (x - 62, y), t)
            else:
                for a, b in ((0, 0), (-31, 15), (31, 15), (0, 31)): t = rnd.choice(few); floor.paste(t, (x - 31 + a, y + b), t)
    a = np.array(floor).astype(float)                   # less of a pattern, so that you stand out
    a[..., :3] = a[..., :3] * .62 + np.array([70, 84, 112]) * .38
    lit = np.full((H, W), .74); yy, xx = np.mgrid[0:H, 0:W]
    for w in room.lines:
        if w[0] == 'glow': x, y, r = map(int, w[1:4]); lit += .5 * np.clip(1 - ((xx - x) / r) ** 2 - ((yy - y) / (r / 2)) ** 2, 0, 1)
    lit = np.round(lit * 9) / 9
    a[..., :3] = np.clip(a[..., :3] * lit[..., None] + np.clip(lit - .8, 0, 1)[..., None] * np.array([60, 34, 0]), 0, 255)
    d = ImageDraw.Draw(im); d.polygon([(x, y + 7) for x, y in shape], fill=(40, 44, 72))
    m = Image.new('L', (W, H)); ImageDraw.Draw(m).polygon(shape, fill=255)
    im.paste(Image.fromarray(a.astype('uint8')), (0, 0), m)
    return im


class Scene:
    """A room as it looks when some flags are set."""
    def __init__(s, room, on=()):
        s.room = room
        lines = [list(w) for w in room.lines]
        for flag, change in room.whens:
            if flag not in on: continue
            for w in change:
                if w[0] == 'swap':
                    for l in lines:
                        if l[0] == 'put' and l[1] == w[1]: l[1] = w[2]
                elif w[0] == 'take': lines = [l for l in lines if not (l[0] in ('put', 'drop') and l[1] == w[1])]
                else: lines.append(w)
        ground = [w[1] for w in lines if w[0] == 'ground'][0]
        im = {'wood': wood, 'cottage': cottage, 'hall': hall}[ground](room)
        things = []
        for w in lines:
            if w[0] not in ('put', 'drop', 'hang'): continue
            n, x, y = w[1], int(w[2]), int(w[3])
            if w[0] == 'drop': pic = item(n)
            elif n == 'wil-asleep': pic = art('wil').crop((0, 40, 24, 80)).rotate(90, expand=True); pic = pic.crop(pic.getbbox())
            elif n in FOLK:
                k = WAYS.index(w[5]); pic = art(n).crop((0, k * 40, 24, k * 40 + 40))
            else: pic = art(n)
            px, py = x - pic.width // 2, y - pic.height + (3 if n in FOOT else 2)
            if w[0] == 'hang': py -= int(w[4])                      # on something that stands at x, y, and so high up
            things.append((n if w[0] == 'put' else 'item' if w[0] == 'drop' else 'hang', pic, px, py, x, y))
        things.sort(key=lambda t: (t[0] not in FLAT and t[0] != 'item', t[5]))
        dark = Image.new('RGBA', (W, H)); d = ImageDraw.Draw(dark)
        for n, pic, px, py, x, y in things:
            if n in FOOT: a, b = FOOT[n]; d.ellipse([x - a - 6, y - b - 2, x + a + 10, y + b + 2], fill=(20, 30, 30, 90))
            elif n == 'barn': d.polygon([(x - 44, y - 22), (x, y + 4), (x + 54, y - 18), (x + 30, y - 40)], fill=(20, 30, 30, 90))
            elif n == 'cottage': d.polygon([(x - 48, y - 22), (x + 6, y + 6), (x + 58, y - 14), (x + 30, y - 34)], fill=(20, 30, 30, 90))
        shape = [pairs(w[1:]) for w in lines if w[0] in ('walls', 'floor')]
        if shape:
            m = Image.new('L', (W, H)); ImageDraw.Draw(m).polygon(shape[0] if ground == 'hall' else [(160, 62), (295, 130), (160, 198), (25, 130)], fill=255)
            dark = Image.composite(dark, Image.new('RGBA', (W, H)), m)
        im.alpha_composite(dark)
        front, s.masks, s.things = Image.new('RGBA', (W, H)), [], []
        for t in things:
            n, pic, px, py, x, y = t
            im.paste(pic, (px, py), pic)
            if n in FLAT or n == 'item': continue
            front.paste(pic, (px, py), pic)
            m = Image.new('L', (W, H)); m.paste(pic.getchannel('A'), (px, py)); s.masks.append(np.array(m) > 0); s.things.append(t)
        s.bg, s.front = im, front
        # where you can walk: # is in the way, . is open, a figure is a way out
        s.map = [['.'] * 40 for _ in range(26)]
        area = [pairs(w[1:]) for w in lines if w[0] in ('walls', 'floor')]
        inside = None
        if area:
            m = Image.new('L', (W, H)); ImageDraw.Draw(m).polygon(area[0], fill=1); inside = np.array(m)
        wet = Image.new('L', (W, H)); dw = ImageDraw.Draw(wet)
        for w in lines:
            if w[0] == 'water': rough(dw, pairs(w[2:]), int(w[1]) + 2, 1, random.Random(6), 0)
        wet = np.array(wet)
        s.exits, ways = [], {}
        m = Image.new('L', (W, H)); ds = ImageDraw.Draw(m)          # what the houses stand on, and a little more
        for n, pic, px, py, tx, ty in s.things:
            foot = {'cottage': [(-46, -28), (8, 1), (46, -20), (-8, -47)], 'barn': [(-40, -19), (0, 1), (40, -19), (0, -39)]}.get(n)
            if foot: q = [(tx + a, ty + b) for a, b in foot]; ds.polygon(q, fill=1); ds.line(q + q[:2], fill=1, width=7)
        solid = np.array(m)
        def stop(x, y):
            if x < 16 or x > 303 or y < 40 or y > 203: return True
            if inside is not None and not inside[y, x]: return True
            if wet[y, x]: return True
            for n, pic, px, py, tx, ty in s.things:
                if n in SLOPE:          # a wall is a slanting strip, from its low corner to its high one
                    k = SLOPE[n]; u = (x - tx) / (pic.width / 2)
                    if abs(u) <= 1.15:
                        low = ty - pic.width / 4 + k * u * pic.width / 4
                        if low - (5 if n.startswith('rail') else 26) <= y <= low + (3 if n.startswith('rail') else 5): return True
                elif n == 'cottage':
                    if solid[y, x]: return True
                elif n == 'barn':
                    if solid[y, x]: return True
                elif n == 'bed':
                    if abs(x - tx) / 38 + abs(y - (ty - 12)) / 20 < 1: return True
                elif n == 'table':
                    if abs(x - tx) / 38 + abs(y - (ty - 12)) / 19 < 1: return True
                elif n in FOOT:
                    a, b = FOOT[n]
                    if ((x - tx) / (a + 5)) ** 2 + ((y - ty) / (b + 4)) ** 2 < 1: return True
            return False
        for r in range(26):
            for c in range(40):
                if stop(c * 8 + 4, r * 8 + 4): s.map[r][c] = '#'
        for w in lines:
            if w[0] in ('clear', 'shut', 'exit'):
                x1, y1, x2, y2 = map(int, w[1:5])
                for r in range(y1 // 8, y2 // 8 + 1):
                    for c in range(x1 // 8, x2 // 8 + 1):
                        if w[0] == 'exit': ways[r, c] = str(len(s.exits))
                        s.map[r][c] = '#' if w[0] == 'shut' else ways.get((r, c), '.')
                if w[0] == 'exit': s.exits.append((int(w[6]), int(w[8]), int(w[9]), WAYS.index(w[11])))
            if w[0] == 'door':                  # only the cells along the foot of the wall, so that you go right up to it
                x, y = int(w[1]), int(w[2])
                for c in range((x - 12) // 8, (x + 12) // 8 + 1):
                    r = int(y + (c * 8 + 4 - x) * (-.5 if w[3] == 'up' else .5)) // 8
                    s.map[r][c] = ways[r, c] = str(len(s.exits))
                    for q in (1, 2):
                        if s.map[r + q][c] == '#': s.map[r + q][c] = '.'
                s.exits.append((int(w[5]), int(w[7]), int(w[8]), WAYS.index(w[10])))
        x, y = room.start[:2]                   # what you can't get to from any way in might as well be a wall
        seen = {(x // 8, y // 8)} | {(c, r) for r in range(26) for c in range(40) if s.map[r][c].isdigit()}; todo = deque(seen)
        while todo:
            c, r = todo.popleft()
            for a, b in ((c + 1, r), (c - 1, r), (c, r + 1), (c, r - 1)):
                if 0 <= a < 40 and 0 <= b < 26 and s.map[b][a] != '#' and (a, b) not in seen: seen.add((a, b)); todo.append((a, b))
        for r in range(26):
            for c in range(40):
                if (c, r) not in seen: s.map[r][c] = '#'
        s.only_front()

    def feet(s, x):
        """How far down the picture each thing stands, for somebody at x. A wall runs up or down, so its foot does too,
        and a house or a bed has a corner towards us and goes up from there to both sides.
        The first is for no thing at all."""
        out = [0]
        for n, pic, px, py, tx, ty in s.things:
            if n in CORNER: ty += np.interp(x - tx, *zip(*CORNER[n]))
            elif n in FOOT and n not in FOLK: a, b = FOOT[n]; ty -= b * min(1, abs(x - tx) / a)     # and so has a tree or a box, a little
            if n in SLOPE: ty = ty - pic.width / 4 + SLOPE[n] * min(max(x - tx, -pic.width / 2), pic.width / 2) / 2
            out.append(ty)
        return np.array(out)

    def only_front(s):
        """Leave out of the front picture what nobody can ever be behind, so that it can't get in the way."""
        keep = set()
        for r in range(26):
            for c in range(40):
                if s.map[r][c] == '#': continue
                x, y = c * 8 + 4, r * 8 + 4
                sl = np.s_[max(0, y - 45):y + 8, max(0, x - 17):x + 17]
                keep |= {i for i, f in enumerate(s.feet(x)[1:]) if f > y and s.masks[i][sl].any()}
        s.front, s.top = Image.new('RGBA', (W, H)), np.zeros((H, W), int)      # top: which thing shows at each point
        for i, (m, t) in enumerate(zip(s.masks, s.things)):
            if i in keep: s.front.paste(t[1], (t[2], t[3]), t[1]); s.top[m] = i + 1

    def hide(s, groups):
        """Write a letter where something would be in front of you, for the box of the front picture that hides you."""
        out, bad = [''.join(r) for r in s.map], []
        for r in range(26):
            for c in range(40):
                if s.map[r][c] == '#': continue
                x, y = c * 8 + 4, r * 8 + 4
                sl = np.s_[max(0, y - 45):y + 8, max(0, x - 17):x + 17]
                if s.map[r][c] != '.': continue             # on a way out you are gone before it shows
                # need: points that hide you. wrong: points of things behind you, which mustn't be copied
                feet = s.feet(x); top = feet[s.top][sl]
                need, wrong = top > y, (top > 0) & (top <= y)
                if not need.any(): continue
                ox, oy = sl[1].start, sl[0].start
                def errors(box):
                    m = np.zeros(top.shape, bool)
                    m[max(0, box[1] - oy):max(0, box[3] + 1 - oy), max(0, box[0] - ox):max(0, box[2] + 1 - ox)] = True
                    return (need & ~m).sum() + (wrong & m).sum()
                worst, k = min(((errors(g), i) for i, g in enumerate(groups)), default=(9999, 0))
                if worst > 6:
                    ys, xs = np.where(need)
                    box = [int(v) for v in (xs.min() + ox, ys.min() + oy, xs.max() + ox, ys.max() + oy)]
                    # as big as it can be without copying anything wrong, so that other cells can use it too
                    e0 = errors(box)
                    for i, step in ((0, -4), (1, -4), (2, 4), (3, 4)):
                        for _ in range(30):
                            t = list(box); t[i] = min(max(0, t[i] + step), W - 1 if i % 2 == 0 else H - 1)
                            if t == box or errors(t) > e0: break
                            near = feet[s.top][max(0, t[1]):t[3] + 1, max(0, t[0]):t[2] + 1]
                            if not (near > y).any(): break
                            box = t
                    e = errors(box)
                    if e < worst: groups.append(tuple(box)); worst, k = e, len(groups) - 1
                out[r] = out[r][:c] + chr(65 + k) + out[r][c + 1:]
                if worst > 40: bad.append((c, r, int(worst)))
        return out, bad


# ---- colours
def best_colours(pictures, n):
    px = np.concatenate([a.reshape(-1, 4)[a.reshape(-1, 4)[:, 3] > 0][:, :3] for a in map(np.array, pictures)])
    c, count = np.unique(px, axis=0, return_counts=True)
    count = np.minimum(count, 400) + 3                      # a big plain field shouldn't take all the care
    every = np.array([(r, g, b) for r in range(8) for g in range(8) for b in range(8) if (r, g, b) not in ((5, 2, 2), (5, 2, 3))])
    d = ((c[:, None, :] - every * 255 / 7) ** 2 * (.3, .59, .11)).sum(-1) * count[:, None]
    best, take = np.full(len(c), 1e12), list(PANEL)
    for _ in range(n - len(PANEL)):
        k = np.minimum(best[:, None], d).sum(0).argmin()
        if tuple(every[k]) in take[len(PANEL):]: break
        take.append(tuple(int(v) for v in every[k])); best = np.minimum(best, d[:, k])
    return take


def number(im, pal):
    a = np.array(im).astype(int); p = np.array(pal) * 255 / 7
    c, inv = np.unique(a[..., :3].reshape(-1, 3), axis=0, return_inverse=True)
    k = ((c[:, None, :] - p) ** 2 * (.3, .59, .11)).sum(-1)[:, len(PANEL):].argmin(-1) + 9 + len(PANEL)
    out = k[inv].reshape(a.shape[:2]); out[a[..., 3] < 128] = 0
    return out.astype('uint8')


def sl2(name, a):
    assert a.shape == (FULL, W)
    open(os.path.join(GAME, name), 'wb').write(a.T.tobytes())


def wrap(text, where):
    lines, line = [], ''
    for w in text.split():
        if len(line) + len(w) + (line != '') > WIDE: lines.append(line); line = w
        else: line += (' ' if line else '') + w
    lines.append(line)
    if len(lines) > LINES: fail('%s: more than %d lines: %s' % (where, LINES, text))
    return ''.join(l.ljust(WIDE) for l in lines).rstrip()


def boxes(diff):
    """The parts of a picture that change, in pieces no higher than the panel. Changes that are near are one piece."""
    out, cells = [], {(int(x) // 6, int(y) // 6) for y, x in zip(*np.where(diff))}
    while cells:
        todo = [cells.pop()]; part = list(todo)
        while todo:
            c, r = todo.pop()
            for n in [(c + i, r + j) for i in (-1, 0, 1) for j in (-1, 0, 1)]:
                if n in cells: cells.remove(n); todo.append(n); part.append(n)
        x0, y0 = min(c for c, r in part) * 6, min(r for c, r in part) * 6; x1, y1 = max(c for c, r in part) * 6 + 6, max(r for c, r in part) * 6 + 6
        some = np.zeros_like(diff); some[y0:y1, x0:x1] = diff[y0:y1, x0:x1]
        ys, xs = np.where(some); x0, x1 = xs.min(), xs.max() + 1
        step = 24 if x1 - x0 > 40 and len(xs) < .7 * (x1 - x0) * (ys.max() + 1 - ys.min()) else 320     # something slanting takes less room in slices
        for x in range(x0, x1, step):
            ys, xs = np.where(some[:, x:x + step])
            if len(ys): out += [(int(x + xs.min()), int(y), int(xs.max() + 1 - xs.min()), int(min(48, ys.max() + 1 - y))) for y in range(ys.min(), ys.max() + 1, 48)]
    return out


class Shelf:
    """The spare 320x48 points under the front picture."""
    def __init__(s): s.full = np.zeros((FULL - H, W), bool)

    def place(s, w, h):
        for x in range(0, W - w + 1, 2):
            for y in range(0, FULL - H - h + 1, 2):
                if not s.full[y:y + h, x:x + w].any(): s.full[y:y + h, x:x + w] = True; return x, H + y


def write(room, flags, pal, look):
    base, groups = Scene(room), []
    rows, bad = base.hide(groups)
    if bad: print('  room %d: %d cells where some points in front of you are wrong. The worst: %s' % (room.n, len(bad), sorted(bad, key=lambda b: -b[2])[:4]))
    bg, fr = number(base.bg, pal), number(base.front, pal)
    A, B = np.zeros((FULL, W), 'uint8'), np.zeros((FULL, W), 'uint8')
    A[:H], B[:H] = bg, fr
    patches, shelf, used = [], Shelf(), []
    for flag, _ in room.whens:
        s = Scene(room, [flag]); f = flags[flag]
        if s.exits != base.exits: trouble('room %d: write every exit outside the whens, and "clear" the way to it' % room.n)
        for kind, new, old in ((0, number(s.bg, pal), bg), (1, number(s.front, pal), fr)):
            for x, y, w, h in sorted(boxes(new != old), key=lambda q: -q[3]):
                at = shelf.place(w, h)
                if not at: trouble('room %d: too much changes: no more room for it' % room.n); break
                for g, k, a, b, c, d in [u for u in used if len(u) == 6]:
                    if g != flag and k == kind and a < x + w and x < a + c and b < y + h and y < b + d: trouble('room %d: %s and %s change the same place, at %d,%d' % (room.n, g, flag, x, y))
                used.append((flag, kind, x, y, w, h))
                B[at[1]:at[1] + h, at[0]:at[0] + w] = new[y:y + h, x:x + w]
                patches.append('%02d%d%03d%03d%03d%03d%03d%03d' % (f, kind, *at, w, h, x, y))
        other = number(s.front, pal) != fr
        for r, (a, b) in enumerate(zip(rows, s.hide(groups)[0])):
            # a cell with nothing new round it keeps its letter
            b = ''.join(q if q == '#' or base.map[r][i] == '#' or other[max(0, r * 8 - 41):r * 8 + 12, max(0, i * 8 - 13):i * 8 + 21].any() else o for i, (o, q) in enumerate(zip(a, b)))
            if a != b:
                c = [i for i in range(40) if a[i] != b[i]]
                for i in c:                             # each run of cells by itself, as another flag may change what is between
                    if (flag, r, i - 1) not in used: run = [i, '']; patches.append(run + [f, r])
                    patches[-1][1] += b[i]; used.append((flag, r, i))
                    if any(len(u) == 3 and u[1:] == (r, i) and u[0] != flag for u in used): trouble('room %d: %s and something else change what is in front at cell %d,%d' % (room.n, flag, i, r))
        patches = [p if isinstance(p, str) else '%02d2%02d%02d%s' % (p[2], p[0], p[3], p[1]) for p in patches]
    if len(groups) > 111: trouble('room %d: too many boxes' % room.n)
    if len(patches) > 60: trouble('room %d: too many changes, %d' % (room.n, len(patches)))
    sl2('T%02d.SL2' % room.n, A); sl2('T%02dF.SL2' % room.n, B)
    fl = lambda l, i: flags[l[i]] if len(l) > i else 0
    spots, rules = [], []
    for s in room.spots:
        first = len(rules) + 1
        for r in s['rules']:
            for i, page in enumerate(r['pages']):
                last, cue = i == len(r['pages']) - 1, 0
                for n, c in enumerate(CUES, 1):
                    if page.startswith(c): page, cue = page[len(c):], n
                head = '%02d%02d%02d' % (fl(r['needs'], 0), fl(r['needs'], 1), fl(r['unless'], 0)) if i == 0 else '990000'
                rules.append(head + '%02d%02d%02d%d' % (*((fl(r['sets'], 0), fl(r['sets'], 1), fl(r['clears'], 0)) if last else (0, 0, 0)), (not last) + 2 * cue) + wrap(page, 'room %d' % room.n))
        spots.append('%03d%03d%03d%03d%d%03d%03d%02d%02d' % (*s['box'], s['auto'], *s['bubble'], first, len(rules)))
    hunos = []
    for x0, y0, x1, y1 in room.hunos:
        dx, dy = x1 - x0, y1 - y0
        n = max(abs(dx) // 2, abs(dy))
        if not (dy == 0 or abs(dx) == 2 * abs(dy)) or dx % 2: trouble('room %d: a huno goes straight across, or 2 across for 1 down' % room.n)
        for i in range(n + 1):
            x, y = x0 + dx * i // n, y0 + dy * i // n
            if base.map[y // 8][x // 8] == '#': trouble('room %d: a huno walks into something at %d,%d' % (room.n, x, y))
        hunos.append('%03d%03d%d%d%03d000000000' % (x0, y0, 1 + np.sign(dx), 1 + np.sign(dy), n))
    for kind, x, y, far, f, lx, ly in room.others: hunos.append('%03d%03d11%03d%d%02d%03d%03d' % (x, y, far, kind, f, lx, ly))
    if len(hunos) > 3: trouble('room %d: too many creatures' % room.n)
    out = [room.name, '%02d%02d%02d%02d%02d%02d' % (len(groups), len(patches), len(base.exits), len(spots), len(rules), len(hunos))]
    # few long lines, as each one that is read opens the file again. Things as long as each other stand side by side; others have their length in front
    side = lambda things, n: [''.join(things[i:i + n]) for i in range(0, len(things), n)]
    def packed(things):
        lines = ['']
        for t in ('%03d%s' % (len(t), t) for t in things):
            if len(lines[-1] + t) > 250: lines.append('')
            lines[-1] += t
        return lines if things else []
    out += side(rows, 6) + side(['%03d%03d%03d%03d' % g for g in groups], 20) + packed(patches) + side(['%02d%03d%03d%d' % e for e in base.exits], 9) + side(spots, 10) + packed(rules) + side(hunos, 3)
    out.append('%03d%03d%d' % room.start)
    if max(map(len, out)) > 250: trouble('room %d: a line is too long' % room.n)
    open(os.path.join(GAME, 'T%02d.TXT' % room.n), 'w', newline='', encoding='latin-1').write(''.join(l + '\r\n' for l in out))
    if look:
        p = np.zeros((256, 3), 'uint8'); p[9:9 + len(pal)] = np.round(np.array(pal) * 255 / 7)
        im = Image.fromarray(p[A[:H]]).resize((W * 3, H * 3), 0); im.save(os.path.join(look, 'room%d.png' % room.n))
        d = ImageDraw.Draw(im, 'RGBA')
        for r in range(26):
            for c in range(40):
                q = rows[r][c]
                if q != '.': d.rectangle([c * 24, r * 24, c * 24 + 23, r * 24 + 23], fill=(255, 0, 0, 90) if q == '#' else (0, 0, 255, 60) if q > '9' else (255, 255, 0, 120))
        for s in room.spots: d.rectangle([v * 3 for v in s['box']], outline=(255, 255, 255, 255))
        for n in room.hunos: d.line([v * 3 for v in n], fill=(255, 0, 255, 255), width=3)
        im.save(os.path.join(look, 'map%d.png' % room.n))
    return len(rules)


# ---- can the story be finished, whatever you do first?
def story(rooms, flags, goal='end'):
    scenes, done = {}, set()
    # what only keeps people from saying things twice, or shows, makes no difference to what can be done
    counts = {goal} | {f for r in rooms.values() for sp in r.spots for q in sp['rules'] for f in q['needs']}
    counts |= {f for r in rooms.values() for sp in r.spots for q in sp['rules'] if q['unless'] and not set(q['sets']) <= set(q['unless']) for f in q['unless']}
    counts |= {f for r in rooms.values() for f, change in r.whens if any(w[0] in ('clear', 'shut') for w in change)}
    def scene(n, on):
        key = (n, frozenset(on) & frozenset(f for f, _ in rooms[n].whens))
        if key not in scenes: scenes[key] = Scene(rooms[n], key[1]), {}
        return scenes[key]
    def part(n, x, y, on):
        """The part of the room you can walk in from here: its ways out, and its spots with a point in each."""
        s, known = scene(n, on); at = (x // 8, y // 8)
        if s.map[at[1]][at[0]] == '#': fail('room %d: you would arrive inside something at %d,%d' % (n, x, y))
        if at in known: return known[at]
        seen, todo, outs = {at}, deque([at]), set()
        while todo:
            c, r = todo.popleft(); q = s.map[r][c]
            if q.isdigit(): outs.add(int(q)); continue
            for a, b in ((c + 1, r), (c - 1, r), (c, r + 1), (c, r - 1)):
                if 0 <= a < 40 and 0 <= b < 26 and s.map[b][a] != '#' and (a, b) not in seen: seen.add((a, b)); todo.append((a, b))
        spots = []
        for sp in rooms[n].spots:
            x1, y1, x2, y2 = sp['box']
            here = [(c, r) for c, r in seen if x1 <= c * 8 + 4 <= x2 and y1 <= r * 8 + 4 <= y2 and not s.map[r][c].isdigit()]
            if here: spots.append((sp, min(here)))
        p = (min(seen), [s.exits[k] for k in sorted(outs)], spots)
        for q in seen:
            if not s.map[q[1]][q[0]].isdigit(): known[q] = p
        return p
    def moves(n, x, y, on):
        """Everything you can do from here: (room, x, y, flags) and what it was."""
        _, outs, spots = part(n, x, y, on)
        for e in outs: yield (e[0], e[1], e[2], on), 'go to room %d' % e[0]
        for sp, at in spots:
            for r in sp['rules']:
                if all(f in on for f in r['needs']) and not (r['unless'] and r['unless'][0] in on):
                    done.update(r['sets']); new = (on | (set(r['sets']) & counts)) - set(r['clears'])
                    if new != on: yield (n, at[0] * 8 + 4, at[1] * 8 + 4, frozenset(new)), r['pages'][0][:40]
                    break
    first = (1, rooms[1].start[0], rooms[1].start[1], frozenset())
    norm = lambda s: (s[0], s[3], part(*s)[0])
    seen, links, todo = {norm(first): None}, {}, deque([first])
    while todo:
        s = todo.popleft(); links[norm(s)] = []
        if goal in s[3]: continue
        for t, what in moves(*s):
            links[norm(s)].append(norm(t))
            if norm(t) not in seen: seen[norm(t)] = (norm(s), what); todo.append(t)
    good = {s for s in links if goal in s[1]}
    if not good: fail('the story has no end that you can reach')
    way, s = [], next(iter(sorted(good, key=lambda s: len(s[1]))))
    while seen[s]: way.append(seen[s][1]); s = seen[s][0]
    while True:
        more = {s for s in links if s not in good and any(t in good for t in links[s])}
        if not more: break
        good |= more
    stuck = [s for s in links if s not in good]
    if stuck: fail('you can get stuck: %s' % [(s[0], sorted(s[1])) for s in stuck[:3]])
    visited = {s[0] for s in links}
    if visited != set(rooms): fail('no way to room %s' % sorted(set(rooms) - visited))
    if set(flags) - done: fail('never happens: %s' % sorted(set(flags) - done))
    print('The story can always be finished: %d situations. The shortest way:' % len(links))
    for w in reversed(way): print('   ', w)


def safe(rooms):
    """Standing still where you come in, nothing may reach you: you wake up there when you are caught."""
    ins = [(r.n, r.start) for r in rooms.values()] + [(n, (x, y)) for r in rooms.values() for n, x, y, _ in Scene(r).exits]
    for n, p in ins:
        x, y = p[:2]
        for x0, y0, x1, y1 in rooms[n].hunos:
            if any(abs(x0 + (x1 - x0) * i / 50 - x) < 20 and abs(y0 + (y1 - y0) * i / 50 - y) < 11 for i in range(51)): trouble('room %d: a huno walks where you come in, %d,%d' % (n, x, y))
        for kind, a, b, far, *_ in rooms[n].others:
            if (abs(a - x) < far + 4 and abs(b - y) * 2 < far + 4) if kind == 1 else (abs(b - y) < 11 and abs(a - x) < far + 24): trouble('room %d: a creature reaches where you come in, %d,%d' % (n, x, y))


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--look'); a = ap.parse_args()
    items, flags, rooms = read()
    figures = [art('tansy').crop((i * 24, r * 40, i * 24 + 24, r * 40 + 40)) for r in range(8) for i in range(5)] + [art(n).crop((i * 24, 0, i * 24 + 24, 40)) for n, k in (('huno', 8), ('glim', 4), ('grumm', 5)) for i in range(k)]
    sheet = Image.new('RGBA', (W, FULL))
    for i, f in enumerate(figures): sheet.paste(f, (i % 13 * 24, i // 13 * 40))
    for i, n in enumerate(items): sheet.paste(item(n), (i * 16, 240))
    d = ImageDraw.Draw(sheet)                          # the sprites: a bubble that says "talk", and a Z
    d.ellipse([289, 240, 302, 250], fill=(255, 255, 255), outline=(60, 40, 80)); d.polygon([(293, 249), (298, 249), (294, 254)], fill=(255, 255, 255))
    for x in (292, 295, 298): d.rectangle([x, 244, x + 1, 245], fill=(60, 40, 80))
    for k, c in ((1, (60, 40, 80)), (0, (255, 255, 255))): d.line([(307 + k, 242 + k), (316 + k, 242 + k), (307 + k, 252 + k), (316 + k, 252 + k)], fill=c, width=2)
    for i, n in enumerate(('bell-left', 'bell-right')):    # the bell as it swings, with what is behind it: 78x73 points in two pieces
        room = copy.deepcopy(rooms[12]); room.whens = [(f, [['swap', 'bell-dumb', n] if w[0] == 'swap' else w for w in c]) for f, c in room.whens]
        im = Scene(room, ['hung', 'tied']).bg.convert('RGBA')
        sheet.paste(im.crop((119, 70, 197, 110)), (i * 156, 200)); sheet.paste(im.crop((119, 110, 197, 143)), (i * 156 + 78, 200))
    title = Image.open(os.path.join(ART, 'title.png')).convert('RGBA') if os.path.exists(os.path.join(ART, 'title.png')) else None
    pal = best_colours([Scene(r).bg for r in rooms.values()] + [Scene(r, [f for f, _ in r.whens]).bg for r in rooms.values()] + [sheet] + ([title] if title else []), 240)
    print(len(pal), 'colours')
    t = ''.join('%d%d%d' % c for c in pal)
    lines = [t[i:i + 240] for i in range(0, len(t), 240)]
    open(os.path.join(GAME, 'TANSY.PAL'), 'w', newline='').write(''.join(l + '\r\n' for l in ['%d' % len(lines)] + lines))
    sl2('TANSYART.SL2', number(sheet, pal))
    if title: sl2('TANSYTTL.SL2', number(title, pal))
    if a.look: os.makedirs(a.look, exist_ok=True)
    for r in rooms.values(): print('room %d, %s: %d rules' % (r.n, r.name, write(r, flags, pal, a.look)))
    safe(rooms)
    if TROUBLE: sys.exit('%d things to put right in rooms.txt' % len(TROUBLE))
    story(rooms, flags)


main()
