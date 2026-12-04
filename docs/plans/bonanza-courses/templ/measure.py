#!/usr/bin/env python3
"""THE SUNKEN TEMPLE: the MEASURED numbers of ../TEMPL.md section 3, on the tool's model (tools/bbcourse.py's
Physics; never an emulator).  Host-only; nothing in `make` runs it.

    python3 measure.py [COURSE.bbc] [--only SECTION,...]
        sections: start weir swim shrine dive causeway spikes lift bridges strict held soft exits

"The pair" is two arrows held together, which move the ball along a tile axis; "a phase" is the step of the
256-step cycle the lift and the timed bridge read (a play starts at 0).  The places are read off the compiled
course where they are props (the pads, the plate, the magnets, the spikes, the flags) and off the sketch's
constants where they are floors.  The model is the PLAY compile (no occluders, the route search deferred: ten
seconds), except `exits`, which takes the full one.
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
DEFAULT = os.path.join(ROOT, "apps", "bonanza", "courses", "templ.bbc")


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
        self.plate = [tuple(q["at"]) for q in pr if q["kind"] == B.GT_KP][0]


# ---- the sections --------------------------------------------------------------------------------------------
ZW, ZB = 5, 0                                           # the sketch's: the water's top, the bed and the undercroft
PLUS = CH["plus"]
UNDER = {(x, y) for x in range(21, 32) for y in range(33, 40)}                  # the drained undercroft
TEMPLE = {(x, y) for x in range(22, 30) for y in range(9, 24)}                  # the tiers, the flights, the terrace
EASTARM = {(x, y) for x in range(29, 32) for y in range(24, 34)}                # the spikes' arm, the lift's foot


def mat_of(p):
    return B.MAT_NAMES[p.mat]


def ch_of(p):
    return p.fsl[p._fk[B.GT_KP]][0] if B.GT_KP in p._fk else 0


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


def m_start(L):
    c = L.c
    print("THE START %s: each arrow and pair held 12 s from a play's first step" % (L.start,))
    for k in ALL8:
        p = ball(c, *L.start)
        r, i, last = run2(p, k, 660)
        print("   %-4s %s" % (NAMES[k], "FELL at %.1f s, last on %s" % (i / SEC, last) if r == "FELL" else
                              "at %s, z %.2f" % (cell(p), zu(p))))


def m_weir(L):
    c = L.c
    print("THE WEIR (x 21, y 24 - 29: the pool's open lip, the spout's current across its south half), rubber")
    for x0, y0, k, goal, what in ((22, 23, PY, lambda p: cell(p)[1] >= 24, "the ghat's foot, the pair +y into the pool"),
                                  (22, 24, MX, lambda p: cell(p) == (21, 24) and not p.air, "the water (22, 24), -x onto the weir"),
                                  (21, 24, PY, lambda p: cell(p)[1] >= 30, "the weir's head (21, 24), +y down it"),
                                  (21, 26, PY, lambda p: cell(p)[1] >= 30, "(21, 26), +y"),
                                  (21, 27, PY, lambda p: cell(p)[1] >= 30, "(21, 27), in the current, +y"),
                                  (21, 29, MY, lambda p: cell(p)[1] <= 24, "(21, 29), -y up it against nothing"),
                                  (21, 27, 0, None, "(21, 27), at rest in the current")):
        p = ball(c, x0, y0)
        r, i, last = run2(p, k, 440, stop=goal)
        print("   from %-48s %s in %.2f s, at %s z %.2f" % (what + ":", {"stop": "THERE", "FELL": "FELL", "end": "still"}.get(r, r),
                                                          i / SEC, cell(p) if r != "FELL" else last, zu(p)))
    for k in (K_L, K_D, PY, PX):
        p = ball(c, 21, 25)
        r, i, last = run2(p, k, 440, stop=lambda p: cell(p)[1] >= 30)
        print("   from (21, 25) %-4s held: %s in %.2f s, last %s" % (NAMES[k], r, i / SEC, last))


def m_swim(L):
    c = L.c
    print("THE SWIM: rubber FLOATS; from rest on a water cell, the pair +y (toward the shrine's row) held 12 s")
    for x in range(22, 28):
        for y in (24, 25):
            if (x, y) not in L.stand:
                continue
            p = ball(c, x, y)
            r, i, last = run2(p, PY, 660, stop=lambda p: cell(p)[0] <= 21 and cell(p)[1] >= 30 and not p.air)
            print("   (%d, %d): %s in %.1f s, at %s" % (x, y, {"stop": "to the shrine", "FELL": "FELL (last %s)" % (last,),
                                                          "end": "not there"}.get(r, r), i / SEC, cell(p)))
    for x0, y0 in ((24, 28), (23, 28), (22, 27)):
        p = ball(c, x0, y0)
        r, i, last = run2(p, 0, 440)
        print("   at rest in the current on (%d, %d): %s in %.1f s, last %s" % (x0, y0, r, i / SEC, last))
    for y0 in range(24, 33):
        p = ball(c, 24, y0)
        r, i, last = run2(p, 0, 440)
        if r == "FELL":
            print("   at rest on (24, %d): FELL in %.1f s" % (y0, i / SEC))


def m_shrine(L):
    c = L.c
    pad = [tuple(q["at"]) for q in c.props if q["kind"] == B.PK_PAD and B.MAT_NAMES[q.get("mat", 0)] == "steel"] \
        if False else (18, 31)
    print("THE SHRINE: its landing (20 - 21, 30 - 32, flush with the water) and its dais (17 - 19, a unit up), the "
          "steel pad %s on it" % (pad,))
    for y in (30, 31, 32):
        for t in range(0, 40, 4):
            p = ball(c, 21, y)
            r, i = run(p, lambda p, i: MX | (K_HOP if i == t else 0), 300, stop=lambda p: p.mat == STEEL)
            if r == "stop":
                print("   from rest on (21, %d), the pair -x and a Hop at %.2f s: on the pad, STEEL, in %.2f s" % (y, t / SEC, i / SEC))
                break
        else:
            print("   from rest on (21, %d): no Hop from 0 - 0.7 s puts the ball on the dais" % y)
    p = ball(c, 20, 31)
    r, i, last = run2(p, MX, 300, stop=lambda p: p.mat == STEEL)
    print("   no Hop, the pair -x from (20, 31): %s (%s, at %s)" % ("STEEL" if r == "stop" else "rubber still", r, cell(p)))


def m_dive(L):
    c = L.c
    print("THE DIVE: steel off the shrine into the water at (22, 31), down to the bed, out of the arches (22 - 23, 32)")
    for y0 in (30, 31, 32):
        for k in (PX, K_D, K_R):
            p = ball(c, 18, y0, mat=STEEL)
            t_in = t_bed = t_out = None
            nf = p.nfall
            for i in range(900):
                if t_bed is None:
                    kk = k
                else:
                    kk = PY if cell(p)[0] in (22, 23) else (MX if cell(p)[0] > 23 else PX)
                p.step(kk)
                if p.nfall != nf:
                    break
                if t_in is None and cell(p)[0] >= 22:
                    t_in = i
                if t_bed is None and zu(p) < 0.1 and not p.air:
                    t_bed = i
                if cell(p)[1] >= 33:
                    t_out = i
                    break
            print("   from rest on the dais (18, %d), %-3s held then +y to the arch: %s" % (
                y0, NAMES[k], "FELL" if p.nfall != nf else "in the water %.1f s, on the bed %s, out %s" % (
                    (t_in or 0) / SEC, "%.1f s" % (t_bed / SEC) if t_bed else "never", "%.1f s (%s)" % (t_out / SEC, cell(p))
                    if t_out else "never (%s)" % (cell(p),))))
    for x, y in ((24, 26), (25, 30), (26, 28)):
        p = ball(c, x, y, mat=STEEL)
        r, i, last = run2(p, 0, 200, stop=lambda p: zu(p) < 0.1 and not p.air)
        print("   steel dropped on the water at (%d, %d): on the bed in %.2f s" % (x, y, i / SEC))


def m_causeway(L):
    c = L.c
    px, py = L.plate
    print("THE LODESTONE CAUSEWAY (y 35, x 24 - 28, one wide; magnets at y 38 face -y) to the plate %s" % ((px, py),))
    for k in (PX, K_D, K_R):
        for x0 in (23, 24):
            p = ball(c, x0, 35, mat=STEEL)
            r, i, last = run2(p, k, 400, stop=lambda p: ch_of(p) & PLUS)
            print("   steel from rest on (%d, 35), %-3s held: %s in %.2f s, last %s" % (x0, NAMES[k], "PLATE pressed" if r == "stop"
                                                                                 else r, i / SEC, last))
    for x0 in (24, 25, 26, 27):
        p = ball(c, x0, 35, mat=STEEL)
        r, i, last = run2(p, 0, 400)
        print("   steel at rest on (%d, 35): %s in %.2f s, at %s" % (x0, r, i / SEC, last))
    p = ball(c, 24, 35, mat=RUBBER)
    r, i, last = run2(p, 0, 300)
    print("   rubber at rest on (24, 35) (no rubber comes here): %s" % r)


def m_spikes(L):
    c = L.c
    print("THE SPIKES (x 29 - 31, y 26 - 30) between the lift's foot and the plate")
    for k in (PY, K_L, K_D):
        p = ball(c, 30, 24, mat=RUBBER)
        r, i, last = run2(p, k, 400, stop=lambda p: cell(p)[1] >= 31 and not p.air)
        print("   RUBBER from the lift's foot (30, 24), %-3s held: %s at %.2f s, last %s" % (NAMES[k], r, i / SEC, last))
    for t in range(0, 60, 3):
        p = ball(c, 30, 24, mat=RUBBER)
        r, i, last = run2(p, lambda p, i: PY | (K_HOP if i == t else 0), 400, stop=lambda p: cell(p)[1] >= 31 and not p.air)
        if r != "FELL":
            print("   RUBBER, +y and a Hop at %.2f s: %s" % (t / SEC, r))
            break
    else:
        print("   RUBBER, +y and a Hop at any of 0 - 1.0 s: FELL every time (the carpet is 5 rows: a Hop clears one)")
    p = ball(c, 30, 34, mat=STEEL, ch=PLUS)
    r, i, last = run2(p, MY, 400, stop=lambda p: cell(p)[1] <= 24 and not p.air)
    print("   STEEL from the corner (30, 34), the pair -y: %s at %.2f s" % ("at the lift's foot" if r == "stop" else r, i / SEC))


def m_lift(L):
    c = L.c
    print("THE LIFT (30, 23): from rest at its foot (30, 24) at phase d, steel: the least wait (in steps of 8) after "
          "which the pair -y, then -x at the top, reaches the rubber pad")
    out = []
    for d in range(0, 256, 32):
        for w in range(0, 264, 8):
            p = ball(c, 30, 24, n=d, mat=STEEL, ch=PLUS)
            r, i = run(p, lambda p, i: 0 if i < w or (p.onp and zu(p) < 6.9) else (MY if zu(p) < 6.9 else MX), 700,
                       stop=lambda p: p.mat == RUBBER)
            if r == "stop":
                out.append("%d: wait %.1f s, there %.1f s" % (d, w / SEC, i / SEC))
                break
        else:
            out.append("%d: NEVER" % d)
    print("   " + "; ".join(out))


def m_bridges(L):
    c = L.c
    print("THE BRIDGES: the drawbridge (x 19 - 22, y 11 - 12) on the plate's channel; the timed one (x 13 - 16) down "
          "160 of every 256 steps")
    for ch in (0, PLUS):
        p = ball(c, 23, 12, ch=ch)
        r, i, last = run2(p, MX, 300, stop=lambda p: cell(p)[0] <= 18 and not p.air)
        print("   from the top tier (23, 12), the pair -x, %s: %s" % ("the plate pressed" if ch else "no plate", r))
    ok = []
    for d in range(0, 256, 4):
        p = ball(c, 17, 12, n=d, ch=PLUS)
        r, i = run(p, MX, 400, stop=lambda p: cell(p)[0] <= 12 and not p.air)
        if r == "stop":
            ok.append(d)
    print("   from rest on the pier (17, 12) at phase d, the pair -x: across for d in %s (%d of 256)" % (spans(ok), 4 * len(ok)))


def m_strict(L):
    """the two crossings, strict: no RUBBER state in the undercroft, no STEEL state on the temple's side of the pool"""
    succ = soft_states(L)
    rub_under = sorted(st for st in succ if st[2] == RUBBER and st[0] in UNDER)
    steel_up = sorted(st for st in succ if st[2] == STEEL and st[0] in TEMPLE)
    rub_arm = sorted({st[0] for st in succ if st[2] == RUBBER and st[0] in EASTARM})
    print("STRICT, over the soft search's %d states (every arrow and pair held 0.5 - 5.5 s from 4 phases, from the "
          "start on):" % len(succ))
    print("   RUBBER in the undercroft (under the pool): %s" % (rub_under or "never"))
    print("   STEEL on the temple's side (over the pool): %s" % (steel_up or "never"))
    print("   RUBBER in the spikes' arm (the lift ridden down): %s" % (rub_arm or "never"))


