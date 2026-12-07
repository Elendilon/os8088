#!/usr/bin/env python3
"""ROUNDHOUSE JUNCTION: the MEASURED numbers of ../RAIL.md section 3, on the tool's model (tools/bbcourse.py's
Physics and its camera; never an emulator).  Host-only; nothing in `make` runs it.

    python3 measure.py [COURSE.bbc] [--only SECTION,...]
        sections: part start crossing tunnel loop spikes incline turntable mountain coast held soft exits
    python3 measure.py [COURSE.bbc] --coast DIR
        DIR/BZDRAIL-COAST.BIN: the run to THE PIER (exit 1) as a demo log, for `bbcourse.py --guide --log`

"The pair" is two arrows held together, which move the ball along a tile axis; "a phase" is the step of the
256-step cycle the timed drawbridges, the pop-up spikes and the turntable read (a play starts at 0).  The places
are the course's cells (the .bbc's, which sketch.py writes from its design cells: x as drawn, y through its Y()).
The model is the PLAY compile (no occluders, the route search deferred: seconds), except `exits` and `--coast`,
which take the full one.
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
DEFAULT = os.path.join(ROOT, "apps", "bonanza", "courses", "rail.bbc")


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


# ---- the sections --------------------------------------------------------------------------------------------
# the places, in the course's cells (rail.bbc)
CROSS_LANES, CROSS_Y = (10, 11), (23, 26)        # the level crossing's two drawbridges, one a lane, rows 23 - 25
PLATE, POINTS = (28, 11), (29, 13)               # the lever on the loop; the drawbridge it lowers (29 - 30, 13 - 14)
STEELPAD, SPIKES = (33, 16), (18, 22)            # the steel pads (33 - 34, 16); the spiked track's rows 18 - 21
RUBPAD, INCLINE = (32, 25), (24, 28)             # the rubber pads (32, 25 - 26); the incline, x 24 - 27 (8 at 24)
PIVOT = (19, 24)                                 # the turntable (18 - 20, 23 - 25); its pivot
WALL_X, WAVES = (20, 31), (21, 23, 25, 27, 29)   # the sea wall (x 19 - 31, rows 30 - 31); its five rows of waves


def where(r, p):
    """a run's verdict and the tile it ended on (a fall's is the respawn's, so none is printed)"""
    return r if r == "FELL" else "%s at %s" % (r, cell(p))


def m_part(L):
    """THE BINDING NUMBER (SPEC.md 142.30.4.1, the lead's NOTE-1526): the ONE part's 8-byte identity form WITH the
    song must stay under 65,024, or the course becomes two parts; the 4-byte part the compile prints is not it"""
    c = B.compile_course(open(L.path).read(), fname=os.path.basename(L.path))
    song = bytes(B._music()[1][B.course_song(c)])
    m = dict(c.model, song=song)
    bind = B.one_part_len(m, 8)
    sh = c.sstored or [c.stored]
    print("THE PART: %s; with the song (%d bytes): %d in RAM as RECB 4 (the compile's figure), and its 8-byte "
          "identity form %d - THE BINDING ONE, %d to spare of 65,024; %d blocks; %d masks of 256, %d records (8 "
          "bytes each there); LZ4 without the song %d" % (
              "ONE part" if not c.sstored else "%d parts" % len(sh), len(song), B.one_part_len(m, 4), bind,
              65024 - bind, len(c.blocks), len(c.masks), len(c.records), sum(B.packed_len(x, "lz4") for x in sh)))


def m_start(L):
    c = L.c
    print("THE START %s: each arrow and pair held 12 s from a play's first step" % (L.start,))
    for k in ALL8:
        p = ball(c, *L.start)
        r, i = run(p, k, 660)
        print("   %-4s %s" % (NAMES[k], "FELL at %.1f s" % (i / SEC) if r == "FELL" else
                              "at %s, z %.2f" % (cell(p), zu(p))))


