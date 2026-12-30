#!/usr/bin/env python3
"""Play Cinder by itself in jnext, and see that nothing goes wrong.

    python3 maze/test/run.py [--shot]

It makes copies of the game in which a route, worked out here, takes the place of the
stick, at the speed of both cores:
  LEVEL1 to 4    every castle to the last coin. No knight can catch the dragon
  LEVEL9 and 12  the fast castles, where they can, to the end of the game
  MOVES          the real joystick and keys, and turns pushed for before the corner
  NEXT           from one castle to the next, and an extra life on the way
  WHOLE          the game as it is, from the title to the end of a game
  MAGPIE         a magpie who keeps close to the dragon, and is caught
  TUNNEL         knights told to turn back at the very end of a tunnel, every time
  SAVE           a best score saved to a good card, a full one (as root only) and a protected one
A copy also stops if a knight ever leaves the paths, and counts late pictures.
"""
import argparse, concurrent.futures, os, re, shutil, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
GAME = os.path.dirname(HERE)
ROOT = os.path.dirname(GAME)
sys.path.insert(0, os.path.join(GAME, 'make'))
import check

# When a program stops D32BASIC prints OK, and that ends the run
END = 'on io_write 0x10EF do\n    if VALUE == 75 then\n        exit 0\n    end\nend\n'


def route(maze):
    """The way to go from each cell, always to the nearest coin, till there are none."""
    path = check.paths(maze)
    gold = {(r, c) for r, c in path if maze[r][c] in '.O'}
    at, ways = check.START, ''
    gold.discard(at)
    while gold:
        came, todo = {at: None}, [at]
        for cell in todo:
            if cell in gold:
                break
            for way in check.WAYS:
                n = check.step(cell, way)
                if n in path and n not in came:
                    came[n] = (cell, way)
                    todo.append(n)
        leg, end = '', cell
        while came[cell]:
            cell, way = came[cell]
            leg = str(way) + leg
        ways += leg
        at = end
        gold.discard(at)
    return ways + '0'


def change(text, line, new):
    text, n = re.subn(r'^%d .*$' % line, lambda m: new, text, flags=re.M)
    assert n == 1, 'line %d is not there' % line
    return text


def copy(level, safe):
    """The game's text with the route in place of the stick."""
    text = open(os.path.join(GAME, 'CINDER.BAS')).read()
    ways = route(check.castles()[(level - 1) % 4])
    # A tunnel is longer in the game than in the drawing: three more cells to decide in
    maze, at, out = check.castles()[(level - 1) % 4], check.START, ''
    for w in ways:
        n = check.step(at, int(w))
        out += w * (4 if abs(n[1] - at[1]) > 1 else 1)
        at = n
    parts = [out[i:i + 200] for i in range(0, len(out), 200)]
    text = change(text, 1210, '1210 RETURN')
    text = change(text, 1530, '1530 TI=TI+1:Z=INT((TI-1)/200):W=ASC(MID$(RU$(Z),TI-Z*200))-48:Z=0:WT=L+1')
    text = change(text, 2030, '2030 IF E=0 THEN PRINT "LOST";I;PK:END')
    text = change(text, 230, '230 IF TIMER>T THEN LA=LA+1:T=TIMER+1:GOTO 110 ELSE T=TIMER+1:GOTO 110')
    text = change(text, 700, '700 PRINT "CLEAR";LV;"FRAMES";L;"LATE";LA;"SCORE";SC;"CAUGHT";CA;"HOME";HO;"STOLEN";ST;"BIRDS";BC:FOR I=0 TO 39:FOR R=2 TO 29:Q=ZXMAP(I,R):IF Q=1 OR Q=2 THEN PRINT "LEFT OVER";I;R:NEXT R,I:END ELSE NEXT R,I:END')
    text = change(text, 2620, '2620 CA=CA+1')
    text = text.replace('2350 K(I)=8:', '2350 HO=HO+1:K(I)=8:')
    text = text.replace('2730 ZXTILE', '2730 ST=ST+1:ZXTILE').replace('2810 IF', '2810 BC=BC+1:IF')
    text = change(text, 620, '620 PRINT "GAME OVER";SC:END')
    text = change(text, 5700, '5700 TI=0:LA=0')
    text = text.replace('LI=4:LV=1:', 'LI=4:LV=%d:' % level)
    text = change(text, 60, '60 GOSUB 5000:GOSUB 5400:GOSUB 5700:GOSUB 5800')   # no title or tune
    if safe:
        text = text.replace('THEN DE=1:RETURN', 'THEN RETURN')
    text = text.replace('50 CLEAR 8000:', '50 CLEAR 12000:')
    extra = ['8007 DIM RU$(9)'] + ['%d RU$(%d)="%s"' % (8301 + i, i, p) for i, p in enumerate(parts)]
    lines = text.splitlines() + extra
    lines.sort(key=lambda l: int(l.split()[0]))
    return '\n'.join(lines) + '\n'


