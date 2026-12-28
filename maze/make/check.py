#!/usr/bin/env python3
"""Check Cinder's castles, as they are in CINDER.BAS's DATA lines.

    python3 maze/make/check.py

For each castle it walks everywhere the dragon can go and proves that every coin and
pepper can be reached. It also looks for the mistakes that are easy to make when
drawing one: a wrong length, dead ends (a knight can't turn round in one), paths two
cells wide or one wall apart, and a wrong number of peppers.
Exit status 1 if anything is wrong.
"""
import os, re, sys

GAME = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WAYS = {0: (0, 1), 1: (1, 0), 2: (0, -1), 3: (-1, 0)}       # as D in the game
START = (19, 17)                                            # the first cell the dragon comes to
ROWS, COLS = 27, 36


def castles(path=os.path.join(GAME, 'CINDER.BAS')):
    rows = [m.group(1) for m in re.finditer(r'^9[0-4]\d\d DATA "(.{18})"$', open(path).read(), re.M)]
    assert len(rows) == 4 * ROWS, 'there should be 108 rows of 18, not %d' % len(rows)
    return [[r + r[::-1] for r in rows[i:i + ROWS]] for i in range(0, len(rows), ROWS)]


def paths(maze):
    return {(r, c) for r in range(ROWS) for c in range(COLS) if maze[r][c] in ' .O'}


def step(cell, way):
    """The next cell. A tunnel comes out on the other side."""
    return cell[0] + WAYS[way][0], (cell[1] + WAYS[way][1]) % COLS


def check(maze):
    path, wrong = paths(maze), []
    seen, todo = {START}, [START]
    while todo:
        cell = todo.pop()
        for way in WAYS:
            n = step(cell, way)
            if n in path and n not in seen:
                seen.add(n)
                todo.append(n)
    gold = {(r, c) for r, c in path if maze[r][c] in '.O'}
    if gold - seen:
        wrong.append('out of reach: %s' % sorted(gold - seen))
    if path - seen:
        wrong.append('path cut off: %s' % sorted(path - seen))
    if any(ch not in '#.O -=' for row in maze for ch in row):
        wrong.append('unknown character')
    peppers = sum(row.count('O') for row in maze)
    if peppers != 4:
        wrong.append('%d peppers, not 4' % peppers)
    for r, c in sorted(path):
        if sum(step((r, c), w) in path for w in WAYS) < 2:
            wrong.append('dead end at row %d, column %d' % (r, c))
        if {(r, c + 1), (r + 1, c), (r + 1, c + 1)} <= path:
            wrong.append('wide path at row %d, column %d' % (r, c))
        for a, b in ((1, 0), (0, 1)):
            if (r + a, c + b) not in path and (r + 2 * a, c + 2 * b) in path:
                wrong.append('wall one cell thick at row %d, column %d' % (r + a, c + b))
    for r, half in ((10, '            '), (16, '            ')):
        if maze[r][12:24] != half:
            wrong.append('row %d round the guardroom must be 12 empty cells' % r)
    return len(gold), len(gold & seen), wrong


if __name__ == '__main__':
    bad = False
    for i, maze in enumerate(castles(), 1):
        gold, reached, wrong = check(maze)
        print('castle %d: %d coins and peppers, %d reachable: %s' % (i, gold, reached, 'all right' if not wrong else ''))
        for w in wrong:
            print('   ', w)
            bad = True
    sys.exit(bad)
