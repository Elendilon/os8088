#!/usr/bin/env python3
"""HIGH WATER (a SUPERCELL design, a PLANNING file): LAYOUT AND WATER ONLY. The art here is a rough: painting stopped when the
owner asked for a photographic look. python3 highwater.py writes out/highwater*.png and out/highwater.json.

THE WATER. The street is lines 446-639. After all else is painted each of its floor pixels gets a number by its LEVEL (eight bands) and
by which of three tones it is, or a glint, or the line along the band's top. Dry, a number has the floor's colour; wet, that floor under green water. 40 colours. Rain on the
street has colours of its own, since the floor under a streak is wet when its neighbours are. Hardware stands out of the water.
"""
import math
import os
import sys

os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
import numpy as np  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import stormkit as W  # noqa: E402

S, K, E, TAU = W.S, W.K, W.E, W.TAU
A_, rc = 1.2, E.rc
COMMON = [("black", [(0, 0, 0)]),
          ("wall", [(22, 34, 38), (58, 78, 82), (110, 134, 134), (170, 192, 188), (222, 236, 228), (255, 255, 255)]),
          ("sky", [(10, 28, 34), (18, 48, 54), (32, 76, 76), (58, 110, 98), (104, 150, 116), (168, 196, 134), (234, 238, 180)]),
          ("hill", [(14, 40, 30), (28, 72, 40), (66, 112, 46), (128, 160, 62)]),
          ("brick", [(44, 16, 18), (86, 32, 28), (134, 54, 38), (182, 88, 54), (226, 140, 90)]),
          ("brass", [(54, 30, 12), (112, 66, 20), (176, 114, 34), (230, 176, 68), (255, 234, 152)]),
          ("cream", [(98, 88, 74), (164, 148, 118), (222, 208, 170), (252, 246, 222)]),
          ("red", [(104, 14, 26), (190, 30, 38), (248, 88, 70)]),
          ("slate", [(16, 20, 32), (32, 42, 58), (56, 72, 92), (92, 112, 130)]),
          ("verd", [(10, 58, 62), (22, 106, 102), (66, 164, 146), (156, 222, 196)]),
          ("duck", [(206, 128, 14), (255, 206, 30)])]
TOP = [("roof", [(20, 26, 40), (34, 46, 62), (54, 72, 88), (84, 106, 118), (126, 148, 152)])]
LOW = [("glow", [(96, 44, 18), (190, 104, 32), (250, 184, 76), (255, 242, 186)])]
STORM = [(7, 18, 26), (18, 42, 52), (40, 78, 82), (88, 128, 116), (166, 184, 142), (244, 240, 192)]
INK = (0.02, 0.05, 0.06)

# ---- the layout: x in pixels, y in lines --------------------------------------------------------------------------------
MID, LEFT, RIGHT, LANE = 150.5, 14, 287, 309                          # the walls, and the far side of the plunger lane
PIPE, GAUGE = (15, 39, 92, 372), (262, 285, 92, 326)                  # x0, x1, top, foot
LANES = [97, 133, 169, 205]                                           # R A I N, 36 apart; guides 9 wide between them
UPPER = [(74, 412), (227, 412)]
PIV = [(103, 592), (198, 592)]
INN = (43, 258)                                                       # the inlane rails
SLING = [(73, 504), (99, 556), (73, 541)]
DRAINS = [(66, 476), (235, 476), (122, 540), (179, 540)]
BAGS = [(108.5 + 14 * k, 432 + 6 * ((k - 3) / 3) ** 2) for k in range(7)]
MARKS = [618, 594, 570, 546, 522, 498, 473, 450]                      # the top of each level, the lowest first
KIND = 5
WATER = (18, 96, 96)


def flip(p):
    return (2 * MID - p[0], p[1])


