#!/usr/bin/env python3
"""COURSE BTOP, THE BIG TOP: the MEASURED numbers of ../BTOP.md section 3, on the tool's model (tools/bbcourse.py's
Physics and its camera; never an emulator).  Host-only; nothing in `make` runs it.

    python3 measure.py [COURSE.bbc] [--only SECTION,...]
    python3 measure.py [COURSE.bbc] --runs DIR      DIR/BZDBTOP-<BRANCH>.BIN: each branch's run as a demo log, for
                                                    `bbcourse.py --guide --log` (refused unless it reaches the cup)

"The pair" is two arrows held together, which move the ball along a tile axis; "a phase" is the step of the
timers' cycle (a play starts at 0).  Every place it names is the sketch's (btop/sketch.py), so a moved piece
wants its line here moved too.
"""
import collections
import multiprocessing
import os
import statistics
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, "..", "..", "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import bbcourse as B                                    # noqa: E402

K_L, K_R, K_U, K_D, K_HOP, K_GRIP = B.K_L, B.K_R, B.K_U, B.K_D, B.K_HOP, B.K_GRIP
PX, MX, PY, MY = K_R | K_D, K_L | K_U, K_L | K_D, K_R | K_U        # the pairs: +x, -x, +y, -y
NAMES = {0: "none", K_L: "L", K_R: "R", K_U: "U", K_D: "D", PX: "+x", MX: "-x", PY: "+y", MY: "-y"}
ALL8 = [K_L, K_R, K_U, K_D, PX, MX, PY, MY]
SEC = float(B.SEC_STEPS)
RUB, STL, GLS = B.MAT_RUBBER, B.MAT_STEEL, B.MAT_GLASS
MATN = ("rubber", "steel", "glass")
DEFAULT = os.path.join(ROOT, "apps", "bonanza", "courses", "btop.bbc")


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


def ball(c, wx, wy, mat=RUB, vx=0, vy=0, n=0, gx=None, gy=None):
    p = B.Physics(c, play=True, mat=mat)
    p.tsec = 0
    p.nstep = n
    p._fhook(B.H_RESET, 1)
    p.poke(wx, wy, vx, vy)
    if gx is not None:
        p.gx = int(gx * 4096)
    if gy is not None:
        p.gy = int(gy * 4096)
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


def spans(ds, per):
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
    return ", ".join("%d - %d" % ab if ab[0] != ab[1] else "%d" % ab[0] for ab in out)


def hopscan(c, at, key, done, mat=RUB, n=300, ts=range(0, 90), again=(None, 4, 8, 12, 16, 20), vx=0, vy=0):
    """from rest (or rolling) on `at`, `key` held, a Hop on step t (and its "and again" t2 later): -> {t: [t2 ...]}
    of the ones that reach `done` grounded with no fall"""
    ok = collections.defaultdict(list)
    for t in ts:
        for t2 in again:
            p = ball(c, *at, mat=mat, vx=vx, vy=vy)
            hops = {t} | ({t + t2} if t2 else set())
            r, _i = run(p, lambda p, i: key | (K_HOP if i in hops else 0), n, stop=lambda p: done(p) and not p.air)
            if r == "stop":
                ok[t].append(t2)
    return ok


def fmt_hops(ok):
    plain = sorted(t for t, v in ok.items() if None in v)
    anyh = sorted(ok)
    return "%d Hop steps alone (%s), %d with an \"and again\" (%s)" % (len(plain), spans(plain, 1 << 16), len(anyh),
                                                                    spans(anyh, 1 << 16))


# ---- the places (btop/sketch.py's) --------------------------------------------------------------------------------
HIGH = 8                    # the high wire's column: level y 9 - 18 (z 7), its ramp 19 - 20 to z 6; the steel pad (8, 7)
LOW = 11                    # the low wire: spans y 9 - 12 (z 7), 14 - 16 (7.75), 18 - 20 (8.5); the far platform z 5
LIPS = (12, 16)             # the last tile of the low wire before each break (the breaks are y 13 and y 17)
NET = 15                    # the net: one column, y 10 - 20 (z 6), its ramp (15, 9) and the glass pad (15, 7)
FAR = 21                    # the far platform's first row