def m_crossing(L):
    c = L.c
    print("THE LEVEL CROSSING: two drawbridges, period 256, down 144 (seeds 0 and 128); from rest on the "
          "lane's own tile (x, 26) below the flag, the pair -y held from phase d, until past the bridges (row 22) or a fall")
    for x in CROSS_LANES:
        ok = []
        for d in range(0, 256, 4):
            p = ball(c, x, 26, n=d)
            r, i = run(p, MY, 300, stop=lambda p: cell(p)[1] < CROSS_Y[0] and not p.air)
            if r == "stop":
                ok.append(d)
        print("   lane x %d: across for d in %s (%d of 256 phases)" % (x, spans(ok), 4 * len(ok)))
    both = []
    for d in range(0, 256, 4):
        if any(run(ball(c, x, 26, n=d), MY, 300, stop=lambda p: cell(p)[1] < CROSS_Y[0] and not p.air)[0] == "stop"
               for x in CROSS_LANES):
            both.append(d)
    print("   either lane, the right one picked: across for %d of 256 phases (%s)" % (4 * len(both), spans(both)))


def m_tunnel(L):
    c = L.c
    for k in (PX, K_R, K_D):
        p = ball(c, 13, 14)
        r, i = run(p, k, 400, stop=lambda p: cell(p)[0] >= 23 and not p.air)
        print("THE TUNNEL: from rest on (13, 14), %-4s held: %s in %.1f s" % (NAMES[k], where(r, p), i / SEC))


def m_loop(L):
    c = L.c
    print("THE POINTS: the drawbridge (29 - 30, 13 - 14) the lever on the loop lowers")
    p = ball(c, 26, 13)
    r, i = run(p, PX, 300, stop=lambda p: cell(p)[0] >= 31 and not p.air)
    print("   the main road, no lever: from rest on (26, 13), the pair +x: %s" % where(r, p))
    p = ball(c, 26, 13, ch=CH["ring"])
    r, i = run(p, PX, 300, stop=lambda p: cell(p)[0] >= 31 and not p.air)
    print("   the main road, the lever thrown: %s in %.1f s" % (where(r, p), i / SEC))
    p = ball(c, 25, 11)
    r, i = run(p, PX, 300, stop=lambda p: p.fsl[p._fk[B.GT_KP]][0] & CH["ring"])
    print("   the loop: from rest on (25, 11), the pair +x over the lever: %s in %.1f s" % (
        "thrown" if r == "stop" else r, i / SEC))
    p = ball(c, 29, 11, ch=CH["ring"])
    r, i = run(p, lambda p, i: PY if cell(p)[1] < 12 else PX, 400, stop=lambda p: cell(p)[0] >= 31 and not p.air)
    print("   down off the loop onto the points (+y, then +x): %s in %.1f s" % (where(r, p), i / SEC))


def m_spikes(L):
    c = L.c
    print("THE SPIKED TRACK (rows %d - %d, the express's whole width): the steel gate" % (SPIKES[0], SPIKES[1] - 1))
    for x in (33, 34):
        p = ball(c, x, STEELPAD[1])
        r, i = run(p, PY, 400, stop=lambda p: cell(p)[1] >= SPIKES[1] + 1 and not p.air)
        print("   from the steel pad (%d, %d), the pair +y: %s as %s at %s in %.1f s" % (
            x, STEELPAD[1], "across" if r == "stop" else r, B.MAT_NAMES[p.mat], cell(p), i / SEC))
    for k in (0, K_D, K_L, PX, MX):
        p = ball(c, 33, 19, mat=STEEL)
        r, i = run(p, k, 300)
        print("   steel at rest ON a spike (33, 19), %-4s held 5.5 s: %s at %s" % (NAMES[k], r, cell(p)))
    # rubber: the pads turn every ball that comes down the express to steel, so rubber meets the spikes only from
    # below (back up the express from the corner) - at every speed it can have there, with a Hop at every step
    fell = crossed = 0
    for y0 in (23, 24, 25):
        for hop in [None] + list(range(0, 60, 2)):
            p = ball(c, 33, y0)
            r, i = run(p, lambda p, i, hop=hop: MY | (K_HOP if i == hop else 0), 400,
                       stop=lambda p: cell(p)[1] < SPIKES[0] and not p.air)
            if r == "stop":
                crossed += 1
            elif r == "FELL":
                fell += 1
    print("   RUBBER back up the express from rest on rows 23 - 25, the pair -y, no Hop or a Hop at every other step "
          "of the first 60: %d crossings, %d pops of %d tries" % (crossed, fell, 3 * 31))
    p = ball(c, 33, 21)
    r, i = run(p, 0, 60)
    print("   rubber at rest on a spike (33, 21): %s" % r)


