#!/usr/bin/env python3
"""The pens of EIGHT WAYS' small cards: what a CGA and a Hercules can draw with. scards.py paints the plates with them, sprops.py all that moves.

A SHAPE is a signed distance in true units (x in world pixels, y in lines x 1.2) from an origin at() sets, as ../eightways.py's are. A FILL is
said twice, once for each card, because nothing is reduced from the colour picture:

    CGA       0 to 3, or (pattern, a, b), or a function
    Hercules  0 or 1, a pattern's name, a share of lit dots, or a function

THE CGA'S FOUR ARE NUMBERS: 0 the deep (blue), 1 the light (cyan), 2 skin and paint (red), 3 foam and paper (white). Two registers say which
colours those are (scards.SETS)."""
import math
import os
import sys

os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
sys.dont_write_bytecode = True
import numpy as np  # noqa: E402

A = 1.2
HY = 1.56                                                  # Hercules lines a world line, every table's
W, H, HH = 320, 640, 1000                                  # (640 x 1.56 is 998.4: whole scroll rows)
HOLE = 255
cos, sin, rad = math.cos, math.sin, math.radians


class Card:
    def __init__(self, name, sx, sy, w, h, ss):
        self.name, self.sx, self.sy, self.w, self.h, self.ss = name, sx, sy, w, h, ss

    def line(self, y):
        """The card's line of a world line."""
        return int(math.floor(y * self.sy + 1e-6))


CGA, HERC = Card("cga", 1, 1.0, 320, 640, 4), Card("herc", 2, HY, 640, HH, 3)
CARDS = dict(cga=CGA, herc=HERC)
PERB, ROWL = dict(cga=4, herc=8), dict(cga=2, herc=4)      # pixels a byte; lines a scroll row


# ------------------------------------------------------------------------------------ shapes
class Sh:
    def __init__(self, box, f):
        self.box, self.f = box, f

    def __or__(self, o):
        a, b = self.box, o.box
        return Sh((min(a[0], b[0]), min(a[1], b[1]), max(a[2], b[2]), max(a[3], b[3])), lambda X, Y: np.minimum(self.f(X, Y), o.f(X, Y)))

    def __sub__(self, o):
        return Sh(self.box, lambda X, Y: np.maximum(self.f(X, Y), -o.f(X, Y)))

    def __and__(self, o):
        return Sh(self.box, lambda X, Y: np.maximum(self.f(X, Y), o.f(X, Y)))

    def grow(self, g):
        b = self.box
        return Sh((b[0] - g, b[1] - g, b[2] + g, b[3] + g), lambda X, Y: self.f(X, Y) - g)

    def rim(self, w):
        """Its own edge, w thick, inside it."""
        return Sh(self.box, lambda X, Y: np.maximum(self.f(X, Y), -self.f(X, Y) - w))

    def where(self, fn):
        return Sh(self.box, lambda X, Y: np.maximum(self.f(X, Y), np.where(fn(X, Y), -9.0, 9.0)))


def _seg(X, Y, a, b):
    vx, vy = b[0] - a[0], b[1] - a[1]
    t = np.clip(((X - a[0]) * vx + (Y - a[1]) * vy) / (vx * vx + vy * vy + 1e-9), 0, 1)
    return np.hypot(X - a[0] - t * vx, Y - a[1] - t * vy), t


def ell(x, y, a, b=None, rot=0.0):
    b = a if b is None else b
    r, c, s = max(a, b), cos(rad(rot)), sin(rad(rot))

    def f(X, Y):
        p, q = ((X - x) * c + (Y - y) * s) / a, (-(X - x) * s + (Y - y) * c) / b
        k = np.hypot(p, q)
        g = np.hypot(p / a, q / b)
        return np.where(k < 1e-6, -min(a, b), (k - 1) * k / np.maximum(g, 1e-6))
    return Sh((x - r, y - r, x + r, y + r), f)


