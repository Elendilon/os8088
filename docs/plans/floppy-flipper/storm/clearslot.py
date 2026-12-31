#!/usr/bin/env python3
"""CLEAR SLOT (../../FLOPPY-FLIPPER-SUPERCELL.md, section 5): the storm as a roto-target. A LAYOUT AND COMPOSITION DRAFT: the art was
stopped half way, when the owner asked for a photographic look. What is worth keeping is the places, and the wheel's stations.

THE STATIONS are one palette STATE of eight, so a knock redraws nothing: eight places x four colours (field, heart, a pair, the
rest of the ring); every station's sign is made of those same pieces. In the rain the same run steps by itself: a wet wheel.

    python3 clearslot.py [OUT]        out/clearslot.json, .png, -story.png, -whole.png, -thumb.png
"""
import math
import os
import sys

import stormkit as W
import numpy as np

S, K, E, C, TAU = W.S, W.K, W.E, W.C, W.TAU
HERE = os.path.dirname(os.path.abspath(__file__))

COMMON = [("black", [(0, 0, 0)]),
          ("ink", [(30, 26, 40)]),
          ("wall", [(46, 50, 64), (108, 116, 130), (164, 172, 180), (212, 218, 216), (240, 242, 234), (255, 255, 252)]),
          ("maple", [(116, 78, 44), (164, 120, 70), (204, 166, 108), (228, 200, 146), (244, 224, 178), (252, 240, 208)]),
          ("blue", [(28, 44, 84), (48, 84, 134), (84, 132, 170), (126, 174, 196), (164, 204, 212), (200, 226, 224)]),
          ("red", [(84, 20, 26), (146, 36, 34), (200, 62, 44), (232, 112, 78)]),
          ("gold", [(138, 82, 20), (198, 134, 30), (240, 186, 52), (255, 226, 124)]),
          ("teal", [(16, 58, 62), (32, 100, 98), (84, 152, 132), (156, 200, 164)]),
          ("wood", [(44, 22, 18), (80, 42, 26), (122, 70, 38), (166, 104, 56), (206, 148, 90)])]
TOP = [("sky", [(108, 186, 214), (150, 214, 228)])]
LOW = [("dial", [(236, 226, 196), (255, 250, 230)])]
FLOOR = [(244, 224, 178), (200, 226, 224), (164, 204, 212)]            # maple, and the two printed blues: what rain and bolts carry

CX, CY, RW = 152, 300, 94                                              # the wheel
ORB, RS, VAULT = 77, 13.0, 25                                          # its stations' circle, a station's radius, the hole in the middle
FAIR = [(24, 28, 62), (44, 62, 110), (78, 108, 154), (132, 166, 194), (204, 224, 226), (255, 254, 244)]
NIGHT = [(6, 8, 26), (20, 26, 60), (44, 52, 100), (84, 92, 150), (150, 160, 206), (230, 232, 246)]
WET = [(18, 30, 44), (36, 58, 78), (66, 94, 114), (106, 136, 152), (164, 188, 194), (224, 234, 232)]
DUSK = [(40, 20, 52), (82, 44, 86), (138, 76, 104), (204, 122, 106), (246, 184, 126), (255, 236, 186)]

STATIONS = ["sun", "50", "cloud", "100", "slot", "200", "hail", "special"]
#            field            heart            pair             the rest of the ring
LOOK = {"sun": ((92, 176, 214), (255, 150, 44), (255, 216, 64), (255, 216, 64)),
        "50": ((240, 190, 60), (30, 26, 40), (240, 190, 60), (240, 190, 60)),            # one pip, two, three
        "cloud": ((62, 104, 152), (255, 255, 250), (255, 255, 250), (255, 255, 250)),
        "100": ((120, 186, 150), (120, 186, 150), (30, 26, 40), (120, 186, 150)),
        "slot": ((255, 246, 176),) * 4,
        "200": ((240, 138, 84), (30, 26, 40), (30, 26, 40), (240, 138, 84)),
        "hail": ((26, 34, 78), (26, 34, 78), (214, 240, 255), (214, 240, 255)),
        "special": ((206, 48, 42), (255, 214, 70), (255, 240, 214), (255, 240, 214))}


