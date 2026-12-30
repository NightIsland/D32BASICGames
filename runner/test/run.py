#!/usr/bin/env python3
"""Play Wren by itself in jnext, and see that nothing goes wrong.

    python3 runner/test/run.py [--only TEXT] [--shot N,N] [--one-speed]

It makes copies of the game in which a few lines stand in for the stick, at the speed of both
cores:
  STRIKE1 to 8   every scene to its beacon, striking what can be struck
  JUMP1 to 8     the same, jumping what can be jumped
                 Neither may lose a heart: so every scene can be done without a scratch
  IDLE           hands off: five hearts are lost, one at a time, and the game ends
  HOLE           walks into a hole, loses one heart and comes back past it
  STICK          the real joystick and keys: a long jump, a short one, strikes, sides, pause
  WHOLE          the game as it is, from the title, to the end of a game
  LAST           the last beacon, the end picture, and the title again
  CARDFULL       the first beacon with no room on the card: it says so, and scene 2 starts
  CARDPROT       the same with a card that can't be written to
  CARDREAD       a WREN.DAT that can't be read: the game says so and can be played
Each run counts late pictures, those whose work took more than a fiftieth of a second.
"""
import argparse, concurrent.futures, os, re, shutil, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
GAME = os.path.dirname(HERE)
ROOT = os.path.dirname(GAME)
END = 'var before = 0\non io_write 0x10EF do\n    if before == 79 and VALUE == 75 then\n        exit 0\n    end\n    set before = VALUE\nend\n'      # OK

# In place of the stick. Bots decide from the same numbers that the game uses
STRIKER = '''1010 JN=0:FB=0:H=0:D=OX-W-X+V+V:IF OT<3 THEN IF D<50 THEN IF ST=0 THEN FB=1
1012 IF OT=3 THEN IF D<14+V*6 THEN IF D>0 THEN JN=1
1014 IF OT=4 THEN IF D<14 THEN IF D>-20 THEN JN=1
1016 IF MS=1 OR MS=2 THEN IF MX-X<50 THEN IF ST=0 THEN FB=1
1018 IF FO=1 OR FO=2 THEN IF RX-X<50 THEN IF ST=0 THEN FB=1
1020 IF GR=0 THEN IF VY<0 THEN JN=1'''
JUMPER = STRIKER.replace('OT<3 THEN IF D<50', 'OT=2 THEN IF D<50').replace('IF OT=3 THEN', 'IF OT=3 OR OT=1 THEN').replace(
    'IF MX-X<50 THEN IF ST=0 THEN FB=1', 'IF MX-X<17+(V+MV)*11 THEN IF MX>X THEN JN=1')


def put(text, new):
    """Lines of new replace those with the same numbers, or go in between."""
    lines = dict((int(l.split()[0]), l) for l in text.splitlines())
    lines.update((int(l.split()[0]), l) for l in new.splitlines())
    return '\n'.join(lines[n] for n in sorted(lines)) + '\n'


GAME_TEXT = open(os.path.join(GAME, 'WREN.BAS')).read()
COUNT = '239 IF TIMER>=T THEN LA=LA+1\n'
START = '60 LV=%d:GOSUB 5000:GOSUB 5200\n'


def scene(bot, n):
    return put(GAME_TEXT, bot + '\n' + COUNT + START % n +
               '700 PRINT "BEACON";LV;"HURT";HU;"FRAMES";L;"LATE";LA;"SCORE";SC:END\n600 PRINT "GAME OVER";LV;PC:END')


def idle():
    return put(GAME_TEXT, COUNT + START % 1 + '1010 JN=0:FB=0:H=0\n1020 REM\n1725 PRINT "HURT";LI\n' +
               '640 PRINT "GAME OVER";SC:END')