def m_incline(L):
    c = L.c
    print("THE INCLINE (x 24 - 27, 1 unit a tile, Z 4 to 8): up from the rubber pads, the boost pads behind them")
    for y in (25, 26):
        p = ball(c, RUBPAD[0], y)
        zmax = [0]

        def st(p, zmax=zmax):
            zmax[0] = max(zmax[0], zu(p))
            return cell(p)[0] <= 23 and not p.air
        r, i = run(p, MX, 400, stop=st)
        print("   rubber from rest on the pad (%d, %d), the pair -x: %s at %s, z %.2f, in %.1f s" % (
            RUBPAD[0], y, "on the landing" if r == "stop" else r, cell(p), zu(p), i / SEC))
    for x in (27, 26, 25):
        p = ball(c, x, 25)
        r, i = run(p, MX, 400, stop=lambda p: cell(p)[0] <= 23 and not p.air)
        print("   rubber from REST on the incline (%d, 25), the pair -x: %s, at %s z %.2f" % (
            x, "up" if r == "stop" else "stalls (%s)" % r, cell(p), zu(p)))
    for x in (31, 29):
        p = ball(c, x, 25, mat=STEEL)
        zmax = 0
        for i in range(400):
            p.step(MX)
            zmax = max(zmax, zu(p))
        print("   STEEL (were the pads not there) from rest on (%d, 25), the pair -x: highest z %.2f of 8, ends at %s" % (
            x, zmax, cell(p)))


def m_turntable(L):
    c = L.c
    print("THE ROUNDHOUSE TURNTABLE (3 x 3, a quarter turn every 64 steps): from rest on the pivot %s at phase d, a "
          "pair held to leave by each stub" % (PIVOT,))
    for name, k, done in (("the Mountain line (-y)", MY, lambda p: cell(p)[1] <= 21),
                          ("the Coast line (+y)", PY, lambda p: cell(p)[1] >= 27),
                          ("the engine shed (-x)", MX, lambda p: cell(p)[0] <= 16),
                          ("back to the roundhouse road (+x)", PX, lambda p: cell(p)[0] >= 22)):
        ok, fell = [], []
        for d in range(0, 256, 4):
            p = ball(c, *PIVOT, n=d)
            r, i = run(p, k, 200, stop=lambda p, done=done: done(p) and not p.air)
            (ok if r == "stop" else fell if r == "FELL" else []).append(d)
        print("   %s: away for d in %s (%d of 256); falls for %d" % (name, spans(ok), 4 * len(ok), 4 * len(fell)))
    for d in range(0, 256, 32):
        p = ball(c, *PIVOT, n=d)
        r, i = run(p, 0, 256)
        print("   at rest on the pivot from phase %d, nothing held 4.7 s: %s" % (d, r))
        break