def rgb(name, i):
    return E.R[name][i]


def disc(r):
    return lambda x, y: np.hypot(x, y) - r


def arrow(r, deg=-90):
    a = math.radians(deg)
    return lambda x, y: E.sd_poly(x * math.cos(a) + y * math.sin(a), -x * math.sin(a) + y * math.cos(a),
                                  [(r * 1.3, 0), (-r * 0.1, r), (-r * 0.1, r * 0.45), (-r * 1.1, r * 0.45), (-r * 1.1, -r * 0.45), (-r * 0.1, -r * 0.45), (-r * 0.1, -r)])


class Slot(W.Storm):
    TEX = [0.0, 0.10, 0.50, 1.0, 0.86, 0.40, 0.08, 0.20, 0.74, 0.62, 0.16, 0.02]

    def cell_frames(self, stops, n=12, nl=4, frames=None, amp=0.62, **k):
        return super().cell_frames(stops, n, nl, frames or n, amp, **k)

    @staticmethod
    def rain_frames(tones, n=5, colour=None, bright=0.8, heavy=False):
        """Rain that is darker than a pale floor and paler than a dark one."""
        out = []
        for f in range(n):
            row = []
            for c in tones:
                ink = (34, 78, 140) if c[0] * 0.3 + c[1] * 0.59 + c[2] * 0.11 > 105 else (196, 222, 246)
                for k in range(n):
                    b = (bright, bright * 0.35)[(f - k) % n] if (f - k) % n < 2 else 0
                    row.append(tuple(K.lerp(c, ink, b)))
            out.append(row)
        return out

    def flat(self, sl, d, fill, line=1.0, cover=False, wall=False):
        self.paint(sl, E.aa(d - line), rgb("ink", 0), cover=cover, wall=wall)
        self.paint(sl, E.aa(d), fill, cover=cover, wall=wall)

    def small(self, x, y, s, c=None, font=None, cover=False):
        m = E.text_mask(s, font or E.F3)
        self.stamp(int(round(x - m.shape[1] / 2)), int(round(y - m.shape[0] / 2)), m, rgb("ink", 0) if c is None else c, cover=cover)

    def bulbs(self, name, hues, pattern=None, on=(), off=0.42, ms=180):
        """n lenses of one colour each: on a pale table a lamp needs no glow, only a ring of ink."""
        n = len(hues)
        pattern = pattern or [[1.0 if k in on else 0.0 for k in range(n)]]
        dim = [tuple(K.lerp(tuple(v * off for v in c), (70, 60, 70), 0.3)) for c in hues]
        i = self.run(name, n, [[tuple(K.lerp(dim[k], hues[k], p[k])) for k in range(n)] for p in pattern], ms, "lamp")
        return lambda k: i + k % n

    def lens(self, c, k, d, r=8, word=None, font=None):
        for g, sl in (("m", E.bwin([c], r * 1.5 + 6)), ("w", E.bwin([c], r * 1.5 + 6, "w"))):
            XX, YY = (E.XM, E.YM) if g == "m" else (E.XW, E.YW)
            q = d(XX[sl] - c[0], YY[sl] - c[1] * E.ASPECT)
            if g == "m":
                self.paint(sl, E.aa(q - 3.0), rgb("ink", 0))
                self.paint(sl, E.aa(q - 2.1), rgb("maple", 5))
                self.paint(sl, E.aa(q - 0.9), rgb("ink", 0))
            else:
                self.label(sl, q < 0, k)
        if word:
            m = E.text_mask(word, font or E.F5)
            x0, y0 = int(round(c[0] - m.shape[1] / 2)), int(round(c[1] - m.shape[0] / 2))
            self.lab[y0:y0 + m.shape[0], x0:x0 + m.shape[1]][m] = 0
            self.stamp(x0, y0, m, rgb("ink", 0))


