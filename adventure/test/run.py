#!/usr/bin/env python3
"""Play Tansy from the start to the end in jnext, and see that nothing goes wrong.

    python3 adventure/test/run.py [--only NAME] [--core old|new] [--shot N,N...]

At the speed of both cores:
  STORY   the whole story. Every walk is worked out from the rooms' maps
  NOD     walk into a nod, and wake up where you came in
  SAVED   leave for the title in the middle, and carry on in the same place with the same things
  EARLY   try the door without the key, and talk twice: nothing may go wrong
  KEYS    the real game, played by keys: nothing in it is changed
In all but KEYS a pilot takes the place of the keys, in lines 7000-7090 of a copy of the game. It
prints what was said, and how many pictures took longer than they should.
"""
import argparse, concurrent.futures, os, re, subprocess, sys, tempfile, shutil
from collections import deque

HERE = os.path.dirname(os.path.abspath(__file__)); GAME = os.path.dirname(HERE); ROOT = os.path.dirname(GAME)


class Room:
    """What is in one Tnn.TXT."""
    def __init__(s, n):
        l = open(os.path.join(GAME, 'T%02d.TXT' % n)).read().split('\n'); s.name = l[0]
        c = [int(l[1][i:i + 2]) for i in range(0, 12, 2)]; l = l[2:]
        s.map, l = [list(r) for r in l[:26]], l[26:]
        parts = []
        for k in c: parts.append(l[:k]); l = l[k:]
        s.changes, s.exits = parts[1], [(int(e[:2]), int(e[2:5]), int(e[5:8])) for e in parts[2]]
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


def plan(steps):
    """Steps for the pilot. go x y | exit n | talk | flag n | caught | title | wait x1 x2 way."""
    out, rooms, n = [], {}, 1; room = rooms[1] = Room(1); at = room.start; avoid, flags = [], []
    for s in steps:
        w = s.split(); v = [int(q) for q in w[1:]]
        if w[0] in ('go', 'exit'):
            way = room.way(at, tuple(v) if w[0] == 'go' else v[0], avoid)
            out += ['G%03d%03d' % p for p in way[1:len(way) - (w[0] == 'exit')]]; at = way[-1]
            if w[0] == 'exit':
                sx, sy = (((b > a) - (b < a) + 1) for a, b in zip(way[-2], way[-1]))
                n, x, y = room.exits[v[0]]; at = (x, y); out.append('R%03d%d%d0' % (n, sx, sy))
                if n not in rooms: rooms[n] = Room(n)
                room = rooms[n]
                for f in flags: room.change(f)
                avoid = []; enter = at
        elif w[0] == 'talk': out.append('T000000')
        elif w[0] == 'flag': flags.append(v[0]); room.change(v[0])
        elif w[0] == 'avoid': avoid.append(v)
        elif w[0] == 'free': avoid = []
        elif w[0] == 'caught': out.append('C000000'); at = enter
        elif w[0] == 'title': out.append('M000000'); at = enter if n > 1 else room.start
        elif w[0] == 'wait': out.append('N%03d%03d%d' % tuple(v))
    return out


def change(text, line, new):
    text, n = re.subn(r'^%d .*$' % line, lambda m: '%d %s' % (line, new), text, flags=re.M)
    assert n == 1, 'line %d is not there' % line
    return text


PILOT = '''7000 IF WN>WM THEN PRINT L$:PRINT "ENDED IN";RM;PX;PY;"FLAGS";:FOR I=1 TO 60:IF FL(I) THEN PRINT I;:NEXT ELSE NEXT
7005 IF WN>WM THEN PRINT:PRINT "PICTURES";W1;"LATE";W2;"WORST";W3:END
7010 A$=W$(WN):A=VAL(MID$(A$,2,3)):B0=VAL(MID$(A$,5,3)):W$=LEFT$(A$,1):B=0:DX=0:DY=0:WT=WT+1:IF WT>1500 THEN PRINT L$:PRINT "STAYED AT ";A$;RM;PX;PY;XF(1):END
7020 IF W$="G" THEN DX=SGN(INT((A-PX)/3+.5)):DY=SGN(INT((B0-PY)/3+.5)):IF DX=0 AND DY=0 THEN 7080 ELSE RETURN
7030 IF W$="R" THEN IF RM=A THEN 7080 ELSE DX=INT(B0/100)-1:DY=INT(B0/10)-(DX+1)*10-1:RETURN
7040 IF W$="T" THEN IF PG>P0 THEN 7080 ELSE B=-(SH>0 AND BD=0):RETURN
7050 IF W$="C" THEN IF CG>0 THEN CG=0:GOTO 7080 ELSE RETURN
7060 IF W$="N" THEN IF XF(1)>=A AND XF(1)<=B0 AND CX(1)+1=VAL(RIGHT$(A$,1)) THEN 7080 ELSE RETURN
7070 IF W$="M" THEN IF MM=0 THEN MM=1 ELSE MM=0:GOTO 7080
7075 RETURN
7080 WN=WN+1:P0=PG:WT=0:RETURN
'''