def _held(a):
    path, k, phases, chs, mat = a
    L = _held.L if getattr(_held, "L", None) is not None and _held.L.path == path else Course(path)
    _held.L = L
    out = []
    for key in ALL8:
        for d in phases:
            for ch in chs:
                p = ball(L.c, *k, n=d, ch=ch, mat=mat)
                last, edge, was_air = k, k, False
                nf = p.nfall
                r = "end"
                for i in range(440):
                    p.step(key)
                    if p.air and not was_air:
                        edge = last         # the tile a flight (or the fall that respawns) left from
                    was_air = p.air
                    if not p.air:
                        last = cell(p)
                    if p.nfall != nf:       # (counted at the respawn, after the ball is put back: the tile
                        r = "FELL"          # it fell from is the one its last flight left)
                        last = edge
                        break
                    if p.goal:
                        r = "GOAL"
                        break
                out.append((key, r, last, cell(p)))
    return k, mat, out


def m_held(L):
    phases, chs = (0, 64, 128, 192), (0, PLUS)
    cells = [k for k in L.stand if k not in L.goals]
    jobs = [(L.path, k, phases, chs, RUBBER) for k in cells if k not in UNDER]
    jobs += [(L.path, k, phases, (0,), STEEL) for k in cells if k in STEEL_TILES]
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
    print("EVERY ARROW FROM REST ON EVERY TILE: %d tiles, each of 8 keys held 8 s from 4 phases (rubber with the plate "
          "unpressed and pressed; steel on the %d tiles of its way): %d runs; tiles no key leaves: %s"
          % (len(cells), sum(1 for k in cells if k in STEEL_TILES), n, stuck or "none"))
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


