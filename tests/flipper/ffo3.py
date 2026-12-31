#!/usr/bin/env python3
"""EIGHT WAYS' SHOW against its rule (FLIPPER-SPEC 120.11, 120.12): what its two displays say, which clip plays and whether the view has it whole, what is heard -
image by image, over one long game.

    python3 tests/flipper/ffo3.py [vga|cga|herc ...]
    python3 tests/flipper/ffo3.py cga --story           # the game alone, on the host: what it meets
    ... --break page | side | clip | view | dress | after      # one thing of the guest's wrong on purpose, to see it fail

docs/plans/floppy-flipper/surf/oshow.py is the rule, over surf/model/osim.py; tools/ffpages.py draws what a page is to look like. The same keys go through both, and now and
then the same words are written into both models (stages()), so that a game of some minutes meets every page, clip, song in each dress, sting and effect. The rule is told the
guest's own view, which decides what a message waits for and which of the two displays the canvas is. At every image:
  the model          the ball, the score and what the show looks at: the two games are one
  what is said       the message, its time, the turns, the hint, the side, to the step
  the text layer     each dot is the page's, of now or of one of the last few images (a page goes over in as many as the frames have time for: FLIPPER-SPEC 86)
  the clip's layer   the clip the model holds the ball for, at its frame, and never one over a loose ball
  the view           its display whole with its frame round it, but for the way there and, where no view has the ball too, the way back
  the glass          two looks in five: the display in the view is the layer's dots
  the sound          what the engine hands the spine: the effect and its priority, the one that waits, the sting, the song, the dress
How the sequencer plays it is ffo5.py's. FF_NOBUILD=1: build/fftest is there already. FF_SHOTS=1: a picture a page and three a clip.
"""
import argparse
import copy
import os
import struct
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(Path(__file__).resolve().parent)]
import ffs3                # noqa: E402  (how a display on the glass is judged; it describes ESCAPEMENT)
import ffo1c               # noqa: E402  (...a CGA's and a Hercules's picture)
import ffo1                # noqa: E402  (...and this describes ours, over it)
import ffo2                # noqa: E402
import ffsurf              # noqa: E402
import ffsurfshow as SH    # noqa: E402
import ffdmd               # noqa: E402
import ffpages             # noqa: E402

T, A, o = ffo1.T, ffsurf.A, ffo2.OSIM
RATE, PER = T.RATES, 4
CODE = {v: k for k, v in SH.PAGE_VALUES.items()}
SEED = 11
L, R, SP = o.K_LEFT, o.K_RIGHT, o.K_PLUNGE
NEVER = "none"                                      # (no key at all, for as long as the stage lasts)


# --------------------------------------------------------------------------
# the game: keys and stages, on the host
# --------------------------------------------------------------------------
def twin(S):
    c = copy.copy(S)
    for k, v in S.__dict__.items():
        if isinstance(v, list) and len(v) <= 8 and all(isinstance(q, int) for q in v):
            setattr(c, k, v[:])
    return c


def put(S, f):
    """A stage's words into the model."""
    for n, v in f.items():
        if n not in ("loose", "turn", "hint"):
            setattr(S, n, list(v) if isinstance(v, list) else v)
    if "got" in f:
        S.fon = 3 | f["got"] << 2
    if "loose" in f:
        v = f["loose"]
        S.loose(v[:2], v[2], v[3])
        S.fx = S.fy = 0


def happens(S, f, ev, arg, images=26):
    """Whether `ev` comes of a stage within so many images, no key touched."""
    c = twin(S)
    put(c, f)
    for i in range(images * PER):
        c.step(0)
        if any(o.EV_NAMES[e >> 8] == ev and arg in (None, e & 255) for e in c.ev):
            return i >= PER
        if c.state != o.ST_PLAY:
            return False
    return False


_C = {}


def shoot(S, f, ev, arg=None, at=None):
    """The stage with a ball put where `ev` will come of it: by the thing (square units), on its way to it."""
    if not _C:                                      # (where each region of the map is)
        got = {}
        for y in range(0, 768, 4):
            for x in range(0, 320, 4):
                got.setdefault(S.region(x * 256, y * 256), []).append((x, y))
        _C.update({r: (sum(p[0] for p in v) / len(v), sum(p[1] for p in v) / len(v)) for r, v in got.items()})
    if at is None:
        w = dict(SHUT="CLAM").get(ev, ev)
        at = (S.T[w.lower()]["x"] / 256, S.T[w.lower()]["y"] / 256) if w in ("GONDOLA", "MORAY") else _C[S.R[w]]
    v = 260 * 256 // int(S.K["TENTH"] * 10)
    for d in (30, 45, 22, 60):
        for dx, dy in ((0, -1), (0, 1), (1, 0), (-1, 0), (.7, -.7), (-.7, -.7), (.7, .7), (-.7, .7)):
            x, y = int((at[0] + dx * d) * 256), int((at[1] + dy * d) * 256)
            if 20 * 256 < x < 300 * 256 and not S.cell(0, x, y):
                g = dict(f, loose=(x, y, int(-dx * v), int(-dy * v)))
                if happens(S, g, ev, arg):
                    return g
    raise SystemExit("ffo3: no ball meets %s %s" % (ev, arg))


