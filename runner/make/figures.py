"""The people of Wren, drawn as jointed figures.

A figure is a list of angles: how far each thigh, knee, arm and elbow is bent. Each part is
drawn eight times too big, reduced to points, and shaded along its lower right edge. Then the
whole figure gets a dark line round it. So every picture of a run has the same legs, and a new
pose is one more line of numbers.

Figures are 32 across and 48 down, facing right, in three rows of two sprites: head, body and
legs. The hips are always at the same place, so any body goes with any legs.
"""
import math
from PIL import Image, ImageDraw

S = 8
HIP = (15, 31)
OUTLINE = (16, 14, 34)


class Figure:
    def __init__(self, w=32, h=48, ox=0):
        self.w, self.h, self.ox = w, h, ox
        self.px = {}

    def part(self, draw, colour, shade=None, light=None):
        """draw(d, scale) draws the part in white. It goes on in front of what is there."""
        im = Image.new('L', (self.w * S, self.h * S))
        draw(ImageDraw.Draw(im))
        im = im.resize((self.w, self.h), Image.BOX)
        on = {(x, y) for y in range(self.h) for x in range(self.w) if im.getpixel((x, y)) > 118}
        shade = shade or tuple(int(c * .62) for c in colour)
        for x, y in on:
            c = colour
            if (x + 1, y) not in on or (x, y + 1) not in on:
                c = shade
            elif light and ((x - 1, y) not in on or (x, y - 1) not in on):
                c = light
            self.px[x, y] = c

    def limb(self, pts, r, colour, r2=None, **k):
        """A bone from point to point, r thick at the start and r2 at the end."""
        r2 = r2 or r
        pts = [((x + self.ox) * S, y * S) for x, y in pts]

        def go(d):
            n = len(pts) - 1
            for i in range(n):
                (x0, y0), (x1, y1) = pts[i:i + 2]
                for j in range(25):
                    t = j / 24
                    q = (r + (r2 - r) * (i + t) / n) * S
                    x, y = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t
                    d.ellipse([x - q, y - q, x + q, y + q], fill=255)
        self.part(go, colour, **k)

    def shape(self, pts, colour, **k):
        self.part(lambda d: d.polygon([((x + self.ox) * S, y * S) for x, y in pts], fill=255), colour, **k)

    def ball(self, x, y, rx, ry, colour, **k):
        x += self.ox
        self.part(lambda d: d.ellipse([(x - rx) * S, (y - ry) * S, (x + rx) * S, (y + ry) * S], fill=255), colour, **k)

    def dot(self, x, y, colour):
        self.px[x + self.ox, y] = colour

    def done(self, outline=OUTLINE):
        """Put the line round it, and give the points as {(x, y): colour}."""
        out = dict(self.px)
        for x, y in self.px:
            for p in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                if p not in self.px and 0 <= p[0] < self.w and 0 <= p[1] < self.h:
                    out[p] = outline
        return out


def bend(x, y, a, n):
    """The point n away from x,y at angle a: 0 is down, 90 forward."""
    return x + n * math.sin(math.radians(a)), y + n * math.cos(math.radians(a))


def leg(f, a, k, trouser, boot, thigh=7.5, shin=7.5, fat=1):
    knee = bend(*HIP, a, thigh)
    foot = bend(*knee, a - k, shin)
    f.limb([HIP, knee], 2.9 * fat, trouser, 2.4 * fat)
    f.limb([knee, foot], 2.4 * fat, trouser, 1.9 * fat)
    mid = ((knee[0] + foot[0]) / 2, (knee[1] + foot[1]) / 2)
    f.limb([mid, foot], 2.3 * fat, boot, 2 * fat)
    f.limb([foot, bend(*foot, a - k + 78, 3.2)], 1.8 * fat, boot, 1.3 * fat)
    return foot[1] + 1.8 * fat


def arm(f, sx, sy, a, k, sleeve, skin, up=6, low=6, fat=1):
    elbow = bend(sx, sy, a, up)
    hand = bend(*elbow, a + k, low)
    f.limb([(sx, sy), elbow], 2.1 * fat, sleeve, 1.8 * fat)
    f.limb([elbow, hand], 1.7 * fat, skin, 1.5 * fat)
    return hand


# ---- Wren ------------------------------------------------------------------------------

SKIN, HAIR = (244, 182, 130), (104, 48, 20)
TUNIC, TUNICLT = (32, 160, 150), (100, 220, 200)
SCARF, SCARFLT = (232, 40, 28), (255, 120, 60)
TROUSER, BOOT, STAFF = (230, 206, 160), (130, 72, 28), (236, 188, 84)
FAR = .68                       # how dark the arm and leg on the far side are


def dark(c, k=FAR):
    return tuple(int(v * k) for v in c)


# Six pictures of one leg in a run: thigh, knee. The other leg is three pictures behind
RUN = [(42, 12), (16, 22), (-22, 14), (-34, 72), (2, 104), (44, 72)]
# The arms swing against the legs: shoulder, elbow
SWING = [(-46, 70), (-26, 62), (12, 58), (40, 74), (22, 70), (-14, 64)]


