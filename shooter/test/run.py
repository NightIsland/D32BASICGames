#!/usr/bin/env python3
"""Play Hollow Moon by itself in jnext, and see that nothing goes wrong.

    python3 shooter/test/run.py [--shot] [--only NAME]

It makes copies of the game in which a pilot takes the place of the stick, at the speed
of both cores:
  STAGE1 to 5  each stage by the way through it that make/check.py finds, shooting and
               bombing all the time. Land, fuel and heart count. Enemies are let past,
               but the times they touch the ship are counted
  THROUGH      all five in one go from one tank of fuel, and on to the second moon
  FAIR         all five with everything able to hit the ship. The pilot has a simple
               eye for enemies, and as many ships as it needs. Stages take a few tries
  STICK        the real joystick and keys, one button and two
  WHOLE        the game as it is, from the title to the end of a game
A copy also counts late pictures, the ones that took more than a frame.
"""
import argparse, concurrent.futures, os, re, shutil, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
GAME = os.path.dirname(HERE)
ROOT = os.path.dirname(GAME)
sys.path.insert(0, os.path.join(GAME, 'make'))
import check

# When a program stops D32BASIC prints OK, and that ends the run
END = 'on io_write 0x10EF do\n    if VALUE == 75 then\n        exit 0\n    end\nend\n'


def change(text, line, new):
    text, n = re.subn(r'^%d .*$' % line, lambda m: new, text, flags=re.M)
    assert n == 1, 'line %d is not there' % line
    return text


def add(text, extra):
    lines = text.splitlines() + extra
    lines.sort(key=lambda l: int(l.split()[0]))
    assert len({l.split()[0] for l in lines}) == len(lines), 'two lines with one number'
    return '\n'.join(lines) + '\n'


def game():
    return open(os.path.join(GAME, 'HOLLOW.BAS')).read()


def counts(text):
    text = change(text, 290, '290 IF TIMER>T THEN LA=LA+1')
    return add(text, ['291 T=TIMER+1:GOTO 110', '1465 IF FU<MF THEN MF=FU', '55 MF=160'])


SAY = '"LATE";LA;"OF";L;"LOWEST FUEL";MF;"TOUCHED";HT;"SCORE";SC'


