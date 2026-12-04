#!/usr/bin/env python3
"""PINBALL PALACE's clock study (../CLOCKS.md): ../../clockkit.py over pin/clocks/frames.py.

    python3 sheet.py [CONCEPT ...]   compile the course with each concept's frames, write <concept>.txt
    python3 sheet.py --overview      overview-cga.png, overview-herc.png from the cache
    python3 sheet.py --preview       frames.png: every frame on a plain block, no compile"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
import clockkit                                   # noqa: E402

os.environ.setdefault("CLOCKKIT_CACHE", os.path.join(clockkit.ROOT, "build", "pin-clocks"))   # scratch
clockkit.main(course="pin", palette=1, positions=("start", "ramp", "gallery"))