def m_mountain(L):
    c = L.c
    print("THE MOUNTAIN LINE: the girder bridge, the rack (1/2 a tile), ledge A, the LEDGE ROAD (one wide, open on "
          "the drop, 1/2 a tile)")
    p = ball(c, 19, 22)
    r, i = run(p, MY, 400, stop=lambda p: cell(p)[1] <= 13 and not p.air)
    print("   the girder bridge, from rest on (19, 22), the pair -y: %s in %.1f s" % (r, i / SEC))
    for x in (19, 20):
        p = ball(c, x, 12)
        r, i = run(p, MY, 400, stop=lambda p: cell(p)[1] <= 8 and not p.air)
        print("   the rack from REST at its foot (%d, 12), the pair -y: %s at %s z %.2f in %.1f s" % (
            x, "up" if r == "stop" else r, cell(p), zu(p), i / SEC))
    for y in (7, 8):
        p = ball(c, 19, y)
        r, i = run(p, MX, 400)
        print("   the ledge road from REST on ledge A (19, %d), the pair -x: %s%s in %.1f s" % (
            y, r, " exit %d" % p.exit if r == "GOAL" else " at %s" % (cell(p),), i / SEC))
    for k in ALL8:
        p = ball(c, 17, 8)
        r, i = run(p, k, 330)
        print("   on the ledge road (17, 8), %-4s held 6 s: %s%s" % (NAMES[k], r, "" if r != "end" else " at %s" % (cell(p),)))


def m_coast(L):
    c = L.c
    print("THE SEA WALL: five rows of waves (pop-up spikes, period 128, up 48), each row rising %d steps after the "
          "last; from rest on (20, 30) and (20, 31), the pair +x from phase d, to the viaduct" % 27)
    for y in (30, 31):
        ok, popped = [], 0
        for d in range(0, 128, 2):
            p = ball(c, 20, y, n=d)
            r, i = run(p, PX, 400, stop=lambda p: cell(p)[0] >= 31 and not p.air)
            if r == "stop":
                ok.append(d)
            elif r == "FELL":
                popped += 1
        print("   row %d: along the wall with no stop for d in %s (%d of 128 phases), popped %d" % (
            y, spans(ok, 128), 2 * len(ok), 2 * popped))
    p = ball(c, 20, 30, n=0)
    r, i = run(p, PX, 400, stop=lambda p: cell(p)[0] >= 31 and not p.air)
    best = []
    for d in range(0, 128, 2):                 # (a wait at the wall's head, then the pair: the wave followed)
        p = ball(c, 20, 30, n=0)
        run(p, 0, d)
        r, i = run(p, PX, 400, stop=lambda p: cell(p)[0] >= 31 and not p.air)
        if r == "stop":
            best.append(d)
    print("   from a play's phase 0, waiting w steps at the wall's head and then the pair +x: through for w in %s" %
          spans(best, 128))
    print("THE VIADUCT (one wide, no rail) and the pier, from the flag (32, 31)")
    for k in ALL8:
        p = ball(c, 32, 31)
        r, i = run(p, k, 330)
        print("   %-4s held 6 s: %s%s" % (NAMES[k], r, " exit %d in %.1f s" % (p.exit, i / SEC) if r == "GOAL" else
                                         " at %s" % (cell(p),) if r == "end" else " at %.1f s" % (i / SEC)))


# the tiles a steel ball is on in play: the express from its pads to the rubber pads (a steel ball anywhere else has
# left the express: the pads at both its ends turn it back)
STEEL_TILES = {(x, y) for x in (33, 34) for y in range(16, 27)} | {(x, y) for x in range(32, 34) for y in (25, 26)}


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
                        edge = last
                    was_air = p.air
                    if not p.air:
                        last = cell(p)
                    if p.nfall != nf:
                        r = "FELL"
                        last = edge
                        break
                    if p.goal:
                        r = "GOAL"
                        break
                out.append((key, r, last, cell(p)))
    return k, mat, out