def _lean(t1, t2, a, b, c_):
    def f(p, i):
        fx = (p.gx & 4095) / 4096.0
        return a if fx < t1 else (b if fx < t2 else c_)
    return f


LEANS = [_lean(t1, t2, a, b, c_) for t1 in (0.3, 0.4, 0.5, 0.6) for t2 in (t1, t1 + 0.1, t1 + 0.2)
         for a in (PX, K_D, PY, PX | K_GRIP, K_D | K_GRIP, K_R) for b in (K_D, PY, PX, K_D | K_GRIP)
         for c_ in (PY, K_D, PY | K_GRIP)]


def wire_high(c, mat):
    """from rest on the steel pad's tile's row (the wire's mouth, (8, 8)) - the pad makes the ball steel, so the
    other two balls are put down ON the wire's first tile with the pad behind them - every one of the LEANS (a
    player's controller: which keys while the ball is left of, about, or right of the wire's middle), and the plain
    pair: -> (the plain pair's outcome, how many leans cross, the fastest crossing's seconds)"""
    at = (HIGH, 8) if mat == STL else (HIGH, 9)
    done = lambda p: cell(p)[1] >= FAR
    p = ball(c, *at, mat=mat)
    plain = run(p, PY, 1500, stop=done)
    n, best = 0, None
    for f in LEANS:
        for vy in (0, 256):
            p = ball(c, *at, mat=mat, vy=vy)
            r, i = run(p, f, 1500, stop=done)
            if r == "stop":
                n += 1
                best = i if best is None else min(best, i)
    return plain, n, best


def m_wires(L):
    c = course(L)
    print("THE TIGHTROPE: each ball on each wire, on the model")
    for mat in (STL, RUB, GLS):
        plain, n, best = wire_high(c, mat)
        print("   the HIGH WIRE, %-6s: the pair held %s; of %d leans x 2 starting speeds, across on %d%s" % (
            MATN[mat], "%s at %.1f s" % (plain[0], plain[1] / SEC) if plain[0] != "end" else "stops",
            len(LEANS), n, ", the fastest in %.1f s" % (best / SEC) if best else ""))
    for mat in (RUB, STL, GLS):                        # the net: the pair down its middle, from its ramp's foot
        p = ball(c, 15, 10, mat=mat)
        r, i = run(p, PY, 600, stop=lambda p: cell(p)[1] >= FAR and not p.air)
        print("   the NET, %-6s: the pair held from its first row: %s in %.1f s" % (
            MATN[mat], "across" if r == "stop" else r, i / SEC))
    for mat in (RUB, GLS, STL):
        n, ok, best = wire_low(c, mat)
        print("   the LOW WIRE, %-6s: of %d lean-and-hop controllers from the high platform, across on %d%s" % (
            MATN[mat], n, ok, ", the fastest in %.1f s" % (best / SEC) if best else ""))


def _hopper(t1, a, b, hy, again):
    """the low wire's controller: lean `a` while left of t1 of the wire's tile and `b` right of it (once on the
    wire), the pair before; a Hop grounded on each lip tile once past hy of it, and its "and again" `again` later"""
    st = {"armed": set(), "last": -99}

    def f(p, i):
        fx, fy = (p.gx & 4095) / 4096.0, (p.gy & 4095) / 4096.0
        k = (a if fx < t1 else b) if p.gy >> 12 >= 11 else PY
        cy = p.gy >> 12
        if cy in LIPS and p.gx >> 12 == LOW and fy >= hy and cy not in st["armed"] and not p.air:
            st["armed"].add(cy)
            st["last"] = i
            return k | K_HOP
        if again and i == st["last"] + again:
            return k | K_HOP
        return k
    return f


