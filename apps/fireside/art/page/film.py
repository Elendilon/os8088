#!/usr/bin/env python3
"""A scene's story as sheets of stills: python3 film.py SCENE.json OUT.png [--step ms] [--from ms] [--to ms] [--cols n]"""
import argparse
import json
import os
import subprocess

import numpy as np
from PIL import Image, ImageDraw

ap = argparse.ArgumentParser()
ap.add_argument("src")
ap.add_argument("out")
ap.add_argument("--step", type=int, default=4000)
ap.add_argument("--from", dest="a", type=int, default=0)
ap.add_argument("--to", type=int, default=400000)
ap.add_argument("--cols", type=int, default=6)
ap.add_argument("--zoom", type=int, default=1)
ap.add_argument("--crop", help="x0,y0,x1,y1: this part of each still")
ap.add_argument("--seed", type=int, default=1, help="another run of its chances")
q = ap.parse_args()
raw = q.out + ".raw"
r = json.loads(subprocess.check_output(["node", os.path.join(os.path.dirname(os.path.abspath(__file__)), "film.js"), q.src, raw, str(q.step), str(q.a), str(q.to), str(q.seed)]))
f = np.fromfile(raw, np.uint8).reshape(-1, r["h"], 320, 3)
os.remove(raw)
rows = -(-len(f) // q.cols)
x0, y0, x1, y1 = [int(v) for v in q.crop.split(",")] if q.crop else (0, 0, 320, f.shape[1])
f = f[:, y0:y1, x0:x1]
w, h = (x1 - x0) * q.zoom, round((y1 - y0) * 240 / r["h"]) * q.zoom
W = Image.new("RGB", (q.cols * (w + 4), rows * (h + 4)))
d = ImageDraw.Draw(W)
for i, (p, t) in enumerate(zip(f, r["marks"])):
    x, y = i % q.cols * (w + 4), i // q.cols * (h + 4)
    W.paste(Image.fromarray(p).resize((w, h), Image.NEAREST), (x, y))
    d.text((x + 4, y + 3), "%.1f" % t, fill=(255, 255, 0))
W.save(q.out)
print({k: v for k, v in r.items() if k != "marks"})
