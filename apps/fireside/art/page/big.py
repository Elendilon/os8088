#!/usr/bin/env python3
"""Moments of a scene, large: python3 big.py SCENE.json OUT.png ms [ms ...]  (three times its size, two a row)"""
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

import numpy as np
from PIL import Image

H = os.path.dirname(os.path.abspath(__file__))


def one(ms):
    raw = "%s.%s" % (sys.argv[2], ms)
    subprocess.check_output(["node", H + "/../../../postcard/art/page/film.js", sys.argv[1], raw, "100000", ms, str(int(ms) + 60)])
    a = np.fromfile(raw, np.uint8)[:192000].reshape(200, 320, 3)
    os.remove(raw)
    return Image.fromarray(a).resize((960, 720), Image.NEAREST)


ims = list(ThreadPoolExecutor(3).map(one, sys.argv[3:]))
W = Image.new("RGB", (1926, -(-len(ims) // 2) * 726))
for i, m in enumerate(ims):
    W.paste(m, (i % 2 * 966, i // 2 * 726))
W.save(sys.argv[2])