class High(W.Storm):
    def poly(self, pts, c, ink=0.0, cover=False):
        sl = E.bwin(pts, 4 + ink)
        d = E.sd_poly(E.XM[sl], E.YM[sl], [E.T(q) for q in pts])
        if ink:
            self.paint(sl, E.aa(d - ink), INK, cover=cover)
        self.paint(sl, E.aa(d), c, cover=cover)

    def box(self, x0, y0, x1, y1, c, **k):
        self.poly([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], c, **k)

    # -- the water ----------------------------------------------------------------------------------------------------------
    def flood(self):
        sl = E.wwin(0, 440, 320, 640)
        XX, Y = E.XW[sl], E.YW[sl] / A_
        lev = np.full(XX.shape, -1)
        edge = np.zeros(XX.shape, bool)
        for k, m in enumerate(MARKS):                                 # from the foot up, so that a level is what lies under its mark
            y = m + 2.0 * np.sin(XX / 19 + k * 1.7) + 1.2 * np.sin(XX / 7.3 + k * 2.9)
            lev = np.where((Y >= y) & (lev < 0), k, lev)
            edge |= (Y >= y) & (Y < y + 2) & (lev == k)
        px = E.reduce2(self.rgb)[sl] * 255
        ok = (lev >= 0) & (self.cover_w()[sl] < 0.5) & (self.lab[sl] == 0) & (XX > LEFT + 2) & (XX < RIGHT - 2)
        tones = np.array(self.brick, np.float32)
        d = ((px[:, :, None] - tones[None, None]) ** 2).sum(-1)
        ok &= np.sqrt(d.min(-1)) < 34
        kind = d.argmin(-1)
        kind[(S.ripple(XX, Y * A_, 8, 5, 6) > 0.72) & (kind == 1)] = 3
        kind[edge] = 4
        self.dry = [self.brick[0], self.brick[1], self.brick[2], self.brick[1], self.brick[1]]
        i = self.run("water", len(MARKS) * KIND, self.water_frames(0)[0], 1000)
        self.label(sl, ok, i + np.maximum(lev, 0) * KIND + kind)
        self.remade["water"] = lambda f, _: (self.water_frames(0, f), None, None)
        self.floors.append("water")
        # the street's own rain: one tone, four places, an upper half and a lower
        rng = np.random.default_rng(5)
        place = np.full(XX.shape, -1)
        for _ in range(230):
            x, y, off = rng.uniform(0, 340), rng.uniform(0, 190), rng.integers(0, 28)
            for q in range(int(rng.uniform(10, 40))):
                xx, yy = int(x - 0.22 * q), int(y) + q
                if 0 <= xx < 320 and yy < XX.shape[0] and (yy + off) % 7 < 5:
                    place[yy, xx] = (yy + off) // 7 % 4
        j = self.run("rainlow", 8, self.low_rain(0, False)[0], 1000)
        self.label(sl, ok & (place >= 0) & (kind != 4), j + (lev < 4) * 4 + place)
        self.layer("rain", runs={"rainlow": self.low_rain(0, True)})
        self.remade["rainlow"] = lambda f, _: (self.low_rain(0, False, f), "rain", self.low_rain(0, True, f))
        self.floors.append("rainlow")

    def wet(self, c, k, at, how=0.70):
        """The floor's colour c in level k with the water at `at` levels: darker the deeper."""
        g = float(np.clip(at - k, 0, 1))
        deep = float(np.clip((at - k) / 8, 0, 1))
        w = K.lerp([v * 0.75 for v in c], K.lerp(WATER, (8, 44, 56), deep), how)
        return K.lerp(c, w, g)

    def water_row(self, at, u, f=lambda c: c):
        row = []
        for k in range(len(MARKS)):
            for q in range(KIND):
                c = self.wet(self.dry[q], k, at)
                g = float(np.clip(at - k, 0, 1))
                if q == 3:
                    c = K.lerp(c, (120, 210, 186), g * (0.12 + 0.34 * max(0, math.cos(TAU * (u - k / 4)))))
                if q == 4 and 0 < at - k <= 1.001:
                    c = K.lerp(c, (226, 255, 236), 0.70 + 0.28 * math.cos(TAU * u))
                row.append(tuple(f(tuple(c))))
        return row

    def water_frames(self, at, f=lambda c: c, n=8):
        return ([self.water_row(at, k / n, f) for k in range(n)], 120) if at else ([self.water_row(0, 0, f)], 1000)

    def low_rain(self, at, on, f=lambda c: c):
        half = [f(tuple(self.wet(self.brick[1], k, at))) for k in (5, 2)]
        return (self.rain_frames(half, 4), 45) if on else ([[c for c in half for _ in range(4)]], 1000)


