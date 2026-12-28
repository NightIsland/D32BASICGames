#!/usr/bin/env python3
"""See that every stage in HOLLOW.MAP can be flown, and find a good way through.

    python3 shooter/make/check.py [--draw]

It looks for mistakes in the letters, then for a way for the ship from the start of
stage 1 to the heart that never comes within three points of the land, with
everything that stands on it still there, and never needs the stick to do more than
it can. Of all the ways it takes the one with most room. test/run.py flies it.
"""
import os, sys

GAME = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
N = 240
X = 64                  # where the ship starts, and stays here
STEP = 4                # heights looked at, in points
LOWEST, HIGHEST = 10, 212
CLIMB = 12              # points up or down for each column, 8 frames. The stick can do 16


def stages():
    lines = open(os.path.join(GAME, 'HOLLOW.MAP')).read().split('\n')
    assert lines.pop() == '' and len(lines) == 15, 'three lines for each of five stages'
    out = []
    for s in range(5):
        f, c, t = lines[s * 3:s * 3 + 3]
        assert len(f) == len(c) == N + 1 and len(t) == N, 'stage %d: lengths %d %d %d' % (s + 1, len(f), len(c), len(t))
        f, c = [[ord(x) - 65 for x in line] for line in (f, c)]
        for i in range(N):
            assert 1 <= f[i] and 0 <= c[i] and f[i] + c[i] < 24, 'stage %d column %d: no room' % (s + 1, i + 1)
            assert t[i] in '.FRDGrHSsMm', 'stage %d column %d: what is a %s?' % (s + 1, i + 1, t[i])
            wide = 4 if t[i] == 'H' else 2 if t[i] in 'FRDGr' else 0
            if wide:
                assert i + wide <= N and len(set(f[i:i + wide])) == 1 and set(t[i + 1:i + wide]) <= {'.'}, \
                    'stage %d column %d: a %s needs %d level columns to itself' % (s + 1, i + 1, t[i], wide)
                assert s == 2 or s == 4 or f[i + wide] == f[i], 'stage %d column %d: a slope under a %s' % (s + 1, i + 1, t[i])
        out.append((f, c, t))
    assert out[4][2].count('H') == 1, 'one heart, in stage 5'
    return out


def room():
    """For each column of the whole way: the first and last row of points that are free."""
    out = []
    for s, (f, c, t) in enumerate(stages()):
        blocky = s in (2, 4)
        top = [h * 8 + (8 if not blocky and c[i + 1] > h else 0) for i, h in enumerate(c[:N])]
        low = [(29 - h) * 8 - (8 if not blocky and f[i + 1] > h else 0) - 1 for i, h in enumerate(f[:N])]
        for i, x in enumerate(t):
            for k in range(4 if x == 'H' else 2 if x in 'FRDGr' else 0):
                low[i + k] = (29 - f[i]) * 8 - (33 if x == 'H' else 17)
        out += zip(top, low)
    return out


def way():
    """The ship's y each time the land has moved a column, from the start to the heart."""
    free = room()
    end = 4 * N + stages()[4][2].index('H') - 2
    heights = range(LOWEST, HIGHEST + 1, STEP)
    # When the land has moved k columns the ship is over columns 8+k to 12+k (they count from 1)
    def cost(k, y):
        over = free[k + 7:k + 13]
        gap = min(y - max(a for a, _ in over), min(b for _, b in over) - (y + 14))
        return None if gap < 3 else 60 / gap ** 1.5 + .02 * abs(y - (max(a for a, _ in over) + min(b for _, b in over)) / 2)
    best = {70 // STEP * STEP + 2: (0, None)}
    steps = [best]
    for k in range(1, end - 12):
        now = {}
        for y in heights:
            c = cost(k, y)
            if c is None:
                continue
            for d in range(-CLIMB, CLIMB + 1, STEP):
                if y - d in best:
                    total = best[y - d][0] + c + abs(d) * .05
                    if y not in now or total < now[y][0]:
                        now[y] = (total, y - d)
        assert now, 'there is no way through stage %d, column %d' % ((k + 10) // N + 1, (k + 10) % N + 1)
        best = now
        steps.append(now)
    y = min(best, key=lambda y: best[y][0])
    path = []
    for s in reversed(steps):
        path.append(y)
        y = s[y][1]
    return path[::-1]


def main():
    path, all_ = way(), stages()
    if '--draw' in sys.argv:
        for s, (f, c, t) in enumerate(all_):
            for part in (0, 120):
                print('\nstage %d from column %d' % (s + 1, part + 1))
                for r in range(29):
                    row = ''
                    for i in range(part, part + 120):
                        k = s * N + i - 9
                        p = 0 <= k < len(path) and path[k] // 8 == r
                        thing = t[i] if t[i] in 'FRDGrH' and r == 28 - f[i] else ' '
                        row += '#' if r < c[i] or r >= 29 - f[i] else thing if thing != ' ' else '-' if p else ' '
                    print(row)
    for s, (f, c, t) in enumerate(all_):
        tight = min(29 - a - b for a, b in zip(f, c))
        print('stage %d can be flown. Tightest place %d points. Fuel tanks: %d' % (s + 1, tight * 8, t.count('F')))
        assert t.count('F') * 24 * .75 > N, 'stage %d has too little fuel: three tanks of every four must be enough' % (s + 1)
    return 0


if __name__ == '__main__':
    sys.exit(main())
