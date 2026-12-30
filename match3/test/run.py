#!/usr/bin/env python3
"""Play every level of Trinket in the emulator, with nobody at the controls.

    python3 match3/test/run.py [--speed] [FIRST LAST]

autoplay.txt is typed over the game. It plays like the made-up player in levels.py, tries a level again
if it runs out of them, and asks for a hint now and then. Every fourth move it
compares the picture, the tiles and the map, which must agree, and at the end of a
level it prints how many differences there were and the frames each step of a
fall took. A level fails if it isn't won in 12 tries.
"""
import os, re, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
PLAY = os.path.join(HERE, '..', '..', 'tools', 'play.py')


def play(level, speed):
    text = open(os.path.join(HERE, 'autoplay.txt')).read()
    with tempfile.NamedTemporaryFile('w', suffix='.txt') as f:
        f.write(text.replace('@FIRST@', str(level)).replace('@LAST@', str(level)))
        f.flush()
        # play.py gives up after 15 minutes, so stop a little before
        r = subprocess.run([sys.executable, PLAY, 'match3', '--type', f.name, '--frames', '70000'] + speed,
                           capture_output=True, text=True)
    out = r.stdout[r.stdout.rfind('RUN\n') + 4:]
    ends = re.findall(r'ENDED (\d) .*ERRORS (\d+) +(\d+) +(\d+) +FRAMES A STEP +([\d.]+) +LATE +(\d+) +OF +(\d+)', out)
    ok = r.returncode == 0 and 'ALL DONE' in out and ends and ends[-1][0] == '3' and \
        all(e[1:4] == ('0', '0', '0') for e in ends)
    return level, ok, len(ends), ends[-1][4] if ends else '', "%s of %s" % ends[-1][5:] if ends else "", out.count('SHUFFLE'), out


if __name__ == '__main__':
    args = [a for a in sys.argv[1:] if a != '--speed']
    first, last = map(int, args) if args else (1, 40)
    speed = ['--speed'] if '--speed' in sys.argv else []
    bad = 0
    with ThreadPoolExecutor(os.cpu_count()) as pool:
        for level, ok, tries, step, late, mixed, out in pool.map(lambda n: play(n, speed), range(first, last + 1)):
            print('level %d: %s, tries %d, frames a step %s, late %s, shuffles %d%s'
                  % (level, 'won' if ok else 'FAILED', tries, step, late, mixed, '' if ok else '\n' + out), flush=True)
            bad += not ok
    sys.exit(1 if bad else 0)
