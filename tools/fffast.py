#!/usr/bin/env python3
"""FLIPPER.O88's parts packed TO BE UNPACKED SOON (FLIPPER-SPEC 126.18), for os88pkg.py --part-packer: each by itself and by tools/ffpack.py. But the window's part and
the VGA's module are tools/ffcode.py's: "Reload tables" keeps the two packed, in 28KB at the most (57's; ffsize.py --keep), and by ffpack.py they are over it."""
from pathlib import Path

import ffcode as C
import ffpack as F

unpack, ahead = C.unpack, C.ahead                  # (they take both)


def part(body, where):
    small = any((d / n).exists() and (d / n).read_bytes() == body for d in (Path(where), Path(where).parent) for n in ("ffshell.bin", "ffvga.bin"))
    return C.part(body, where)[0] if small else F.part(body, where)
