#!/usr/bin/env python3
"""BROADSIDE BAY: the MEASURED numbers of ../BAY.md section 3, on the tool's model (tools/bbcourse.py's Physics
and its camera; never an emulator).  Host-only; nothing in `make` runs it.

    python3 measure.py [COURSE.bbc] [--only SECTION,...]
        sections: start gangplank minnow cannon swim galleon plank spring bridge steel held soft exits
    python3 measure.py [COURSE.bbc] --chest DIR
        DIR/BZDBAY-CHEST.BIN: the run to the SUNKEN CHEST (exit 1) as a demo log, for `bbcourse.py --guide --log`

"The pair" is two arrows held together, which move the ball along a tile axis; "a phase" is the step of the
256-step cycle the gusting blower and the lift read (a play starts at 0).  The places are read off the compiled
course where they are props (the tube, the springs, the pads, the blower, the cracks, the key, the flags) and off
the sketch's constants where they are floors.  The model is the PLAY compile (no occluders, the route search
deferred: ten seconds), except `exits` and `--chest`, which take the full one.
"""
import collections
import multiprocessing
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, "..", "..", "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import bbcourse as B                                    # noqa: E402
import bbplay as BP                                     # noqa: E402

K_L, K_R, K_U, K_D, K_HOP = B.K_L, B.K_R, B.K_U, B.K_D, B.K_HOP
PX, MX, PY, MY = K_R | K_D, K_L | K_U, K_L | K_D, K_R | K_U        # the pairs: +x, -x, +y, -y
NAMES = {0: "none", K_L: "L", K_R: "R", K_U: "U", K_D: "D", PX: "+x", MX: "-x", PY: "+y", MY: "-y"}
ALL8 = [K_L, K_R, K_U, K_D, PX, MX, PY, MY]
SEC = float(B.SEC_STEPS)
RUBBER, STEEL = 0, 1
CH = {n: 1 << i for i, n in enumerate(B.GT_CHANNELS)}
DEFAULT = os.path.join(ROOT, "apps", "bonanza", "courses", "bay.bbc")


def play_compile(path):
    held = B.PIC_NOPLAN
    B.PIC_NOPLAN = True
    try:
        return BP.compile_play(open(path).read(), os.path.basename(path))
    finally:
        B.PIC_NOPLAN = held


def ball(c, wx, wy, n=0, mat=RUBBER, ch=0):
    """a ball at rest on a tile's centre at phase n, the channels `ch` open"""
    p = B.Physics(c, play=True)
    if mat != RUBBER:
        p._setmat(mat)
    sb = p.fsl[p._fk[B.GT_KP]] if B.GT_KP in p._fk else None
    if sb is not None and ch:
        sb[0] = ch
        for i in range(len(B.GT_CHANNELS)):
            if ch >> i & 1:
                sb[2 + i] = B.GT_AFR - 1
    p.nstep = n
    p._fhook(B.H_RESET, 1)
    p.poke(wx, wy)
    return p


def cell(p):
    return (p.gx >> 12, p.gy >> 12)


def zu(p):
    return p.gz / 2048.0


def run(p, keys, n, stop=None):
    """n steps of `keys` (a key byte, or f(p, i)) -> ('FELL' | 'GOAL' | 'stop' | 'end', the step)"""
    nf = p.nfall
    for i in range(n):
        p.step(keys(p, i) if callable(keys) else keys)
        if p.nfall != nf:
            return "FELL", i
        if p.goal:
            return "GOAL", i
        if stop and stop(p):
            return "stop", i
    return "end", n


def spans(ds, per=256):
    s = sorted(ds)
    if not s:
        return "none"
    step = min(b - a for a, b in zip(s, s[1:])) if len(s) > 1 else 1
    out, a, prev = [], s[0], s[0]
    for d in s[1:] + [None]:
        if d is None or d != prev + step:
            out.append((a, prev))
            a = d
        prev = d
    if len(out) > 1 and out[0][0] == 0 and out[-1][1] + step >= per:
        out = [(out[-1][0], out[0][1])] + out[1:-1]
    return ", ".join("%d - %d" % ab for ab in out)