HOPPERS = [(t1, a, b, hy, ag) for t1 in (0.4, 0.5, 0.6) for a in (PX, K_D) for b in (PY, K_D)
           for hy in (0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9) for ag in (0, 4, 8, 12)]


def wire_low(c, mat):
    """every HOPPER from rest at (11, 7) and (11, 8) on the high platform: -> (tried, across, fastest steps); across
    is grounded on the far platform within a tile of the wire's column, unbroken (glass that climbs the wire
    shatters on the drop at its end: run() counts that SHAT, not across)"""
    n = ok = 0
    best = None
    for h in HOPPERS:
        for sy in (7, 8):
            p = ball(c, LOW, sy, mat=mat)
            r, i = run(p, _hopper(*h), 800,
                       stop=lambda p: cell(p)[1] >= FAR and not p.air and abs(cell(p)[0] - LOW) <= 1)
            n += 1
            if r == "stop":
                ok += 1
                best = i if best is None else min(best, i)
    return n, ok, best


# ---- the cannon and the trampolines ---------------------------------------------------------------------------------
def m_cannon(L):
    """the human cannonball: the pair -y from the way in, into the tube at (36, 28); where it comes down and when
    it is grounded on the net"""
    c = course(L)
    p = ball(c, 36, 30)
    zmax, land = 0, None
    for i in range(900):
        p.step(MY)
        zmax = max(zmax, p.gz >> 8)
        if p.nfall:
            print("THE CANNON: FELL at step %d, %s" % (i, cell(p)))
            return
        if land is None and not p.air and cell(p)[1] <= 21 and i > 10:
            land = (i, cell(p))
    print("THE CANNON: the pair from (36, 30): apex %d px over the lane (%.1f units), first grounded on the net at "
          "%s after %.1f s, at %s at the end of %.1f s" % (zmax, zmax / 8.0, land[1] if land else "-",
                                                           land[0] / SEC if land else 0, cell(p), 900 / SEC))


MATS = ((30, 17), (29, 15), (28, 13), (27, 11))      # the sketch's: 3 x 2 springs, z 4 + 0.75 i, a staircase
STAGE = (22, 6, 10, 5)


def _toward(p, tx, ty, lead, dead=0.15):
    fx, fy = p.gx / 4096.0 + p.gvx / 4096.0 * lead, p.gy / 4096.0 + p.gvy / 4096.0 * lead
    dx, dy = tx - fx, ty - fy
    k = (PX if dx > dead else MX if dx < -dead else 0) | (PY if dy > dead else MY if dy < -dead else 0)
    return {PX | PY: K_D, MX | MY: K_U, PX | MY: K_R, MX | PY: K_L}.get(k, k)


def tramp_chain(c, mat, lead, first=0):
    """a player's climb: on each mat, steer for its middle (a velocity lead of `lead` steps) until a bounce has
    happened and the ball is nearly still, then steer for the next one's middle -> ('STAGE', step) or a fall"""
    boxes = [(x, y, 3, 2) for x, y in MATS] + [STAGE]
    cur = first
    p = ball(c, MATS[cur][0] + 1, MATS[cur][1] + 1, mat=mat)
    phase, contact = "settle", False
    for i in range(4000):
        b = boxes[cur] if phase == "settle" else boxes[cur + 1]
        key = _toward(p, b[0] + b[2] / 2.0, b[1] + b[3] / 2.0, lead)
        if phase == "settle" and contact and abs(p.gvx) < 120 and abs(p.gvy) < 120:
            phase = "go"
        elif phase == "go":
            x, y = cell(p)
            if b[0] <= x < b[0] + b[2] and b[1] <= y < b[1] + b[3] and (contact or not p.air):
                cur += 1
                phase = "settle"
                if cur == len(boxes) - 1:
                    return "STAGE", i
        vz0 = p.gvz
        p.step(key)
        contact = vz0 < 0 and p.gvz >= 0
        if p.nfall:
            return "FELL off mat %d" % (cur + 1), i
        if p.nshat:
            return "SHAT on mat %d" % (cur + 1), i
    return "end on mat %d" % (cur + 1), 4000