# ------------------------------------------------------------------------------------------------------------- the floor --
def floor(t):
    """Maple, and a sunburst twisted by the storm: every ray of it runs out of the wheel. Three flat tones, so rain has a ground."""
    x, y = E.XM - CX, E.YM - CY * E.ASPECT
    q, th = np.hypot(x, y), np.arctan2(y, x)
    t.rgb[:] = rgb("maple", 4)
    t.rgb[S.fnoise(E.XM * 3.0, E.YM * 0.10, 6, 3) > 0.66] = rgb("maple", 3)
    u = th / TAU * 8 - 1.15 * np.log(np.maximum(q, 20) / RW) + 0.25
    f = u - np.floor(u)
    wid = TAU / 8 * q / math.hypot(1, 1.15 * TAU / 8)
    d = (np.abs(f - 0.25) - 0.25) * wid
    t.paint(E.FULL, E.aa(d - 0.9), rgb("wall", 5))
    t.paint(E.FULL, E.aa(d + 0.6), rgb("blue", 5))
    t.paint(E.FULL, E.aa((np.abs(f - 0.36) - 0.10) * wid), rgb("blue", 4))


def frame(t):
    for a, b in ((0, 13.5), (307.5, 320)):
        sl = E.mwin(a, 0, b, 640)
        x, y = E.XM[sl], E.YM[sl]
        t.paint(sl, np.ones(x.shape), E.rc("wood", 0.42 + 0.55 * (S.fnoise(x * 3.4, y * 0.12, 7, 9) - 0.5) + 0.16 * np.sin((x - a) / 13 * math.pi)), cover=True, wall=True)
    sl = E.mwin(290, 124, 305, 640)
    t.paint(sl, np.ones(E.XM[sl].shape), E.rc("maple", 0.42 + 0.40 * (S.fnoise(E.XM[sl] * 3, E.YM[sl] * 0.1, 6, 4) - 0.5)))
    t.rail([(15, 588), (15, 112), (52, 62), (252, 62), (306, 112), (306, 640)], 2.0, smooth=46)
    t.rail([(288, 640), (288, 134)], 2.0)
    t.coil((297, 600), (297, 636), 5.0, 8)


def bezel(t, x, y):
    sl = E.mwin(x - 8, y - 8, x + 136, y + 56)
    d = E.sd_box(E.XM[sl], E.YM[sl], x - 3, (y - 3) * 1.2, x + 131, (y + 51) * 1.2) - 1.5
    t.paint(sl, E.aa(d - 1), rgb("ink", 0), cover=True)
    t.paint(sl, E.aa(d), C.shade(d, 2.0, "gold", 0.62), cover=True)


