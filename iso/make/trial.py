#!/usr/bin/env python3
"""Make the walk-behind trial's files: one forest screen, a figure, and the hidden map.

    python3 iso/make/trial.py RESOURCES OUT

RESOURCES is the folder with the art packs, OUT where the files go:
TRIALBG.SL2 the picture, TRIALFR.SL2 only the things that can be in front, TRIALART.SL2
the figure, TRIAL.PAL the colours, TRIAL.MAP a letter for each 8x8 cell, TRIAL.BOX
the box of each thing you can be behind.
"""
import os, sys
import numpy as np
from PIL import Image

R, OUT = sys.argv[1], sys.argv[2]
os.makedirs(OUT, exist_ok=True)
W, H = 320, 256
CW, CH = 24, 40                         # a figure's cell. Its feet are at 12,37
PACK = '2D_Isometric_Tile_Pack/'
LANCZOS, AREA = Image.LANCZOS, Image.BOX


def pic(name):
    return Image.open(os.path.join(R, name)).convert('RGBA')


def small(im, w):
    """Make smaller, without dark edges from the see-through points."""
    h = max(1, round(im.height * w / im.width))
    return im.convert('RGBa').resize((w, h), AREA if im.width >= 2 * w else LANCZOS).convert('RGBA')


def hard(im):
    """Every point either solid or see-through."""
    a = np.array(im)
    a[..., 3] = np.where(a[..., 3] > 110, 255, 0)
    return Image.fromarray(a)