def onwards():
    """Castle 4 with only 12 coins to take and 9,950 points: an extra life, and on to castle 5."""
    text = copy(4, True)
    text = change(text, 60, '60 GOSUB 5000:SC=9950:GOSUB 5400:DN=12:GOSUB 5700:GOSUB 5800')
    text = change(text, 700, '700 PRINT "CLEAR";LV;SC;LI')
    return text.replace('T=TIMER+1:GOTO 110', 'T=TIMER+1:IF LV=4 OR L<60 THEN 110 ELSE PRINT "CASTLE";LV;DN;LI:END')


def saving():
    """The end of a game with 500 points, a best score. It prints what the game would say about saving it."""
    text = open(os.path.join(GAME, 'CINDER.BAS')).read()
    text = change(text, 60, '60 GOSUB 5000:SC=500:GOSUB 5400:GOSUB 5700:LI=1:GOTO 610')
    return change(text, 640, '640 PRINT "SAVED: ";SJ$;".":GOSUB 8810:PRINT "READ";HI:END')


def magpie(level):
    """A magpie who looks for coins round the dragon, so that they meet."""
    text = copy(level, True).replace('Z=HC+RND(13)-7:Z1=HR+RND(13)-7', 'Z=INT(X/8)+RND(9)-4:Z1=INT(Y/8)+RND(9)-4')
    return text.replace('T5=L+800', 'T5=L+100')


# The game as it is: past the title, to the end of a game with the stick left alone
WHOLE = 'on frame 700 do\n    press "space"\nend\non frame 720 do\n    release "space"\nend\n'

# Sticks and keys, at these pictures after the start of castle 1. Each is a short push
# and most are let go before the corner. The dragon starts to the left, and must then go
# up, right (the stick is pushed on a slant), back left at once, down, and right.
MOVES = [(45, 'joystick 1 8'), (49, 'joystick 1 0'), (90, 'joystick 1 9'), (94, 'joystick 1 0'),
         (104, 'press "o"'), (108, 'release "o"'), (125, 'press "a"'), (129, 'release "a"'),
         (137, 'press "ext:right"'), (141, 'release "ext:right"')]
WENT = 'D 2 D 3 D 0 D 2 D 1 D 0'


def controls():
    """The game with the real stick and keys. It prints # and a letter when it is time for a move."""
    text = open(os.path.join(GAME, 'CINDER.BAS')).read()
    text = change(text, 60, '60 GOSUB 5000:GOSUB 5400:GOSUB 5700:GOSUB 5800:D0=9')
    text = text.replace('THEN DE=1:RETURN', 'THEN RETURN')
    lines = text.splitlines() + ['%d IF L=%d THEN PRINT "#%c"' % (240 + i, at, 97 + i) for i, (at, _) in enumerate(MOVES)]
    lines += ['238 IF D<>D0 THEN D0=D:PRINT "D";D', '260 IF L<175 THEN 110 ELSE END']
    lines = [l.replace('T=TIMER+1:GOTO 110', 'T=TIMER+1') if l.startswith('230 ') else l for l in lines]
    lines.sort(key=lambda l: int(l.split()[0]))
    script = 'var last = 0\non io_write 0x10EF do\n'
    for i, (_, do) in enumerate(MOVES):
        script += '    if last == 35 and VALUE == %d then\n        %s\n    end\n' % (97 + i, do)
    return '\n'.join(lines) + '\n', script + '    set last = VALUE\nend\n' + END