CALM = dict(hang_t=0, sun_t=0, safe_t=0, push_t=0, smack_t=0, boat_t=0, dive_t=0, dirt_t=0, thief_t=600, toss_t=[0, 0], turn_t=0, splat_t=0, set_t=600, shoal_t=600, shk=0, botx=0, th=0, thk=0,
            dirt=0, dropy=0, rush=0, waves=[0, 0], wavef=[0, 0], extra=0, fed=0, gulls=0, whale=0, first=0, top=0, setn=0, nip=0, blows=[0, 0, 0], bump0=0, bump1=0, bump2=0, dunk_n=0, sunlap=0, suns=0,
            pot=2, got=0, ball=1, turn=0, hint=0)


def stages(rate):
    """[(seconds, what(S) -> the words, the keys: None the player's after a moment, a mask pressed at once, NEVER)]"""
    out = []

    def go(secs, make, keys=None, **f):
        out.append((secs, lambda S: make(S, dict(CALM, air=S.K["AIR"], **f)), keys))

    def hit(ev, arg=None, at=None):
        return lambda S, f: shoot(S, f, ev, arg, at)

    def at(x, line):
        def make(S, f):
            assert not S.cell(0, x * 256, int(line * 307.2)), "a ball put in a wall: %d, %d" % (x, line)
            return dict(f, loose=(x * 256, int(line * 307.2), 0, 0))
        return make

    def floats(x):
        return lambda S, f: dict(f, loose=(x * 256, (S.T["wet0"] + S.T["wet1"]) // 2, 0, 0))

    def drifts(S, f):
        """At the surface, where the current brings it to the middle in the time a wave takes."""
        return floats(76 if S.side > 0 else 244)(S, f)

    def gull(n):
        return lambda S, f: shoot(S, f, "GULL", n, at=[v[n] / 64 for v in (S.gx, S.gy)])

    def diver(S, f):
        return shoot(S, f, "DIVER", at=(S.dvx / 64, S.dvy / 64))

    def shoal(S, f):
        """In the middle of it, right of the television."""
        c = twin(S)
        put(c, dict(f, shk=60, shd=1))
        c.shoal_moves()
        return dict(f, shk=c.shk, shd=1, shx=c.shx, shy=c.shy, loose=(c.shx << 2, c.shy << 2, 0, 0))

    def drops(S, f):
        """The first gull over his head, with something to let go."""
        c = twin(S)
        c.lap = 9                                         # (line 175, a little to the left of the middle: osim.py's places)
        for n in range(3):
            c.gull_place(n)
        return at(130, 400)(S, dict(f, lap=c.lap, gx=c.gx, gy=c.gy))
    # the fins, a blow each and won, by whose they are
    go(2, hit("PELICAN"))
    go(3, hit("PELICAN"), blows=[1, 0, 0])
    go(2, hit("BOY"), got=1)
    go(3, hit("BOY"), blows=[0, 1, 0], got=1)
    go(2, diver, got=3)
    go(3, diver, blows=[0, 0, 1], got=3)
    go(3, hit("BOAT"), got=7)
    go(3.4, hit("BOAT", at=(262, 676)), got=15)                                          # the hole, and its gold
    go(5, hit("SHUT"), got=15)                                                           # she thinks; and her fin
    go(4, hit("SHUT"), got=31)                                                           # ...and a pearl
    # what stands, by turns: what to do, how it stands, each hint, over the water and under it
    for f in range(6):
        go(1, at(160, 60), got=(1 << f) - 1, turn=3.4)
        go(1, at(160, 60), got=(1 << f) - 1, turn=6.6, hint=5)
    for h in (0, 1):
        go(1, at(160, 60), got=15, turn=6.6, hint=h)
    for g, h, w in ((3, 5, 0), (3, 0, 0), (15, 0, 0), (15, 5, 1)):
        go(1.4, at(130, 560), got=g, turn=6.6, hint=h, whale=w)
    # the sky
    go(2, lambda S, f: gull(S.lit)(S, dict(f, gulls=1 << S.lit)), first=1)               # a good throw
    go(3, gull(1), gulls=5)                                                              # the third light: a SUNDAY SET
    go(5, at(160, 60), sun_t=28, gulls=7)                                                # ...its last seconds, its end
    go(2.4, gull(0), gulls=6, suns=1)                                                    # once more, all three
    go(2, hit("GONDOLA"), top=1)
    go(2, hit("PELICAN"), got=5)                                                         # upstairs
    go(2, hit("BOY"), got=10)
    go(4, drops, NEVER, dirt=1, dirt_t=700)
    go(2, at(130, 560), splat_t=100)                                                     # washed off
    assert not o.THIEVES                                                                 # (no gull goes for an ice cream: a stage of it, when one does)
    # the sea
    go(1, floats(160), L)                                                                # its own fin has it: no push
    go(1, floats(70), R)
    go(1, floats(250), L)
    go(1.6, floats(160), SP)
    go(1, at(160, 60), SP)
    go(4, drifts, NEVER, set_t=1)                                                        # a small one, seen, and it tosses the ball
    go(5.6, drifts, NEVER, setn=2, set_t=1)                                              # the big one, and it is ridden
    for big in (0, o.W_BIG):                                                             # and two that break with nobody on them
        go(2, at(160, 60), sun_t=200, waves=[int(2.4 * rate), 0], wavef=[big, 0])
    go(2, at(130, 560), turn_t=1, botn=1)
    go(2, at(130, 560), turn_t=1, botn=0)
    for n in range(5):
        go(2.6, floats(150), letters=n, botx=150 * 64, sun_t=150 * (n == 3))             # (the gulls', when they are all lit by it, is the SUNDAY SET's to say)
    for fed in (0, 1, 3):
        go(2.2, at(130, 560), shoal_t=1, fed=fed)
        go(2.6, shoal, fed=fed)
    go(3, hit("EYE"))
    go(6, hit("EYE"), whale=1)                                                           # it blows
    go(3, hit("BOOM", 0, (135, 580)))
    go(3, hit("BOOM", 1, (185, 580)))
    go(3, at(130, 560), sun_t=300, gulls=7)                                              # (its song under water, whatever the games before it did: on a CGA none of them took it there)
    # lost, and not
    go(4.4, floats(40), NEVER, fed=1)
    go(4.4, floats(280), NEVER, fed=2)
    go(4, floats(40), NEVER)
    go(4, floats(280), NEVER)
    go(4, floats(40), NEVER, safe_t=30)
    go(4, floats(280), NEVER, **(dict(ball=2, extra=1) if o.THIEVES else dict(ball=1)))   # (an extra ball is what three thieves are worth, and nothing says it while none goes)
    go(3, lambda S, f: dict(at(150, 560)(S, f), air=int(3.3 * rate)), NEVER)             # out of breath
    go(8, lambda S, f: dict(at(150, 560)(S, f), air=int(.4 * rate)), NEVER)
    # HANG EIGHT
    go(7, hit("MORAY"), got=31)
    go(3.5, at(160, 60), got=63, hang_t=300, turn=5.2)
    go(3, at(130, 560), got=63, hang_t=300, turn=2.2)
    go(6, hit("GONDOLA"), got=63, hang_t=200, pot=5)
    go(6, at(160, 60), got=63, hang_t=12, safe_t=28)
    # the end
    go(17, floats(280), NEVER, ball=3, score=268150)
    return out


class Player:
    """Who reads what is said to a ball that waits, and winds the throw to its whole now and then; else ochecks.py's own."""

    def __init__(self, S):
        self.S, self.a, self.wait, self.n = S, ffo2.otrace().ochecks.Auto(S, SEED, .15, True), 0, 0

    def keys(self, over):
        S = self.S
        k = [self.a.keys() for _ in range(PER)][-1]
        if S.state == o.ST_WAIT:
            self.wait += 1
            s = self.wait * PER / S.K["TENTH"] / 10 - (7.6 if self.n == 0 else 3.2)
            return L if 0 <= s < (1.2 if self.n % 2 == 0 else .5) else 0
        if self.wait:
            self.wait, self.n = 0, self.n + 1
        return k if over is None else over


def story(card):
    """-> [an image: (its keys, the words staged before it or None)]"""
    rate = RATE[card]
    S = ffsurf.sim(card)
    S.reset(SEED)
    P, plan, out, at, i, over, k0 = Player(S), stages(rate), [], int(12 * rate / PER), 0, None, 0
    while plan or i < at:
        f = None
        if i == at:
            secs, make, over = plan.pop(0)
            f = make(S)
            put(S, f)
            k0, at = i, i + int(secs * rate / PER)
        since = i - k0
        k = P.keys(None if not k0 or since > 26 and over != NEVER else over if isinstance(over, int) and 2 <= since < 7 else 0)
        for _ in range(PER):
            S.step(k)
        out.append((k, f))
        i += 1
        if S.state == o.ST_OVER and i > at:
            break
    return out


# --------------------------------------------------------------------------
# the rule
# --------------------------------------------------------------------------
def pack(dots):
    return ffdmd.pack([v for r in dots for v in r])


class Rule:
    """The model and oshow.Show, an image at a time, and the canvases they name."""

    def __init__(self, card):
        self.osh = SH.module("oshow", "oshow.py")
        self.S, self.rate = ffsurf.sim(card), RATE[card]
        self.S.reset(SEED)
        self.show = self.osh.Show(o, self.S, self.rate, self.osh.sounds(), lines=self.osh.card_lines(T.card_desc(card)))
        self.blob = SH.pages_blob()
        self.clips = {n: ffdmd.load(SH.DIR / "clips" / (n + ".json"))[1] for n in SH.CLIPS}
        self.memo, self.use = {}, {}

    def used(self, page):
        if page not in self.use:
            got = []
            for lit in (True, False):
                ffpages.draw(self.blob, SH.PAGE_ORDER.index(page), lambda c: got.append(c) or 1, lit)
            self.use[page] = sorted(set(got))
        return self.use[page]

    def canvases(self, page):
        val = {c: self.show.value(page, CODE[c]) for c in self.used(page)}
        key = page, tuple(sorted((c, str(v)) for c, v in val.items()))
        if key not in self.memo:
            self.memo[key] = [pack(ffpages.draw(self.blob, SH.PAGE_ORDER.index(page), val.get, lit)) for lit in (True, False)]
        return self.memo[key]

    def clip_end(self, name):
        return pack_(self.clips[name][-1])

    def stage(self, f):
        put(self.S, f)
        w = self.show
        w.msg = w.then = None
        w.turn, w.hint = int(f["turn"] * self.rate), f["hint"]
        w.pot, w.score = self.S.pot, self.S.score

    def steps(self, keys):
        evs = []
        for _ in range(PER):
            self.S.step(keys)
            self.show.step(keys)
            evs += self.S.ev
        return evs

    def image(self, cam=None, hears=True):
        im = self.show.image(cam, hears)
        return dict(page=im["page"], clip=im["clip"], both=self.canvases(im["page"]), dots=pack_clip(self.clips, im["clip"]), heard=self.show.heard())


def pack_clip(clips, c):
    return pack_(clips[c[0]][c[1]]) if c else None


def pack_(b):
    return bytes(b)


def tell(card):
    """The game on the host, and what it meets."""
    r = Rule(card)
    V, met, n = r.osh.View(), set(), 0
    play = story(card)
    for k, f in play:
        if f:
            r.stage(f)
        for e in r.steps(k):
            met.add(("event", o.EV_NAMES[e >> 8]))
        cam = V.image(r.S, o, r.show.clip())
        if r.S.state == o.ST_WAIT:                 # (the engine's view then: ffocw.inc ffow_view)
            cam = 6
        im = r.image(int(cam * (1.5625 if card == "herc" else 1)))
        met.add(("page", im["page"]))
        if im["clip"]:
            met.add(("clip", im["clip"][0]))
        h = im["heard"]
        met |= {("effect", h[q]) for q in ("fx", "after") if h[q]}
        met |= {("sting", h["sting"])} if h["sting"] else set()
        met.add(("song", r.show.song, h["fit"]))
        n += 1
    lost = wanted(r) - met
    print("%s: %d images (%.0f s); not met: %s" % (card, n, n * PER / RATE[card], ", ".join(sorted(" ".join(map(str, w)) for w in lost)) or "nothing"))
    return not lost


# (with a best of 0 a game's end is always the new best, and attract's own three pages are ffo4.py's)
ELSEWHERE = {"atitle", "atplay", "athelp"}


def wanted(r):
    q = r.osh
    w = {("event", n) for n in o.EV} | {("page", p) for p in SH.PAGE_ORDER if p not in ELSEWHERE} | {("clip", c) for c in SH.CLIPS}
    w |= {("effect", e) for e in r.show.sounds[1]} | {("sting", s) for s in q.STINGS.values() if s}
    w |= {("song", s, d) for s in (q.TABLE, q.HANG, q.SUN) for d in (0, 1)}
    return w if o.THIEVES else {v for v in w if v[1].lower() not in THIEFS}


THIEFS = set("steal away caught caught4 thief extra xball ball".split())       # (what only a gull with an ice cream brings about, and the ball that three of them are worth: none goes, osim.THIEVES)


# --------------------------------------------------------------------------
# the guest
# --------------------------------------------------------------------------
WORDS = dict(waves="ffs_wave", wavef="ffs_wavef")
LONG = {"score"}


class Rig:
    """A replay held image by image: tgo = 3, an input at a time (ffs3.py's)."""

    def __init__(self, ui, card):
        self.g = g = (ffo1 if card == "vga" else ffo1c).Game(ui, card)
        g.start()
        m = self.m = g.m
        g.setting("Digit1", A["FFS_RATE2"], False)
        ffo2.begin(g, SEED)
        m.bp_exec()
        # what a new game's hook does, which the test build's reset leaves (ffo_newgame)
        self.put("ffow_z0", bytes(g.e["ffow_z1"] - g.e["ffow_z0"]))
        self.put("ffow_m", b"\xff"); self.put("ffow_then", b"\xff"); self.put("ffg_lit", b"\0"); self.put("ffe_fit", b"\0"); self.put("ffe_in", b"\0")
        self.put("ffe_ti", b"\0\0"); self.put("ffe_tn", struct.pack("<H", 255))
        self.heard = g.at("..@ff_t_heard")

    def put(self, n, b, off=0):
        self.m.write(self.g.eat(n) + off, b)

    def look(self):
        """The model's words and the show's, in two reads (a read is a round trip: a word at a time they were half of the row)."""
        e = self.g.e
        self.seen = [(a, self.m.read(self.g.ebase + a, b - a)) for a, b in ((e["ffo_z0"], e["ffo_z1"]), (e["ffow_z0"], e["ffow_z1"]))]

    def w(self, n, k="H"):
        a, size = self.g.e[n], struct.calcsize("<" + k)
        for at, b in self.seen:
            if at <= a and a + size <= at + len(b):
                return struct.unpack_from("<" + k, b, a - at)
        return struct.unpack("<" + k, self.m.read(self.g.ebase + a, size))

    def stage(self, f):
        for n, v in f.items():
            if n in ("turn", "hint", "loose"):
                continue
            v = v if isinstance(v, list) else [v]
            self.put(WORDS.get(n, "ffs_" + n), struct.pack("<%d%s" % (len(v), "I" if n in LONG else "H"), *(q & (0xFFFFFFFF if n in LONG else 0xFFFF) for q in v)))
        self.put("ffow_turn", struct.pack("<H", int(f["turn"] * RATE[self.g.card]))); self.put("ffow_hint", bytes([f["hint"]]))
        self.put("ffow_m", b"\xff"); self.put("ffow_then", b"\xff")
        self.put("fin_on", bytes([3 | f["got"] << 2 & 0xFF])); self.put("fin_new", b"\xff")
        x, y, vx, vy = f["loose"]                      # (OSim.loose's)
        self.put("ffs_x", struct.pack("<iihh", x, y, vx, vy)), self.put("ffo_easy", bytes(4))
        for n in ("fx", "fy", "state", "clip", "hold", "reg"):
            self.put("ffs_" + n, b"\0\0")
        self.put("ffs_wet", struct.pack("<H", ffsurf.sim(self.g.card).depth(y)))
        self.put("ffp_rkey", struct.pack("<H", 0xFFFE))
        self.put("fin_band", b"\0"); self.put("fin_side", bytes(16)); self.put("fin_lo", b"\xff\xff")
        self.put("ffo_gline", struct.pack("<3H", *self.lines(f))) if "gx" in f else None

    def lines(self, f):
        """[ffo_gline], which the code keeps of where the gulls are: made as it makes it."""
        return [v - (17 * 64 - 1) >> 6 & 0xFFFF for v in f["gy"]]

    def image(self, keys):
        """One image: held as the engine has answered, its registers for the sound."""
        m = self.m
        self.put("ffe_tin", bytes([keys] * 2)); self.put("ffe_ti", b"\0\0")
        self.put("ffe_owe", b"\0")                 # (a replay takes its script's steps and pays none that were owed as it began)
        m.run()
        assert m.wait_stop(60) == "breakpoint", "an image never ended (%s)" % m.status()
        self.look()

    def state(self):
        return self.w("ffs_state") + self.w("ffs_x", "ii") + self.w("ffs_score", "i") + sum((self.w("ffs_" + n, k) for n, k in KEPT), ())


KEPT = [("got", "H"), ("gulls", "H"), ("clip", "H"), ("clipon", "H"), ("air", "H"), ("th", "H"), ("thk", "H"), ("pot", "H"), ("hang_t", "H"), ("sun_t", "H"), ("push_t", "H"), ("side", "h"), ("whale", "H"), ("ball", "H"),
        ("extra", "H"), ("nip", "H"), ("charge", "H"), ("gx", "3h"), ("gy", "3h"), ("seed", "H")]


def kept(S):
    out = (S.state, S.x, S.y, S.score)
    for n, _ in KEPT:
        v = getattr(S, n)
        out += tuple(v) if isinstance(v, list) else (v,)
    return out


def play(card, broken=None):
    import numpy as np
    script, r, names = story(card), Rule(card), SH.PAGE_ORDER
    k_, bank, songs, _, _ = SH.music()
    fxn, song = list(bank.sfx), [s.id for s in songs]
    d = T.card_desc(card)
    dl, most = 72 if card == "herc" else 48, RATE[card] // 8       # (a display's lines; half a second, in images)
    see = lambda q: (np.frombuffer(q, np.uint8)[:, None] >> np.array([6, 4, 2, 0]) & 3).ravel()      # noqa: E731
    whole = lambda cam, i: d["disp"][i][1] + dl + d["art"] - d["view"] <= cam <= d["disp"][i][1] - d["art"]      # noqa: E731
    bad = {q: [] for q in ("said", "clip", "loose", "view", "breath", "sound", "words")}
    lag, pages, clips, fx_met, mus_met, glass, never, hist, framed, was, runs = {}, {}, {}, {}, {}, [0, 0, 0], 0, [], {}, None, None
    longs = running = most_ = 0
    im = None
    last_cam, cut_at = None, -9
    parted, song_now, dresses, seenmsg, shot, before, tail = 0, "eightfeet", set(), 0, {}, None, 0
    with ffo2.boot(card) as ui:
        q = Rig(ui, card)
        g, m = q.g, q.m
        pic = (ffo1 if card == "vga" else ffo1c).Picture(card)
        spoil(g, broken)
        bss = g.vat("ffv_dbss")
        s0 = g.state()
        q.put("ffe_tin", bytes([script[0][0]] * 2)); q.put("ffe_tgo", b"\3")
        m.bp_exec(q.heard); m.run()                    # (the frame that was under way: none of the game's)
        assert m.wait_stop(60) == "breakpoint"
        for i, (keys, f) in enumerate(script):
            if f:
                r.stage(f)
                q.stage(f)
            r.steps(keys)
            q.image(keys)
            regs = m.regs()
            cam = q.w("ffe_cam")[0]
            S, W = r.S, r.show
            got, want = q.state(), kept(S)
            if got != want:
                parted += 1
                if parted == 1:
                    print("     THE GAMES PART at image %d (staged: %s): the model's %s, the guest's %s" % (i, f is not None, want, got))
                    break
            # A LONG IMAGE asks for no song and for none of what no event says (FLIPPER-SPEC 123.6, ffocs.inc): that is the next one's. And what is said has its time
            # go on in it only if a display was looked at, which is as the image had the time (ffow_tell: whoever asks first)
            if m.read(g.eat("ffe_long"), 1)[0]:
                longs += 1
                running += 1
                most_ = max(most_, running)
                if q.w("ffow_t") == q.w("ffs_t"):
                    im = r.image(cam, False)
                else:
                    im = dict(im, heard=r.show.heard()) if im else r.image(cam)
            else:
                running, im = 0, r.image(cam)
            # --- what is said
            page, rank, left, up, wait = q.w("ffow_m", "BBhHH")
            guest = (None if page == 255 else (names[page], rank, left, up, wait), q.w("ffow_turn")[0], q.w("ffow_side", "BB"), None if q.w("ffow_then", "B")[0] == 255 else names[q.w("ffow_then", "B")[0]])
            rule = (W.msg and (W.msg[0], W.msg[2], W.msg[1], W.msg[4], W.msg[5]), W.turn % (360 * r.rate), (W.side, W.hint % 6), W.then and W.then[0])
            if guest != rule:
                bad["said"].append((i, rule, guest))
            seenmsg += W.msg is not None
            # --- the words on the layer
            clip = m.read(g.eat("ffe_clip"), 1)[0]
            on, over = m.read(bss, 384), m.read(bss + 384, 384)
            hist = (hist + [im])[-41:]
            n_ = None
            if on in im["both"]:
                n_ = 0
            else:
                left_, todo = see(on), np.ones(1536, bool)
                for n, h in enumerate(reversed(hist)):
                    todo &= (see(h["both"][0]) != left_) & (see(h["both"][1]) != left_)
                    if not todo.any():
                        n_ = n
                        break
            lag[n_] = lag.get(n_, 0) + 1
            if n_ is None or n_ > most:
                never += n_ is None
                if n_ is None and never in (1, 40):
                    dots = lambda b: ["".join(" .+#"[b[16 * y + c // 4] >> (6 - 2 * (c % 4)) & 3] for c in range(64)) for y in range(24)]      # noqa: E731
                    print("     image %d: the layer has dots of no page of the last forty images; it, and %s\n%s" % (
                        i, im["page"], "\n".join("       |%s|%s|" % v for v in zip(dots(on), dots(im["both"][0])))))
                bad["words"].append((i, im["page"], n_))
            else:
                p = hist[-1 - n_]["page"]
                pages[p] = pages.get(p, 0) + 1
            # --- the clip: which, how far, and over what
            ends = card == "vga" and not im["clip"] and clip != 0xFF and m.read(g.eat("ffow_end"), 1)[0]
            if ends:                               # (A VGA HAS THE LAST PICTURE OF A CLIP STAND, whatever the ball does by then: ffocw.inc ffow_clipq. That one, and for so long)
                tail += 1
                if tail > 44 or over != r.clip_end(SH.CLIPS[clip]):
                    bad["clip"].append((i, "the end of " + SH.CLIPS[clip], tail))
            else:
                tail = 0
            if (im["clip"] or clip != 0xFF) and not ends:
                if clip != 0xFF and not (S.state == o.ST_HOLD and S.hold != o.H_SHUT or S.state == o.ST_OVER or S.state == o.ST_CARRY and S.path == o.P_FLAT):
                    if not (hist[-2:-1] and hist[-2]["clip"]):               # (its last image may be the one the ball was let go in: the VGA's long image)
                        bad["loose"].append((i, SH.CLIPS[clip]))
                may = [h["dots"] for h in hist[-3:] if h["clip"]]
                if clip == 0xFF or over not in may:
                    bad["clip"].append((i, im["clip"], None if clip == 0xFF else SH.CLIPS[clip]))
                else:
                    clips[SH.CLIPS[clip]] = clips.get(SH.CLIPS[clip], 0) + 1
            # --- the view over it
            if im["clip"]:
                c, on_ = im["clip"][0], S.clipon
                if not runs or runs["c"] != c or i - runs["at"] > 1 + most_:
                    far = max(d["disp"][on_][1] + dl + d["art"] - d["view"] - cam, cam - (d["disp"][on_][1] - d["art"]), 0)
                    runs = dict(c=c, n=0, there=0, at=i, way=(far // d["cam1"]["up"] + 3 + d["cam1"]["turn"]) * (far > 0))      # (and the camera's own wait before it turns round)
                    framed.setdefault(c, []).append(runs)
                runs["n"] += 1
                runs["at"] = i
                ok = whole(cam, on_)
                runs["there"] += ok
                if not ok and runs["n"] > runs["way"]:
                    back = S.state == o.ST_HOLD and S.timer <= PER * (abs(q.w("ffe_bcy", "h")[0] - cam - d["view"] // 2) // d["cam1"]["up"] + 4)
                    if not back:
                        bad["view"].append((i, c, im["clip"][1], cam))
            else:
                runs = None
            if S.state == o.ST_WAIT and S.charge > PER * 12 and not whole(cam, 0):
                bad["breath"].append((i, cam))
            # --- the glass, two looks in five: a display that stands
            if last_cam is not None and abs(last_cam - cam) > 60:      # (the staging puts the ball at the table's other end: that image is late, and the one before it stands a
                cut_at = i                                             # refresh more, so what is looked at is not yet this view)
            last_cam = cam
            if i % 5 < 2 and i - cut_at > 3:
                st = g.state()
                now = (on if clip == 0xFF else over, clip, cam, m.read(g.vat("fd_nd"), 1)[0], m.read(g.vat("ffv_dcur"), 1)[0], m.read(g.vat("ffv_dnone"), 1)[0])
                if i % 5 and now == was and not now[3] and not now[5]:
                    b = ffs3.look(pic, g, m, card, st, now)
                    if b is not None:
                        glass[0] += 1
                        # (A dot or two under one of the shoal, which swims over the television on a VGA: what is written of a display while a
                        # thing is there comes with it as it leaves - ffloose.inc ffv_lstale)
                        swims = card == "vga" and 0 < b <= 2 and (st.get("loose") or [None] * 5)[4]
                        glass[2] += bool(swims)
                        b = 0 if swims else b
                        glass[1] += b > 0
                        if b and glass[1] <= 3:
                            g.shot("o3-%s-glass%d.png" % (card, glass[1]))
                            print("     THE GLASS at image %d (%s): %d of the display's dots are not the layer's" % (i, im["page"], b))
                was = now
            if os.environ.get("FF_SHOTS"):
                if im["page"] != before and im["page"] not in shot and not im["clip"]:
                    shot[im["page"]] = i + 10
                before = im["page"]
                if i in shot.values() or im["clip"] and im["clip"][1] in (6, 9, 20):
                    g.shot("o3-%s-%s.png" % (card, "%s%d" % im["clip"][:2] if im["clip"] else im["page"]))
            # --- the sound
            fx, bh, sting, cut = regs["bx"] & 255, regs["bx"] >> 8 & 255, regs["si"] & 255, regs["si"] >> 8 & 255
            late = regs["di"] & 255
            guest = dict(fx=None if fx == 0xFF else fxn[fx], prio=bh & 7 if fx != 0xFF else 0, after=None if late == 0xFF else fxn[late], sting=None if sting == 0xFF else song[sting],
                         cut=None if cut == 0xFF else "back" if song[cut] == "eightfeet" else song[cut], fit=regs["ax"] >> 8 & 255)
            h = im["heard"]
            if guest != h and i:                       # (the first image says which song it is)
                bad["sound"].append((i, {z: (h[z], guest[z]) for z in h if h[z] != guest[z]}))
            for z in ("fx", "after"):
                if guest[z]:
                    fx_met[guest[z]] = fx_met.get(guest[z], 0) + 1
            for z in ("sting", "cut"):
                if guest[z]:
                    mus_met[z + " " + guest[z]] = mus_met.get(z + " " + guest[z], 0) + 1
            if h["cut"]:
                song_now = "eightfeet" if h["cut"] == "back" else h["cut"]
            dresses.add((song_now, guest["fit"]))
            if broken and max(map(len, bad.values())) > 40:      # (it has been seen)
                break
        m.bp_exec()
        s1 = g.state()
    n = len(script)
    print("==== %s: %d images of one game, the rule's and the guest's (%d apart); %d frames, %d late" % (card, n, parted, s1["frames"] - s0["frames"], s1["miss"] - s0["miss"]))
    print("     %d of them long, whose show is the next one's, %d running at the most" % (longs, most_))
    say = lambda t, z: print("     %s: %d images not the rule's%s" % (t, len(bad[z]), " (image, the rule's, the guest's): %s" % bad[z][:4] if bad[z] else ""))      # noqa: E731
    say("what is said, its time, the turns and the side", "said")
    print("     the words: %d of the %d pages met; behind by so many images: %s; over half a second in %d: %s" % (
        len(pages), len(names) - len(ELSEWHERE), {z: v for z, v in sorted(lag.items(), key=lambda v: (v[0] is None, v[0] or 0))}, len(bad["words"]), bad["words"][:8]))
    say("the clips", "clip")
    print("     a clip over a loose ball: %d images%s" % (len(bad["loose"]), " %s" % bad["loose"][:6] if bad["loose"] else ""))
    print("     the view: images of a clip with its display whole and its frame round it: %s" % ", ".join("%s %s" % (c, " ".join("%d/%d" % (v["there"], v["n"]) for v in w)) for c, w in framed.items()))
    print("     ...not whole, and neither on the way there nor back: %d%s; the breath's bars cut: %d" % (len(bad["view"]), " %s" % bad["view"][:6] if bad["view"] else "", len(bad["breath"])))
    print("     the glass: %d looks at a display that stands, %d not the layer's, %d with a dot or two under the shoal" % tuple(glass))
    say("the sound", "sound")
    print("     %d effects of %d heard, %s; the songs' dresses %s" % (len(fx_met), len(fxn), mus_met, sorted(dresses)))
    miss = sorted(set(names) - set(pages) - ELSEWHERE) + sorted(set(fxn) - set(fx_met)) + sorted(set(SH.CLIPS) - set(clips))
    miss = [v for v in miss if o.THIEVES or v not in THIEFS]
    print("     never met: %s" % (", ".join(miss) or "nothing"))
    return (not parted and longs * 4 <= n and most_ <= 8 and not any(bad[z] for z in ("said", "loose", "view", "breath", "sound")) and len(bad["clip"]) <= 8 and not glass[1] and glass[0] > 100 and glass[2] * 50 <= glass[0] and len(bad["words"]) <= n // 150 and never <= 2
            and not miss and len(dresses) == 6)


def spoil(g, broken):
    """One thing of the guest's wrong on purpose."""
    m = g.m
    if broken == "page":                               # a page's number one on, where the state chooses it
        a = g.eat("ffow_page")
        b = m.read(a, 700)
        m.write(a + b.index(bytes([0xB0, SH.N["FFWP_GULLS"]])) + 1, bytes([SH.N["FFWP_BLIMP"]]))
    elif broken == "side":                             # the two displays' change six lines wider
        a = g.eat("ffow_tell")
        b = m.read(a, 300)
        m.write(a + b.index(b"\x83\xE8\x0C") + 2, b"\x18")
    elif broken == "clip":                             # a clip's clock from the event, a tenth late
        a = g.eat("ffow_clipq")
        b = m.read(a, 80)
        m.write(a + b.index(b"\x29\xD0"), b"\x90\x90")
    elif broken == "view":                             # a clip's camera says nothing: the ordinary one
        m.write(g.eat("ffow_clippl"), b"\xF9\xC3")
    elif broken == "dress":                            # the sea's dress at once
        a = g.eat("ffos_sound")
        b = m.read(a, 500)
        m.write(a + b.index(bytes([0xB0, 9, 0xF6, 0x26])) + 1, b"\x01")
    elif broken == "after":                            # what should wait is played
        a = g.eat("ffos_sfx")
        m.write(a + m.read(a, 20).index(b"\xF6\xC6\x40") + 2, b"\0")


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("cards", nargs="*", default=["vga", "cga", "herc"])
    ap.add_argument("--story", action="store_true")
    ap.add_argument("--break", dest="broken", choices=("page", "side", "clip", "view", "dress", "after"))
    a = ap.parse_args()
    if a.story:
        return 0 if all([tell(c) for c in a.cards]) else 1
    ffo2.build()
    ok = all([play(c, a.broken) for c in a.cards])
    print("ok" if ok else "FAILED")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