def top(t):
    sl = E.mwin(13, 0, 308, 57)
    x, y = E.XM[sl], E.YM[sl]
    t.paint(sl, np.ones(x.shape), rgb("sky", 0), cover=True)
    for cx in (50, 254):
        a, r = np.arctan2(y - 34, x - cx), np.hypot(x - cx, y - 34)
        t.paint(sl, E.aa((np.abs((a * 12 / TAU) % 1 - 0.5) - 0.25) * TAU / 12 * r) * (np.abs(x - cx) < 38), rgb("sky", 1), cover=True)
        t.flat(sl, r - 15, rgb("gold", 2) if cx < 99 else rgb("wall", 5), cover=True)
    t.paint(sl, E.aa(55 * 1.2 - y), rgb("ink", 0), cover=True)
    L = t.bulbs("storm", [(255, 84, 60), (255, 196, 50), (120, 214, 236), (255, 196, 50), (255, 84, 60)],
                [[1 if (k == f or k < 2) else 0 for k in range(5)] for f in range(5)], ms=260)
    for k in range(5):
        t.lens((80 + 36 * k, 100), L(k), disc(8.2), 8.2, "STORM"[k])
    for k in range(6):
        t.rail([(62 + 36 * k, 89), (62 + 36 * k, 112)], 3.0)
    fr = []
    for p in ([1, .25, .25], [1, .25, .25], [.25, .25, 1], [.25, .25, 1], [.25, 1, .25], [.25, 1, .25]):
        fr.append([K.lerp(a, b, v) for v in p for a, b in (((168, 46, 40), (255, 96, 60)), ((226, 204, 164), (255, 252, 226)), ((150, 164, 170), (255, 214, 80)))])
    i = t.run("bumpers", 9, fr, 150, "lamp")
    for k, c in enumerate(((98, 150), (206, 150), (152, 180))):       # umbrellas, from above
        r = 17.0
        sl = E.bwin([c], r + 10)
        x, y = E.XM[sl] - c[0], E.YM[sl] - c[1] * E.ASPECT
        t.paint(sl, 0.5 * np.clip(0.5 - (np.hypot(x - 3.5, y - 5) - r) / 4, 0, 1), rgb("blue", 0) * 0.6)
        q = np.hypot(x, y)
        t.flat(sl, q - r, C.shade(q - r, 2.0, "wall", 0.82), cover=True, wall=True)
        t.paint(sl, E.aa(q - r * 0.86), rgb("ink", 0), cover=True)
        ws = E.bwin([c], r + 10, "w")
        x, y = E.XW[ws] - c[0], E.YW[ws] - c[1] * E.ASPECT
        q, th = np.hypot(x, y), np.arctan2(y, x) + 0.2
        t.label(ws, (q < r * 0.8) & (q > 2.6), i + 3 * k + np.floor(th * 8 / TAU).astype(int) % 2)
        t.label(ws, (q > r * 0.88) & (q < r * 0.99), i + 3 * k + 2)
    # spinners in the mouths of the side lanes: a plate that turns over, eight steps
    for a, b in ((17, 53), (251, 287)):
        t.rail([(a, 190), (b, 190)], 0.7)
        t.post((53 if a < 99 else 251, 190), 3.6, "red")
        m = (a + b) / 2

        def plate(XX, YY, f, m=m):
            h = 9.5 * abs(math.cos(math.pi * f / 8)) + 0.8
            d = E.sd_box(XX, YY, m - 11, 190 * 1.2 - h, m + 11, 190 * 1.2 + h)
            c = np.where((np.abs(XX - m) < 4)[..., None], rgb("red", 2), rgb("wall", 5) if f < 4 else rgb("gold", 2))
            return np.where((d > -1)[..., None], rgb("ink", 0), c), E.aa(d - 0.4)
        t.animate("spinners", E.mwin(m - 14, 180, m + 14, 200), plate, 8, 8, 70, over=True)


# ------------------------------------------------------------------------------------------------------------- the wheel --
def place(p):
    """Where place p is: 0 faces you, and on clockwise."""
    a = math.radians(90 + 45 * p)
    return a, ORB * math.cos(a), ORB * math.sin(a)


def station_frames(first=4, f=lambda c: c):
    """Eight states: a knock on the left carries every station one place clockwise. State 0 has the slot facing you."""
    return [[tuple(f(c)) for p in range(8) for c in LOOK[STATIONS[(first + p - s) % 8]]] for s in range(8)]


def symbol(x, y):
    """0 field, 1 heart, 2 the pair, 3 the rest of the ring."""
    z = np.zeros(x.shape, int)
    for k in range(8):
        a = TAU * k / 8
        z[np.hypot(x - 7.6 * math.cos(a), y - 7.6 * math.sin(a)) < 2.75] = 2 if k in (0, 4) else 3
    z[np.hypot(x, y) < 3.6] = 1
    return z