def rest(p, n=500):
    """let go: steps until the ball is still on the ground (or falls, or is in a goal)"""
    last, still = None, 0
    for i in range(n):
        nf = p.nfall
        p.step(0)
        if p.goal:
            return "GOAL"
        if p.nfall != nf:
            return "FELL"
        s = (p.gx >> 8, p.gy >> 8, p.air)
        still = still + 1 if s == last else 0
        last = s
        if still > 12 and not p.air:
            return "rest"
    return "moving"


class Course:
    def __init__(self, path):
        self.path = path
        self.c = c = play_compile(path)
        self.rm = rm = B.rec_map(c.tiles)
        self.start = tuple(c.src.start[0])
        pr = c.props
        self.flags = [tuple(q["at"]) for q in pr if q["kind"] == B.PK_CHECKPOINT]
        self.stand = sorted({k[:2] for k, t in rm.items() if t.kind in (B.KIND_FLOOR, B.KIND_GOAL)}
                            - {tuple(q["at"]) for q in pr if q["kind"] == B.PK_CLOCK})
        self.goals = {k[:2]: t.exit for k, t in rm.items() if t.kind == B.KIND_GOAL}
        self.key = [tuple(q["at"]) for q in pr if q["kind"] == B.GT_KK][0]
        self.gate = [tuple(q["at"]) for q in pr if q["kind"] == B.GT_KG][0]
        self.cracks = sorted(tuple(q["at"]) for q in pr if q["kind"] == getattr(B, "FK_CRACK", -1))


# ---- the sections --------------------------------------------------------------------------------------------
def m_start(L):
    c = L.c
    print("THE START %s: each arrow and pair held 12 s from a play's first step" % (L.start,))
    for k in ALL8:
        p = ball(c, *L.start)
        r, i = run(p, k, 660)
        print("   %-4s %s" % (NAMES[k], "FELL at %.1f s, last on %s" % (i / SEC, cell(p)) if r == "FELL" else
                              "at %s, z %.2f" % (cell(p), zu(p))))


def run2(p, keys, n, stop=None):
    """run(), and the last tile the ball was on the ground on"""
    nf, last = p.nfall, cell(p)
    for i in range(n):
        p.step(keys(p, i) if callable(keys) else keys)
        if p.nfall != nf:
            return "FELL", i, last
        if not p.air:
            last = cell(p)
        if p.goal:
            return "GOAL", i, last
        if stop and stop(p):
            return "stop", i, last
    return "end", n, last


def m_gangplank(L):
    c = L.c
    sx, sy = L.start
    print("THE GANGPLANK (1 wide, no rail, 2 units up over 4 tiles, dead ahead of the start)")
    on = lambda p: cell(p)[1] <= 36 and not p.air
    for k in (MY, K_U, K_R):
        r, i, last = run2(ball(c, sx, sy), k, 400, stop=on)
        print("   from the start, %-4s held: %s" % (NAMES[k], "on the Minnow in %.1f s" % (i / SEC) if r == "stop" else
                                                   "%s (last on %s)" % (r, last)))
    for x in (sx - 1, sx + 1):
        r, i, last = run2(ball(c, x, sy), MY, 400, stop=on)
        print("   from rest beside the start (%d, %d), the pair -y: %s" % (x, sy, "on the Minnow in %.1f s" % (i / SEC)
                                                                         if r == "stop" else "%s at %s" % (r, cell(p_last(c, x, sy)))))
    for d in range(0, 40, 8):
        r, i, last = run2(ball(c, sx, sy), lambda p, i: MY if i < d else (MY | (K_L if i < d + 10 else 0)), 400, stop=on)
        print("   the pair -y, then L added for 0.2 s after %.2f s: %s" % (d / SEC, "on the Minnow" if r == "stop" else
                                                                          "%s, last on %s" % (r, last)))