def wren_head(flutter):
    f = Figure()
    for i, (dy, r) in enumerate(((0, 2.2), (1, 1.6))):       # the scarf, flying behind
        w = (-1, 1)[flutter]
        f.limb([(13, 14 + dy), (8, 13 + dy + w), (4, 14 + dy - w * 1.2), (0.6, 12.4 + dy * 2 + w)], r, (SCARF, dark(SCARF, .8))[i], 1.1)
    f.limb([(10, 5), (6.5, 6 + flutter), (3.5, 9 - flutter)], 2.4, HAIR, 1.1)          # her hair, tied back
    f.ball(15, 7.4, 6.1, 6, HAIR, light=(160, 84, 40))
    f.shape([(14, 5), (20.6, 5.2), (21, 10.5), (18, 13.2), (14.5, 12.6), (13.4, 8)], SKIN)
    f.ball(14.5, 4.2, 5.4, 2.7, HAIR, light=(160, 84, 40))
    f.limb([(10, 6.4), (19.8, 5.4)], .8, SCARFLT)
    f.dot(18, 8, (24, 20, 40)); f.dot(18, 9, (24, 20, 40)); f.dot(21, 9, SKIN); f.dot(19, 12, (190, 100, 80))
    f.limb([(12, 14.4), (18.5, 14.4)], 1.9, SCARF, light=SCARFLT)
    return f.done()


def wren_body(near, far, staff=None, lean=2.5, w=32, ox=0):
    f = Figure(w=w, ox=ox)
    sx, sy = HIP[0] + lean, 18.4
    far_hand = arm(f, sx + 1, sy, *far, dark(TUNIC), dark(SKIN))
    if staff == 'thrust':
        f.limb([(8, 23.6), (60, 22.2)], .95, STAFF, light=(255, 240, 160))
        f.limb([(57, 22.3), (60.6, 22.2)], 1.7, (120, 200, 255), light=(240, 255, 255))
    f.shape([(sx - 5, 15.4), (sx + 4.4, 15.4), (sx + 5, 21), (HIP[0] + 4.4, 29), (HIP[0] + 5.4, 34), (HIP[0] - 5.6, 34), (HIP[0] - 4, 28)],
            TUNIC, light=TUNICLT)
    f.limb([(HIP[0] - 3.4, 28.4), (HIP[0] + 4, 28.4)], 1, (126, 70, 30))
    if staff == 'run':
        f.limb([(3, 27.5), (30, 19)], .95, STAFF, light=(255, 240, 160))
    if staff == 'wind':
        f.limb([(1, 25.5), (30, 22)], .95, STAFF, light=(255, 240, 160))
    arm(f, sx - 1, sy + .4, *near, TUNIC, SKIN)
    return f


def wren_legs(a, b):
    f = Figure()
    low = max(leg(f, *b, dark(TROUSER), dark(BOOT)), leg(f, *a, TROUSER, BOOT))
    f.shape([(HIP[0] - 4.6, 30), (HIP[0] + 4.8, 30), (HIP[0] + 6, 35), (HIP[0] - 6.4, 35.4)], TUNIC)   # the tunic's skirt
    return f.done(), low


def band(px, y0, y1, x0=0, x1=32):
    """Cut one row out of a figure, as sprites 16 across."""
    return [{(x - i, y - y0): c for (x, y), c in px.items() if y0 <= y < y1 and i <= x < i + 16} for i in range(x0, x1, 16)]


def wren():
    """Pictures 0 to 39, and how far the figure is above the ground in each step of the run."""
    out, bob = [], []
    for k in (0, 1):
        out += band(wren_head(k), 0, 16)
    for i in range(6):
        out += band(wren_body(SWING[i], SWING[(i + 3) % 6], 'run').done(), 16, 32)
    for i in range(6):
        px, low = wren_legs(RUN[i], RUN[(i + 3) % 6])
        out += band(px, 32, 48)
        bob.append(round(48 - low))
    out += band(wren_body((62, 62), (-50, 40), 'run').done(), 16, 32)            # in the air
    out += band(wren_legs((62, 88), (18, 82))[0], 32, 48)                       # going up: knees tucked
    out += band(wren_legs((38, 26), (-8, 38))[0], 32, 48)                       # coming down: reaching
    out += band(wren_body((-60, 96), (30, 60), 'wind', 1).done(), 16, 32)
    thrust = wren_body((74, 12), (58, 40), 'thrust', 4.5, w=64).done()
    out += band(thrust, 16, 32) + band(thrust, 16, 32, 32, 64)
    return out, bob


# ---- The Marrow King's men: one kind in each place. They face left ------------------------
# Their coats are drawn in magenta, only to mark them: art.py gives them four colours that the game
# can change

COAT, COATLT = (160, 0, 160), (255, 0, 255)
COAT_SHADES = (67, 104, 160, 255)       # far and in shade; in shade, or the far arm; coat; its lit edge

