"""Hands for the tests: they press keys, push the stick and move the mouse at set frames, and then look
at the files the game wrote. run.py uses this."""
import os, re

HERE = os.path.dirname(os.path.abspath(__file__))
RIGHT, LEFT, DOWN, UP, FIRE = 1, 2, 4, 8, 16
OFF, LEFT_ON, RIGHT_ON = 15, 13, 14
MOUSE = """var mx = 100
var my = 100
var mb = 15
on io_read 0xFBDF do set A = mx end
on io_read 0xFFDF do set A = my end
on io_read 0xFADF do set A = mb end
"""


class Hands:
    """What to do and when. t is the frame that comes next."""

    def __init__(self, t):
        self.t, self.text, self.shots = t, '', []

    def do(self, what, wait):
        self.text += 'on frame %d do\n    %s\nend\n' % (self.t, what)
        self.t += wait
        return self

    def push(self, bits, times=1, hold=5):
        for _ in range(times):
            self.do('joystick 1 %d' % bits, hold).do('joystick 1 0', 9)
        return self

    def corner(self):
        """The mouse to the top left corner, wherever it is, by pushing it too far."""
        self.text = MOUSE + self.text
        self.x, self.y, self.mx, self.my = 400, 300, 100, 100
        return self.mouse(0, 0)

    def mouse(self, x, y):
        while (self.x, self.y) != (x, y):
            dx, dy = (max(-50, min(50, v)) for v in (x - self.x, y - self.y))
            self.x, self.y = self.x + dx, self.y + dy
            self.mx, self.my = (self.mx + dx) & 255, (self.my - dy) & 255
            self.do('set mx = %d\n    set my = %d' % (self.mx, self.my), 5)
        return self

    def button(self, b, wait):
        return self.do('set mb = %d' % b, wait)

    def hold(self, bits, frames):
        return self.do('joystick 1 %d' % bits, frames).do('joystick 1 0', 9)

    def key(self, k, wait=30):
        return self.do('press "%s"' % k, 6).do('release "%s"' % k, wait)

    def shot(self):
        self.shots.append(self.t)
        self.t += 2
        return self

    def wait(self, n):
        self.t += n
        return self


def start():
    """Past the title, and past how to play, which comes by itself while there are no scores."""
    return Hands(1150).key('space', 200).key('space', 220)


def play(run, name, h, fast, shots, files=None, text=None, **more):
    out, made = run.play(name, text or run.game(), h.t + 60, h.text, fast, ','.join(map(str, h.shots)) if shots else '', files, **more)
    return out, made


def rows(made, name):
    return made.get(name, '').split('\r\n')


def edit(_, fast, name, shots):
    import run
    h = start().push(DOWN, 3).shot().push(FIRE, 1).wait(260).shot()
    h.key('3').push(DOWN, 5).push(FIRE)                         # a boulder in row 4, column 3
    h.push(DOWN | 0, 1).key('2').push(DOWN, 7).push(FIRE)       # amber in row 6, column 2
    h.key('0').push(DOWN, 9).do('joystick 1 16', 6)             # a tunnel in row 8, by holding fire
    for _i in range(5):
        h.do('joystick 1 17', 5).do('joystick 1 16', 9)
    h.do('joystick 1 0', 9)
    h.key('W').push(DOWN, 6).push(FIRE)                         # a weasel in row 5, column 11
    h.key('N').key('L').key('C', 60).shot()                     # 2 amber, 130 seconds, clay
    h.key('E').key('h').key('i').key('enter')
    h.key('T', 260).shot().hold(RIGHT, 40).shot().key('m', 300) # try it, go right, come back
    h.key('V', 60).shot().key('X', 260).shot()                  # save, leave
    h.push(FIRE).wait(60).shot().push(FIRE).wait(260).shot().key('m', 60)   # PLAY, from the card
    out, made = play(run, name, h, fast, shots)
    r = rows(made, 'BROCK1.TXT')
    want = ['BROCK LEVEL', 'HI', 'NEED 002 LAMP 130 HILL 2 BEST 0000'] + [':' * 18] * 13
    def put(y, x, s):
        want[y + 2] = want[y + 2][:x - 1] + s + want[y + 2][x - 1 + len(s):]
    put(2, 2, '@'); put(12, 17, 'D'); put(7, 10, '*'); put(4, 3, 'O'); put(6, 2, '*'); put(8, 1, '.....'); put(5, 11, 'W')
    good = 'ERROR' not in out and r[:16] == want
    return good, 'drawn, tried, saved and read back' if good else out + '\n' + '\n'.join(r)


