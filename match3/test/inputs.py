#!/usr/bin/env python3
"""Play a move of Trinket from the title on, by mouse, joystick and keys.

    python3 match3/test/inputs.py [--speed] [mouse|drag|joystick|keys ...]

A known board, with few moves, is set up on level 1 (it may shuffle itself). Each one first makes a swap that must go
back, then one that makes a row of three, then asks for a hint with the button
on the right, then goes to the levels. Pictures are left in build/shots/.
"""
import os, re, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
PLAY = os.path.join(HERE, '..', '..', 'tools', 'play.py')
SHOTS = '880,1230,1420,1700,2000,2250,2700'
# Level 1 with no rows on it, and hearts so that swapping 3,3 and 3,4 makes one
TYPED = """LOAD"TRINKET"
1345 IF R=0 THEN PRINT "WENT BACK, MOVES";MV:SCREEN 1
2505 PRINT "SCORE";SC;"MOVES";MV:SCREEN 1
1705 PRINT "HINT":SCREEN 1
4005 PRINT "LEVELS":SCREEN 1
3350 NEXT:FOR I=0 TO 55:C=CE(I):P=XO(C)+2*INT(C/10):P=P-INT(P/5)*5+1:PI(C)=P:KI(C)=P:NEXT
3355 FOR I=1 TO 3:C=VAL(MID$("525364",I*2-1,2)):PI(C)=6:KI(C)=6:NEXT:RETURN
RUN
"""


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
    hand = 'mouse' if how == 'drag' else how
    s = Script(hand)
    s.fire()                        # the title
    s.at = 1000
    if hand == 'mouse':
        s.point(25, 59)
    s.fire()                        # level 1
    s.at = 1250
    s.fire()                        # what to do
    s.at = 1450
    if hand == 'mouse':
        def swap(x, y, u, v):
            s.point(24 + x * 32, 40 + y * 32)
            if how == 'mouse':
                s.fire()
                s.point(24 + u * 32, 40 + v * 32)
                s.fire()
            else:
                s.do('set mb = 0x0D', 6)
                s.point(24 + u * 32, 40 + v * 32)
                s.at += 20
                s.do('set mb = 0x0F', 60)
        swap(3, 3, 4, 3)
        s.at = 1800
        swap(3, 4, 3, 3)
        s.at = 2200
        s.point(280, 24 + 4 * 32 + 16)
        s.fire()
        s.at = 2500
        s.point(280, 24 + 6 * 32 + 16)
        s.fire()
    else:                           # it starts at 3,3; a step after choosing swaps
        s.fire()
        s.step(1, 0)
        s.at = 1800
        s.step(-1, 0)
        s.step(0, 1)
        s.fire()
        s.step(0, -1)
        s.at = 2200
        for _ in range(5):
            s.step(1, 0)
        s.step(0, 1)
        s.fire()
        s.at = 2500
        s.step(0, 1)
        s.step(0, 1)
        s.fire()
    with tempfile.TemporaryDirectory() as td:
        jds, typed = os.path.join(td, 'x.jds'), os.path.join(td, 'x.txt')
        open(jds, 'w').write('\n'.join(s.out) + '\n')
        open(typed, 'w').write(TYPED)
        r = subprocess.run([sys.executable, PLAY, 'match3', '--name', how.upper(), '--type', typed, '--script', jds,
                            '--shot', SHOTS, '--frames', '2750'] + speed, capture_output=True, text=True)
    out = r.stdout[r.stdout.rfind('RUN\n'):]
    ok = r.returncode == 0 and re.search(r'LEVELS\s+WENT BACK, MOVES 22\s+(SCORE \d+ +MOVES 21\s+)+HINT\s+LEVELS', out)
    return how, ok, out


if __name__ == '__main__':
    speed = ['--speed'] if '--speed' in sys.argv else []
    which = [a for a in sys.argv[1:] if a != '--speed'] or ['mouse', 'drag', 'joystick', 'keys']
    bad = 0
    with ThreadPoolExecutor(os.cpu_count()) as pool:
        for how, ok, out in pool.map(lambda h: run(h, speed), which):
            print(how + (': works' if ok else ': FAILED\n' + out))
            bad += not ok
    sys.exit(1 if bad else 0)
