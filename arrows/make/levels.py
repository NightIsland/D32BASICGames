#!/usr/bin/env python3
"""Make Quiver's levels, and prove that every one can be cleared.

    python3 arrows/make/levels.py          check arrows/QUIVER.LEV
    python3 arrows/make/levels.py --make   make levels 21 to 60 again, then check it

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

Then the board is made harder: again and again, take a few arrows that are side by
side off it, fill the space some other way, and keep the change if the level can still
be cleared and is harder. score() says what counts as hard.

How it is checked: take off any arrow that can go, again and again. Taking one
off never blocks another, so the order makes no difference: if this clears the
board there is no way to get stuck, and if it doesn't, nothing can clear it.
"""
import functools, multiprocessing, os, random, sys

HERE = os.path.dirname(os.path.abspath(__file__))
FILE = os.path.join(HERE, '..', 'QUIVER.LEV')
N = 14
STEP = [(0, -1), (1, 0), (0, 1), (-1, 0)]       # up, right, down, left
HEAD, BODY = '^>v<', 'URDL'
TRIES = 5000                                    # changes to try on the last level, fewer before

# Levels 1 to 20 teach the game. --make leaves them as they are in the file.
KEEP = 20
# From there: name, the shape ("x by y" or one from shapes.txt), shortest arrow, longest
PLAN = [
    ('RIVER', '14x6', 4, 10), ('NINES', '9x9', 4, 10), ('HOUSE', 'HOUSE', 3, 10),
    ('TOWER', '8x13', 4, 11), ('TREE', 'TREE', 3, 10), ('TANGLE', '10x10', 4, 11),
    ('CUP', 'CUP', 3, 11), ('TENS', '11x10', 4, 12), ('RING', 'RING', 4, 12),
    ('CROWN', 'CROWN', 3, 12),
    ('BRAMBLE', '12x10', 4, 13), ('FISH', 'FISH', 3, 12), ('ELEVENS', '11x11', 4, 13),
    ('SHELF', '14x9', 4, 13), ('SKULL', 'SKULL', 3, 13), ('THICKET', '12x11', 4, 14),
    ('GEM', 'DIAMOND', 4, 14), ('PILLAR', '10x14', 4, 14), ('DEE', 'DEE', 4, 14),
    ('INVADER', 'INVADER', 3, 13),
    ('DOZENS', '12x12', 4, 15), ('VALENTINE', 'HEART', 4, 14), ('KNOTS', '13x12', 4, 15),
    ('TREETOP', 'TREE', 4, 14), ('MAZE', '14x12', 5, 16), ('BIG CROSS', 'CROSS', 4, 16),
    ('BRIARS', '13x13', 4, 16), ('HALO', 'RING', 4, 16), ('ROPES', '14x12', 4, 17),
    ('CORONET', 'CROWN', 4, 15),
    ('SNAKES', '14x13', 4, 18), ('OLD BONES', 'SKULL', 4, 16), ('EELS', '14x14', 5, 18),
    ('BIG FISH', 'FISH', 4, 16), ('SPAGHETTI', '14x14', 6, 20), ('BIG DEE', 'DEE', 4, 18),
    ('CROWDED', '14x14', 3, 12), ('ATTACK', 'INVADER', 4, 15), ('LAST KNOT', '14x14', 5, 26),
    ('DRAGON', 'DRAGON', 3, 14),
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


@functools.lru_cache(None)
def ray(cell, d):
    """The cells an arrowhead passes on its way off the board."""
    (x, y), (a, b), out = cell, STEP[d], []
    while 0 <= x + a < N and 0 <= y + b < N:
        x, y = x + a, y + b
        out.append((x, y))
    return tuple(out)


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
    ways = {}                                   # cells some arrow must fly over
    while empty:
        spots = [(c, d) for c in sorted(empty) for d in range(4)
                 if not any(q in full for q in ray(c, d))]
        rnd.shuffle(spots)
        # Deep inside first, or the outside closes round cells nothing can leave
        spots.sort(key=lambda s: -len(ray(*s)) + rnd.random() * 5)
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
                    # Wind round the others: get in their way, or keep close to them
                    path.append(max(near, key=lambda c: rnd.random() * 3 + 2 * min(2, ways.get(c, 0))
                                    + sum((c[0] + a, c[1] + b) in full for a, b in STEP)))
            if len(path) >= lo:
                break
        else:
            break
        arrows.append((path[::-1], d))
        empty -= set(path)
        full |= set(path)
        for c in ray(head, d):
            ways[c] = ways.get(c, 0) + 1
    return stretch(arrows, empty, rnd)


def stretch(arrows, empty, rnd):
    """Make tails longer, into the gaps. Gives the arrows and how many gaps are left."""
    empty, more = set(empty), True
    while more and empty:
        more = False
        for i in rnd.sample(range(len(arrows)), len(arrows)):
            cells, d = arrows[i]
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


def luck(arrows):
    """How much guessing helps: the share of the arrows left that could go, on
    average, all the way through. Low means that the order matters."""
    full = {c for cells, _ in arrows for c in cells}
    left, share = list(arrows), []
    while len(left) > 2:
        go = [a for a in left if not any(c in full for c in ray(a[0][-1], a[1]))]
        share.append(len(go) / len(left))
        full -= set(go[0][0])
        left.remove(go[0])
    return sum(share) / max(1, len(share))


def bends(cells):
    way = [(b[0] - a[0], b[1] - a[1]) for a, b in zip(cells, cells[1:])]
    return sum(a != b for a, b in zip(way, way[1:]))


def wrapped(arrows):
    """How many arrows have another one going round them, on three sides or four."""
    whose = {c: n for n, (cells, _) in enumerate(arrows) for c in cells}
    count = 0
    for n, (cells, _) in enumerate(arrows):
        sides = {}
        for x, y in cells:
            for d, (a, b) in enumerate(STEP):
                other = whose.get((x + a, y + b), n)
                if other != n:
                    sides.setdefault(other, set()).add(d)
        count += any(len(v) > 2 for v in sides.values())
    return count


def waiting(arrows):
    """The most arrows that any one arrow is in the way of."""
    whose = {c: n for n, (cells, _) in enumerate(arrows) for c in cells}
    count = [0] * len(arrows)
    for cells, d in arrows:
        for n in {whose[c] for c in ray(cells[-1], d) if c in whose}:
            count[n] += 1
    return max(count)


def alike(arrows):
    """How many cells touch another arrow of the same colour. The game numbers the
    arrows by where their tails are, row by row, and has eight colours in turn."""
    colour = {}
    for n, (cells, _) in enumerate(sorted(arrows, key=lambda a: a[0][0][::-1])):
        for c in cells:
            colour[c] = (n + 1) % 8, n
    return sum(1 for (x, y), (k, n) in colour.items() for a, b in ((1, 0), (0, 1))
               if (x + a, y + b) in colour and colour[x + a, y + b][0] == k
               and colour[x + a, y + b][1] != n)


def score(arrows, gaps):
    """How good a level is. High: it is full, the order matters, and the arrows
    go round each other, stand in the way of many, and have plenty of bends."""
    r, n = rounds(arrows), len(arrows)
    return (-6 * gaps + 4 * len(r) - 250 * luck(arrows) - 3 * r[0] + 60 * wrapped(arrows) / n
            + 2 * waiting(arrows) + 5 * sum(bends(c) for c, _ in arrows) / n - alike(arrows))


def change(arrows, mask, lo, hi, rnd):
    """Take out an arrow and one or two beside it, and fill the space another way."""
    whose = {c: n for n, (cells, _) in enumerate(arrows) for c in cells}
    first = rnd.randrange(len(arrows))
    near = sorted({whose[x + a, y + b] for x, y in arrows[first][0] for a, b in STEP
                   if (x + a, y + b) in whose} - {first})
    out = {first} | set(rnd.sample(near, min(len(near), rnd.randint(1, 2))))
    arrows = [a for n, a in enumerate(arrows) if n not in out]
    empty = set(mask) - {c for cells, _ in arrows for c in cells}
    for _ in range(12):
        if len(empty) < lo:
            break
        head, d, want = rnd.choice(sorted(empty)), rnd.randrange(4), rnd.randint(lo, hi)
        way = ray(head, d)
        path = [head, (head[0] - STEP[d][0], head[1] - STEP[d][1])]
        if path[1] not in empty:
            continue
        while len(path) < want:
            x, y = path[-1]
            free = [(x + a, y + b) for a, b in STEP]
            free = [c for c in free if c in empty and c not in path and c not in way]
            if not free:
                break
            path.append(rnd.choice(free))
        if len(path) >= lo and rounds(arrows + [(path[::-1], d)]):
            arrows.append((path[::-1], d))
            empty -= set(path)
    return stretch(arrows, empty, rnd)


def one(job):
    """One level's 15 lines: the best of 40 boards, then made harder."""
    n, name, mask, lo, hi = job
    rnd = random.Random(n)
    best = None
    for _ in range(40):
        arrows, gaps = build(mask, lo, hi, rnd)
        s = score(arrows, gaps)
        if best is None or s > best[0]:
            best = s, arrows
    now = best
    tries = TRIES * (n - KEEP) // len(PLAN)
    for i in range(tries):
        arrows, gaps = change(now[1], mask, lo, hi, rnd)
        s = score(arrows, gaps)
        # Now and then take a slightly worse one, so as not to get stuck
        if s > now[0] - 4 * (1 - i / tries) * rnd.random():
            now = s, arrows
            best = max(best, now, key=lambda b: b[0])
    rows = [['.'] * N for _ in range(N)]
    for cells, d in best[1]:
        for a, b in zip(cells, cells[1:]):
            rows[a[1]][a[0]] = BODY[STEP.index((b[0] - a[0], b[1] - a[1]))]
        rows[cells[-1][1]][cells[-1][0]] = HEAD[d]
    return [name.ljust(N)] + [''.join(r) for r in rows]


def make():
    pics, jobs = shapes(), []
    for n, (name, shape, lo, hi) in enumerate(PLAN, KEEP + 1):
        if shape in pics:
            mask = pics[shape]
        else:
            w, h = map(int, shape.split('x'))
            x0, y0 = (N - w) // 2, (N - h) // 2
            mask = {(x, y) for x in range(x0, x0 + w) for y in range(y0, y0 + h)}
        jobs.append((n, name, mask, lo, hi))
    with multiprocessing.Pool() as pool:
        levels = pool.map(one, jobs, chunksize=1)
    old = open(FILE, newline='').read()[:KEEP * (N + 1) * (N + 2)]
    open(FILE, 'w', newline='').write(old + ''.join(l + '\r\n' for level in levels for l in level))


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
    print(' n name           arrows average longest bends wrapped waiting gone-in free luck')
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
        print('%2d %s %6d %7.1f %7d %5.1f %7d %7d %7d %4d %3d%%' % (
            n, lines[i], len(arrows), sum(len(c) for c, _ in arrows) / len(arrows),
            max(len(c) for c, _ in arrows), sum(bends(c) for c, _ in arrows) / len(arrows),
            wrapped(arrows), waiting(arrows), len(r), r[0], 100 * luck(arrows)))
        total += 1
    print('All %d levels can be cleared.' % total)


if __name__ == '__main__':
    if '--make' in sys.argv:
        make()
    check()