def p_last(c, x, y):
    p = ball(c, x, y)
    run(p, MY, 400)
    return p


def m_minnow(L):
    c = L.c
    f = L.flags[0]
    print("THE MINNOW: from the flag at the gangplank's head %s, each key held 8 s" % (f,))
    for k in ALL8:
        r, i, last = run2(ball(c, *f), k, 440)
        print("   %-4s %s" % (NAMES[k], "FELL at %.1f s, last on %s" % (i / SEC, last) if r == "FELL"
                              else "at %s z %.2f" % (cell(p_at(c, f, k)), 0)))
    for y in (33, 34, 35, 36):
        r, i, last = run2(ball(c, 38, y), MX, 600, stop=lambda p: cell(p)[0] <= 29)
        print("   from rest on (38, %d), the pair -x: %s in %.1f s, last on %s" % (y, r, i / SEC, last))


def p_at(c, f, k):
    p = ball(c, *f)
    run(p, k, 440)
    return p


def _cannon_one(c, sx, sy, k_air):
    p = ball(c, sx, sy)
    t0, nf, nl0 = p.ntube, p.nfall, p.nland
    lands, air, entered = [], 0, None
    for i in range(700):
        p.step(MX if p.ntube == t0 else k_air)
        if p.ntube > t0 and entered is None:
            entered = i
        if p.ntube > t0:
            if p.nland > nl0:
                lands.append((cell(p), round(zu(p), 2), air))
                nl0 = p.nland
            if p.air:
                air += 1
        if p.nfall != nf:
            return "FELL", lands, cell(p), air
        if entered is not None and i > entered + 30 and not p.air and rest(p, 400) in ("rest", "GOAL"):
            return "rest", lands, cell(p), air
    return "end", lands, cell(p), air


def m_cannon(L):
    c = L.c
    print("THE CANNON (the stern castle's breech): from rest on the castle, the pair -x into the breech, then a key "
          "held in the flight (none, or each pair)")
    for sx, sy in ((28, 34), (28, 33), (28, 35)):
        for k in (0, PX, MX, PY, MY):
            r, lands, at, air = _cannon_one(c, sx, sy, k)
            print("   from (%d, %d), held %-4s: %s; first landing %s, at rest %s, %.2f s airborne in all" % (
                sx, sy, NAMES[k], r, lands[0] if lands else "-", at, air / SEC))
    for y in (34, 35):
        for x0 in (31, 33, 36):
            r, i, last = run2(ball(c, x0, y), MX, 300, stop=lambda p: cell(p)[0] <= 27 and not p.air)
            print("   up the ladder: from rest on (%d, %d), the pair -x: %s" % (x0, y, "on the castle in %.1f s" % (i / SEC)
                                                                            if r == "stop" else "%s, last %s" % (r, last)))


