#!/usr/bin/env python3
"""ROUNDHOUSE JUNCTION's clock study (../CLOCKS.md): ../../clockkit.py over rail/clocks/frames.py.

    python3 sheet.py [CONCEPT ...]   compile the course with each concept's frames, write <concept>.txt
    python3 sheet.py --overview      overview-cga.png, overview-herc.png from the cache
    python3 sheet.py --preview       frames.png: every frame on a plain block, no compile

Each <concept>.txt also carries the part's 8-byte identity form (SPEC.md 141.30.4.1), the size that binds RAIL."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
import clockkit                                   # noqa: E402

# palette 2 ground 1: ink 0 is the CGA's dark BLUE (the table), then light cyan, light red, white
clockkit.PALS[2] = ((0, 0, 170), (85, 255, 255), (255, 85, 85), (255, 255, 255))
_sizes = clockkit.sizes


def _sizes8(B, c):
    lines, d = _sizes(B, c)
    d["ident8"] = B.one_part_len(c.model, 8)
    lines.append("its 8-byte identity form %d (no song; with the song's 2,238 about %d, %d under 65,024)"
                 % (d["ident8"], d["ident8"] + 2238, 65024 - d["ident8"] - 2238))
    return lines, d


clockkit.sizes = _sizes8
os.environ.setdefault("CLOCKKIT_CACHE", os.path.join(clockkit.ROOT, "build", "rail-clocks"))   # scratch
clockkit.main(course="rail", palette=2, positions=("station", "signal", "pier", "summit"))
