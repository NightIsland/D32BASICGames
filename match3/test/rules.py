#!/usr/bin/env python3
"""Set up one board for each of Trinket's rules in the emulator, and see what happens.

    python3 match3/test/rules.py [--speed]

rules.txt is typed over the game. A swap that makes nothing, rows of three, four
and five, a corner, each special trinket, two eyes, and a board with no moves.
"""
import os, re, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
WANT = ['THREE TAKES 3', 'FOUR TAKES 4 MAKES 8 AT 54', 'FIVE TAKES 5 MAKES 24 AT 54', 'CORNER TAKES 5 MAKES 16 AT 54',
        'BLAZE TAKES 10', 'CROSS TAKES 14', 'EYE TAKES 5', 'EYE+BLAZE TAKES 10', 'TWO EYES TAKES 56',
        'AFTER A SHUFFLE, A MOVE IS FOUND. ERRORS 0 0 0']
r = subprocess.run([sys.executable, os.path.join(HERE, '..', '..', 'tools', 'play.py'), 'match3', '--type',
                    os.path.join(HERE, 'rules.txt'), '--frames', '9000'] + sys.argv[1:], capture_output=True, text=True)
out = re.sub(' +', ' ', r.stdout[r.stdout.rfind('RUN\n') + 4:])
bad = [w for w in WANT if not re.search(r'(^|\n|=)' + re.escape(w) + r' ?(\n|$)', out)]
# the swap that makes nothing costs no move, the other nine cost one each
moves = re.findall(r'ERRORS 0 0 0 MOVES (\d+)', out)
if r.returncode or bad or moves != [str(n) for n in range(10)]:
    print('FAILED', bad, moves, '\n' + out)
    sys.exit(1)
print('all the rules work')