def play(name, text, frames, script, fast, shots='', card=''):
    with tempfile.TemporaryDirectory() as td:
        for f in ('CINDER.SL2', 'CINTITLE.SL2'):
            shutil.copy(os.path.join(GAME, f), td)
        open(os.path.join(td, name + '.BAS'), 'w').write(text)
        jds = os.path.join(td, 'moves.jds')
        open(jds, 'w').write(script)
        cmd = [sys.executable, os.path.join(ROOT, 'tools', 'play.py'), td, '--frames', str(frames), '--script', jds]
        if fast:
            cmd.append('--speed')
        if card:
            cmd += ['--card', card]
        if shots:
            cmd += ['--shot', shots]
        r = subprocess.run(cmd, capture_output=True, text=True)
    return r.stdout


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('--shot', action='store_true', help='save pictures in build/shots')
    p.add_argument('--only', default='', help='just the tests with this in their name')
    a = p.parse_args()
    jobs = []
    for fast in (False, True):
        for level in (1, 2, 3, 4, 9, 12):
            safe = level < 5
            jobs.append(('LEVEL%d%s' % (level, 'FAST' if fast else ''), copy(level, safe), 5000, END, fast,
                         '1000,1800,2600' if a.shot else '', r'CLEAR|GAME OVER' if not safe else 'CLEAR'))
    for fast in (False, True):
        text, script = controls()
        jobs.append(('MOVES' + ('FAST' if fast else ''), text, 1500, script, fast, '', WENT.replace(' ', r'\s+')))
        jobs.append(('NEXT' + ('FAST' if fast else ''), onwards(), 2200, END, fast, '', r'CLEAR 4 .* 5 \s*CASTLE 5 '))
        text = open(os.path.join(GAME, 'CINDER.BAS')).read()    # the game as it is, title and all
        jobs.append(('WHOLE' + ('FAST' if fast else ''), text, 5500, WHOLE, fast, '660,1100,2900,4000,4400,5400' if a.shot else '', ''))
        tunnel = copy(2, True).replace('2030 IF', '2028 IF E>31 THEN IF K<2 THEN RV(I)=1\n2030 IF')
        jobs.append(('TUNNEL' + ('FAST' if fast else ''), tunnel, 5000, END, fast, '', 'CLEAR'))
        for level in (1, 3):
            jobs.append(('MAGPIE%d%s' % (level, 'FAST' if fast else ''), magpie(level), 5000, END, fast,
                         '900,1000,1100,1200,1300' if a.shot else '', r'STOLEN *[1-9]\d* *BIRDS *[1-9]'))
    for card, says in (('', r'SAVED: \.\s*READ 500'), ('full', r'SAVED: CARD FULL\.\s*READ 0'),
                       ('protected', r'SAVED: CARD PROTECTED\.\s*READ 0')):
        if card != 'full' or os.geteuid() == 0:
            jobs.append(('SAVE' + card.upper(), saving(), 1500, END, True, '', says, card))
    jobs = [j for j in jobs if a.only in j[0]]
    ok = True
    with concurrent.futures.ThreadPoolExecutor(os.cpu_count()) as pool:
        done = {pool.submit(play, *j[:6], *j[7:]): j for j in jobs}
        for f in concurrent.futures.as_completed(done):
            j, out = done[f], re.sub(r'#[a-z]\s*', '', f.result())
            said = [l for l in out.splitlines() if re.search(r'^D |CLEAR|CASTLE|GAME OVER|LOST|LEFT|SAVED|READ|ERROR|NO PICTURE', l)]
            # every knight who was caught must have got home, but for the last ones
            runs = re.search(r'CAUGHT *(\d+) *HOME *(\d+)', out)
            good = not (runs and int(runs[1]) - int(runs[2]) > 2) and not re.search(r'ERROR|LOST|LEFT OVER|NO PICTURE', out) and bool(re.search(j[6], out))
            ok &= good
            print('%-4s %-13s %s' % ('ok' if good else 'BAD', j[0], '; '.join(said) or 'no errors' if good else out), flush=True)
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main())
