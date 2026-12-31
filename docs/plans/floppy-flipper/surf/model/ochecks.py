#!/usr/bin/env python3
"""EIGHT WAYS: what is checked of the reference model."""
import multiprocessing as mp
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import osim  # noqa: E402
import otable  # noqa: E402
import ffsim  # noqa: E402
from osim import (BOAT, BOY, CLAM, DIVER, EV_NAMES, K_LEFT, K_PLUNGE, K_RIGHT, MORAY, PELICAN, ST_OVER, ST_PLAY, ST_WAIT)  # noqa: E402

COS, SIN = ffsim.COS, ffsim.SIN
FIN_NAMES = ["left", "right", "left2", "right2", "left3", "right3", "left4", "right4"]
RATES = (140, 120, 100)
_T = []


def new_sim(rate, seed=1):
    if not _T:
        _T.append(otable.load())
    return osim.new(rate, seed, _T[0])


def spread(fn, jobs):
    with mp.Pool(4) as p:
        return p.map(fn, jobs, 1)


class Rand:
    """oengine.js's own (its arithmetic is in doubles, and so is this)."""

    def __init__(self, seed):
        self.r = seed * 7919 + 1

    def __call__(self):
        self.r = int(float(self.r) * 1103515245.0 + 12345.0) % 2147483648
        return self.r / 2147483648.0


# which fin each is kicked from (- is downward), and how far along it: ocheck.js's
AT = {PELICAN: (1, 18), BOY: (2, 29), DIVER: (-1, 50), CLAM: (-1, 20), BOAT: (-2, 20), MORAY: (-2, 28)}
DUNK_AT = {DIVER: 160, CLAM: 100, BOAT: 234, MORAY: 218}


class Auto:
    """oengine.js's player and ocheck.js's aims: it flips when the ball is where a fin can kick it, at a moment that varies; `miss` is the
    share of the balls it does not react to at all. `aim`: it knows within 4 pixels where on a main fin each thing is kicked from, goes for
    the next fin, and dunks for what is below. One call a step; its times are seconds of the model."""

    def __init__(self, S, seed, miss=0.0, aim=False, push=True):
        self.S, self.miss, self.aim, self.push = S, miss, aim, push
        self.rnd = Rand(seed)
        self.r1, self.r2 = Rand(1), Rand(2)
        self.rate = float(S.K["RATE"])
        self.f = [dict(hold=0, rest=0, at=0, near=False, skip=False, n=0) for _ in range(8)]
        self.pull = self.edge = 0
        self.see = 0.0
        self.blind = False
        self.dx = 0

    def steps(self, n):                                   # so many steps of the page's
        return max(1, int(round(n * self.rate / 140)))

    def want(self):
        g = self.S.got
        return [f for f in range(6) if not g >> f & 1]

    def aimed(self, i, above, u):
        if i >= 6:
            return 38 + (self.r1() - .5) * 12
        if i < 2:
            for f in self.want():
                k, at = AT[f]
                if abs(k) == i + 1 and (k > 0) == above:
                    return at + (self.r1() - .5) * 8
        return u

    def dunk(self, wet):
        S = self.S
        if S.state != ST_PLAY or wet != 1:
            self.dx = 0
            return False
        by = self.want()
        w = next((f for f in by if f not in (PELICAN, BOY)), None)
        if w is None or (PELICAN in by and BOY in by):
            return False
        if not self.dx:
            self.dx = DUNK_AT[w] + (self.r2() - .5) * 16
        return abs(S.x / 256.0 - self.dx) < 3

    def keys(self):
        S = self.S
        t = S.t / self.rate
        if S.state == ST_WAIT:
            if not self.pull:
                self.pull = self.steps(20 + self.rnd() * 130)
            self.pull -= 1
            if self.pull > 1:
                return K_LEFT
            self.pull = 0 if self.pull == 1 else 0
            return 0
        x = S.x / 256.0
        wet = S.depth(S.y)
        play = S.state == ST_PLAY
        ready = S.push_t == 0
        edge = (K_RIGHT if x < 84 else K_LEFT if x > 236 else 0) if play and wet == 1 and self.push else 0
        if not edge:
            self.edge = 0
        else:
            if self.edge != edge:
                self.edge = edge
                self.see = t + .2 + self.rnd() * .4
                self.blind = self.rnd() < self.miss
            if not self.blind and ready and t > self.see:
                if t > self.see + .08:
                    self.see = t + .3 + self.rnd() * .3
                return edge
            return 0
        k = K_PLUNGE if self.aim and self.dunk(wet) else 0
        for i, s in enumerate(self.f):
            F = S.FL[i]
            if s["hold"] > 0:
                s["hold"] -= 1
                k |= F["key"]
                if not s["hold"]:
                    s["rest"] = self.steps(14)
                continue
            if s["rest"] > 0:
                s["rest"] -= 1
                continue
            if not play or not S.fon >> i & 1:
                continue
            ry = (S.y - F["py"]) / 256.0
            if ry > 60 or ry < -60:                       # (nowhere near: what follows would say so)
                s["near"] = False
                continue
            rx = (S.x - F["px"]) / 256.0
            a = (F["rest"] + F["dir"] * S.fp[i]) & 1023
            c, sn = COS[a] / 16384.0, SIN[a] / 16384.0
            ln = F["len"] / 256.0
            u = rx * c + ry * sn
            h = -(ry * c - rx * sn) * F["side"]
            above = h > 0
            near = 6 < u < ln + 6 and ((i < 6 and h < 30) if above else ((i < 2 or i > 5) and h > -30))
            if near and not s["near"]:
                s["at"] = 6 + self.rnd() * (ln - 4)
                if self.aim:
                    s["at"] = self.aimed(i, above, s["at"])
                s["skip"] = self.rnd() < self.miss
                s["n"] = 0
            s["near"] = near
            if not near or s["skip"]:
                continue
            s["n"] += 1
            out = S.vx * F["side"] < 0
            if (u < s["at"] if out else u > s["at"]) or s["n"] > self.steps(40):
                k |= F["key"]
                s["hold"] = self.steps(20)
        return k


# ------------------------------------------------------------- counting ---
REPEAT = {osim.EV_PELICAN: "pelican", osim.EV_BOY: "boy", osim.EV_GULL: "gull", osim.EV_MORAY: "moray", osim.EV_GONDOLA: "gondola",
          osim.EV_BOAT: "boat", osim.EV_DIVER: "diver", osim.EV_CAUGHT: "thief"}
QUIET = {osim.EV_DIVE, osim.EV_SPLASH, osim.EV_SURFACE}


