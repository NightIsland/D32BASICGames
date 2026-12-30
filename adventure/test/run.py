#!/usr/bin/env python3
"""Play Tansy from the start to the end in jnext, and see that nothing goes wrong.

    python3 adventure/test/run.py [--only NAME] [--core old|new] [--shot N,N...]

At the speed of both cores:
  STORY   the whole story. Every walk is worked out from the rooms' maps
  HUNO    walk into a huno, and wake up where you came in
  GLIM    the same with a glim, then light the lamp and pass it safely
  GRUMM   the same with a grumm, then go round the end of its line
  DOOR    press right up against the door in the hill: the key still works, and then the door lets you in
  HINT    mend the bridge and wake Wil without the key: Bram still says where it is
  DRY     come to the bell without oil. NELL: she gives it, once
  EARLY   try the door in the hill without the key
  WRAP    the same as GRUMM, while TIMER goes from 65535 back to 0, as it does every 22 minutes
  SAVED   leave for the title twice, and carry on in the same place with the same things
  FULL, PROTECTED   the same as SAVED, with an SD card that has no room or can't be written to: the game says so and
          goes on, and the title still knows the place. FULL needs root, to make a small disk
  TUNES   every tune once to its end: do its voices keep together? --sound DIR saves it all as .WAV files
  KEYS    the real game, played by keys: nothing in it is changed
In all but KEYS a pilot takes the place of the keys, in lines 7000-7090 of a copy of the game. It
prints what was said, and how many pictures took longer than they should.
"""
import argparse, concurrent.futures, os, re, subprocess, sys, tempfile, shutil
from collections import deque

HERE = os.path.dirname(os.path.abspath(__file__)); GAME = os.path.dirname(HERE); ROOT = os.path.dirname(GAME)
FLAGS = {}
for l in open(os.path.join(GAME, 'make', 'rooms.txt')):
    if l.startswith(('items', 'events')): FLAGS.update({n: i + (1 if l[0] == 'i' else 20) for i, n in enumerate(l.split()[1:])})


