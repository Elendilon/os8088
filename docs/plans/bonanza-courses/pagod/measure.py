#!/usr/bin/env python3
"""COURSE PAGOD, PORCELAIN PAGODA: the MEASURED numbers of ../PAGOD.md section 3, on the tool's model
(tools/bbcourse.py's Physics; never an emulator).  Host-only; nothing in `make` runs it.

    python3 measure.py [COURSE.bbc] [--only SECTION,...] [--log DEMO ...]

The climb is rubber's and the descent glass's.  `climb` holds each Hop of the climb (the stones' 3/4 steps, the
bracket's 1.25 and the stair's rolls) for each ball from rest with every Hop step and "and again"; `drops` takes
every fall the vase meets on the way down and its landing speed against glass's shatter threshold (HTHR 552,
SPEC.md 141.17), with the margin; `pieces` is the beam, the paper screen, the burner, the chimes and the pond for
each ball; `held` and `soft` are lode/measure.py's (every arrow from rest on every tile; no softlock with the
ball remembered).  "The pair" is two arrows held together, which move the ball along a tile axis.  Every place
named is the sketch's (pagod/sketch.py), so a moved piece wants its line here moved too.
"""
import collections
import multiprocessing
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, "..", "..", "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import bbcourse as B                                    # noqa: E402

K_L, K_R, K_U, K_D, K_HOP = B.K_L, B.K_R, B.K_U, B.K_D, B.K_HOP
PX, MX, PY, MY = K_R | K_D, K_L | K_U, K_L | K_D, K_R | K_U        # the pairs: +x, -x, +y, -y
ALL8 = [K_L, K_R, K_U, K_D, PX, MX, PY, MY]
SEC = float(B.SEC_STEPS)
RUB, STL, GLS = B.MAT_RUBBER, B.MAT_STEEL, B.MAT_GLASS
MATN = ("rubber", "steel", "glass")
HTHR = B.MATERIALS[GLS]["HTHR"]
DEFAULT = os.path.join(ROOT, "apps", "bonanza", "courses", "pagod.bbc")


def compile_fast(path):
    """the play-only compile (no occluders, no route search, no NO TRAP): what Physics reads is the full one's"""
    h = (B.PIC_NOPLAN, B.TRAP_CHECK, B.BLK_MAX)
    B.PIC_NOPLAN, B.TRAP_CHECK, B.BLK_MAX = True, False, 1 << 30
    try:
        return B.compile_course(open(path).read(), os.path.basename(path), occluders=False)
    finally:
        B.PIC_NOPLAN, B.TRAP_CHECK, B.BLK_MAX = h


_C = {}


def course(path):
    if path not in _C:
        _C[path] = compile_fast(path)
    return _C[path]


def ball(c, wx, wy, mat=RUB, vx=0, vy=0, n=0):
    p = B.Physics(c, play=True, mat=mat)
    p.tsec = 0
    p.nstep = n
    p._fhook(B.H_RESET, 1)
    p.poke(wx, wy, vx, vy)
    return p


def cell(p):
    return (p.gx >> 12, p.gy >> 12)


def run(p, keys, n, stop=None):
    """n steps of `keys` (a key byte, or f(p, i)) -> ('FELL' | 'SHAT' | 'GOAL' | 'stop' | 'end', the step)"""
    nf, ns = p.nfall, p.nshat
    for i in range(n):
        p.step(keys(p, i) if callable(keys) else keys)
        if p.nfall != nf:
            return "FELL", i
        if p.nshat != ns:
            return "SHAT", i
        if p.goal:
            return "GOAL", i
        if stop and stop(p):
            return "stop", i
    return "end", n


