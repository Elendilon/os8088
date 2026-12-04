#!/usr/bin/env python3
"""MOUNT CINDER's clock study (../CLOCKS.md): ../../clockkit.py over cindr/clocks/frames.py.

    BB_CACHE=0 JOBS=2 python3 sheet.py [CONCEPT ...]   compile the course with each concept, write <concept>.txt
    python3 sheet.py --overview                        overview-cga.png, overview-herc.png from the cache
    python3 sheet.py --preview                         frames.png: every frame on a plain block, no compile

The course is `palette 0 dim`: the kit's palette 0 (the bright one) is given the dim inks here.  Take every number
with BB_CACHE=0 (the compile cache keys neither scratch frames nor .bba files)."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
import clockkit                                        # noqa: E402

clockkit.PALS[0] = ((0, 0, 0), (0, 170, 0), (170, 0, 0), (170, 85, 0))      # palette 0 dim
os.environ.setdefault("CLOCKKIT_CACHE", os.path.join(clockkit.ROOT, "build", "cindr-clocks"))   # scratch
os.environ.setdefault("JOBS", "2")
clockkit.main(course="cindr", palette=0, positions=("the beach", "the ledge", "the islet"))