class Room:
    """What is in one Tnn.TXT."""
    def __init__(s, n):
        l = open(os.path.join(GAME, 'T%02d.TXT' % n)).read().split('\n'); s.name = l[0]
        c = [int(l[1][i:i + 2]) for i in range(0, 12, 2)]; l = l[2:]
        def take(n, wide, a_line):          # as make/rooms.py wrote them
            t = ''
            for _ in range(-(-n // a_line)): t += l.pop(0)
            return [t[i * wide:i * wide + wide] for i in range(n)]
        def packed(n):
            out, t = [], ''
            while len(out) < n:
                t = t or l.pop(0); k = 3 + int(t[:3]); out.append(t[3:k]); t = t[k:]
            return out
        s.map = [list(r) for r in take(26, 40, 6)]; take(c[0], 12, 20); s.changes = packed(c[1])
        s.exits = [(int(e[:2]), int(e[2:5]), int(e[5:8])) for e in take(c[2], 9, 9)]; take(c[3], 23, 10); packed(c[4]); take(c[5], 20, 3)
        s.start = int(l[0][:3]), int(l[0][3:6])

    def change(s, flag):
        for p in s.changes:
            if int(p[:2]) == flag and p[2] == '2': s.map[int(p[5:7])][int(p[3:5]):int(p[3:5]) + len(p[7:])] = p[7:]

    def way(s, a, end, avoid=()):
        """Cells from a point to a point, or to exit number 'end'."""
        a = (a[0] // 8, a[1] // 8); back, todo = {a: None}, deque([a])
        while todo:
            c, r = q = todo.popleft(); k = s.map[r][c]
            if k == str(end) or (not isinstance(end, int) and q == (end[0] // 8, end[1] // 8)):
                w = []
                while q: w.append(q); q = back[q]
                return [(x * 8 + 4, y * 8 + 4) for x, y in reversed(w)]
            if k.isdigit(): continue
            for x, y in ((c + 1, r), (c - 1, r), (c, r + 1), (c, r - 1)):
                if 0 <= x < 40 and 0 <= y < 26 and s.map[y][x] != '#' and (x, y) not in back and not any(m[0] <= x * 8 + 4 <= m[2] and m[1] <= y * 8 + 4 <= m[3] for m in avoid):
                    back[x, y] = (c, r); todo.append((x, y))
        sys.exit('no way in %s from %s to %s' % (s.name, a, end))


def plan(steps, n=1, at=None):
    """Steps for the pilot. go x y | exit n | talk | flag n | caught | title | wait creature x1 x2 way."""
    out, rooms = [], {}; room = rooms[n] = Room(n); at = enter = at or room.start; avoid, flags = [], []
    for s in steps:
        w = s.split(); v = [int(q) for q in w[1:] if q.lstrip('-').isdigit()]
        if w[0] in ('go', 'exit'):
            way = room.way(at, tuple(v) if w[0] == 'go' else v[0], avoid)
            stops = way[1:len(way) - (w[0] == 'exit')]; at = way[-1]
            straight = lambda a, b, c: (b[0] - a[0], b[1] - a[1]) == (c[0] - b[0], c[1] - b[1])
            out += ['G%03d%03d' % p for i, p in enumerate(stops) if i == len(stops) - 1 or not straight(way[i], p, stops[i + 1])]
            if w[0] == 'exit':
                sx, sy = (((b > a) - (b < a) + 1) for a, b in zip(way[-2], way[-1]))
                n, x, y = room.exits[v[0]]; at = (x, y); out.append('R%03d%d%d0' % (n, sx, sy))
                if n not in rooms: rooms[n] = Room(n)
                room = rooms[n]
                for f in flags: room.change(f)
                avoid = []; enter = at
        elif w[0] == 'talk': out.append('T000000')
        elif w[0] == 'flag': flags.append(FLAGS[w[1]]); room.change(FLAGS[w[1]])
        elif w[0] == 'avoid': avoid.append(v)
        elif w[0] == 'push': out.append('P%03d%03d' % (v[0] + 1, v[1] + 1))       # walk that way for 40 pictures, wall or not
        elif w[0] == 'free': avoid = []
        elif w[0] == 'caught': out.append('C000000'); at = enter
        elif w[0] == 'title': out.append('M000000'); at = enter if n > 1 else room.start
        elif w[0] == 'wait': out.append('N%03d%03d%d%d' % (v[1], v[2], v[3], v[0]))
    return out


def change(text, line, new):
    text, n = re.subn(r'^%d .*$' % line, lambda m: '%d %s' % (line, new), text, flags=re.M)
    assert n == 1, 'line %d is not there' % line
    return text


PILOT = '''7000 IF WN>WM THEN GOSUB 7090:PRINT "ENDED IN";RM;PX;PY;"FLAGS";:FOR I=1 TO 60:IF FL(I) THEN PRINT I;:NEXT ELSE NEXT
7005 IF WN>WM THEN PRINT:PRINT "PICTURES";W1;"LATE";W2;"WORST";W3;"CAUGHT";CC:PRINT "CARD ";SJ$:END
7010 A$=W$(WN):A=VAL(MID$(A$,2,3)):B0=VAL(MID$(A$,5,3)):W$=LEFT$(A$,1):B=0:DX=0:DY=0:WT=WT+1:IF WT>900 THEN GOSUB 7090:PRINT "STAYED AT ";A$;RM;PX;PY;XF(1);YF(1);"CAUGHT";CC:END
7012 IF CG>0 THEN IF LEFT$(W$(WN+1),1)="C" THEN 7080
7015 IF W$="G" AND R0>0 AND RM<>R0 THEN 7080
7020 IF W$="G" THEN DX=SGN(INT((A-PX)/7+.5)):DY=SGN(INT((B0-PY)/4+.5)):IF DX=0 AND DY=0 THEN 7080 ELSE 7100
7030 IF W$="R" THEN IF RM=A THEN 7080 ELSE DX=INT(B0/100)-1:DY=INT(B0/10)-(DX+1)*10-1:RETURN
7040 IF W$="T" THEN IF PG>P0 THEN 7080 ELSE B=-(SH>0 AND BD=0):RETURN
7050 IF W$="C" THEN IF CG>0 THEN CG=0:GOTO 7080 ELSE RETURN
7060 IF W$="N" THEN J=VAL(MID$(A$,9,1)):IF XF(J)>=A AND XF(J)<=B0 AND CX(J)+1=VAL(MID$(A$,8,1)) THEN 7080 ELSE RETURN
7070 IF W$="M" THEN IF MM=0 THEN MM=1 ELSE MM=0:GOTO 7080
7072 IF W$="P" THEN IF WT>40 THEN 7080 ELSE DX=A-1:DY=B0-1
7075 RETURN
7080 WN=WN+1:R0=RM:P0=PG:WT=0:RETURN
7090 FOR I=0 TO LN:PRINT L$(I);:NEXT:PRINT:RETURN
7100 IF PX=O1 AND PY=O2 THEN O3=16
7110 O1=PX:O2=PY:IF O3>0 THEN O3=O3-1:IF O3>7 THEN IF DX THEN DY=0:RETURN ELSE RETURN ELSE IF DY THEN DX=0
7120 RETURN
'''


def pilot(steps, *begin):
    p = plan(steps, *begin)
    t = open(os.path.join(GAME, 'TANSY.BAS')).read()
    t = t.replace('20 CLEAR 12000:', '20 CLEAR 26000:DIM W$(400),L$(20):WM=%d:' % (len(p) - 1))
    t = change(t, 1010, 'GOSUB 7000')
    for k in (1020, 1030, 1040, 1045): t = change(t, k, 'REM')
    t = change(t, 4030, 'REM'); t = change(t, 4040, 'GOTO 4070')
    t = change(t, 4310, 'PG=PG+1:L$(LN)=L$(LN)+LEFT$(A$,20)+"/":IF LEN(L$(LN))>200 THEN LN=LN+1')
    t = change(t, 4320, 'FOR WT=0 TO 9:GOSUB 8440:NEXT:WT=0:RETURN')
    t = change(t, 200, 'A$="":IF MM THEN A$="M"')
    t = re.sub(r'^3710 ', '3710 CG=1:CC=CC+1:L$(LN)=L$(LN)+STR$(RM)+STR$(PX)+STR$(PY)+STR$(CI):', t, flags=re.M)
    # a picture may take one frame, or two in a room with hunos
    t = re.sub(r'^190 .*$', '190 ST=TIMER-T:T=TIMER:W1=W1+1:J=ST:IF NC THEN J=J-1:REM', t, flags=re.M)
    lines = [l for l in t.splitlines() if l] + ['192 IF J>1 THEN W2=W2+1:IF ST>W3 THEN W3=ST', '194 IF ST>3 OR ST<0 THEN ST=3'] + PILOT.splitlines()
    lines += ['%d W$(%d)="%s"' % (9300 + i, i, q) for i, q in enumerate(p)]
    lines += ['9005 GOSUB 9300', '9900 RETURN']
    lines.sort(key=lambda l: int(l.split()[0]))
    assert max(map(len, lines)) <= 250, max(lines, key=len)
    return '\r\n'.join(lines) + '\r\n'


TO_WOOD = ['go 140 148', 'talk', 'exit 0']
KEY = ['go 180 188', 'talk', 'go 236 140', 'wait 1 262 280 2', 'go 236 108', 'flag key-found', 'wait 1 200 218 0', 'go 236 140']
PLANKS = ['exit 0', 'exit 1', 'go 152 116', 'wait 2 84 104 0', 'go 84 116', 'flag egg-found', 'go 152 116', 'go 188 140', 'talk', 'exit 0']
BRIDGE = ['go 116 100', 'talk', 'flag bridge', 'exit 2']
MUSHROOM = ['go 116 132', 'talk', 'flag scroll-read', 'exit 1', 'go 232 168', 'talk', 'flag lamp-glade', 'go 60 152', 'flag picked', 'go 160 184', 'exit 0']
OIL = ['exit 0', 'exit 1', 'go 188 140', 'talk', 'exit 0']
TEA = ['exit 0', 'exit 1', 'go 140 148', 'talk', 'exit 0', 'exit 0', 'exit 2', 'go 220 132', 'talk', 'flag awake', 'talk', 'exit 2']
DOOR = ['go 180 156', 'wait 1 72 120 0', 'go 172 100', 'talk', 'flag door-open', 'exit 1']
ROPE = ['go 180 188', 'talk', 'flag lamp-hall', 'exit 2', 'go 148 188', 'go 220 180', 'wait 1 100 186 0', 'go 220 140', 'flag rope-found', 'wait 1 100 186 0', 'go 220 180', 'go 148 188', 'exit 0']
TUNE = ['exit 1', 'go 200 180', 'talk', 'flag calm']
CLAPPER = ['exit 1', 'go 220 170', 'talk', 'flag lamp-store', 'go 116 148', 'talk', 'flag clapper-found', 'go 220 172', 'exit 0']
RING = ['exit 2', 'go 140 180', 'talk', 'talk', 'talk', 'talk']
ALL = TO_WOOD + KEY + PLANKS + BRIDGE + MUSHROOM + OIL + TEA + DOOR + ROPE + TUNE + CLAPPER + RING
TESTS = {
    'STORY': ALL,
    'HUNO': TO_WOOD + ['go 240 124', 'caught', 'go 180 188'],
    'SAVED': TO_WOOD + KEY + ['exit 0', 'title'] + ['exit 1', 'title', 'go 152 116'],
    'FULL': None, 'PROTECTED': None, 'GLIM': None, 'GRUMM': None, 'DOOR': None, 'WRAP': None, 'EARLY': None, 'HINT': None, 'DRY': None, 'NELL': None,
}
TESTS['FULL'] = TESTS['PROTECTED'] = TESTS['SAVED']
WANT = {'FULL': 'ENDED IN 5 .*(?s:.*)CARD THE CARD IS FULL', 'PROTECTED': 'ENDED IN 5 .*(?s:.*)CARD THE CARD IS PROTECTED', 'DRY': 'You try the clapper.*You tie the rope|You tie the rope.*You try the clapper', 'NELL': 'Oil, for a clapper.*I heard', 'HINT': 'The brook is running', 'EARLY': 'An old door(?s:.*)ENDED IN 3 .*FLAGS *\n', 'WRAP': 'ENDED IN 9(?s:.*)CAUGHT 1', 'DOOR': 'The key turns(?s:.*)ENDED IN 8 ', 'STORY': 'THE END.*(?s:.*)CAUGHT [012] ', 'SAVED': 'ENDED IN 5 .*(?s:.*)CAUGHT 0', 'HUNO': 'CAUGHT 1', 'GLIM': 'ENDED IN 7(?s:.*)CAUGHT 1', 'GRUMM': 'ENDED IN 9(?s:.*)CAUGHT 1'}
# these two begin in the room, with a saved place
BEGIN = {'DRY': (12, 108, 172, 5, ['clapper', 'rope', 'calm'], ['go 140 180', 'talk', 'talk']),
         'NELL': (5, 220, 184, 4, ['bridge', 'dry', 'met-nell'], ['go 188 140', 'talk', 'talk']),
         'HINT': (2, 72, 114, 1, ['met-gran', 'met-bram', 'bridge', 'awake'], ['go 180 188', 'talk']),
         'EARLY': (3, 180, 156, 4, [], ['go 172 100', 'talk', 'push 0 -1', 'push 1 -1']),
         'DOOR': (3, 180, 156, 4, ['key', 'key-found'], ['go 172 100', 'push 0 -1', 'push 1 -1', 'talk', 'flag door-open', 'go 180 116', 'go 172 100', 'push 0 -1']),
         'GLIM': (7, 160, 184, 4, ['bridge'], ['go 104 160', 'caught', 'go 232 168', 'talk', 'go 104 160']),
         'GRUMM': (9, 212, 172, 3, ['door-open'], ['go 176 140', 'caught', 'go 140 188', 'go 72 168', 'go 72 124', 'go 72 168', 'go 140 188'])}


BEGIN['WRAP'] = BEGIN['GRUMM']


TUNES = '''LOAD"TANSY"
40 GOTO 80
80 FOR N=0 TO 5:FOR I=0 TO 2:A$=U$(N,I):IF RIGHT$(A$,1)="R" THEN U$(N,I)=LEFT$(A$,LEN(A$)-1)
90 E(I)=0:NEXT:GOSUB 8440:T1=TIMER:GOSUB 8570
100 Q=0:FOR I=0 TO 2:IF ZXBUSY(I+1) THEN Q=1 ELSE IF E(I)=0 THEN E(I)=TIMER-T1
110 NEXT:IF Q THEN 100
120 PRINT "TUNE";N;"FRAMES";E(0);E(1);E(2):NEXT
130 ZXSAMPLE 1:FOR I=1 TO 220:GOSUB 8440:NEXT:PRINT "ALL PLAYED":END
RUN
'''


def tunes(sound):
    """Each tune once to its end. Its voices must end together, or they would drift apart as it goes round."""
    with tempfile.NamedTemporaryFile('w', suffix='.txt') as f:
        f.write(TUNES); f.flush()
        out = subprocess.run([sys.executable, os.path.join(ROOT, 'tools', 'play.py'), GAME, '--type', f.name, '--frames', '14000'] + (['--sound', sound] if sound else []), capture_output=True, text=True).stdout
    out = out[out.rfind('RUN\n') + 4:]; got = [[int(e) for e in t if int(e) > 9] for t in re.findall(r'TUNE \d+ +FRAMES (\d+) +(\d+) +(\d+)', out)]
    return 'TUNES', 'new', 'ALL PLAYED' in out and len(got) == 6 and all(len(e) > 1 and max(e) - min(e) <= 1 for e in got), out


def run(name, core, shots):
    with tempfile.TemporaryDirectory() as td:
        for f in os.listdir(GAME):
            if f.endswith(('.SL2', '.PAL', '.TXT', '.WAV')): shutil.copy(os.path.join(GAME, f), td)
        cmd = [sys.executable, os.path.join(ROOT, 'tools', 'play.py'), td, '--frames', '20000']
        if name == 'KEYS':
            shutil.copy(os.path.join(GAME, 'TANSY.BAS'), td); cmd[-1] = '2600'
            open(os.path.join(td, 'k'), 'w').write(KEYS); cmd += ['--script', os.path.join(td, 'k')]
        else:
            open(os.path.join(td, 'TANSY' + name + '.BAS'), 'w').write(pilot(*((BEGIN[name][5], BEGIN[name][0], BEGIN[name][1:3]) if name in BEGIN else (TESTS[name],))).replace('7000 IF WN', '7000 IF WZ=0 THEN WZ=1:TIMER=65440:T=TIMER\r\n7001 IF WN' if name == 'WRAP' else '7000 IF WN'))
            if name in BEGIN:
                n, x, y, d, on, _ = BEGIN[name]
                open(os.path.join(td, 'TANSY.SAV'), 'w').write('U%02d%03d%03d%d' % (n, x, y, d) + ''.join(str(int(i in [FLAGS[f] for f in on])) for i in range(1, 61)))
            open(os.path.join(td, 'k'), 'w').write('on io_write 0x10EF do\n    if VALUE == 75 then\n        exit 0\n    end\nend\n'); cmd += ['--script', os.path.join(td, 'k')]
        if name in ('FULL', 'PROTECTED'): cmd += ['--card', name.lower()]
        if shots: cmd += ['--shot', shots]
        if core == 'new': cmd.append('--speed')
        r = subprocess.run(cmd, capture_output=True, text=True); out = r.stdout
    ok = r.returncode == 0 and 'STAYED' not in out and (name == 'KEYS' or ('ENDED IN' in out and re.search(WANT[name], out)))
    return name, core, ok, out


def press(*list_):
    t = ''
    for at, key, n in list_: t += 'on frame %d do\n    press "%s"\nend\non frame %d do\n    release "%s"\nend\n' % (at, key, at + n, key)
    return t


KEYS = press((450, 'space', 6), (520, 'space', 6), (620, 'space', 6), (700, 'up', 30), (760, 'h', 6), (820, 'space', 6), (900, 'space', 6), (960, 'space', 6),
             (1040, 'left', 60), (1060, 'up', 90), (1300, 'right', 100), (1300, 'down', 100), (1450, 'a', 40), (1500, 's', 5), (1550, 'space', 6), (1620, 'm', 6), (1800, 'space', 6), (2000, 'p', 60), (2100, 'q', 60), (2200, 'm', 6), (2320, 'n', 6), (2380, 'n', 6))


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--only'); ap.add_argument('--core'); ap.add_argument('--shot', default=''); ap.add_argument('--sound', default=''); a = ap.parse_args()
    jobs = [(n, c) for n in list(TESTS) + ['KEYS'] if a.only in (None, n) for c in ('new', 'old') if a.core in (None, c)]
    bad = 0
    if os.geteuid(): jobs = [j for j in jobs if j[0] != 'FULL']; print('FULL is left out: it needs root')
    if a.only == 'TUNES': jobs = [('TUNES', 'new')]
    elif not a.only and a.core != 'old': jobs.append(('TUNES', 'new'))
    with concurrent.futures.ThreadPoolExecutor(4) as ex:
        for name, core, ok, out in ex.map(lambda j: tunes(a.sound) if j[0] == 'TUNES' else run(*j, a.shot), jobs):
            bad += not ok; print('%s on the %s core: %s' % (name, core, 'good' if ok else 'WRONG'))
            print('   ', '\n    '.join(l for l in out.split('\n') if l.strip() and not l.startswith('RUN') and l.strip() != 'OK'))
    return bad > 0


if __name__ == '__main__': sys.exit(main())
