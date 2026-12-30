#!/usr/bin/env python3
"""Play Talking Android Attack by itself in jnext, and see that nothing goes wrong.

    python3 android/test/run.py [--shot] [--only NAME]

It makes copies of the game with a few lines changed, and runs each at the speed of both cores:
  PLAY1 to 3   a pilot in place of the stick: it fights, finds the way out and goes from room to
               room until its energy is gone
  PILOT12      the same from room 12, with energy that never ends, for a minute in the fullest rooms
  FULL1, 10    you shoot all the time and nobody can be hurt, for 900 loops. Counts the loops that
  and 14       take longer than their two frames
  SAYS14       the same, with somebody speaking all the time
  PLACES       rooms 1 to 16: nobody starts in a wall or touching anybody else
  HANDS        the real keys and joystick: walking, standing still to shoot, and through walls
               while there is energy for it
  ALONE        the game as it is, from the title, with nobody at the keys
"""
import argparse, concurrent.futures, glob, os, re, shutil, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
GAME = os.path.dirname(HERE)
ROOT = os.path.dirname(GAME)

LATE = {False: 10, True: 3}     # the most loops in a hundred that may be late: older cores, 3.03

# When a program stops D32BASIC prints OK, and that ends the run. So nothing else may print a K
END = 'on io_write 0x10EF do\n    if VALUE == 75 then\n        exit 0\n    end\nend\n'

# The pilot. Cells are 0 to 14, five across. W() is the way to go from each to the opening on the
# right, found once in each room: 1 right, 2 left, 3 down, 4 up. In play it fights until all the androids
# are gone or half the time is, and then it leaves. It looks only at the android that has just had
# its turn, so it costs little.
PILOT = '''
1000 IF L=1 THEN GOSUB 9000
1010 F=0:H=0:V=0:IF RL>0 OR J<1 THEN 1040 ELSE IF AS(J)<>1 AND AS(J)<>4 THEN 1040
1020 QX=AX(J)-X:QY=AY(J)-Y:IF ABS(QX)>130 OR ABS(QY)>130 THEN 1040
1030 IF ABS(QX)<8 OR ABS(QY)<8 OR ABS(ABS(QX)-ABS(QY))<9 THEN F=1:H=SGN(QX)*-(ABS(QX)>7):V=SGN(QY)*-(ABS(QY)>7):RETURN
1040 IF NA>0 AND TL>18 THEN RETURN
1050 C=INT((X-8)/56):R=INT((Y-24)/64):Z=W(C+5*R):IF Z>2 THEN 1070
1060 QY=60+64*R-Y:IF ABS(QY)>2 THEN V=SGN(QY):RETURN ELSE H=3-2*Z:RETURN
1070 QX=40+56*C-X:IF ABS(QX)>2 THEN H=SGN(QX):RETURN ELSE V=7-2*Z:RETURN
9000 FOR I=0 TO 14:W(I)=0:NEXT:W(9)=1
9010 Q=0:FOR R=0 TO 2:FOR C=0 TO 4:I=C+5*R:IF W(I)>0 THEN 9060
9020 IF C<4 THEN IF W(I+1)>0 AND ZXMAP(9+7*C,8+8*R)=0 THEN W(I)=1:GOTO 9060
9030 IF C>0 THEN IF W(I-1)>0 AND ZXMAP(2+7*C,8+8*R)=0 THEN W(I)=2:GOTO 9060
9040 IF R<2 THEN IF W(I+5)>0 AND ZXMAP(6+7*C,12+8*R)=0 THEN W(I)=3:GOTO 9060
9050 IF R>0 THEN IF W(I-5)>0 AND ZXMAP(6+7*C,4+8*R)=0 THEN W(I)=4 ELSE Q=1 ELSE Q=1
9060 NEXT C,R:IF Q THEN 9010
9070 TIMER=0:T=2:RETURN
'''

# Keys and sticks, at these loops, and what must come of it. The walls are at columns 9, 16 and 23
KEYS = [(5, 'press "p"'), (9, 'release "p"'), (12, 'press "ext:down"'), (15, 'release "ext:down"'),
        (20, 'press "space"'), (24, 'press "ext:up"'), (28, 'release "ext:up"'),
        (34, 'press "o"'), (38, 'release "o"'), (42, 'release "space"'),
        (46, 'joystick 1 0x10'), (50, 'joystick 1 0x19'), (54, 'joystick 1 0x10'), (58, 'joystick 1 0'),
        (70, 'press "p"')]
