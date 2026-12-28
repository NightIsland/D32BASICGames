#!/usr/bin/env python3
"""tools/play.py, but the .TXT and .SAV files that the program writes are kept.

    python3 digger/test/keep.py FOLDER KEEP [play.py's options]
"""
import os, shutil, sys, tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import play

keep = sys.argv.pop(2)


class Folder(tempfile.TemporaryDirectory):
    def __exit__(self, *a):
        os.makedirs(keep, exist_ok=True)
        for f in os.listdir(self.name):
            if f.upper().endswith(('.TXT', '.SAV')) and f != 'AUTOTYPE.TXT':
                shutil.copy(os.path.join(self.name, f), os.path.join(keep, f.upper()))
        return super().__exit__(*a)


play.tempfile.TemporaryDirectory = Folder
sys.exit(play.main())
