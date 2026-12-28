#!/usr/bin/env python3
"""Make Quiver's levels, and prove that every one can be cleared.

    python3 arrows/make/levels.py          check arrows/QUIVER.LEV
    python3 arrows/make/levels.py --make   make it again from shapes.txt, then check it

QUIVER.LEV is a text file, so levels can also be changed or added by hand: check
it afterwards. Each level is 15 lines of 14 characters: its name, then 14 rows.

    ^ > v <     the head of an arrow, which flies off that way
    U R D L     the rest of an arrow: the next cell towards its head is up,
                right, down or left of here
    .           empty

How a level is made: backwards. Each new arrow is put down where it could fly
off at once, past those already there. So taking them off in the opposite order
always works. The last gaps are then filled by making tails longer, as long as
the check still passes.

How it is checked: take off any arrow that can go, again and again. Taking one
off never blocks another, so the order makes no difference: if this clears the
board there is no way to get stuck, and if it doesn't, nothing can clear it.
"""
import multiprocessing, os, random, sys

HERE = os.path.dirname(os.path.abspath(__file__))
FILE = os.path.join(HERE, '..', 'QUIVER.LEV')
N = 14
STEP = [(0, -1), (1, 0), (0, 1), (-1, 0)]       # up, right, down, left
HEAD, BODY = '^>v<', 'URDL'

# name, the shape ("x by y" or one from shapes.txt), shortest arrow, longest arrow
PLAN = [
    ('FIRST', '3x3', 1, 1), ('SECOND', '4x4', 1, 1), ('QUARTET', '5x4', 1, 1),
    ('SMALL BOX', '5x5', 1, 1), ('WIDE', '8x4', 1, 1),
    ('LONGER', '4x4', 2, 3), ('TALL', '4x9', 1, 3), ('SHORTS', '6x5', 2, 2),
    ('BENDS', '6x6', 2, 4), ('DIAMOND', 'DIAMOND', 2, 4),
    ('CORNERS', '7x6', 3, 4), ('KEY', 'KEY', 2, 5), ('PLAIT', '8x7', 2, 5),
    ('BOX', '7x7', 1, 3), ('HEART', 'HEART', 2, 6),
    ('LADDER', '5x11', 2, 5), ('MOON', 'MOON', 2, 6), ('EIGHTS', '8x8', 3, 6),
    ('CROSS', 'CROSS', 2, 6), ('FULL HOUSE', '14x14', 2, 6),
    ('RIVER', '14x5', 3, 7), ('NINES', '9x9', 2, 7), ('HOUSE', 'HOUSE', 2, 7),
    ('TOWER', '7x13', 3, 7), ('TREE', 'TREE', 2, 7), ('TANGLE', '10x9', 3, 8),
    ('CUP', 'CUP', 2, 8), ('TENS', '10x10', 3, 8), ('RING', 'RING', 3, 8),
    ('CROWN', 'CROWN', 2, 8),
    ('BRAMBLE', '11x10', 3, 9), ('FISH', 'FISH', 2, 9), ('ELEVENS', '11x11', 3, 9),
    ('SHELF', '14x8', 3, 9), ('SKULL', 'SKULL', 2, 9), ('THICKET', '12x11', 3, 10),
    ('GEM', 'DIAMOND', 3, 10), ('PILLAR', '9x14', 3, 10), ('DEE', 'DEE', 3, 10),
    ('INVADER', 'INVADER', 2, 9),
    ('DOZENS', '12x12', 3, 11), ('VALENTINE', 'HEART', 3, 11), ('KNOTS', '13x12', 3, 11),
    ('TREETOP', 'TREE', 3, 12), ('MAZE', '14x11', 4, 12), ('BIG CROSS', 'CROSS', 4, 12),
    ('BRIARS', '13x13', 3, 12), ('HALO', 'RING', 4, 13), ('ROPES', '14x12', 4, 13),
    ('CORONET', 'CROWN', 3, 12),
    ('SNAKES', '14x13', 4, 15), ('OLD BONES', 'SKULL', 3, 14), ('EELS', '14x14', 4, 15),
    ('BIG FISH', 'FISH', 4, 14), ('SPAGHETTI', '14x14', 5, 18), ('BIG DEE', 'DEE', 5, 16),
    ('CROWDED', '14x14', 2, 9), ('ATTACK', 'INVADER', 3, 14), ('LAST KNOT', '14x14', 3, 22),
    ('DRAGON', 'DRAGON', 2, 12),
]


# ---- making ----

def shapes():
    out, name = {}, None
    for line in open(os.path.join(HERE, 'shapes.txt')):
        line = line.rstrip('\n')
        if line.startswith('='):
            name = line[2:]
            out[name] = set()
            y = 0
        elif line and name:
            assert len(line) == N, (name, line)
            out[name] |= {(x, y) for x, c in enumerate(line) if c == '#'}
            y += 1
    return out


def ray(cell, d):
    """The cells an arrowhead passes on its way off the board."""
    x, y = cell
    while True:
        x, y = x + STEP[d][0], y + STEP[d][1]
        if not (0 <= x < N and 0 <= y < N):
            return
        yield x, y


def rounds(arrows):
    """Take off everything that can go, again and again. An arrow is (cells from
    tail to head, direction). Gives how many went each time, or None if stuck."""
    full = {c for cells, _ in arrows for c in cells}
    left, out = list(arrows), []
    while left:
        go = [a for a in left if not any(c in full for c in ray(a[0][-1], a[1]))]
        if not go:
            return None
        for a in go:
            full -= set(a[0])
        left = [a for a in left if a not in go]
        out.append(len(go))
    return out


