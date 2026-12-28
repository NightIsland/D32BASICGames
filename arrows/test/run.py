#!/usr/bin/env python3
"""Play every level of Quiver in the emulator, with nobody at the controls.

    python3 arrows/test/run.py [--speed] [FIRST LAST]

autoplay.txt is typed over the game. On each level it makes two wrong choices,
if there are any to make, then every right one. At the end of the level it
compares the board with an empty one, to see that no bits of arrow are left.
"""
import os, re, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
PLAY = os.path.join(HERE, '..', '..', 'tools', 'play.py')


def play(first, last, speed):
    text = open(os.path.join(HERE, 'autoplay.txt')).read()
    with tempfile.NamedTemporaryFile('w', suffix='.txt') as f:
        f.write(text.replace('@FIRST@', str(first)).replace('@LAST@', str(last)))
        f.flush()
        r = subprocess.run([sys.executable, PLAY, 'arrows', '--type', f.name, '--frames',
                            str(3000 + 2000 * (last - first + 1))] + speed, capture_output=True, text=True)
    out = r.stdout
    good = len(re.findall(r'CLEARED, HEARTS [123] LEFT BEHIND 0 ARROWS 0', out))
    if r.returncode or good != last - first + 1 or 'ALL DONE' not in out:
        return first, last, out[out.rfind('RUN\n'):]
    return first, last, None


if __name__ == '__main__':
    args = [a for a in sys.argv[1:] if a != '--speed']
    first, last = map(int, args) if args else (1, 60)
    speed = ['--speed'] if '--speed' in sys.argv else []
    bad = 0
    with ThreadPoolExecutor(os.cpu_count()) as pool:
        jobs = [pool.submit(play, a, min(a + 4, last), speed) for a in range(first, last + 1, 5)]
        for j in jobs:
            a, b, out = j.result()
            print('levels %d to %d: %s' % (a, b, 'FAILED\n' + out if out else 'cleared'))
            bad += out is not None
    sys.exit(1 if bad else 0)
