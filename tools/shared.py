#!/usr/bin/env python3
"""Check that the games' copies of the shared parts are the same as in shared/.

    python3 tools/shared.py

A game has a part if it has the part's first line.
"""
import glob, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def lines(path):
    return [l.rstrip() for l in open(path, encoding='latin-1', newline=None) if l.strip()]


bad = 0
for part in sorted(glob.glob(os.path.join(ROOT, 'shared', '*.BAS'))):
    want = lines(part)
    first, last = (int(want[i].split()[0]) for i in (0, -1))
    for game in sorted(glob.glob(os.path.join(ROOT, '*', '*.BAS'))):
        if os.path.dirname(game) == os.path.dirname(part):
            continue
        have = [l for l in lines(game) if first <= int(l.split()[0]) <= last]
        if want[0] in have:
            same = have == want
            bad += not same
            print(os.path.basename(part), 'in', os.path.relpath(game, ROOT), 'is', 'the same' if same else 'DIFFERENT')
sys.exit(1 if bad else 0)