def mouse(_, fast, name, shots):
    """Choose a place, choose boulders, draw a row of them by dragging, and take one away."""
    import run
    h = start().corner().mouse(100, 145).shot()                 # own level 4
    h.button(LEFT_ON, 6).button(OFF, 300)
    h.mouse(56, 8).button(LEFT_ON, 6).button(OFF, 20)           # a boulder from the top row
    h.mouse(56, 88).button(LEFT_ON, 6)                          # held down and pulled to the right
    for i in range(1, 7):
        h.mouse(56 + i * 16, 88)
    h.button(OFF, 10).button(RIGHT_ON, 6).button(OFF, 10).shot()    # the right button makes tunnel
    h.key('V', 60)
    out, made = play(run, name, h, fast, shots)
    r = rows(made, 'BROCK4.TXT')
    good = 'ERROR' not in out and len(r) > 9 and '::OOOOOO.:' in r[6]
    return good, r[6] if good else out + '\n' + '\n'.join(r)


def friend(_, fast, name, shots):
    """A level typed elsewhere: LF line ends, short lines, rows left out, two Brocks. And one that is nonsense."""
    import run
    files = {'BROCK2.TXT': FRIEND,
             'BROCK3.TXT': 'hello', 'BROCK5.TXT': ''}
    text = run.game()
    h = start().push(DOWN, 3).push(RIGHT, 1).shot().push(FIRE).wait(60).push(FIRE).wait(300).shot()
    h.push(DOWN).wait(20).push(RIGHT).wait(40).push(UP).wait(20).hold(RIGHT, 30).wait(80).shot()
    h.push(FIRE).wait(260).push(RIGHT, 1).shot().push(FIRE).wait(60).push(FIRE).wait(300).shot()
    out, made = play(run, name, h, fast, shots, files)
    now = made.get('BROCK2.TXT', '')
    best = re.search('BEST (008[0-9])', now)            # only that may have changed
    good = 'ERROR' not in out and best is not None and now == FRIEND.replace('0010', best[1])
    return good, 'finished, and only its best has changed in the file: ' + best[1] if good else out + '\n' + repr(made)


def whole(_, fast, name, shots):
    """How to play, level 2 lost under a boulder, tried again, left; hold and music on and off."""
    import run
    h = start().push(DOWN, 4).push(RIGHT, 4).shot().push(FIRE).wait(200).shot().push(FIRE).wait(260)
    h.push(RIGHT).push(FIRE).wait(300).shot().push(FIRE).wait(60).shot()     # what is new in level 2, then play
    h.hold(DOWN, 4).wait(20).key('h', 40).shot().key('h', 30).key('s', 20).key('s', 20)
    h.hold(RIGHT, 24).wait(100).shot().key('r', 260).shot().key('m', 260).shot().key('e', 300).shot()
    out, _ = play(run, name, h, fast, shots)
    return 'ERROR' not in out and 'NO PICTURE' not in out, 'no errors' if 'ERROR' not in out else out


def title(_, fast, name, shots):
    """The title stays while it waits for fire, and the editor stays when the card can't be written."""
    import run
    from PIL import Image
    text = run.game()
    assert 'OPEN "O",#-1,FO$' in text
    text = text.replace('OPEN "O",#-1,FO$', 'OPEN "O",#-1,"NONE/X.TXT"')
    h = Hands(1100).shot().wait(40).key('e', 400).key('v', 60).shot()
    out, _ = run.play(name, text, h.t + 60, h.text, fast, ','.join(map(str, h.shots)))
    plain = []
    for n in h.shots:
        p = os.path.join(run.ROOT, 'build', 'shots', '%s-%d.png' % (name.lower(), n))
        im = Image.open(p).convert('RGB')
        plain.append(len(im.getcolors(1 << 20)) < 6)
    plain.append(im.crop((0, 482, 640, 512)).convert('L').getextrema()[1] < 200)     # the message at the bottom
    return 'ERROR' not in out and not any(plain), 'both pictures are there' if not any(plain) else 'a text screen: %s' % plain + out


FRIEND = 'BROCK LEVEL\nfrom a friend\nNEED 001 LAMP 040 HILL 3 BEST 0010\n@.D\n:*:\n::@\n'


