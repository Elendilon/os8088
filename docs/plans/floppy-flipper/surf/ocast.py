#!/usr/bin/env python3
"""EIGHT WAYS' CAST, the rule in Python: who looks how, and what goes about where, in every image (FLIPPER-SPEC 120.16).

    python3 docs/plans/floppy-flipper/surf/ocast.py               # --selfcheck: games of the model played through it at the three rates (about a minute)
    python3 docs/plans/floppy-flipper/surf/ocast.py --quick       # one of them

It is the web page's (play/play.src.html: events, face_, draw, lamp, frame), in whole steps of the model (model/osim.py) and at any of its rates, on oshow.py's terms: a Cast is told every
step after it is done (`step`), then every image (`image`). The engine's port is apps/flipper/ffocc.inc, held to this by tests/flipper/ffo6.py.

IT KNOWS NO CARD. A box's pose is a name (POSES), a loose thing's picture is a name (GOES) and its place is the picture's own point, in the table's 320 x 640. What a card has no
picture for it shows as another: its own file says which.

TIME. What an event starts is a count of steps that goes down (TIMERS), so many to an image as the image had. What turns by itself goes by tenths of a second counted here (COUNTS).
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path[:0] = [os.path.join(HERE, "model")]

# ---- the boxes, and a box's poses by number: apps/flipper/ffocc.inc's FFOX_*, FFOXP_* (tools/ffsurf.py holds the two together)
POSES = dict(
    FACE="calm left right up upleft upright downleft downright grin sour sourer blush fright grit dunk none".split(),
    PELICAN="rest puff1 puff2 puff3 flinch throw".split(), PELFIN="there gone".split(), BOY="idle nod hit cheer".split(), BOYFIN="there gone".split(),
    CLAM="fin pearl shut".split(), MORAY="out in hit bare".split(), BOAT="fin gold glint".split(), CAR="shut open in".split(), SPLAT="none land sit run drip".split(),
    PEEK="none l1 l2 l3 l4 r1 r2 r3 r4".split(), FED="none pelican boy both".split())
BOXES = list(POSES)
# ---- the loose things, a slot each, and their pictures: FFOG_*
GOES = dict(
    GULL0="up level down hit thief-up thief-level thief-down".split(), DIVER="l0 l1 r0 r1 hit-l hit-r l0-one l1-one r0-one r1-one hit-l-one hit-r-one".split(), SHOAL="l0 l1 r0 r1".split(),
    BOTTLE="b0 b1".split(), PUFF="splash0 splash1 splash2 jet0 jet1 crest-r crest-l flat drop cone".split())
GOES["GULL1"] = GOES["GULL2"] = GOES["GULL0"]
SLOTS = ["GULL0", "GULL1", "GULL2", "DIVER", "SHOAL", "BOTTLE", "PUFF"]
FEELS = ["none", "blush", "white", "hunt"]

TIMERS = "THROW BOY FLINCH SHUT MHIT MIN DIVER GULL0 GULL1 GULL2 GRIT FRIGHT BLUSH GRIN DUNK SPLASH FEEL".split()
# an event: the timers it sets, in tenths; "+" adds its argument to the timer. (A blow is felt for eight: the first two or three go by before anything of it is drawn, for they are the flip's)
SETS = [("PELICAN", "FLINCH", 8), ("PELICAN", "GRIT", 8), ("BOY", "BOY", 8), ("BOY", "GRIT", 8), ("MORAY", "MHIT", 8), ("MORAY", "MIN", 22), ("MORAY", "GRIT", 8), ("BOAT", "GRIT", 8),
        ("DIVER", "DIVER", 8), ("GULL", "GULL0+", 8), ("CAUGHT", "GULL0+", 8), ("CAUGHT", "GRIN", 14), ("SHUT", "SHUT", 13), ("LAUNCH", "THROW", 7), ("FIN", "BLUSH", 14), ("FIN", "GRIN", 23),
        ("RIDE", "GRIN", 14), ("JACKPOT", "GRIN", 14), ("SPOUT", "GRIN", 14), ("GOLD", "GRIN", 14), ("PEARL", "GRIN", 14), ("SCOOP", "THROW+", 7), ("SCOOP", "GRIN", 14), ("TOSS", "THROW+", 7),
        ("LOST", "FRIGHT", 13), ("FLAT", "FRIGHT", 13), ("SPLAT", "FRIGHT", 0), ("DUNK", "DUNK", 6), ("PUSH", "GRIT", 8)]
FELT = dict(FIN=("blush", 31), LOST=("white", 24), FLAT=("white", 24), STEAL=("hunt", 33), STIR=("hunt", 33))
COUNTS = dict(NOD=90, SEVEN=70, SOUR=30, GLINT=15, CHEER=9)              # tenths a round; and TEN, a byte that only goes on
STANDS = 2                                                               # tenths a pose stands at the least, whatever comes: what stood an image was a blink
PEEKS = 5                                                                # steps down; from the second he is to be seen there, and his face above goes
URGENT = dict(FACE="blush fright dunk none", PELICAN="flinch throw", BOY="hit", CLAM="shut", MORAY="hit")      # ...but for these: they come at once
# the camera with a wave, lines, every twentieth of a second from 1.15 s before it is here to 1.0 s behind: (small, big)
_u = [(n + .5) / 20 - .9 for n in range(43)]
LIFT = [[int(round(-b * math.sin((u + .9) / .9 * math.pi) if u <= 0 else a * math.sin(min(1, u / 1.25) * math.pi * 1.5) * (1 - u / 1.25))) for u in _u] for a, b in ((5, 2), (13, 6))]


def line(y):
    """A place's 64ths of a unit -> its line."""
    return (((y & 0xFFFF) * 54613 >> 16) + 32) >> 6