def cap(pts, r):
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]

    def f(X, Y):
        d = np.full(X.shape, 1e9)
        for a, b in zip(pts, pts[1:]):
            d = np.minimum(d, _seg(X, Y, a, b)[0])
        return d - r
    return Sh((min(xs) - r, min(ys) - r, max(xs) + r, max(ys) + r), f)


def taper(a, b, ra, rb):
    r = max(ra, rb)

    def f(X, Y):
        d, t = _seg(X, Y, a, b)
        return d - (ra + (rb - ra) * t)
    return Sh((min(a[0], b[0]) - r, min(a[1], b[1]) - r, max(a[0], b[0]) + r, max(a[1], b[1]) + r), f)


def poly(pts):
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]

    def f(X, Y):
        d, inside = np.full(X.shape, 1e9), np.zeros(X.shape, bool)
        for a, b in zip(pts, list(pts[1:]) + [pts[0]]):
            d = np.minimum(d, _seg(X, Y, a, b)[0])
            m = (a[1] > Y) != (b[1] > Y)
            inside ^= m & (X < (b[0] - a[0]) * (Y - a[1]) / (b[1] - a[1] + (1e-12 if a[1] == b[1] else 0)) + a[0])
        return np.where(inside, -d, d)
    return Sh((min(xs), min(ys), max(xs), max(ys)), f)


def curve(pts, n=6, closed=True):
    m, out = len(pts), []
    for i in range(m if closed else m - 1):
        g = (lambda j: pts[j % m]) if closed else (lambda j: pts[min(max(j, 0), m - 1)])
        a, b, c, d = g(i - 1), g(i), g(i + 1), g(i + 2)
        for k in range(n):
            t = k / n
            out.append(tuple(0.5 * (2 * b[q] + (c[q] - a[q]) * t + (2 * a[q] - 5 * b[q] + 4 * c[q] - d[q]) * t * t + (3 * b[q] - a[q] - 3 * c[q] + d[q]) * t ** 3) for q in (0, 1)))
    if not closed:
        out.append(tuple(pts[-1]))
    return out


def blob(*pts, n=5):
    return poly(curve(pts, n))


def strand(pts, r0, r1, n=5):
    P = curve(pts, n, False)
    s, m = None, len(P) - 1
    for i in range(m):
        q = taper(P[i], P[i + 1], r0 + (r1 - r0) * i / m, r0 + (r1 - r0) * (i + 1) / m)
        s = q if s is None else s | q
    return s


def box(x0, y0, x1, y1, r=0.0):
    def f(X, Y):
        px, py = np.abs(X - (x0 + x1) / 2) - (x1 - x0) / 2 + r, np.abs(Y - (y0 + y1) / 2) - (y1 - y0) / 2 + r
        return np.hypot(np.maximum(px, 0), np.maximum(py, 0)) + np.minimum(np.maximum(px, py), 0) - r
    return Sh((x0, y0, x1, y1), f)


def U(pts):
    """World places (x, line) as true units."""
    return [(a, b * A) for a, b in pts]


def join(*q):
    s = q[0]
    for a in q[1:]:
        s = s | a
    return s


# ------------------------------------------------------------------------------------- fills
BAY4 = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]])


def pattern(kind, xs, ys):
    """Where a pattern has its second colour. By the card's own pixels, so that it lies still whatever is drawn in it."""
    if isinstance(kind, (float, int)):
        return BAY4[ys % 4, xs % 4] < kind * 16
    return {"chk": lambda: (xs + ys) % 2 == 0, "row": lambda: ys % 2 == 0, "row3": lambda: ys % 3 == 0, "row4": lambda: ys % 4 == 0, "col": lambda: xs % 2 == 0,
            "qtr": lambda: (xs % 2 == 0) & (ys % 2 == 0), "dot": lambda: ((xs + 2 * ys) % 4 == 0) & (ys % 2 == 0), "stag": lambda: (xs + 2 * ys) % 4 == 0, "dia": lambda: (xs + ys) % 4 == 0,
            "wide": lambda: (xs % 4 == 0) & (ys % 4 == 0) | (xs % 4 == 2) & (ys % 4 == 2), "far": lambda: (xs % 8 == 0) & (ys % 4 == 0) | (xs % 8 == 4) & (ys % 4 == 2),
            "dash": lambda: (ys % 4 == 0) & (xs % 8 < 4) | (ys % 4 == 2) & (xs % 8 >= 4)}[kind]()