def bad_card(card, says):
    """What the game says goes to the same port as PRINT, so the test needn't read the picture."""
    def test(_, fast, name, shots):
        import run
        # level 1 to its door, with a new best that can't be kept
        moves = open(os.path.join(run.GAME, 'make', 'ways.txt')).read().split()[0]
        text = run.pilot(1, moves, False)
        text = run.change(text, 750, run.line(run.game(), 750))
        text = run.change(text, 760, 'T=TIMER+100:GOSUB 2960:PRINT "WON";SC;SJ$:END')
        text = run.change(text, 2970, 'RETURN')
        won, _ = run.play(name + 'A', text, 4200, run.END, fast, '760' if shots else '', card=card)
        # a new level that can't be saved, tried; and then a friend's level finished
        h = start().push(DOWN, 3).push(FIRE).wait(260).key('3').push(DOWN, 5).push(FIRE)
        h.key('V', 60).shot().key('T', 260).shot().key('m', 300).shot().key('X', 60).shot().key('X', 260)
        h.push(RIGHT).push(FIRE).wait(60).push(FIRE).wait(300)
        h.push(DOWN).wait(20).push(RIGHT).wait(40).push(UP).wait(20).hold(RIGHT, 30).wait(80).shot()
        text = run.change(run.game(), 6850, 'PRINT "SAY ";A$')
        text = run.change(text, 755, run.line(text, 755) + ':PRINT "NO BEST ";SJ$')
        out, made = play(run, name, h, fast, '', {'BROCK2.TXT': FRIEND}, text, card=card)
        if shots:                               # PRINT brings back the text screen, so once more without it
            play(run, name, h, fast, shots, {'BROCK2.TXT': FRIEND}, card=card)
        rest = out.split('NOT SAVED!', 1)[-1]
        best = made.get('BROCK2.TXT', '')
        good = ('ERROR' not in won + out and re.search(r'WON\s*306\s*' + says, won) and says + ': NOT SAVED' in out
                and 'SAVED AS' not in out and 'PRESS AGAIN TO LEAVE' in rest and 'BROCK1.TXT' not in made
                and (re.fullmatch(re.escape(FRIEND).replace('BEST\\ 0010', 'BEST 00[1-9]\\d'), best) and best != FRIEND
                     if card == 'full' else best == FRIEND and 'NO BEST ' + says in out))
        return bool(good), says + ', and it plays on' if good else won[-600:] + out + repr(made)
    return test


def noread(_, fast, name, shots):
    """Folders in place of the files: they are there, but can't be read."""
    import run
    h = Hands(1100).shot().wait(50).key('space', 200).key('space', 220).push(DOWN, 3).push(RIGHT).shot().push(FIRE).wait(60).shot()
    h.push(UP, 3).wait(20).shot()
    text = run.change(run.game(), 9391, run.line(run.game(), 9391) + ' ELSE PRINT "ALL WELL"')
    text = run.change(text, 5025, 'PRINT "SAYS ";SJ$:' + run.line(text, 5025))
    text = run.change(text, 9356, run.line(text, 9356).replace(':NEXT', ':PRINT LV;A$:NEXT'))
    out, made = play(run, name, h, fast, '', None, text, bad='BROCK.SAV BROCK2.TXT')
    if shots:
        play(run, name, h, fast, shots, bad='BROCK.SAV BROCK2.TXT')
    good = 'ERROR ' not in out.replace('CARD ERROR ', '') and 'ALL WELL' not in out and "22 THIS FILE CAN'T BE READ" in out and re.search('SAYS [A-Z]', out)
    return bool(good), 'says so' if good else out


def old(_, fast, name, shots):
    import run
    nex = os.environ.get('D32_OLD')
    if not nex:
        return True, 'left out: D32_OLD is not set'
    out, _ = run.play(name, run.game(), 1500, '', fast, nex=nex)
    return 'NEEDS D32BASIC 2.1' in out, 'says so' if 'NEEDS D32BASIC 2.1' in out else out


TESTS = {'EDIT': edit, 'MOUSE': mouse, 'FRIEND': friend, 'WHOLE': whole, 'TITLE': title,
         'FULL': bad_card('full', 'THE CARD IS FULL'), 'NOWRITE': bad_card('protected', 'THE CARD IS PROTECTED'),
         'NOREAD': noread, 'OLD': old}
