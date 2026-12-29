#!/usr/bin/env python3
"""EIGHT WAYS' SHOW, the rule in Python: what the two displays say and when, which clip plays and on which, what is heard.

    python3 docs/plans/floppy-flipper/surf/oshow.py               # --selfcheck: the model's own games, played through it at the three rates (about a minute)
    python3 docs/plans/floppy-flipper/surf/oshow.py --quick       # one of them

It is the web page's (play/play.src.html: displays, events, follow, dress; and play/otable.js's `say`), in whole steps of the model (model/osim.py) and at any of its rates, on
../esc/eshow.py's terms: a Show is told every step after it is done (`step`), then every image (`image`, then `heard`). The engine's port is apps/flipper/ffocw.inc and ffocs.inc, held to this by
tests/flipper/ffo3.py. The words are clips/owords.json's, the clips clips/'s, the sounds
music/sfx.map's.

TWO DISPLAYS, ONE CANVAS. The page's two say different things: the blimp's what to do next, the television's its own face. The engine has one canvas for both (FLIPPER-SPEC 55), and that is
enough: they are 372 lines apart and the view is 200, so no view has any of both, and between them it goes 171 lines with neither (its top from 61 to 231). So the canvas is THE ONE THE
VIEW IS COMING TO: it changes over as the view's middle crosses the table's (`side`), out of sight, some twenty images before the other is seen. `image()` gives both, and `page`, the one to
draw. A message, a clip and the game's end are on both.

CLIPS PLAY ONLY WHILE THE MODEL HOLDS THE BALL, and say how far they are by the model's own count, so none is late and none is cut. `ride` has no hold and is not here.
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path[:0] = [os.path.join(HERE, "model"), os.path.join(HERE, "music")]

UP, DOWN = 0, 1                                        # the blimp's, the television's: the model's `clipon`
FINS = ["BLUE FIN", "ORANGE FIN", "RED FIN", "DUCK FIN", "GREEN FIN", "A PADDLE"]
TABLE, HANG, SUN = "eightfeet", "thirdwave", "sundayset"
# event: a page, its half seconds, its rank. What depends on more is in Show.event
SAYS = dict(THROW=("throw", 3, 4), HANGEND=("whatride", 5, 7), TOSS=("upstairs", 3, 3), AGAIN=("again", 4, 5), KNOCK=("knock", 4, 4), DROP=("lookout", 2, 2), SPLAT=("splat", 4, 3), CLEAN=("clean", 3, 3),
            AWAY=("away", 3, 3), EXTRA=("extra", 5, 8), BOTTLE=("bottle", 4, 2), STIR=("stir", 4, 4), JACKPOT=("overbord", 4, 7), GOLD=("treasure", 3, 5), PEARL=("apearl", 3, 5), RIDE=("riding", 3, 5),
            SPOUT=("blows", 4, 5), SAVED=("saved", 4, 8), BALL=("xball", 4, 9))
CLEARS = ("LAUNCH", "HANG", "HANGEND", "SUN", "SAVED", "LOST", "FLAT", "GAMEOVER")
WAITING = ("saved", "lost0", "lost1", "breath", "xball", "whatride")                   # what is still said over a ball that waits
STINGS = dict(FIN="s_fin", SPOUT="s_fin", JACKPOT="s_fin", HANG="s_hang", SUN="s_sun", HANGEND="s_calm", SUNEND="s_calm", LOST="s_lost", GAMEOVER="s_over", BALL=None)    # the step's last wins
ATTRACT = ("atitle", "atplay", "open2", "open3", "high", "athelp")                     # 3 s each, by turns; `high` is the name again until there is one
GRACE = 3                                              # seconds a message waits, at most, for a view that has a display in it
LINES = (54, 238, 140, 152)                            # the last top line of a view with a frame's worth of the blimp's display in it, the first with as much of the television's; and
#                                                        half way between, less six and more six: `card_lines` has another card's
LAMPS = ["fin%d" % i for i in range(6)] + ["air%d" % i for i in range(8)] + ["bulb%d" % i for i in range(8)] + ["gull%d" % i for i in range(3)]      # apps/flipper/ffocb.inc FFOL_*


def card_lines(d):
    """LINES for a card, off tools/fftable.py card_desc's numbers."""
    a, b = d["disp"][0][1] + (72 if d["view"] > 200 else 48) - d["art"], d["disp"][1][1] + d["art"] - d["view"]
    return a, b, (a + b) // 2 - 6, (a + b) // 2 + 6


