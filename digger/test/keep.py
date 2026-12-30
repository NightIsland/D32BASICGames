#!/usr/bin/env python3
"""tools/play.py, but the .TXT and .SAV files that the program writes are kept.

    python3 digger/test/keep.py FOLDER KEEP [play.py's options]

BAD_FILES="A.TXT B.SAV" in the environment makes folders with those names on the card: the program can
see that there is something, but not read it.
"""
import contextlib, os, shutil, sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import play

keep = sys.argv.pop(2)
small_disk = play.small_disk


@contextlib.contextmanager
def kept(folder, card):
    """The files have to be copied before a full card's own small disk goes away."""
    with small_disk(folder, card):
        for f in os.environ.get('BAD_FILES', '').split():
            os.mkdir(os.path.join(folder, f))
        yield
        os.makedirs(keep, exist_ok=True)
        for f in os.listdir(folder):
            if f.upper().endswith(('.TXT', '.SAV')) and f != 'AUTOTYPE.TXT' and os.path.isfile(os.path.join(folder, f)):
                shutil.copy(os.path.join(folder, f), os.path.join(keep, f.upper()))


play.small_disk = kept
sys.exit(play.main())
