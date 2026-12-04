#!/usr/bin/env python3
"""DRAGON'S SPINE: the MEASURED numbers of ../SPINE.md section 3, on the tool's model (tools/bbcourse.py's
Physics; never an emulator).  Host-only; nothing in `make` runs it.

    python3 measure.py [COURSE.bbc] [--only SECTION,...]
        sections: lesson slalom spines gaps surf scales claws wing breath jaws start held soft exits
    python3 measure.py [COURSE.bbc] --dither LOG ...
        the dither map (SPEC.md 141.17.6.5 item 4) on these runs alone, both cards
    python3 measure.py [COURSE.bbc] --scale DIR
        DIR/BZDSPINE-SCALE.BIN: the SCALE branch's run (steel's low road) as a demo log, for
        `bbcourse.py --guide --log`

"The pair" is two arrows held together, which move the ball along a tile axis.  "A phase" is the step of the
course's clock a ball is set down on (a play starts at 0): every timer here is a power of two (the lesson's 256,
the back's and the jaws' 128, the wing's 128, the breath's 128), so phases 0 - 255 are all of them.  A step is
1/54.6 s (18.3 ms).  A death is a fall or a shatter on a spike (both respawn: `nfall`).  The places are the
sketch's constants.  The model is the PLAY compile (no occluders: seconds), except `exits` and `--scale`.
"""
import collections
import multiprocessing
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, "..", "..", "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "tools"))
sys.path.insert(0, HERE)
import bbcourse as B                                    # noqa: E402
import bbplay as BP                                     # noqa: E402
import sketch as S                                      # noqa: E402

K_L, K_R, K_U, K_D, H = B.K_L, B.K_R, B.K_U, B.K_D, B.K_HOP
PX, MX, PY, MY = K_R | K_D, K_L | K_U, K_L | K_D, K_R | K_U        # the pairs: +x, -x, +y, -y
NAMES = {0: "none", K_L: "L", K_R: "R", K_U: "U", K_D: "D", PX: "+x", MX: "-x", PY: "+y", MY: "-y"}
ALL8 = [K_L, K_R, K_U, K_D, PX, MX, PY, MY]
SEC = float(B.SEC_STEPS)
MS = 1000.0 / SEC
RUBBER, STEEL = 0, 1
MATN = {RUBBER: "rubber", STEEL: "steel"}
COURSE = os.path.join(ROOT, "apps", "bonanza", "courses", "spine.bbc")


def play_compile(path):
    held = B.PIC_NOPLAN
    B.PIC_NOPLAN = True
    try:
        return BP.compile_play(open(path).read(), os.path.basename(path))
    finally:
        B.PIC_NOPLAN = held


def ball(c, wx, wy, n=0, mat=RUBBER, vx=0, vy=0):
    """a ball at rest on a tile's centre at phase n"""
    p = B.Physics(c, play=True)
    if mat != RUBBER:
        p._setmat(mat)
    p.nstep = n
    p._fhook(B.H_RESET, 1)
    p.poke(wx, wy, vx, vy)
    return p


def cell(p):
    return (p.gx >> 12, p.gy >> 12)


def fx(p):
    return p.gx / 4096.0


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


def spans(ds, per, step=1):
    """phases that worked, as runs 'a - b' (wrapping at per), and how many"""
    s = sorted(ds)
    if not s:
        return "none"
    out, a, prev = [], s[0], s[0]
    for d in s[1:] + [None]:
        if d is None or d != prev + step:
            out.append((a, prev))
            a = d
        prev = d
    if len(out) > 1 and out[0][0] == 0 and out[-1][1] + step >= per:
        out = [(out[-1][0], out[0][1])] + out[1:-1]
    return ", ".join("%d - %d" % ab if ab[0] != ab[1] else "%d" % ab[0] for ab in out)


def grace(ds, per, step=1):
    """the LONGEST run of consecutive phases that worked (wrapping), in steps and ms: the grace a player has"""
    s = set(ds)
    if len(s) * step >= per:
        return "every phase"
    best = 0
    for a in s:
        if (a - step) % per in s:
            continue
        n = 0
        while (a + n * step) % per in s:
            n += 1
        best = max(best, n)
    return "%d steps (%d ms)" % (best * step, best * step * MS)