def m_tramp(L):
    c = course(L)
    print("THE TRAMPOLINES: four spring mats, a climb from mat 1 to the top stage by a steering player")
    for mat in (RUB, STL, GLS):
        rows = []
        for lead in (0, 8, 16, 24, 32):
            r, i = tramp_chain(c, mat, lead)
            rows.append("lead %d: %s%s" % (lead, r, " in %.1f s" % (i / SEC) if r == "STAGE" else ""))
        print("   %-6s %s" % (MATN[mat], "; ".join(rows)))
    for mat in (RUB, STL, GLS):                       # one bounce from rest, nothing held: how high
        p = ball(c, MATS[0][0] + 1, MATS[0][1] + 1, mat=mat)
        z0, zmax = p.gz >> 8, 0
        for i in range(300):
            p.step(0)
            zmax = max(zmax, p.gz >> 8)
        print("   %-6s from rest on mat 1, nothing held: bounces to %d px over it (%.1f units) and stays on: %s" % (
            MATN[mat], zmax - z0, (zmax - z0) / 8.0, "yes" if not p.nfall else "no"))


# ---- the rest of the acts ---------------------------------------------------------------------------------------------
def m_acts(L):
    """the see-saw, the carousel, the helter-skelter and the springboard: the plain pair, each ball"""
    c = course(L)
    print("THE ACTS: the plain pair, from rest, each ball (a turntable's and a spike's timing are the route search's)")
    for mat in (RUB, STL, GLS):
        rows = []
        for name, at, key, done in (
                ("the teeterboard (24, 7) -x to the neck", (24, 7), MX, lambda p: cell(p)[0] <= 17 and not p.air),
                ("the helter-skelter (31, 36) -y to the balcony", (31, 36), MY,
                 lambda p: cell(p)[1] <= 27 and not p.air),
                ("the springboard (26, 35) -y onto the drum", (26, 35), MY,
                 lambda p: cell(p)[1] <= 30 and not p.air and (p.gz >> 8) >= 60)):
            p = ball(c, *at, mat=mat)
            r, i = run(p, key, 800, stop=done)
            rows.append("%s: %s" % (name, "%.1f s" % (i / SEC) if r == "stop" else r if r != "end" else "stops"))
        print("   %-6s %s" % (MATN[mat], "; ".join(rows)))


def m_fire(L):
    """the ring of fire: the pair held from rest on flag 2 (16, 24), a play begun on each phase of the spikes' 128
    steps; and the trampolines' plain pair -y from rest on mat 1, across its width"""
    c = course(L)
    ok, t = [], []
    for d in range(0, 128, 8):
        p = ball(c, 16, 24, n=d)
        r, i = run(p, PY, 400, stop=lambda p: cell(p)[1] >= 35)
        if r == "stop":
            ok.append(d)
            t.append(i)
    print("THE RING OF FIRE: the pair from rest on flag 2, from 16 phases 8 steps apart: through all three rows from "
          "%d (phases %s), in %s s; the rest meet the first row up" % (
              len(ok), spans(ok, 128), "%.1f - %.1f" % (min(t) / SEC, max(t) / SEC) if t else "-"))
    for mat in (RUB, STL):
        rows = []
        for kname, key in (("-y", MY), ("-x -y", K_U)):
            rows = []
            for gx in (30.1, 30.5, 31.0, 31.5, 32.0, 32.5, 32.9):
                p = ball(c, 30, 18, mat=mat, gx=gx, gy=18.5)
                r, i = run(p, key, 800, stop=lambda p: cell(p)[1] <= 10 and not p.air)
                rows.append("%.1f %s" % (gx, "%.1f s" % (i / SEC) if r == "stop" else r))
            print("   the trampolines, %-6s the pair %s from rest on mat 1 at x: %s" % (
                MATN[mat], kname, "; ".join(rows)))


