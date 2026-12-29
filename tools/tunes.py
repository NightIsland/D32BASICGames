#!/usr/bin/env python3
"""Play every tune of the games that use shared/SOUND.BAS, once to its end, in jnext.

    python3 tools/tunes.py [FOLDER ...] [--sound DIR]

It loads the game, sets it up (GOSUB 5000) and plays each tune U$(n) without its R, waiting for
each voice to end. The voices of a tune must end in the same frame, or they would
drift apart as it goes round. It also tries every effect, and starts
the levels' tune while the winning and losing ones still play. And it stops each tune as for
reading the card, and sees that it goes on from the right phrase. --sound saves what each
game's tunes sound like, as play.py does. Exit status 1 if anything is wrong.
"""
import os, re, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
TYPED = """LOAD"%s"
70 GOSUB 5000:IF HS=0 THEN PRINT "NO ZXPLAY":END
71 FOR TN=0 TO 1:GOSUB 8500:N1=INT((LEN(U$(TN,0))-INSTR(1,U$(TN,0),"X"))/7):ZS=TIMER-ZL(TN)*(N1-1):GOSUB 8640:GOSUB 8660
72 GOSUB 8670:T1=TIMER:J=3:GOSUB 8470:Z=1:GOSUB 8300:GOSUB 8640:GOSUB 8660:PRINT "QUIET";ZXBUSY(1);ZXBUSY(2);ZXBUSY(3)
73 GOSUB 8670:T1=TIMER
74 IF ZXBUSY(1) OR ZXBUSY(2) THEN 74
75 PRINT "LAST PHRASE";TN;"FRAMES";TIMER-T1;"OF";ZL(TN);"IN ALL";ZL(TN)*N1:GOSUB 8500:IF ZXBUSY(1)=0 THEN PRINT "DOES NOT GO ROUND":END
76 GOSUB 8540:NEXT
80 FOR N=0 TO 3:FOR I=0 TO 2:A$=U$(N,I):IF RIGHT$(A$,1)="R" THEN U$(N,I)=LEFT$(A$,LEN(A$)-1)
90 E(I)=0:NEXT:GOSUB 8440:T1=TIMER:GOSUB 8570
100 Q=0:FOR I=0 TO 2:IF ZXBUSY(I+1) THEN Q=1 ELSE IF E(I)=0 THEN E(I)=TIMER-T1
110 NEXT:IF Q THEN 100
120 PRINT "TUNE";N;"FRAMES";E(0);E(1);E(2):NEXT
130 FOR Z=1 TO %d:EQ=0:ZXPLAY ,,"":GOSUB 8440:T1=TIMER:GOSUB 8300
140 IF ZXBUSY(3) THEN 140
150 PRINT "EFFECT";Z;"FRAMES";TIMER-T1:NEXT
160 FOR N=2 TO 3:TN=1:GOSUB 8500:GOSUB 8570:J=5:GOSUB 8470:GOSUB 8500:J=120:GOSUB 8470
170 IF ZXBUSY(1) THEN NEXT:PRINT "ALL PLAYED":END ELSE PRINT "NO TUNE AFTER";N:END
RUN
"""


def play(folder, sound):
    path = os.path.join(HERE, '..', folder)
    name = next(f for f in os.listdir(path) if f.endswith('.BAS'))
    effects = int(re.search(r'DIM S\$\((\d+)\)', open(os.path.join(path, name)).read()).group(1))
    with tempfile.NamedTemporaryFile('w', suffix='.txt') as f:
        f.write(TYPED % (name[:-4], effects))
        f.flush()
        r = subprocess.run([sys.executable, os.path.join(HERE, 'play.py'), folder, '--type', f.name, '--frames', '10500']
                           + (['--sound', os.path.join(sound, folder)] if sound else []), capture_output=True, text=True)
    out = r.stdout[r.stdout.rfind('RUN\n') + 4:]
    tunes = re.findall(r'TUNE (\d+) +FRAMES (\d+) +(\d+) +(\d+)', out)
    ok = r.returncode == 0 and 'ALL PLAYED' in out and len(tunes) == 4
    # stopped for the card and started again, only the last phrase is left, as long as ZL says
    left = re.findall(r'LAST PHRASE (\d) +FRAMES (\d+) +OF (\d+) +IN ALL (\d+)', out)
    ok = ok and len(left) == 2 and out.count('QUIET 0  0  0') == 2
    for n, frames, phrase, whole in left:
        ok = ok and abs(int(frames) - int(phrase)) < 9 and 0 <= int(tunes[int(n)][1]) - int(whole) < 9
    for n, *ends in tunes:      # a voice with nothing to play ends at once
        ends = [int(e) for e in ends if int(e) > 9]
        ok = ok and len(ends) > 1 and max(ends) - min(ends) <= 1       # 1: they are asked one after the other
    return folder, ok, out


if __name__ == '__main__':
    args = sys.argv[1:]
    sound = args.pop(args.index('--sound') + 1) if '--sound' in args else ''
    folders = [a for a in args if a != '--sound'] or ['arrows', 'match3']
    bad = 0
    with ThreadPoolExecutor(os.cpu_count()) as pool:
        for folder, ok, out in pool.map(lambda f: play(f, sound), folders):
            print('%s: %s\n%s' % (folder, 'every tune in step' if ok else 'FAILED', out))
            bad += not ok
    sys.exit(1 if bad else 0)