def m_held(L):
    phases, chs = (0, 64, 128, 192), (0, CH["ring"])
    cells = [k for k in L.stand if k not in L.goals]
    jobs = [(L.path, k, phases, chs, RUBBER) for k in cells]
    jobs += [(L.path, k, phases, (CH["ring"],), STEEL) for k in cells if k in STEEL_TILES]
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
    print("EVERY ARROW FROM REST ON EVERY TILE: %d tiles, each of 8 keys held 8 s from 4 phases (rubber with the "
          "lever and without; steel, the lever thrown, on the %d tiles of the express): %d runs; tiles no key leaves: %s"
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
    print("NO SOFTLOCK, the lever and the ball remembered: from the start, moves of one arrow or pair held 0.5 - 5.5 s "
          "from 4 phases and let go: %d states (tile, channels, ball)" % len(succ))
    print("   a finish with NO fall from %d (the summit, exit 0, from %d; the pier, exit 1, from %d); a finish or a fall "
          "from %d" % (len(anyg), len(g0), len(g1), len(anyhow)))
    def void(st):                               # a state a restart at its tile's CENTRE cannot hold: a cut or half
        p = ball(L.c, *st[0], ch=st[1], mat=st[2])  # cell whose centre is void (the ball stopped off-centre on it)
        return run(p, 0, 2)[0] == "FELL"
    nofin = sorted(set(succ) - anyg)
    print("   no finish without a fall from: %s; of them, a cut cell's void centre (the restart's, not a place a ball "
          "is stuck): %s" % (nofin[:40] or "none", [st for st in nofin if void(st)] or "none"))
    print("   none at all from: %s" % (sorted(set(succ) - anyhow) or "none"))


def m_exits(L):
    c = B.compile_course(open(L.path).read(), fname=L.path, occluders=False)
    for name, br in (("the summit halt", None), ("the pier", "COAST")):
        r = B.autopilot_run(c, br)
        p = B.Physics(c, play=True)
        p.tsec = 0
        for k in r["keys"]:
            p.step(k)
        print("THE RUN TO %s (%s): %s, %d steps (%.1f s), exit %s, %d falls, %d Hops, %d of %d flags, ball %s" % (
            name.upper(), "the route" if br is None else "the branch " + br,
            "at the goal" if p.goal else "NOT at a goal (%s)" % r["reason"], len(r["keys"]), len(r["keys"]) / SEC,
            p.exit if p.goal else "-", p.nfall, p.nhop, p.nckpt, len(L.flags), B.MAT_NAMES[p.mat]))


SECTIONS = collections.OrderedDict((("part", m_part), ("start", m_start), ("crossing", m_crossing),
                                    ("tunnel", m_tunnel), ("loop", m_loop), ("spikes", m_spikes),
                                    ("incline", m_incline), ("turntable", m_turntable), ("mountain", m_mountain),
                                    ("coast", m_coast), ("held", m_held), ("soft", m_soft), ("exits", m_exits)))


def coast(path, out):
    """the branch COAST's run (the tool's own search over its way points) as a demo log for `--guide`; refused
    unless it ends at exit 1"""
    c = B.compile_course(open(path).read(), fname=os.path.basename(path))
    r = B.autopilot_run(c, "COAST")
    p = B.Physics(c, play=True)
    p.tsec = 0
    for k in r["keys"]:
        p.step(k)
    if not p.goal or p.exit != 1:
        sys.exit("measure.py: the branch COAST does not end at exit 1 (%s, exit %s)" % (
            r["reason"] or "a goal", p.exit if p.goal else "-"))
    fn = os.path.join(out, "BZD%s-COAST.BIN" % c.name)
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
        elif a == "--coast":
            args = [x for x in args if x != sys.argv[i + 1]]
            return coast(args[0] if args else DEFAULT, sys.argv[i + 1])
    path = args[0] if args else DEFAULT
    L = Course(path)
    for name, fn in SECTIONS.items():
        if only is None or name in only:
            fn(L)
            sys.stdout.flush()


if __name__ == "__main__":
    main()