def paint(t):
    sl = E.mwin(0, 0, 320, 446)
    XX, Y = E.XM[sl], E.YM[sl] / A_
    v = np.interp(Y, [60, 130, 190, 232, 262, 290], [0.04, 0.14, 0.34, 0.60, 0.84, 1.0]) + 0.18 * (S.fnoise(XX * 0.55, Y * 3, 34, 4) - 0.5)
    t.rgb[sl] = rc("sky", np.round(np.clip(v, 0, 1) * 6) / 6)
    for y0, amp, wave, c in ((286, 5, 26, rc("sky", 0.4)), (304, 6, 33, rc("hill", 0.3)), (330, 5, 41, rc("hill", 0.6))):
        t.paint(sl, E.aa((y0 + amp * np.sin(XX / wave + y0) - Y) * A_), c)
    ys = np.linspace(300, 446, 40)
    f = (ys - 300) / 146
    mid, half = MID + 34 * np.sin(f * 5.2 + 0.5) * (1 - f) ** 0.8, 2 + 70 * f ** 1.7
    t.poly([(m - h, y) for m, h, y in zip(mid, half, ys)] + [(m + h, y) for m, h, y in zip(mid, half, ys)][::-1], rc("verd", 0.3), ink=1)
    # the street: brick in perspective, three tones
    t.brick = [(56, 28, 32), (114, 58, 50), (150, 84, 64)]
    sl = E.mwin(0, 446, 320, 640)
    XX, Y = E.XM[sl], E.YM[sl] / A_
    z, u = 5980.0 / (Y - 330), (XX - MID) / (Y - 330)
    row = np.floor(z)
    col = u * 21 + 0.5 * (row % 2)
    r = S.hash2(np.floor(col), row, 3)
    ix = np.where((z - row < 0.12) | (col - np.floor(col) < 0.09), 0, np.where(r < 0.17, 2, 1))
    t.rgb[sl] = np.array(t.brick, np.float32)[ix] / 255
    # the roof over the lanes, the gutter, its lip, the lane guides
    sl = E.mwin(0, 0, 320, 64)
    XX, Y = E.XM[sl], E.YM[sl] / A_
    row = np.floor(Y / 6)
    t.rgb[sl] = np.where((Y / 6 - row < 0.18)[..., None], rc("roof", 0), rc("roof", 0.25 + 0.4 * S.hash2(np.floor(XX / 9 + 0.5 * (row % 2)), row, 5)))
    t.box(0, 61, 320, 67, rc("cream", 0.7), ink=1.2, cover=True)
    t.box(LEFT, 68, LANE, 88, rc("verd", 0.12))
    lip = [(39, 74)] + [(x - 24, x - 12) for x in LANES] + [(217, 226), (226, RIGHT)]
    for a, b in lip:
        t.rail([(a, 88), (b, 88)], 2.4, "brass")
    for x in [q - 18 for q in LANES] + [LANES[-1] + 18]:
        t.rail([(x, 93), (x, 113)], 4.2)
    for x0, x1 in ((0, 13), (310, 320)):
        t.box(x0, 0, x1, 640, rc("brick", 0.3), cover=True)
    t.box(RIGHT, 90, LANE, 640, rc("slate", 0.2))
    t.rail([(LEFT, 616), (LEFT, 90)], 2.4)
    t.rail([(RIGHT, 640), (RIGHT, 112)], 2.2)
    t.rail([(LANE, 640), (LANE, 96), (LANE - 5, 76), (LANE - 22, 67)], 2.4, smooth=12)
    t.coil((298, 604), (298, 636), 5.5, 8)
    # downpipe, gauge
    sl = E.mwin(12, 90, 42, 376)
    u = (E.XM[sl] - 27) / 12
    d = np.maximum((np.abs(u) - 1) * 12, np.maximum(92 - E.YM[sl] / A_, E.YM[sl] / A_ - PIPE[3]) * A_)
    t.paint(sl, E.aa(d - 0.9), INK, cover=True, wall=True)
    t.paint(sl, E.aa(d), rc("brass", 0.3 + 0.6 * np.clip(1 - np.abs(u + 0.35) / 0.75, 0, 1)), cover=True, wall=True)
    t.box(GAUGE[0], GAUGE[2], GAUGE[1], GAUGE[3], rc("cream", 0.86), ink=1.3, cover=True)
    t.box(GAUGE[0] + 8, 97, GAUGE[1] - 3, 303, rc("slate", 0.1), cover=True)
    # upper flipper guides, shop fronts (solid: a wide one over a narrow one each side), lanes, slings, apron
    t.rail([(LEFT, 386), (66, 407)], 2.2), t.rail([(RIGHT, 386), flip((66, 407))], 2.2)
    for y0, y1, w in ((424, 460, 62), (460, 498, 30)):
        for a, b in ((LEFT, LEFT + w), (RIGHT - w, RIGHT)):
            t.box(a, y0, b, y1, rc("brick", 0.55), ink=1.5, cover=True)
            t.box(a + 4, y0 + 13, b - 4, y1 - 5, rc("glow", 0.7), ink=1, cover=True)
            t.box(a + 2, y0 + 3, b - 2, y0 + 10, rc("cream", 0.8), cover=True)
    for m in (lambda p: p, flip):
        t.rail([m((INN[0], 528)), m((INN[0], 555)), m((95, 584))], 2.2, smooth=9)
        t.sling([m(p) for p in SLING], None, "verd", "red")
        t.poly([m((16, 612)), m((125, 632)), m((125, 640)), m((14, 640))], rc("wall", 0.25), ink=1, cover=True)
        t.box(*sorted((m((36, 0))[0], m((86, 0))[0]))[:1], 624, max(m((36, 0))[0], m((86, 0))[0]), 636, rc("cream", 0.9), ink=1, cover=True)
    t.box(82, 449, 220, 507, rc("brass", 0.6), ink=1.3, cover=True)
    t.box(82, 3, 220, 59, rc("brass", 0.6), ink=1.3, cover=True)
    for p in DRAINS:
        for r, v in ((11, 0.1), (9, 0.6)):
            sl = E.bwin([p], 14)
            q = E.sd_circle(E.XM[sl], E.YM[sl], E.T(p), r)
            t.paint(sl, E.aa(q), rc("slate", v) if r == 11 else np.where((np.floor(E.XM[sl] / 2) % 2 == 0)[..., None], rc("slate", 0.0), rc("slate", v)), cover=True)


