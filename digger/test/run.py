#!/usr/bin/env python3
"""Play Brock by itself in jnext, and see that nothing goes wrong.

    python3 digger/test/run.py [--only NAME] [--core old|new] [--shot]

At the speed of both cores:
  WAY1 to 20   each level is played to its door by the way in make/ways.txt, and has to take the steps
               and make the points that make/solve.cpp says. Steps that took longer than their 8
               frames are counted
  RULES1 to 8  levels full of everything at random, and random moves. Every tenth step the whole map
               has to be the same in the game and in solve.cpp. It also counts slow steps
  RETRY3 to 17 a level is begun again by R, then after losing, and then played to its door. It has to
               start from the same map, lists and picture each time
  EDIT         the editor, by keys and joystick: draw a level, try it, save it, leave, and play it
               from the card. The file has to say what was drawn
  MOUSE        the same with the mouse
  FRIEND       levels typed on another machine: short lines, LF line ends, small letters
  WHOLE        the title, how to play, a level lost, and out again
  TITLE        the title stays while it waits for fire, and the editor when the card can't be written
  FULL         on a full card: a best score and a new level can't be saved. The game says so and plays on, the
               level is still there to play, and an old level on the card keeps its best score (needs root)
  NOWRITE      the same with a card that is protected
  NOREAD       scores and a level that can't be read: it says so, and doesn't write over them
  OLD          D32BASIC 2.0 is told that it is too old (needs D32_OLD=<path of a 2.0 test build>)
Needs build/solve, which make/levels.py makes.
"""
import argparse, concurrent.futures, os, random, re, shutil, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
GAME = os.path.dirname(HERE)
ROOT = os.path.dirname(GAME)
SOLVE = os.path.join(ROOT, 'build', 'solve')
sys.path.insert(0, HERE)
# When a program stops D32BASIC prints OK, and that ends the run
END = 'on io_write 0x10EF do\n    if VALUE == 75 then\n        exit 0\n    end\nend\n'


def game():
    return open(os.path.join(GAME, 'BROCK.BAS')).read()


def change(text, line, new):
    text, n = re.subn(r'^%d .*$' % line, lambda m: '%d %s' % (line, new), text, flags=re.M)
    assert n == 1, 'line %d is not there' % line
    return text


def add(text, extra):
    lines = [l for l in text.splitlines() if l] + extra
    lines.sort(key=lambda l: int(l.split()[0]))
    assert len({l.split()[0] for l in lines}) == len(lines), 'two lines with one number'
    return '\n'.join(lines) + '\n'


def line(text, n):
    return re.search(r'^%d (.*)$' % n, text, re.M)[1]


