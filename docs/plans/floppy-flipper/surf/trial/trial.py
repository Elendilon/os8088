#!/usr/bin/env python3
"""EIGHT WAYS, the trial art: what moves is COLOUR, and what is drawn is one small whole picture.

    python3 docs/plans/floppy-flipper/surf/trial/trial.py       # -> trial/out/page.html, stills beside it; and out/eightways-vga.json, which tools/ffsurf.py reads

eightways.py's own plate, with three of its players made again so that no pixel of them is ever written:
  the birds   twelve places round a cloud, four phases; three birds, a place each fourth, and wings up or down in each. Off, a place is the flat sky it lies on
  the pelican compact, his pouch over his own white chest in four sizes, an eye, a crest. Nothing of it is outside what the ball bounces off
  Ocho        his eyes: six places to look, a lid, shut, small pupils. His mouth is DRAWN: one box, whole, in one image
A LABEL MAP says which entry a pixel has; a state is a list of colours for the entries. check() holds it to the entries there are:
the lighthouse's beam and the wind are gone for it, the sun's rays and the pennant stand still, and the sea, the line and the light under it have fewer steps.
"""
import base64
import inspect
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import numpy as np                     # noqa: E402
import eightways as W                  # noqa: E402

E, cloud, SMALL, BIG = W.E, W.cloud, W.SMALL, W.BIG
OUT = os.path.join(HERE, "out")
H = 424                                # lines of it that are here: the sky, Ocho, the shallows
rgb = lambda n, k: tuple(int(v) for v in E.TABLE[W.ramp(n)[k]])                       # noqa: E731
INK, WHITE = (22, 16, 40), (255, 255, 255)

# ------------------------------------------------------------------------------------- the plate, with a sky to fly in
FLAT = (66, 204)                       # lines of one blue
CLOUD = (151, 142)


def sky(P):
    X, Y = E.XW, E.YW
    y = W.lines(Y)
    n = W.S.fnoise(X, Y * 2.2, 90, 5) - 0.5
    P.field(y < FLAT[0], "skyall", np.clip(0.02 + 0.56 * (y / FLAT[0]) ** 1.1 + 0.04 * n, 0, 4 / 7), 0.9)
    P.field((y >= FLAT[0]) & (y < FLAT[1]), "skyall", np.full(y.shape, 4 / 7), 0.0)
    P.field((y >= FLAT[1]) & (y < W.HZ + 6), "skylow", np.clip(0.25 + 0.70 * (y - FLAT[1]) / 50 + 0.05 * n, 0, 1), 0.9)


def clouds(P):
    cloud(P, CLOUD[0], CLOUD[1] + 6, 0.70, SMALL)
    cloud(P, 280, 124, 0.62, BIG, flip=True)
    cloud(P, 226, 200, 0.62, SMALL)
    cloud(P, 18, 92, 0.9, SMALL)
    for q in ((112, 262, 0.8, SMALL), (206, 262, 1.0, SMALL), (236, 262, 0.7, BIG), (150, 262, 0.5, BIG), (292, 262, 0.9, SMALL)):
        cloud(P, *q, rp="cumlow")


def fewer(fr, n):
    """A run's frames (f x k x 3) with n entries for its k: -> (which entry each had becomes, the frames)."""
    a = np.array(fr, float)
    f, k = a.shape[:2]
    v = a.transpose(1, 0, 2).reshape(k, -1)
    g = [[i] for i in range(k)]
    while len(g) > n:                                  # the two that are most alike become one
        c = [v[q].mean(0) for q in g]
        _, i, j = min((((c[i] - c[j]) ** 2).sum() * len(g[i]) * len(g[j]) / (len(g[i]) + len(g[j])), i, j) for i in range(len(g)) for j in range(i))
        g[j] += g.pop(i)
    to = np.zeros(k, int)
    for q, m in enumerate(g):
        to[m] = q
    return to, np.stack([v[m].mean(0) for m in g]).reshape(n, f, 3).transpose(1, 0, 2).round().astype(int).tolist()


# ------------------------------------------------------------------------------------- the birds
BIRD = ("""
..........KKKKKK..........
.........KWWWWWWK.........
KKK......KKKWWKKK......KKK
.KKKK....KWKWWKWK....KKKK.
..KWWKK..KWWooWWK..KKWWK..
...KWWWKKKWWooWWKKKWWWK...
....KKWWWWWWWWWWWWWWKK....
......KKggWWWWWWggKK......
........KKWWWWWWKK........
..........KWWWWK..........
...........KggK...........
............KK............
""", """
..........KKKKKK..........
.........KWWWWWWK.........
.........KKKWWKKK.........
..KKKKK..KWKWWKWK..KKKKK..
KKKWWWWKKKWWooWWKKKWWWWKKK
.KKggWWWWWWWooWWWWWWWggKK.
...KKKggggWWWWWWggggKKK...
......KKKKWWWWWWKKKK......
..........WWWWWW..........
..........KWWWWK..........
...........KggK...........
............KK............
""", """
..........KKKKKK..........
.........KWWWWWWK.........
.........KKKWWKKK.........
.........KWKWWKWK.........
.....KKKKKWWooWWKKKKK.....
...KKWWWWWWWooWWWWWWWKK...
..KWWWggWWWWWWWWWWggWWWK..
.KWggKKKKKWWWWWWKKKKKggWK.
KKKKK....KWWWWWWK....KKKKK
KK........KWWWWK........KK
...........KggK...........
............KK............
""")
FLAP = (0, 1, 2, 1)
BW, BH = 26, 12
ROUTE = [(111, 105), (222, 105), (206, 121), (184, 142), (181, 175), (140, 175), (121, 158), (111, 131)]          # round the cloud, clear of the rod, the gondola and his arms