CAME = r'AT +33 +133 +SHOT +0 +-8 +SHOT *-8 +0 +SHOT +8 +-8 +AT +33 +133 +HOLE +3 +HOLE +2 +DEAD +2 '


def game():
    return open(os.path.join(GAME, 'ANDROID.BAS')).read()


def change(text, lines):
    """Put these lines in, each in place of the one with its number if there is one."""
    prog = {int(l.split()[0]): l for l in text.splitlines() if l.strip()}
    for l in filter(None, lines.splitlines()):
        prog[int(l.split()[0])] = l
    return '\n'.join(prog[n] for n in sorted(prog)) + '\n'


def swap(text, old, new):
    assert text.count(old) == 1, '%s is there %d times' % (old, text.count(old))
    return text.replace(old, new)


COUNT = '220 LA=LA-(TIMER>=T):LL=LL+1\n'


def pilot(seed, room=1):
    text = change(game(), PILOT + COUNT + '''
50 CLEAR 3000:DIM W(14):GOSUB 8000:Z=RND(-%d)
60 GOSUB 5000:LV=%d:GOSUB 5200
230 IF TIMER<T THEN 230 ELSE T=TIMER+2:GOTO 110
680 PRINT "OVER, ROOM";LV;"SCORE";SC;"LATE";LA;"OF";LL:END''' % (seed, room))
    text = swap(text, '740 GOSUB 5600:', '740 PRINT "OUT OF";LV;"LEFT";NA;"ENERGY";EN:GOSUB 5600:')
    if room > 1:
        text = swap(text, 'EN=EN-1:GOSUB 4600\n', 'HU=HU+1:GOSUB 4600\n')
        text = swap(text, '230 IF TIMER<T THEN 230 ELSE T=TIMER+2:GOTO 110',
                    '230 IF TIMER<T THEN 230 ELSE T=TIMER+2:IF LL<1500 THEN 110 ELSE PRINT "HURT";HU:GOTO 680')
    return text


def full(room, talk):
    """An android that would blow up goes back to where it started, so that none are ever lost."""
    text = change(game(), COUNT + '''
50 CLEAR 3000:DIM SX(16),SY(16):GOSUB 8000:Z=RND(-1)
60 GOSUB 5000:LV=%d:GOSUB 5200
200 DE=0
230 IF TIMER<T THEN 230 ELSE T=TIMER+2:IF L<900 THEN 110 ELSE PRINT "ANDROIDS";AC;"LATE";LA:END
1000 F=1:H=((L AND 32)>0)-((L AND 32)=0):V=((L AND 64)>0)-((L AND 64)=0):IF L AND 16 THEN V=0:RETURN ELSE RETURN
3300 ZXSPRITE K,13:SC=SC+50
3310 AX(K)=SX(K):AY(K)=SY(K)
4270 IF TL=0 THEN TL=36
5452 SX(I)=AX(I):SY(I)=AY(I)''' % room)
    return swap(text, 'CH=L+100+RND(150)', 'CH=L+2') if talk else text


def places():
    return change(game(), '''
60 GOSUB 5000:FOR LV=1 TO 16:ED=1+(LV AND 1):X=24:IF ED=2 THEN X=280
62 GOSUB 5200:Q=0:FOR I=1 TO N+1:K=I:IF I>N THEN K=17
64 IF ZXHIT(K)>=0 THEN Q=Q+1
66 FOR C=0 TO 1:FOR R=0 TO 1:IF ZXMAP((PX+C*15)/8,(PY+R*15)/8) THEN Q=Q+1
68 NEXT R,C,I:PRINT "ROOM";LV;"HAS";NA;"BAD";Q:RX=RX+1:NEXT:END'''.replace(
        '66 FOR C', '65 PX=CX:PY=CY:IF K<17 THEN PX=AX(K):PY=AY(K)\n66 FOR C'))


