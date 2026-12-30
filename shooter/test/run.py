#!/usr/bin/env python3
"""Play Hollow Moon by itself in jnext, and see that nothing goes wrong.

    python3 shooter/test/run.py [--shot] [--only NAME]

It makes copies of the game in which a pilot takes the place of the stick, at the speed
of both cores:
  STAGE1 to 5  each stage by the way through it that make/check.py finds, shooting and
               bombing all the time. Land, fuel and heart count. Enemies are let past,
               but the times they touch the ship are counted
  THROUGH      all five in one go from one tank of fuel, and on to the second moon
  GIANT1 to 5  the same on the second moon and those after it, where the enemies are giants
  FAIR1 to 5   each stage with everything able to hit the ship. The pilot has a simple
               eye for enemies. Each time it is hit it starts again and dodges the other
               way, and looks further or less far ahead, up to 40 times
  ROOM1 to 5   nobody shoots, so every saucer flies its whole way: none may be in the rock.
               ROOMB1 to 5 is the second moon. What counts there is the middle of a giant,
               as big as a small one: the rest of it is too big for the tunnels
  PUSHES1, 2   the real joystick and keys, set to one button and to two
  BOMBS        bombs dropped from many heights and moments: none goes through a tank
  CHOICE1, 2   choosing that on the title
  WHOLE        the game as it is, from the title to the end of a game
A copy also counts late pictures, the ones that took more than a frame, and the most
machines there were at once.
A full or protected card: tools/play.py shooter --card full, and --card protected.
"""
import argparse, concurrent.futures, os, re, shutil, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
GAME = os.path.dirname(HERE)
ROOT = os.path.dirname(GAME)
sys.path.insert(0, os.path.join(GAME, 'make'))
import check

# When a program stops D32BASIC prints OK, and that ends the run
# The lines that see if an enemy touches you
TOUCH = (1710, 1720, 1730, 1740, 1741, 1742, 1743, 1744)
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
    text = change(text, 235, '235 IF TIMER>=T THEN LA=LA+1:T=TIMER+1:GOTO 280')
    text = change(text, 1488, '1488 Z=-(K1>0)-(K2>0)-(K3>0)-(K4>0)-(K5>0)-(K6>0)-(K7>0)-(K8>0):IF Z>MO THEN MO=Z')
    return add(text, ['1489 RETURN', '1462 IF FU<MF THEN MF=FU', '55 MF=160'])


SAY = '"LATE";LA;"OF";L;"LOWEST FUEL";MF;"TOUCHED";HT;"SCORE";SC;"MOST AT ONCE";MO'