def groups():
    """ATTRACT'S LAMPS, a group's step every so many images (../sim/ATTRACT.md's rule and engine). What the view has of them is half: the airship's and the gulls' are in the sky,
    his fins' and the breath's round the television. He dreams that he finds his fins (FLIPPER-SPEC 120.13), so theirs fill one by one."""
    sys.path.insert(0, os.path.join(os.path.dirname(HERE), "sim"))
    import ffattract as A
    run = lambda n, k: [LAMPS.index("%s%d" % (n, i)) for i in range(k)]                                           # noqa: E731
    out = [("HIS FINS", 8, run("fin", 6), A.masks("fill", 6), "found one by one, and then lost again"),
           ("THE AIRSHIP'S BULBS", 4, run("bulb", 8), A.masks("chase", 4), "one in four, round her"),
           ("THE GULLS", 8, run("gull", 3), A.masks("chase", 3), "one after another round the sky"),
           ("BREATH", 8, run("air", 8), A.masks("fill", 8)[::-1], "eight bubbles go, the last first, and come again")]
    out[1] = out[1][:3] + ([m | m << 4 for m in out[1][3]],) + out[1][4:]
    gs = [dict(name=n, period=p, phase=0, lamps=ls, steps=st, why=w) for n, p, ls, st, w in out]
    A.choose_phases(gs)
    for rank, g in enumerate(sorted(gs, key=lambda g: (sum(A.changes(g["steps"])) / len(g["steps"]) / g["period"], len(g["lamps"])))):
        g["pay"] = rank + 1                            # (first set the cheapest first)
    assert sorted(x for g in gs for x in g["lamps"]) == list(range(len(LAMPS))), "a lamp in no group, or in two"
    return gs


def chunk():
    """FFC_ATTRACT: the show, then the count of its pages, which are the table's own (FFAP_OWN)."""
    g = groups()
    import ffattract as A
    return A.compile_chunk(g) + bytes([0x80 | len(ATTRACT)])


def sounds():
    """music/sfx.map and bank.bmb -> (a row's name -> (its effect or None, a family's first argument or None, what plays after or None), an effect -> its priority)."""
    import osfx
    bank = osfx.M.parse_bank(osfx.O.BANK)
    rows = {r[0]: (r[2], r[3], dict(w.partition("=")[::2] for w in r[5].split(",")).get("after")) for r in osfx.load_map(bank)}
    return rows, {n: x.prio for n, x in bank.sfx.items()}


