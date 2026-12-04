#!/usr/bin/env python3
"""GLACIER REGATTA's clock study (../CLOCKS.md): ../../clockkit.py over regat/clocks/frames.py.

    python3 sheet.py [CONCEPT ...]   compile the course with each concept's frames, write <concept>.txt
    python3 sheet.py --overview      overview-cga.png, overview-herc.png from the cache
    python3 sheet.py --preview       frames.png: every frame on a plain block, no compile"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
import clockkit                                   # noqa: E402

# the course's ground register is 1: its ink 0 is the CGA's dark BLUE (the lake's water), not black
clockkit.PALS[1] = ((0, 0, 170),) + tuple(clockkit.PALS[1][1:])
os.environ.setdefault("CLOCKKIT_CACHE", os.path.join(clockkit.ROOT, "build", "regat-clocks"))   # scratch
clockkit.main(course="regat", palette=1, positions=("jetty", "lake", "beach", "lamp"))
