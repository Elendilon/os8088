#!/usr/bin/env python3
"""EIGHT WAYS' table compiler: olayout.py -> what osim.py, osim.js and (later) the 8088 read.

    python3 docs/plans/floppy-flipper/surf/model/otable.py      # writes eightways.table.json and .bin and
                                                                # eightways-collision.png, and prints the sizes

The form is the other tables' (../../sim/fftable.py, ../../esc/etable.py): one byte a 2 x 2 cell of world pixels and
lines (material << 6 | normal), made by fftable.compile_field from a signed distance field in true units; regions, a
byte a 4 x 4 cell; props as integers. One level of 160 x 320 cells. What differs:

    no patches   nothing of this table's map comes and goes
    solid        the page has only lines. Here what lies behind them is solid: outside the case, under the reef, inside
                 the television, the hut, and every pocket the ball cannot get to
    bodies       the gondola and the moray are discs asked about in their own region (the gondola opens; both throw the
                 ball along the line between them). The gulls, the thief and the diver move, and are in neither
    fins         a face is square to the fin's own line, as the page has it (tsin 0): so its normal IS a sine and a
                 cosine of the table the engine has already, and no table of normals need be kept for any fin
"""
import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(HERE)), "sim"))
import fftable as FT  # noqa: E402
import olayout  # noqa: E402

ASPECT, W, H, BALL_R = olayout.ASPECT, olayout.W, olayout.H, olayout.BALL_R
WALL, TARGET, KICK = 1, 2, 3                              # the map's materials: 2 rubber that is hit, 3 metal that is hit
f8 = FT.f8
X, Y = np.meshgrid(np.arange(W) + 0.5, (np.arange(H) + 0.5) * ASPECT)       # pixel centres, true units

# REGION IDS, in the order the step tests them. Up to LAST_WALL an id is only read inside the map's own bounce (which
# thing was hit). CLAM is asked on the step the ball comes onto it. From BODY up: a round body to test, every step.
# BUMPER1.. and STANDUP1..4 are the names ffsim.Sim.move reads: the metal things that are hit, and the rubber ones.
REG = dict(NONE=0, BUMPER1=1, BOAT=1, BOOML=2, BOOMR=3, STANDUP1=4, PELICAN=4, BOY=5, EYE=6, STANDUP4=6, LAST_WALL=6,
           CLAM=7, BODY=8, GONDOLA=8, MORAY=9, SLING_L=250, SLING_R=251)
WHAT = {"boat": (KICK, REG["BOAT"]), "pelican": (TARGET, REG["PELICAN"]), "boy": (TARGET, REG["BOY"]), "eye": (TARGET, REG["EYE"])}


def T(p):
    return float(p[0]), float(p[1]) * ASPECT


def sd_seg(a, b):
    vx, vy = b[0] - a[0], b[1] - a[1]
    t = np.clip(((X - a[0]) * vx + (Y - a[1]) * vy) / max(vx * vx + vy * vy, 1e-9), 0, 1)
    return np.hypot(X - (a[0] + t * vx), Y - (a[1] + t * vy))


def inside(pts):
    p = [T(q) for q in pts]
    m = np.zeros(X.shape, bool)
    for a, b in zip(p, p[1:] + p[:1]):
        if a[1] != b[1]:
            m ^= ((a[1] > Y) != (b[1] > Y)) & (X < (b[0] - a[0]) * (Y - a[1]) / (b[1] - a[1]) + a[0])
    return m


def solids(L):
    """The shapes the lines go round: the sea's bed and sides, the television, the hut."""
    w = [k[0] for k in L["walls"]]
    left, right, tv, bl, br, r1, r2, clam, eye, boat = w[7], w[8], w[9], w[10], w[11], w[12], w[13], w[14], w[15], w[16]
    basin = left + r1[1:] + clam[1:] + r2[1:] + eye[1:] + boat[1:] + right[::-1][1:] + [(360, 306), (360, 700), (-40, 700), (-40, 306)]
    box = tv + br[::-1][1:] + bl[1:-1]
    hut = w[3] + [(242, 142)] + w[4] + w[5][1:]
    return [basin, box, hut]