def hole():     # strikes, but jumps nothing
    bot = STRIKER.replace('1014 IF OT=4', '1014 IF OT=9')
    return put(GAME_TEXT, bot + '\n' + START % 1 + '6135 PRINT "FELL";PC;LI\n6130 HD=1:GOSUB 1700:EP=0:GR=0:Y=40:YH=320:VY=0:DM=1:T=TIMER+1\n6140 RETURN\n' +
               '215 IF GR THEN IF HU=1 THEN IF IM=0 THEN PRINT "BACK";Y;HU:END')


# When the game's picture L is the first number, do the second
STICK = [(20, 'joystick 1 8'), (45, 'joystick 1 0'), (70, 'press "q"'), (73, 'release "q"'), (100, 'joystick 1 16'), (103, 'joystick 1 0'),
         (125, 'press "space"'), (128, 'release "space"'), (150, 'joystick 1 1'), (170, 'joystick 1 0'), (180, 'press "o"'), (200, 'release "o"'),
         (205, 'press "h"'), (225, 'joystick 1 32'), (240, 'joystick 1 0')]


def stick():
    text = put(GAME_TEXT, START % 1 + ''.join('%d IF L=%d THEN PRINT "#%c"\n' % (221 + i, at, 97 + i) for i, (at, _) in enumerate(STICK[:9])) +
               ''.join('%d IF L=%d THEN PRINT "#%c"\n' % (111 + i, at, 97 + 9 + i) for i, (at, _) in enumerate(STICK[9:])) +
               '3210 K$="0000":RETURN\n141 IF GR=0 THEN IF Y<TY THEN TY=Y\n1310 GR=1:Y=160:VY=0:CU=0:RT=0:PRINT "JUMP";TY:TY=999:RETURN\n' +
               '1505 IF ST=1 THEN PRINT "STRIKE"\n122 IF L=172 OR L=203 THEN PRINT "X";X\n' +
               '5405 TY=999\n3905 PRINT "PAUSED":PRINT "#u"\n3915 PRINT "#v"\n3925 PRINT "#w"\n3945 PRINT "GO ON"\n3940 REM\n3950 TIMER=0:T=1:RETURN\n219 IF L>290 THEN END')
    script = 'var last = 0\non io_write 0x10EF do\n'
    for i, (_, do) in enumerate(STICK):
        script += '    if last == 35 and VALUE == %d then\n        %s\n    end\n' % (97 + i, do)
    for letter, do in (('u', 'release'), ('v', 'press'), ('w', 'release')):       # out of the pause again
        script += '    if last == 35 and VALUE == %d then\n        %s "h"\n    end\n' % (ord(letter), do)
    script += '    set last = VALUE\nend\n' + END
    return text, script


WHOLE = 'on frame 900 do\n    press "space"\nend\non frame 920 do\n    release "space"\nend\n'
LAST = 'on frame 2800 do\n    joystick 1 16\nend\non frame 2820 do\n    joystick 1 0\nend\n'


def last():     # the last scene, cut short
    return put(GAME_TEXT, STRIKER + '\n61 ' + START.strip()[3:] % 8 + ':LV$="....E":PK=1:GOTO 110\n60 IF SC THEN GOSUB 7000\n6545 PRINT "LIT";SC\n7015 IF SC THEN PRINT "TITLE AGAIN";HI:END')


def card(to):    # scene 1, cut short, and on into scene 2 (or not) with whatever the game says about the card
    return put(GAME_TEXT, STRIKER + '\n60 LV=1:GOSUB 5000:GOSUB 5200:LV$="....E"\n105 IF LV=%d THEN IF L=50 THEN PRINT "SAYS ";SJ$:PRINT "GOES ON":END' +
               '\n110 L=L+1:V=V1+(L AND VH):W=W+V:ZXCOPPER 0,ZXSCROLL (W,0),1\n280 T=TIMER+1:GOTO 105\n240 IF TIMER>=T THEN T=TIMER+1:GOTO 105') % to