# ---- the places (pagod/sketch.py's, absolute cells) -----------------------------------------------------------
HOPS = (   # (what, from (x, y), the pair, done(p))
    ("stone 2 -> stone 3 (3/4 up, -x)", (21, 29), MX, lambda p: cell(p)[0] <= 19),
    ("stone 3 -> stone 4 (3/4 up, -y)", (19, 30), MY, lambda p: cell(p)[1] <= 28),
    ("stone 4 -> stone 5 (3/4 up, -x)", (19, 28), MX, lambda p: cell(p)[0] <= 17),
    ("stone 5 -> roof 1 (3/4 up, -y)", (17, 28), MY, lambda p: cell(p)[1] <= 26),
    ("roof 3L (the lift's top) -> the bracket (1.25 up, -x)", (20, 22), MX, lambda p: cell(p)[0] <= 17),
)
ROLLS = (  # (what, from, the pair, done(p)): climbs with no Hop
    ("the bracket -> the stair -> the top step (-x)", (16, 22), MX, lambda p: cell(p)[0] <= 9),
)


def hopscan(c, at, key, done, mat, ts=range(0, 90), again=(None, 3, 4, 5, 6, 8, 10, 12), release=False):
    """from rest on `at`, `key` held, a Hop on step t (and its "and again" t2 later), let go once grounded past
    the edge (RELEASE: let go of the pair once the last Hop is in the air, as a player does onto a small stone):
    -> how many of the tries end at rest past it with no fall"""
    ok = n = 0
    for t in ts:
        for t2 in again:
            n += 1
            p = ball(c, *at, mat=mat)
            hops = {t} | ({t + t2} if t2 else set())
            last = max(hops)

            def keys(p, i, hops=hops, last=last):
                if release and i > last and p.air:
                    return 0
                return key | (K_HOP if i in hops else 0)
            r, _i = run(p, keys, 300, stop=lambda p: done(p) and not p.air)
            if r == "stop" and run(p, 0, 80)[0] == "end" and done(p):
                ok += 1
    return ok, n


def m_climb(L):
    c = course(L)
    print("THE CLIMB: each Hop from rest, the pair held, a Hop on each of 90 steps x 8 \"and again\"s (720 tries)")
    for what, at, key, done in HOPS:
        print("   %-54s %s" % (what, "; ".join("%s %d held, %d let go in flight" % (
            MATN[m], hopscan(c, at, key, done, m)[0], hopscan(c, at, key, done, m, release=True)[0])
            for m in (RUB, GLS))))
    for what, at, key, done in ROLLS:
        rows = []
        for m in (RUB, GLS):
            r, i = run(ball(c, *at, mat=m), key, 600, stop=lambda p: done(p) and not p.air)
            rows.append("%s %s" % (MATN[m], "%.1f s" % (i / SEC) if r == "stop" else r))
        print("   %-54s the pair held, no Hop: %s" % (what, "; ".join(rows)))


# ---- the drops ------------------------------------------------------------------------------------------------
def landing(c, at, key, mat=GLS, vx=0, vy=0, n=600, done=None):
    """roll from `at` with `key` held until the first landing after a fall, or until grounded where DONE says
    the drop's target is: -> (lvz at the first contact, the cell, the outcome).  lvz is the falling speed at the
    contact (1/256 px a step), glass shatters at HTHR"""
    p = ball(c, *at, mat=mat, vx=vx, vy=vy)
    was_air, vmax = False, 0
    for i in range(n):
        vz = p.gvz
        nf, ns = p.nfall, p.nshat
        p.step(key(p, i) if callable(key) else key)
        if p.air:
            was_air = True
            vmax = max(vmax, -p.gvz)
        if p.nshat != ns:
            return vmax, cell(p), "SHATTERS"
        if p.nfall != nf:
            return vmax, cell(p), "falls off"
        if was_air and not p.air:
            return max(vmax, -vz), cell(p), "lands"
        if done and done(p) and not p.air:
            return 0, cell(p), "rolls on, no flight"
    return vmax, cell(p), "never falls"