def fields(L):
    d0 = np.full(X.shape, 1e9)
    what = np.zeros(X.shape, np.int32)                    # which shape is nearest
    names = []

    def near(d, name):
        nonlocal d0, what
        names.append(name)
        k = d < d0
        what = np.where(k, len(names) - 1, what)
        d0 = np.where(k, d, d0)

    for n, (pts, r, name) in enumerate(L["walls"]):
        if name == "boom":
            name = "booml" if pts[1][0] < 160 else "boomr"
        for a, b in zip(pts, pts[1:]):
            near(sd_seg(T(a), T(b)) - r, name)
    for x, y, r, name, _ in L["circles"]:
        if name in ("pelican", "boy"):
            near(np.hypot(X - x, Y - y * ASPECT) - r, name)
    m = (X < 8) | (X > 312) | (Y < 4 * ASPECT)
    for p in solids(L):
        m |= inside(p)
    d0 = np.where(m, -np.abs(d0) - 0.01, d0)              # behind a line it is solid
    mat = np.full(X.shape, WALL, np.uint8)
    for i, n in enumerate(names):
        if n in WHAT or n[:4] == "boom":
            mat[what == i] = WHAT[n][0] if n in WHAT else KICK
    return dict(d0=d0, mat0=mat, what=what, names=names)


NOOK = (262, 180, 312, 198)                               # between the pier's deck and the arm under it: a slot two cells high, and a dead end


def compile_field(d, mat):
    """fftable's, for a table of our height (it reads its module's own H)."""
    h, FT.H = FT.H, H
    try:
        return FT.compile_field(d, mat, (2, 2))
    finally:
        FT.H = h


def flood(free, at):
    """The free cells a ball that starts at `at` can get to, a cell at a time, straight or aslant."""
    r = np.zeros(free.shape, bool)
    r[at] = True
    while True:
        g = r.copy()
        g[1:] |= r[:-1]
        g[:-1] |= r[1:]
        g[:, 1:] |= g[:, :-1]
        g[:, :-1] |= g[:, 1:]
        g &= free
        if (g == r).all():
            return r
        r = g


def close(m0, reach):
    """What cannot be got to is made solid, and says the way to the nearest place that can."""
    ys, xs = np.nonzero((m0 == 0) & ~reach)
    ry, rx = np.nonzero(reach)
    for y, x in zip(ys, xs):
        k = np.argmin((rx - x) ** 2 * 4.0 + (ry - y) ** 2 * 5.76)
        a = math.atan2((ry[k] - y) * 2.4, (rx[k] - x) * 2.0)
        m0[y, x] = WALL << 6 | int(round(a * 64 / (2 * math.pi))) & 63
    return len(ys)