def px(x):
    return (x + 32) >> 6


class Cast:
    def __init__(self, osim, S):
        self.o, self.S = osim, S
        self.reset()

    def reset(self):
        self.t = {n: 0 for n in TIMERS}
        self.n = {n: 0 for n in COUNTS}
        self.ten = self.tick = 0
        self.last, self.cam = self.S.t, 0
        self.peek, self.back, self.deep, self.side, self.pt, self.held = 0, True, 0, "l", 0, 0
        self.shown = {b: ps[0] for b, ps in POSES.items()}
        self.stood = {b: 255 for b in POSES}
        self.feel = 0
        self.at = (0, 0)                               # where the splash is, 64ths
        self.cone = None                               # [x, y in 64ths, its speed] of an ice cream that falls

    # -------------------------------------------------------------------------------------------------------------------------- a step --
    def step(self):
        """A step is done: what its events start."""
        S, o = self.S, self.o
        for v in S.ev:
            self.event(o.EV_NAMES[v >> 8], v & 255)

    def splash(self, x, y):
        self.t["SPLASH"] = 3 * self.S.K["TENTH"]
        self.at = (x, y)

    def event(self, n, a):
        S, T = self.S, self.S.K["TENTH"]
        for e, k, tenths in SETS:
            if e == n:
                k = TIMERS[TIMERS.index(k[:-1]) + a] if k[-1] == "+" else k
                self.t[k] = tenths * T
        if n in FELT:
            k, tenths = FELT[n]
            self.feel, self.t["FEEL"] = FEELS.index(k), tenths * T
        if n == "SPLASH":
            self.splash(S.x >> 2, SEA)
        elif n == "PUSH":                              # the water he kicks, on the side it is kicked from
            self.splash((S.x >> 2) + (-20 if a else 20) * 64, SEA)
        elif n == "LOST" and a < 2:                    # at his edge, whoever has it
            self.splash((270 if a else 50) * 64, SEA)
        elif n == "FED" and a < 3:                     # they are off, every way at once
            self.splash(S.shx, S.shy)
        elif n == "CAUGHT":
            self.cone = [S.x >> 2, S.y >> 2 & 0xFFFF, -CONE_V]

    # ------------------------------------------------------------------------------------------------------------------------ an image --
    def image(self, cam):
        """cam: the view's first line. -> dict(a box's name: its pose's; go: a slot's (picture, x, line) or None each; lift; feel, its steps to go)."""
        S, o, K, T = self.S, self.o, self.S.K, self.S.K["TENTH"]
        gone, self.last = min(S.t - self.last, 16), S.t
        for k in TIMERS:
            self.t[k] = max(0, self.t[k] - gone)
        self.tick += gone
        while self.tick >= T:
            self.tick -= T
            self.ten = self.ten + 1 & 255
            for k, m in COUNTS.items():
                self.n[k] = self.n[k] + 1 if self.n[k] + 1 < m else 0
        if self.cone:
            c = self.cone
            for _ in range(max(1, gone >> 2)):
                c[2] += CONE_G
                c[1] += c[2]
            if c[1] > SEA:
                self.cone = None
                self.splash(c[0], SEA)
        self.under(cam, gone)
        out = dict(FACE=self.face(cam), PEEK="none" if self.peek < 2 else "%s%d" % (self.side, self.peek - 1))
        out.update(self.others())
        for b, p in out.items():
            self.stood[b] = min(255, self.stood[b] + gone)
            if p != self.shown[b] and (self.stood[b] >= STANDS * T or b == "PEEK" or p in URGENT.get(b, "").split() or b == "FACE" and self.shown[b] == "none"):
                self.shown[b], self.stood[b] = p, 0
            out[b] = self.shown[b]
        out["go"] = [self.slot(i) for i in range(len(SLOTS))]
        out["lift"], out["feel"] = self.lift(), (FEELS[self.feel] if self.t["FEEL"] else "none", self.t["FEEL"])
        self.cam = cam
        return out

    def under(self, cam, gone):
        """HIS HEAD UNDER THE BOARD. Deep for a moment, and he folds over the edge to look: a small head comes down between the fins, a step every eighth step of the
        model's, and the face above goes; and back when the ball is coming up, or the view is. He is up at once if his head above is about to be seen. HIS FACE ABOVE IS BACK FROM THE MOMENT HE
        TURNS ROUND, wherever the view is: it is a third of a second's drawing, and a view can be there in less. For as long there may be two of him; a head without eyes there may not."""
        S, o = self.S, self.o
        free = S.state == o.ST_PLAY and S.wet == 2
        self.deep = min(255, self.deep + gone) if free and S.y >> 8 > DEEP else 0
        up, down = cam < self.cam, cam > self.cam
        if not free or up and self.peek or S.vy < 0 and (S.y >> 8) + (S.vy * 70 >> 8) < NEAR:
            self.back = True
        elif S.vy > 0 and not up:
            self.back = False
        self.held = min(255, self.held + gone) if self.peek > 1 else 0
        back = self.back and (self.peek < 2 or self.held >= HELD)
        go = self.peek if self.peek in (0, PEEKS) else -1       # (a swing that is begun is gone through with)
        if back and self.peek and cam < ABOVE and not down:
            self.peek = 0
        elif go == 0 and (back or cam < HIDES or self.deep < 17 or (S.y >> 8) + (S.vy * 70 >> 8) < SINKS) or go == PEEKS and not back:
            self.pt = 0
        else:
            if go >= 0:
                self.way = 1 if go == 0 else -1
            self.pt += gone
            if self.pt >= 8:
                self.pt = 0
                self.peek += self.way
        if self.peek == 0:                             # (and a side is kept while he is on his way)
            self.side = "l" if S.x >> 8 <= 160 else "r"
        elif self.peek == PEEKS:
            self.side = "l" if S.x >> 8 < 150 else "r" if S.x >> 8 > 170 else self.side

    def face(self, cam):
        S, o, t = self.S, self.o, self.t
        if self.peek > 1 and not self.back:
            return "none"
        if S.splat_t and not t["GRIT"] and not t["DUNK"]:
            return "sour" if S.splat_t > S.K["SPLAT_T"] - 26 or self.n["SOUR"] < 10 else "sourer"
        if S.dropy:
            return "up"
        for k, n in (("BLUSH", "blush"), ("GRIN", "grin"), ("FRIGHT", "fright")):
            if t[k]:
                return n
        if S.nip > S.K["NIP"] >> 1:
            return "fright"
        for k, n in (("DUNK", "dunk"), ("GRIT", "grit")):
            if t[k]:
                return n
        if S.state == o.ST_WAIT:
            return "calm" if self.n["SEVEN"] < 12 else "left"
        dx, dy = (S.x >> 8) - 160, (S.y >> 8) - 306    # WHERE THE BALL IS
        v = "up" if dy < -48 else "down" if dy > 36 else ""
        h = "left" if dx < -34 else "right" if dx > 34 else ""
        return v + h if v + h in POSES["FACE"] else "calm"

    def others(self):
        S, o, t, n = self.S, self.o, self.t, self.n
        won = lambda f: S.got >> f & 1                 # noqa: E731
        puff = S.state == o.ST_WAIT and S.charge
        if t["FLINCH"]:
            pel = "flinch"
        elif puff:
            pel = "puff%d" % (1 + (S.charge * 3 > S.K["PULL_MAX"]) + (S.charge * 3 > 2 * S.K["PULL_MAX"]))
        else:
            pel = "throw" if t["THROW"] else "rest"
        if t["BOY"]:
            boy = "hit"
        elif S.hang_t:
            boy = "cheer" if n["CHEER"] < 5 else "hit"
        else:
            boy = "nod" if n["NOD"] < 40 else "idle"
        if t["MHIT"]:
            moray = "hit"
        elif t["MIN"] or n["SEVEN"] < 12:
            moray = "in"
        else:
            moray = "bare" if won(o.MORAY) else "out"
        s = S.splat_t and S.K["SPLAT_T"] - S.splat_t
        splat = "none" if not S.splat_t or self.peek else "land" if s < 4 else "sit" if s < 30 else "run" if s < 80 else "drip"
        return dict(PELICAN=pel, PELFIN="gone" if won(o.PELICAN) else "there", BOY=boy, BOYFIN="gone" if won(o.BOY) else "there", CLAM="shut" if t["SHUT"] else "pearl" if won(o.CLAM) else "fin",
                    MORAY=moray, BOAT="fin" if not won(o.BOAT) else "glint" if n["GLINT"] < 3 else "gold", CAR="in" if S.state == o.ST_HOLD and S.hold == o.H_GONDOLA else "open" if S.hang_t else "shut",
                    SPLAT=splat, FED=POSES["FED"][S.fed & 3])

    # ------------------------------------------------------------------------------------------------------------------- the loose things --
    def slot(self, i):
        """-> (its picture's name, x, line) of a loose thing, or None: it is not there."""
        S, o, t = self.S, self.o, self.t
        kick = self.ten >> 1
        if i < 3:                                      # a gull: a wing beat is four of a fifth of a second
            f = (0, 1, 2, 1)[kick + i & 3]
            k = 3 if t["GULL%d" % i] else 4 + f if S.th == o.TH_FLIES and S.thn == i else f
            return GOES["GULL0"][k], px(S.gx[i]), line(S.gy[i])
        if i == 3:
            right = S.K["DIVE"][S.divel][0] > 0
            k = (4 + right if t["DIVER"] else 2 * right + (kick & 1)) + (6 if S.got >> o.DIVER & 1 else 0)
            return GOES["DIVER"][k], px(S.dvx), line(S.dvy)
        if i == 4:
            if not S.shk:
                return None
            right = (S.shk > S.K["STAY"] >> 1) == bool(S.shd)       # (they face the way they go: out to the lane, and back in)
            return GOES["SHOAL"][2 * right + (kick & 1)], px(S.shx), line(S.shy)
        if i == 5:
            return (GOES["BOTTLE"][self.ten >> 2 & 1], px(S.botx), 306) if S.botx else None
        x, y = S.x >> 8, line(S.y >> 2)                # WHAT GOES WITH THE BALL, or falls, or splashes: one of them
        if S.state == o.ST_CARRY:
            if S.path in (o.P_SPOUTL, o.P_SPOUTR):
                return "jet%d" % (self.ten & 1), x, y
            if S.path == o.P_RIDE:
                r = S.dx > 0
                return ("crest-r", x - 4, y) if r else ("crest-l", x + 4, y)
            if S.path == o.P_FLAT:
                return "flat", x, y
        if S.dropy:                                    # (the wind has it over the middle of his head as it comes down)
            y = S.dropy >> 8
            return "drop", 160 + ((S.dropx >> 6) - 160) * (S.K["DROP_END"] // 256 - y) // 128, y
        k = t["SPLASH"]
        if k:
            T = S.K["TENTH"]
            return "splash%d" % (0 if k > 2 * T else 1 if k > T else 2), px(self.at[0]), line(self.at[1])
        if self.cone:
            return "cone", px(self.cone[0]), line(self.cone[1])
        return None

    def lift(self):
        """How many lines the view is moved by the waves: a little down as one draws near, then up and down with it."""
        S, h = self.S, self.S.K["TENTH"] // 2
        s = 0
        for i in (0, 1):
            w = S.waves[i] - (S.K["COME"] - 23 * h)
            if S.waves[i] and 0 <= w < 43 * h:
                s += LIFT[S.wavef[i] & 1][w // h]
        return s


def lamps(S, sec, two):
    """The lamps, a bit each: (the fins, the breath, the airship's bulbs, the gulls'). sec, two: the steps gone of a second, and of 0.4 of one."""
    T, blink = S.K["TENTH"], two >> 1 < S.K["TENTH"]
    first = ~S.got & S.got + 1                         # the next to win: a second long, half of it lit
    fins = S.got | (0x3F if blink else 0) if S.hang_t else S.got | (first if sec < 5 * T else 0)
    n = (S.air + 10 * T - 1) // (10 * T)
    if S.air <= 25 * T and not blink:                  # the last of it blinks
        n = 0
    half = sec % (5 * T)
    if S.sun_t:                                        # round the three of them
        gulls = 1 << 3 * half // (5 * T)
    else:
        gulls = S.gulls | (1 << S.lit if S.state == 1 and blink else 0)
    return fins & 0x3F, (1 << n) - 1, 0x11 << 4 * half // (5 * T) & 0xFF, gulls


SEA = 367 * 64                                         # line 306
DEEP, NEAR = 422, 390                                  # units: line 352; and 325
HELD = 80                                              # steps he stays, once he is to be seen there: over half a second. Less was a blink of a second head
SINKS = 480                                            # units: he does not begin unless the ball will be so far down in half a second (line 398)
HIDES = 276                                            # the first view that has nothing of his eyes: he does not duck while they are to be seen above
ABOVE = 340                                            # the last view, going up, in which there is still time to take him away
CONE_V, CONE_G = 77, 21                                # an ice cream, 64ths every four steps: up at 30 lines a second, and falls


# ====================================================================================================================== the check ==
def run(job):
    """A game of model/otrace.py's script through a Cast, with the page's camera. -> what was met; how long each thing stood, the shortest; what is wrong."""
    steps, rate, seed, slow = job
    import ochecks
    import osim as o
    import oshow
    S = ochecks.new_sim(rate, seed)
    A = ochecks.Auto(S, seed, .3 if slow else .15, not slow)
    C, V, W = Cast(o, S), oshow.View(), oshow.Show(o, S, rate)
    met, bad, begun, since, prev, images = set(), [], 1, {}, None, 0
    short, moved, peeks, was = {}, {}, 0, 0
    for n in range(steps):
        if S.state == o.ST_OVER:
            S.reset(n)
            begun += 1
            A = ochecks.Auto(S, seed + n, .4 if slow else .15 if begun % 3 else .4, begun & 1 == 1)
            C.reset()
            W.reset()
            prev, peeks = None, 0
        k = A.keys()
        if n % 1777 < 9:
            k |= (o.K_PLUNGE, 3, o.K_LEFT)[(n // 1777) % 3]
        S.step(k)
        C.step()
        W.step(k)
        if S.t % 4:
            continue
        images += 1
        cam = V.image(S, o, W.clip())
        i = C.image(cam)
        for b in BOXES:
            met.add((b, i[b]))
            if prev and prev[b] != i[b]:
                k = b, prev[b]
                short[k] = min(short.get(k, 999), since.get(b, 0))
                since[b] = 0
            since[b] = since.get(b, 0) + 1
        for s, q in enumerate(i["go"]):
            if q:
                met.add((SLOTS[s], q[0]))
                if q[0] not in GOES[SLOTS[s]]:
                    bad.append("%s is no picture of %s" % (q[0], SLOTS[s]))
                p = prev and prev["go"][s]
                if p and s < 6 and (s > 2 or min(p[1], q[1]) > 20):       # (a gull that is on the table, whole)
                    m = moved.setdefault(SLOTS[s], [0, 0])
                    m[0], m[1] = max(m[0], abs(q[1] - p[1])), max(m[1], abs(q[2] - p[2]))
        met.add(("feel", i["feel"][0]))
        met.add(("lift", (i["lift"] > 0) - (i["lift"] < 0)))
        if i["FACE"] == "none" and prev and cam < prev["cam"]:
            bad.append("the view goes up to a head with no face (line %d)" % cam)     # (HIS EYES ARE BACK BEFORE THE VIEW IS)
        peeks = peeks + 1 if i["PEEK"] != "none" else 0
        if prev and prev["PEEK"] != "none" and not peeks and was * 4 < rate // 2 and cam < 350:
            bad.append("his head under the board was there %.2f s: a blink" % (was * 4 / rate))
        was = peeks
        i["cam"] = cam
        prev = i
    return met, bad, short, moved, dict(rate=rate, images=images, games=begun)


REACTS = {("PELICAN", "flinch"): .4, ("PELICAN", "throw"): .25, ("BOY", "hit"): .2, ("MORAY", "hit"): .4, ("CLAM", "shut"): 1.0,  ("CAR", "open"): .3}      # seconds each stands, at the least, whatever comes of it


def selfcheck(quick=False):
    import ochecks
    import otrace
    jobs = [(st, ra, s, False) for st, ra, s in otrace.RUNS] + ([] if quick else [(60000, ra, s, True) for ra, s in ((140, 7), (120, 9), (100, 12), (100, 17), (140, 21))])
    res = [run(jobs[0])] if quick else list(ochecks.spread(run, jobs))
    met, bad, short, moved = set(), [], {}, {}
    for m, b, s, mv, f in res:
        met |= m
        bad += b
        for k, v in s.items():
            short[k] = min(short.get(k, 9e9), v * 4 / f["rate"])
        for k, v in mv.items():
            moved[k] = [max(a, b) for a, b in zip(moved.get(k, [0, 0]), v)]
        print("%3d a second: %d games, %d images" % (f["rate"], f["games"], f["images"]))
    want = {(b, p) for b, ps in POSES.items() for p in ps} | {(b, p) for b in SLOTS for p in GOES[b]} | {("feel", f) for f in FEELS} | {("lift", v) for v in (-1, 0, 1)}
    import osim
    if not osim.THIEVES:                                                   # (no gull goes for an ice cream, and none lets one go)
        want -= {w for w in want if "thief" in str(w[1])} | {("PUFF", "cone")}
    miss = sorted(" ".join(map(str, w)) for w in want - met)
    print("met: %d of %d poses, pictures and moods" % (len(want & met), len(want)))
    if miss:
        (print if quick else bad.append)("never met: " + ", ".join(miss))
    print("the shortest any stood, seconds: " + ", ".join("%s %.2f" % (" ".join(k), v) for k, v in sorted(short.items(), key=lambda q: q[1])))
    print("the most a thing moves from one image to the next, pixels and lines: " + ", ".join("%s %d, %d" % (k, *v) for k, v in moved.items()))
    for k, v in REACTS.items():
        if short.get(k, 9) < v - .01:
            bad.append("%s %s stood %.2f s: nobody sees that" % (*k, short[k]))
    for b in sorted(set(bad)):
        print("  FAIL %s (%d)" % (b, bad.count(b)))
    print("ocast: %d problem(s)" % len(set(bad)))
    return not bad


if __name__ == "__main__":
    sys.exit(not selfcheck("--quick" in sys.argv))