def pilot(first, last, safe, moon=1):
    """The game with the way through it from stage first to stage last in place of the stick."""
    path = check.way()
    path += [path[-1]] * (5 * 240 + 200 - len(path))
    ways = [''.join(chr(48 + y // 4) for y in path[i:i + 200]) for i in range(0, 1200, 200)]
    text = counts(game()).replace('50 CLEAR 11000:', '50 CLEAR 14000:DIM W$(6):')
    text = change(text, 60, '60 GOSUB 5000:J=%d:RN=%d:GOSUB 5400' % (first, moon))              # no title
    text = change(text, 5510, re.search(r'^5510 .*$', text, re.M)[0].replace('Y=70', 'Z=J*240-240:W=INT(Z*.005):Y=ASC(MID$(W$(W),Z-W*200+1,1))*4-190'))
    text = change(text, 1510, '1510 B=3:U=0:Z=INT(L*.125)+(J0-1)*240+1:W=INT(Z*.005):IF W>5 THEN W=5:Z=1199')
    text = change(text, 1520, '1520 Z=ASC(MID$(W$(W),Z-W*200+1,1))*4-190:V=(Z<Y-1)-(Z>Y+1)')
    if safe:
        for n in TOUCH:
            text = change(text, n, re.search(r'^%d .*$' % n, text, re.M)[0].replace('DE=1', 'HT=HT+1'))
        text = change(text, 600, '600 PRINT "CRASH";J;WC;"X";C;R;Q;"FUEL";FU:END')
    else:
        # Up or down out of the way of what comes nearest, if there is room there
        text = add(text, ['1521 E=0:ZA=60+((TR*21) AND 63):ZB=17+((TR*5) AND 7):GOSUB 8961', '8969 RETURN'] + ['%d IF K%d THEN IF K%d<5 THEN Z=X%d-X-8:IF Z>-22 THEN IF Z<ZA THEN Z1=Y%d+V%d*Z*.3-Y:IF ABS(Z1)<ZB THEN E=1:E3=Z1'
                          % (8960 + i, i, i, i, i, i) for i in range(1, 9)] +
                   ['1526 IF E=0 THEN 1530 ELSE V=1:IF E3>0 THEN V=-1',
                    '1527 V=V*(1-2*(TR AND 1)):GOSUB 8901:IF Q THEN V=-V:GOSUB 8901:IF Q THEN V=0',
                    '1528 GOTO 1530',
                    '8901 R=INT((Y+8+V*13)*.125):Q=1:IF Y<14 AND V<0 THEN RETURN ELSE FOR Z=0 TO 4:C=INT((X+SX)*.125)+Z:C=C+40*(C>39)',
                    '8902 Q=ZXMAP(C,R):IF Q THEN RETURN ELSE NEXT:RETURN'])
        text = change(text, 600, '600 PRINT "LOST ON";JS;L:TR=TR+1:IF TR>40 THEN PRINT "GIVES UP":END ELSE J=JS:J0=J:FD=0:GOSUB 5400:GOTO 110')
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


def room(stage, moon):
    """The saucers' four corners, looked at each time they think. Half of a slope is sky."""
    text = pilot(stage, stage, True, moon).replace('1510 B=3:', '1510 FU=160:B=%s:' % ('-3*(L>1500)' if stage == 5 else 0))
    text = change(text, 2135, '2135 Z=9+AE:ZXSPRITE I,Z:IF XE<0 OR XE>300 THEN RETURN ELSE SN=SN+1:Q9=0:FOR Y9=3 TO 12 STEP 9:FOR X9=3 TO 12 STEP 9')
    text = add(text, ['2136 CF=(XE+X9+SX)*.125:RF=(YE+Y9)*.125:C=INT(CF):R=INT(RF):IF C>39 THEN C=C-40',
                      '2137 Q=ZXMAP(C,R):GOSUB 1850:IF Q>96 THEN IF Q<152 THEN Q9=1', '2138 NEXT X9,Y9:RI=RI+Q9:RETURN'])
    return text.replace('PRINT "FLOWN";', 'PRINT "SAUCERS SEEN";SN;"IN THE LAND";RI:PRINT "FLOWN";').replace(
        'PRINT "HEART OUT";', 'PRINT "SAUCERS SEEN";SN;"IN THE LAND";RI:PRINT "HEART OUT";')


# Stick and keys, at these moments of stage 1. Up, right, down with a key, left with an arrow.
# Then fire, the second button, and fire again
MOVES = [(10, 'joystick 1 8'), (20, 'joystick 1 0'), (30, 'joystick 1 1'), (40, 'joystick 1 0'),
         (50, 'press "a"'), (60, 'release "a"'), (70, 'press "ext:left"'), (80, 'release "ext:left"'),
         (90, 'joystick 1 16'), (94, 'joystick 1 0'), (170, 'joystick 1 32'), (174, 'joystick 1 0'),
         (250, 'joystick 1 16'), (254, 'joystick 1 0')]
# Where the ship is after each push, then how many shots and bombs are out, with one button and with two
WENT = [r'(?s)AT 64 50.*AT 84 50.*AT 84 70.*AT 64 70.*' + out for out in ('OUT 1 1.*OUT 1 1.*OUT 1 1', 'OUT 1 0.*OUT 0 1.*OUT 1 0')]


def controls(two):
    """The game with the real stick and keys, for one button or two. It prints # and a letter when it is time for a move."""
    text = change(game(), 60, '60 TW=%d:GOSUB 5000:GOSUB 5400' % two)
    for n in TOUCH:
        text = change(text, n, '%d REM' % n)
    text = change(text, 1320, '1320 RETURN')            # nothing for a shot to hit
    lines = ['222 IF L=%d THEN PRINT "#%c"' % (at, 97 + i) for i, (at, _) in enumerate(MOVES)]
    lines = ['%d%s' % (221 + i, l[3:]) for i, l in enumerate(lines[:8])] + ['%d%s' % (291 + i, l[3:]) for i, l in enumerate(lines[8:])]
    text = change(text, 290, '290 T=TIMER+1')
    lines += ['300 IF L=26 OR L=46 OR L=66 OR L=86 THEN PRINT "AT";X;Y', '301 IF L=100 OR L=180 OR L=260 THEN PRINT "OUT";P1+P2;Q1+Q2',
              '302 IF L<270 THEN 110 ELSE END']
    text = add(change(text, 220, '220 IF DE OR WI THEN END'), lines)
    script = 'var last = 0\non io_write 0x10EF do\n'
    for i, (_, do) in enumerate(MOVES):
        script += '    if last == 35 and VALUE == %d then\n        %s\n    end\n' % (97 + i, do)
    return text, script + '    set last = VALUE\nend\n' + END


# The choice itself: past the title, with one push to the right or none
def bombs():
    """Line 2450 alone, with one tank on level land and bombs that fall past or on it. A bomb that is
    seen well over a tank, 7 points or less to one side, must set it off."""
    text = change(game(), 60, '60 GOSUB 5000:GOSUB 5400:SX=0:ZXTILE (0,0)-(39,28),0:ZXTILE (0,26)-(39,28),97:BB=0:BM=0')
    return add(text, ['61 FOR HY=20 TO 180 STEP 20:FOR SH=0 TO 3:FOR XX=0 TO 60 STEP 4:ZXTILE (0,24)-(39,25),0:ZXTILE (20,24),152:ZXTILE (21,24),153:ZXTILE (20,25),154:ZXTILE (21,25),155',
                      '62 G=160-XX:H=HY:VE=.6:TT=SH:SX=0:SE=0:I=12:FU=100:BT=0:BH=0',
                      '63 G=G+1:SX=SX+1:H=H+VE:VE=VE+.09:TT=TT+1:IF ABS(G+SX-160)<7 THEN IF H>183 THEN SE=1',
                      '64 IF (TT AND 3) THEN 63 ELSE GG=G:HH=H:VV=VE:GOSUB 2450:IF Q=0 THEN IF VE>3.4 THEN VE=3.4:GOTO 63 ELSE GOTO 63',
                      '65 IF SE THEN BB=BB+1:IF BT=0 THEN BM=BM+1',
                      '66 NEXT XX,SH,HY:PRINT "BOMBS ON A TAN";BB;"THROUGH IT";BM:END'])


RIGHT = 'on frame 1250 do\n    joystick 1 1\nend\non frame 1260 do\n    joystick 1 0\nend\n'
CHOSEN = 'on frame 1760 do\n    press "space"\nend\non frame 1770 do\n    release "space"\nend\n'


# The game as it is: past the title, to the end of a game with the stick left alone
WHOLE = 'on frame 1250 do\n    press "space"\nend\non frame 1270 do\n    release "space"\nend\n'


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
            jobs.append(('STAGE%d%s' % (s, end), pilot(s, s, True), 4200, END, fast,
                         shots(*range(1000, 2800, 300)), 'HEART OUT' if s == 5 else 'FLOWN'))
            for moon in (1, 2):
                jobs.append(('ROOM%s%d%s' % ('B' if moon > 1 else '', s, end), room(s, moon), 4200, END, fast,
                             shots(*range(1000, 2800, 200)), r'SEEN [1-9][0-9]* IN THE LAND 0\b'))
            jobs.append(('GIANT%d%s' % (s, end), pilot(s, s, True, 1 + s), 4200, END, fast,
                         shots(*range(1000, 2800, 200)), 'HEART OUT' if s == 5 else 'FLOWN'))
        jobs.append(('THROUGH' + end, pilot(1, 5, True), 15000, END, fast, '', r'(?s)HEART OUT.*SECOND MOON'))
        for s in range(1, 6):
            jobs.append(('FAIR%d%s' % (s, end), pilot(s, s, False), 40000, END, fast, '', 'HEART OUT' if s == 5 else 'FLOWN'))
        jobs.append(('BOMBS' + end, bombs(), 9000, END, fast, '', 'ON A TAN [1-9][0-9]+ THROUGH IT 0'))
        for two in (0, 1):
            text, script = controls(two)
            jobs.append(('PUSHES%d%s' % (two + 1, end), text, 1800, script, fast, '', WENT[two]))
        for two in (0, 1):
            jobs.append(('CHOICE%d%s' % (two + 1, end), change(game(), 60, '60 GOSUB 7000:PRINT "CHOICE";TW:END'), 2500,
                         (RIGHT if two else '') + CHOSEN + END, fast, shots(1380, 1720), 'CHOICE %d' % two))
        jobs.append(('WHOLE' + end, game(), 6000, WHOLE, fast, shots(700, 1200, 1700, 2100, 5900), ''))
    jobs = [j for j in jobs if a.only in j[0]]
    ok = True
    with concurrent.futures.ThreadPoolExecutor(os.cpu_count()) as pool:
        done = {pool.submit(play, *j[:6]): j for j in jobs}
        for f in concurrent.futures.as_completed(done):
            j, out = done[f], re.sub(r'\s+', ' ', re.sub(r'#[a-z]\s*', '', f.result()).replace('\n', ' / '))
            said = [l for l in out.split(' / ') if re.search(r'BOMBS|SAUCERS|CHOICE|FLOWN|HEART|MOON|CRASH|AT |OUT |LOST|GIVES|ERROR|NO PICTURE', l)]
            good = not re.search(r'ERROR|CRASH|GIVES|NO PICTURE', out) and bool(re.search(j[6], out))
            ok &= good
            print('%-4s %-13s %s' % ('ok' if good else 'BAD', j[0], '; '.join(said) or 'no errors' if good else out), flush=True)
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main())