def pilot(steps):
    p = plan(steps)
    t = open(os.path.join(GAME, 'TANSY.BAS')).read()
    t = t.replace('20 CLEAR 9000:', '20 CLEAR 22000:DIM W$(400):WM=%d:' % (len(p) - 1))
    t = change(t, 1010, 'GOSUB 7000')
    for k in (1020, 1030, 1040, 1045): t = change(t, k, 'REM')
    t = change(t, 4030, 'REM'); t = change(t, 4040, 'GOTO 4070')
    t = change(t, 4310, 'PG=PG+1:L$=L$+LEFT$(A$,20)+"/":FOR WT=0 TO 25:GOSUB 8440:NEXT:WT=0')
    t = change(t, 4320, 'RETURN')
    t = change(t, 200, 'A$="":IF MM THEN A$="M"')
    t = re.sub(r'^3710 ', '3710 CG=1:', t, flags=re.M)
    # a picture may take one frame, or two in a room with nods
    t = re.sub(r'^190 .*$', '190 ST=TIMER-T:T=TIMER:W1=W1+1:J=ST:IF NC THEN J=J-1:REM', t, flags=re.M)
    lines = [l for l in t.splitlines() if l] + ['192 IF J>1 THEN W2=W2+1:IF ST>W3 THEN W3=ST', '194 IF ST>3 THEN ST=3'] + PILOT.splitlines()
    lines += ['%d W$(%d)="%s"' % (9300 + i, i, q) for i, q in enumerate(p)]
    lines = [('9120 REM' if l.startswith('9120 ') else l) for l in lines] + ['9900 RETURN']
    lines = [l.replace('IF HS=0 THEN RETURN ELSE', '') if l.startswith('9110') else l for l in lines]
    lines.sort(key=lambda l: int(l.split()[0]))
    assert max(map(len, lines)) <= 250, max(lines, key=len)
    return '\r\n'.join(lines) + '\r\n'


WAKE = ['talk']
TO_WOOD = ['go 140 148', 'talk', 'exit 0']
KEY = ['avoid 180 112 300 140', 'go 180 188', 'talk', 'free', 'go 236 140', 'wait 262 280 2', 'go 236 108', 'flag 1', 'wait 200 218 0']
DOOR = ['go 236 140', 'exit 0', 'go 172 132', 'talk', 'flag 23']
TESTS = {
    'STORY': TO_WOOD + KEY + DOOR + ['go 172 108'],
    'NOD': TO_WOOD + ['go 240 124', 'caught', 'go 180 188'],
    'SAVED': TO_WOOD + KEY + ['go 236 140', 'exit 0', 'title', 'go 172 132', 'talk'],
    'EARLY': ['go 140 148', 'talk', 'go 164 164', 'go 140 148', 'talk', 'exit 0', 'exit 1', 'exit 0', 'go 180 188', 'talk', 'go 188 196', 'talk', 'avoid 180 100 300 140', 'exit 0', 'go 172 132', 'talk', 'exit 0'],
}
WANT = {'STORY': 'FLAGS 20  21  22  23  24', 'SAVED': 'FLAGS 20  21  22  23', 'NOD': 'nod off', 'EARLY': 'It is locked|An old door'}


def run(name, core, shots):
    with tempfile.TemporaryDirectory() as td:
        for f in os.listdir(GAME):
            if f.endswith(('.SL2', '.PAL', '.TXT')): shutil.copy(os.path.join(GAME, f), td)
        cmd = [sys.executable, os.path.join(ROOT, 'tools', 'play.py'), td, '--frames', '14000']
        if name == 'KEYS':
            shutil.copy(os.path.join(GAME, 'TANSY.BAS'), td); cmd[-1] = '2600'
            open(os.path.join(td, 'k'), 'w').write(KEYS); cmd += ['--script', os.path.join(td, 'k')]
        else:
            open(os.path.join(td, 'TANSY' + name + '.BAS'), 'w').write(pilot(TESTS[name]))
            open(os.path.join(td, 'k'), 'w').write('on io_write 0x10EF do\n    if VALUE == 75 then\n        exit 0\n    end\nend\n'); cmd += ['--script', os.path.join(td, 'k')]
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
    ap = argparse.ArgumentParser(); ap.add_argument('--only'); ap.add_argument('--core'); ap.add_argument('--shot', default=''); a = ap.parse_args()
    jobs = [(n, c) for n in list(TESTS) + ['KEYS'] if a.only in (None, n) for c in ('new', 'old') if a.core in (None, c)]
    bad = 0
    with concurrent.futures.ThreadPoolExecutor(4) as ex:
        for name, core, ok, out in ex.map(lambda j: run(*j, a.shot), jobs):
            bad += not ok; print('%s on the %s core: %s' % (name, core, 'good' if ok else 'WRONG'))
            print('   ', '\n    '.join(l for l in out.split('\n') if l.strip() and not l.startswith('RUN') and l.strip() != 'OK'))
    return bad > 0


if __name__ == '__main__': sys.exit(main())