def places(n=12):
    """n places round the route, as far from one another as it lets them be."""
    p = np.array(ROUTE + ROUTE[:1], float)
    d = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(p, axis=0).T))])
    return [(int(round(np.interp(q, d, p[:, 0]))), int(round(np.interp(q, d, p[:, 1])))) for q in np.arange(n) * d[-1] / n]


KINDS = ("K", "W", "o", "upK", "upW", "dnK", "dnW")                   # a phase's entries: what both flaps have; what only wings up have, and only wings down


def birds(lab):
    """-> how many pixels two places want. lab gets 0 to 27 where a bird can be: he flaps where he is, and hops when his phase comes."""
    lost = 0
    up, dn = (BIRD[k].split() for k in (0, 2))
    for i, (x, y) in enumerate(places()):
        for j in range(BH):
            for k in range(BW):
                a, b = (("W" if q == "g" else q) for q in (up[j][k], dn[j][k]))
                if a == b == ".":
                    continue
                n = a if a == b else "dn" + b.upper() if a == "." else "up" + a.upper() if b == "." else "K"
                q = (y - BH // 2 + j, x - BW // 2 + k)
                lost += lab[q] >= 0
                lab[q] = 7 * (i % 4) + KINDS.index(n)
    return lost


def bird_state(phase, down, off):
    ink, w, on = INK, WHITE, []
    for p in range(4):
        v = p == phase
        on += [ink if v else off, w if v else off, (255, 150, 40) if v else off] + [c if v and not down else off for c in (ink, w)] + [c if v and down else off for c in (ink, w)]
    return on


# ------------------------------------------------------------------------------------- the pelican
PX, PY = 33, 197                       # his feet
U = lambda p: [(a, b) for a, b in p]                                                 # noqa: E731
BODY = [(-22, -12), (-25, -28), (-18, -46), (-4, -56), (12, -54), (22, -40), (24, -22), (19, -7), (4, -2), (-12, -4)]
BAGS = ([(3, -62), (12, -50), (20, -36), (24, -26), (18, -28), (9, -38), (1, -50)],
        [(3, -62), (12, -50), (20, -36), (24, -26), (17, -20), (4, -27), (-3, -45)],
        [(3, -62), (12, -50), (20, -36), (24, -26), (19, -12), (0, -14), (-9, -32), (-6, -50)],
        [(3, -62), (12, -50), (20, -36), (24, -26), (21, -8), (4, -4), (-13, -12), (-17, -32), (-9, -52)])


def pelican(A):
    """All of him that stands still, and the masks of what does not."""
    A.at(PX, PY)
    for q, d in ((-7, 0.44), (6, 0.62)):
        A.put(W.blob((q - 1.6, -5), (q + 2.4, -5), (q + 7.6, 1.2), (q + 5, 2.4), (q + 2.6, 1.6), (q, 2.6), (q - 2.6, 1.6), (q - 5, 2.0)), "bill", d, 1.0, lit=0.25, fall=2)
    tail = W.blob((-18, -20), (-28, -10), (-31, -2), (-25, 0), (-14, -4), (-8, -10))
    skull = W.ell(-1, -66, 9.6, 9.0)
    neck = W.strand([(-8, -44), (-10, -54), (-4, -62)], 11, 7)
    A.put(W.joined(tail, W.blob(*BODY), neck, skull), "plume", lambda X, Y: 0.99 - 0.42 * np.clip((-X - 12) / 10, 0, 1) - 0.4 * np.clip((Y + 7) / 6, 0, 1), 1.5, lit=0.0, fall=7, dith=0.5, name="bird")
    W.wing(A, W.blob((-29, -4), (-26, -22), (-18, -38), (-8, -38), (-7, -26), (-12, -13), (-20, -5)), -8, -36)
    A.at(PX, PY)
    m = {}
    for k, b in enumerate(BAGS):
        q = W.Art(0, 0, 320, H)
        q.at(PX, PY)
        q.put(W.blob(*b), "pouch", 1.0, 1.3, name="in")
        m["in", k], m["on", k] = q.names["in"], q.ix > 0
    for k in (1, 2, 3):                                              # (each holds the one before it, and none leaves the bird)
        m["on", k] |= m["on", k - 1]
        m["in", k] |= m["on", k - 1] & m["in", k]
    A.put(W.blob((2, -70), (10, -66), (20, -48), (29, -28), (28, -22), (22, -24), (12, -42), (2, -58)), "bill", 0.72, 1.3, lit=0.36, fall=3, name="ub")
    A.put(W.cap([(6, -62), (15, -46), (24, -28)], 0.45), "bill", 0.0, clip="ub")
    A.put(W.ell(26.4, -25.4, 3.6, 3.4), "vest", 0.55, clip="ub")
    m["bill"] = A.names["ub"].copy()
    m["bill"][:-1] |= A.names["ub"][1:]
    m["bill"][1:] |= A.names["ub"][:-1]
    m["bill"][:, 1:] |= A.names["ub"][:, :-1]
    m["bill"][:, :-1] |= A.names["ub"][:, 1:]
    m["bird"] = A.names["bird"]
    return m


# entries of his: the pouch by rings, then his eye, his cheek, his crest
PEL = ["line0", "lt1", "dk1", "line1", "lt2", "dk2", "line2", "lt3", "dk3", "line3", "shine", "lid", "pup", "dot", "shut", "cheek", "crestlo", "cresthi"]
PEYE = ("...KKKKK...", ".KKlllllKK.", ".KlllllllwK", "KwlllddpwwK", "KwwwwddpwwK", "KssssspssssK"[:11], ".KwwwwwwwK.", "..KKwwwKK..", "....KKK....")


def pel_labels(A, m, lab, base):
    """The labels, and what stands under them."""
    r = lambda n: base + PEL.index(n)                                               # noqa: E731
    free = ~m["bill"]
    Y, X = np.mgrid[0:H, 0:320]
    POUCH = W.ramp("pouch")[3]
    core = m["in", 0] & free
    A.ix[core] = POUCH                                                  # (what is always his pouch)
    lab[m["on", 0] & ~m["in", 0] & free] = r("line0")
    for k in (1, 2, 3):
        was = m["on", k - 1]
        ring = m["in", k] & ~was & free
        q = m["in", k]                                               # its own dark edge, below and behind: dark while it is his size, and then as the rest
        s_ = np.zeros(q.shape, bool)
        s_[:-4, :-1] = q[4:, 1:]
        s_ &= np.roll(q, -5, 0)
        lab[ring & s_], lab[ring & ~s_] = r("lt%d" % k), r("dk%d" % k)
        lab[m["on", k] & ~m["in", k] & ~was & free] = r("line%d" % k)
    q = ((X - PX + 1) / 2.6) ** 2 + ((Y - PY + 38 / 1.2) / 3.0) ** 2 < 1
    lab[q & free & (lab >= 0)] = r("shine")
    x0, y0 = PX - 4, PY - 61
    for j, row in enumerate(PEYE):
        for i, c in enumerate(row):
            if c == ".":
                continue
            lab[y0 + j, x0 + i] = {"K": -1, "l": r("lid"), "p": r("pup"), "d": r("dot"), "s": r("shut"), "w": -1}[c]
            A.ix[y0 + j, x0 + i] = W.ramp("ink")[0] if c == "K" else W.ramp("wall")[4]
    for i, j in ((3, 8), (4, 8), (5, 8), (2, 9), (3, 9), (4, 9), (5, 9), (3, 10), (4, 10)):
        lab[y0 + j - 1, x0 + i - 4] = r("cheek")
    up = [(i + dx, -j) for i, h, k in ((-1, 6, -3), (3, 8, 0), (7, 6, 3)) for j in range(1, h) for dx in {round(k * j / h), round(k * j / h) + (j < h - 2)}]
    dn = [(-3 - j, 1 + j // 2 + t) for j in range(6) for t in range(2 if j < 4 else 1)]
    for (i, j), n in [(q, "cresthi") for q in up] + [(q, "crestlo") for q in dn]:
        q = (y0 - 3 + j + (3 if n == "crestlo" else 0), x0 + i)
        if not m["bird"][q] or n == "crestlo":
            lab[q] = r(n)


def pel_state(puff, eye, under):
    """puff 0 to 3; eye: half, wide, shock, shut. under: what is behind his crest."""
    lt, dk, w = rgb("pouch", 3), (232, 122, 52), WHITE
    c = {"line0": INK if puff == 0 else lt, "shine": (255, 248, 226) if puff >= 2 else lt if puff else w}
    for k in (1, 2, 3):
        c["lt%d" % k], c["dk%d" % k] = (lt, dk if puff == k else lt) if puff >= k else (w, w)
        c["line%d" % k] = INK if puff == k else lt if puff > k else w
    c.update(lid=(236, 140, 70) if eye in ("half", "shut") else w, pup=(236, 140, 70) if eye == "shut" else w if eye == "shock" else INK, dot=(236, 140, 70) if eye == "shut" else INK,
             shut=INK if eye == "shut" else w, cheek=(255, 120, 120) if puff == 3 else w, crestlo=w if eye != "shock" else under, cresthi=w if eye == "shock" else under)
    return [c[n] for n in PEL]


# ------------------------------------------------------------------------------------- Ocho's eyes
EYE = ["whiteU", "whiteL", "crease"] + ["%s%d" % (n, k) for k in range(6) for n in ("iris", "pupil")] + ["both01", "both12", "both34", "both45"]          # places: up left, up, up right, down left, down, down right


def eye_labels(ix, lab, base):
    r = lambda n: base + EYE.index(n)                                               # noqa: E731
    Y, X = np.mgrid[0:H, 0:320]
    X, Y = X + 0.5 - 160, (Y + 0.5 - W.HY) * 1.2
    for g in (-1, 1):
        u, v = X - g * W.EX, Y + 1
        d = np.hypot(u / 18.5, v / 17.0)
        ix[(d < 1.09)] = W.ramp("ink")[0]
        lab[(d < 1.09)] = -1
        e = d < 1.0
        lab[e & (v < 0)], lab[e & (v >= 0)] = r("whiteU"), r("whiteL")
        for k in range(6):
            cx, cy = (-10.2, 0, 10.2)[k % 3], (-8.2, 8.2)[k // 3]
            q = e & (np.hypot((u - cx) / 7.6, (v - cy) / 7.8) < 1) & ((v < 0) == (k < 3))
            two = q & (lab == r("iris%d" % (k - 1))) if k % 3 else q & False
            lab[q & ((lab == r("whiteU")) | (lab == r("whiteL")))] = r("iris%d" % k)
            lab[two] = r(("both01", "both12", "both34", "both45")[k // 3 * 2 + k % 3 - 1])
        for k in range(6):
            cx, cy = (-10.2, 0, 10.2)[k % 3], (-8.2, 8.2)[k // 3]
            q = np.hypot((u - cx) / 3.9, (v - cy) / 4.4) < 1
            lab[e & q & (np.hypot(u - cx + 1.6, v - cy + 2.2) >= 1.3)] = r("pupil%d" % k)
            lab[e & (np.hypot(u - cx + 1.6, v - cy + 2.2) < 1.3)] = r("whiteU" if k < 3 else "whiteL")
        lab[e & (np.abs(v - 0.0) < 0.9)] = r("crease")


def eye_state(gaze, lid, skin):
    """gaze 0 to 5; lid: open, half, shut, shock. skin: (flesh, dark) as his mood has it."""
    fl, dk = skin
    up, lo = (fl if lid in ("half", "shut") else WHITE), (fl if lid == "shut" else (232, 240, 248) if lid == "half" else WHITE)
    c = [up, lo, INK if lid in ("half", "shut") else WHITE]
    if lid == "half":
        gaze = 3 + gaze % 3
    for k in range(6):
        off = up if k < 3 else lo
        on = k == gaze and lid != "shut"
        c += [(255, 200, 24) if on and lid != "shock" else off, INK if on else off]
    for q in ((0, 1), (1, 2), (3, 4), (4, 5)):
        c.append((255, 200, 24) if gaze in q and lid in ("open", "half") else up if q[0] < 3 else lo)
    return c


# ------------------------------------------------------------------------------------- his mouth
MBOX = (134, 276, 186, 293)
MOUTHS = ("wry", "smile", "grin", "o", "grit", "puff", "flat")


def unmoved(A):
    """The seventh, for what a gull let go: a line from side to side that stands for all he has to say of it."""
    y = 25.2
    A.put(W.strand([(-17, y), (-8, y - 0.2), (8, y - 0.2), (17, y)], 1.8, 1.8), "ink", 0)
    for g in (-1, 1):
        A.put(W.cap([(16.6 * g, y - 1.8), (19.2 * g, y + 1.8)], 1.1), "ink", 0)
    A.put(W.strand([(-6, y + 6.4), (0, y + 5.6), (6, y + 6.4)], 0.8, 0.8), "ocho", 0.0)


def mouths(plate):
    out = {}
    x0, y0, x1, y1 = MBOX
    for n in MOUTHS:
        A = W.Art(0, 0, 320, 640)
        A.ix[:] = plate
        A.at(160, W.HY)
        W.face(A, mouth=None if n == "flat" else n)
        if n == "flat":
            unmoved(A)
        out[n] = A.ix[y0:y1, x0:x1].astype(np.uint8)
    return out


def addresses(a, b, x0):
    """Four pixels an address: how many differ."""
    m = a != b
    x = np.arange(x0, x0 + m.shape[1]) // 4
    return sum(int(m[:, x == q].any(1).sum()) for q in np.unique(x))


# ------------------------------------------------------------------------------------- all of it
def lamps(ix, base):
    """The gulls' three, on the rim of the gondola: any view of the top end has them."""
    x, y, _ = W.circle("gondola")
    for k in range(3):
        cx = int(x) - 8 + 8 * k
        ix[int(y) - 9:int(y) - 5, cx - 2:cx + 3] = W.ramp("ink")[0]
        ix[int(y) - 8:int(y) - 6, cx - 1:cx + 2] = base + k


def fewer_all(sets, n):
    """fewer() by all the pictures a run has - its own round, and the waves' and the splash's as much again - for each of `sets` (lists of f x k x 3) -> the sets with n entries."""
    a = [np.array(q, float) for q in sets]
    ref = np.concatenate([a[0]] + [q * (0.7 * len(a[0]) / len(q)) ** 0.5 for q in a[1:]])
    to, _ = fewer(ref.tolist(), n)
    return to, [np.stack([q[:, to == k].mean(1) for k in range(n)], 1).round().astype(int).tolist() for q in a]


def table():
    """The whole of it, all 640 lines: the index picture with every label in it and what the game and the page want to know of them."""
    os.makedirs(OUT, exist_ok=True)
    W.paint_sky, W.paint_clouds, W.wind, W.top_life, W.happenings = sky, clouds, lambda *a: None, lambda *a: None, lambda t: None
    W.TT, whole = W.build(OUT)
    d = json.load(open(os.path.join(OUT, "eightways.json")))
    pal = np.frombuffer(base64.b64decode(d["pal"]), np.uint8).reshape(256, 3).astype(int).copy()
    runs = {r["name"]: r for r in d["runs"] if r.get("zone") != "low"}
    whole = whole.astype(np.int16).copy()
    un = lambda fs: [np.frombuffer(base64.b64decode(f), np.uint8).reshape(-1, 3).tolist() for f in fs]      # noqa: E731
    fr = lambda n: un(runs[n]["frames"])                                             # noqa: E731
    R, at, left, more = {}, 131, {}, {}
    scenes = {s["id"]: s["runs"] for s in d["scenes"]}
    painted = json.load(open(os.path.join(os.path.dirname(HERE), "out", "eightways.json")))     # (the one-shots are eightways.py's own, and want the runs they were made for)
    events = {e["id"]: e["runs"] for e in painted["events"]}
    assert all(q["frames"] == runs[q["name"]]["frames"] for q in painted["runs"] if q["name"] in ("skin", "current", "sea", "under")), "out/eightways.json is not of this eightways.py"
    for n, k in (("current", 10), ("sea", 20), ("under", 11)):
        sets = [("calm", fr(n), runs[n]["ms"])]
        sets += [(w, un(events[w][n]["frames"]), 100) for w in ("wave-small", "wave-big")]
        sets += [("splash", un(events["splash"][n]["frames"]), events["splash"][n]["ms"])] if n in events["splash"] else []
        sets += [(s, un(q[n]["frames"]), q[n]["ms"]) for s, q in scenes.items() if n in q]
        to, g = fewer_all([q for _, q, _ in sets], k)
        a = runs[n]["start"]
        m = (whole >= a) & (whole < a + runs[n]["n"])
        left[n] = (m, at + to[np.clip(whole - a, 0, len(to) - 1)])
        R[n] = dict(at=at, n=k, ms=runs[n]["ms"], frames=g[0])
        more[n] = {name: dict(ms=ms, frames=v) for (name, _, ms), v in zip(sets[1:], g[1:])}
        at += k
    for m, v in left.values():
        whole[m] = v[m]
    ix = whole[:H].copy()
    eyes = at
    at += len(EYE)
    assert at <= 192, at
    top = 192
    for n, c in (("rays", rgb("fin", 2)), ("pennant", rgb("fin", 1))):                  # these stand still now
        m = (ix[:200] >= runs[n]["start"]) & (ix[:200] < runs[n]["start"] + runs[n]["n"])
        left[n] = m, [i for i in range(48) if tuple(pal[i]) == c][0]
    for n in ("prop", "bulbs", "gulllamp"):
        a, k = runs[n]["start"], runs[n]["n"]
        m = (ix[:200] >= a) & (ix[:200] < a + k)
        left[n] = m, ix[:200] - a + top
        R[n] = dict(at=top, n=k, ms=runs[n]["ms"], frames=fr(n), **{q: un([runs[n][q]])[0] for q in ("on", "off") if q in runs[n]})
        top += k
    for n in ("prop", "bulbs", "gulllamp"):
        ix[:200][left[n][0]] = left[n][1][left[n][0]]
    for n in ("rays", "pennant"):
        ix[:200][left[n][0]] = left[n][1]
    lamps(ix, R["gulllamp"]["at"])
    R["skin"] = dict(at=96, n=35, ms=130, frames=fr("skin"))
    clean = ix.copy()
    q = d["sprites"]["boy-idle-one"]
    px = np.frombuffer(base64.b64decode(q["px"]), np.uint8).reshape(q["h"], q["w"])
    v = ix[q["y"]:q["y"] + q["h"], q["x"]:q["x"] + q["w"]]
    v[px > 0] = px[px > 0]
    lab = np.full((H, 320), -1, int)
    lost = birds(lab)
    lab[lab >= 0] += top
    bat, top = top, top + 28
    flat = W.ramp("skyall")[4]
    under = set(ix[(lab >= 0)])
    A = W.Art(0, 0, 320, H)
    A.ix[:] = ix
    m = pelican(A)
    pat = top
    blab = lab.copy()
    pel_labels(A, m, lab, pat)
    assert not ((blab >= 0) & (lab != blab)).any(), "the pelican is in a bird's way"
    crest = [int(ix[p]) for p in zip(*np.nonzero((lab == pat + PEL.index("cresthi"))))]
    ix = A.ix
    top += len(PEL)
    M = mouths(np.concatenate([ix, np.zeros((640 - H, 320), int)]))
    eye_labels(ix, lab, eyes)
    ix = np.where(lab >= 0, lab, ix)
    print("entries: his eyes %d..%d of 191; the birds %d, the pelican %d, to %d of 255" % (eyes, at - 1, bat, pat, top - 1))
    print("birds' pixels two places want: %d; what lies under them: %s (flat is %d)" % (lost, sorted(int(v) for v in under), flat))
    ys, xs = np.nonzero((lab >= pat) & (lab < pat + len(PEL)))
    ub = np.nonzero(A.names["ub"])
    print("the pelican's moving part: x %d..%d, lines %d..%d; his bill to x %d" % (xs.min(), xs.max(), ys.min(), ys.max(), ub[1].max()))
    assert top <= 256 and ys.max() < 200
    whole[:H] = ix
    return dict(d=d, ix=whole, pal=pal, runs=R, more=more, eyes=eyes, bat=bat, pat=pat, top=top, flat=int(flat), crest=int(np.median(crest)) if crest else None, mouths=M, lads=lads(clean, blab), foot=foot(clean))


GAME = os.path.join(os.path.dirname(HERE), "out", "eightways-vga.json")


def game(t):
    """What tools/ffsurf.py makes a VGA's picture of: the plate as a game begins on it, the entries, and every state's colours as (an entry of the art) or (r, g, b). In the tree, for this takes a
    quarter of a minute and numpy's own rounding is not everywhere the same."""
    import zlib
    b = lambda q: base64.b64encode(np.array(q, np.uint8).tobytes()).decode()           # noqa: E731
    ix = t["ix"].astype(np.uint8)
    x0, y0, x1, y1 = MBOX
    eye = (ix[y0:y1, x0:x1] >= t["eyes"]) & (ix[y0:y1, x0:x1] < t["eyes"] + len(EYE))
    ix[y0:y1, x0:x1] = np.where(eye, ix[y0:y1, x0:x1], t["mouths"]["wry"])
    m = {k: b(np.where(eye, 0, v)) for k, v in t["mouths"].items()}                    # (0: an eye's, and nobody's to write)
    X = "x"                                                                            # (a colour that the look, or his mood, has the say of)
    f = lambda q: [c if c == X else [int(v) for v in c] for c in q]                    # noqa: E731
    states = dict(birds=[f(bird_state(p, w, X)) for p in range(4) for w in (0, 1)], pelican=[f(pel_state(p, e, X)) for p in range(4) for e in ("half", "wide", "shock", "shut")],
                  eyes=[f(eye_state(g, l_, (X, X))) for l_ in ("open", "shock") for g in range(6)], lids=[f(eye_state(g, l_, (X, X))) for l_, g in (("half", 3), ("half", 4), ("half", 5), ("shut", 4))])
    J = dict(states=states, idx=base64.b64encode(zlib.compress(ix.tobytes(), 9)).decode(), pal=b(t["pal"]), mbox=MBOX, mouths=m, places=places(), eyes=t["eyes"], birds=t["bat"], pelican=t["pat"],
             flat=t["flat"], crest=t["crest"], ladbox=BOY, lads={k: b(v) for k, v in t["lads"].items()}, footbox=FOOT, foot=b(t["foot"]),
             idle={n: dict(x=v[0], y=v[1], w=v[2], h=v[3], px=b(v[4])) for n, v in dict(eel(), **crabs(t["ix"])).items()},
             runs={n: dict(at=r["at"], n=r["n"], ms=r["ms"], frames=[b(f) for f in r["frames"]], **{q: b(r[q]) for q in ("on", "off") if q in r}) for n, r in t["runs"].items()},
             more={n: {k: dict(ms=v["ms"], frames=[b(f) for f in v["frames"]]) for k, v in q.items()} for n, q in t["more"].items()})
    open(GAME, "w").write(json.dumps(J, separators=(",", ":")) + "\n")


# ------------------------------------------------------------------------------------- the boy, in a box of 64 by 46
BOY = (200, 113, 264, 159)             # a cell's worth of him: his hat, his face, his arms, and the rod they hold
LADS = ("hit", "cheer", "tug")


def lad(A, pose):
    """The boy as eightways.py draws him, with all of what he does in that box: the rod goes no farther than it is, but for its tip, and his hat stays by his head."""
    hx, hy = W.HIP
    A.at(hx, hy)
    lean = 3 if pose == "hit" else 0
    A.put(W.blob((-10, -6), (-2, -8.4), (8, -8), (10, 1), (3, 3.4), (-9, 5.4), (-13, 1)), "suit", 0.62, 1.2, lit=0.28, fall=5, name="bs")
    A.put(W.cap([(-11, 3.4), (-9, -5)], 0.7), "wall", 0.75, clip="bs")
    A.put(W.blob((-7 + lean, -19), (3 + lean, -20), (8.6, -12), (8.6, -4), (-5.6, -4), (-8.4, -12)), "bill", 0.72, 1.2, lit=0.30, fall=5, name="tee")
    A.put(W.box(-14, -15.4, 14, -12.8) | W.box(-14, -9.6, 14, -7), "vest", lambda X, Y: 0.64 - 0.02 * X, clip="tee")
    tip = (-42, -19 if pose == "tug" else -22)
    rod = W.curve([(4, -7), (-16, -13), (-32, -22 if pose == "tug" else -19), tip], 5, False)
    A.put(W.cap(rod, 0.75), "wood", 0.9, 0.8)
    A.put(W.cap(rod[:5], 1.3), "wood", 0.35, 0.8)
    A.put(W.cap([(tip[0] + 0.5, tip[1]), (tip[0] + 0.5, 1)], 0.5), "wall", 0.9)
    if pose == "cheer":
        A.put(W.strand([(-5, -16), (-9, -8), (-17, -13)], 2.8, 2.1), "flesh", 0.76, 1.1, lit=0.25)
        A.put(W.ell(-17, -13, 2.8, 2.7), "flesh", 0.82, 1.0, lit=0.2)
        A.put(W.taper((-5, -16.6), (-7, -12), 4.0, 3.7), "bill", 0.76, 1.1, lit=0.3)
        A.put(W.strand([(5, -17), (14, -25), (12, -42)], 2.9, 2.3), "flesh", 0.66, 1.1, lit=0.25)      # the other fist up
        A.put(W.taper((5, -17.6), (12, -23), 4.0, 3.9), "bill", 0.70, 1.1, lit=0.3)
        A.put(W.ell(12, -44, 3.2, 3.3), "flesh", 0.82, 1.0, lit=0.2)
    else:
        for a, b, c, v in (((3 + lean, -15), (1, -7), (-10, -10.6), 0.55), ((-5 + lean, -16), (-9, -8), (-17, -13), 0.76)):
            A.put(W.strand([a, b, c], 2.8, 2.1), "flesh", v, 1.1, lit=0.25)
            A.put(W.ell(c[0], c[1], 2.8, 2.7), "flesh", min(1, v + 0.06), 1.0, lit=0.2)
            A.put(W.taper((a[0], a[1] - 0.6), ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2), 4.0, 3.7), "bill", v, 1.1, lit=0.3)
    dx, dy, r = dict(hit=(-1, -27.5, 8), cheer=(-6, -27.5, -9), tug=(-6, -28, -6)).get(pose, (-5, -28, 0))
    W.boyface(A, hx + dx, hy + dy / 1.2, dict(tug="hit").get(pose, pose), 1.0, r, True)
    A.at(0, 0)


def lads(clean, lab):
    """The box's pictures over the plate without him: his own legs are the plate's; and a bird's pixels, whose colours come and go, are a bird's in each."""
    x0, y0, x1, y1 = BOY
    out = {}
    for pose in LADS:
        A = W.Art(0, 0, 320, H)
        A.ix[:] = clean
        lad(A, pose)
        out[pose] = np.where(lab >= 0, lab, A.ix)[y0:y1, x0:x1].astype(np.uint8)
    return out


FOOT = (212, 160, 244, 185)


def foot(clean):
    """His second fin, on him till it is won: the plate has him with one. He swings that foot, toes up, for Ocho's upper right comes by where eightways.py lets it hang. -> FOOT's pixels, 0 where the plate is right"""
    x0, y0, x1, y1 = FOOT
    A, one, real = W.Art(0, 0, 320, H), W.Art(0, 0, 320, H), W.finart
    W.boy(one, "idle", 1)
    A.ix[:] = clean
    bare = one.ix != 0                                                                 # (the foot that is bare: the flat sky is behind it)
    bare[:, 239:] = bare[:162] = bare[182:] = False
    A.ix[bare] = W.ramp("skyall")[4]
    W.finart = lambda a, look, x, line, ang, sc, grip, **k: real(a, look, x, line, ang, sc, grip, **k) if ang != 116 else real(a, look, x + 3, line - 1, 163, 0.62, grip, **dict(k, L=34))
    try:
        W.boy(A, "idle", 2)
    finally:
        W.finart = real
    two = A.ix[y0:y1, x0:x1]
    return np.where(two != clean[y0:y1, x0:x1], two, 0).astype(np.uint8)


def eel():
    """The moray, who sits there: with his lids shut, and with his jaw further down, over each picture of him that is there for long. -> {name: (x, y, w, h, pixels)}"""
    src = inspect.getsource(W.moray)
    lids = (('    A.put(ell(-5.8 if not hit', '    0 and A.put(ell(-5.8 if not hit'), ('A.put(e, "fin", 0.92, 1.1, name="ee")', 'A.put(e, "eel", 0.42, 1.1, name="ee")'),
            ('        A.put(e & above(lambda X: -6.8', '        A.put(cap([(-9, -4.6), (-5, -3.4), (-1.2, -5.2)], 0.7), "ink", 0, clip="ee")\n        0 and A.put(e & above(lambda X: -6.8'),
            ('        A.put(e & above(lambda X: -7.8', '        0 and A.put(e & above(lambda X: -7.8'),
            ('A.put(ell(ex, -2, 2.9, 3.0), "fin", 0.95, 0.9)', 'A.put(cap([(ex - 2.4, -1.4), (ex + 2.4, -1.4)], 0.7), "eel", 0.5, 0)'), ('A.put(ell(ex - 0.6, -1.6, 0.9, 1.9), "ink", 0)', 'pass'))
    jaw = (("op = 7 if hit else 4", "op = 7"),)
    out = {}
    x0, y0, x1, y1 = 232, 500, 320, 592
    for name, pose, how in (("out-lid", "out", lids), ("in-lid", "in", lids), ("out-jaw", "out", jaw), ("bare-jaw", "bare", jaw)):
        s = src
        for a, b in how:
            assert s.count(a) == 1, a
            s = s.replace(a, b)
        its = dict(W.__dict__)
        exec(s, its)
        A = W.Art(0, 0, 320, 640)
        its["moray"](A, pose)
        out["moray-" + name] = x0, y0, x1 - x0, y1 - y0, A.ix[y0:y1, x0:x1].astype(np.uint8)
    return out


def crabs(whole):
    """The crab with his claws shut, and wide: what is another on the whole table then."""
    real, out = W.crab, {}
    try:
        for name, snap in (("shut", 0.0), ("wide", 2.2)):
            W.crab = lambda A, x, line, _, snap=snap: real(A, x, line, snap)
            ix = table()["ix"]
            y, x = np.nonzero(ix != whole)
            x0, y0, x1, y1 = x.min(), y.min(), x.max() + 1, y.max() + 1
            assert x0 > 260 and 270 < y0 and y1 < 320, "a crab's claws and more"
            out["crab-" + name] = int(x0), int(y0), int(x1 - x0), int(y1 - y0), np.where(ix != whole, ix, 0)[y0:y1, x0:x1].astype(np.uint8)
    finally:
        W.crab = real
    return out


# ------------------------------------------------------------------------------------- the page to play with
def main():
    t = table()
    game(t)
    ix, pal, R, M, eyes, bat, pat, flat, crest = t["ix"][:H], t["pal"], t["runs"], t["mouths"], t["eyes"], t["bat"], t["pat"], t["flat"], t["crest"]
    x0, y0, x1, y1 = MBOX
    cost = [addresses(M[a], M[b], x0) for a in M for b in M if a != b]
    print("a mouth for another: %d addresses in the mean, %d at most: %dk and %dk clocks as they are written now, %dk and %dk as code" % (
        np.mean(cost), max(cost), *(round(v * c / 1000) for c in (106, 35) for v in (np.mean(cost), max(cost)))))
    moods = {n: W.skin_frames(n) for n in ("calm", "blush", "white", "hunt", "rings")}
    f = lambda q: [[int(v) for v in c] for c in q]                                  # noqa: E731
    J = dict(w=320, h=H, idx=base64.b64encode(np.clip(ix, 0, 255).astype(np.uint8).tobytes()).decode(), pal=pal.tolist(), runs={n: {k: r[k] for k in ("at", "n", "ms", "frames")} for n, r in R.items()},
             moods={k: [f(q) for q in v] for k, v in moods.items()},
             birds=dict(at=bat, states=[[f(bird_state(p, w, tuple(pal[flat]))) for w in (0, 1)] for p in range(4)], places=places(), off=f([pal[flat]])[0]),
             pel=dict(at=pat, names=PEL, states={"%d %s" % (p, e): f(pel_state(p, e, tuple(pal[crest]) if crest is not None else WHITE)) for p in range(4) for e in ("half", "wide", "shock", "shut")}),
             eyes=dict(at=eyes, names=EYE, states={"%s %d" % (l_, g): [("skin", 1) if c == "S" else [int(v) for v in c] for c in eye_state(g, l_, ("S", "S"))] for l_ in ("open", "half", "shut", "shock") for g in range(6)}),
             mouths={k: base64.b64encode(v.tobytes()).decode() for k, v in M.items()}, mbox=MBOX, cost={a + ">" + b: addresses(M[a], M[b], x0) for a in M for b in M})
    J["bag"] = [int(v) for v in (PX, PY)]
    text = json.dumps(J, separators=(",", ":"))
    page = open(os.path.join(HERE, "page.src.html")).read().replace("/*DATA*/null", text)
    open(os.path.join(OUT, "page.html"), "w").write(page)
    stills(J, ix, pal, M)


def picture(J, ix, pal, M, phase=0, pel="0 half", eye="open 1", mood="calm", mouth="wry", k=0):
    p = pal.copy()
    for n, r in J["runs"].items():
        p[r["at"]:r["at"] + r["n"]] = r["frames"][k % len(r["frames"])]
    s = J["moods"][mood][k % len(J["moods"][mood])]
    p[96:131] = s
    p[J["birds"]["at"]:][:28] = J["birds"]["states"][phase][phase & 1]
    p[J["pel"]["at"]:][:len(PEL)] = J["pel"]["states"][pel]
    p[J["eyes"]["at"]:][:len(EYE)] = [s[c[1]] if c[0] == "skin" else c for c in J["eyes"]["states"][eye]]
    q = ix.copy()
    x0, y0, x1, y1 = MBOX
    q[y0:y1, x0:x1] = np.where(np.isin(q[y0:y1, x0:x1], range(J["eyes"]["at"], J["eyes"]["at"] + len(EYE))), q[y0:y1, x0:x1], M[mouth])
    return p[q].astype(np.uint8)


def stills(J, ix, pal, M):
    from PIL import Image
    im = picture(J, ix, pal, M, 1, "2 wide", "open 0")
    Image.fromarray(im[:H]).resize((960, H * 3), 0).save(os.path.join(OUT, "whole.png"))
    a = [picture(J, ix, pal, M, pel=q)[120:204, 0:70] for q in ("0 half", "1 half", "2 wide", "3 wide", "1 shock", "0 shut")]
    b = [picture(J, ix, pal, M, eye=e, mouth=m, mood=c)[204:296, 100:220] for e, m, c in (("half 4", "wry", "calm"), ("open 0", "smile", "calm"), ("open 2", "smile", "blush"), ("open 4", "grin", "calm"), ("shock 1", "o", "white"), ("shut 0", "grit", "hunt"))]
    a, b = np.concatenate(a, 1), np.concatenate(b, 1)
    c = np.concatenate([picture(J, ix, pal, M, p)[92:192, 80:235] for p in range(4)], 1)
    for n, q, z in (("pelican", a, 4), ("ocho", b, 2), ("birds", c, 3)):
        Image.fromarray(q).resize((q.shape[1] * z, q.shape[0] * z), 0).save(os.path.join(OUT, n + ".png"))


if __name__ == "__main__":
    main()
