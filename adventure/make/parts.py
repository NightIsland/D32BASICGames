#!/usr/bin/env python3
"""Cut what the game uses out of the art packs, and make it the game's size.

    python3 adventure/make/parts.py RESOURCES

RESOURCES is the folder with the packs. They aren't in this repository: only what this makes is,
in adventure/art, so you need this only to add something from a pack. See CREDITS.md.
"""
import os, sys
import numpy as np
from PIL import Image

ART = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'art')
R = sys.argv[1]
WOOD = '2D_Isometric_Tile_Pack/Objects/%s_object_%s.png'
CAVE = 'Isometric Dungeon -by Acasas-/PNG/%s.png'
ROOM = 'Individual PNGs/%s/%s.png'          # unzipped into RESOURCES
FOREST = 'Forest/%s/%s.png'               # the zip in Pixel Art Forest, unzipped into RESOURCES/Forest
FOLK = 'CPACKv2/'

# name in the game: file, width in the game
PARTS = {
    'pine': (WOOD % ('tree', '08'), 60), 'oak': (WOOD % ('tree', '01'), 60), 'beech': (WOOD % ('tree', '03'), 62),
    'poplar': (WOOD % ('tree', '02'), 42), 'elm': (WOOD % ('tree', '05'), 58), 'ash': (WOOD % ('tree', '07'), 54),
    'fern': (WOOD % ('bush', '02'), 40), 'palm': (WOOD % ('tree', '09'), 36), 'reed': (WOOD % ('bush', '01'), 30), 'grass': (WOOD % ('bush', '06'), 22),
    'rock': (WOOD % ('stone', '06'), 40), 'crag': (WOOD % ('stone', '05'), 52), 'boulder': (WOOD % ('stone', '02'), 40), 'cairn': (WOOD % ('stone', '08'), 46),
    'stump': (WOOD % ('stump', '03'), 36), 'dead': (WOOD % ('trunk', '06'), 44), 'tomb': (WOOD % ('tomb', '01'), 24),
    'pink': (WOOD % ('flovers_pink', '06'), 16), 'blue': (WOOD % ('flovers_blue', '12'), 15), 'yellow': (WOOD % ('flovers_yellow', '09'), 15), 'tuft': (WOOD % ('flovers_green', '03'), 14),
    'wall-left': (CAVE % 'wall 03', 74), 'wall-right': (CAVE % 'wall 01', 74), 'broken-left': (CAVE % 'wall 04', 74), 'broken-right': (CAVE % 'wall 02', 74),
    'door-shut': (CAVE % 'door 5', 74), 'door-open': (CAVE % 'door 6', 74), 'column': (CAVE % 'column 03', 40),
    'bed': (ROOM % ('Furniture', 'bed'), 66), 'table': (ROOM % ('Furniture', 'tablebig'), 62), 'stool': (ROOM % ('Furniture', 'chairsmall'), 17),
    'chair': (ROOM % ('Furniture', 'chair2'), 20), 'dresser': (ROOM % ('Furniture', 'nightstand'), 26), 'shelf': (ROOM % ('Furniture', 'library4'), 34),
    'rug': (ROOM % ('Furniture', 'rug'), 58), 'plant': (ROOM % ('Furniture', 'plant'), 28), 'lamp': (ROOM % ('Furniture', 'lamp_small'), 10),
    'planks': (ROOM % ('Floor', 'Floor'), 270),
    'bridge': (FOREST % ('Various', 'Bridge'), 124), 'rail-down': (FOREST % ('Various', 'Railing1'), 70), 'rail-up': (FOREST % ('Various', 'Railing2'), 70),
    'menhir': (FOREST % ('Stones', 'Stone1Vids'), 28), 'menhir2': (FOREST % ('Stones', 'Stone5'), 22), 'menhir3': (FOREST % ('Stones', 'Stone5Vids'), 22), 'fallen': (FOREST % ('Stones', 'Stone6Vids'), 46), 'slab': (FOREST % ('Stones', 'Stone4'), 32),
    'tree': (FOREST % ('Trees', 'Tree1'), 54), 'willow': (FOREST % ('Trees', 'Tree2'), 58), 'bluetree': (FOREST % ('Trees', 'Tree4'), 50), 'bush': (FOREST % ('Trees', 'Bush1'), 20),
    'toadstool': (FOREST % ('Plants', 'Mushroom1'), 9), 'toadstool2': (FOREST % ('Plants', 'Mushroom2'), 7),
    'bird': (FOREST % ('Animals', 'Bird3'), 10), 'crow': (FOREST % ('Animals', 'Bigbird1'), 17), 'rabbit': (FOREST % ('Animals', 'Rabbit1'), 21), 'butterfly': (FOREST % ('Animals', 'Butterfly1'), 11), 'snail': (FOREST % ('Animals', 'Snail1'), 15),
    'column2': (CAVE % 'column 01', 50), 'rubble': (CAVE % 'rock 07', 28), 'rubble2': (CAVE % 'rock 05', 34), 'urn': (CAVE % 'vase 01', 22), 'urn2': (CAVE % 'vase 03', 14), 'shards': (CAVE % 'vase 02', 24), 'web': (CAVE % 'spider web 01', 18),
    'hall-shut': (CAVE % 'door 3', 74), 'hall-open': (CAVE % 'door 4', 74),
}
# places in the farm's one sheet: left, top, right, bottom, width in the game
FARM = {'barn': (842, 0, 1023, 190, 92), 'hen': (238, 260, 276, 298, 17), 'hen2': (238, 304, 276, 342, 17), 'dog': (510, 222, 556, 270, 21), 'cow': (420, 284, 490, 346, 38),
        'hay': (416, 564, 490, 618, 38), 'hay2': (494, 564, 567, 618, 38), 'sign': (406, 644, 475, 712, 26), 'pumpkin': (163, 444, 201, 476, 20), 'corn': (162, 600, 206, 702, 22), 'plot': (120, 344, 150, 370, 17),
        'bunny': (286, 304, 326, 340, 19), 'nest': (240, 356, 280, 384, 22)}