def wheel(t):
    sl = E.bwin([(CX, CY)], RW + 14)
    x, y = E.XM[sl] - CX, E.YM[sl] - CY * E.ASPECT
    q = np.hypot(x, y)
    t.paint(sl, 0.55 * np.clip(0.5 - (np.hypot(x - 5, y - 7) - RW) / 4, 0, 1), rgb("blue", 0) * 0.7)
    t.flat(sl, q - RW, C.shade(q - RW, 2.4, "red", 0.62), wall=True)
    t.paint(sl, E.aa(q - RW + 5.0), rgb("ink", 0))
    t.paint(sl, E.aa(q - RW + 6.0), C.shade(q - RW + 6, 1.4, "wall", 0.8))
    t.paint(sl, E.aa(q - RW + 9.0), rgb("ink", 0))
    ws = E.bwin([(CX, CY)], RW + 6, "w")
    x, y = E.XW[ws] - CX, E.YW[ws] - CY * E.ASPECT
    q, th = np.hypot(x, y), np.arctan2(y, x)
    i = t.run("stations", 32, station_frames(), 1300, "state")
    line = np.zeros(x.shape, bool)
    for p in range(8):                                                # a drop with its point at the vault, open at the rim
        a, px, py = place(p)
        r_, s_ = x * math.cos(a) + y * math.sin(a), np.abs(-x * math.sin(a) + y * math.cos(a))
        tail = np.clip((r_ - VAULT) / (ORB - VAULT), 0, 1)
        d = np.minimum(np.hypot(r_ - ORB, s_) - RS, np.maximum(s_ - RS * tail ** 1.6 * 0.9 - 0.6, np.maximum(VAULT - r_, r_ - ORB)))
        d = np.minimum(d, np.maximum(s_ - RS, np.maximum(ORB - r_, q - RW)))
        line |= d < 1.2
        t.label(ws, d < 0, i + p * 4 + symbol(x - px, y - py))
    k = np.clip((q - VAULT) / (RW - 9 - VAULT), 0, 0.999) * 4         # the cloud: terraces going down to the vault
    lit = 0.5 + 0.5 * np.cos(th + 2.2)
    lv = np.interp(k - np.floor(k), [0, 0.16, 0.5, 0.80, 1.0], [0.05, 0.26, 0.52, 0.95, 0.72]) * (0.55 + 0.5 * lit) * (0.62 + 0.42 * q / RW)
    ph = th / TAU * 3 - 1.5 * np.log(np.maximum(q, 8) / RW) + 0.10 * np.floor(k)
    ring = (np.abs((k + 0.5) % 1 - 0.5) * (RW - 9 - VAULT) / 4 < 0.6) & (q < RW - 10)
    t.stamp(ws[1].start, ws[0].start, line | ring, rgb("ink", 0))
    t.stamp(ws[1].start, ws[0].start, q < VAULT - 0.5, rgb("blue", 0) * 0.62)
    t._cell("cell", ws, (q < RW - 9.6) & ~line & ~ring & (q > VAULT + 0.5), ph, lv, FAIR, 10, 3, 110, 1)
    t.layer("rain", runs={"stations": (station_frames(), 520)})       # a wet wheel does not stop

    def again(f, _):
        g = lambda c: K.lerp(f(c), c, 0.6)                             # noqa: E731
        return (station_frames(f=g), 1300), "rain", (station_frames(f=g), 520)
    t.remade["stations"] = again


def middle(t):
    L = t.bulbs("bank", [(255, 92, 60), (255, 200, 56), (110, 206, 236), (150, 220, 130)], [[1, 1, 0, 0]] * 3 + [[1, 1, 1, 0]] * 3, ms=400)
    for sx in (0, 1):
        for k in range(4):
            y0, x0 = 258 + 26 * k, 19 if not sx else 284
            sl = E.bwin([(x0, y0)], 16)
            t.flat(sl, E.sd_box(E.XM[sl], E.YM[sl], x0 - 2.5, (y0 - 9) * 1.2, x0 + 2.5, (y0 + 9) * 1.2) - 0.6, rgb("wall", 5), cover=True, wall=True)
            t.lens((33 if not sx else 271, y0), L(k), disc(4.6), 4.6, "1234"[k], E.F3)
    A = t.bulbs("aim", [(255, 92, 60), (255, 226, 90), (120, 200, 240)], [[1, 0, 1], [0, 1, 0], [0, 1, 0]], ms=260)
    t.lens((104, 402), A(0), arrow(7, -120), 7)
    t.lens((152, 402), A(1), arrow(8), 8)
    t.lens((200, 402), A(0), arrow(7, -60), 7)
    for x in (34, 270):                                               # the holes that set the wheel back
        sl = E.bwin([(x, 408)], 18)
        q = np.hypot(E.XM[sl] - x, E.YM[sl] - 408 * 1.2)
        t.flat(sl, q - 12, C.shade(q - 12, 2, "wall", 0.8))
        t.paint(sl, E.aa(q - 9.5), rgb("ink", 0) * 0.4)