def fill(card, spec, xs, ys, X, Y):
    if callable(spec):
        v = spec(X, Y)
        if isinstance(v, list):                            # [(where, fill)], the last that holds
            o = np.zeros(xs.shape, np.uint8)
            for m, q in v:
                m = np.broadcast_to(m, xs.shape)
                o[m] = fill(card, q, xs, ys, X, Y)[m]
            return o
        return v
    if isinstance(spec, (int, np.integer)):
        return np.full(xs.shape, spec, np.uint8)
    if isinstance(spec, tuple):
        return np.where(pattern(spec[0], xs, ys), spec[2], spec[1]).astype(np.uint8)
    return pattern(spec, xs, ys).astype(np.uint8)


def steps(tone, *q):
    """A fill by tone: q is first fill, limit, fill, limit, fill..."""
    def f(X, Y):
        t = tone(X, Y)
        return [(np.ones(np.shape(t), bool), q[0])] + [(t >= q[k], q[k + 1]) for k in range(1, len(q), 2)]
    return f


# --------------------------------------------------------------------------------------- the painter
class Pen:
    """Draws into a card's picture (or into HOLE, to learn where something is)."""

    def __init__(self, card, buf=None, clip=None):
        self.c, self.buf, self.cl = card, np.full((card.h, card.w), HOLE, np.uint8) if buf is None else buf, clip or (0, 0, card.w, card.h)
        self.cga, self.names = card.name == "cga", {}
        self.at()

    def at(self, x=0, line=0, z=1.0, rot=0.0, flip=False):
        self.o = (x, line * A, z, rad(rot), -1 if flip else 1)
        return self

    def back(self, sh):
        """A shape's box as the card's pixels."""
        x, y, z, a, f = self.o
        q = [(x + z * (f * u * cos(a) - v * sin(a)), y + z * (f * u * sin(a) + v * cos(a))) for u in (sh.box[0], sh.box[2]) for v in (sh.box[1], sh.box[3])]
        c = self.c
        return (max(self.cl[0], int((min(p[0] for p in q) - 1) * c.sx) - 1), max(self.cl[1], int((min(p[1] for p in q) / A - 1) * c.sy) - 1),
                min(self.cl[2], int((max(p[0] for p in q) + 2) * c.sx) + 1), min(self.cl[3], int((max(p[1] for p in q) / A + 2) * c.sy) + 1))

    def grid(self, wn, ss=1):
        X = (wn[0] + (np.arange((wn[2] - wn[0]) * ss) + 0.5) / ss) / self.c.sx
        Y = (wn[1] + (np.arange((wn[3] - wn[1]) * ss) + 0.5) / ss) / self.c.sy * A
        return self.local(*np.meshgrid(X, Y))

    def local(self, X, Y):
        """True places as the figure's own, from its origin."""
        x, y, z, a, f = self.o
        dx, dy = (X - x) / z, (Y - y) / z
        return f * (dx * cos(a) + dy * sin(a)), -dx * sin(a) + dy * cos(a)

    def mask(self, sh):
        """(window, which of its pixels are more than half in the shape)"""
        wn = self.back(sh)
        if wn[2] <= wn[0] or wn[3] <= wn[1]:
            return None, None
        X, Y = self.grid(wn)
        d = sh.f(X, Y)
        m = d < 0
        near = np.abs(d) * self.o[2] < 0.95                # only a pixel an edge runs through is looked at in parts
        j, i = np.nonzero(near)
        if len(j):
            ss, c = self.c.ss, self.c
            u = (np.arange(ss) + 0.5) / ss
            U_, V_ = np.meshgrid(u, u)
            wx = (wn[0] + i[:, None] + U_.reshape(1, -1)) / c.sx
            wy = (wn[1] + j[:, None] + V_.reshape(1, -1)) / c.sy * A
            m[j, i] = (sh.f(*self.local(wx, wy)) < 0).mean(1) >= 0.5
        return wn, m

    def put(self, sh, cga, herc, line=0.0, lc=0, lh=0, name=None, clip=None):
        """A shape, filled. line: how thick an edge lies round it, of colour lc or lh. clip: only on what was put with that name."""
        spec = cga if self.cga else herc
        if line:
            self.put(sh.grow(line), lc, lh, clip=clip)
        wn, m = self.mask(sh)
        if name:
            self.names[name] = np.zeros((self.c.h, self.c.w), bool)
        if wn is None:
            return self
        if clip:
            m = m & self.names[clip][wn[1]:wn[3], wn[0]:wn[2]]
        if name:
            self.names[name][wn[1]:wn[3], wn[0]:wn[2]] = m
        if spec is None:
            return self
        ys, xs = np.mgrid[wn[1]:wn[3], wn[0]:wn[2]]
        X, Y = self.grid(wn)
        self.buf[wn[1]:wn[3], wn[0]:wn[2]][m] = fill(self.c, spec, xs, ys, X, Y)[m]
        return self

    def bits(self, x, line, rows, cga, herc=None, mirror=False):
        """Pixels by hand, for what is too small for a shape: rows of characters, one world pixel each, the first at the world's (x, line).
        cga and herc: {character: fill}. A Hercules has each twice across and its lines by the scale; herc may be (rows, key) of its own dots."""
        x, line = int(round(x)), int(round(line))
        if not self.cga and isinstance(herc, tuple):
            rows, key = herc
            self._bits(2 * x, self.c.line(line), rows, key, mirror)
        elif not self.cga:
            n = int(round(len(rows) * HY))
            big = ["".join(c * 2 for c in rows[min(len(rows) - 1, int((k + 0.5) / HY))]) for k in range(n)]
            self._bits(2 * x, self.c.line(line), big, herc if herc is not None else cga, mirror)
        else:
            self._bits(x, line, rows, cga, mirror)
        return self

    def _bits(self, x, y, rows, key, mirror):
        w = max(map(len, rows))
        for j, r in enumerate(rows):
            r = r.ljust(w, ".")
            for i, ch in enumerate(r[::-1] if mirror else r):
                X, Y = x + i, y + j
                if ch in key and key[ch] is not None and self.cl[0] <= X < self.cl[2] and self.cl[1] <= Y < self.cl[3]:
                    self.buf[Y, X] = fill(self.c, key[ch], np.array([X]), np.array([Y]), np.array([0.0]), np.array([0.0]))[0]

    def text(self, x, line, s, cga, herc, font=None, sc=1, centre=False, back=None):
        """Lettering, small capitals 3 x 5 or F5's 5 x 7. back: (cga, herc) of a line all round it."""
        rows = [".".join(font_(font)[ch][j] for ch in s) for j in range(len(font_(font)["A"]))]
        rows = ["".join(c * sc for c in r) for r in rows for _ in range(sc)]
        if centre:
            x -= len(rows[0]) / 2
        x = int(round(x))
        if back is not None:
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                self.bits(x + dx, line + dy, rows, {"#": back[0]}, {"#": back[1]})
        return self.bits(x, line, rows, {"#": cga}, {"#": herc})


_F = {}


def font_(name):
    if name not in _F:
        sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
        import surfkit
        f = surfkit.E.F5 if name == "big" else surfkit.E.F3
        _F[name] = {k: ["".join("#" if c in "#1X" else "." for c in r) for r in v.split("/")] for k, v in f.items()}
        w = len(next(iter(_F[name].values()))[0])
        _F[name][" "] = ["." * w] * len(_F[name]["A"])
    return _F[name]