STAIR = ('floor 01', 'floor 09', 'floor 02', 'floor 04', 'floor 05')
STONE = {'rock', 'crag', 'boulder', 'cairn', 'tomb'}
BROWN = {'table', 'stool', 'chair', 'shelf', 'dresser'}


def pic(name):
    return Image.open(os.path.join(R, name)).convert('RGBA')


def small(im, w):
    h = max(1, round(im.height * w / im.width))
    how = Image.BOX if im.width >= 2 * w else Image.LANCZOS
    a = np.array(im.convert('RGBa').resize((w, h), how).convert('RGBA'))
    a[..., 3] = np.where(a[..., 3] > 110, 255, 0)
    a[a[..., 3] == 0] = 0
    return Image.fromarray(a)


def tint(im, dark, light):
    """The same shading in other colours, from dark to light."""
    a = np.array(im).astype(float)
    g = (a[..., :3] @ (.3, .59, .11)) / 255
    lo, hi = np.percentile(g[a[..., 3] > 0], (2, 98))
    g = np.clip((g - lo) / (hi - lo + 1e-6), 0, 1)[..., None]
    a[..., :3] = np.array(dark) * (1 - g) + np.array(light) * g
    return Image.fromarray(a.astype('uint8'))


def person(name, layers):
    """A sheet of 24x40 pictures: 8 ways down, standing and 4 steps across."""
    whole = Image.new('RGBA', (576, 784))
    for f, *t in layers:
        im = pic(FOLK + f + '.png')
        whole.alpha_composite(tint(im, *t) if t else im)
    out = Image.new('RGBA', (120, 320))
    for r in range(8):
        for i, c in enumerate((0, 1, 3, 5, 7)):
            out.paste(small(whole.crop((c * 64 + 8, r * 98 + 12, c * 64 + 56, r * 98 + 92)), 24), (i * 24, r * 40))
    out.save(os.path.join(ART, name + '.png'))


def buttons():
    """Golden buttons down the front of Tansy's shirt: that is a Welsh name for the flower."""
    f = os.path.join(ART, 'tansy.png'); im = Image.open(f).convert('RGBA')
    for row, part in ((0, .5), (1, .32), (2, .2), (6, .8), (7, .68)):       # facing us, or half to us; how far across the shirt
        for i in range(5):
            red = [[x for x in range(24) for p in [im.getpixel((i * 24 + x, row * 40 + y))] if p[3] and p[0] > 1.8 * p[1] and p[0] > p[2] * 1.4 and p[2] > 25 and p[0] > 140 and abs(p[1] - p[2]) < 40] for y in range(40)]
            ys = [y for y in range(10, 24) if len(red[y]) > 3]; top = [x for x in red[ys[1]]]
            x = i * 24 + round(top[0] + part * (top[-1] - top[0]))
            for y in range(ys[0] + 1, ys[0] + 9, 3):
                im.putpixel((x, row * 40 + y), (255, 219, 73, 255)); im.putpixel((x, row * 40 + y + 1), (182, 109, 0, 255))
    im.save(f)