# -------------------------------------------------------------------------------------------------------------- the foot --
def foot(t):
    B = (152, 527)                                                    # eight stations won, round a barometer
    hues = [LOOK[s][0] if s != "slot" else (255, 240, 150) for s in STATIONS]
    L = t.bulbs("front", hues, [[1 if (k in (0, 1, 3, 4) or k == f) else 0 for k in range(8)] for f in range(8)], ms=300)
    for k in range(8):
        a = math.radians(90 + 45 * k)
        t.lens((B[0] + 42 * math.cos(a), B[1] + 33 * math.sin(a)), L(k), disc(6.6), 6.6, dict(sun="S", cloud="C", slot="IN", hail="H", special="X").get(STATIONS[k], STATIONS[k]), E.F3)
    sl = E.bwin([B], 30)
    x, y = E.XM[sl] - B[0], E.YM[sl] - B[1] * E.ASPECT
    q = np.hypot(x, y)
    t.flat(sl, q - 26, C.shade(q - 26, 2.4, "gold", 0.62))
    t.flat(sl, q - 22, rgb("dial", 1))
    for s, a in (("FAIR", -150), ("CHNG", -110), ("RAIN", -70), ("STRM", -30)):
        t.small(B[0] + 14 * math.cos(math.radians(a)), B[1] + 14 / 1.2 * math.sin(math.radians(a)), s[0])

    def needle(XX, YY, f):
        a = math.radians((-150, -110, -70, -30)[f])
        d = E.sd_seg(XX, YY, (B[0], B[1] * 1.2), (B[0] + 19 * math.cos(a), B[1] * 1.2 + 19 * math.sin(a))) - 0.9
        return rgb("red", 1), E.aa(d)
    t.animate("needle", E.bwin([B], 22), needle, 4, 6, 1500, "state")
    q = t.bulbs("lanes", [(255, 200, 56), (255, 92, 60), (120, 214, 236)], [[1, 0, 1], [1, 0, 0]], ms=500)
    for sx in (0, 1):
        m = (lambda x: 304 - x) if sx else (lambda x: x)
        t.rail([(m(45), 484), (m(45), 540), (m(98), 566)], 2.0, smooth=9)
        t.sling([(m(70), 486), (m(94), 540), (m(70), 526)], None, "teal", "red")
        t.lens((m(30), 510), q(1), disc(5.5), 5.5)
        t.lens((m(57), 500), q(0), disc(5.5), 5.5)
        p = [(m(14), 590), (m(122), 618), (m(122), 641), (m(14), 641)]
        sl = E.bwin(p, 6)
        d = E.sd_poly(E.XM[sl], E.YM[sl], [E.T(v) for v in p])
        t.paint(sl, E.aa(d - 1), rgb("ink", 0), cover=True, wall=True)
        t.paint(sl, E.aa(d), rgb("teal", 1), cover=True, wall=True)
        x0, x1 = sorted((m(24), m(100)))
        t.flat(sl, E.sd_box(E.XM[sl], E.YM[sl], x0, 615 * 1.2, x1, 637 * 1.2), rgb("dial", 1), cover=True)
        for k, s in enumerate((("LEFT OF THE WHEEL", "TURNS IT RIGHT", "RIGHT TURNS LEFT"), ("SLOT FACING YOU", "SHOOT IT. THEN", "FLIP TO GET OUT"))[sx]):
            t.small((x0 + x1) / 2, 619.5 + 7 * k, s, cover=True)
    t.lens((152, 584), q(2), disc(6), 6)
    t.flippers = [dict(key="left", piv=(106, 572), len=38, rest=26, up=-28, r0=6.4, r1=4.0, rubber="red", ramp="wall"),
                  dict(key="right", piv=(198, 572), len=38, rest=154, up=208, r0=6.4, r1=4.0, rubber="red", ramp="wall")]