def play(job):
    """One game, counted as opage.js counts one of the page's."""
    rate, seed, miss, aim, cap = job
    S = new_sim(rate, seed)
    A = Auto(S, seed, miss, aim)
    G = dict(ev={}, flips=[0] * 8, have=[0] * 8, balls=[], lost=[0] * 3, saved=[0] * 3, where=[0] * 3, quiet=0, nofin=0, tv=[], loops={}, stuck=0, out=0,
             low=8.0, first=[-1] * 6, wall=0)
    dt = 1.0 / rate
    born = last = flip = still = tv = t = 0.0
    px = py = 0
    was = ST_WAIT
    box = None
    rep = {}
    played = 0
    n = 0
    ev = G["ev"]
    have = [0] * 256
    hit = [-1.0] * 8
    while S.state != ST_OVER and t < cap:
        S.step(A.keys())
        n += 1
        t = n * dt
        have[S.fon] += 1
        st = S.state
        if st == ST_PLAY:
            if was == ST_WAIT:
                born = last = flip = t
            played += 1
            G["where"][S.depth(S.y)] += 1
            if t - last > 1.5:
                G["quiet"] += 1
            if t - flip > 3:
                G["nofin"] += 1
            if S.air < G["low"] * rate:
                G["low"] = S.air / float(rate)
            X, Y = S.x / 256.0, S.y / 307.2
            if 494 < Y < 526 and 86 < X < 236:
                tv += dt
            elif tv:
                G["tv"].append(tv)
                tv = 0.0
            if abs(X - px) > 3 or abs(Y - py) > 2.5:
                px, py, still = X, Y, t
            elif t - still > 6:
                G["stuck"] += 1
                G["at"] = [X, Y, t, seed]
                break
            if S.cell(0, S.x, S.y):
                G["wall"] += 1
            if not box or flip > box[4] or X < box[0] and box[1] - X > 45 or X > box[1] and X - box[0] > 45 or \
                    Y < box[2] and box[3] - Y > 45 or Y > box[3] and Y - box[2] > 45:
                box = [X, X, Y, Y, t]
            else:
                if X < box[0]:
                    box[0] = X
                elif X > box[1]:
                    box[1] = X
                if Y < box[2]:
                    box[2] = Y
                elif Y > box[3]:
                    box[3] = Y
                if t - box[4] > 5:
                    k = "(%d,%d)" % (round((box[0] + box[1]) / 20) * 10, round((box[2] + box[3]) / 20) * 10)
                    G["loops"][k] = G["loops"].get(k, 0) + 1
                    box = None
            if X < 8 or X > 312 or Y < 4 or Y > 612:
                G["out"] += 1
                break
        else:
            last = flip = t
            box = None
            if tv:
                G["tv"].append(tv)
                tv = 0.0
        was = st
        for e in S.ev:
            c, a = e >> 8, e & 255
            if c == osim.EV_FLIP or st != ST_PLAY:
                rep = {}
            elif c in REPEAT:
                k = REPEAT[c] + (str(a) if c == osim.EV_GULL else "")
                rep[k] = rep.get(k, 0) + 1
                if rep[k] == 4:
                    k = "4 in a row: " + k
                    G["loops"][k] = G["loops"].get(k, 0) + 1
            nm = EV_NAMES[c]
            ev[nm] = ev.get(nm, 0) + 1
            if c in QUIET:
                continue
            last = t
            if c == osim.EV_FLIP:
                flip = t
                if t - hit[a] > 0.1:                      # (one stroke is one hit, however many steps it is on the ball)
                    G["flips"][a] += 1
                hit[a] = t
            elif c == osim.EV_FIN and G["first"][a] < 0:
                G["first"][a] = t
            elif c == osim.EV_LOST:
                G["lost"][a] += 1
                G["balls"].append(t - born)
            elif c == osim.EV_SAVED:
                G["saved"][a] += 1
    G["have"] = [sum(v for m, v in enumerate(have) if m >> i & 1) * dt for i in range(8)]
    G.update(score=S.score, t=t, played=played * dt, fins=bin(S.fon).count("1"), over=S.state == ST_OVER, reverts=S.reverts)
    return G


def page(job):
    miss, aim, games, seed, cap = job
    import json
    a = json.dumps(dict(miss=miss, aim=int(aim), games=games, seed=seed, cap=cap))
    return json.loads(subprocess.run(["node", os.path.join(HERE, "opage.js"), a], stdout=subprocess.PIPE, check=True).stdout.decode())