def main():
    os.makedirs(ART, exist_ok=True)
    for name, (f, w) in PARTS.items():
        im = pic(f)
        im = im.crop(im.getbbox())
        if name in BROWN: im = tint(im, (58, 30, 14), (206, 148, 88))
        if name in STONE: im = tint(im, (66, 66, 44), (184, 184, 150))      # colours the Next has
        small(im, w).save(os.path.join(ART, name + '.png'))
    sheet = pic('Pixel Art Farm/Farm.png')
    for name, (a, b, c, d, w) in FARM.items():
        im = sheet.crop((a, b, c, d)); im = small(im.crop(im.getbbox()), w)
        if name == 'barn': q = im.convert('RGB').quantize(12).convert('RGBA'); q.putalpha(im.getchannel('A')); im = q     # plainer
        im.save(os.path.join(ART, name + '.png'))
    for i, name in enumerate(STAIR):                    # paving, twice as wide as it is high
        im = pic(CAVE % name); w = 124 if im.width > 900 else 62
        a = np.array(im.resize((w, w // 2 + 3), Image.LANCZOS)); a[..., 3] = np.where(a[..., 3] > 110, 255, 0)
        Image.fromarray(a).save(os.path.join(ART, 'paving%d.png' % (i + 1)))
    for lid, name, up in (('BoxCoverClosed', 'chest-shut', 14), ('BoxCoverOpen', 'chest-open', 26)):
        base, top = pic(FOREST % ('Box', 'BoxBase')), pic(FOREST % ('Box', lid)); top = top.crop(top.getbbox())
        im = Image.new('RGBA', (base.width + 4, base.height + up)); im.paste(base, (0, up))
        im.alpha_composite(top, (3, 0) if up == 14 else (22, 0)); small(im.crop(im.getbbox()), 36).save(os.path.join(ART, name + '.png'))
    F, M = 'Female/', 'Male/'
    person('tansy', [(F + 'Layer1_Skin/Female_Skin_01',), (F + 'Layer2_Eyes/Female_Eyes_01',), (F + 'Layer3_Shirt/Female_Shirt_07',),
                     (F + 'Layer4_Front Hair/Female_Hair_17', (92, 34, 8), (250, 150, 50)), (F + 'Layer5_Shoes/Female_Shoes_07', (50, 24, 10), (170, 104, 54)),
                     (F + 'Layer6_Pants/Female_Pants_07', (22, 60, 40), (90, 160, 100))])
    buttons()
    person('gran', [(F + 'Layer1_Skin/Female_Skin_01',), (F + 'Layer2_Eyes/Female_Eyes_01',), (F + 'Layer3_Shirt/Female_Shirt_10', (90, 60, 120), (220, 190, 240)),
                    (F + 'Layer4_Front Hair/Female_Hair_29', (120, 120, 130), (255, 255, 255)), (F + 'Layer5_Shoes/Female_Shoes_01',),
                    (F + 'Layer6_Pants/Female_Pants_07', (60, 36, 90), (150, 110, 190))])
    person('bram', [(M + 'Layer1_Skin/Male_Skin_03',), (M + 'Layer2_Eyes/Male_Eyes_02',), (M + 'Layer3_Shirt/Male_Shirt_09', (100, 60, 10), (250, 200, 80)),
                    (M + 'Layer4_Front Hair/Male_Hair_09', (60, 30, 10), (150, 90, 40)), (M + 'Layer5_Shoes/Male_Shoes_01', (40, 20, 10), (130, 80, 40)),
                    (M + 'Layer6_Pants/Male_Pants_01', (30, 50, 90), (100, 140, 190)), ('UnisexAccessories/Unisex_Hat1',)])
    person('nell', [(F + 'Layer1_Skin/Female_Skin_02',), (F + 'Layer2_Eyes/Female_Eyes_01',), (F + 'Layer3_Shirt/Female_Shirt_04', (110, 70, 20), (250, 220, 120)),
                    (F + 'Layer4_Front Hair/Female_Hair_09', (30, 16, 10), (120, 72, 40)), (F + 'Layer5_Shoes/Female_Shoes_07', (40, 20, 10), (130, 80, 40)),
                    (F + 'Layer6_Pants/Female_Pants_04', (30, 50, 90), (100, 140, 190))])
    person('wil', [(M + 'Layer1_Skin/Male_Skin_01',), (M + 'Layer2_Eyes/Male_Eyes_02',), (M + 'Layer3_Shirt/Male_Shirt_05', (110, 20, 30), (230, 90, 80)),
                   (M + 'Layer4_Front Hair/Male_Hair_17', (110, 90, 70), (240, 230, 210)), (M + 'Layer5_Shoes/Male_Shoes_01', (40, 20, 10), (130, 80, 40)),
                   (M + 'Layer6_Pants/Male_Pants_07', (40, 40, 50), (130, 130, 150))])
    # one picture of each thing to pick up, 16x16
    s = pic('Collectables/CollectablesSheet.png')
    names = 'gem ruby sapphire amber heart key skull crown book egg scroll pearl ring bone star mushroom potion ether bomb coin'.split()
    out = Image.new('RGBA', (320, 16))
    for i in range(20):
        out.paste(s.crop((i * 16, 0, i * 16 + 16, 16)), (i * 16, 0))
    out.save(os.path.join(ART, 'items.png'))
    open(os.path.join(ART, 'items.txt'), 'w').write(' '.join(names) + '\n')


main()
