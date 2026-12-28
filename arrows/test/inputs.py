#!/usr/bin/env python3
"""Play Quiver's first level from the title on, by mouse, joystick and keys.

    python3 arrows/test/inputs.py [--speed] [mouse|joystick|keys ...]

Each one makes the wrong choice first, which costs a heart, then clears the
level and goes on to the next. Pictures of it are left in build/shots/.
"""
import os, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
PLAY = os.path.join(HERE, '..', '..', 'tools', 'play.py')
# Level 1, the middle first: its way is blocked
CELLS = [(7, 7), (6, 6), (7, 6), (6, 7), (7, 7), (8, 7), (8, 8), (7, 8), (6, 8), (8, 6)]
SHOTS = '880,1230,1262,1500,2230,2700'


class Script:
    def __init__(self, how):
        self.how, self.at, self.out = how, 800, []
        self.x, self.y, self.mx, self.my = 128, 96, 100, 100    # it starts there
        if how == 'mouse':
            self.out += ['var mx = 100', 'var my = 100', 'var mb = 0x0F',
                         'on io_read 0xFBDF do set A = mx end',
                         'on io_read 0xFFDF do set A = my end',
                         'on io_read 0xFADF do set A = mb end']

    def do(self, what, wait):
        self.out.append('on frame %d do\n    %s\nend' % (self.at, what))
        self.at += wait

    def fire(self):
        on, off = {'mouse': ('set mb = 0x0D', 'set mb = 0x0F'), 'joystick': ('joystick 1 0x10', 'joystick 1 0'),
                   'keys': ('press "space"', 'release "space"')}[self.how]
        self.do(on, 6)
        self.do(off, 60)

    def step(self, dx, dy):         # one cell, by stick or key
        if self.how == 'joystick':
            on, off = 'joystick 1 %d' % {(1, 0): 1, (-1, 0): 2, (0, 1): 4, (0, -1): 8}[dx, dy], 'joystick 1 0'
        else:
            key = {(1, 0): 'ext:right', (-1, 0): 'a', (0, 1): 'ext:down', (0, -1): 'q'}[dx, dy]
            key = 'o' if key == 'a' else key
            on, off = 'press "%s"' % key, 'release "%s"' % key
        self.do(on, 6)
        self.do(off, 12)

    def point(self, x, y):          # the mouse, to a point on the screen
        while (self.x, self.y) != (x, y):
            dx, dy = (max(-50, min(50, v)) for v in (x - self.x, y - self.y))
            self.x, self.y = self.x + dx, self.y + dy
            self.mx, self.my = (self.mx + dx) & 255, (self.my - dy) & 255
            self.do('set mx = %d\n    set my = %d' % (self.mx, self.my), 5)


def run(how, speed):
    s = Script(how)
    s.fire()                        # the title
    s.at = 1000
    if how == 'mouse':
        s.point(25, 59)
    s.fire()                        # level 1
    s.at = 1200
    x, y = 7, 7
    for cx, cy in CELLS:
        if how == 'mouse':
            s.point(cx * 16 + 8, cy * 16 + 8)
        while how != 'mouse' and (x, y) != (cx, cy):
            dx = (cx > x) - (cx < x)
            dy = 0 if dx else (cy > y) - (cy < y)
            s.step(dx, dy)
            x, y = x + dx, y + dy
        s.fire()
    s.at = 2500
    s.fire()                        # on to level 2
    with tempfile.TemporaryDirectory() as td:
        jds, typed = os.path.join(td, 'x.jds'), os.path.join(td, 'x.txt')
        open(jds, 'w').write('\n'.join(s.out) + '\n')
        open(typed, 'w').write('LOAD"QUIVER"\n2505 PRINT "WON, HEARTS";HE:SCREEN 1\n'
                               '215 PRINT "PLAYING LEVEL";L:SCREEN 1\nRUN\n')
        r = subprocess.run([sys.executable, PLAY, 'arrows', '--name', how.upper(), '--type', typed, '--script', jds,
                            '--shot', SHOTS, '--frames', '2750'] + speed, capture_output=True, text=True)
    ok = r.returncode == 0 and 'WON, HEARTS 2' in r.stdout and '\nPLAYING LEVEL 2' in r.stdout
    return how, ok, r.stdout


if __name__ == '__main__':
    speed = ['--speed'] if '--speed' in sys.argv else []
    which = [a for a in sys.argv[1:] if a != '--speed'] or ['mouse', 'joystick', 'keys']
    bad = 0
    with ThreadPoolExecutor(os.cpu_count()) as pool:
        for how, ok, out in pool.map(lambda h: run(h, speed), which):
            print(how + (': works' if ok else ': FAILED\n' + out))
            bad += not ok
    sys.exit(1 if bad else 0)
