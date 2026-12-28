#!/usr/bin/env python3
"""Make Trinket's levels, and choose how many moves each one gets.

    python3 match3/make/levels.py

SHAPES below has the plates of each level: 1 a gold plate, 2 a thick one, a dot
none. A made-up player plays every level many times, by the same rules as the
game, and a level's moves are what that player needs to win often on the early
levels (which get up to half as many again) and about half the time on the last ones. The player takes the swap that
clears the most, plates counting extra, but doesn't look ahead.

match3/TRINKET.LEV is text, 102 bytes a level, CR LF at each line's end: the name in 14
characters; the moves (3), score to reach (6) and kinds of trinket (2) in 14;
and 7 lines of 8 for the plates.
"""
import os, random, sys
from concurrent.futures import ProcessPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, '..', 'TRINKET.LEV')
GAMES = 120
CELLS = [21 + y * 10 + x for y in range(7) for x in range(8)]
COL = {c: c % 10 - 1 for c in CELLS}

NONE = ['........'] * 7
# name, kinds of trinket, score to reach, plates
SHAPES = [
    ('FIRST PICKINGS', 5, 1500, NONE),
    ('GOLD FLOOR', 5, 0, ['........', '........', '..1111..', '..1111..', '..1111..', '........', '........']),
    ('POCKETS', 5, 0, ['........', '.11..11.', '.11..11.', '........', '.11..11.', '.11..11.', '........']),
    ('SMALL CHANGE', 5, 3000, NONE),
    ('THE KEY', 5, 0, ['...11...', '..1..1..', '...11...', '...1....', '...11...', '...1....', '...11...']),
    ('STEPS', 5, 0, ['1.......', '11......', '.11.....', '..11....', '...11...', '....11..', '.....11.']),
    ('THICKER', 5, 0, ['........', '........', '...22...', '..2222..', '...22...', '........', '........']),
    ('SIX KINDS', 6, 1500, NONE),
    ('CROSSROADS', 5, 0, ['...11...', '...11...', '...11...', '11122111', '...11...', '...11...', '...11...']),
    ('HEART', 5, 0, ['.11..11.', '11111111', '11111111', '.111111.', '..1111..', '...11...', '........']),
    ('THE FOUR WALLS', 5, 0, ['11111111', '1......1', '1......1', '1......1', '1......1', '1......1', '11111111']),
    ('CORNERS', 5, 0, ['11....11', '1......1', '........', '........', '........', '1......1', '11....11']),
    ('FULL PURSE', 6, 3000, NONE),
    ('CLAW MARKS', 6, 0, ['1..1..1.', '1..1..1.', '.1..1..1', '.1..1..1', '.1..1..1', '..1..1..', '........']),
    ('THE CROWN', 6, 0, ['........', '1..11..1', '11.11.11', '11111111', '11111111', '22222222', '........']),
    ('CHESSBOARD', 5, 0, ['1.1.1.1.', '.1.1.1.1', '1.1.1.1.', '.1.1.1.1', '1.1.1.1.', '.1.1.1.1', '1.1.1.1.']),
    ('GOLD AND GLORY', 6, 2500, ['........', '........', '.111111.', '.111111.', '.111111.', '........', '........']),
    ('THE EGG', 6, 0, ['...11...', '..1221..', '.122221.', '.122221.', '.122221.', '..1221..', '...11...']),
    ('TWO TOWERS', 6, 0, ['.1....1.', '111..111', '111..111', '111..111', '111..111', '111..111', '111..111']),
    ('RIVER', 6, 0, ['11......', '.11.....', '..111...', '...111..', '....111.', '.....111', '......11']),
    ('CARPET', 5, 0, ['11111111'] * 7),
    ('SEVEN KINDS', 7, 1500, NONE),
    ('THE RING', 6, 0, ['..2222..', '.2....2.', '2......2', '2......2', '2......2', '.2....2.', '..2222..']),
    ('HOURGLASS', 6, 0, ['11111111', '.111111.', '..1111..', '...22...', '..1111..', '.111111.', '11111111']),
    ('TREASURE CHEST', 6, 2000, ['.111111.', '11111111', '1......1', '11122111', '1..22..1', '1......1', '11111111']),
    ('LADDER', 6, 0, ['.1....1.', '.111111.', '.1....1.', '.111111.', '.1....1.', '.111111.', '.1....1.']),
    ('HIGH SHELF', 6, 0, ['22222222', '11111111', '........', '........', '........', '........', '........']),
    ('DEEP POCKETS', 6, 5000, NONE),
    ('THE FANG', 6, 0, ['22....22', '22....22', '22....22', '12....21', '.2....2.', '.1....1.', '........']),
    ('SNAKE', 6, 0, ['11111111', '.......1', '11111111', '1.......', '11111111', '.......1', '11111111']),
    ('THE GATE', 6, 0, ['..1111..', '.111111.', '11.11.11', '11.11.11', '11.11.11', '11.11.11', '11.11.11']),
    ('SEVEN AND GOLD', 7, 0, ['........', '..1111..', '..1111..', '..1111..', '..1111..', '..1111..', '........']),
    ('BOTTOM DRAWER', 6, 0, ['........', '........', '........', '........', '11111111', '22222222', '22222222']),
    ('DRAGON WING', 6, 0, ['1.......', '111.....', '11111...', '1111111.', '11.11.11', '1...1..1', '1.......']),
    ('BIG SPENDER', 7, 3000, NONE),
    ('THE LOCK', 6, 0, ['..2222..', '.2....2.', '.2....2.', '11111111', '111..111', '1111.111', '11111111']),
    ('THICK CARPET', 6, 0, ['........', '.222222.', '.222222.', '.222222.', '.222222.', '.222222.', '........']),
    ('THE EYE', 6, 0, ['........', '..1111..', '.122221.', '12222221', '.122221.', '..1111..', '........']),
    ('ALL THE GOLD', 6, 5000, ['11111111'] * 7),
    ('THE HOARD', 6, 6000, ['11111111', '12222221', '12222221', '12222221', '12222221', '12222221', '11111111']),
]