DOWN = K_D                  # +x and +y together: straight down the screen, the eaves' way
DIRS = {PX: (1, 0), MX: (-1, 0), PY: (0, 1), MY: (0, -1), DOWN: (0.7, 0.7)}
DROPS = (   # (what, from, the key, done(p): grounded on the drop's target)
    ("roof 5 (the pad) -> roof 4's eave (2.5, down the screen)", (16, 16), DOWN, lambda p: cell(p)[0] >= 17),
    ("roof 4's eave -> roof 3's eave (2.5, down the screen)", (18, 18), DOWN, lambda p: cell(p)[0] >= 19),
    ("roof 3's eave -> the beam's raised end", (19, 13), MY, lambda p: cell(p)[1] <= 11),
    ("the beam's low end -> the first tower", (19, 9), MY, lambda p: cell(p)[1] <= 7),
    ("the burner tower -> the court, IN the smoke (6)", (29, 7), PY, lambda p: cell(p)[1] >= 9),
    ("the chime walk -> the koi pond (2, into water)", (28, 19), PY, lambda p: cell(p)[1] >= 20),
)


def m_drops(L):
    c = course(L)
    print("THE VASE'S DROPS: each drop rolled off from rest and at speed, the pair held; the landing speed against "
          "glass's %d (margin = %d - lvz)" % (HTHR, HTHR))
    for what, at, key, done in DROPS:
        rows = []
        for v in (0, 128, 256, 384):
            vx, vy = int(v * DIRS[key][0]), int(v * DIRS[key][1])
            lvz, at1, out = landing(c, at, key, vx=vx, vy=vy, done=done)
            rows.append("at %d: %s" % (v, out) if out.startswith("rolls") else
                        "at %d: %s %d (margin %d)%s" % (v, out, lvz, HTHR - lvz,
                                                        "" if out == "lands" else " %s" % (at1,)))
        print("   %-58s %s" % (what, "; ".join(rows)))
    # the same falls without what saves them
    p = ball(c, 19, 9, mat=GLS)
    lv = landing(c, (19, 11), MY)
    print("   (the beam's RAISED end, tipped back, to the tower: %s %d)" % (lv[2], lv[0]))
    for x in (30,):
        lv = landing(c, (x, 7), PY, vy=256)
        print("   (the burner fall OUTSIDE the smoke, from (%d, 7) at 256: %s %d)" % (x, lv[2], lv[0]))


# ---- the pieces ----------------------------------------------------------------------------------------------
def m_pieces(L):
    c = course(L)
    print("THE PIECES: each ball, the pair held from rest")
    for mat in (GLS, RUB):
        rows = []
        for what, at, key, done in (
                ("the beam (19, 13) -y to the tower", (19, 13), MY, lambda p: cell(p)[1] <= 7 and not p.air),
                ("the paper screen (21, 6) +x to the burner tower", (21, 6), PX,
                 lambda p: cell(p)[0] >= 28 and not p.air),
                ("the pond (28, 19) +y to the shrine", (28, 19), PY, lambda p: cell(p)[1] >= 23 and not p.air)):
            p = ball(c, *at, mat=mat)
            r, i = run(p, key, 900, stop=done)
            rows.append("%s: %s" % (what, "%.1f s" % (i / SEC) if r == "stop" else r))
        print("   %-6s %s" % (MATN[mat], "; ".join(rows)))
    # the chimes: the pair +y down the walk from the court's front row, a play begun on each phase
    ok, t = [], []
    for d in range(0, 128, 8):
        p = ball(c, 28, 13, mat=GLS, n=d)
        r, i = run(p, PY, 600, stop=lambda p: cell(p)[1] >= 20)
        if r == "stop":
            ok.append(d)
            t.append(i)
    print("   the CHIMES, glass, the pair +y from (28, 13), 16 phases: down the walk from %d (%s), in %s s" % (
        len(ok), ok, "%.1f - %.1f" % (min(t) / SEC, max(t) / SEC) if t else "-"))
    ok = []
    for d in range(0, 128, 8):
        p = ball(c, 29, 13, mat=GLS, n=d)
        r, i = run(p, PY, 600, stop=lambda p: cell(p)[1] >= 20)
        ok.append(d) if r == "stop" else None
    print("   ...from (29, 13), the walk's windward lane: from %d" % len(ok))