def play(name, text, frames, script, fast, shots='', bad=''):
    with tempfile.TemporaryDirectory() as td:
        for f in os.listdir(GAME):
            if f.endswith('.SL2'):
                shutil.copy(os.path.join(GAME, f), td)
        open(os.path.join(td, name + '.BAS'), 'w').write(text)
        jds = os.path.join(td, 'moves.jds')
        open(jds, 'w').write(script)
        if bad == 'read':
            open(os.path.join(td, 'WREN.DAT'), 'w').write(' 100     2')
        cmd = [sys.executable, os.path.join(ROOT, 'tools', 'play.py'), td, '--frames', str(frames), '--script', jds]
        if fast:
            cmd.append('--speed')
        if bad in ('full', 'protected'):
            cmd += ['--card', bad]
        if shots:
            cmd += ['--shot', shots]
        r = subprocess.run(cmd, capture_output=True, text=True)
        return r.stdout + r.stderr


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('--only', default='', help='just the tests with this in their name')
    p.add_argument('--shot', default='', help='save pictures at these frames, in build/shots')
    p.add_argument('--one-speed', action='store_true', help="only core 3.03's")
    a = p.parse_args()
    jobs = []
    for fast in (True, False)[:1 if a.one_speed else 2]:
        s = 'F' if fast else ''
        for n in range(1, 9):
            for kind, bot in (('STRIKE', STRIKER), ('JUMP', JUMPER)):
                jobs.append((kind + str(n) + s, scene(bot, n), 6500, END, fast, r'BEACON %d\s+HURT 0\s' % n))
        jobs.append(('IDLE' + s, idle(), 5000, END, fast, r'(?s)HURT 4.*HURT 3.*HURT 2.*HURT 1.*HURT 0.*GAME OVER'))
        jobs.append(('HOLE' + s, hole(), 3000, END, fast, r'(?s)FELL.* 4.*BACK 16\d\s+1'))
        text, script = stick()
        jobs.append(('STICK' + s, text, 2500, script, fast, r'(?s)JUMP 1[12]\d.*JUMP 14\d.*STRIKE.*STRIKE.*X 7\d.*X 5\d.*PAUSED.*GO ON.*JUMP 1[12]\d'))
        jobs.append(('WHOLE' + s, GAME_TEXT, 4500, WHOLE, fast, ''))
        jobs.append(('LAST' + s, last(), 4200, LAST, fast, r'(?s)LIT.*TITLE AGAIN'))
        if not fast:            # --card full has to make a small disk, which only root can do
            jobs += [('CARDFULL', card(2), 1500, END, fast, r'(?s)SAYS THE CARD IS FULL: BEST NOT SAVED.*GOES ON', 'full')][:os.getuid() == 0]
            jobs.append(('CARDPROT', card(2), 1500, END, fast, r'(?s)SAYS THE CARD IS PROTECTED: BEST NOT SAVED.*GOES ON', 'protected'))
            unread = card(1).replace('FLREAD "WREN",FROM 0', 'FLREAD "WREN",FROM 20000')     # which is an error too
            jobs.append(('CARDREAD', unread, 1500, END, fast, r'(?s)SAYS CARD TROUBLE 150: BEST NOT READ.*GOES ON', 'read'))
    jobs = [j for j in jobs if a.only in j[0]]
    ok = True
    with concurrent.futures.ThreadPoolExecutor(os.cpu_count()) as pool:
        done = {pool.submit(play, *j[:5], a.shot, *j[6:]): j for j in jobs}
        for f in concurrent.futures.as_completed(done):
            j, out = done[f], re.sub(r'#[a-z]\s*', '', f.result()).replace('CARD ERROR', 'CARD TROUBLE')
            said = [l.strip() for l in out.splitlines() if re.search(r'^[A-Z][A-Z ]+ *-?\d*|ERROR|NO PICTURE', l) and not re.match('RUN|OK', l)]
            good = not re.search(r'ERROR|NO PICTURE', out) and bool(re.search(j[5], out))
            ok &= good
            print('%-4s %-9s %s' % ('ok' if good else 'BAD', j[0], '; '.join(said) or 'no errors'), flush=True)
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main())