def reels(s, word=""):
    """A row of score reels: black figures on cream drums."""
    d = K.dots()
    d[1:17] = (np.abs(np.arange(16) - 7.5)[:, None] / 7.5) ** 4 * 5
    for k, ch in enumerate("%6s" % s):
        d[1:17, k * 10 + 2 + 9] = 11
        m = E.scale_mask(E.text_mask(ch, E.F5), 1, 2)
        d[2:16, k * 10 + 4:k * 10 + 4 + m.shape[1]][m] = 15
    return K.dot_text(d, 32, 18, word, 13, centre=True) if word else d


def build():
    t = Slot("clearslot", COMMON, TOP, LOW, led=[(250, 240, 214), (26, 22, 30)])
    t.title = "CLEAR SLOT"
    t.steel(((206, 220, 232), (84, 104, 138), (255, 255, 255), (34, 38, 60)))
    t.thunder(gain=0.3)                                                # a pale table goes white at the kit's 0.8
    floor(t)
    for z, fn in (("top", top), (None, middle), ("low", foot), (None, wheel)):
        t.zone = z
        fn(t)
    t.zone = None
    frame(t)
    bezel(t, 88, 4)
    bezel(t, 88, 428)
    t.flush_walls()
    t.compile()
    t.display(88, 4, [reels("12640"), reels("12650"), reels("12750")], 500)
    t.display(88, 428, [reels(a, b) for a, b in (("50", "NOW SHOWING"), ("SLOT", "SHOOT IT"), ("INSIDE", "WAIT FOR IT"), ("WET", "IT WILL NOT STOP"), ("SEVERE", "SLOT PAYS ALL"))])
    dry = np.ones((640, 320), bool)                                   # rain keeps to the playfield
    dry[:62], dry[:, :16], dry[:, 288:] = False, False, False
    t.rain("rain", E.wwin(0, 0, 320, 640), dry, tones=FLOOR, n=4, lanes=150, step=8.0, tol=30)
    for k, (a, b, seed) in enumerate((((84, 356), (60, 482), 4), ((220, 356), (244, 482), 9), ((222, 244), (246, 194), 6))):
        t.bolt("bolt%d" % k, a, b, k, seed, tones=[FLOOR[0], FLOOR[1]], tol=60, nseg=1, branches=3, colour=(250, 176, 0), glow=(44, 40, 110))
    t.scene("fair", "Fair", "")
    lum = lambda c: c[0] * 0.3 + c[1] * 0.59 + c[2] * 0.11            # noqa: E731
    for k, (sid, lab, fn, st) in enumerate((
            ("change", "Change", lambda c: tuple(np.array(c) * (1.0, 0.80, 0.66) + (4, 0, 14)), DUSK),
            ("rainy", "Rain", lambda c: K.lerp(tuple(np.array(c) * (0.60, 0.72, 0.80)), (lum(c) * 0.55, lum(c) * 0.68, lum(c) * 0.74), 0.4), WET),
            ("stormy", "Stormy", lambda c: K.lerp(tuple(np.array(c) * (0.30, 0.32, 0.54)), (lum(c) * 0.26, lum(c) * 0.28, lum(c) * 0.52), 0.5), NIGHT))):
        f = t.runs["needle"]["frames"][k + 1]
        t.mood(sid, lab, "", fn, st, runs={"needle": ([f], 1000)})
    sf = station_frames()
    t.event("knock", "Hit it on the left", {"stations": ([sf[0]] * 5 + [sf[1]] * 13, 100)})
    t.event("front", "A front: all eight", {"front": ([[(255, 250, 210) if (k + f) % 4 < 2 else (150, 40, 40) for k in range(8)] for f in range(16)], 90),
                                            "stations": ([sf[f % 8] for f in range(16)], 90)})
    slot = dict(hold=dict(stations=0, needle=0))
    t.panel("The storm is a wheel", "Eight stations round a turning storm. Whatever faces you is what you can hit.", 200, ball=[(152, 412)], led=0, hold=dict(stations=5, needle=0))
    t.panel("Knock it round", "Hit it on the left and it turns clockwise, one station. On the right it goes the other way.", 200, event="knock", sec=0.75, led=0,
            ball=[(112, 398, 0), (82, 372, 0.5), (56, 398, 0.9), (50, 425, 1.2), (50, 425, 2.5)], trail=3, hold=dict(needle=0))
    t.panel("In at the slot", "Bring the bright gap round to face you, and shoot. The ball goes inside the storm.", 230, sec=0.35, led=1,
            ball=[(152, 428, 0), (152, 300, 0.45), (152, 300, 1.4)], trail=3, up=("left",), **slot)
    t.panel("Wait for it", "Inside, a flipper sends the ball out of the slot, whichever way it points by then. This way is up.", 150, sec=0.5, led=2,
            ball=[(152, 300, 0), (146, 298, 0.3), (156, 302, 0.6), (152, 300, 0.9)], hold=dict(stations=4, needle=0))
    t.panel("Wet wheel", "Rain: a knock no longer turns it one station. It goes on round until something meets it.", 200, "rainy", sec=0.7, led=3,
            ball=[(210, 410, 0), (226, 372, 0.4), (250, 402, 0.8), (254, 425, 1.0)], trail=2, layers=("rain",))
    t.panel("Severe", "Rain and lightning together: only the slot pays, and the way out may be the drain.", 230, "stormy", sec=4.48, led=4,
            ball=[(152, 300, 0), (152, 420, 0.62), (152, 440, 0.8)], trail=3, layers=("rain", "lightning"))
    for n, y in (("LANES", 0), ("WHEEL", 200), ("BELOW IT", 320), ("FLIPPERS", 440)):
        t.view(n, y)
    t.ball([(297, 600, 0), (297, 120, 1.0), (270, 82, 1.3), (188, 78, 1.8), (170, 108, 2.1), (172, 160, 2.6), (124, 158, 2.9), (66, 200, 3.4), (40, 240, 3.8),
            (40, 372, 4.6), (60, 440, 5.0), (58, 536, 5.6), (122, 568, 6.0), (152, 392, 6.4), (152, 300, 6.7), (152, 300, 8.2), (152, 226, 8.5), (134, 128, 9.0),
            (116, 84, 9.5), (250, 100, 10.2), (240, 160, 10.6), (258, 240, 11.2), (256, 400, 12.2), (246, 536, 13.0), (182, 568, 13.4), (152, 640, 14.2)])
    return t


def whole(t, idx, path, sec=0.62, sx=2):
    """Weather off; rain; lightning at a stroke; both."""
    from PIL import Image
    ims, keep = [], t.on
    for on in ((), ("rain",), ("lightning",), ("rain", "lightning")):
        t.on = on
        ims.append(t.picture(t.with_flippers(idx), sec, sx=sx))
    t.on = keep
    o = Image.new("RGB", (sum(i.width + 8 for i in ims) - 8, ims[0].height), (60, 60, 60))
    for k, i in enumerate(ims):
        o.paste(i, (k * (i.width + 8), 0))
    o.save(path)


if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "out")
    t = build()
    idx = t.save(out)
    t.storyboard(idx, os.path.join(out, "clearslot-story.png"))
    whole(t, idx, os.path.join(out, "clearslot-whole.png"))
