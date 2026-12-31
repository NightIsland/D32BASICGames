#!/usr/bin/env python3
"""A pilot plays Lantern in jnext: python3 lightship/test/run.py [--only NAME,...] [--core new|old] [--shot N,N]

  WATCH1 to 5   one watch each, with real damage. Prints pictures, late pictures, light left
  FULL          five moths, all dust and flares: the most the game can ask of the machine
  NEXT          watches 1 and 2 and the page between them, with a light that can't go out
  LAST          watch 5, the queen and the morning, the same
  NIGHT         nobody steers, until the lamp goes out
  CARD          a best score, saved to a good, a full (as root) and a protected card
A slow picture is one that took three frames or more, not two. FRAMES sets when jnext gives up.
"""
import argparse, concurrent.futures, os, re, shutil, subprocess, sys, tempfile
GAME = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROOT = os.path.dirname(GAME)
END = 'on io_write 0x10EF do\n    if VALUE == 75 then\n        exit 0\n    end\nend\n'
SPACE = ''.join('on frame %d do\n %s "space"\nend\n' % (f + d, w) for f in range(1000, 12000, 200) for d, w in ((0, 'press'), (20, 'release')))
PILOT = ['1009 J=0:H=0:IF Z3>5 THEN IF K(Z3)=5 THEN Z1=ABS(X(Z3))+ABS(Y(Z3)):GOTO 1012',   # one boat at a time
         '1010 Z1=9999:Z3=0:FOR I=1 TO 9:IF K(I)=5 THEN Z2=ABS(X(I))+ABS(Y(I)):IF Z2<Z1 THEN Z1=Z2:Z3=I',
         '1011 NEXT:IF Z3=0 THEN FOR I=1 TO 5:IF K(I)=3 THEN Z3=I:NEXT ELSE NEXT',
         '1012 IF Z3 THEN J=SGN(X(Z3)):IF ABS(X(Z3))<12 THEN IF Y(Z3)<0 THEN J=0',
         '1013 Z4=0:Z5=0:FOR I=1 TO 5:IF K(I)>0 THEN IF K(I)<4 THEN IF Y(I)<0 THEN IF Y(I)>-150 THEN IF ABS(X(I))<20 THEN Z5=1',
         '1014 IF K(I)=2 THEN IF ABS(X(I))+ABS(Y(I))<200 THEN Z4=1',
         '1015 NEXT:V=2.5:IF Z1<150 THEN IF Y(Z3)>-40 THEN V=1']


def change(t, line, new):
    t, n = re.subn(r'^%d .*$' % line, lambda m: new, t, flags=re.M)
    assert n == 1, line
    return t


def copy(kind):
    t = open(os.path.join(GAME, 'LANTERN.BAS')).read()
    w = int(kind[5]) if kind.startswith('WATCH') else 1
    t = change(t, 60, '60 GOSUB 6000:WA=%d' % w)
    t = change(t, 190, '190 IF TIMER>T THEN L8=L8+1 ELSE IF TIMER<T THEN 190')
    say = 'PRINT "WATCH";WA;"END";WD;"PICTURES";L;"FRAMES";TIMER-100;"SLOW";L8;"LIGHT";INT(LI);"MOTHS";NK;"SCORE";SC'
    if kind != 'NIGHT':
        t = change(t, 1010, '\n'.join(PILOT))
        t = change(t, 1070, '1070 IF Z5=0 THEN 1090').replace('1090 J=0:IF H AND 2 THEN J=1 ELSE IF ZXKEY(C$) THEN J=1', '1090 J=Z4')
        t = change(t, 1050, '1050 REM').replace('1060 IF', '1060 REM')
    t = change(t, 210, '210 IF WD=0 THEN IF L<3500 THEN 110 ELSE ' + say + ':END')
    if kind in ('NEXT', 'LAST'):
        t = t.replace('LI=LI-DM', 'LI=LI-DM:IF LI<30 THEN LI=30').replace('IF L<3500', 'IF L<5000')
        t = change(t, 60, '60 GOSUB 6000:WA=%d' % (5 if kind == 'LAST' else 1))
        t = change(t, 220, '220 %s:IF WD=1 THEN GOSUB 6500:IF WA<3 THEN 70 ELSE IF WA=6 THEN GOSUB 6800:PRINT "WATCH OVER":END ELSE END' % say)
    else:
        t = change(t, 220, '220 %s:END' % say)
    if kind == 'CARD':
        t = t.replace('LI=LI-DM', 'LI=0:SC=500')
        t = change(t, 220, '220 GOSUB 6970:PRINT "WATCH: ";SJ$;".":GOSUB 8000:PRINT "WATCH";VAL(SV$):END')
    if kind == 'FULL':
        t = t.replace('5120 FOR', '5115 NX=5\n5120 FOR').replace(':NT=L+NI', ':NT=L').replace('LI=LI-DM', 'LI=99')
        t = change(t, 4500, '4500 IF K=5 THEN RETURN')
        t = t.replace('RND(FQ(K))=1', 'RND(2)=1').replace('IF L<3500', 'IF L<700')
        t = change(t, 1070, '1070 Z5=1')
    return t


def run(job):
    kind, core, shot, card = job
    with tempfile.TemporaryDirectory() as td:
        for f in os.listdir(GAME):
            if f.endswith('.SL2'):
                shutil.copy(os.path.join(GAME, f), td)
        name = kind + ('N' if core == 'new' else 'O')
        open(os.path.join(td, name + '.BAS'), 'w').write(copy(kind))
        js = os.path.join(td, 'end.jds')
        open(js, 'w').write(END + (SPACE if kind in ('NEXT', 'LAST') else ''))
        cmd = [sys.executable, os.path.join(ROOT, 'tools/play.py'), td, '--frames', os.environ.get('FRAMES', '12000'), '--script', js]
        cmd += ['--speed'] * (core == 'new') + (['--shot', shot] if shot else [])
        cmd += ['--card', card] * bool(card)
        r = subprocess.run(cmd, capture_output=True, text=True)
        out = [l for l in r.stdout.split('\n') if re.search('WATCH|ERROR|FAILED', l) and 'RUN"' not in l]
        return '%-7s %s %s %s' % (kind, core, card, '\n            '.join(out) or 'NOTHING PRINTED'), r.returncode or not out


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--only', default='WATCH1,WATCH2,WATCH3,WATCH4,WATCH5,FULL,NEXT,LAST,NIGHT,CARD')
    p.add_argument('--core')
    p.add_argument('--shot', default='')
    a = p.parse_args()
    jobs = [(k, c, a.shot, d) for c in ([a.core] if a.core else ['new', 'old']) for k in a.only.split(',')
            for d in (['', 'full', 'protected'] if k == 'CARD' else [''])]
    bad = 0
    with concurrent.futures.ThreadPoolExecutor(os.cpu_count()) as ex:
        for text, code in ex.map(run, jobs):
            print(text, flush=True)
            bad |= bool(code)
    sys.exit(bad)