_SOFT = {}


def soft_states(L):
    """the soft search (every arrow or pair held 0.5 - 5.5 s from 4 phases, then let go), from the start: {state: its
    outcomes}, a state (tile, channels, ball); computed once a run"""
    if L.path in _SOFT:
        return _SOFT[L.path]
    succ, todo = {}, [(L.start, 0, RUBBER)]
    with multiprocessing.Pool(2) as pool:
        while todo:
            new = []
            for st, out in pool.map(_soft, [(L.path, st) for st in todo], chunksize=2):
                succ[st] = out
                new.extend(o for o in out if isinstance(o[0], tuple) and o not in succ and o not in new)
            todo = [s for s in new if s not in succ and s[0] in L.stand]
    _SOFT[L.path] = succ
    return succ


def m_soft(L):
    succ = soft_states(L)

    def closure(ok0):
        ok, more = set(), True
        while more:
            more = False
            for st, out in succ.items():
                if st not in ok and any(o in ok0 or o in ok for o in out):
                    ok.add(st)
                    more = True
        return ok
    g0 = closure({("GOAL", 0)})
    anyhow = closure({("GOAL", 0), "FALL"})
    print("NO SOFTLOCK, the plate and the ball remembered: from the start, moves of one arrow or pair held 0.5 - 5.5 s "
          "from 4 phases and let go: %d states (tile, channels, ball)" % len(succ))
    print("   the cup with NO fall from %d; the cup or a fall from %d" % (len(g0), len(anyhow)))
    print("   no finish without a fall from: %s" % (sorted(set(succ) - g0)[:40] or "none"))
    print("   none at all from: %s" % (sorted(set(succ) - anyhow) or "none"))


