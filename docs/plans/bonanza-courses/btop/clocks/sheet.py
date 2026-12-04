#!/usr/bin/env python3
"""THE BIG TOP's clock study (../CLOCKS.md): ../../clockkit.py over btop/clocks/frames.py.

    BB_CACHE=0 JOBS=2 python3 sheet.py [CONCEPT ...]   compile the course with each concept, write <concept>.txt
    python3 sheet.py --overview                        overview-cga.png, overview-herc.png from the cache
    python3 sheet.py --preview                         frames.png: every frame on a plain block, no compile

The tent's dark is the course's ground (`palette 2 ground 1`): the kit's palette 2 is given a BLUE ink 0 here.
Take every number with BB_CACHE=0 (the compile cache keys neither scratch frames nor .bba files)."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
import clockkit                                        # noqa: E402

clockkit.PALS[2] = ((0, 0, 170), (85, 255, 255), (255, 85, 85), (255, 255, 255))   # palette 2, bright, ground 1
os.environ.setdefault("CLOCKKIT_CACHE", os.path.join(clockkit.ROOT, "build", "btop-clocks"))   # scratch
os.environ.setdefault("JOBS", "2")
clockkit.main(course="btop", palette=2, positions=("the cannon", "the top stage", "the high platform", "the ring"))