def m_galleon(L):
    c = L.c
    kx, ky = L.key
    print("THE GALLEON: the poop (a 3/4 step) and the key %s" % ((kx, ky),))
    for y in (32, 33, 34, 35):
        ok = []
        for d in range(0, 60):
            p = ball(c, kx + 2, y)
            r, i = run(p, lambda p, i: MX | (K_HOP if i == d else 0), 200, stop=lambda p: cell(p)[0] <= kx + 1 and not p.air)
            if r == "stop":
                ok.append(d)
        print("   from rest at the step's foot (%d, %d), the pair -x and ONE Hop on step d: up for d in %s (%.2f s)"
              % (kx + 2, y, spans(ok, 999), len(ok) / SEC))
    for x0 in (13, 12):
        ok = []
        for d in range(0, 120):
            p = ball(c, x0, 35)
            r, i = run(p, lambda p, i: MX | (K_HOP if i == d else 0), 300, stop=lambda p: cell(p)[0] <= kx + 1 and not p.air)
            if r == "stop":
                ok.append(d)
        print("   rolling from rest on (%d, 35), the pair -x and ONE Hop on step d: up for d in %s (%.2f s)"
              % (x0, spans(ok, 999), len(ok) / SEC))
    p = ball(c, kx + 1, ky + 2)
    r, i = run(p, MY, 300, stop=lambda p: p.fsl[p._fk[B.GT_KP]][0] & CH["ring"])
    print("   the key: from (%d, %d) the pair -y takes it: %s" % (kx + 1, ky + 2, r == "stop"))
    for y in (31, 32):
        r, i, last = run2(ball(c, kx + 1, y, ch=CH["ring"]), PX, 400, stop=lambda p: cell(p)[0] >= 15)
        print("   from the poop (%d, %d), the pair +x down the starboard steps: %s in %.1f s, last %s" % (
            kx + 1, y, r, i / SEC, last))


def m_swim(L):
    c = L.c
    print("THE SWIM (rubber in the pool)")
    p = ball(c, 26, 35)
    r, i = run(p, MX, 300, stop=lambda p: cell(p)[0] <= 24 and not p.air)
    print("   off the castle's west edge (26, 35), the pair -x: %s at %s z %.2f in %.1f s" % (r, cell(p), zu(p), i / SEC))
    q = ball(c, 23, 35)
    r, i = run(q, MY, 400, stop=lambda q: cell(q)[1] <= 31)
    print("   from rest on the water (23, 35), the pair -y: %s at %s in %.1f s" % (r, cell(q), i / SEC))
    q = ball(c, 23, 31)
    r, i = run(q, MX, 400, stop=lambda q: cell(q)[0] <= 20)
    print("   from rest on the rim (23, 31), the pair -x up the steps: %s at %s z %.2f in %.1f s" % (r, cell(q), zu(q), i / SEC))
    for k in ALL8:
        q = ball(c, 23, 35)
        r, i = run(q, k, 440)
        print("   on the water, %-4s held 8 s: %s at %s z %.2f" % (NAMES[k], r, cell(q), zu(q)))


def m_plank(L):
    c = L.c
    f = [q for q in L.flags if q[1] == 30][0]
    print("THE PLANK: the gust blows 96 of every 256 steps; from rest on the flag %s (the key's channel open) the pair "
          "-y held from phase d" % (f,))
    ok = []
    for d in range(0, 256, 4):
        p = ball(c, *f, n=d, ch=CH["ring"])
        r, i = run(p, MY, 400, stop=lambda p: cell(p)[1] <= 21 and not p.air)
        if r == "stop":
            ok.append(d)
    blow = [n for n in range(256) if any(B.wind_force(q, (19, 27), n) for q in [])] if False else None
    print("   onto the beach for d in %s (%d of 256, %.1f s of grace)" % (spans(ok), 4 * len(ok), 4 * len(ok) / SEC))
    for k in (K_U, K_R):
        okk = []
        for d in range(0, 256, 8):
            p = ball(c, *f, n=d, ch=CH["ring"])
            r, i = run(p, k, 400, stop=lambda p: cell(p)[1] <= 21 and not p.air)
            if r == "stop":
                okk.append(d)
        print("   the one arrow %s: onto the beach for d in %s (%d of 256)" % (NAMES[k], spans(okk), 8 * len(okk)))
    p = ball(c, 19, 33, ch=CH["ring"], mat=STEEL)
    r, i = run(p, MY, 200, stop=lambda p: cell(p)[1] <= 28)
    print("   STEEL from rest on the deck (19, 33), the key held, the pair -y: past the pad as %s" % B.MAT_NAMES[p.mat])
    p = ball(c, 19, 33)
    r, i = run(p, MY, 300)
    print("   no key: the pair -y from (19, 33): %s at %s" % (r, cell(p)))


