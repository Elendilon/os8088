#!/usr/bin/env python3
"""THE ALCHEMIST'S SCALES' clock study (../CLOCKS.md): ../../clockkit.py over alch/clocks/frames.py.

    BB_CACHE=0 JOBS=2 python3 sheet.py [CONCEPT ...]   compile the course with each concept, write <concept>.txt
    python3 sheet.py --overview                        overview-cga.png, overview-herc.png from the cache
    python3 sheet.py --preview                         frames.png: every frame on a plain block, no compile
    python3 sheet.py --outline                         each frame's geometry width, blocks, partly covered blocks

The course is `palette 1 dim`: the kit's palette 1 (the bright one) is given the dim inks here.  Take every number
with BB_CACHE=0 (the compile cache keys neither scratch frames nor .bba files)."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
import clockkit                                        # noqa: E402

clockkit.PALS[1] = ((0, 0, 0), (0, 170, 170), (170, 0, 170), (170, 170, 170))      # palette 1 dim
os.environ.setdefault("CLOCKKIT_CACHE", os.path.join(clockkit.ROOT, "build", "alch-clocks"))   # scratch
os.environ.setdefault("JOBS", "2")
clockkit.main(course="alch", palette=1, positions=("the circle", "the gallery", "the cellar", "the Stone"))
