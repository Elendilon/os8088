#!/usr/bin/env python3
"""Where the house of ../photo/field.py falls on the table, by its own geometry: its outline and its windows, for county.js. HOUSE=x,y and YAW as there.
    HOUSE=-10.4,51 python3 house.py > house.json"""
import json, math, os
HX, HY = [float(v) for v in os.environ.get('HOUSE', '-11.4,44').split(',')]; YAW = math.radians(float(os.environ.get('YAW', '-17')))
W, D, E, G, H, F, CX, HOR = 7.4, 5.6, 5.3, 8.1, 3.6, 285.0, 152, 372
def at(x, y, z):
    X = HX + x * math.cos(YAW) - y * math.sin(YAW); Y = HY + x * math.sin(YAW) + y * math.cos(YAW); return [round(CX + F * X / Y, 1), round(HOR + F * (H - z) / Y / 1.2, 1)]
o = .42; ez = E - o * (G - E) / (D / 2)
pts = [at(x, y, z) for x in (-W / 2 - o, W / 2 + o) for y, z in ((-D / 2 - o, ez), (D / 2 + o, ez), (0, G))] + [at(x, y, .2) for x in (-W / 2, W / 2) for y in (-D / 2, D / 2)] + [at(x, -D / 2 - 1.9, .3) for x in (-W / 2 + .2, W / 2 - .2)]
def hull(p):
    p = sorted(map(tuple, p)); r = []
    for q in (p, p[::-1]):
        h = []
        for a in q:
            while len(h) > 1 and (h[-1][0] - h[-2][0]) * (a[1] - h[-2][1]) - (h[-1][1] - h[-2][1]) * (a[0] - h[-2][0]) <= 0: h.pop()
            h.append(a)
        r += h[:-1]
    return [list(a) for a in r]
def win(u, z, w=.85, h=1.45): return [at(u - w / 2, -D / 2 - .08, z), at(u + w / 2, -D / 2 - .08, z), at(u + w / 2, -D / 2 - .08, z + h), at(u - w / 2, -D / 2 - .08, z + h)]
print(json.dumps(dict(outline=hull(pts), windows=[win(-2.45, 1.05), win(-2.4, 3.35), win(0, 3.35), win(2.4, 3.35), win(2.45, 1.05)], door=at(0, -D / 2 - 1.9, .2))))