class Board:
    """The game's rules. Cells and pictures are numbered as in TRINKET.BAS."""

    def __init__(self, kinds, plates, rnd):
        self.n, self.rnd, self.score = kinds, rnd, 0
        self.pic = [0] * 111
        self.kind = [0] * 111
        self.gold = [0] * 111
        for y, row in enumerate(plates):
            for x, ch in enumerate(row):
                self.gold[21 + y * 10 + x] = 0 if ch == '.' else int(ch)
        k = self.kind
        for c in CELLS:
            while True:
                v = rnd.randint(1, kinds)
                if not (v == k[c - 1] == k[c - 2] or v == k[c - 10] == k[c - 20]):
                    break
            k[c] = self.pic[c] = v

    def row(self, c):
        k = self.kind
        v = k[c]
        return v > 0 and (v == k[c - 1] and (v == k[c - 2] or v == k[c + 1]) or v == k[c + 1] == k[c + 2]
                          or v == k[c - 10] and (v == k[c - 20] or v == k[c + 10]) or v == k[c + 10] == k[c + 20])

    def rows(self, swapped=()):
        """The cells of every row, and the new special trinkets."""
        k, mark, new = self.kind, {}, {}
        for c in range(21, 89):
            for d in (1, 10):
                v = k[c]
                if v and v == k[c + d] == k[c + 2 * d] and v != k[c - d]:
                    n = 3
                    while k[c + n * d] == v:
                        n += 1
                    at = c + d * (n // 2)
                    for i in range(c, c + d * n, d):
                        if i in swapped:
                            at = i
                        if i in mark:
                            new[i] = max(new.get(i, 0), 16)
                        else:
                            mark[i] = d
                    if n > 4:
                        new[at] = 24
                    elif n == 4:
                        new.setdefault(at, 8)
        return list(mark), new

    def clear(self, cells, new, chain):
        cells, seen, j = list(cells), set(cells), 0
        while j < len(cells):
            c = cells[j]
            j += 1
            s = self.pic[c] // 8
            if s == 1:
                more = [c + a + b for a in (-10, 0, 10) for b in (-1, 0, 1)]
            elif s == 2:
                more = [i for i in CELLS if i // 10 == c // 10 or i % 10 == c % 10]
            elif s == 3:
                v = self.rnd.randint(1, self.n)
                more = [i for i in CELLS if self.kind[i] == v]
            else:
                continue
            for i in more:
                if self.pic[i] and i not in seen:
                    seen.add(i)
                    cells.append(i)
        self.score += 10 * chain * len(cells)
        for c in cells:
            self.gold[c] = max(0, self.gold[c] - 1)
            s = new.get(c, 0)
            self.pic[c] = 0 if s == 0 else 24 if s == 24 else s + self.kind[c]
            if s in (0, 24):
                self.kind[c] = 0
        for x in set(COL[c] for c in cells):
            col = [self.pic[c] for c in range(81 + x, 20, -10) if self.pic[c]]
            col += [self.rnd.randint(1, self.n) for _ in range(7 - len(col))]
            for c, p in zip(range(81 + x, 20, -10), col):
                self.pic[c], self.kind[c] = p, p & 7

    def settle(self, swapped=(), chain=0):
        while True:
            cells, new = self.rows(swapped)
            if not cells:
                return
            chain += 1
            self.clear(cells, new, chain)
            swapped = ()

    def swap(self, a, b):
        for v in (self.pic, self.kind):
            v[a], v[b] = v[b], v[a]

    def moves(self):
        out = []
        for a in CELLS:
            for b in (a + 1, a + 10):
                if self.pic[b] == 0:
                    continue
                if 24 in (self.pic[a], self.pic[b]):
                    out.append((a, b))
                    continue
                self.swap(a, b)
                if self.row(a) or self.row(b):
                    out.append((a, b))
                self.swap(a, b)
        return out

    def play(self, a, b):
        self.swap(a, b)
        if 24 in (self.pic[a], self.pic[b]):
            e, o = (a, b) if self.pic[a] == 24 else (b, a)
            v = self.kind[o]
            for i in (a, b):
                if self.pic[i] == 24:
                    self.pic[i] = 1
            self.clear([e] + [i for i in CELLS if i != e and (v == 0 or self.kind[i] == v)], {}, 1)
            self.settle(chain=1)
        else:
            self.settle((a, b))

    def worth(self, a, b):
        self.swap(a, b)
        if 24 in (self.pic[a], self.pic[b]):
            v = max(self.kind[a], self.kind[b])
            cells, new = [i for i in CELLS if self.kind[i] == v], {}
        else:
            cells, new = self.rows((a, b))
        w = 0
        for c in cells:
            w += 1 + 3 * (self.gold[c] > 0) + 5 * (self.pic[c] > 7)
        w += sum(new.values()) * .4
        self.swap(a, b)
        return w + self.rnd.random()

    def shuffle(self):
        p = [self.pic[c] for c in CELLS]
        while True:
            self.rnd.shuffle(p)
            for c, v in zip(CELLS, p):
                self.pic[c], self.kind[c] = v, v & 7
            if not any(self.row(c) for c in CELLS):
                return


def game(level, seed):
    """How many moves one game takes."""
    name, kinds, goal, plates = level
    b = Board(kinds, plates, random.Random(name + str(seed)))
    n = 0
    while n < 99 and (b.score < goal or any(b.gold)):
        ways = b.moves()
        if not ways:
            b.shuffle()
            continue
        b.play(*max(ways, key=lambda m: b.worth(*m)))
        n += 1
    return n


def measure(level):
    return sorted(game(level, s) for s in range(GAMES))


def main():
    out = b''
    with ProcessPoolExecutor() as pool:
        for i, (level, took) in enumerate(zip(SHAPES, pool.map(measure, SHAPES))):
            name, kinds, goal, plates = level
            assert len(name) <= 14 and len(plates) == 7 and all(len(p) == 8 for p in plates), name
            share = .92 - .4 * i / (len(SHAPES) - 1)        # how often that player should win
            moves = max(took[int(share * GAMES)], 8)
            moves = int(moves * (1 + max(0, .5 - i * .025)))   # and more while people learn
            wins = sum(t <= moves for t in took) / GAMES
            print('%2d %-15s %2d moves, middle game %2d, won %3d%%' % (i + 1, name, moves, took[GAMES // 2], wins * 100))
            assert moves < 99, name
            for line in [name.ljust(14), ('%3d%6d%2d' % (moves, goal, kinds)).ljust(14)] + plates:
                out += line.encode() + b'\r\n'
    assert len(out) == 102 * len(SHAPES)
    open(OUT, 'wb').write(out)


if __name__ == '__main__':
    main()
