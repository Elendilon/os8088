#!/usr/bin/env python3
"""HOLLOW MANOR: the MEASURED numbers of ../MANOR.md section 3, on the tool's model (tools/bbcourse.py's Physics
and its camera; never an emulator).  Host-only; nothing in `make` runs it.

    python3 measure.py [COURSE.bbc] [--only SECTION,...]
        sections: start graveyard hall stair gallery study cobweb chimney ridge cellar drops held soft exits audit
    python3 measure.py [COURSE.bbc] --only audit --log DIR/BZDMANOR.BIN --log DIR/BZDMANOR-CRYPT.BIN
        the size that binds, the visibility audit on each recorded run and the camera's dither map on it alone
    python3 measure.py [COURSE.bbc] --crypt DIR
        DIR/BZDMANOR-CRYPT.BIN: the run to the CRYPT (exit 1) as a demo log, for `bbcourse.py --guide --log`

"The pair" is two arrows held together, which move the ball along a tile axis; "a phase" is the step of the
256-step cycle the gusting blowers and the timed see-saws read (a play starts at 0).  The places are read off the
sketch's constants (sketch.py is imported: it lays the course and writes nothing).  The model is the PLAY compile
(no occluders, the route search deferred: ten seconds), except `exits` and `--crypt`, which take the full one.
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
sys.path.insert(0, HERE)
import sketch as S                                      # noqa: E402  (lays the course; writes nothing)

K_L, K_R, K_U, K_D, K_HOP = B.K_L, B.K_R, B.K_U, B.K_D, B.K_HOP
PX, MX, PY, MY = K_R | K_D, K_L | K_U, K_L | K_D, K_R | K_U        # the pairs: +x, -x, +y, -y
NAMES = {0: "none", K_L: "L", K_R: "R", K_U: "U", K_D: "D", PX: "+x", MX: "-x", PY: "+y", MY: "-y"}
ALL8 = [K_L, K_R, K_U, K_D, PX, MX, PY, MY]
SEC = float(B.SEC_STEPS)
RUBBER, STEEL, GLASS = 0, 1, 2
CH = {n: 1 << i for i, n in enumerate(B.GT_CHANNELS)}
DEFAULT = os.path.join(ROOT, "apps", "bonanza", "courses", "manor.bbc")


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
        self.keys = [tuple(q["at"]) for q in pr if q["kind"] == B.GT_KK]
        self.gates = [tuple(q["at"]) for q in pr if q["kind"] == B.GT_KG]
        self.cracks = sorted(tuple(q["at"]) for q in pr if q["kind"] == getattr(B, "FK_CRACK", -1))


# ---- the sections --------------------------------------------------------------------------------------------
PLUS, RING, CROSS = CH["plus"], CH["ring"], CH["cross"]


def m_start(L):
    c = L.c
    print("THE START %s, in the lych gate: each arrow and pair held 12 s from a play's first step" % (L.start,))
    for k in ALL8:
        p = ball(c, *L.start)
        r, i, last = run2(p, k, 660)
        print("   %-4s %s" % (NAMES[k], "FELL at %.1f s, last on %s" % (i / SEC, last) if r == "FELL" else
                              "%s at %s, z %.2f" % (r, cell(p), zu(p))))


def m_graveyard(L):
    c = L.c
    print("THE GRAVEYARD AND THE KNOCKER")
    for k in (MX, K_L, K_U):
        p = ball(c, *L.start)
        r, i = run(p, k, 600, stop=lambda p: cell(p)[0] <= 26)
        print("   from the start, %-4s held: %s at %s in %.1f s" % (NAMES[k], r, cell(p), i / SEC))
    p = ball(c, 25, S.DY + 1)
    r, i = run(p, MX, 200, stop=lambda p: p.fsl[p._fk[B.GT_KP]][0] & PLUS)
    print("   from (25, %d) the pair -x onto the knocker (24, %d): %s in %.1f s" % (S.DY + 1, S.DY + 1, "pressed" if r == "stop"
                                                                              else r, i / SEC))
    for ch, what in ((0, "the door shut"), (PLUS, "the door open")):
        p = ball(c, 24, S.DY, ch=ch)
        r, i = run(p, MX, 300, stop=lambda p: cell(p)[0] <= 20)
        print("   from the step (24, %d), %s, the pair -x: %s at %s in %.1f s" % (S.DY, what, r, cell(p), i / SEC))


def m_hall(L):
    c = L.c
    f = L.flags[0]
    print("THE HALL OF TRAPDOORS (%d cracks): from rest on flag 0 %s (the door open behind), each key held 8 s" % (
        len(L.cracks), f))
    for k in ALL8:
        r, i, last = run2(ball(c, *f, ch=PLUS), k, 440)
        print("   %-4s %s" % (NAMES[k], "FELL at %.1f s, last on %s" % (i / SEC, last) if r == "FELL" else
                              "%s at %s" % (r, cell(p_at(c, f, k, PLUS)))))
    for x, y in ((17, 22), (16, 22), (19, 21), (15, 24)):
        p = ball(c, x, y, ch=PLUS)
        r, i = run(p, 0, 200)
        print("   at rest on %s (%s): %s after %.2f s" % ((x, y), "a crack" if (x, y) in L.cracks else "sound",
                                                        r, i / SEC))


def m_stair(L):
    c = L.c
    print("THE HAUNTED STAIR: two timed see-saws (period 256, flat 32; seeds 0 below, 208 above).  From rest on the "
          "foot and the landing, the pair -y held from phase d (a step of 4): which phases carry the ball up the flight above")
    legs = (((14, S.FY), "the foot", lambda p: cell(p) == (14, 20)),
            ((14, 20), "the landing", lambda p: cell(p) == (14, 15)))
    for (x, y), name, done in legs:
        ok, res = [], collections.Counter()
        for d in range(0, 256, 4):
            p = ball(c, x, y, n=d, ch=PLUS)
            r, i, last = run2(p, MY, 330, stop=lambda p: done(p) and not p.air)
            if r == "stop":
                ok.append((d, i))
            else:
                res[(r, last)] += 1
        print("   from %s %s: up for d in %s (%d of 256), %s s" % (name, (x, y), spans([d for d, _ in ok]), 4 * len(ok),
              "%.1f - %.1f" % (min(i for _, i in ok) / SEC, max(i for _, i in ok) / SEC) if ok else "-"))
        for k, v in sorted(res.items(), key=lambda kv: -kv[1]):
            print("      %-5s last on %s: %d" % (k[0], k[1], 4 * v))
    ok = []
    for d in range(0, 256, 4):
        p = ball(c, 14, S.FY, n=d, ch=PLUS)
        r, i, last = run2(p, MY, 900, stop=lambda p: cell(p) == (14, 15) and not p.air)
        if r == "stop":
            ok.append(i / SEC)
    print("   the whole stair, the pair -y held from the foot (waiting at the foot of each flight as it must): to the "
          "head from %d of 64 phases, in %.1f - %.1f s" % (len(ok), min(ok), max(ok)) if ok else "   the whole stair: never")
    for d in range(0, 256, 64):
        p = ball(c, 14, 15, n=d, ch=PLUS)
        r, i, last = run2(p, MY, 200)
        print("   holding -y on at the head (phase %3d): %s, last on %s" % (d, r, last))


def m_gallery(L):
    c = L.c
    print("THE GALLERY: two ghosts gust across it (+x, toward the stair well); from rest on the gallery's head (12, 15), "
          "the pair +y held from phase d")
    ok = []
    falls = collections.Counter()
    for d in range(0, 256, 4):
        p = ball(c, 12, 15, n=d, ch=PLUS)
        r, i, last = run2(p, PY, 500, stop=lambda p: cell(p)[1] >= S.LY + 1 and not p.air)
        if r == "stop":
            ok.append(d)
        else:
            falls[last] += 1
    print("   into the library for d in %s (%d of 256, %.1f s of grace); falls by tile %s" % (
        spans(ok), 4 * len(ok), 4 * len(ok) / SEC, dict(falls)))
    ok = []
    for d in range(0, 256, 4):
        p = ball(c, 11, 15, n=d, ch=PLUS)
        r, i, last = run2(p, PY, 500, stop=lambda p: cell(p)[1] >= S.LY + 1 and not p.air)
        if r == "stop":
            ok.append(d)
    print("   the same along the wall-side lane (x 11): d in %s (%d of 256)" % (spans(ok), 4 * len(ok)))


def m_study(L):
    c = L.c
    print("THE BOOKCASE AND THE STUDY")
    p = ball(c, 10, S.LY + 2, ch=PLUS)
    r, i = run(p, MX, 300, stop=lambda p: cell(p)[1] >= S.SY)
    print("   from the library (10, %d), the pair -x into the alcove: %s at %s in %.1f s" % (S.LY + 2, r, cell(p), i / SEC))
    for k in ALL8:
        p = ball(c, 9, S.SY + 1, ch=PLUS)
        r, i, last = run2(p, k, 330)
        print("   from the bookcase's mouth (9, %d), %-4s held 6 s: %s at %s, ball %s, ring %s" % (
            S.SY + 1, NAMES[k], r, cell(p) if r != "FELL" else last, B.MAT_NAMES[p.mat],
            "yes" if p.fsl[p._fk[B.GT_KP]][0] & RING else "no"))


def m_cobweb(L):
    c = L.c
    print("THE COBWEB (a membrane, x 10, y %d - %d): from the study's flag, the pair -y" % (S.HY + 3, S.SY - 1))
    for mat in (RUBBER, GLASS):
        p = ball(c, 10, S.SY, mat=mat, ch=PLUS | RING)
        r, i, last = run2(p, MY, 400, stop=lambda p: cell(p)[1] <= S.HY + 2 and not p.air)
        print("   %s: %s, last %s, %.1f s" % (B.MAT_NAMES[mat], "across" if r == "stop" else r, last, i / SEC))


def m_chimney(L):
    c = L.c
    print("THE CHIMNEY: glass from rest on the breast (8, %d) and the hearth (8, %d), each key held; to the ridge "
          "(z >= %g)" % (S.HY + 1, S.HY, S.ZR))
    for x, y in ((8, S.HY + 1), (8, S.HY)):
        for k in ALL8 + [0]:
            p = ball(c, x, y, mat=GLASS, ch=PLUS | RING)
            peak, done = 0, None
            r, i, last = run2(p, k, 500, stop=lambda p: not p.air and zu(p) >= S.ZR - 0.01)
            print("   from (%d, %d) %-4s: %s%s" % (x, y, NAMES[k], "on the ridge at %s in %.2f s" % (cell(p), i / SEC)
                                                  if r == "stop" else "%s at %s z %.1f" % (r, cell(p) if r != "FELL" else last, zu(p)), ""))
    p = ball(c, 8, S.HY + 1, ch=PLUS | RING)
    r, i, last = run2(p, MY, 400, stop=lambda p: zu(p) >= S.ZR - 0.01)
    print("   RUBBER on the hearth, the pair -y: %s at %s z %.1f" % (r, cell(p), zu(p)))


def m_ridge(L):
    c = L.c
    f = L.flags[3]
    print("THE RIDGE: glass from rest on flag 3 %s (the ring key held), the pair -y held from phase d, the weathercock "
          "gusting -x off the ridge's back" % (f,))
    ok, falls = [], collections.Counter()
    for d in range(0, 256, 4):
        p = ball(c, *f, n=d, mat=GLASS, ch=PLUS | RING)
        r, i, last = run2(p, MY, 700)
        if r == "GOAL":
            ok.append((d, i))
        else:
            falls[(r, last)] += 1
    print("   into the belfry (exit %s) for d in %s (%d of 256), %s s" % (
        "0", spans([d for d, _ in ok]), 4 * len(ok), "%.1f - %.1f" % (min(i for _, i in ok) / SEC, max(i for _, i in ok) / SEC)
        if ok else "-"))
    for k, v in falls.items():
        print("      %s last %s: %d" % (k[0], k[1], 4 * v))
    for k in (K_U, PX):
        p = ball(c, *f, mat=GLASS, ch=PLUS | RING)
        r, i, last = run2(p, k, 500)
        print("   %-4s held: %s at %s" % (NAMES[k], r, cell(p) if r != "FELL" else last))
    p = ball(c, 8, 15, mat=GLASS, ch=PLUS)
    r, i, last = run2(p, MY, 300)
    print("   no ring key, from (8, 15) the pair -y: %s at %s" % (r, cell(p)))


def m_cellar(L):
    c = L.c
    print("THE SECRET: the hatch %s, the cellar, the coal chute and the crypt's gate (the crypt's key lies by the "
          "stair's head)" % (S.HATCH,))
    for k in (PY, K_D, K_R, PX):
        p = ball(c, 19, 23, ch=PLUS)
        t0 = p.ntube
        r, i, last = run2(p, k, 300, stop=lambda p: p.ntube > t0 and not p.air and zu(p) < 3)
        print("   from (19, 23) %-4s: %s at %s z %.1f in %.1f s" % (NAMES[k], "in the cellar" if r == "stop" else r, cell(p),
                                                                zu(p), i / SEC))
    for k in ALL8:
        p = ball(c, 21, 24, ch=PLUS | CROSS)
        r, i, last = run2(p, k, 440)
        print("   on the coal heap (21, 24), %-4s held 8 s: %s at %s" % (NAMES[k], r if r != "GOAL" else "GOAL exit %d" % p.exit,
                                                                     cell(p) if r != "FELL" else last))
    p = ball(c, 24, S.CY1 - 3, ch=PLUS)
    t0 = p.ntube
    r, i = run(p, PY, 300, stop=lambda p: p.ntube > t0 and not p.air and cell(p) == (25, S.CY1 - 1))
    print("   from (24, %d) the pair +y into the coal chute: %s at %s in %.1f s" % (S.CY1 - 3, "out" if r == "stop" else r,
                                                                            cell(p), i / SEC))
    for ch in (PLUS, PLUS | CROSS):
        p = ball(c, 27, S.CY1 - 1, ch=ch)
        r, i = run(p, PY, 300)
        print("   %s: from (27, %d) the pair +y at the crypt's gate: %s%s at %s" % (
            "with the crypt's key" if ch & CROSS else "no crypt's key", S.CY1 - 1, r, " exit %d" % p.exit if r == "GOAL"
            else "", cell(p)))
    for k in ALL8:
        p = ball(c, 25, S.CY1 - 1, ch=PLUS)
        r, i, last = run2(p, k, 440)
        print("   by the chute's mouth (25, %d), no key, %-4s held 8 s: %s at %s" % (
            S.CY1 - 1, NAMES[k], r, cell(p) if r != "FELL" else last))


def m_drops(L):
    c = L.c
    print("GLASS'S DROPS: glass at rest on each tile of its way, each key held: falls that BREAK (not off an edge)")
    tiles = [(x, y) for (x, y) in L.stand if (x <= 12 and y >= S.HY) or x <= 9]
    out = collections.Counter()
    for k0 in tiles:
        for k in ALL8:
            p = ball(c, *k0, mat=GLASS, ch=PLUS | RING)
            nb = getattr(p, "nbreak", None)
            r, i, last = run2(p, k, 330)
            if r == "FELL":
                out[(k0, NAMES[k], last)] += 1
    print("   %d glass tiles; falls: %d" % (len(tiles), sum(out.values())))
    byedge = collections.Counter(l for (_t, _k, l) in out)
    for t, v in sorted(byedge.items()):
        print("      off %s %d" % (t, v))


def p_at(c, f, k, ch=0):
    p = ball(c, *f, ch=ch)
    run(p, k, 440)
    return p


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


# the tiles a ghost is on in play: the study, the cobweb, the breast and the hearth, the ridge and the belfry (a glass
# ball anywhere else has fallen to its flag)
GLASS_TILES = {(x, y) for x in range(8, 12) for y in range(S.HY, S.SY + 3)} | {(8, y) for y in range(11, S.RY1)} | \
              {(x, y) for x in range(7, 10) for y in range(11, 14)}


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
    phases, chs = (0, 64, 128, 192), (PLUS, PLUS | CROSS)
    cells = [k for k in L.stand if k not in L.goals and k not in L.gates]
    jobs = [(L.path, k, phases, chs, RUBBER) for k in cells]
    jobs += [(L.path, k, phases, (PLUS | RING,), GLASS) for k in cells if k in GLASS_TILES]
    with multiprocessing.Pool(2) as pool:
        res = pool.map(_held, jobs, chunksize=4)
    off = {RUBBER: collections.Counter(), GLASS: collections.Counter()}
    stuck, n = [], 0
    for k, mat, out in res:
        n += len(out)
        if all(r == "end" and at == k for _key, r, _last, at in out):
            stuck.append((k, B.MAT_NAMES[mat]))
        for _key, r, last, _at in out:
            if r == "FELL":
                off[mat][last] += 1
    print("EVERY ARROW FROM REST ON EVERY TILE: %d tiles, each of 8 keys held 8 s from 4 phases (rubber with "
          "the door open, with and without the crypt's key; glass, the ring key held, on the %d tiles of its way): %d "
          "runs; tiles no key leaves: %s" % (len(cells), sum(1 for k in cells if k in GLASS_TILES), n, stuck or "none"))
    for mat in (RUBBER, GLASS):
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
    print("   a finish with NO fall from %d (the belfry, exit 0, from %d; the crypt, exit 1, from %d); a finish or a fall from %d"
          % (len(anyg), len(g0), len(g1), len(anyhow)))
    print("   no finish without a fall from: %s" % (sorted(set(succ) - anyg)[:40] or "none"))
    print("   none at all from: %s" % (sorted(set(succ) - anyhow) or "none"))


def m_exits(L):
    c = B.compile_course(open(L.path).read(), fname=L.path, occluders=False)
    for name, br in (("the belfry", None), ("the crypt", "CRYPT")):
        r = B.autopilot_run(c, br)
        p = B.Physics(c, play=True)
        p.tsec = 0
        hops, legs, last = [], [], None
        for i, k in enumerate(r["keys"]):
            n = p.nhop
            p.step(k)
            if p.nhop > n:
                hops.append("%.1f s at %s" % (i / SEC, cell(p)))
            sec = SECTION_OF(cell(p))
            if sec != last and not p.air:
                legs.append("%s %.1f" % (sec, i / SEC))
                last = sec
        print("THE RUN TO %s (%s): %s, %d steps (%.1f s), exit %s, %d falls, %d Hops, %d of %d flags, ball %s" % (
            name.upper(), "the route" if br is None else "the branch " + br,
            "at the goal" if p.goal else "NOT at a goal (%s)" % r["reason"], len(r["keys"]), len(r["keys"]) / SEC,
            p.exit if p.goal else "-", p.nfall, p.nhop, p.nckpt, len(L.flags), B.MAT_NAMES[p.mat]))
        print("   its Hops: %s" % ("; ".join(hops) or "none"))
        print("   its legs (where each section is first reached, s): %s" % ", ".join(legs))


def SECTION_OF(t):
    x, y = t
    if x >= 25:
        return "graveyard" if y < 28 else "crypt"
    if x == 24 and y < S.DY + 3:
        return "step"
    if x >= 21:
        return "door" if y <= S.DY else "cellar"
    if x >= 15:
        return "hall"
    if x == 14:
        return "stair"
    if x >= 12 and y < S.LY:
        return "gallery"
    if y < S.LY - 6 and x <= 9 and y < 14:
        return "belfry"
    if x == 8 and y < S.RY1:
        return "ridge"
    if y < S.LY + 4 and x >= 9:
        return "library"
    if y >= S.SY:
        return "study"
    if y >= S.HY + 3:
        return "cobweb"
    return "chimney"


LOGS = []                                   # --log FILE (repeatable): the recorded runs `audit` reads


def m_audit(L):
    """THE BINDING SIZE, THE VISIBILITY AUDIT ON THE RECORDED RUNS AND THE CAMERA (NOTE-1526, templ/measure.py's
    form): the ONE part's 8-byte identity form without the song plus the song's stored bytes, under 65,024
    (SPEC.md 141.30.4.1, 141.50.3); B.visibility on each --log; cam_dither on each --log alone, both cards"""
    c = B.compile_course(open(L.path).read(), fname=L.path)
    song = B._music()[1][B.course_song(c)]
    f4, f8 = B.one_part_len(B._nosong(c.model), 4), B.one_part_len(B._nosong(c.model), 8)
    print("SIZE: the part %d bytes (4-byte form, no song); the 8-byte identity form %d; the song %d stored; the form "
          "that binds %d of %d, %d to spare; %d masks of 256; LZ4 %d" % (
              f4, f8, len(song), f8 + len(song), B.PARTMAX, B.PARTMAX - f8 - len(song), len(c.masks),
              sum(B.packed_len(x, "lz4") for x in (c.sstored or [c.stored]))))
    if not LOGS:
        print("AUDIT: the recorded runs need --log FILE (BZDMANOR.BIN from `bbcourse.py -o DIR`, and --crypt's)")
        return
    for lg in LOGS:
        log = open(lg, "rb").read()
        lines, _summary = B.visibility(c, demo=log)
        print("VISIBILITY on %s:" % os.path.basename(lg))
        for ln in lines:
            if "route:" in ln or "demo:" in ln or "steps " in ln or "visibility" in ln:
                print(ln)
        for herc in (False, True):
            res = B.cam_dither(c, herc, log=log, taps=(8, 15, 25))
            rev = {t: [s for s in v if s[2] > s[3]] for t, v in res.items()}
            print("  THE DITHER MAP on %s alone, %s: %s" % (os.path.basename(lg), "Hercules" if herc else "CGA",
                  "; ".join("tap %d: %d of %d reverse%s" % (t, len(rev[t]), len(res[t]),
                                                             (" %s" % rev[t][:3]) if rev[t] else "")
                            for t in sorted(res))))
        sys.stdout.flush()


SECTIONS = collections.OrderedDict((("start", m_start), ("graveyard", m_graveyard), ("hall", m_hall),
                                    ("stair", m_stair), ("gallery", m_gallery), ("study", m_study),
                                    ("cobweb", m_cobweb), ("chimney", m_chimney), ("ridge", m_ridge),
                                    ("cellar", m_cellar), ("drops", m_drops), ("held", m_held), ("soft", m_soft),
                                    ("exits", m_exits), ("audit", m_audit)))


def crypt(path, out):
    """the branch CRYPT's run (the tool's own search over its way points) as a demo log for `--guide`; refused
    unless it ends at exit 1"""
    c = B.compile_course(open(path).read(), fname=os.path.basename(path))
    r = B.autopilot_run(c, "CRYPT")
    p = B.Physics(c, play=True)
    p.tsec = 0
    for k in r["keys"]:
        p.step(k)
    if not p.goal or p.exit != 1:
        sys.exit("measure.py: the branch CRYPT does not end at exit 1 (%s, exit %s)" % (
            r["reason"] or "a goal", p.exit if p.goal else "-"))
    fn = os.path.join(out, "BZD%s-CRYPT.BIN" % c.name)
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
        elif a == "--log":
            LOGS.append(sys.argv[i + 1])
            args = [x for x in args if x != sys.argv[i + 1]]
        elif a == "--crypt":
            args = [x for x in args if x != sys.argv[i + 1]]
            return crypt(args[0] if args else DEFAULT, sys.argv[i + 1])
    path = args[0] if args else DEFAULT
    L = Course(path)
    for name, fn in SECTIONS.items():
        if only is None or name in only:
            fn(L)
            sys.stdout.flush()


if __name__ == "__main__":
    main()