def m_spring(L):
    c = L.c
    sp = [tuple(q["at"]) for q in c.props if q["kind"] == B.PK_SPRING]
    x, y = sp[0]
    print("THE SPRING %s: the pair -y from rest on the plank (calm, phase 0) from 1, 2 and 4 boards back; a key held "
          "in the flight, none after the landing" % ((x, y),))
    for back in (1, 2, 4):
        for k in (MY, 0, PX, MX, PY):
            p = ball(c, x, y + back, n=0)
            nf, ns, phase, first, air, peak = p.nfall, p.nspr, 0, None, 0, 0
            r = "end"
            for i in range(600):
                if phase == 0 and p.nspr > ns:
                    phase = 1
                if phase == 1 and not p.air and air > 5:
                    phase = 2
                    first = (cell(p), round(zu(p), 2), round(air / SEC, 2), p.lvz)
                p.step(MY if phase == 0 else k if phase == 1 else 0)
                if phase == 1 and p.air:
                    air += 1
                    peak = max(peak, zu(p))
                if p.nfall != nf:
                    r = "FELL"
                    break
                if phase == 2 and i > 30 and rest(p, 300) == "rest":
                    r = "rest"
                    break
            print("   %d back, in the air %-4s: first landing %s (on, z, s in the air, lvz), peak z %.1f; %s at %s" % (
                back, NAMES[k], first, peak, r, cell(p)))


def m_bridge(L):
    c = L.c
    print("THE ROPE BRIDGE (cracks %s): the pair -x from rest" % (L.cracks,))
    for x in (14, 15, 17, 19):
        p = ball(c, x, 10)
        r, i = run(p, MX, 500, stop=lambda p: cell(p)[0] <= 7 and not p.air)
        print("   from (%d, 10): %s in %.1f s" % (x, "across" if r == "stop" else r, i / SEC))
    for k in (K_L, K_U):
        p = ball(c, 14, 10)
        r, i = run(p, k, 500, stop=lambda p: cell(p)[0] <= 7 and not p.air)
        print("   from (14, 10) the one arrow %s: %s" % (NAMES[k], "across" if r == "stop" else r))
    for t in (10, 20, 30, 40):
        p = ball(c, 14, 10)
        r, i = run(p, MX, t)
        r2 = rest(p)
        print("   the pair -x for %.2f s then let go: %s at %s" % (t / SEC, r2, cell(p)))
    p = ball(c, 14, 10)
    r, i = run(p, lambda p, i: MX | (K_HOP if i == 25 else 0), 500, stop=lambda p: cell(p)[0] <= 7 and not p.air)
    print("   a Hop on the bridge: %s" % ("across" if r == "stop" else r))


def m_steel(L):
    c = L.c
    print("THE CANNONBALL (steel)")
    pad = [tuple(q["at"]) for q in c.props if q["kind"] == B.PK_PAD]
    print("   pads: %s" % pad)
    p = ball(c, 20, 35, mat=STEEL)
    r, i = run(p, PX, 300, stop=lambda p: zu(p) < -0.9 and not p.air)
    print("   steel from rest at the bow's gap (20, 35), the pair +x: %s at %s z %.2f in %.1f s" % (r, cell(p), zu(p), i / SEC))
    p = ball(c, 22, 36, mat=STEEL)
    p.gz = int(ZSB * 2048)
    r, i = run(p, PY, 400, stop=lambda p: cell(p)[1] >= 39)
    print("   on the bed (22, 36), the pair +y out of the arch: %s at %s z %.2f in %.1f s" % (r, cell(p), zu(p), i / SEC))
    for f in [q for q in L.flags if q[1] >= 38]:
        for k in ALL8:
            p = ball(c, *f, mat=STEEL)
            r, i = run(p, k, 660)
            print("   from the steel flag %s, %-4s held 12 s: %s at %s" % (f, NAMES[k], r if r != "GOAL" else "GOAL exit %d" % p.exit,
                                                                     cell(p)))
        p = ball(c, *f, mat=STEEL)
        r, i = run(p, PY, 900)
        print("   from the flag, the pair +y: %s%s in %.1f s" % (r, " exit %d" % p.exit if r == "GOAL" else "", i / SEC))
    p = ball(c, 23, 41, mat=RUBBER)
    r, i = run(p, 0, 60)
    print("   RUBBER on an urchin (23, 41): %s" % r)


