#!/usr/bin/env python3
"""python3 overlay.py OUT.png [table picture, 320x640] : what the ball meets, drawn over the painting."""
import json
import math
import os
import sys

from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
Z = 4
L = json.load(open(os.path.join(HERE, "layout.json")))
im = Image.open(sys.argv[2] if len(sys.argv) > 2 else os.path.join(HERE, "..", "out", "eightways.png")).convert("RGB")
im = im.point(lambda v: v * 3 // 4).resize((320 * Z, int(640 * Z * 1.2)), Image.NEAREST)
d = ImageDraw.Draw(im)
P = lambda x, y: (x * Z, y * Z * 1.2)                                             # noqa: E731


def ring(x, y, rx, ry, c):
    d.ellipse([*P(x - rx, y - ry / 1.2), *P(x + rx, y + ry / 1.2)], outline=c, width=3)


for w in L["walls"]:
    d.line([P(*w["a"]), P(*w["b"])], fill=(255, 60, 60), width=int(w["r"] * 2 * Z))
for c in L["circles"]:
    ring(c["x"], c["y"], c["r"], c["r"], (80, 255, 80))
for c in L["hulls"]:
    ring(c["x"], c["y"], c["rx"], c["ry"] * 1.2, (255, 60, 60))
for z in L["zones"]:
    d.rectangle([P(*z["box"][:2]), P(*z["box"][2:])], outline=(255, 230, 60), width=3)
for m in L["movers"]:
    for q in m["pts"]:
        ring(*q, m["r"], m["r"], (80, 255, 80))
for f in L["fins"]:
    for off, col in ((0, (60, 255, 255)), (-f["up"], (255, 255, 255)), (f["down"], (255, 160, 255))):
        if off or col[0] == 60:
            a = math.radians(f["rest"] + (off if f["side"] == "left" else -off))
            x, y = f["piv"]
            d.line([P(x, y), P(x + f["len"] * math.cos(a), y + f["len"] * math.sin(a) / 1.2)], fill=col, width=4)
    ring(*f["piv"], 6, 6, (60, 255, 255))
for x in L["edge"]:
    d.line([P(x, 296), P(x, 322)], fill=(255, 230, 60), width=3)
im.save(sys.argv[1])