def lights(t):
    L = t.lampset("lamps", [(255, 70, 50), (255, 206, 70), (255, 206, 70), (255, 206, 70)], pattern=[[1, 1, 0, 0], [1, 0, 1, 0], [0, 0, 0, 1], [0, 1, 0, 0]])
    for x in (80, 221):
        t.bumper((x, 300), L(0), 15, "cream", "red")                  # umbrellas, seen from above
    for k in range(3):
        t.insert((MID, 408 - 18 * k), L(1 + k), "arrow", 5)
    t.zone = "top"
    R = t.lampset("rain-lanes", [(110, 220, 255)] * 4, pattern=[[1 if q == k else 0.15 for q in range(4)] for k in range(4)])
    for k, x in enumerate(LANES):
        t.insert((x, 104), R(k), "round", 7, word="RAIN"[k])
    t.zone = None
    fill = lambda n, a, b: [(70, 200, 250) if q < n else (10, 30, 46) for q in range(a, b)]     # noqa: E731
    t.fill = fill
    lo = t.run("gauge", 8, [fill(3, 0, 8)], 1000, "state")            # its sixteen lamps, counted from the foot; the upper eight are "top"
    t.zone = "top"
    hi = t.run("gauge-top", 8, [fill(3, 8, 16)], 1000, "state")
    t.zone = None
    for k in range(16):
        y = 302 - 12.75 * (k + 1)
        y = int(round(y))
        t.lab[y + 1:y + 12, GAUGE[0] + 10:GAUGE[1] - 5] = (lo + k) if k < 8 else (hi + k - 8)
    assert (t.lab[200:, :] < 192).all()
    t.zone = "low"
    up, down = (222, 196, 140), (40, 26, 32)
    t.sacks = [[up if q < k else down for q in range(7)] for k in range(8)]
    b = t.run("bags", 7, t.sacks, 900, "state")
    for k, (x, y) in enumerate(BAGS):
        sl = E.wwin(x - 9, y - 9, x + 9, y + 9)
        q = E.sd_box(E.XW[sl], E.YW[sl], x - 4.5, y * A_ - 4, x + 4.5, y * A_ + 4) - 1.8
        t.stamp(sl[1].start, sl[0].start, q < 1.2, INK)
        t.label(sl, q < 0, b + k)
    t.zone = None