def add_up(L):
    """Games -> one set of figures."""
    ev = {}
    for g in L:
        for k, v in g["ev"].items():
            ev[k.upper()] = ev.get(k.upper(), 0) + v
    if "wall" not in L[0]:
        ev["WAVE"] = ev.get("WAVE", 0) - ev.get("RIDE", 0)    # (the page says `wave` of a ride too)
    m = sum(g["t"] for g in L) / 60.0
    p = sum(g["played"] for g in L)
    st = [sum(g["where"][i] for g in L) for i in range(3)]
    balls = sorted(b for g in L for b in g["balls"])
    tv = sorted(b for g in L for b in g["tv"])
    med = lambda a: sorted(a)[len(a) // 2] if a else 0
    n = float(len(L))
    loops = {}
    for g in L:
        for k, v in g["loops"].items():
            loops[k] = loops.get(k, 0) + v
    return dict(games=len(L), hours=m / 60, ball=med(balls), p10=balls[len(balls) // 10] if balls else 0, p90=balls[len(balls) * 9 // 10] if balls else 0,
                mean=sum(balls) / max(1, len(balls)), game=med([g["t"] for g in L]) / 60, score=med([g["score"] for g in L]), over=sum(g["over"] for g in L),
                fins=med([g["fins"] for g in L]), a={k: v / m for k, v in ev.items()}, g={k: v / n for k, v in ev.items()},
                lost=[sum(g["lost"][i] for g in L) for i in range(3)], saved=[sum(g["saved"][i] for g in L) for i in range(3)],
                where=[100.0 * v / sum(st) for v in st], quiet=100.0 * sum(g["quiet"] for g in L) / sum(st), nofin=100.0 * sum(g["nofin"] for g in L) / sum(st),
                hits=[sum(g["flips"][i] for g in L) * 60.0 / max(1.0, sum(g["have"][i] for g in L)) for i in range(8)],
                tv=(med(tv), tv[len(tv) * 95 // 100] if tv else 0, tv[-1] if tv else 0), loops=loops, stuck=sum(g["stuck"] for g in L), out=sum(g["out"] for g in L),
                wall=sum(g.get("wall", 0) for g in L), low=min(g["low"] for g in L), reverts=sum(g.get("reverts", 0) for g in L),
                first=[(med([g["first"][i] for g in L if g["first"][i] >= 0]), 100.0 * sum(g["first"][i] >= 0 for g in L) / n) for i in range(6)])


def show(who, r, say=print):
    a, g = r["a"], r["g"]
    A = lambda k: a.get(k, 0)
    lost = sum(r["lost"]) or 1
    say("      %-9s a ball %3.0f s (10th %.0f, 90th %.0f, mean %.0f); a game %.1f min (%d of %d ended), score %d, fins at its end %d; HANG EIGHT %.2f a game, SUNDAY SETS %.2f" % (
        who, r["ball"], r["p10"], r["p90"], r["mean"], r["game"], r["over"], r["games"], r["score"], r["fins"], g.get("HANG", 0), g.get("SUN", 0)))
    say("                lost: urchins %d%%, crab %d%%, flat %d%%; saved by the clock %.2f a game, by a friend %.2f, extra balls %.2f | sky %.0f, surface %.0f, sea %.0f%%; nothing touched for 1.5 s %.0f%%, no fin for 3 s %.0f%%" % (
        100 * r["lost"][0] / lost, 100 * r["lost"][1] / lost, 100 * r["lost"][2] / lost, sum(r["saved"]) / r["games"], g.get("SCOOP", 0), g.get("BALL", 0) or 0,
        r["where"][0], r["where"][1], r["where"][2], r["quiet"], r["nofin"]))
    say("                hits a minute of having it: his %.1f, %.1f; arms' %.1f, %.1f; top %.1f, %.1f; bottom %.1f, %.1f | under the television %.2f s (95th %.2f, longest %.2f)" % (tuple(r["hits"]) + r["tv"]))
    say("                a minute: " + ", ".join("%s %.1f" % (k.lower(), A(k)) for k in (
        "GULL GONDOLA PELICAN BOY DIVER CLAM BOAT MORAY BOOM EYE | WAVE RIDE | PUSH DUNK DIVE | TOSS KNOCK SPOUT GOLD PEARL | FED LETTER STEAL CAUGHT SPLAT CLEAN").replace("CLAM", "SHUT").replace("| ", "").split()))
    say("                first won, s (share of games): " + ", ".join("%s %.0f (%.0f%%)" % (n, m, s) for n, (m, s) in zip(FIN_NAMES[2:], r["first"])))


# --------------------------------------------------------------- stories ---
def put(S, x, ln, vx=0, vy=0):
    """The ball, at a place in pixels and lines, at a speed in units a second."""
    r = S.K["RATE"]
    S.loose((int(x * 256), int(ln * 307.2)), int(round(vx * 256.0 / r)), int(round(vy * 256.0 / r)))


def until(S, name, sec, keys=0):
    """Steps until the event; its time in seconds, or None. Every event met is kept in S.saw."""
    S.saw = []
    r = S.K["RATE"]
    for n in range(int(sec * r)):
        S.step(keys(S) if callable(keys) else keys)
        for e in S.ev:
            S.saw.append((EV_NAMES[e >> 8], e & 255))
        if any(EV_NAMES[e >> 8] == name for e in S.ev):
            return (n + 1) / float(r)
    return None


def quiet(rate, seed=1):
    """A game with a ball in play, and nothing else going on: no waves, thief, shoal; the gulls out of it."""
    S = new_sim(rate, seed)
    S.set_t = S.shoal_t = S.thief_t = 30000
    S.side = 1
    S.gull_place = lambda n: None
    S.gx = [-9999] * 3
    put(S, 150, 250)
    return S


def story(rate):
    """Every rule once, staged. Returns the cases that did not come out as they should."""
    bad = []
    done = [0]

    def ok(name, c):
        done[0] += 1
        if not c:
            bad.append(name)

    def near(a, b, e):
        return a is not None and abs(a - b) <= e

    dt = 1.0 / rate
    # 1. every throw there is: none meets the gondola, and each is a throw
    for charge in range(1, new_sim(rate).K["PULL_MAX"] + 1):
        S = quiet(rate)
        S.serve(0)
        S.charge = charge
        until(S, "SPLASH", 4)
        ok("throw %d" % charge, ("LAUNCH", 0) in S.saw and ("GONDOLA", 0) not in S.saw)
    # 2. two blows and a fin: the pelican, the boy, the diver; one: the wreck, the moray; the clam
    for who, n, at in (("PELICAN", 0, (70, 160, -200, 0)), ("BOY", 1, (212, 142, 200, 0)), ("DIVER", 2, None)):
        S = quiet(rate)
        for blow in (0, 1):
            if at:
                put(S, *at)
            else:
                put(S, S.dvx / 64.0, S.dvy / 76.8 - 22, 0, 150)
            t = until(S, who, 1.5)
            ok("%s, blow %d" % (who, blow + 1), t and ((("MORE", n) if blow == 0 else ("FIN", n)) in S.saw))
            until(S, "-", 0.7)
        ok("%s's fin" % who, S.fon == 3 | 4 << n and S.got == 1 << n)
    for who, n, at in (("BOAT", 3, (270, 540, 0, 200)), ("MORAY", 5, (270, 538, 200, 0))):
        S = quiet(rate)
        put(S, *at)
        ok("%s's fin" % who, until(S, "FIN", 1) and S.got == 1 << n)
    S = quiet(rate)
    put(S, 57, 530, 0, 150)
    t = until(S, "SHUT", 1)
    ok("the clam takes it", t and S.state == osim.ST_HOLD and S.clip == 0)
    ok("... for 1.3 s, and it is her fin", near(until(S, "FIN", 2), 1.3, 0.02) and S.got == 16 and S.vy < 0 and S.vx > 0)
    put(S, 57, 530, 0, 150)
    until(S, "SHUT", 1)
    ok("then a pearl, with its clip", S.clip == osim.H_PEARL and near(until(S, "PEARL", 2), 16 / 12.0, 0.02) and S.pearls == 1)
    # 3. all eight
    S = quiet(rate)
    S.got, S.fon = 62, 0xFB
    S.blows[0] = 1
    S.sun_t = 100
    S.safe_t = 5
    put(S, 70, 160, -200, 0)
    ok("HANG EIGHT", until(S, "HANG", 1) and S.clip == osim.H_HANG and ("SUNEND", 0) in S.saw and S.hang_t == 400)
    was = (S.x, S.y, S.vx, S.vy, S.hang_t, S.set_t)
    n = 0
    while S.state == osim.ST_HOLD:
        S.step(0)
        n += 1
    ok("... two seconds, every clock standing, and on as it was", n == S.K["HOLD"][osim.H_HANG] and was == (S.x, S.y, S.vx, S.vy, S.hang_t, S.set_t))
    s = S.score
    osim.pts(S, 100)
    ok("... five times", S.score == s + 500)
    put(S, 168, 60, 0, 200)
    ok("the gondola is open", until(S, "ABOARD", 1) and S.clip == osim.H_GONDOLA)
    s, h = S.score, S.hang_t
    ok("... three seconds, and pays what is behind the door", near(until(S, "JACKPOT", 4), 3.0, 0.02) and S.score == s + 100000 and S.pot == 1 and S.hang_t == h)
    S.fed = 0
    n = 0
    while S.state == ST_PLAY and n < rate:
        put(S, 55, 310)
        S.step(0)
        n += 1
    ok("a ball lost in it comes back", S.state == ST_WAIT and S.saved == 1 and S.ball == 1)
    h = S.hang_t
    until(S, "-", 2)
    ok("... and its clock stands while there is none", S.hang_t == h)
    S.charge = 40
    S.hang_t = 9
    until(S, "HANGEND", 2)
    ok("... then they take them back", S.fon == 3 and S.got == 0 and S.hang_t == 0)
    # 4. a knock
    S = quiet(rate)
    put(S, 168, 60, 0, 200)
    ok("the gondola is shut", until(S, "GONDOLA", 1) and S.pot == 2 and S.score == 500)
    S.top = 1
    until(S, "-", 0.5)
    S.top = 1
    put(S, 168, 60, 0, 200)
    ok("off a top fin it is a knock", until(S, "KNOCK", 1) and S.pot == 3 and S.top == 0)
    # 5. the gulls, and a Sunday Set
    S = quiet(rate)
    osim.light(S, 0)
    osim.light(S, 1)
    osim.light(S, 1)
    ok("two lit", S.gulls == 3 and S.sun_t == 0 and S.score == 1000)
    osim.light(S, 2)
    ok("SUNDAY SET", S.sun_t == 300 and S.clip == osim.H_SUNSET and S.suns == 1)
    while S.state == osim.ST_HOLD:
        S.step(0)
    sw = []
    end = None
    for n in range(32 * rate):
        put(S, 150, 250)
        S.step(0)
        sw += [(n * dt, e & 255) for e in S.ev if e >> 8 == osim.EV_SWELL]
        if any(e >> 8 == osim.EV_SUNEND for e in S.ev):
            end = n * dt
            break
    ok("... waves every 3.4 s, every other one big, for 30 s", near(end, 30, 0.2) and len(sw) == 9 and [k for _, k in sw] == [1, 2] * 4 + [1] and
       all(near(b[0] - a[0], 3.4, 0.03) for a, b in zip(sw, sw[1:])))
    for n in (0, 1, 2):
        osim.light(S, n)
    ok("then they want it twice", S.sun_t == 0 and S.sunlap == 1 and S.gulls == 0)
    # 6. a set of waves; what each does to a ball that floats
    S = quiet(rate)
    S.set_t = 1
    sw, br, turn = [], [], None
    for n in range(20 * rate):
        put(S, 150, 250)
        S.step(0)
        for e in S.ev:
            if e >> 8 == osim.EV_SWELL:
                sw.append((n * dt, e & 255))
            if e >> 8 == osim.EV_BREAKS:
                br.append((n * dt, e & 255))
            if e >> 8 == osim.EV_TURN:
                turn = n * dt
        if len(sw) == 3 and turn:
            break
    ok("small, small, big, and the current turns 3 s after", [k for _, k in sw] == [0, 1, 2] and near(turn - sw[2][0], 3.0, 0.02) and S.side == -1 and S.set_t > 140)
    ok("... each here 2.65 s from the horizon", len(br) == 3 and all(near(b[0] - a[0], 2.65, 0.02) for a, b in zip(sw, br)))
    for big, right in ((0, 1), (1, 1), (1, 0)):
        S = quiet(rate)
        S.side = 1 if right else -1
        S.swell(big)
        while S.waves[0] < S.K["COME"]:
            put(S, 160, 310)
            S.step(0)
        t = until(S, "RIDE" if big else "WAVE", 0.1)
        ok("a wave, big %d, to the right %d" % (big, right), t and (S.state == osim.ST_CARRY if big else S.vy < 0))
        if big:
            n = 0
            while S.state == osim.ST_CARRY:
                S.step(0)
                n += 1
            ok("... and off the top of it", near(n * dt, 76 / 125.0, 0.03) and S.x == (236 if right else 84) * 256 and S.vy < 0 and (S.vx < 0) == bool(right))
    # 7. the push and the dunk
    S = quiet(rate)
    put(S, 70, 310)
    ok("the push goes the way the key says", until(S, "PUSH", 0.05, K_RIGHT) and S.vx > 100 * 256 / rate)
    S.step(0)
    put(S, 70, 310)
    ok("... and he wants his breath", until(S, "PUSH", 0.05, K_RIGHT) is None)
    for n in range(int(4.6 * rate)):
        put(S, 150, 250)
        S.step(0)
    put(S, 250, 310)
    ok("... for 4.5 s", until(S, "PUSH", 0.05, K_LEFT) is not None and S.vx < 0)
    S = quiet(rate)
    put(S, 120, 310)
    ok("over its own fin the key is the fin's", until(S, "PUSH", 0.05, K_LEFT) is None)
    S = quiet(rate)
    put(S, 160, 310)
    ok("the dunk", until(S, "DUNK", 0.05, K_PLUNGE) and S.vy > 400 * 256 / rate)
    S = quiet(rate)
    ok("Space over nothing", until(S, "SMACK", 0.05, K_PLUNGE) is not None and S.smack_t == 0)
    # 8. breath
    S = quiet(rate)
    t = 0
    for n in range(9 * rate):
        put(S, 60, 400)
        S.step(0)
        if S.state != ST_PLAY:
            t = n * dt
            break
    ok("eight seconds under", near(t, 8.0, 0.02) and S.clip == osim.H_FLAT and S.path == osim.P_FLAT)
    ok("... and it is lost", near(until(S, "LOST", 3), 29 / 12.0, 0.03) and ("LOST", 2) in S.saw and S.ball == 2 and S.air == S.K["AIR"])
    S = quiet(rate)
    for n in range(9 * rate):
        put(S, 160, 345)
        S.step(0)
    ok("above line 352 it costs none", S.air == S.K["AIR"])
    # 9. the edges, and the friends
    S = quiet(rate)
    n = 0
    while S.state == ST_PLAY and n < rate:
        put(S, 55, 310)
        S.step(0)
        n += 1
    ok("the urchins have it in half a second", near(n * dt, 0.5, 0.02) and S.ball == 2)
    for how, x, clip in ((0, 55, osim.H_SCOOP), (1, 265, osim.H_HOOK)):
        S = quiet(rate)
        S.fed = 3
        while S.state == ST_PLAY:
            put(S, x, 310)
            S.step(0)
        n = 0
        while S.state == osim.ST_CARRY:
            S.step(0)
            n += 1
        ok("a friend, %d" % how, S.state == osim.ST_HOLD and S.clip == clip and S.fed == 2 - how and near(n * dt, 1.0 if how else 0.8, 0.03) and S.ball == 1)
        while S.state == osim.ST_HOLD:
            S.step(0)
        ok("... and up it goes", S.state == ST_PLAY and S.vy < 0 and S.cell(0, S.x, S.y) == 0)
    # 10. the shoal
    S = quiet(rate)
    for n, fed in ((0, 1), (1, 3), (2, 3)):
        S.shoal_t = 1
        ok("the shoal comes, %d" % n, until(S, "SHOAL", 0.2) is not None)
        t = None
        for k in range(8 * rate):
            put(S, S.shx / 64.0, S.shy / 76.8) if S.shk > S.K["REACH"] else put(S, 150, 250)
            S.step(0)
            if any(e == osim.EV_FED << 8 | n for e in S.ev):
                t = 1
                break
        ok("... and is eaten, %d" % n, t and S.fed == fed and S.shk == 0)
    # 11. five letters
    for n in range(5):
        S = quiet(rate)
        S.letters = n
        S.botx = 150 * 64
        put(S, 150, 308)
        s = S.score
        t = until(S, "LETTER", 0.2)
        ok("letter %d" % n, t and [S.fed == 3, S.waves[0] > 0 and S.wavef[0] & 1, S.score == s + 53000, S.sun_t == 300, S.whale == 1][n] and S.letters == (n + 1) % 5)
    # 12. stop thief
    S = new_sim(rate)
    S.set_t = S.shoal_t = 30000
    S.thief_t = 1
    put(S, 150, 250)
    t = until(S, "STEAL", 0.3)
    n = S.thn
    ok("a gull goes for the ice cream", t is not None)
    k = 0
    while S.th == osim.TH_GOES:
        put(S, 150, 250)
        S.step(0)
        k += 1
    ok("... 1.2 s to the pier", near(k * dt, 1.2, 0.13))
    k = 0
    while S.th == osim.TH_FLIES:
        put(S, 150, 250)
        S.step(0)
        k += 1
    ok("... nine to the cliff, and home", near(k * dt, 9.1, 0.15) and S.th == osim.TH_HOME)
    while S.th:
        put(S, 150, 250)
        S.step(0)
    pay = []
    for late in (0, 6, 3):
        put(S, 150, 250)
        S.thief_t = 1
        until(S, "STEAL", 0.3)
        while S.th == osim.TH_GOES or S.th == osim.TH_FLIES and S.thk < late * rate // 12 + 1:
            put(S, 150, 250)
            S.step(0)
        s = S.score
        put(S, S.gx[S.thn] / 64.0, S.gy[S.thn] / 76.8 + 12, 0, -100)
        until(S, "CAUGHT", 0.2)
        pay.append(S.score - s)
        while S.th:
            put(S, 150, 250)
            S.step(0)
    ok("caught: worth less the longer it had it", len(set(pay)) == 3 and pay[0] == 20000 and pay[1] < pay[2] < pay[0])
    ok("the third is an extra ball", S.extra == 1)
    S.safe_t = S.fed = 0
    while S.state == ST_PLAY:
        put(S, 55, 310)
        S.step(0)
    ok("... which is played", S.ball == 1 and S.extra == 0)
    # 13. what a gull lets go
    for way in (0, 1, 2):
        S = new_sim(rate, 3)
        S.set_t = S.shoal_t = S.thief_t = 30000
        S.dirt = 1
        fell = None
        for n in range(16 * rate):
            put(S, 150, 250)
            S.step(0)
            if any(e >> 8 == osim.EV_SPLAT for e in S.ev):
                fell = 1
                break
        ok("it falls on his head", fell and S.splat_t == 140)
        if way == 1:
            S.swell(1)
        k = 0
        while S.splat_t:
            put(S, 160, 400 if way == 0 else 250)
            S.step(0)
            k += 1
        ok("... and is off, %d" % way, near(k * dt, (2.6, 2.66, 14.0)[way], 0.15))
    S = quiet(rate)
    S.gx[0], S.gy[0] = 160 * 64, 200 * 64
    n = 0
    for s in range(300):
        S.dirt = S.dirt_t = 0
        S.seed = s * 211
        put(S, 160, 150)
        osim.gull(S, 0)
        n += S.dirt
    ok("three in ten, from above", 70 <= n <= 110)
    put(S, 160, 200)
    S.dirt = S.dirt_t = 0
    for s in range(100):
        osim.gull(S, 0)
    ok("... and none from below", S.dirt == 0)
    # 14. what sleeps in the pit
    for got, x in ((0, 256), (4, 80), (12, 80), (12, 256)):
        S = quiet(rate)
        S.got = got
        S.spouts = 1 if x == 256 else 0
        put(S, 160, 580, 0, 200)
        ok("it stirs", until(S, "STIR", 0.5) is not None and S.whale == 1)
        until(S, "-", 0.5)
        put(S, 160, 580, 0, 200)
        ok("thar she blows", until(S, "SPOUT", 0.5) is not None and S.clip == osim.H_SPOUT)
        n = 0
        while S.state != ST_PLAY:
            S.step(0)
            n += 1
        ok("... to a top fin, %d" % got, near(n * dt, 3.0, 0.03) and S.x in ((x * 256,) if got != 12 else (80 * 256, 256 * 256)))      # (both are won: either)
    # 15. gold, and upstairs
    S = quiet(rate)
    S.got = 8
    for n in (1, 2):
        put(S, 262, 540, 0, 200)
        s = S.score
        ok("the hole in the wreck, %d" % n, until(S, "GOLD", 3) is not None and S.score == s + 500 + 3000 * n and S.state == ST_PLAY)
        until(S, "-", 1.1)
    for who, got, at, x in ((0, 5, (70, 160, -200, 0), 82), (1, 10, (212, 142, 200, 0), 254)):
        S = quiet(rate)
        S.got = got
        S.fon = 3 | got << 2
        put(S, *at)
        ok("upstairs, %d" % who, until(S, "TOSS", 1) is not None and S.state == osim.ST_CARRY)
        n = 0
        while S.state != ST_PLAY:
            S.step(0)
            n += 1
        ok("... on to the fin at the top", near(n * dt, 0.55, 0.02) and S.x == x * 256)
        rest = S.toss_t[who]
        ok("... once in 15 s", rest > 140)
    # 16. one way: a ball by from behind, and played from in front
    S = quiet(rate)
    S.fon = 255
    put(S, 85, 235, 0, -300)
    low = 999
    for n in range(rate // 2):
        S.step(0)
        low = min(low, S.y / 307.2)
    ok("a fin lets a ball by from behind", low < 195)
    put(S, 85, 190, 0, 0)
    for n in range(rate // 2):
        S.step(0)
    ok("... and has it from above", S.band == 2 and S.y / 307.2 < 225)
    ok("... and strikes it", until(S, "FLIP", 0.2, K_LEFT) is not None and S.vy < 0)
    # 17. his own go down at a ball that is under them
    S = quiet(rate)
    put(S, 110, 345, 0, -20)
    ok("a stroke down", until(S, "FLIP", 0.2, K_LEFT) is not None and S.vy > 0 and S.fdown & 1 == 1)
    # 18. three balls
    S = quiet(rate)
    for n in range(3):
        S.safe_t = 0
        while S.state == ST_PLAY:
            put(S, 55, 310)
            S.step(0)
        if S.state == ST_WAIT:
            put(S, 150, 250)
    ok("three balls", S.state == ST_OVER and S.clip == osim.H_GAMEOVER)
    return rate, done[0], bad


# --------------------------------------------- against the page, by hand ---
FLY = r"""
const F=require(%r),{eightways}=require(%r),J=JSON.parse(require('fs').readFileSync(0)),out=[];
for(const j of J){const g=new F.Game(eightways,1);g.side=1;g.free(j.x,j.l,j.vx,j.vy);for(const f of g.T.flips)f.on=true;
 g.T.circles.forEach(c=>{if(c.id==='gull'||c.id==='thief'||c.id==='gondola')c.on=false});g.T.movers.forEach(m=>{m.on=false});const r=[];
 for(let i=0;i<j.n;i++){g.step(j.key&&i>=1&&i<21?j.key:0);for(const c of g.T.circles)if(c.id==='gull'){c.y=-500}if(i%%j.every===j.every-1)r.push([g.b.x,g.b.y/1.2,g.b.vx,g.b.vy,g.b.st==='free'?0:1])}out.push(r)}
console.log(JSON.stringify(out))"""


def page_fly(js):
    import json
    p = os.path.join(os.path.dirname(HERE), "play")
    code = FLY % (os.path.join(p, "oengine.js"), os.path.join(p, "otable.js"))
    return json.loads(subprocess.run(["node", "-e", code], input=json.dumps(js).encode(), stdout=subprocess.PIPE, check=True).stdout.decode())


def fly(js, rate):
    out = []
    f = rate / 140.0
    for j in js:
        S = quiet(rate)
        S.fon = 255
        S.dive_t = 30000                                 # (the diver is not in it, on either side)
        put(S, j["x"], j["l"], j["vx"], j["vy"])
        r = []
        ev = int(round(j["every"] * f))
        for i in range(int(round(j["n"] * f))):
            S.step(j["key"] if j.get("key") and f <= i < 21 * f else 0)
            if i % ev == ev - 1:
                r.append([S.x / 256.0, S.y / 307.2, S.vx * rate / 256.0, S.vy * rate / 256.0, S.state])
        out.append(r)
    return out


def flights():
    """Balls let go in the open, a second each: how far apart the two are."""
    js = [dict(x=x, l=ln, vx=vx, vy=vy, n=140, every=140) for x, ln, vx, vy in (
        (150, 220, 0, -200), (70, 270, 160, -300), (250, 280, -120, -200), (160, 300, 40, 0), (160, 310, 0, 0), (120, 400, 40, 0), (190, 400, -40, 60), (100, 260, 60, 100))]
    p = page_fly(js)
    return [(rate, max(max(abs(a[0][0] - b[0][0]), abs(a[0][1] - b[0][1])) for a, b in zip(p, fly(js, rate)))) for rate in RATES]


FIN_AT = [(90, 324, 50, 8, 1), (230, 324, 50, 172, 2), (62, 209, 46, 24, 1), (258, 209, 46, 156, 2), (70, 102, 38, 42, 1), (266, 82, 38, 138, 2), (17, 494, 50, -28, 1), (305, 494, 50, 208, 2)]


def strikes(rate):
    """A ball on each fin, at rest and coming in, struck a step later: the speed and the way it leaves, against the page's. After 12 steps of
    the page's: before it meets anything."""
    import math
    out = []
    for i, below in ((0, 0), (1, 0), (0, 1), (1, 1), (2, 0), (4, 0), (5, 0), (6, 1), (7, 1)):
        px, py, ln, rest, key = FIN_AT[i]
        a = math.radians(rest)
        s = (1 if key == 1 else -1) * (1 if below else -1)
        nx, ny = -math.sin(a) * s, math.cos(a) * s
        js = []
        for u in range(10, ln + 1, 4):
            for vn, vt in ((0, 0), (150, 60)):
                r = 8 + 6 - u / float(ln) + 0.3
                js.append(dict(x=px + math.cos(a) * u + nx * r, l=(py * 1.2 + math.sin(a) * u + ny * r) / 1.2, vx=math.cos(a) * vt - nx * vn,
                               vy=math.sin(a) * vt - ny * vn, n=14, every=14, key=key))
        dv, da = [], []
        for p, m in zip(page_fly(js), fly(js, rate)):
            p, m = p[0], m[0]
            if p[4] or m[4]:
                continue
            va, vb = math.hypot(p[2], p[3]), math.hypot(m[2], m[3])
            d = math.degrees(math.atan2(m[3], m[2]) - math.atan2(p[3], p[2])) % 360
            dv.append(vb / va)
            da.append(abs(d if d < 180 else d - 360))
        dv.sort()
        da.sort()
        out.append((FIN_NAMES[i] + (" down" if below and i < 2 else ""), dv[len(dv) // 2], dv[0], dv[-1], da[len(da) // 2], da[-1]))
    return rate, out


# ------------------------------------------------------ hard, and by hand ---
class Masher:
    """Keys at random, held for a time at random: nobody plays so, and nothing may break."""

    def __init__(self, S, seed):
        self.S = S
        self.rnd = Rand(seed + 5000)
        self.n = [0, 0, 0]
        self.k = 0

    def keys(self):
        for i in range(3):
            self.n[i] -= 1
            if self.n[i] < 0:
                self.k ^= 1 << i
                self.n[i] = int(4 + self.rnd() * (60 if self.k >> i & 1 else 200))
        return self.k


def hard(job):
    """An hour of a wild player's: a ball still for six seconds, inside something, out of the case; a step that jumps; the bounds of every word."""
    rate, seed, wild, steps, check = job
    ffsim.CHECK = check
    S = new_sim(rate, seed)
    A = Masher(S, seed) if wild else Auto(S, seed, .25, bool(seed & 1))
    lo = [1 << 40] * len(osim.FIELDS)
    hi = [-1 << 40] * len(osim.FIELDS)
    stuck = wall = out = jump = games = pinned = worst = 0
    px, py, still = 0, 0, 0
    ox, oy, was = S.x, S.y, S.state
    n = 0
    vm = 24 * 256                                        # a step is 8 units at most; a fin or a gull puts a ball off it at once, by as much as it is in it
    far = 0
    where = []
    while n < steps:
        if S.state == ST_OVER:
            games += 1
            S.reset(seed * 1000 + n)
            A = Masher(S, seed + n) if wild else Auto(S, seed + n, .25, bool(games & 1))
        rv = S.reverts
        S.step(A.keys())
        n += 1
        pinned = pinned + 1 if S.reverts != rv else 0
        worst = max(worst, pinned)
        if S.state == ST_PLAY:
            if S.cell(0, S.x, S.y):
                wall += 1
                where.append(("wall", S.x >> 8, S.y // 307))
            if not (4096 < S.x < 77824 and 2048 < S.y < 188000) or not (8 < S.x >> 8 < 312):
                out += 1
            if was == ST_PLAY:
                far = max(far, abs(S.x - ox), abs(S.y - oy))
            if was == ST_PLAY and (abs(S.x - ox) > vm or abs(S.y - oy) > vm):
                jump += 1
                where.append(("jump", S.x >> 8, S.y // 307, ox >> 8, oy // 307))
            if abs(S.x - px) > 768 or abs(S.y - py) > 768:
                px, py, still = S.x, S.y, n
            elif n - still > 6 * rate:
                stuck += 1
                where.append(("stuck", S.x >> 8, S.y // 307, seed, n))
                still = n
        else:
            still = n
        ox, oy, was = S.x, S.y, S.state
        if check:
            for i, v in enumerate(S.snapshot()):
                if v < lo[i]:
                    lo[i] = v
                if v > hi[i]:
                    hi[i] = v
    return rate, wild, dict(stuck=stuck, wall=wall, out=out, jump=jump, games=games, worst=worst, far=far / 256.0, steps=n, where=where[:5]), lo, hi


DWORDS = {"x", "y", "score"}


# ---------------------------------------------------------- the arithmetic ---
def counted():
    """osim.py and ffsim.py again, with every product counted: MULS[0] signed ones and MULS[1] of the row's own (y to a line). A product by a
    number written in the source is not a multiply on the machine (shifts, or a table), nor is a place in the map."""
    import ast
    import types
    muls = [0, 0, 0]

    class Count(ast.NodeTransformer):
        def visit_BinOp(self, n):
            self.generic_visit(n)
            if isinstance(n.op, ast.Mult):
                for s in (n.left, n.right):
                    if isinstance(s, ast.Constant):
                        return n if s.value != 54613 else ast.Call(ast.Name("_row", ast.Load()), [n.left, n.right], [])
                    if isinstance(s, ast.Attribute) and s.attr in ("COLS",) or isinstance(s, ast.Subscript) and isinstance(s.slice, ast.Constant) and s.slice.value == "dir":
                        return n
                return ast.Call(ast.Name("_mul", ast.Load()), [n.left, n.right], [])
            return n

    def _mul(a, b):
        muls[0] += 1
        return a * b

    def _row(a, b):
        muls[1] += 1
        return a * b

    keep = {k: sys.modules.get(k) for k in ("ffsim", "osim")}
    try:
        for name, path in (("ffsim", ffsim.__file__), ("osim", osim.__file__)):
            with open(path) as f:
                tree = Count().visit(ast.parse(f.read()))
            ast.fix_missing_locations(tree)
            m = types.ModuleType(name)
            m.__file__ = path
            m.__dict__.update(_mul=_mul, _row=_row)
            sys.modules[name] = m
            exec(compile(tree, path, "exec"), m.__dict__)
            if name == "osim":
                return m, muls
    finally:
        for k, v in keep.items():
            sys.modules[k] = v


KINDS = ["a fin strikes", "a gull, the gondola or the moray hit", "a wall or a thing hit", "a fin near", "a gull near", "at the surface", "in the water", "nothing near",
         "carried", "held", "waiting"]


def arithmetic(job):
    """What each kind of step multiplies and looks up."""
    rate, seed, steps = job
    M, muls = counted()
    if not _T:
        _T.append(otable.load())
    S = M.new(rate, seed, _T[0])
    A = Auto(S, seed, .15, True)
    cells = [0, 0]
    seen = {k: [0, 0, 0, 0, 0] for k in KINDS}
    cell, disc, mv, pl, fh = S.cell, S.disc_hit, S.bounce, S.gull_near, S.flipper_hit
    flag = [0, 0, 0, 0]

    def cell_(*a):
        cells[0] += 1
        return cell(*a)

    def disc_(*a):
        r = disc(*a)
        flag[0] |= r
        return r

    def bounce_(*a):
        flag[1] = 1
        return mv(*a)

    def near_(*a):
        flag[2] = 1
        return pl(*a)

    def fin_(i):
        m = muls[0]
        fh(i)
        flag[3] |= muls[0] > m                            # (it was in that fin's box)

    S.cell, S.disc_hit, S.bounce, S.gull_near, S.flipper_hit = cell_, disc_, bounce_, near_, fin_
    share = dict(tenth=0, event=0, image=0, air=0, any=0)
    for n in range(steps):
        if S.state == ST_OVER:
            S.reset(seed + n)
            A = Auto(S, seed + n, .15, True)
        k = A.keys()
        st = S.state
        muls[0] = muls[1] = cells[0] = 0
        flag[:] = [0, 0, 0, 0]
        ten = S.tenth
        S.step(k)
        if st == osim.ST_CARRY:
            q = "carried"
        elif st == osim.ST_HOLD:
            q = "held"
        elif st == ST_WAIT:
            q = "waiting"
        elif any(e >> 8 == osim.EV_FLIP for e in S.ev):
            q = "a fin strikes"
        elif flag[0]:
            q = KINDS[1]
        elif flag[1]:
            q = KINDS[2]
        elif flag[3]:
            q = "a fin near"
        elif flag[2]:
            q = "a gull near"
        else:
            q = ("nothing near", "at the surface", "in the water")[S.wet]
        a = seen[q]
        a[0] += 1
        a[1] += muls[0]
        a[2] = max(a[2], muls[0])
        a[3] += cells[0]
        a[4] = max(a[4], cells[0])
        share["any"] += 1
        share["tenth"] += S.tenth > ten
        share["event"] += bool(S.ev)
        share["image"] += S.t & 3 == 0
    return seen, share


# ------------------------------------------------------------------ main ---
OUT = []


def say(s=""):
    print(s, flush=True)
    OUT.append(s)


PLAYERS = [(.15, True, "aims, and misses 15%"), (.3, True, "aims, and misses 30%"), (.3, False, "aims at nothing, and misses 30%")]


def main():
    games = 160 if "--quick" not in sys.argv else 16
    fail = []
    t = otable.load()
    say("EIGHT WAYS: checks on the reference model (osim.py). `the page` is ../play/oengine.js and otable.js, played the same way (opage.js)")
    say()
    say("(a) THE HARD COUNTS: a ball that stays within 3 pixels for 6 seconds; a step that ends inside something solid; a ball out of the case; a ball that is")
    say("    24 units from where it was a step before. Each must be 0. The player misses a quarter; the masher holds keys at random.")
    jobs = [(r, s, w, 3 * 3600 * r, False) for r in RATES for w in (False, True) for s in range(1, 5)]
    H = spread(hard, jobs)
    for r in RATES:
        for w in (False, True):
            q = [h[2] for h in H if h[0] == r and h[1] == w]
            n = [sum(v[k] for v in q) for k in ("stuck", "wall", "out", "jump")]
            fail += ["(a) %d %s" % (r, v["where"]) for v in q if v["stuck"] or v["wall"] or v["out"] or v["jump"]]
            say("    %d a second, %s: STUCK %d  INSIDE %d  OUT %d  JUMPED %d in %.1f hours (%d games; pinched for %d steps at the most; put off a thing by %.1f units at the most)" % (
                (r, "mashed" if w else "played") + tuple(n) + (sum(v["steps"] for v in q) / r / 3600.0, sum(v["games"] for v in q), max(v["worst"] for v in q), max(v["far"] for v in q))))
    say()
    say("(b) THE PLAYERS, the page's own scripts, %d games each, 15 minutes at the most. LOOPS are ocheck.js's two tests: 5 s inside 45 x 45 with no fin, and one" % games)
    say("    thing struck four times running with none between. (The page says nothing of an extra ball or a pearl: 0.0 there is no count.)")
    for miss, aim, name in PLAYERS:
        say("    " + name)
        P = sum(spread(page, [(miss, aim, games // 8, 1 + i * (games // 8), 900) for i in range(8)]), [])
        R = [("the page", add_up(P))]
        for r in RATES:
            R.append(("at %d" % r, add_up(spread(play, [(r, s, miss, aim, 900) for s in range(1, games + 1)]))))
        for who, q in R:
            show(who, q, say)
            box = {k: v for k, v in q["loops"].items() if k[0] == "("}
            four = sum(v for k, v in q["loops"].items() if k[0] != "(")
            say("                loops: in a box %s; four in a row %d; stuck %d, out %d in %.1f hours" % (
                ", ".join("%s x%d" % v for v in box.items()) or "none", four, q["stuck"], q["out"], q["hours"]))
            # (a ball that a gull happens to put back twice is no loop: one place, more than once in ten hours, is)
            if who != "the page" and (any(v > 1 + q["hours"] / 10 for v in box.values()) or q["stuck"] or q["out"] or q["wall"]):
                fail.append("(b) %s, %s: %s" % (name, who, box))
    say()
    say("(c) A BALL IN THE OPEN, eight throws through the air, the surface and the sea, a second each: never further from the page's than")
    say("    " + ", ".join("%.1f pixels at %d" % (d, r) for r, d in flights()))
    say("(d) A BALL ON A FIN, struck: how fast and which way it leaves against the page's, over the length of the fin, at rest on it and coming in")
    for r, L in spread(strikes, RATES):
        say("    at %d: " % r + "; ".join("%s %.2f of the speed (%.2f to %.2f), %.0f degrees off" % q[:5] for q in L))
    sn, cs = ffsim.SIN, ffsim.COS
    ok = all(sn[(512 - i) & 1023] == sn[i] and cs[(512 - i) & 1023] == -cs[i] for i in range(1024))
    F = t["flippers"]
    ok = ok and all(F[i + 1]["rest"] == (512 - F[i]["rest"]) & 1023 and F[i + 1]["dir"] == -F[i]["dir"] and all(F[i][k] == F[i + 1][k] for k in ("swing", "home", "len", "rb", "rt", "taper"))
                    for i in (0, 2, 4, 6))
    fail += [] if ok else ["(e)"]
    say("(e) LEFT AND RIGHT: every right fin's sines and cosines are its left one's, to the last bit, one of them turned round: %s" % ("yes" if ok else "NO"))
    say()
    st = spread(story, RATES)
    fail += ["(f) %d: %s" % (r, b) for r, _, b in st if b]
    say("(f) THE STORY, every rule staged: " + ", ".join("%d of %d hold at %d" % (n - len(b), n, r) for r, n, b in st))
    say()
    H = spread(hard, [(r, s, s & 1, 100000, True) for r in RATES for s in range(11, 17)])
    lo = [min(h[3][i] for h in H) for i in range(len(osim.FIELDS))]
    hi = [max(h[4][i] for h in H) for i in range(len(osim.FIELDS))]
    big = [f for f, a, b in zip(osim.FIELDS, lo, hi) if not (a >= -32768 and b <= 32767) and f not in DWORDS]
    uns = [f for f, a, b in zip(osim.FIELDS, lo, hi) if f in big and a >= 0 and b <= 65535]
    byte = [f for f, a, b in zip(osim.FIELDS, lo, hi) if a >= 0 and b <= 255]
    fail += ["(g) %s" % f for f in big if f not in uns]

    def flat(v):
        return [x for q in v for x in flat(q)] if isinstance(v, (list, tuple)) else [v]
    for r in RATES:
        fail += ["(g) %s %d" % (k, r) for k, v in new_sim(r).K.items() if any(x < -32768 or x > 65535 for x in flat(v))]
    say("(g) INTEGERS: %d steps with every product inside 32 bits and every constant and every word of the state inside 16, but %s, which are 32. Unsigned: %s" % (
        sum(h[2]["steps"] for h in H), ", ".join(sorted(DWORDS)), ", ".join(uns)))
    say("    the speeds never past %d and %d; the ball between %.1f and %.1f across, lines %.1f and %.1f" % (
        max(-lo[2], hi[2]), max(-lo[3], hi[3]), lo[0] / 256.0, hi[0] / 256.0, lo[1] / 307.2, hi[1] / 307.2))
    say("(h) THE STATE: %d values: 3 dwords, %d that a byte holds, %d words: %d bytes with every one a word" % (
        len(osim.FIELDS), len(byte), len(osim.FIELDS) - 3 - len(byte), 2 * len(osim.FIELDS) + 6))
    say("(i) THE ARITHMETIC, a step at 140, mean and worst: products of two signed words (not those by a number that is known, nor the row of a line,")
    say("    which the engine has as a table), and cells of the map looked at")
    A = spread(arithmetic, [(140, s, 120000) for s in range(1, 5)])
    tot = sum(a[1]["any"] for a in A)
    for k in KINDS:
        n = sum(a[0][k][0] for a in A)
        if n:
            say("    %-38s %5.1f%% of steps; %4.1f, %2d products; %3.1f, %2d cells" % (
                k, 100.0 * n / tot, sum(a[0][k][1] for a in A) / float(n), max(a[0][k][2] for a in A), sum(a[0][k][3] for a in A) / float(n), max(a[0][k][4] for a in A)))
    say("    of all steps an event %.1f%%, the end of a tenth %.1f%%, an image's move of a gull %.0f%%" % tuple(100.0 * sum(a[1][k] for a in A) / tot for k in ("event", "tenth", "image")))
    say()
    say("ALL HARD CHECKS PASS" if not fail else "FAILED: " + "; ".join(fail))
    if "--quick" not in sys.argv:
        with open(os.path.join(HERE, "ochecks.txt"), "w") as f:
            f.write("\n".join(OUT) + "\n")
    return 1 if fail else 0


if __name__ == "__main__":
    sys.exit(main())
