#!/usr/bin/env python3
"""Make BROCK.LEV from levels.txt, and find a way through every level.

    python3 digger/make/levels.py            check the levels, find ways, write both files
    python3 digger/make/levels.py 7 12       look again for levels 7 and 12 only

A way through is kept in ways.txt: a letter for each step (solve.cpp says which). One that still
works is not looked for again. test/run.py plays them all in the game itself.
"""
import concurrent.futures, os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
GAME = os.path.dirname(HERE)
SOLVE = os.path.join(os.path.dirname(GAME), 'build', 'solve')
LEV = os.path.join(GAME, 'BROCK.LEV')
WAYS = os.path.join(HERE, 'ways.txt')


def read():
    levels = []
    for line in open(os.path.join(HERE, 'levels.txt')):
        line = line.rstrip('\n')
        if line.startswith('/'):
            name, need, lamp, hill = line[1:].split('/')
            levels.append([name, int(need), int(lamp), int(hill), []])
        elif line and line[0] != ';':
            levels[-1][4].append(line)
    for n, (name, need, lamp, hill, rows) in enumerate(levels, 1):
        assert len(rows) == 13 and all(len(r) == 18 for r in rows), (n, name, len(rows), [len(r) for r in rows])
        all_ = ''.join(rows)
        assert set(all_) <= set('.:*OP=#D@BW') and all_.count('@') == 1 and all_.count('D') == 1, (n, name)
        assert len(name) <= 20 and all_.count('*') + all_.count('B') >= need, (n, name, all_.count('*'))
    return levels


def write(levels):
    text = ''
    for name, need, lamp, hill, rows in levels:
        text += 'BROCK LEVEL\r\n%-20s\r\nNEED %03d LAMP %03d HILL %d BEST 0000\r\n' % (name, need, lamp or 300, hill)
        text += ''.join(r + '\r\n' for r in rows)
    open(LEV, 'w', newline='').write(text)


def run(*args):
    return subprocess.run([SOLVE] + [str(a) for a in args], capture_output=True, text=True).stdout.split('\n')


def find(n, old):
    if old and run('trace', LEV, n, old)[-2].startswith('HOME'):
        return old
    for seed, beam in ((1, 1500), (2, 3000), (3, 6000), (4, 12000)):
        out = run('solve', LEV, n, beam, seed)[0].split()
        if out[0] != 'NONE':
            return out[0]
    return 'NONE ' + out[1]


def main():
    levels = read()
    write(levels)
    os.makedirs(os.path.dirname(SOLVE), exist_ok=True)
    subprocess.run(['g++', '-O2', '-std=c++17', '-o', SOLVE, os.path.join(HERE, 'solve.cpp')], check=True)
    old = open(WAYS).read().split() if os.path.exists(WAYS) else []
    old += [''] * (len(levels) - len(old))
    for n in map(int, sys.argv[1:]):
        old[n - 1] = ''
    with concurrent.futures.ThreadPoolExecutor(os.cpu_count()) as pool:
        ways = list(pool.map(find, range(1, len(levels) + 1), old))
    ok = True
    for l, w in zip(levels, ways):
        n = levels.index(l) + 1
        if ' ' in w:
            ok = False
            print('%2d %-20s NO WAY FOUND: %s of %d' % (n, l[0], w.split()[1], l[1]))
            continue
        # Time for someone who has to think: over four times the way found, in tens of seconds
        if l[2] == 0:
            l[2] = min(300, max(120 if n < 6 else 90, len(w) * 7 // 100 * 10 + 50))
        print('%2d %-20s need %2d of %2d  way %3d steps, %3d s  lamp %3d' %
              (n, l[0], l[1], ''.join(l[4]).count('*'), len(w), len(w) / 6.25, l[2]))
    write(levels)
    open(WAYS, 'w').write(''.join((w if ' ' not in w else '-') + '\n' for w in ways))
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main())