ZSB = -1


def _held(a):
    path, k, phases, chs, mat = a
    L = _held.L if getattr(_held, "L", None) is not None and _held.L.path == path else Course(path)
    _held.L = L
    out = []
    for key in ALL8:
        for d in phases:
            for ch in chs:
                p = ball(L.c, *k, n=d, ch=ch, mat=mat)
                last = k
                nf = p.nfall
                r = "end"
                for i in range(440):
                    p.step(key)
                    if not p.air:
                        last = cell(p)
                    if p.nfall != nf:
                        r = "FELL"
                        break
                    if p.goal:
                        r = "GOAL"
                        break
                out.append((key, r, last, cell(p)))
    return k, mat, out


def m_held(L):
    phases, chs = (0, 64, 128, 192), (0, CH["ring"])
    cells = [k for k in L.stand if k not in L.goals and k != L.gate]
    jobs = [(L.path, k, phases, chs, RUBBER) for k in cells]
    jobs += [(L.path, k, phases, (0,), STEEL) for k in cells]
    with multiprocessing.Pool(2) as pool:
        res = pool.map(_held, jobs, chunksize=4)
    off = {RUBBER: collections.Counter(), STEEL: collections.Counter()}
    stuck, n = [], 0
    for k, mat, out in res:
        n += len(out)
        if all(r == "end" and at == k for _key, r, _last, at in out):
            stuck.append((k, B.MAT_NAMES[mat]))
        for _key, r, last, _at in out:
            if r == "FELL":
                off[mat][last] += 1
    print("EVERY ARROW FROM REST ON EVERY TILE: %d tiles, each of 8 keys held 8 s from 4 phases (rubber with no key and "
          "with the key; steel with none): %d runs; tiles no key leaves: %s" % (len(cells), n, stuck or "none"))
    for mat in (RUBBER, STEEL):
        print("   %s: %d falls, by the last tile on the ground:" % (B.MAT_NAMES[mat], sum(off[mat].values())))
        for k, v in sorted(off[mat].items()):
            print("      %s %d" % (k, v))


def _soft(a):
    path, st = a
    L = _soft.L if getattr(_soft, "L", None) is not None and _soft.L.path == path else Course(path)
    _soft.L = L
    k, ch, mat = st
    out = set()
    for key in ALL8:
        for T in (30, 70, 140, 300):
            for d in (0, 64, 128, 192):
                p = ball(L.c, *k, ch=ch, n=d, mat=mat)
                r, _i = run(p, key, T)
                if r == "end":
                    r = rest(p, 400)
                chn = p.fsl[p._fk[B.GT_KP]][0] if B.GT_KP in p._fk else 0
                out.add(("GOAL", p.exit) if r == "GOAL" else "FALL" if r == "FELL" else (cell(p), chn, p.mat))
    return st, out


