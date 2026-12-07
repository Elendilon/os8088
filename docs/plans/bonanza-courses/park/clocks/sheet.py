#!/usr/bin/env python3
"""ARCHWAY PARK's clock study, compiled and drawn (host only; ../../clockkit.py is the kit and says what each
option does, frames.py holds the concepts).    python3 docs/plans/bonanza-courses/park/clocks/sheet.py --help

    BB_CACHE=0 JOBS=2 python3 sheet.py [CONCEPT ...]   compile the course with each concept, write <concept>.txt
    python3 sheet.py --overview                        overview-cga.png, overview-herc.png from the cache
    python3 sheet.py --preview                         frames.png: every frame on a plain block, no compile
    python3 sheet.py --outline                         each frame's geometry width, blocks, partly covered blocks

PARK is `palette 0` (the kit's palette 0: green, red, yellow).  Take every number with BB_CACHE=0 (the compile
cache keys neither scratch frames nor .bba files)."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
import clockkit                                        # noqa: E402

if __name__ == "__main__":
    if sys.argv[1:2] == ["--help"]:
        print(clockkit.__doc__)
    else:
        os.environ.setdefault("CLOCKKIT_CACHE", os.path.join(clockkit.ROOT, "build", "park-clocks"))   # scratch
        os.environ.setdefault("JOBS", "2")
        clockkit.main(course="park", palette=0,
                      positions=("the start", "the chute", "the see-saw", "the colonnade"))