class Show:
    def __init__(self, osim, S, rate, sounds=None, high=0, lines=LINES):
        self.o, self.S, self.rate, self.sounds, self.high, self.lines = osim, S, rate, sounds, high, lines
        self.reset()

    def reset(self):
        self.msg = self.then = None                    # [page, steps left, rank, figures, steps up, steps it has waited]; what is said when the clip is over
        self.turn, self.t, self.over, self.hint = 0, self.S.t, 0, 0      # (hint: how many hints there have been, so that each time it is another)
        self.beat, self.prev, self.side, self.want, self.fit, self.song = False, 0, UP, 0, 0, TABLE
        self.puff = self.breath = self.nip = self.frame = 0
        self.pot, self.score, self.clip_, self.rang, self.secs = self.S.pot, self.S.score, None, None, 0
        self.ask()

    def ask(self):
        """(an image's sounds begin)"""
        self.out = dict(fx=None, prio=0, after=None, sting=None, cut=None)

    # ------------------------------------------------------------------------------------------------------------------ what is heard --
    def fx(self, row, a=0):
        if not self.sounds:
            return
        name, fam, after = self.sounds[0][row]
        if after:
            self.out["after"] = after
        if name is None:
            return
        if fam is not None:
            name = "%s%d" % (re.sub(r"\d+$", "", name), a)
        p = self.sounds[1][name]
        if p >= self.out["prio"]:                      # of an image's the highest, the later of two equal
            self.out.update(fx=name, prio=p)

    def music(self, gone):
        """Which song this state wants, and in which dress. A cut and its dress go out together."""
        S, o = self.S, self.o
        song = HANG if S.hang_t else SUN if S.sun_t else TABLE
        deep = S.state == o.ST_PLAY and S.wet == 2 or S.state == o.ST_HOLD and S.y > 320 * 307 or S.state == o.ST_CARRY and S.path == o.P_FLAT
        self.want = self.want + gone if deep else 0
        self.fit = 1 if self.want > 18 * self.rate // 100 else 0
        if S.state == o.ST_OVER:                       # the tide has gone out: the table's own, as it is heard from below. Attract's too
            song, self.fit = TABLE, 1
        if song != self.song:
            self.out["cut"] = "back" if song == TABLE else song
            self.song = song

    # -------------------------------------------------------------------------------------------------------------------------- a step --
    def step(self, keys):
        """A step is done, with these keys."""
        S, o, K = self.S, self.o, self.S.K
        k3 = o.K_LEFT | o.K_RIGHT
        down, up = keys & ~self.prev & k3, self.prev & ~keys & k3
        self.prev = keys
        if S.state != o.ST_OVER:
            if down & o.K_LEFT:
                self.fx("KEY_LEFT")
            if down & o.K_RIGHT:
                self.fx("KEY_RIGHT")
            if up and not down:
                self.fx("KEY_UP")
        for v in S.ev:
            self.event(o.EV_NAMES[v >> 8], v & 255)
        self.pot, self.score = S.pot, S.score

    def ears(self, hears=True):
        """What no event says is asked ONCE AN IMAGE, behind all that its events said (it was once a step, which the 8088 has no time for)."""
        S, o, K = self.S, self.o, self.S.K
        c = self.clip()
        if hears:
            self.asked(c)
        if self.then and S.state != o.ST_HOLD and self.clip_:      # the clip is over: what is said of it
            self.say(*self.then)
            self.then = None
        self.clip_ = c

    def asked(self, c):
        S, o, K = self.S, self.o, self.S.K
        puff = 1 + min(5, 6 * S.charge // K["PULL_MAX"]) if S.state == o.ST_WAIT and S.charge else 0
        if puff > self.puff:
            self.fx("BREATH", puff - 1)
        self.puff = puff
        left = -(-S.air // self.rate) if S.state == o.ST_PLAY and S.wet == 2 and S.y > S.T["breath"] else 9
        if left < self.breath and 1 <= left <= 3:
            self.fx("AIR", left)
        self.breath = left
        if S.nip > K["NIP"] // 4 >= self.nip:
            self.fx("EDGE")
        self.nip = S.nip
        t = S.hang_t or S.sun_t
        if t != self.secs and 0 < t <= 50 and t % 10 == 0:
            self.fx("LAST")
        self.secs = t
        if c and (not self.rang or c[:2] != self.rang[:2]):
            row = "%s@%d" % c[:2]
            if self.sounds and row in self.sounds[0]:
                self.fx(row)
        self.rang = c

    def event(self, n, a):
        S, o = self.S, self.o
        x = 5 if S.hang_t else 1
        if n == "GAMEOVER":
            self.beat, self.over = S.score > self.high, S.t
        if n == "BREAKS" and self.msg and self.msg[0] == "bigone":
            self.msg = None
        self.fx(n, a)
        if n in STINGS:
            self.out["sting"] = STINGS[n]
        if n in CLEARS:
            self.msg = self.then = None
        if n in SAYS:
            f = dict(THROW=5000 * x, KNOCK=25000 * S.pot, CLEAN=2500 * x, JACKPOT=25000 * self.pot * x, GOLD=3000 * S.golds * x, PEARL=3000 * S.pearls * x,
                     RIDE=10000 * S.rides * (2 if S.sun_t else 1) * x, SPOUT=25000 * S.spouts * x).get(n)
            self.say(*SAYS[n], figures={} if f is None else dict(POINTS=f))
        elif n == "MORE":
            self.say("more", 3, 4, dict(FIN=FINS[a], POINTS=1000 * x))
        elif n == "FIN" and S.got != 63:
            self.say("fin", 5, 6, dict(FIN=FINS[a], POINTS=25000 * x))
        elif n == "LIT" and S.gulls != 7 and S.gulls:
            self.say("lit", 3, 3, dict(N=bin(S.gulls).count("1")))
        elif n == "SUNEND" and S.got != 63:
            self.say("calm", 4, 5)
        elif n == "CAUGHT" and S.caught != 3:
            v = dict(POINTS=(S.score - self.score) // 1000 * 1000)
            self.say(*(("caught", 4, 6, dict(v, N=3 - S.caught)) if S.caught < 3 else ("caught4", 3, 6, v)))
        elif n == "SWELL" and a == 2 and not S.sun_t and not (self.msg and self.msg[0] == "mail1"):
            self.say("bigone", 6, 3)
        elif n == "TURN" and not self.msg and S.state == o.ST_PLAY:
            self.say("current", 3, 1)
        elif n == "SHOAL":
            hungry = [w for b, w in ((1, "PELICAN"), (2, "BOY")) if not S.fed & b]
            self.say(*(("shoal", 4, 2, dict(WHO=hungry[0])) if hungry else ("shoalup", 4, 2, dict(POINTS=10000 * x))))
        elif n == "FED" and a < 3:
            self.say(*(("fed%d" % a, 4, 4) if a < 2 else ("fed2", 3, 4, dict(POINTS=10000 * x))))
        elif n == "LETTER":
            self.say("mail%d" % a, 4, 5, dict(POINTS=50000 * x) if a == 2 else {})
        elif n == "SCOOP":
            self.then = ("abite" if a else "goodbird", 3, 5)
        elif n == "LOST":
            self.say(("lost0", "lost1", "breath")[a], 4, 8)

    def say(self, page, half, rank, figures=None):
        """The newest message takes the place of the one that is up, unless that ranks higher and has not been up a second."""
        m = self.msg
        if m and m[2] > rank and m[4] < self.rate:
            return
        self.msg = [page, int(half * self.rate / 2 + .01), rank, figures or {}, 0, 0]

    # ------------------------------------------------------------------------------------------------------------------------ an image --
    def clip(self):
        """-> (its name, its frame from 0, its display), or None: the clip the model says it holds the ball for."""
        S, o, K = self.S, self.o, self.S.K
        if not S.clip:
            return None
        name = o.CLIP_NAMES[S.clip]
        if S.state == o.ST_HOLD:
            gone = K["HOLD"][S.hold] - S.timer
        elif S.state == o.ST_CARRY:                    # `flat`, as it is carried down
            legs = K["WAYS"][S.path]
            gone = sum(g[0] for g in legs[:S.leg]) + legs[S.leg][0] - S.legn
        else:
            gone = S.t - self.over
        n = FRAMES[name]
        f = gone * 12 // self.rate
        if f >= n and S.state == o.ST_OVER:
            return None
        return name, min(max(f, 0), n - 1), S.clipon

    def image(self, cam=None, hears=True):
        """hears: or not, in an image of the port's that ran long: what no event says is the next one's to ask, and the song. cam: the view's top line (`lines` are of the same lines: the world's, or a card's), or None: by where the ball is.
        -> dict(up, down: a page's name on each; side; page: the one to draw; clip): what stands at the end of this image, the pages behind the clip."""
        S, o = self.S, self.o
        gone, self.t = S.t - self.t, S.t
        self.ears(hears)
        if hears:
            self.music(gone)
        clip = self.clip_
        top = S.y // 307 - 100 if cam is None else cam
        l = self.lines
        self.side = UP if top < l[2] else DOWN if top > l[3] else self.side
        m = self.msg
        if m and not clip and not (self.then and S.state == o.ST_CARRY):
            if top <= l[0] or top >= l[1] or m[5] >= GRACE * self.rate:                        # (there is some of a display in the view, a frame's worth and more; or it has waited long enough)
                m[1] -= gone
            else:
                m[5] += gone
            m[4] += gone
            if m[1] <= 0:
                self.msg = None
                self.turn = 0
        if not clip:
            was = self.turn // self.rate % 10
            self.turn += gone
            if was < 7 <= self.turn // self.rate % 10:
                self.hint += 1
        a, b = self.which(UP), self.which(DOWN)
        return dict(up=a, down=b, side=self.side, page=(a, b)[self.side], clip=clip)

    def which(self, side):
        """The page on a display."""
        S, o, m, rate = self.S, self.o, self.msg, self.rate
        if S.state == o.ST_OVER:
            four = (S.t - self.over) // (4 * rate)
            return ("newhigh", "over", "high")[four % 3] if self.beat else ("over", "high")[four % 2]
        if S.state == o.ST_WAIT:
            if S.charge:
                return "letgo" if S.charge >= S.K["PULL_MAX"] else "breathe"
            if m and m[0] in WAITING:
                return m[0]
            if S.ball > 1 or S.saved or S.score:
                return "hold"
            return ("open1", "open2", "open3")[self.turn * 5 // (12 * rate) % 3]
        if S.state == o.ST_HOLD and S.hold == o.H_SHUT:
            return "clam"
        if m and not (self.then and S.state == o.ST_CARRY):
            return m[0]
        s = self.turn // rate
        if S.hang_t:
            return ("hanging" if s % 8 < 5 else "board") if side == UP else ("hanging" if s % 8 < 3 else "stand")
        if side == DOWN and S.state == o.ST_PLAY and S.wet == 2 and S.y > S.T["breath"] and S.air <= 3 * rate:
            return "lowair"
        if S.sun_t:
            return ("sunday" if s % 8 < 6 else "stand") if side == UP else ("sunday" if s % 8 < 3 else "stand")
        if side == UP and S.th in (o.TH_GOES, o.TH_FLIES):
            return "thief"
        f = min(i for i in range(6) if not S.got >> i & 1)
        u = s % 10
        if side == UP:                                 # what to do; how it stands; a hint, another each time round
            if u < 4:
                return "go%d" % f
            if u < 7:
                return "stand"
            h = (["how%d" % f] if f > 1 else []) + ["gulls"] + (["blimp"] if S.got & 12 else [])
            return h[self.hint % len(h)]
        if u < 7:
            return "stand"
        deep = [i for i in range(2, 6) if not S.got >> i & 1]
        h = (["go%d" % deep[0]] if deep else []) + (["wreck"] if S.got >> o.BOAT & 1 else []) + (["sleeps"] if S.whale == 0 else ["stir"])
        return h[self.hint % len(h)]

    def value(self, page, name):
        """What {NAME} is on a page now: a number (with commas, for the long ones) or a word."""
        S, m, o = self.S, self.msg, self.o
        if m and page == m[0] and name in m[3]:
            v = m[3][name]
            return "{:,}".format(v) if name == "POINTS" else v
        if name == "POINTS":                           # `thief`: what it would pay now
            thk = S.thk if S.th == o.TH_FLIES else 0
            return "{:,}".format(1000 * (20 - ((thk * S.K["FLY_PAY"] + 32768) >> 16)))
        return dict(
            SCORE=lambda: "{:,}".format(S.score), HIGH=lambda: "{:,}".format(max(self.high, S.score if S.state == o.ST_OVER else 0)), BALL=lambda: min(S.ball, S.balls), BALLS=lambda: S.balls,
            FINS=lambda: 8 if S.hang_t else 2 + bin(S.got).count("1"), SECS=lambda: -(-S.air // self.rate) if page == "lowair" else ((S.hang_t or S.sun_t) + 9) // 10,
            LEFT=lambda: o.NEED[int(page[2:])] - S.blows[int(page[2:])], AIR=lambda: -(-S.air // self.rate), BREATH=lambda: max(1, self.puff),
            PUSH=lambda: "IN %d" % ((S.push_t + 9) // 10) if S.push_t else "PUSH", WAY=lambda: ">>>" if S.side > 0 else "<<<", FLOW=lambda: "> > > >" if S.side > 0 else "< < < <",
            PLUS=lambda: "+" if S.extra else "")[name]()

    def heard(self):
        """What the image that has gone asked of the sound: `fx` an effect and its `prio`, `after` one for when that is over, a `sting`, a `cut` to a song (or `back` to the table's own), and `fit`, the dress."""
        out = dict(self.out, fit=self.fit)
        self.ask()
        return out


FRAMES = {n: json.load(open(os.path.join(HERE, "clips", n + ".json")))["frames"] for n in ("gondola", "hang", "sunset", "spout", "gold", "pearl", "scoop", "hook", "flat", "gameover")}


# ====================================================================================================================== the check ==
class View:
    """The page's camera (play.src.html, `frame` and `frameclip`), an image a time: for the check, which wants to know what is seen."""
    def __init__(self):
        self.cam = 60.0

    def image(self, S, o, clip):
        y = S.y / 307.2
        if clip:
            Y = (432, 480) if clip[2] else (12, 60)
            lo, hi = max(0, Y[1] + 6 - 200), min(440, Y[0] - 6)
            p = 100 if clip[0] == "gondola" else y
            a, z = max(lo, p - 176), min(hi, p - 24)
            to = max(a, min(z, self.cam)) if a <= z else max(0, min(440, p - 100)) if S.state == o.ST_HOLD and S.timer < .55 * 140 else max(lo, min(hi, self.cam))
            self.cam += max(-15, min(15, to - self.cam))
        else:
            at = y + (max(-30, min(30, S.vy * .5 / 1.2 * .055)) if S.state == o.ST_PLAY else 0)
            to = at - 62 if at - self.cam < 62 else at - 138 if at - self.cam > 138 else self.cam
            self.cam += (to - self.cam) * .23
        self.cam = max(0.0, min(440.0, self.cam))
        return int(round(self.cam))


def run(job):
    """Games played by model/otrace.py's script (not `slow`: its very recordings) through a Show. -> what it met, what is wrong, some figures."""
    steps, rate, seed, slow = job
    import ochecks
    import osim as o
    words = json.load(open(os.path.join(HERE, "clips", "owords.json")))
    pages = {p["name"]: p["example"] for p in words["pages"]}
    wide, snd = words["widest"], sounds()
    S = ochecks.new_sim(rate, seed)
    A = ochecks.Auto(S, seed, .3 if slow else .15, not slow)
    W, V = Show(o, S, rate, snd, high=150000 if slow else 9999999), View()
    met, bad, begun, last, since, changes, seen, lives, unseen = set(), [], 1, None, 0, 0, 0, [], 0
    clipat, playing = None, TABLE
    stand = 0
    image = wait = 0
    for n in range(steps):
        if S.state == o.ST_OVER and S.t - W.over > 13 * rate:
            S.reset(n)
            begun += 1
            A = ochecks.Auto(S, seed + n, .4 if slow else .15 if begun % 3 else .4, begun & 1 == 1)
            W.reset()
            clipat = None
            playing = TABLE
        k = A.keys()
        if n % 1777 < 9:
            k |= (o.K_PLUNGE, 3, o.K_LEFT)[(n // 1777) % 3]
        wait = wait + 1 if S.state == o.ST_WAIT and not S.charge else 0
        if slow and 0 < wait < (8 if S.ball == 1 and not S.saved else 3) * rate:                 # (somebody who reads what is said to a ball that waits)
            k = 0
        S.step(k)
        W.step(k)
        met |= {("event", o.EV_NAMES[e >> 8]) for e in S.ev}
        if S.t % 4:
            continue
        image += 1
        clip = W.clip()
        cam = V.image(S, o, clip)
        m = W.msg
        i, h = W.image(cam), W.heard()
        # the clips: begun at their first frame, never back, played to the end; only while the ball is held
        if clip != clipat:
            if clip and (not clipat or clipat[0] != clip[0]) and clip[1] > 0:
                bad.append("%s begins at its frame %d" % (clip[0], clip[1]))
            if clipat and (not clip or clip[0] != clipat[0]) and clipat[1] < FRAMES[clipat[0]] - 1:
                bad.append("%s is cut at its frame %d" % clipat[:2])
            if clip and clipat and clip[0] == clipat[0] and not 0 <= clip[1] - clipat[1] <= 1:
                bad.append("%s goes from %d to %d" % (clip[0], clipat[1], clip[1]))
            clipat = clip
        if clip:
            met.add(("clip", clip[0]))
            if not (S.held_clip() or S.state == o.ST_CARRY and S.path == o.P_FLAT or S.state == o.ST_OVER):
                bad.append("%s plays over a loose ball" % clip[0])
        # the words
        for q in (i["up"], i["down"]):
            if q not in pages:
                bad.append("no page %s" % q)
                continue
            met.add(("page", q))
            for v in pages[q]:
                x = W.value(q, v)
                if len(str(x)) > wide.get(v, 9):
                    bad.append("%s: %s is %s, over %s characters" % (q, v, x, wide[v]))
        if not clip:
            show = (cam <= 54, cam >= 238)
            if show[i["side"]]:
                seen += 1
            if show[1 - i["side"]]:
                bad.append("the view is on the display the canvas is not (cam %d)" % cam)
            q = i["page"]
            if q != last:
                changes += 1
                if last is not None and since < rate * .4 // 4 and S.state == o.ST_PLAY:
                    lives.append(last)
                last, since = q, 0
            since += 1
        if W.msg is not m and m and m[1] > 0 and m[4] < rate // 2:
            unseen += 1
        # the sound
        for q in (h["fx"], h["after"]):
            if q:
                met.add(("effect", q))
        if h["sting"]:
            met.add(("sting", h["sting"]))
        if h["cut"]:
            playing = TABLE if h["cut"] == "back" else h["cut"]
        want = TABLE if S.state == o.ST_OVER else HANG if S.hang_t else SUN if S.sun_t else TABLE
        if playing != want:
            bad.append("%s plays and %s is wanted" % (playing, want))
        met.add(("song", playing, h["fit"]))
        stand += i["page"] == "stand"
    return met, bad, dict(rate=rate, images=image, games=begun, minutes=image * 4 / rate / 60, changes=changes, seen=seen, short=lives, stand=stand, unseen=unseen)


def selfcheck(quick=False):
    import ochecks
    import osim as o
    import otrace
    snd = sounds()
    jobs = [(st, ra, s, False) for st, ra, s in otrace.RUNS] + ([] if quick else [(60000, ra, s, True) for ra, s in ((140, 7), (120, 9), (100, 12), (100, 17), (140, 23))])
    res = [run(jobs[0])] if quick else list(ochecks.spread(run, jobs))
    met, bad = set(), []
    for m, b, f in res:
        met |= m
        bad += b
        print("%3d a second: %d games, %.1f minutes, %d images; pages change %.0f times a minute; a display is whole in view in %d%% of the images with no clip; %d short looks (%s); %d messages gone in half a second" % (
            f["rate"], f["games"], f["minutes"], f["images"], f["changes"] / f["minutes"], 100 * f["seen"] / f["images"], len(f["short"]), ", ".join(sorted(set(f["short"]))) or "none", f["unseen"]))
    words = json.load(open(os.path.join(HERE, "clips", "owords.json")))
    want = {("event", n) for n in o.EV} | {("clip", c) for c in FRAMES} | {("effect", e) for e in snd[1]} | {("sting", s) for s in STINGS.values() if s}
    want |= {("song", s, d) for s in (TABLE, HANG, SUN) for d in (0, 1)}
    want |= {("page", p["name"]) for p in words["pages"] if p["name"] not in ATTRACT or p["name"] in ("open2", "open3", "high")}
    if not o.THIEVES:                                                      # (no gull goes for an ice cream: nothing of it, nor of the ball that three thieves are worth)
        want -= {(k, n) for k, ns in dict(event="STEAL AWAY CAUGHT EXTRA BALL", effect="steal away caught extra", page="thief away caught caught4 extra xball").items() for n in ns.split()}
    miss = sorted(" ".join(map(str, w)) for w in want - met)
    print("met: %d of %d things: every event, clip, effect, sting, song in each dress, and page" % (len(want & met), len(want)))
    if miss and not quick:
        bad.append("never met: " + ", ".join(miss))
    elif miss:
        print("(not in this one: %s)" % ", ".join(miss))
    for b in sorted(set(bad)):
        print("  FAIL %s (%d)" % (b, bad.count(b)))
    print("oshow: %d problem(s)" % len(set(bad)))
    return not bad


if __name__ == "__main__":
    sys.exit(not selfcheck("--quick" in sys.argv))
