#!/usr/bin/env python3
"""Look for pictures of a fall in which a column is cut: part of it has moved on and the rest has not.

    python3 match3/test/tear.py [--speed] [GAME_FOLDER]

Level 1 is played by itself, without the tiles behind the board, the swaps, the vanishing or the box, and every picture of 800 is saved. From
one picture to the next, all of a column must have moved down by the same amount. Needs NumPy and Pillow.
"""
import os, sys, tempfile, subprocess
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, '..', '..')
SHOTS = os.path.join(ROOT, 'build', 'shots')
FIRST, COUNT, PARTS = 205, 800, 4


def shoot(part, game, speed):
    text = open(os.path.join(HERE, 'autoplay.txt')).read().replace('@FIRST@', '1').replace('@LAST@', '1')
    text = text.replace('\nRUN', '\n3090 ZXTILE OFF:A$=""\n1700 RETURN\n1450 GOTO 1490\n7410 RETURN\n2130 Z=0\nRUN')
    each = COUNT // PARTS
    tag = 'TEAR%dP%d' % (os.getpid(), part)
    names = range(FIRST + part * each, FIRST + (part + 1) * each + 1)
    with tempfile.NamedTemporaryFile('w', suffix='.txt') as f:
        f.write(text)
        f.flush()
        subprocess.run([sys.executable, os.path.join(ROOT, 'tools', 'play.py'), game, '--name', tag, '--type', f.name,
                        '--frames', str(names[-1] + 5), '--shot', ','.join(map(str, names))] + speed, capture_output=True)
    out = []
    for n in names:
        name = os.path.join(SHOTS, '%s-%d.png' % (tag.lower(), n))
        out.append(np.asarray(Image.open(name).convert('RGB'))[::2, ::2].astype(int)[24:248, 8:264] @ [65536, 256, 1])
        os.remove(name)
    return names, out


def cut(a, b):
    """Which columns of b are a mixture of two steps? Gives each one, and the row where it is cut.

    A column that falls may stand still from some cell down, so a change there is right. Anywhere
    else, two parts that have moved by different amounts are a cut, whichever of them is on top."""
    bad = []
    for x in range(0, 256, 3):
        p, q = a[:, x], b[:, x]
        if not q[p != q].any():                 # nothing has changed, or only been taken away
            continue
        up, down = {}, {}
        for s in (0, 4, 8, 12, 16, 24, 32, 48):
            same = np.ones(224, bool)           # the top s rows are new, so they can be anything
            same[s:] = q[s:] == p[:224 - s]
            up[s] = np.concatenate([[True], np.logical_and.accumulate(same)])                 # rows 0 to r-1 agree
            down[s] = np.concatenate([np.logical_and.accumulate(same[::-1])[::-1], [True]])   # rows r to 223 agree
        if any((up[s] & down[0])[::32].any() for s in up):
            continue
        for s in up:
            r = [np.nonzero(up[s] & down[t])[0] for t in up if t != s]
            r = [v[0] for v in r if len(v)]
            if r:
                bad.append((x, int(r[0])))
                break
    return bad


def main():
    speed = ['--speed'] if '--speed' in sys.argv else []
    game = ([a for a in sys.argv[1:] if a != '--speed'] or ['match3'])[0]
    found = moving = 0
    with ThreadPoolExecutor(PARTS) as pool:
        for names, pics in pool.map(lambda p: shoot(p, game, speed), range(PARTS)):
            for n, a, b in zip(names[1:], pics, pics[1:]):
                moving += (a != b).any()
                x = cut(a, b)
                if x:
                    found += 1
                    print('picture %d: columns of points %d to %d are cut, at rows %d to %d'
                          % (n, x[0][0], x[-1][0], min(r for _, r in x), max(r for _, r in x)))
    print('%d cut, of %d pictures in which something moved' % (found, moving))
    return 1 if found else 0


if __name__ == '__main__':
    sys.exit(main())
