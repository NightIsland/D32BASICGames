#!/usr/bin/env python3
"""Write the five stages, shooter/HOLLOW.MAP.

    python3 shooter/make/stages.py

Three lines for each stage: the floor, the roof and what is there, a letter for each
column of tiles. For the floor and the roof A is nothing, B one tile high, C two...
There are 240 columns, and the 241st letter is the next stage's first, so the game
can see whether the land goes up or down there. The things are

    F fuel   R rocket   r rocket that only flies from the second moon on
    D dish   G gun      S s saucers, high and low    M m meteors, high and low
    H the heart

The land here is grown by random numbers within the limits given for each stage, always
the same ones. You can change the letters in HOLLOW.MAP by hand instead: run
make/check.py after either, to see that every stage can still be flown.
"""
import os, random

GAME = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
N = 240


def rolling(rnd, floor, roof, gap, still, start):
    """Land with slopes. floor and roof are (lowest, highest); gap is the least
    room between them; still is how likely it is to go on level."""
    def slope(at, low, high):
        """How far to go, up or down, and mostly back towards the middle."""
        up = rnd.random() < (high - at) / max(1, high - low)
        return (1 if up else -1), rnd.randrange(1, 7)

    f, c = [start[0]] * 12, [start[1]] * 12
    df = dc = nf = nc = 0                   # which way each is going, and for how long
    while len(f) < N + 1:
        if nf <= 0:                         # level ground after every slope, for things to stand on
            df, nf = slope(f[-1], *floor) if df == 0 and rnd.random() > still else (0, rnd.randrange(2, 6))
        if nc <= 0:
            dc, nc = slope(c[-1], *roof) if rnd.random() > still else (0, rnd.randrange(2, 6))
        nf, nc = nf - 1, nc - 1
        a = max(floor[0], min(floor[1], f[-1] + df))
        b = max(roof[0], min(roof[1], c[-1] + dc))
        if 29 - a - b < gap:                # too tight: the roof gives way, or else the floor
            b = max(roof[0], c[-1] - 1)
            if 29 - a - b < gap:
                a = f[-1] - 1
        if b == c[-1]:                      # as far as it goes: level for a while
            dc = 0
        f.append(a)
        c.append(b)
    return f, c


def blocks(rnd, floor, roof, gap, wide, start, step=9):
    """Land in blocks. step is the most it goes up or down at once."""
    f, c = [start[0]] * 12, [start[1]] * 12
    while len(f) < N + 1:
        w = rnd.randrange(*wide)
        while True:
            nf, nc = rnd.randint(*floor), rnd.randint(*roof)
            if 29 - nf - nc >= gap and abs(nf - f[-1]) <= step and abs(nc - c[-1]) <= step and nf != f[-1]:
                break
        f += [nf] * w
        c += [nc] * w
    return f[:N + 1], c[:N + 1]


def things(rnd, f, ground, every, air, times, first=16):
    """Stand things on level places, and send others through the air at the times given."""
    t = ['.'] * N
    i, k = first, 0
    while i < N - 3:
        if f[i] == f[i + 1] == f[i + 2] and f[i] == f[i - 1]:
            t[i] = ground[k % len(ground)]
            k += 1
            i += rnd.randrange(*every)
        else:
            i += 1
    for k, i in enumerate(times):
        while t[i] != '.' or t[i - 1] != '.':
            i += 1
        t[i] = air[k % len(air)]
    return t


def more(seed, f, t, ground, room, air, times):
    """More danger for a stage that is made: things in the gaps, at least room columns from
    their neighbours, and more through the air."""
    rnd = random.Random(seed)
    for k, i in enumerate(times):
        while t[i] != '.' or t[i - 1] != '.':
            i += 1
        t[i] = air[k % len(air)]
    k = 0
    for i in range(34, N - 6):              # a quiet start, for a ship that begins here
        if f[i - 1] == f[i] == f[i + 1] == f[i + 2] and set(t[i - room:i + room + 1]) <= set('.SsMm') \
                and set(t[i - 1:i + 2]) == {'.'} and rnd.random() < .8:
            t[i] = ground[k % len(ground)]
            k += 1


def trains(t, letter, many, apart, times):
    """Machines that come in a row, one behind the other: more of them on the screen at once."""
    for i in times:
        for k in range(many):
            while t[i] != '.' or t[i - 1] in 'FRDGrH':
                i += 1
            t[i] = letter
            i += apart


def stages():
    rnd = random.Random(1982)
    out = []
    # 1 The ridge: hills under the stars. Rockets to begin with, saucers before long
    f, c = rolling(rnd, (3, 13), (0, 0), 14, .3, (4, 0))
    out.append((f, c, things(rnd, f, 'FrFRFDFRF' + 'FRFRFDFRF' * 4, (4, 7), 'Ss', range(120, 230, 18))))
    more(1, f, out[-1][2], 'R', 2, 'S', range(44, 120, 15))
    # 2 The caverns: a roof as well, and saucers all the way
    f, c = rolling(rnd, (3, 11), (2, 9), 12, .35, (4, 2))
    out.append((f, c, things(rnd, f, 'FRFrFDFRF', (4, 8), 'SsS', range(24, 230, 15))))
    more(2, f, out[-1][2], 'R', 2, 'sS', range(62, 230, 30))
    # 3 The works: towers, with guns on them, and the first two meteors
    f, c = blocks(rnd, (3, 17), (1, 3), 10, (5, 9), (4, 1))
    out.append((f, c, things(rnd, f, 'FGFRFDFG', (6, 9), 'S', range(70, 230, 34))))
    more(3, f, out[-1][2], 'GR', 3, 'sSsmSsm', (24, 50, 92, 128, 154, 180, 206))
    trains(out[-1][2], 's', 3, 4, (60, 112, 166, 214))
    # 4 The vault: a winding way, and meteors along it
    f, c = rolling(rnd, (4, 14), (4, 14), 10, .3, (6, 4))
    out.append((f, c, things(rnd, f, 'FFDFrFR', (6, 10), 'MmmM', range(26, 230, 17))))
    trains(out[-1][2], 'S', 4, 4, (36, 84, 134, 184, 212))
    # 5 The heart: a tunnel cut in steps, then a hall with the heart in it
    f, c = blocks(rnd, (3, 17), (3, 17), 9, (8, 12), (5, 4), 6)
    k = next(i for i in range(150, 0, -1) if f[i] != f[i - 1])  # from the start of a block
    f[k:], c[k:] = [4] * (N + 1 - k), [3] * (N + 1 - k)
    for i, h in ((156, 7), (168, 5), (180, 9), (192, 6)):   # this part comes round again
        f[i:i + 9] = [h] * 9
    t = things(rnd, f, 'FFrFGFFR', (5, 9), 'S', (160, 178))
    for i in range(204, N):
        t[i] = '.'
    t[214] = 'H'
    trains(t, 's', 5, 4, (30, 66, 102, 156))
    out.append((f, c, t))
    for i in range(4):                      # one stage's last column looks on to the next
        out[i][0][N], out[i][1][N] = out[i + 1][0][0], out[i + 1][1][0]
    out[4][0][N], out[4][1][N] = out[4][0][150], out[4][1][150]
    return out


if __name__ == '__main__':
    with open(os.path.join(GAME, 'HOLLOW.MAP'), 'w', newline='\n') as o:
        for f, c, t in stages():
            o.write(''.join(chr(65 + h) for h in f) + '\n' + ''.join(chr(65 + h) for h in c) + '\n' + ''.join(t) + '\n')
    print('wrote HOLLOW.MAP')