def _stand(c):
    rm = B.rec_map(c.tiles)
    clocks = {tuple(q["at"]) for q in c.props if q["kind"] == B.PK_CLOCK}
    return sorted({k[:2] for k, t in rm.items() if t.kind in (B.KIND_FLOOR, B.KIND_GOAL)} - clocks)


def _held(a):
    path, k = a
    c = course(path)
    out = []
    for mat in (RUB, GLS):
        for key in ALL8:
            for d in (0, 64):
                p = ball(c, *k, mat=mat, n=d)
                last = [k]

                def keys(p, i, key=key):
                    if not p.air:
                        last[0] = cell(p)
                    return key
                r, _i = run(p, keys, 440)
                out.append((mat, key, r, last[0], cell(p)))
    return k, out


def m_held(L):
    c = course(L)
    cells = _stand(c)
    with multiprocessing.Pool(2) as pool:
        res = pool.map(_held, [(L, k) for k in cells], chunksize=8)
    off, stuck, n = collections.Counter(), [], 0
    for k, out in res:
        n += len(out)
        if all(r == "end" and at == k for _m, _key, r, _last, at in out):
            stuck.append(k)
        for _m, _key, r, last, _at in out:
            if r in ("FELL", "SHAT"):
                off[last] += 1
    print("EVERY ARROW FROM REST ON EVERY TILE: %d tiles, each ball, each of 8 keys held 8 s from 2 phases (%d runs): "
          "tiles no key leaves %s" % (len(cells), n, stuck or "none"))
    print("   falls and shatters by the last tile on the ground (top 20): %s" % (
        ", ".join("%s %d" % kv for kv in off.most_common(20))))


def _soft(a):
    path, (k, mat) = a
    c = course(path)
    out = set()
    for key, hop in [(k8, None) for k8 in ALL8] + [(k8, 12) for k8 in ALL8]:
        for T in ((30, 70, 140, 300) if hop is None else (30, 70)):
            for d in (0, 64):
                p = ball(c, *k, mat=mat, n=d)
                r, _i = run(p, lambda p, i, key=key, hop=hop: key | (K_HOP if hop is not None and i in (hop, hop + 5)
                                                                     else 0), T)
                if r == "end":
                    last, still = None, 0
                    for _ in range(400):
                        nf, ns = p.nfall, p.nshat
                        p.step(0)
                        if p.goal:
                            r = "GOAL"
                            break
                        if p.nfall != nf or p.nshat != ns:
                            r = "FELL"
                            break
                        s = (p.gx >> 8, p.gy >> 8, p.air)
                        still = still + 1 if s == last else 0
                        last = s
                        if still > 12 and not p.air:
                            break
                out.add("GOAL" if r == "GOAL" else "FALL" if r in ("FELL", "SHAT") else (cell(p), p.mat))
    return (k, mat), out