def pilot(level, moves, sums):
    """The game with moves in place of the stick, starting at once with one level."""
    text = game().replace('60 CLEAR 10000:', '60 CLEAR 14000:DIM W$(12):')
    parts = [moves[i:i + 200] for i in range(0, len(moves), 200)]
    text = add(text, ['%d W$(%d)="%s"' % (61 + i, i, p) for i, p in enumerate(parts)])
    text = text.replace('DIM W$(12):GOTO 9000', 'DIM W$(12)')
    text = change(text, 80, 'GOTO 9000') if re.search('^80 ', text, re.M) else add(text, ['80 GOTO 9000'])
    text = change(text, 9390, 'O$="":GOTO 9400')
    text = change(text, 3207, 'GOTO 3220')
    text = change(text, 9410, 'HI=1:LV=%d:SL=0:GOTO 3000' % level)
    text = change(text, 3270, 'TIMER=0')
    text = change(text, 3280, 'GOTO 3300')
    text = change(text, 1010, 'Z=TK-1:I=INT(Z/200):Z=Z-I*200+1:G=-1:IF I<13 THEN IF Z<=LEN(W$(I)) THEN G=INSTR(1,"RDLU",MID$(W$(I),Z,1))-1')
    text = change(text, 586, 'BF=0')
    text = change(text, 600, 'PRINT "LOST";TK;SC;DE;"SLOW";SL;SM:END')
    text = change(text, 750, 'PRINT "HOME";TK;SC;"SLOW";SL;SM:END')
    slow = '265 Z=TIMER-T0:IF Z>8 THEN SL=SL+1:IF Z>SM THEN SM=Z'
    if sums:
        text = add(text, ['266 IF TK/10=INT(TK/10) THEN S=0:FOR C=0 TO 299:S=S*3+M(C):S=S-INT(S/9973)*9973:NEXT:PRINT "#";TK;CB;S;SC'])
        slow, text = '267 ' + slow[4:], text        # after the sum has been printed
        text = add(text, ['264 T9=TIMER-T0', '268 IF TK=%d THEN PRINT "TIME UP SLOW";SL;SM:END' % (len(moves) // 10 * 10)])
        slow = slow.replace('Z=TIMER-T0', 'Z=T9')
    return add(text, [slow])


def solver(*args):
    return subprocess.run([SOLVE] + [str(a) for a in args], capture_output=True, text=True).stdout.split('\n')


def rules(n):
    """The first level of this kind that Brock lives in for a while, if he is free to move."""
    for seed in range(n, 10000, 8):
        lev, moves = chaos(n, seed)
        with tempfile.NamedTemporaryFile('w', suffix='.LEV', newline='', delete=False) as f:
            f.write(lev)
        lived = len(solver('trace', f.name, 1, moves)) - 2
        os.unlink(f.name)
        if lived >= 80:
            return lev, moves


def chaos(n, seed):
    """A file of one level, full of everything, and 200 moves."""
    r = random.Random(seed)
    kinds = '.' * 30 + ':' * r.choice((8, 30)) + '*' * 8 + 'O' * 16 + 'P' * r.choice((0, 2, 5)) + '=' * 2 + '#' * 3 + 'BW'
    rows = [[r.choice(kinds) for _ in range(18)] for _ in range(13)]
    left = 14
    for row in rows:
        for x in range(18):
            if row[x] in 'BW':
                left -= 1
                if left < 0:
                    row[x] = '.'
    x, y = r.randrange(2, 16), r.randrange(2, 11)
    if n & 1:                                   # Brock behind stone, so the rest goes on without him
        for a in range(-1, 2):
            for b in range(-1, 2):
                rows[y + b][x + a] = '#'
    rows[y][x] = '@'
    rows[12][17] = 'D'
    moves, way = '', '.'
    for _ in range(200):
        if r.random() < .3:
            way = r.choice('RDLURDLU.')
        moves += way
    text = 'BROCK LEVEL\r\n%-20s\r\nNEED 003 LAMP 200 HILL 1 BEST 0000\r\n' % ('RULES %d' % n)
    return text + ''.join(''.join(q) + '\r\n' for q in rows), moves


def play(name, text, frames, script, fast, shots='', files=None, nex=None, card='', bad=''):
    """Run it, and give back what it printed and the files it wrote."""
    with tempfile.TemporaryDirectory() as td:
        for f in os.listdir(GAME):
            if f.endswith(('.SL2', '.PAL', '.LEV', '.WAV')):
                shutil.copy(os.path.join(GAME, f), td)
        for f, t in (files or {}).items():
            open(os.path.join(td, f), 'w', newline='').write(t)
        open(os.path.join(td, name + '.BAS'), 'w').write(text)
        jds = os.path.join(td, 'moves.jds')
        open(jds, 'w').write(script)
        keep = os.path.join(td, 'keep')
        cmd = [sys.executable, os.path.join(HERE, 'keep.py'), td, keep, '--frames', str(frames), '--script', jds]
        if fast:
            cmd.append('--speed')
        if shots:
            cmd += ['--shot', shots]
        if card:
            cmd += ['--card'] + card.split()
        env = dict(os.environ, BAD_FILES=bad, **({'D32_NEX': nex} if nex else {}))
        out = subprocess.run(cmd, capture_output=True, text=True, env=env).stdout
        made = {}
        if os.path.isdir(keep):
            made = {f: open(os.path.join(keep, f), 'rb').read().decode('latin-1') for f in os.listdir(keep)}
    return out, made


def way_test(n, fast, name, shots):
    moves = open(os.path.join(GAME, 'make', 'ways.txt')).read().split()[n - 1]
    want = solver('trace', os.path.join(GAME, 'BROCK.LEV'), n, moves)[-2].split()
    out, _ = play(name, pilot(n, moves, False), 3000 + len(moves) * 14, END, fast)
    got = re.search(r'HOME\s+(\d+)\s+(\d+)\s+SLOW\s+(\d+)\s+(\d+)', out)
    good = bool(got) and want[0] == 'HOME' and [got[1], got[2]] == want[1:3]
    return good, '%s steps, %s points, %s slow, the longest %s frames' % got.groups() if good else out + ' '.join(want)


def rules_test(n, fast, name, shots):
    lev, moves = rules(n)
    with tempfile.NamedTemporaryFile('w', suffix='.LEV', newline='', delete=False) as f:
        f.write(lev)
    want = solver('trace', f.name, 1, moves)
    os.unlink(f.name)
    text = change(pilot(1, moves, True), 9320, 'REM')
    out, _ = play(name, text, 16000, END, fast, files={'BROCK.LEV': lev})
    got = [tuple(map(int, l.replace('#', '').split())) for l in out.split('\n') if l.startswith('#')]
    sums = [tuple(map(int, l.split())) for l in want if l and l[0].isdigit() and int(l.split()[0]) % 10 == 0]
    end = re.search(r'(LOST|HOME|TIME UP).*', out)
    good = bool(end) and len(got) >= min(len(sums), 1) and got == sums[:len(got)] and len(sums) - len(got) <= 1
    if good:
        return True, '%d maps the same. %s' % (len(got), end[0].strip())
    bad = next((i for i, (a, b) in enumerate(zip(got, sums)) if a != b), len(got))
    return False, 'different at step %d: %s, should be %s. %s' % (bad * 10 + 10, got[bad:bad + 1], sums[bad:bad + 1], out[-300:])


def retry_test(n, fast, name, shots):
    """Play a while, start again by R, play on, lose, try again, and then go all the way to the door.
    The map, the lists, the creatures and the picture have to be the same at each of the three starts."""
    moves = open(os.path.join(GAME, 'make', 'ways.txt')).read().split()[n - 1]
    want = solver('trace', os.path.join(GAME, 'BROCK.LEV'), n, moves)[-2].split()
    text = pilot(n, moves, False)
    text = change(text, 600, 'TR=TIMER:IF RN=3 THEN PRINT "LOST AGAIN":END')
    text = change(text, 2960, 'PRINT "SPARE";T-TIMER:A$="":TR=TIMER:RETURN')
    text = change(text, 3270, 'WT=TIMER-TR:TIMER=0')
    text = change(text, 3280, 'GOTO 3291')
    text = add(text, [
        '268 IF TK=%d AND RN<3 THEN DE=5:IF RN=2 THEN DE=2' % (len(moves) * 2 // 3),
        '3291 PRINT "WAIT";WT:RN=RN+1:S=W2+CB*3+DR*5+NE*7+LT+ND+SC:FOR C=20 TO 279:S=S*3+M(C):S=S-INT(S/9973)*9973:NEXT',
        '3292 FOR I=2 TO 13:FOR J=1 TO 18:C=I*20+J:S=S*3+K(C)+SN(C):S=S-INT(S/9973)*9973:NEXT J,I:FOR I=1 TO W2:S=S*3+WQ(I+P2):S=S-INT(S/9973)*9973:NEXT',
        '3293 FOR I=1 TO NE:FOR J=I TO I+20 STEP 20:S=S*3+EC(I)+ED(I)+XE(J)+YE(J)+UE(J)+VE(J)+FE(J):S=S-INT(S/9973)*9973:NEXT J,I',
        '3294 FOR Y=18 TO 239 STEP 4:FOR X=2 TO 319 STEP 8:S=S*3+PPOINT(X,Y):S=S-INT(S/9973)*9973:NEXT X,Y:PRINT "START";S:GOTO 3300'])
    out, _ = play(name, text, 6000 + len(moves) * 30, END, fast)
    sums, waits = re.findall(r'START\s+(\d+)', out), re.findall(r'WAIT\s*(-?\d+)', out)
    spare = re.findall(r'SPARE\s*(-?\d+)', out)
    got = re.search(r'HOME\s+(\d+)\s+(\d+)', out)
    good = len(sums) == 3 and len(set(sums)) == 1 and got and list(got.groups()) == want[1:3] and 'ERROR' not in out
    return good, 'three starts the same. By R in %s frames, after the box in %s, spare %s' % (waits[1], waits[2], spare) if good else out


def main():
    import hands
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('--only', default='', help='just the tests whose names begin with this')
    p.add_argument('--core', choices=('old', 'new'))
    p.add_argument('--shot', action='store_true', help='save pictures in build/shots')
    a = p.parse_args()
    jobs = []
    for fast in (False, True):
        if a.core and fast != (a.core == 'new'):
            continue
        end = 'F' if fast else ''
        jobs += [('WAY%d%s' % (n, end), way_test, n, fast) for n in range(1, 21)]
        jobs += [('RULES%d%s' % (n, end), rules_test, n, fast) for n in range(1, 9)]
        jobs += [('RETRY%d%s' % (n, end), retry_test, n, fast) for n in (3, 8, 12, 17)]
        jobs += [(k + end, f, 0, fast) for k, f in hands.TESTS.items()]
    names = a.only.split(',')
    jobs = [j for j in jobs if any(re.fullmatch(o + r'(F|)|' + o + r'\d*F?', j[0]) for o in names) or not a.only]
    ok = True
    with concurrent.futures.ThreadPoolExecutor(os.cpu_count()) as pool:
        done = {pool.submit(f, n, fast, name, a.shot): name for name, f, n, fast in jobs}
        for f in concurrent.futures.as_completed(done):
            good, say = f.result()
            ok &= good
            print('%-4s %-9s %s' % ('ok' if good else 'BAD', done[f], say if good else say[-1500:]), flush=True)
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main())