def m_exits(L):
    c = B.compile_course(open(L.path).read(), fname=L.path, occluders=False)
    r = B.autopilot_run(c, None)
    p = B.Physics(c, play=True)
    p.tsec = 0
    hops, mats, plate = [], [], None
    for i, k in enumerate(r["keys"]):
        n, m0 = p.nhop, p.mat
        p.step(k)
        if p.nhop > n:
            hops.append("%.1f s at %s" % (i / SEC, cell(p)))
        if p.mat != m0:
            mats.append("%s at %.1f s on %s" % (B.MAT_NAMES[p.mat], i / SEC, cell(p)))
        if plate is None and ch_of(p) & PLUS:
            plate = "%.1f s" % (i / SEC)
    print("THE ROUTE DEMO (the autopilot on the course's way points): %s, %d steps (%.1f s), %d falls, %d Hops, %d of %d "
          "flags, ball %s" % ("at the cup" if p.goal else "NOT at the cup (%s)" % r["reason"], len(r["keys"]),
                              len(r["keys"]) / SEC, p.nfall, p.nhop, p.nckpt, len(L.flags), B.MAT_NAMES[p.mat]))
    print("   its Hops: %s" % ("; ".join(hops) or "none"))
    print("   its balls: %s; the plate pressed at %s" % ("; ".join(mats) or "rubber throughout", plate or "never"))


SECTIONS = collections.OrderedDict((("start", m_start), ("weir", m_weir), ("swim", m_swim), ("shrine", m_shrine),
                                    ("dive", m_dive), ("causeway", m_causeway), ("spikes", m_spikes),
                                    ("lift", m_lift), ("bridges", m_bridges), ("strict", m_strict),
                                    ("held", m_held), ("soft", m_soft), ("exits", m_exits)))
# the tiles a steel ball is on in play: the shrine and its weir, the pool and its bed, the undercroft, the spikes' arm
STEEL_TILES = {(x, y) for x in range(17, 28) for y in range(24, 33)} | UNDER | EASTARM


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    only = None
    for i, a in enumerate(sys.argv):
        if a == "--only":
            only = sys.argv[i + 1].split(",")
            args = [x for x in args if x != sys.argv[i + 1]]
    path = args[0] if args else DEFAULT
    L = Course(path)
    for name, fn in SECTIONS.items():
        if only is None or name in only:
            fn(L)
            sys.stdout.flush()


if __name__ == "__main__":
    main()