def build(mask, lo, hi, rnd):
    empty, full, arrows = set(mask), set(), []
    while empty:
        spots = [(c, d) for c in sorted(empty) for d in range(4)
                 if not any(q in full for q in ray(c, d))]
        rnd.shuffle(spots)
        # Deep inside first, or the outside closes round cells nothing can leave
        spots.sort(key=lambda s: -len(list(ray(*s))) + rnd.random() * 5)
        for head, d in spots:
            want, path = rnd.randint(lo, hi), [head]
            banned = set(ray(head, d))
            if want > 1:
                path.append((head[0] - STEP[d][0], head[1] - STEP[d][1]))
                if path[1] not in empty:
                    continue
                while len(path) < want:
                    x, y = path[-1]
                    near = [(x + a, y + b) for a, b in STEP]
                    near = [c for c in near if c in empty and c not in path and c not in banned]
                    if not near:
                        break
                    path.append(rnd.choice(near))
            if len(path) >= lo:
                break
        else:
            break
        arrows.append((path[::-1], d))
        empty -= set(path)
        full |= set(path)
    more = hi > 1
    while more and empty:                       # longer tails into the gaps
        more = False
        for i in rnd.sample(range(len(arrows)), len(arrows)):
            cells, d = arrows[i]
            if len(cells) < 2:
                continue
            x, y = cells[0]
            for a, b in rnd.sample(STEP, 4):
                c = (x + a, y + b)
                if c in empty and c not in ray(cells[-1], d):
                    trial = arrows[:i] + [([c] + cells, d)] + arrows[i + 1:]
                    if rounds(trial):
                        arrows, more = trial, True
                        empty.discard(c)
                        break
    return arrows, len(empty)


def one(job):
    """One level's 15 lines: the best of 150 tries."""
    n, name, mask, lo, hi = job
    best = None
    for seed in range(150):
        arrows, gaps = build(mask, lo, hi, random.Random(n * 1000 + seed))
        r = rounds(arrows)
        # Good: no gaps, a long chain, few that can go at the start, all four ways
        score = (-6 * gaps + 3 * len(r) - 20 * r[0] / len(arrows)
                 + 4 * len({d for _, d in arrows}))
        if best is None or score > best[0]:
            best = (score, arrows)
    rows = [['.'] * N for _ in range(N)]
    for cells, d in best[1]:
        for a, b in zip(cells, cells[1:]):
            rows[a[1]][a[0]] = BODY[STEP.index((b[0] - a[0], b[1] - a[1]))]
        rows[cells[-1][1]][cells[-1][0]] = HEAD[d]
    return [name.ljust(N)] + [''.join(r) for r in rows]


def make():
    pics, jobs = shapes(), []
    for n, (name, shape, lo, hi) in enumerate(PLAN):
        if shape in pics:
            mask = pics[shape]
        else:
            w, h = map(int, shape.split('x'))
            x0, y0 = (N - w) // 2, (N - h) // 2
            mask = {(x, y) for x in range(x0, x0 + w) for y in range(y0, y0 + h)}
        jobs.append((n, name, mask, lo, hi))
    with multiprocessing.Pool() as pool:
        levels = pool.map(one, jobs, chunksize=1)
    open(FILE, 'w', newline='').write(''.join(l + '\r\n' for level in levels for l in level))


# ---- checking: from the file alone ----

def read(rows):
    """The arrows in 14 rows of text. Complains about anything that isn't one."""
    at = {(x, y): ch for y, row in enumerate(rows) for x, ch in enumerate(row) if ch != '.'}
    into = {}
    for (x, y), ch in at.items():
        assert ch in HEAD + BODY, 'strange letter %r at %d,%d' % (ch, x, y)
        if ch in BODY:
            d = STEP[BODY.index(ch)]
            to = (x + d[0], y + d[1])
            assert to in at, 'the arrow at %d,%d leads nowhere' % (x, y)
            assert to not in into, 'two arrows meet at %d,%d' % to
            into[to] = (x, y)
    arrows, seen = [], 0
    for c, ch in at.items():
        if ch in HEAD:
            d, cells = HEAD.index(ch), [c]
            while cells[-1] in into:
                cells.append(into[cells[-1]])
            seen += len(cells)
            if len(cells) > 1:
                assert at[cells[1]] == BODY[d], 'the head at %d,%d is crooked' % c
            arrows.append((cells[::-1], d))
    assert seen == len(at), 'there is a loop with no head'
    return arrows


def check():
    data = open(FILE, newline='').read()
    lines = data.split('\r\n')
    assert lines.pop() == '' and len(lines) % (N + 1) == 0, 'not 15 lines a level'
    assert all(len(l) == N for l in lines), 'a line is not 14 characters'
    total = 0
    print(' n name           arrows longest gone-in free-at-start')
    for i in range(0, len(lines), N + 1):
        n = i // (N + 1) + 1
        try:
            arrows = read(lines[i + 1:i + 1 + N])
            r = rounds(arrows)
            assert r, 'it can not be cleared'
            assert len(lines[i].rstrip()) <= 10, 'the name is too long'
            assert len(arrows) <= 200, 'too many arrows'
        except AssertionError as e:
            sys.exit('LEVEL %d: %s' % (n, e))
        print('%2d %s %6d %7d %7d %d' % (n, lines[i], len(arrows),
                                         max(len(c) for c, _ in arrows), len(r), r[0]))
        total += 1
    print('All %d levels can be cleared.' % total)


if __name__ == '__main__':
    if '--make' in sys.argv:
        make()
    check()