def m_soft(L):
    succ, todo = {}, [(L.start, 0, RUBBER)]
    with multiprocessing.Pool(2) as pool:
        while todo:
            new = []
            for st, out in pool.map(_soft, [(L.path, st) for st in todo], chunksize=2):
                succ[st] = out
                new.extend(o for o in out if isinstance(o[0], tuple) and o not in succ and o not in new)
            todo = [s for s in new if s not in succ and s[0] in L.stand]

    def closure(ok0):
        ok, more = set(), True
        while more:
            more = False
            for st, out in succ.items():
                if st not in ok and any(o in ok0 or o in ok for o in out):
                    ok.add(st)
                    more = True
        return ok
    g0, g1 = closure({("GOAL", 0)}), closure({("GOAL", 1)})
    anyg = closure({("GOAL", 0), ("GOAL", 1)})
    anyhow = closure({("GOAL", 0), ("GOAL", 1), "FALL"})
    print("NO SOFTLOCK, the key and the ball remembered: from the start, moves of one arrow or pair held 0.5 - 5.5 s "
          "from 4 phases and let go: %d states (tile, channels, ball)" % len(succ))
    print("   a finish with NO fall from %d (X, exit 0, from %d; the chest, exit 1, from %d); a finish or a fall from %d"
          % (len(anyg), len(g0), len(g1), len(anyhow)))
    print("   no finish without a fall from: %s" % (sorted(set(succ) - anyg)[:40] or "none"))
    print("   none at all from: %s" % (sorted(set(succ) - anyhow) or "none"))


def m_exits(L):
    c = B.compile_course(open(L.path).read(), fname=L.path, occluders=False)
    for name, br in (("X marks the spot", None), ("the sunken chest", "CHEST")):
        r = B.autopilot_run(c, br)
        p = B.Physics(c, play=True)
        p.tsec = 0
        for k in r["keys"]:
            p.step(k)
        print("THE RUN TO %s (%s): %s, %d steps (%.1f s), exit %s, %d falls, %d Hops, %d of %d flags, ball %s" % (
            name.upper(), "the route" if br is None else "the branch " + br,
            "at the goal" if p.goal else "NOT at a goal (%s)" % r["reason"], len(r["keys"]), len(r["keys"]) / SEC,
            p.exit if p.goal else "-", p.nfall, p.nhop, p.nckpt, len(L.flags), B.MAT_NAMES[p.mat]))


SECTIONS = collections.OrderedDict((("start", m_start), ("gangplank", m_gangplank), ("minnow", m_minnow),
                                    ("cannon", m_cannon), ("galleon", m_galleon), ("swim", m_swim), ("plank", m_plank),
                                    ("spring", m_spring), ("bridge", m_bridge), ("steel", m_steel),
                                    ("held", m_held), ("soft", m_soft), ("exits", m_exits)))


def chest(path, out):
    """the branch CHEST's run (the tool's own search over its way points) as a demo log for `--guide`; refused
    unless it ends at exit 1"""
    c = B.compile_course(path)
    r = B.autopilot_run(c, "CHEST")
    p = B.Physics(c, play=True)
    p.tsec = 0
    for k in r["keys"]:
        p.step(k)
    if not p.goal or p.exit != 1:
        sys.exit("measure.py: the branch CHEST does not end at exit 1 (%s, exit %s)" % (
            r["reason"] or "a goal", p.exit if p.goal else "-"))
    fn = os.path.join(out, "BZD%s-CHEST.BIN" % c.name)
    with open(fn, "wb") as f:
        f.write(bytes(B.encode_log(r["keys"], 0, c.ball, True, c.ident)))
    print("%s: %d steps (%.1f s), exit %d, %d falls, %d Hops, %d flags" % (fn, len(r["keys"]), len(r["keys"]) / SEC,
                                                                        p.exit, p.nfall, p.nhop, p.nckpt))


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    only = None
    for i, a in enumerate(sys.argv):
        if a == "--only":
            only = sys.argv[i + 1].split(",")
            args = [x for x in args if x != sys.argv[i + 1]]
        elif a == "--chest":
            args = [x for x in args if x != sys.argv[i + 1]]
            return chest(args[0] if args else DEFAULT, sys.argv[i + 1])
    path = args[0] if args else DEFAULT
    L = Course(path)
    for name, fn in SECTIONS.items():
        if only is None or name in only:
            fn(L)
            sys.stdout.flush()


if __name__ == "__main__":
    main()