def _stand(c):
    rm = B.rec_map(c.tiles)
    clocks = {tuple(q["at"]) for q in c.props if q["kind"] == B.PK_CLOCK}
    return sorted({k[:2] for k, t in rm.items() if t.kind in (B.KIND_FLOOR, B.KIND_GOAL)} - clocks)


def _held(a):
    path, k = a
    c = course(path)
    out = []
    for mat in (RUB, STL, GLS):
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
    for key in ALL8:
        for T in (30, 70, 140, 300):
            for d in (0, 64):
                p = ball(c, *k, mat=mat, n=d)
                r, _i = run(p, key, T)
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
    0.5 - 5.5 s and let go"""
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
    print("NO SOFTLOCK, THE BALL REMEMBERED: %d states (tile, ball) reached from the start; by ball %s" % (
        len(succ), dict(collections.Counter(MATN[m] for _k, m in succ))))
    print("   the cup with NO fall from %d of them; the cup or a fall from %d" % (len(ok), len(anyhow)))
    print("   no cup without a fall from: %s; none at all from: %s" % (
        sorted(set(succ) - ok) or "none", sorted(set(succ) - anyhow) or "none"))


def m_exits(L):
    """the tool's own search (bbcourse.autopilot_run) over the route and each branch, on the FULL compile"""
    c = B.compile_course(open(L).read(), os.path.basename(L))
    print("THE ROUTE AND THE BRANCHES (the tool's own search, the full compile)")
    for br in [None] + sorted(c.src.branches if hasattr(c.src, "branches") else []):
        r = B.autopilot_run(c, br)
        p = B.Physics(c, play=True)
        p.tsec = 0
        mats = []
        for k in r["keys"]:
            p.step(k)
            if not mats or mats[-1] != p.mat:
                mats.append(p.mat)
        print("   %-6s %d steps (%.1f s), %s, %d falls, %d Hops, %d flags, the balls %s" % (
            br or "route", len(r["keys"]), len(r["keys"]) / SEC, "the cup" if p.goal else "NO GOAL (%s)" % r["reason"],
            p.nfall, p.nhop, p.nckpt, " > ".join(MATN[m] for m in mats)))


def runs(path, out):
    """each branch's run as a demo log for `--guide --log`: BZD<name>-<BRANCH>.BIN.  Refused unless it reaches the cup"""
    c = B.compile_course(open(path).read(), os.path.basename(path))
    for br in ("STEEL", "LOW", "LEAP"):
        r = B.autopilot_run(c, br)
        p = B.Physics(c, play=True)
        p.tsec = 0
        for k in r["keys"]:
            p.step(k)
        if not p.goal:
            sys.exit("measure.py: the branch %s does not reach the cup (%s)" % (br, r["reason"]))
        fn = os.path.join(out, "BZD%s-%s.BIN" % (c.name, br))
        with open(fn, "wb") as f:
            f.write(bytes(B.encode_log(r["keys"], 0, c.ball, True, c.ident)))
        print("%s: %d steps (%.1f s), %d falls, %d Hops, %d flags" % (fn, len(r["keys"]), len(r["keys"]) / SEC,
                                                                     p.nfall, p.nhop, p.nckpt))


SECTIONS = collections.OrderedDict((("cannon", m_cannon), ("tramp", m_tramp), ("wires", m_wires), ("acts", m_acts), ("fire", m_fire),
                                    ("held", m_held), ("soft", m_soft), ("exits", m_exits)))


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    only = None
    for i, a in enumerate(sys.argv):
        if a == "--only":
            only = sys.argv[i + 1].split(",")
            args = [x for x in args if x != sys.argv[i + 1]]
        elif a == "--runs":
            args = [x for x in args if x != sys.argv[i + 1]]
            return runs(args[0] if args else DEFAULT, sys.argv[i + 1])
    path = args[0] if args else DEFAULT
    for name, fn in SECTIONS.items():
        if only is None or name in only:
            fn(path)
            sys.stdout.flush()


if __name__ == "__main__":
    main()
