#!/usr/bin/env python3
"""FLIPPER.O88's parts packed TO BE UNPACKED SOON (FLIPPER-SPEC 126.18), for os88pkg.py --part-packer: each by itself and by tools/ffpack.py. Only the window's part is
tools/ffcode.py's: "Reload tables" keeps it and a video module packed, in 28KB (57's, ffsize.py --keep), and the VGA's module leaves it no more."""
from pathlib import Path

import ffcode as C
import ffpack as F

unpack, ahead = C.unpack, C.ahead                  # (they take both)


def part(body, where):
    window = any((d / "ffshell.bin").exists() and (d / "ffshell.bin").read_bytes() == body for d in (Path(where), Path(where).parent))
    return C.part(body, where)[0] if window else F.part(body, where)
