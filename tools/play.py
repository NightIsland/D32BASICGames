#!/usr/bin/env python3
"""Run a game in the jnext emulator without a window, to test it.

    python3 tools/play.py FOLDER [options]

It puts the game's files beside D32BASIC's test build, types RUN"NAME" and
prints everything BASIC prints, so an error message shows up here. Errors make
the exit status 1.

    --name NAME       the program, if not the folder's only .BAS file
    --frames N        stop after N frames, 50 to a second (default 3000)
    --shot N[,N...]   save the picture at these frames in build/shots/
    --script FILE     a jnext script that presses keys and moves joysticks
    --type FILE       type this file's lines instead of RUN"NAME"
    --sound DIR       save what it sounds like: DIR/mix.wav and a file for each chip
    --card KIND       a bad SD card: "full", with no room left, "full N", with room for N bytes,
                      or "protected", which can't be written to. Full needs root, to make a small disk
    --speed           also run at the speed of core 3.03 (its newer DMA)

A script is made of rules like these (frame 0 is power-on; the game starts at
about frame 150). Joystick bits: 1 right, 2 left, 4 down, 8 up, 16 fire, 32
second fire.

    on frame 600 do
        joystick 1 0x11
    end
    on frame 640 do
        joystick 1 0
        press "a"
    end

Set JNEXT or D32_NEX to use another emulator or another build of D32BASIC.
"""
import argparse, contextlib, glob, os, re, shutil, subprocess, sys, tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
JNEXT = os.environ.get('JNEXT', os.path.join(ROOT, 'build', 'bin', 'jnext'))
NEX = os.environ.get('D32_NEX', os.path.join(os.path.dirname(ROOT), 'D32BASIC', 'build', 'd32basic-test.nex'))


@contextlib.contextmanager
def small_disk(folder, card):
    """For a full card: the folder is a disk of its own, of 32 MB."""
    if not card or card[0] == 'protected':
        yield
        return
    if card[0] != 'full':
        sys.exit('--card full, --card full N or --card protected')
    if subprocess.run(['mount', '-t', 'tmpfs', '-o', 'size=32m', 'tmpfs', folder]).returncode:
        sys.exit('--card full has to make a small disk, which only root can do')
    try:
        yield
    finally:
        subprocess.run(['umount', '-l', folder])


def fill(folder, room):
    """Leave room for so many bytes, in whole blocks of 4096."""
    with open(os.path.join(folder, 'filler'), 'wb', buffering=0) as f:
        try:
            while f.write(bytes(4096)) == 4096:
                pass
        except OSError:
            pass
        f.truncate(max(0, f.seek(0, 2) // 4096 - -(-room // 4096)) * 4096)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('folder')
    p.add_argument('--name')
    p.add_argument('--frames', type=int, default=3000)
    p.add_argument('--shot', default='')
    p.add_argument('--script')
    p.add_argument('--type')
    p.add_argument('--sound')
    p.add_argument('--card', nargs='+', default=[], metavar=('KIND', 'N'))
    p.add_argument('--speed', action='store_true')
    a = p.parse_args()
    folder = a.folder if os.path.isdir(a.folder) else os.path.join(ROOT, a.folder)
    names = [os.path.basename(f) for f in glob.glob(os.path.join(folder, '*.BAS'))]
    if not a.name and not a.type and len(names) != 1:
        sys.exit('which program? --name one of: ' + ' '.join(sorted(names)))
    name = (a.name or (names or [''])[0]).replace('.BAS', '')
    shots = os.path.join(ROOT, 'build', 'shots')
    os.makedirs(shots, exist_ok=True)
    with tempfile.TemporaryDirectory() as td, tempfile.TemporaryDirectory() as logs, small_disk(td, a.card):
        for f in glob.glob(os.path.join(folder, '*')):
            if os.path.isfile(f):
                shutil.copy(f, td)
        shutil.copy(NEX, os.path.join(td, 'd32.nex'))
        typed = open(a.type).read() if a.type else 'RUN"%s"\n' % name
        open(os.path.join(td, 'AUTOTYPE.TXT'), 'w').write(typed)
        rules = 'on io_write 0x11EF do\n    exit VALUE\nend\n'
        files = []
        for n in filter(None, a.shot.split(',')):
            png = os.path.join(shots, '%s-%s.png' % ((name or 'typed').lower(), n))
            if os.path.exists(png):
                os.remove(png)
            files.append(png)
            rules += 'on frame %d do\n    screenshot "%s"\nend\n' % (int(n), png)
        if a.script:
            rules += open(a.script).read()
        jds = os.path.join(logs, 'play.jds')
        open(jds, 'w').write(rules)
        cmd = [JNEXT, '--headless', '--no-sdcard', '--load', os.path.join(td, 'd32.nex'),
               '--esxdos-stub-root', td, '--esxdos-stub-writable',
               '--magic-port', '0x10EF', '--magic-port-mode', 'ascii', '--script', jds,
               '--delayed-automatic-exit-frames', str(a.frames),
               '--log-file', os.path.join(logs, 'jnext.log')]
        if a.sound:
            os.makedirs(a.sound, exist_ok=True)
            cmd += ['--wav-record-stems', a.sound]
        else:
            cmd.append('--silent')
        if a.speed:
            cmd.append('--experimental-core-30303')
        if a.card and a.card[0] == 'protected':
            cmd.remove('--esxdos-stub-writable')
        elif a.card:
            fill(td, int((a.card + ['0'])[1]))
        r = subprocess.run(cmd, capture_output=True, text=True, errors='replace', timeout=900)
        out = r.stderr.replace('\r\n', '\n').replace('\r', '\n')
    print(out)
    for f in files:
        print(f if os.path.exists(f) else 'NO PICTURE ' + f)
    bad = re.search(r'\?[A-Z0-9/]+ ERROR.*|BREAK IN \d+', out)
    if bad:
        print('FAILED:', bad.group(0))
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main())