def phases(c, per, fn, step=2):
    """fn(c, d) -> bool over phases 0, step, .. per - step"""
    ok = [d for d in range(0, per, step) if fn(c, d)]
    return ok, "through on %d of %d phases (%s); the longest window %s" % (
        len(ok), per // step, spans(ok, per, step), grace(ok, per, step))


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


# ---- the tail ------------------------------------------------------------------------------------------------
def m_lesson(L):
    c = L.c
    X, Y = S.LESSON_X, S.LESSON_Y
    print("THE LESSON (the tail runs -x: the spine row y %d up its middle, a lane either side; period 256, up 96, "
          "a tile every 32 steps, rippling -x with the ball)" % Y)
    for lane in (Y - 1, Y, Y + 1):
        def f(c, d, lane=lane):
            p = ball(c, X, lane, n=d)
            r, _i = run(p, MX, 400, stop=lambda p: cell(p)[0] <= X - 1 and not p.air)
            return r == "stop"
        _ok, txt = phases(c, 256, f, 4)
        print("   from rest on (%d, %d), the pair -x to x %d: %s" % (X, lane, X - 1, txt))
        def g(c, d, lane=lane):
            p = ball(c, X, lane, n=d)
            r, _i = run(p, MX, 600, stop=lambda p: cell(p)[0] <= 39 and not p.air)
            return r == "stop"
        _ok, txt = phases(c, 256, g, 4)
        print("   from rest on (%d, %d), the pair -x down the whole row to x 39: %s" % (X, lane, txt))


def m_slalom(L):
    c = L.c
    X, Y = S.LESSON_X, S.LESSON_Y
    print("THE CROSSING (the tail plate at (41 - 42, 45 - 46) shuts the near lane y 45: the spine row y %d is crossed "
          "once)" % Y)
    for start, key, stop, what in (((X, Y + 1), MX, lambda p: cell(p)[0] <= 40 and not p.air,
                                    "(%d, %d) -x: the near lane, into the plate" % (X, Y + 1)),
                                   ((X, Y + 1), MY, lambda p: cell(p)[1] <= Y - 1 and not p.air,
                                    "(%d, %d) -y across the spine row" % (X, Y + 1)),
                                   ((X, Y - 1), MX, lambda p: cell(p)[0] <= 39 and not p.air,
                                    "(%d, %d) -x down the far lane" % (X, Y - 1))):
        def f(c, d, start=start, key=key, stop=stop):
            p = ball(c, *start, n=d)
            r, _i = run(p, key, 400, stop=stop)
            return r == "stop"
        _ok, txt = phases(c, 256, f, 4)
        print("   %s: %s" % (what, txt))


# ---- the back ------------------------------------------------------------------------------------------------
# The back runs on the DIAGONAL: U alone moves the ball -x and -y at once, straight up the screen.  Along it, a
# cell's place is x + y; vertebra i is the 3 x 3 square round S.VC[i], its hip-end corner (cx + 1, cy + 1), its
# spines the anti-diagonal through (cx, cy), its head-end corner (cx - 1, cy - 1), and the next landing (cx - 3, cy - 3)
D = K_U
NAMES[D] = "U"


def ssum(p):
    return (p.gx + p.gy) / 4096.0


def landing(i):
    cx, cy = S.VC[i]
    return (cx - 3, cy - 3)


def m_spines(L):
    c = L.c
    print("THE BACK'S SPINES, one vertebra at a time (rubber at rest on its HIP-end corner (cx + 1, cy + 1), U held "
          "until it is on the head-end corner (cx - 1, cy - 1); period %d, up %d, a diagonal cell every %d steps)" % (
              S.BACK_PER, S.BACK_ON, S.BACK_STEP))
    for i, (cx, cy) in enumerate(S.VC):
        def f(c, d, cx=cx, cy=cy):
            p = ball(c, cx + 1, cy + 1, n=d)
            r, _i = run(p, D, 200, stop=lambda p: ssum(p) < cx + cy - 0.8 and not p.air)
            return r == "stop"
        _ok, txt = phases(c, S.BACK_PER, f, 2)
        print("   vertebra %d (centre %s): %s" % (i + 1, (cx, cy), txt))


def m_gaps(L):
    c = L.c
    print("THE GAPS between the vertebrae (the void cell on the diagonal, and the two beside it): from rest on the "
          "head-end corner (cx - 1, cy - 1), U held, a Hop TAPPED on step k (or HELD from it, or none): onto the "
          "next landing (cx - 3, cy - 3) on the ground")
    for mat in (RUBBER, STEEL):
        for i, (cx, cy) in enumerate(S.VC):
            lx, ly = landing(i)
            done = lambda p, lx=lx, ly=ly: ssum(p) < lx + ly + 1.6 and not p.air
            res = {}
            for name, mk in (("tap", lambda k: lambda p, s: D | (H if s == k else 0)),
                             ("held", lambda k: lambda p, s: D | (H if s >= k else 0))):
                ok = []
                for k in range(0, 60):
                    p = ball(c, cx - 1, cy - 1, n=S.BACK_PER // 2, mat=mat)
                    r, _i = run(p, mk(k), 160, stop=done)
                    if r == "stop":
                        ok.append(k)
                res[name] = "%d of 60 (%s)" % (len(ok), spans(ok, 999)) if ok else "none"
            p = ball(c, cx - 1, cy - 1, n=S.BACK_PER // 2, mat=mat)
            r, _i = run(p, D, 160, stop=done)
            # a running start: from rest on the hip-end corner as the spine sinks, U held, a Hop tapped as the ball
            # passes t of the way across the head-end corner cell (1 its near edge, 0 its far edge)
            presses = []
            base = (cx - 1) + (cy - 1)
            for t100 in range(100, -10, -2):
                p = ball(c, cx + 1, cy + 1, n=(S.BACK_ON - S.back_seed(cx, cy)) % S.BACK_PER, mat=mat)
                st = {"at": None}

                def k(p, s, t=t100 / 50.0, st=st):
                    if st["at"] is None and ssum(p) < base + t:
                        st["at"] = s
                        return D | H
                    return D
                r2, _i = run(p, k, 200, stop=done)
                if r2 == "stop" and st["at"] is not None:
                    presses.append((st["at"], t100))
            run_ok = sorted({a for a, _t in presses})
            print("   %s, the gap after vertebra %d: rolled %s; tap %s; held %s; running from the hip-end corner, a "
                  "tap: %s" % (MATN[mat], i + 1, "ACROSS" if r == "stop" else r, res["tap"], res["held"],
                               "pressed on steps %s (%d ms), as the ball was %.2f .. %.2f of the way across the "
                               "head-end cell" % (spans(run_ok, 999), (run_ok[-1] - run_ok[0] + 1) * MS,
                                                  1 - max(t for _a, t in presses) / 100.0,
                                                  1 - min(t for _a, t in presses) / 100.0) if run_ok else "none"))


RUNUP = (38, 44)                                        # the waist's corner: the hip is the back's run-up


def surf_policy(t=0.8, hold=1):
    """a player on the back who never stops: U held; ONE Hop at each vertebra, pressed on the ground as the ball is
    t of the way across its head-end corner cell (sum (cx - 1) + (cy - 1) + 2 (1 - t))"""
    st = {"t": -99, "done": set()}

    def keys(p, s):
        sm = ssum(p)
        if not p.air:
            for j, (cx, cy) in enumerate(S.VC):
                base = (cx - 1) + (cy - 1)
                if j not in st["done"] and base - 0.5 < sm <= base + 2 * (1 - t):
                    st["done"].add(j)
                    st["t"] = s
        return D | (H if s - st["t"] < hold else 0)
    return keys


def m_surf(L):
    c = L.c
    lx, ly = S.LANDING
    print("THE RUN over the whole back, NOT STOPPING: rubber from rest on the waist's corner %s at phase d, U held "
          "(the hip is the run-up), ONE Hop at each vertebra's head-end corner, to the withers' corner %s" % (
              RUNUP, S.LANDING))
    for t in (0.6, 0.7, 0.8, 0.9):
        def f(c, d, t=t):
            p = ball(c, RUNUP[0], RUNUP[1], n=d)
            r, i = run(p, surf_policy(t), 900, stop=lambda p: ssum(p) < lx + ly + 1.6 and not p.air)
            if r != "stop":
                return False
            r2, _i = run(p, 0, 200)              # and, let go, it stays on the withers
            return r2 == "end"
        _ok, txt = phases(c, S.BACK_PER, f, 2)
        print("   the Hop pressed %.1f of the way across: %s" % (t, txt))
    # the window for the Hop itself, at a phase the run is on: the earliest and latest press that still lands
    for d in (0, 32, 112):
        ok = []
        for t100 in range(30, 101, 5):
            p = ball(c, RUNUP[0], RUNUP[1], n=d)
            r, i = run(p, surf_policy(t100 / 100.0), 900, stop=lambda p: ssum(p) < lx + ly + 1.6 and not p.air)
            if r == "stop":
                ok.append(t100)
        print("   phase %d: the Hop lands every gap when pressed %s of the way across (in hundredths)" % (
            d, spans(ok, 999, 5)))


# ---- the low road ---------------------------------------------------------------------------------------------
def flank_keys(p, s):
    """steel's road: -y up the flank's first run (x 36 - 37) to y 28, then -x along to the withers"""
    if fx(p) > 35:
        if p.gy / 4096.0 > S.LOW_Y + 1.5:
            return MY
        if p.gvy < 0:
            return K_L                   # the corner: -x, and +y against the run up the screen
    if p.gy / 4096.0 > S.LOW_Y + 0.6:
        return K_U                       # the claws pull +y: steer back up (-x and -y)
    return MX


def on_withers(p):
    return cell(p)[0] <= S.LANDING[0] and cell(p)[1] <= S.LANDING[1] and not p.air


def m_scales(L):
    c = L.c
    print("THE SCALES (fixed spikes the length of the flank, bare stripes at the claws): the flank's way held (-y up "
          "its first run, then -x along)")
    for mat in (STEEL, RUBBER):
        for start in ((S.STEEL_PAD, (37, S.FLANK_Y[1]), (36, S.LOW_Y)) if mat == STEEL else
                      ((37, S.FLANK_Y[1]), (36, S.LOW_Y))):
            p = ball(c, *start, mat=mat)
            r, i = run(p, flank_keys, 1500, stop=on_withers)
            print("   %s from rest on %s: %s after %.1f s" % (
                MATN[mat], start, "on the withers at %s" % (cell(p),) if r == "stop" else r, i / SEC))
    best = None
    for k in range(0, 120, 2):
        for hold in (1, 30):
            p = ball(c, 37, S.FLANK_Y[1] + 1)
            r, i = run(p, lambda p, s, k=k, hold=hold: flank_keys(p, s) | (H if k <= s < k + hold else 0), 900,
                       stop=on_withers)
            far = cell(p)[1] + (cell(p)[0] - 37)
            if best is None or far < best[0]:
                best = (far, k, hold, r, cell(p))
            if r == "stop":
                print("   RUBBER CROSSED with a Hop at %d held %d" % (k, hold))
    print("   rubber from the flank's foot %s, its way held and a Hop tapped or held at every k of 60: no crossing "
          "unless printed above" % ((37, S.FLANK_Y[1] + 1),))
    for start in (S.HIP, S.VC[0], landing(0)):
        p = ball(c, *start, mat=STEEL)
        r, i = run(p, D, 900, stop=on_withers)
        print("   steel from rest on %s on the back, U held: %s" % (start, r if r != "stop" else "on the withers"))


def m_claws(L):
    c = L.c
    print("THE CLAWS (magnets off the flank's near edge at x %s, pulling +y): steel" % (S.CLAWS,))
    for x in S.CLAWS:
        for y in (S.LOW_Y - 1, S.LOW_Y):
            p = ball(c, x, y, mat=STEEL)
            r, i = run(p, 0, 400)
            print("   at rest on (%d, %d), let go 7 s: %s" % (x, y, "FELL (dragged off)" if r == "FELL" else "still at %s" % (cell(p),)))
        for y in (S.LOW_Y - 1, S.LOW_Y):
            p = ball(c, x + 2, y, mat=STEEL)
            r, i = run(p, MX, 300, stop=lambda p, x=x: cell(p)[0] <= x - 2)
            print("   from rest on (%d, %d), the pair -x past it: %s at %s" % (x + 2, y, "past" if r == "stop" else r, cell(p)))


# ---- the wings and the neck -----------------------------------------------------------------------------------
def wing_rider(p, s, st):
    """onto the root (WING_ROOT) from the torso, up to its back row, then -x against the shoulder's
    face until the plate lifts the ball to it"""
    x, y = fx(p), p.gy / 4096.0
    if st.get("ph", 0) == 0:
        if x < S.WING_ROOT[0] + 0.3:
            return PX
        st["ph"] = 1
    if st["ph"] == 1:
        if y > S.WING_ROOT[1] - 0.6:
            return MY
        st["ph"] = 2
    return MX


def m_wing(L):
    c = L.c
    print("THE WINGBEAT (a timed see-saw, period 128, its root at x %d: the lift from the torso, z %g, to the neck's "
          "foot, z %g)" % (S.WING_ROOT[0], S.ZW, S.ZU))
    on = lambda p: cell(p)[0] <= S.WING_ROOT[0] - 1 and cell(p)[1] <= S.NECK_Y1 - 1 and p.gz / 2048.0 >= S.ZU - 0.1 and not p.air
    for go in (0, 1):
        def f(c, d, go=go):
            p = ball(c, S.WING_ROOT[0] - 1, S.WING_ROOT[1], n=d)
            st = {}
            r, _i = run(p, lambda p, s: wing_rider(p, s, st), 500, stop=on)
            return r == "stop"
        if go:
            break
        ok, txt = phases(c, 128, f, 2)
        print("   from rest on the torso (%d, %d) at phase d: +x onto the root, -y to its back row, -x against the "
              "shoulder until lifted (9 s at most): %s" % (S.WING_ROOT[0] - 1, S.WING_ROOT[1], txt))
    # how long the ride takes from the best phase
    if ok:
        p = ball(c, S.WING_ROOT[0] - 1, S.WING_ROOT[1], n=ok[0])
        st = {}
        r, i = run(p, lambda p, s: wing_rider(p, s, st), 500, stop=on)
        print("   from phase %d: on the shoulder after %.1f s" % (ok[0], i / SEC))


def m_breath(L):
    c = L.c
    print("THE BREATH (two gusting blowers down the neck, x %d - %d: blowing %d steps in 128, a lull of %d): "
          "rubber, the pair -y held from rest at phase d" % (S.FLAG1[0] - 1, S.FLAG1[0], S.GUST[0], S.GUST[1]))
    for start, ystop, what in ((S.FLAG1, S.FLAG1[1] - 3, "flag 1 -> landing A (ramp 1)"),
                               (S.LANDINGS[0], S.LANDINGS[1][1] + 1, "landing A -> landing B (ramp 2)"),
                               (S.LANDINGS[1], S.SNOUT_Y1 - 1, "landing B -> the snout (ramp 3)"),
                               (S.FLAG1, S.SNOUT_Y1 - 1, "flag 1 -> the snout, no stop")):
        def f(c, d, start=start, ystop=ystop):
            p = ball(c, *start, n=d)
            r, _i = run(p, MY, 600, stop=lambda p: cell(p)[1] <= ystop and not p.air)
            return r == "stop"
        _ok, txt = phases(c, 128, f, 2)
        print("   %s: %s" % (what, txt))
    lane = S.LANDINGS[1][0]
    for a, ystop, what in ((S.ALCOVES[0], S.SNOUT_Y1 - 1, "the alcove -> the snout"),):
        def f(c, d, a=a, ystop=ystop):
            p = ball(c, *a, n=d)
            st = {"ph": 0}

            def pol(p, s):
                if st["ph"] == 0:
                    if abs(fx(p) - (lane + 0.5)) > 0.3:
                        return MX if fx(p) > lane + 0.5 else PX
                    st["ph"] = 1
                return MY
            r, _i = run(p, pol, 600, stop=lambda p: cell(p)[1] <= ystop and not p.air)
            return r == "stop"
        _ok, txt = phases(c, 128, f, 2)
        print("   %s (out to the lane x %d, then -y): %s" % (what, lane, txt))
    for a in S.ALCOVES:
        held = 0
        for d in range(0, 128, 8):
            p = ball(c, *a, n=d)
            r, _i = run(p, 0, 300)
            held += r == "end" and cell(p) == a
        print("   at rest in the alcove %s, 5.5 s from 16 phases: still there on %d" % (a, held))
    for a in S.LANDINGS:
        held = 0
        for d in range(0, 128, 8):
            p = ball(c, *a, n=d)
            r, _i = run(p, 0, 300)
            held += r == "end" and cell(p)[1] <= a[1] + 1
        print("   at rest on the landing %s, 5.5 s from 16 phases: not blown off it on %d" % (a, held))


def m_jaws(L):
    c = L.c
    print("THE JAWS (two rows of teeth y %s, in unison, period 128 up %d): from rest on flag 2 %s at phase d" % (
        S.TEETH_Y, S.JAW_ON, S.FLAG2))
    for key, what in ((MY, "the pair -y"), (K_U, "U (the diagonal, toward the cup)")):
        def f(c, d, key=key):
            p = ball(c, *S.FLAG2, n=d)
            r, _i = run(p, key, 300, stop=lambda p: cell(p)[1] <= min(S.TEETH_Y) - 1 and not p.air)
            return r == "stop"
        _ok, txt = phases(c, 128, f, 2)
        print("   %s: %s" % (what, txt))


# ---- the whole course -----------------------------------------------------------------------------------------
def m_start(L):
    c = L.c
    print("THE START %s: each arrow and pair held 12 s" % (L.start,))
    for k in ALL8:
        p = ball(c, *L.start)
        r, i = run(p, k, 660)
        print("   %-2s: %s" % (NAMES[k], "FELL at %.1f s" % (i / SEC) if r == "FELL" else "at rest on %s" % (cell(p),)))


def _held_one(args):
    path, k, mat = args
    c = _C[0]
    falls, moved = [], 0
    for key in ALL8:
        p = ball(c, *k, mat=mat)
        r, _i = run(p, key, 660)
        if r == "FELL":
            falls.append(NAMES[key])
        moved += r != "end" or cell(p) != k
    return k, mat, falls, moved


_C = [None]


def _init(path):
    _C[0] = play_compile(path)


def mats_for(k):
    """the balls that can be on a tile: steel from the hip's pad to the withers' pad (and back up onto the back)"""
    x, y = k
    if (x >= 23 and 27 <= y <= S.CLAW_Y) or (36 <= x <= 37 and 27 <= y <= 39) or \
            (S.HIP[0] <= x <= S.HIP[0] + 3 and S.HIP[1] <= y <= S.HIP[1] + 5) or (x + y <= 74 and abs(x - y + 6) <= 2):
        return (RUBBER, STEEL)
    return (RUBBER,)


def m_held(L):
    jobs = [(L.path, k, m) for k in L.stand for m in mats_for(k)]
    with multiprocessing.Pool(2, _init, (L.path,)) as pool:
        out = pool.map(_held_one, jobs, chunksize=8)
    stuck = [(k, MATN[m]) for k, m, _f, mv in out if not mv]
    print("EVERY ARROW FROM REST ON EVERY TILE (%d tile-balls, 12 s each): none moves %s" % (len(out), stuck))
    by = collections.defaultdict(list)
    for k, m, f, _mv in out:
        if f:
            by[len(f)].append("(%d,%d)%s" % (k[0], k[1], "s" if m == STEEL else ""))
    for n in sorted(by, reverse=True):
        print("   %d of the 8 end in a death from: %s" % (n, " ".join(by[n])))


def settle(p):
    last, still = None, 0
    for _ in range(500):
        nf = p.nfall
        p.step(0)
        if p.goal:
            return "GOAL"
        if p.nfall != nf:
            return "FALL"
        st = (p.gx >> 8, p.gy >> 8, p.air)
        still = still + 1 if st == last else 0
        last = st
        if still > 12 and not p.air:
            break
    return (cell(p), p.mat)


def _soft_one(args):
    k, mat = args
    c = _C[0]
    out = set()
    for key in ALL8 + [k_ | H for k_ in ALL8]:
        for T in (30, 70, 140, 300):
            for d in (0, 40, 80):
                p = ball(c, *k, n=d, mat=mat)
                r, _i = run(p, (lambda p, s, key=key: key if s < 12 or not key & H else key & ~H) if key & H else key, T)
                out.add("GOAL" if r == "GOAL" else "FALL" if r == "FELL" else settle(p))
    return (k, mat), out


def m_soft(L):
    states = [(k, m) for k in L.stand + [f for f in L.flags if f not in L.stand] for m in mats_for(k)]
    with multiprocessing.Pool(2, _init, (L.path,)) as pool:
        succ = dict(pool.map(_soft_one, states, chunksize=4))

    def closure(ok0):
        ok, more = set(), True
        while more:
            more = False
            for k, out in succ.items():
                if k not in ok and any(o in ok0 or o in ok for o in out):
                    ok.add(k)
                    more = True
        return ok
    nofall, anyhow = closure({"GOAL"}), closure({"GOAL", "FALL"})
    print("NO SOFTLOCK AT REST: %d tile-balls, moves of one arrow or pair (or with a Hop) held 0.5 - 5.5 s from "
          "phases 0, 40 and 80 and let go: the goal with NO death from %d, a goal or a death (a respawn) from %d" % (
              len(succ), len(nofall), len(anyhow)))
    nm = lambda s: sorted("(%d,%d)%s" % (k[0], k[1], "s" if m == STEEL else "") for k, m in s)
    print("   not without a death: %s" % " ".join(nm(set(succ) - nofall)))
    print("   not at all: %s" % " ".join(nm(set(succ) - anyhow)))


def m_exits(L):
    c = B.compile_course(open(L.path).read(), fname=L.path)
    for br in [None] + sorted(c.src.branches):
        r = B.autopilot_run(c, br)
        p = B.Physics(c, play=True)
        p.tsec = 0
        for k in r["keys"]:
            p.step(k)
        print("THE RUN %s: %s, %d steps (%.1f s), exit %s, %d deaths, %d Hops, %d of %d flags, ball %s" % (
            "(the route)" if br is None else "(the branch %s)" % br, "at the goal" if p.goal else
            "NOT at a goal (%s)" % r["reason"], len(r["keys"]), len(r["keys"]) / SEC, p.exit if p.goal else "-",
            p.nfall, p.nhop, p.nckpt, len(L.flags), MATN.get(p.mat, p.mat)))


def branch_log(path, out, br="SCALE"):
    c = B.compile_course(open(path).read(), fname=path)
    r = B.autopilot_run(c, br)
    p = B.Physics(c, play=True)
    p.tsec = 0
    for k in r["keys"]:
        p.step(k)
    if not p.goal:
        sys.exit("measure.py: the branch %s does not reach the goal (%s)" % (br, r["reason"]))
    fn = os.path.join(out, "BZD%s-%s.BIN" % (c.name, br))
    with open(fn, "wb") as f:
        f.write(bytes(B.encode_log(r["keys"], 0, c.ball, True, c.ident)))
    print("%s: %d steps (%.1f s), exit %d, %d deaths, %d Hops, %d flags" % (fn, len(r["keys"]), len(r["keys"]) / SEC,
                                                                         p.exit, p.nfall, p.nhop, p.nckpt))


def camdither(path, logs):
    """THE DITHER MAP on this course's own runs (the whole-list --camcheck is the lead's): each log, both cards,
    the guide's taps -> the samples and how many reverse"""
    c = B.compile_course(open(path).read(), fname=path)
    for fn in logs:
        log = open(fn, "rb").read()
        for herc in (False, True):
            out = B.cam_dither(c, herc, log=log)
            print("%s, %s: %s" % (os.path.basename(fn), "Hercules" if herc else "CGA", "; ".join(
                "tap %d: %d samples, %d reverse" % (t, len(v), sum(1 for q in v if q[2] > q[3]))
                for t, v in sorted(out.items()))))


SECTIONS = collections.OrderedDict((
    ("lesson", m_lesson), ("slalom", m_slalom), ("spines", m_spines), ("gaps", m_gaps), ("surf", m_surf),
    ("scales", m_scales), ("claws", m_claws), ("wing", m_wing), ("breath", m_breath),
    ("jaws", m_jaws), ("start", m_start), ("held", m_held), ("soft", m_soft), ("exits", m_exits)))


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    only = None
    for i, a in enumerate(sys.argv):
        if a == "--only":
            only = sys.argv[i + 1].split(",")
            args = [x for x in args if x != sys.argv[i + 1]]
        elif a == "--dither":
            return camdither(args[0] if args and args[0].endswith(".bbc") else COURSE,
                             [x for x in args if not x.endswith(".bbc")])
        elif a == "--scale":
            args = [x for x in args if x != sys.argv[i + 1]]
            return branch_log(args[0] if args else COURSE, sys.argv[i + 1])
    path = args[0] if args else COURSE
    L = Course(path)
    for name, fn in SECTIONS.items():
        if only is None or name in only:
            fn(L)
            sys.stdout.flush()


if __name__ == "__main__":
    main()