KINDS = [
    dict(legs=(84, 74, 70), boot=(60, 40, 30), hat='hood', hatc=(96, 60, 36), weapon='club', skin=(226, 160, 116)),
    dict(legs=(104, 78, 50), boot=(60, 42, 30), hat='antler', hatc=(120, 92, 60), weapon='axe', skin=(214, 150, 110)),
    dict(legs=(120, 130, 160), boot=(80, 70, 80), hat='fur', hatc=(196, 200, 220), weapon='axe', skin=(230, 170, 140)),
    dict(legs=(80, 84, 110), boot=(50, 50, 76), hat='helm', hatc=(150, 160, 190), weapon='sword', skin=(210, 150, 110)),
]


def foe(k):
    """Sixteen pictures: head, body ready, body striking, weapon, three steps, three spare."""
    def head():
        f = Figure()
        c = k['hatc']
        f.ball(16, 8.2, 6, 6.2, c)
        if k['hat'] == 'helm':
            f.ball(16.4, 7.6, 6.4, 6.4, c, light=(226, 236, 255))
            f.limb([(18, 9), (22.4, 9)], 1, (20, 16, 30))
            f.limb([(15, 1.6), (9, 1.6), (6, 6)], 1.8, (224, 40, 40), 1.1)
            f.limb([(20.6, 9.6), (20.6, 13)], .6, (20, 16, 30))
        else:
            f.shape([(15, 5), (21.4, 5.6), (21.8, 11), (19, 14), (15, 13.4)], k['skin'])
            f.dot(19, 8, (30, 16, 20)); f.dot(20, 7, (60, 30, 20)); f.dot(19, 7, (60, 30, 20)); f.dot(22, 9, k['skin'])
            if k['hat'] == 'hood':
                f.limb([(21, 4.4), (15, 2.8), (10, 7), (11, 13)], 2.2, c, light=(150, 100, 60))
                f.limb([(16, 12.4), (20.6, 11.8)], 1.5, (70, 40, 24))
            if k['hat'] == 'antler':
                f.limb([(20.6, 4.4), (14, 3.6), (10.4, 8), (11, 13)], 2, c)
                f.limb([(13, 3), (10, 1), (8, 1.4)], .8, (236, 220, 180)); f.limb([(17, 3), (19, .8), (22, 1)], .8, (236, 220, 180))
                f.limb([(15.6, 12.6), (20.6, 12)], 1.7, (170, 90, 30))
            if k['hat'] == 'fur':
                f.limb([(21, 4), (15, 3), (10.4, 7), (11, 13.6)], 2.7, c, light=(255, 255, 255))
                f.limb([(16, 13), (20.8, 12)], 1.6, (240, 240, 250))
        return f.done()

    def body(strike):
        f = Figure(w=48)
        a, b = ((104, 10), (80, 14)) if strike else ((36, 104), (24, 92))
        hand = arm(f, 18, 19, *b, dark(COAT), dark(k['skin']), fat=1.15)
        f.shape([(9.6, 15.4), (21.4, 15.4), (22, 22), (20.6, 34), (9, 34), (9.4, 24)], COAT, light=COATLT)
        f.limb([(10, 28.6), (20.4, 28.6)], 1.1, (60, 36, 24))
        hand = arm(f, 14.6, 19.4, *a, COAT, k['skin'], fat=1.2)
        steel, wood = (206, 220, 240), (140, 88, 40)
        x, y = hand
        tip = (x + 17, y - 1) if strike else (x + 9, y - 7)
        if k['weapon'] == 'club':
            f.limb([(x - 2, y + 1), tip], 1.1, wood, 2.8, light=(200, 140, 70))
        elif k['weapon'] == 'axe':
            f.limb([(x - 3, y + 1), tip], .9, wood)
            f.ball(tip[0] - 1.5, tip[1] + (1.6 if strike else 1), 2.8, 3.4, steel, light=(255, 255, 255))
        else:
            f.limb([(x, y), tip], 1.2, steel, .7, light=(255, 255, 255))
            f.limb([(x + 1, y - 2.4), (x + 1.4, y + 2.4)], .8, (240, 200, 70))
        return f.done()

    def legs(a, b):
        f = Figure()
        leg(f, *b, dark(k['legs']), dark(k['boot']), fat=1.15)
        leg(f, *a, k['legs'], k['boot'], fat=1.15)
        f.shape([(9.4, 30), (20.6, 30), (21.6, 36), (8.6, 36.4)], COAT)
        return f.done()

    out = band(head(), 0, 16) + band(body(False), 16, 32)
    hit = body(True)
    out += band(hit, 16, 32) + band(hit, 16, 32, 32, 48)
    for a, b in (((26, 8), (-24, 10)), ((4, 6), (6, 40)), ((-22, 10), (26, 10))):
        out += band(legs(a, b), 32, 48)
    return out + [{}] * (16 - len(out))