def regions(L, F, m0):
    rm = np.zeros((H, W), np.uint8)
    near = BALL_R + 3
    for x, y, r, name, _ in L["circles"]:
        if name in ("gondola", "moray"):
            rm[np.hypot(X - x, Y - y * ASPECT) - r < near] = REG[name.upper()]
    for name, x0, y0, x1, y1 in L["zones"]:
        rm[(X >= x0) & (X < x1) & (Y >= y0 * ASPECT) & (Y < y1 * ASPECT)] = REG[name.upper()]
    # the things that are hit: every cell that holds a bit of one says which (the wreck over the eye, where they meet)
    thing = np.zeros((H // 2, W // 2), np.uint8)
    for i, n in enumerate(F["names"]):
        if n in WHAT or n[:4] == "boom":
            mat, reg = WHAT[n] if n in WHAT else (KICK, REG[n.upper()])
            for y in (0, 1):                              # (a cell whose pixels are of two things: the map's word is what counts)
                for x in (0, 1):
                    thing[(F["what"][y::2, x::2] == i) & (m0 >> 6 == mat)] = reg
    t4 = thing.reshape(H // 4, 2, W // 4, 2)
    t4 = np.where(t4 == 0, 255, t4).min((1, 3))
    k = np.repeat(np.repeat(t4, 4, 0), 4, 1)
    rm = np.where(k < 255, k, rm).astype(np.uint8)
    return rm


def turn(deg):
    return int(round(deg * 1024 / 360.0))


def fin(name, key, piv, ln, rest, up, down):
    """A fin's place p runs from 0 to `swing`; it rests in `home`. The angle is rest + dir * p, 1,024ths of a turn: for a fin
    that swings up p = 0 is as far DOWN as it goes, so a stroke up is p rising; for one that only swings down p = 0 is its
    rest and p rises as it goes down. A right fin is the left one with the angle taken from half a turn, so every angle, and
    every sine and cosine, is the mirror's own."""
    left = key == "left"
    r = turn(rest if left else 180 - rest)
    u, d = turn(up), turn(down)
    a0, way = (r + d, -1) if up else (r, 1)               # as a left fin
    return dict(name=name, key="L" if left else "R", px=f8(piv[0]), py=f8(piv[1] * ASPECT), len=f8(ln),
                rest=(a0 if left else 512 - a0) & 1023, dir=way if left else -way, swing=u + d, home=d if up else 0,
                up=u, down=d, both=1 if up and down else 0,
                rb=f8(6 + BALL_R), rt=f8(5 + BALL_R), taper=int(round(65536.0 / ln)), tsin=0, tcos=16384, art_rb=6, art_rt=5)


def pt(p):
    """A place: 8.8, true units."""
    return [f8(p[0]), f8(p[1] * ASPECT)]


def p6(p):
    """A place in 64ths, which fits a word."""
    return [int(round(p[0] * 64)), int(round(p[1] * ASPECT * 64))]


def compile_table(L=None):
    L = L or olayout.layout()
    F = fields(L)
    m0 = compile_field(F["d0"], F["mat0"])
    m0[0, :] = np.where(m0[0, :] == 0, (1 << 6) | 16, m0[0, :])
    reach = flood(m0 == 0, (L["launch"][1] // 2, L["launch"][0] // 2))
    x0, y0, x1, y1 = [v // 2 for v in NOOK]
    reach[y0:y1, x0:x1] = False
    F["reach"], F["closed"] = reach, close(m0, reach)
    rm = regions(L, F, m0)
    blobs = {"map0": m0.tobytes(), "regions": rm[2::4, 2::4].copy().tobytes()}
    disc = {(c[3], c[4]): c for c in L["circles"]}

    def body(name, n=None):
        x, y, r = disc[name, n][:3]
        return dict(x=pt((x, y))[0], y=pt((x, y))[1], r=f8(r + BALL_R))

    table = dict(
        name="EIGHT WAYS", abi=1, world=[W, H], cell=[2, 2], cols=W // 2, rows=H // 2, reg_cell=4,
        reg_cols=W // 4, reg_rows=H // 4, ball_r=f8(BALL_R), normals=FT.normals(), regions=REG, patches=[],
        flippers=[fin(*f) for f in L["fins"]],
        wet0=f8(L["sea"] * ASPECT - BALL_R), wet1=f8(L["sea"] * ASPECT + BALL_R),
        edge=[f8(v) for v in L["edge"]], breath=f8(L["breath_y"] * ASPECT), dunk=[f8(v) for v in L["dunk"]],
        gondola=body("gondola"), moray=body("moray"), gull_r=f8(disc["gull", 0][2] + BALL_R), thief_r=f8(disc["thief", None][2] + BALL_R),
        diver=dict(r=f8(L["movers"][0][1] + BALL_R), pts=[p6(p) for p in L["movers"][0][3]]),
        gulls=dict(x=L["gulls"]["at"][0] * 64, y=p6(L["gulls"]["at"])[1], rx=L["gulls"]["rx"] * 64, ry=int(round(L["gulls"]["ry"] * ASPECT * 64))),
        pier=p6(L["pier"]), off=p6((-40, 110)),
        wait=pt(L["wait"]), launch=pt(L["launch"]), gondola_in=pt(L["gondola_in"]), gondola_out=pt(L["gondola_out"]),
        pelican_out=pt(L["pelican_out"]), boy_out=pt(L["boy_out"]), gold_out=pt(L["gold_out"]), clam_in=pt(L["clam_in"]),
        clam_out=pt(L["clam_out"]), rides=[pt(p) for p in L["rides"]],
        displays=[[x, y, x + 128, y + 48] for x, y in L["displays"]],
    )
    return table, blobs, L, F, rm


def in_memory(L=None):
    table, blobs = compile_table(L)[:2]
    t, raw = FT.pack(table, blobs)
    t = json.loads(json.dumps(t))
    t["data"] = {k: raw[o:o + n] for k, (o, n) in t["blobs"].items()}
    return t


def load():
    return FT.load(os.path.join(HERE, "eightways.table.json"))


def save(table, blobs, stem):
    t, raw = FT.pack(table, blobs)
    with open(stem + ".json", "w") as f:
        json.dump(t, f, indent=1, sort_keys=True)
        f.write("\n")
    with open(stem + ".bin", "wb") as f:
        f.write(raw)
    return t, raw


def picture(table, blobs, L, F, rm, path):
    """The map at the tube's shape: where the ball's CENTRE may not be, over the lines themselves."""
    from PIL import Image, ImageDraw
    m = np.frombuffer(blobs["map0"], np.uint8).reshape(H // 2, W // 2)
    col = np.zeros((H // 2, W // 2, 3), np.uint8) + np.array([10, 14, 26], np.uint8)
    col[L["sea"] // 2:] = (8, 26, 44)
    r = rm[1::2, 1::2]
    pal = {REG["CLAM"]: (60, 90, 40), REG["GONDOLA"]: (80, 60, 30), REG["MORAY"]: (40, 80, 60)}
    for k, c in pal.items():
        col[r == k] = c
    for v, c in ((1, (104, 108, 124)), (2, (60, 140, 90)), (3, (180, 96, 50))):
        col[m >> 6 == v] = c
    shut = (m != 0) & (F["d0"][1::2, 1::2] >= BALL_R)
    col[shut] = (90, 60, 110)
    sx, sy = 3, 3.6
    img = Image.fromarray(col).resize((int(W * sx), int(H * sy)), 0)
    d = ImageDraw.Draw(img)
    for pts, r_, name in L["walls"]:
        d.line([(x * sx, y * sy) for x, y in pts], fill=(255, 255, 255), width=max(1, int(r_ * 2 * sx)))
    d.line([(0, L["sea"] * sy), (W * sx, L["sea"] * sy)], fill=(80, 170, 230), width=1)

    def disc(x, y, r_, c):
        d.ellipse([(x - r_) * sx, (y - r_ / 1.2) * sy, (x + r_) * sx, (y + r_ / 1.2) * sy], outline=c, width=3)

    for x, y, r_, name, n in L["circles"]:
        disc(x, y, r_, (255, 200, 80))
    for x, y in L["movers"][0][3]:
        disc(x, y, L["movers"][0][1], (90, 220, 220))
    for f in table["flippers"]:
        x, y, n = f["px"] / 256, f["py"] / 307.2, f["len"] / 256
        for p, c in ((f["home"], (255, 220, 90)), (0, (150, 110, 60)), (f["swing"], (150, 110, 60))):
            a = (f["rest"] + f["dir"] * p) * 2 * math.pi / 1024
            d.line([(x * sx, y * sy), ((x + n * math.cos(a)) * sx, (y + n * math.sin(a) / 1.2) * sy)], fill=c, width=14 if p == f["home"] else 4)
    for x0, y0, x1, y1 in table["displays"]:
        d.rectangle([x0 * sx, y0 * sy, x1 * sx, y1 * sy], outline=(255, 200, 80), width=2)
    img.resize((640, 1536)).quantize(64).save(path, optimize=True)


def main():
    table, blobs, L, F, rm = compile_table()
    t, raw = save(table, blobs, os.path.join(HERE, "eightways.table"))
    picture(table, blobs, L, F, rm, os.path.join(HERE, "eightways-collision.png"))
    print("eightways.table.bin %d bytes:" % len(raw))
    for k, (o, n) in t["blobs"].items():
        print("  %-12s %6d" % (k, n))
    m = np.frombuffer(blobs["map0"], np.uint8)
    print("the map: %d of %d cells solid (%d of them pockets the ball cannot get to); wall %d, rubber %d, metal that is hit %d" % (
        (m != 0).sum(), m.size, F["closed"], (m >> 6 == 1).sum(), (m >> 6 == 2).sum(), (m >> 6 == 3).sum()))
    print("the fins' places: %s = %d" % (" ".join(str(f["swing"] + 1) for f in table["flippers"]), sum(f["swing"] + 1 for f in table["flippers"])))
    return 0


if __name__ == "__main__":
    sys.exit(main())