def build():
    t = High("highwater", COMMON, TOP, LOW, led=[(20, 12, 4), (255, 190, 64)])
    t.title = "HIGH WATER"
    t.thunder()
    paint(t)
    lights(t)
    say = lambda a, b: K.dot_text(K.dot_text(K.dots(), 32, 3, a, 15, E.F5, True), 32, 15, b, 9, E.F3, True)    # noqa: E731
    t.display(88, 7, [say("SUPERCELL", "SINCE TUESDAY"), say("RAIN", "RIVER RISING"), say("FLOOD", "HUNDRED YEAR")])
    t.display(88, 454, [say("1,250,000", "BALL 1"), say("IT FLOATS", "BALL SAVED"), say("LEVEE 4", "OF 7 SANDBAGS"), say("DRAIN", "OPEN 40.000")])
    t.flippers = [dict(key=k, piv=p, len=38, rest=a, up=b, r0=6.4, r1=4.0, rubber="red", ramp="cream")
                  for q in (UPPER, PIV) for k, p, a, b in (("left", q[0], 26, -28), ("right", q[1], 154, 208))]
    t.flush_walls()
    t.compile()
    t.mothership("cell", MID, 152, 262, 122, STORM, tower=44)
    t.zone = "low"
    t.flood()
    t.zone = "top"
    t.rain("rain-top", E.wwin(LEFT, 68, LANE, 200), None, 4, 4, lanes=110)
    t.zone = None
    t.rain("rain", E.wwin(LEFT, 200, RIGHT, 424), None, 4, 4, lanes=100)
    t.bolt("bolt0", (112, 266), (62, 378), 0, 4)
    t.bolt("bolt1", (190, 266), (206, 422), 1, 9)

    t.scene("drizzle", "Drizzle", "The street is dry.")
    fill, sacks = t.fill, t.sacks

    def mood(sid, label, note, fn, stops, at, inches, bags):
        f = lambda c: tuple(fn(tuple(c)))                                                                     # noqa: E731
        rows = t.water_frames(at, f)
        t.mood(sid, label, note, fn, stops, dict({"water": rows, "gauge": ([fill(inches, 0, 8)], 1000), "gauge-top": ([fill(inches, 8, 16)], 1000),
                                                  "bags": ([sacks[bags]], 1000), "rainlow": t.low_rain(at, False, f)}))
        t.layers["rain"]["scenes"][sid]["rainlow"] = t.low_rain(at, True, f)
    mood("rising", "It is coming up", "The water climbs the street.", lambda c: K.lerp(c, (30, 60, 66), 0.12), STORM, 5, 9, 2)
    steps = [t.water_row(k / 4, k / 8, lambda c: K.lerp(c, (30, 60, 66), 0.12)) for k in range(33)]
    t.scenes[-1]["runs"]["water"] = dict(frames=steps, ms=160)
    mood("green", "Green sky", "Half way up.", lambda c: K.lerp(c, (54, 128, 78), 0.32), t.GREEN, 4, 8, 4)
    mood("flood", "Flood", "All of it, and the levee whole.", lambda c: tuple(v * q for v, q in zip(c, (0.50, 0.62, 0.78))), t.NIGHT, 8, 16, 7)
    mood("sun", "Sun on the puddles", "It has stopped.", lambda c: tuple(v * q + 16 for v, q in zip(c, (1.16, 1.04, 0.90))), t.DUSK, 1, 12, 7)
    t.event("flash-flood", "Flash flood", {"water": ([t.water_row(8 * math.sin(math.pi * k / 40), k / 8) for k in range(41)], 60)})
    t.event("levee", "The levee goes up", {"bags": (sacks, 160)})

    XX = lambda q: (E.XM[q] - 151, E.YM[q] - 560 * A_)                                                          # noqa: E731

    def duck(X, Y):
        x, y = X - 151, Y - 560 * A_
        parts = [(E.sd_ell(x, y, (1, 4), 9.5, 5.5), E.R["duck"][1]), (E.sd_circle(x, y, (-4, -4), 5), E.R["duck"][1]),
                 (E.sd_ell(x, y, (-9.5, -3), 2.5, 1.5), E.R["red"][2]), (E.sd_circle(x, y, (-5.5, -5.5), 0.5), (0.02, 0.02, 0.02))]
        return S.ink(parts, X, Y, 1.0)
    del XX
    t.sprite("duck", E.mwin(138, 549, 164, 571), duck)
    P = t.panel
    P("Main Street", "Four drains, two pairs of flippers, seven sandbags. The street is dry, and a ball lost here is lost.", 440, "drizzle", sec=0.9, ball=[(150, 442, 0), (118, 512, 0.7), (112, 580, 1.0), (170, 445, 1.35)])
    P("It is coming up", "Rain fills the street from the bottom, over the flippers and on up. The gauge says how much.", 440, "rising", sec=3.2, layers=("rain",), cast=[("duck", 40, 6)])
    P("It floats", "Lose a ball down the middle of a flooded table and it comes back up.", 440, "flood", sec=1.6, ball=[(150, 632, 0), (147, 575, 1.4), (152, 520, 2.8)], led=1, cast=[("duck", 44, -44)])
    P("Sandbags", "Each shot puts one up. A whole levee keeps the water below it, and the ball above.", 280, "green", sec=0.7, ball=[(100, 420, 0), (128, 340, 0.2), (170, 290, 0.45), (180, 420, 1.2)], hold={"bags": 0}, led=2)
    P("Pull the plug", "Open a drain and the water goes. The more there was, the more it pays.", 440, "rising", event="flash-flood", sec=1.9, led=3, cast=[("duck", 30, 20)])
    P("The hundred-year flood", "High water and a whole levee: both pairs of flippers, two balls, and lightning on the water.", 380, "flood", sec=2.0, layers=("rain", "lightning"),
      ball=[(150, 418, 0), (190, 380, 1.0), (120, 418, 2.2)], balls=[[(120, 560, 0), (170, 530, 2.2)]], led=1, cast=[("duck", 50, -30)])
    for n, y in (("Under the eaves", 0), ("The storm", 120), ("The levee", 280), ("Main Street", 440)):
        t.view(n, y)
    t.ball([(298, 590, 0), (298, 110, 0.9), (280, 78, 1.05), (133, 80, 1.7), (133, 130, 2.1), (110, 290, 2.9), (150, 420, 3.5), (120, 570, 4.3), (185, 380, 4.8), (150, 200, 5.4), (100, 405, 6.6),
            (150, 640, 8.0), (150, 560, 10.0), (165, 470, 12.0)])
    return t


if __name__ == "__main__":
    from PIL import Image
    out = os.path.join(HERE, "out")
    t = build()
    idx = t.save(out)
    t.storyboard(idx, os.path.join(out, "highwater-story.png"))
    ims = []
    for sc, on in (("drizzle", ()), ("rising", ("rain",)), ("green", ("lightning",)), ("flood", ("rain", "lightning"))):
        t.on = on
        ims.append(t.picture(t.with_flippers(idx), 2.0, sc, sx=2))
    t.on = ()
    o = Image.new("RGB", (sum(i.width + 8 for i in ims) - 8, ims[0].height), (90, 90, 90))
    for k, i in enumerate(ims):
        o.paste(i, (k * (i.width + 8), 0))
    o.save(os.path.join(out, "highwater-whole.png"))