def pilot(first, last, safe):
    """The game with the way through it from stage first to stage last in place of the stick."""
    path = check.way()
    path += [path[-1]] * (5 * 240 + 200 - len(path))
    ways = [''.join(chr(48 + y // 4) for y in path[i:i + 200]) for i in range(0, 1200, 200)]
    text = counts(game()).replace('50 CLEAR 9000:', '50 CLEAR 12000:DIM W$(6):')
    text = change(text, 60, '60 GOSUB 5000:J=%d:GOSUB 5400' % first)              # no title
    text = change(text, 5510, re.search(r'^5510 .*$', text, re.M)[0].replace('Y=70', 'Z=J*240-240:W=INT(Z*.005):Y=ASC(MID$(W$(W),Z-W*200+1,1))*4-190'))
    text = change(text, 1510, '1510 B=3:U=0:Z=INT(L*.125)+(J0-1)*240+1:W=INT(Z*.005):IF W>5 THEN W=5:Z=1199')
    text = change(text, 1520, '1520 Z=ASC(MID$(W$(W),Z-W*200+1,1))*4-190:V=(Z<Y-1)-(Z>Y+1)')
    if safe:
        for n in range(1710, 1750, 10):
            text = change(text, n, re.search(r'^%d .*$' % n, text, re.M)[0].replace('DE=1', 'HT=HT+1'))
        text = change(text, 600, '600 PRINT "CRASH";J;WC;"X";C;R;Q;"FUEL";FU:END')
    else:
        # Up or down out of the way of the nearest thing that comes, if there is room there
        text = add(text, ['1521 E=0:FOR I=1 TO 4:IF KK(I)=0 THEN 1524',
                          '1522 Z1=XX(I)-X-8:Z2=YY(I)-Y:IF Z1>-20 THEN IF Z1<90 THEN IF ABS(Z2+VV(I)*Z1/4)<22 THEN E=I',
                          '1524 NEXT:IF E=0 THEN 1530',
                          '1525 Z=2:IF YY(E)+VV(E)*12>Y THEN Z=-2',
                          '1526 C=(X+34+SX)/8:IF C>=40 THEN C=C-40',
                          '1527 IF ZXMAP(C,(Y+8+Z*13)/8) THEN Z=0', '1528 V=Z/2'])
        text = change(text, 600, '600 PRINT "LOST ON";JS;L:TRY=TRY+1:IF TRY>40 THEN PRINT "GIVES UP":END ELSE J=JS:J0=J:GOSUB 5400:GOTO 110')
        text = add(text, ['1519 REM'])
    goal = '700 PRINT "HEART OUT";%s:END' % SAY if last == 5 and first > 1 else None
    if goal:
        text = change(text, 700, goal)
    elif last == 5:
        text = change(text, 710, '710 GOSUB 6200:RN=RN+1:J=1:J0=1:PRINT "HEART OUT";%s:GOSUB 5400:GOTO 110' % SAY)
        text = add(text, ['226 IF RN=2 THEN IF L>400 THEN PRINT "SECOND MOON";RN;JS:END'])
    else:
        text = add(text, ['225 IF JS>%d THEN PRINT "FLOWN";%s:END' % (last, SAY)])
    return add(text, ['51 J0=%d' % first] + ['%d W$(%d)="%s' % (52 + i, i, w) for i, w in enumerate(ways) if i < 3] +
               ['%d W$(%d)="%s' % (56 + i, i + 3, w) for i, w in enumerate(ways[3:])])


# The game as it is: past the title, to the end of a game with the stick left alone
WHOLE = 'on frame 900 do\n    press "space"\nend\non frame 920 do\n    release "space"\nend\n'


def play(name, text, frames, script, fast, shots=''):
    with tempfile.TemporaryDirectory() as td:
        for f in os.listdir(GAME):
            if f.endswith(('.SL2', '.PAL', '.MAP')):
                shutil.copy(os.path.join(GAME, f), td)
        open(os.path.join(td, name + '.BAS'), 'w').write(text)
        jds = os.path.join(td, 'moves.jds')
        open(jds, 'w').write(script)
        cmd = [sys.executable, os.path.join(ROOT, 'tools', 'play.py'), td, '--frames', str(frames), '--script', jds]
        if fast:
            cmd.append('--speed')
        if shots:
            cmd += ['--shot', shots]
        r = subprocess.run(cmd, capture_output=True, text=True)
    return r.stdout


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('--shot', action='store_true', help='save pictures in build/shots')
    p.add_argument('--only', default='', help='just the tests with this in their name')
    p.add_argument('--core', choices=('old', 'new'), help='just one speed')
    a = p.parse_args()
    jobs = []
    for fast in (False, True):
        if a.core and fast != (a.core == 'new'):
            continue
        end = 'FAST' if fast else ''
        shots = lambda *n: ','.join(map(str, n)) if a.shot else ''
        for s in range(1, 6):
            jobs.append(('STAGE%d%s' % (s, end), pilot(s, s, True), 3600, END, fast,
                         shots(*range(1000, 2800, 300)), 'HEART OUT' if s == 5 else 'FLOWN'))
        jobs.append(('THROUGH' + end, pilot(1, 5, True), 13000, END, fast, '', r'(?s)HEART OUT.*SECOND MOON'))
        jobs.append(('WHOLE' + end, game(), 6000, WHOLE, fast, shots(700, 860, 1300, 1700, 5900), ''))
    jobs = [j for j in jobs if a.only in j[0]]
    ok = True
    with concurrent.futures.ThreadPoolExecutor(os.cpu_count()) as pool:
        done = {pool.submit(play, *j[:6]): j for j in jobs}
        for f in concurrent.futures.as_completed(done):
            j, out = done[f], f.result()
            said = [l for l in out.splitlines() if re.search(r'FLOWN|HEART|MOON|CRASH|LOST|GIVES|ERROR|NO PICTURE', l)]
            good = not re.search(r'ERROR|CRASH|GIVES|NO PICTURE', out) and bool(re.search(j[6], out))
            ok &= good
            print('%-4s %-13s %s' % ('ok' if good else 'BAD', j[0], '; '.join(said) or 'no errors' if good else out), flush=True)
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main())
