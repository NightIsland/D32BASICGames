#!/usr/bin/env python3
"""Look for a picture whose view is cut in the wrong place.

    python3 runner/test/tear.py [--scene N] [--from FRAME] [--count N] [--old]

The view is in three parts that scroll at their own speeds, so in any one picture all the rows
of a part must have moved by the same amount. This plays a scene by itself in jnext, saves every
picture for a while, and finds how far each row has moved. It fails if a part does not agree
with itself. --old is the speed of cores before 3.03. It needs NumPy and Pillow.
"""
import argparse, os, sys, tempfile
import numpy as np
from PIL import Image
import run

PARTS = (('far', 24, 119), ('middle', 121, 163), ('near', 165, 184))     # rows; Wren hides the rest


def rows(name):
    return np.asarray(Image.open(name).convert('RGB'))[::2, ::2].astype(np.uint32) @ np.array([65536, 256, 1], np.uint32)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('--scene', type=int, default=1)
    p.add_argument('--from', type=int, default=700, dest='first')
    p.add_argument('--count', type=int, default=300)
    p.add_argument('--old', action='store_true')
    a = p.parse_args()
    # The view as it is in the file, seen through jnext's colours
    still = run.put(run.GAME_TEXT, run.START % a.scene + '100 GOTO 100')
    run.play('STILL%d' % a.first, still, 910, '', not a.old, '900')
    shots = os.path.join(run.ROOT, 'build', 'shots')
    seen = rows(os.path.join(shots, 'still%d-900.png' % a.first))
    flat = np.frombuffer(open(os.path.join(run.GAME, 'WREN%d.SL2' % ((a.scene + 1) // 2)), 'rb').read(), np.uint8).reshape(320, 256).T
    colour = np.zeros(256, np.uint32)
    colour[flat[24:184, 8:312]] = seen[24:184, 8:312]
    view = colour[flat]
    frames = list(range(a.first, a.first + a.count))
    tag = 'TEAR%d' % a.first
    run.play(tag, run.scene(run.STRIKER, a.scene), frames[-1] + 10, run.END, not a.old, ','.join(map(str, frames)))
    bad = 0
    for n in frames:
        name = os.path.join(shots, '%s-%d.png' % (tag.lower(), n))
        im = rows(name)
        for part, y0, y1 in PARTS:
            # Half of the rows are enough. Wren is left of 150, things in the air can hide a few points
            y = np.array([r for r in range(y0, y1, 2) if len(set(view[r])) > 3])
            same = np.stack([(im[y, 150:312] == view[y][:, np.arange(150, 312) + s - 320]).mean(1) for s in range(320)])
            all_rows = same.mean(1).argmax()
            off = y[(same[all_rows] < .75) & (same.max(0) > .9)]
            if len(off) > 1:
                bad += 1
                print('picture %d: the %s part has moved %d, but rows %d to %d have not' % (n, part, all_rows, off[0], off[-1]))
        os.remove(name)
    print('%d of %d pictures cut' % (bad, a.count))
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main())
