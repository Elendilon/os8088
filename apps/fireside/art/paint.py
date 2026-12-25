#!/usr/bin/env python3
"""A scene of FIRESIDE's painted: python3 apps/fireside/art/paint.py home [its script's own arguments]. The kit and the scenes that the cards are furnished
from are POSTCARDS' (apps/postcard/art/firekit.py, apps/postcard/art/props/); moonlit, sleigh and testcard are here. Each writes to art/out here."""
import os
import runpy
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
KIT = os.path.join(HERE, "..", "..", "postcard", "art")
os.environ.setdefault("FIREKIT_OUT", os.path.join(HERE, "out"))
sys.path[:0] = [os.path.join(KIT, "props"), KIT]
name = sys.argv.pop(1)
here = os.path.join(HERE, name + ".py")
sys.argv[0] = here if os.path.exists(here) else os.path.join(KIT, "props", name + ".py")
runpy.run_path(sys.argv[0], run_name="__main__")