def forest():
    ground = Image.new('RGBA', (W, H), (152, 184, 0, 255))
    road = small(pic(PACK + 'Sprites/Grass/grass_01/grass_01_iso_tile_road_256_05.png'), 66)
    cross = small(pic(PACK + 'Sprites/Grass/grass_01/grass_01_iso_tile_road_256_01.png'), 66)
    for i in range(-2, 7):
        x, y = 32 + i * 32 + 32, 30 + i * 16 + 32
        ground.alpha_composite(road, (x, y)) if 0 <= x < W and 0 <= y < H else None
    O = PACK + 'Objects/'
    # name, width, middle of its foot, half the width and height of the ground it stands on
    things = [('tree_object_08.png', 62, 70, 150, 13, 7), ('tree_object_01.png', 60, 205, 88, 12, 6),
              ('tree_object_08.png', 56, 262, 118, 12, 6), ('tree_object_01.png', 58, 120, 222, 12, 6),
              ('stone_object_06.png', 40, 232, 206, 19, 9), ('stump_object_03.png', 38, 40, 226, 14, 6),
              ('bush_object_02.png', 40, 286, 170, 14, 6), ('tomb_object_01.png', 26, 128, 62, 12, 5)]
    out = []
    for n, w, x, y, fw, fh in things:
        im = hard(small(pic(O + n), w))
        out.append((im, x - im.width // 2, y - im.height + 4, x, y, fw, fh))
    return ground, sorted(out, key=lambda t: t[4])


def figure():
    """8 ways, each standing and 4 steps. The pack has 8 steps, in 64x98 cells."""
    s = pic('CPACKv2/SampleCustom.png')
    cells = []
    for r in range(8):
        for c in (0, 1, 3, 5, 7):
            f = s.crop((c * 64 + 8, r * 98 + 12, c * 64 + 56, r * 98 + 92))
            cells.append(hard(f.convert('RGBa').resize((CW, CH), AREA).convert('RGBA')))
    return cells


def palette(images, n):
    """The n best of the Next's 512 colours for these pictures. Returns r,g,b each 0-7."""
    px = np.concatenate([np.array(i)[np.array(i)[..., 3] > 0][:, :3] for i in images])
    c, n_ = np.unique(px, axis=0, return_counts=True)
    every = np.array([(r, g, b) for r in range(8) for g in range(8) for b in range(8) if (r, g, b) not in ((5, 2, 2), (5, 2, 3))])
    d = ((c[:, None, :] - every * 255 / 7) ** 2 * (.3, .59, .11)).sum(-1) * n_[:, None]
    best, take = np.full(len(c), 1e12), []
    for _ in range(n):                          # each time the colour that helps most
        gain = np.minimum(best[:, None], d).sum(0)
        k = gain.argmin()
        if take and best.sum() - gain[k] < 1e-6 * len(px): break
        take.append(tuple(int(v) for v in every[k])); best = np.minimum(best, d[:, k])
    return take


def index(im, pal, first, back=0):
    a = np.array(im).astype(int)
    p = np.array(pal) * 255 / 7
    d = ((a[..., None, :3] - p) ** 2 * (.3, .59, .11)).sum(-1)
    k = d.argmin(-1) + first
    k[a[..., 3] < 128] = back
    err = np.sqrt(d.min(-1)[a[..., 3] >= 128].mean())
    return k.astype('uint8'), err


def save(name, a):
    open(os.path.join(OUT, name), 'wb').write(a.T.tobytes())       # column by column


def main():
    ground, things = forest()
    full = ground.copy()
    front = Image.new('RGBA', (W, H))
    for t in things:
        full.alpha_composite(t[0], (t[1], t[2]))
        front.alpha_composite(t[0], (t[1], t[2]))
    figs = figure()
    items = pic('Collectables/CollectablesSheet.png')
    dungeon = [small(pic('Isometric Dungeon -by Acasas-/PNG/' + n), 80) for n in
               ('floor 02.png', 'floor 03.png', 'column 01.png', 'wall 03.png', 'small wall 03.png', 'vase 01.png', 'rock 05.png')]
    pf, pi, pg, pd = palette(figs, 48), palette([items], 48), palette([full], 128), palette(dungeon, 128)
    for n, p in (('figure', pf), ('items', pi), ('forest', pg), ('dungeon', pd)):
        print(n, len(p), 'colours')
    al = sorted(set(pf) | set(pi) | set(pg)); print('all but the dungeon:', len(al), ' with it:', len(set(al) | set(pd)))
    pal = al
    FIRST = 9
    assert FIRST + len(pal) <= 256
    bg, e = index(full, pal, FIRST); print('forest error %.1f' % e)
    fr, _ = index(front, pal, FIRST)
    save('TRIALBG.SL2', bg); save('TRIALFR.SL2', fr)
    art = np.zeros((H, W), 'uint8')
    for i, f in enumerate(figs):
        k, e = index(f, pal, FIRST)
        x, y = i % 13 * CW, i // 13 * CH
        art[y:y + CH, x:x + CW] = k
    print('figure error %.1f' % e)
    save('TRIALART.SL2', art)
    t = ''.join('%d%d%d' % c for c in pal)
    open(os.path.join(OUT, 'TRIAL.PAL'), 'w', newline='').write(''.join(t[i:i + 240] + '\r\n' for i in range(0, len(t), 240)))

    # The hidden map. Where the feet are decides what must be drawn again over the figure.
    masks = []
    for im, x, y, *_ in things:
        m = np.zeros((H, W), bool)
        m[y:y + im.height, x:x + im.width] = np.array(im)[..., 3] > 0
        masks.append(m)
    groups, rows, bad = {}, [], 0
    for r in range(32):
        row = ''
        for c in range(40):
            fx, fy = c * 8 + 4, r * 8 + 4
            block = fx < 16 or fx > W - 16 or fy < 40 or fy > H - 8
            for im, x, y, bx, by, w, h in things:
                if abs(fx - bx) / (w + 6) + abs(fy - by) / (h + 5) < 1:
                    block = True
            if block:
                row += '#'; continue
            sl = np.s_[max(0, fy - 45):fy + 9, max(0, fx - 18):fx + 18]
            g = tuple(i for i, t in enumerate(things) if t[4] > fy and masks[i][sl].any())
            if not g:
                row += '.'; continue
            groups.setdefault(g, chr(65 + len(groups)))
            row += groups[g]
            x0 = min(things[i][1] for i in g); y0 = min(things[i][2] for i in g)
            x1 = max(things[i][1] + things[i][0].width for i in g); y1 = max(things[i][2] + things[i][0].height for i in g)
            others = np.zeros((H, W), bool)
            for i in range(len(things)):
                if i not in g: others |= masks[i]
            for i in g: others &= ~masks[i]
            box = np.zeros((H, W), bool); box[y0:y1, x0:x1] = True
            bad += others[sl][box[sl]].any()
        rows.append(row)
    open(os.path.join(OUT, 'TRIAL.MAP'), 'w', newline='').write(''.join(r + '\r\n' for r in rows))
    with open(os.path.join(OUT, 'TRIAL.BOX'), 'w', newline='') as f:
        f.write('%d\r\n' % len(groups))
        for g in groups:
            f.write('%03d%03d%03d%03d\r\n' % (min(things[i][1] for i in g), min(things[i][2] for i in g),
                    max(things[i][1] + things[i][0].width for i in g) - 1, max(things[i][2] + things[i][0].height for i in g) - 1))
    print('\n'.join(rows)); print(len(groups), 'groups;', bad, 'cells where a thing behind would be drawn in front')
    p = np.zeros((256, 3), 'uint8'); p[FIRST:FIRST + len(pal)] = np.round(np.array(pal) * 255 / 7)
    Image.fromarray(p[bg]).resize((960, 768), 0).save(os.path.join(OUT, 'bg.png'))
    Image.fromarray(p[art]).resize((960, 768), 0).save(os.path.join(OUT, 'art.png'))


main()