def keys():
    """An empty room with three upright walls. It prints # and a letter when it is time for a key."""
    text = change(game(), '''
60 GOSUB 5000:GOSUB 5200:FOR I=1 TO N:AS(I)=0:AM(I)=0:ZXSPRITE I OFF:NEXT:AC=0:NA=0:CR=0:ZXSPRITE 17 OFF
62 ZXTILE (3,5)-(36,27),0:FOR C=9 TO 23 STEP 7:ZXTILE (C,12)-(C,20),1:NEXT:TIMER=0
230 IF TIMER<T THEN 230 ELSE T=TIMER+2
231 IF L=18 OR L=65 THEN PRINT "AT";X;Y
600 PRINT "DEAD";EN:END''' + ''.join('\n%d IF L=%d THEN PRINT "#%c"' % (240 + i, at, 97 + i) for i, (at, _) in enumerate(KEYS)) + '\n290 GOTO 110')
    text = swap(text, 'Z=2:GOSUB 950:GOTO 3200', 'PRINT "SHOT";BU(I);BV(I):Z=2:GOSUB 950:GOTO 3200')
    text = swap(text, '3550 EN=EN-1:', '3550 EN=EN-1:PRINT "HOLE";EN:')
    script = 'var last = 0\non io_write 0x10EF do\n'
    for i, (_, do) in enumerate(KEYS):
        script += '    if last == 35 and VALUE == %d then\n        %s\n    end\n' % (97 + i, do)
    return text, script + '    set last = VALUE\nend\n' + END


def play(name, text, frames, script, fast, shots):
    with tempfile.TemporaryDirectory() as td:
        for f in glob.glob(os.path.join(GAME, '*.SL2')) + glob.glob(os.path.join(GAME, '*.WAV')):
            shutil.copy(f, td)
        open(os.path.join(td, name + '.BAS'), 'w').write(text)
        jds = os.path.join(td, 'keys.jds')
        open(jds, 'w').write(script)
        cmd = [sys.executable, os.path.join(ROOT, 'tools', 'play.py'), td, '--frames', str(frames), '--script', jds]
        if fast:
            cmd.append('--speed')
        if shots:
            cmd += ['--shot', shots]
        r = subprocess.run(cmd, capture_output=True, text=True)
    return r.stdout + r.stderr


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('--shot', action='store_true', help='save pictures in build/shots')
    p.add_argument('--only', default='', help='just the tests with this in their name')
    a = p.parse_args()
    jobs = []
    for fast in (False, True):
        def job(name, text, frames, want, script=END, shots=''):
            jobs.append((name + ('F' if fast else ''), text, frames, script, fast, shots if a.shot else '', want))
        for seed in (1, 2, 3):
            job('PLAY%d' % seed, pilot(seed), 12000, r'OUT OF +2 .*OVER')
        job('PILOT12', pilot(4, 12), 6000, r'OVER', shots='900,1500')
        for room, talk in ((1, 0), (10, 0), (14, 0), (14, 1)):
            job(('SAYS%d' if talk else 'FULL%d') % room, full(room, talk), 4000,
                r'ANDROIDS +%d ' % min(16, 3 + room), shots='900,1400')
        job('PLACES', places(), 4000, r'(HAS +\d+ +BAD +0 .*){16}')
        text, script = keys()
        job('HANDS', text, 2000, CAME, script)
        job('ALONE', game(), 2600, '', 'on frame 700 do\n    press "space"\nend\non frame 720 do\n    release "space"\nend\n',
            '660,1000,1600,2500')
    jobs = [j for j in jobs if a.only in j[0]]
    ok = True
    with concurrent.futures.ThreadPoolExecutor(os.cpu_count()) as pool:
        done = {pool.submit(play, *j[:6]): j for j in jobs}
        for f in concurrent.futures.as_completed(done):
            j, out = done[f], re.sub(r'#[a-z]\s*', '', f.result())
            said = ' '.join(re.findall(r'(?:OUT OF|HURT|OVER|ANDROIDS|HAS|AT|SHOT|HOLE|DEAD)[^\n]*', out))
            good = not re.search(r'ERROR|NO PICTURE|Traceback', out) and bool(re.search(j[6], ' '.join(out.split()) + ' '))
            late = re.search(r'ANDROIDS.*LATE +(\d+)', out)
            good = good and not (late and int(late[1]) > 9 * LATE[j[4]])
            ok &= good
            print('%-4s %-9s %s' % ('ok' if good else 'BAD', j[0], (said or 'no errors') if good else out), flush=True)
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main())