def m_soft(L):
    """NO SOFTLOCK with the ball REMEMBERED: a state is (tile, ball); from the start, every arrow and pair held
    0.5 - 5.5 s and let go, and every one held with a Hop and its "and again" 0.2 s in, 0.5 or 1.3 s.  Also: does RUBBER reach the cup at all (the paper screen is the descent's lock)"""
    c = course(L)
    stand = set(_stand(c))
    start = (tuple(c.src.start[0]), RUB)
    succ, todo = {}, [start]
    with multiprocessing.Pool(2) as pool:
        while todo:
            new = []
            for st, out in pool.map(_soft, [(L, st) for st in todo], chunksize=2):
                succ[st] = out
                new.extend(o for o in out if isinstance(o, tuple) and o not in succ and o not in new)
            todo = [s for s in new if s not in succ and s[0] in stand]
    ok, more = set(), True
    while more:
        more = False
        for st, out in succ.items():
            if st not in ok and any(o == "GOAL" or o in ok for o in out):
                ok.add(st)
                more = True
    anyhow = set(ok)
    more = True
    while more:
        more = False
        for st, out in succ.items():
            if st not in anyhow and any(o in ("GOAL", "FALL") or o in anyhow for o in out):
                anyhow.add(st)
                more = True
    goal_by = collections.Counter(MATN[m] for (k, m), out in succ.items() if "GOAL" in out)
    print("NO SOFTLOCK, THE BALL REMEMBERED: %d states (tile, ball) reached from the start; by ball %s" % (
        len(succ), dict(collections.Counter(MATN[m] for _k, m in succ))))
    print("   the cup with NO fall from %d of them; the cup or a fall from %d; states that hole out, by ball: %s" % (
        len(ok), len(anyhow), dict(goal_by)))
    print("   no cup without a fall from: %s; none at all from: %s" % (
        sorted(set(succ) - ok) or "none", sorted(set(succ) - anyhow) or "none"))


def m_exits(L):
    """the tool's own search (bbcourse.autopilot_run) over the route, on the FULL compile"""
    c = B.compile_course(open(L).read(), os.path.basename(L))
    r = B.autopilot_run(c, None)
    p = B.Physics(c, play=True)
    p.tsec = 0
    mats = []
    for k in r["keys"]:
        p.step(k)
        if not mats or mats[-1] != p.mat:
            mats.append(p.mat)
    print("THE ROUTE (the tool's own search, the full compile): %d steps (%.1f s), %s, %d falls, %d Hops, %d flags, "
          "the balls %s" % (len(r["keys"]), len(r["keys"]) / SEC, "the cup" if p.goal else "NO GOAL (%s)" % r["reason"],
                            p.nfall, p.nhop, p.nckpt, " > ".join(MATN[m] for m in mats)))


LOGS = []                                   # --log FILE (repeatable): the recorded runs `audit` reads


def m_audit(L):
    """THE BINDING SIZE, THE VISIBILITY AUDIT ON THE RECORDED RUNS AND THE CAMERA (NOTE-1526, manor/measure.py's
    form): the ONE part's 8-byte identity form without the song plus the song's stored bytes, under 65,024
    (SPEC.md 141.30.4.1, 141.50.3); B.visibility on each --log; cam_dither on each --log alone, both cards"""
    c = B.compile_course(open(L).read(), fname=L)
    song = B._music()[1][B.course_song(c)]
    f4, f8 = B.one_part_len(B._nosong(c.model), 4), B.one_part_len(B._nosong(c.model), 8)
    print("SIZE: the part %d bytes (4-byte form, no song); the 8-byte identity form %d; the song %d stored; the form "
          "that binds %d of %d, %d to spare; %d masks of 256; LZ4 %d" % (
              f4, f8, len(song), f8 + len(song), B.PARTMAX, B.PARTMAX - f8 - len(song), len(c.masks),
              sum(B.packed_len(x, "lz4") for x in (c.sstored or [c.stored]))))
    if not LOGS:
        print("AUDIT: the recorded runs need --log FILE (BZDPAGOD.BIN from `bbcourse.py -o DIR`)")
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


SECTIONS = collections.OrderedDict((("climb", m_climb), ("drops", m_drops), ("pieces", m_pieces),
                                    ("held", m_held), ("soft", m_soft), ("exits", m_exits), ("audit", m_audit)))


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    only = None
    for i, a in enumerate(sys.argv):
        if a == "--only":
            only = sys.argv[i + 1].split(",")
            args = [x for x in args if x != sys.argv[i + 1]]
        if a == "--log":
            LOGS.append(sys.argv[i + 1])
            args = [x for x in args if x != sys.argv[i + 1]]
    path = args[0] if args else DEFAULT
    for name, fn in SECTIONS.items():
        if only is None or name in only:
            fn(path)
            sys.stdout.flush()


if __name__ == "__main__":
    main()
