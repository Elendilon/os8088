#!/usr/bin/env python3
"""SUGAR RUSH: the MEASURED numbers of ../CANDY.md section 3, on the tool's model (tools/bbcourse.py's Physics;
never an emulator).  Host-only; nothing in `make` runs it.

    python3 measure.py [COURSE.bbc] [--only SECTION,...]
        sections: jellies lace whip river canes cake candles held soft
    python3 measure.py [COURSE.bbc] --lace DIR      the branch LACE's run as DIR/BZDCANDY-LACE.BIN, for --guide

Every place it names is read off the sketch's own names (sketch.py is the source), so it follows the layout.
"The pair" is two arrows held together, which move the ball along a tile axis.  `held` (every arrow from rest
on every tile) and `soft` (a finish from every tile at rest) are lode/measure.py's, as regat/measure.py took them.
"""
import collections
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, "..", "..", "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import bbcourse as B                                    # noqa: E402

B.PIC_NOPLAN = True
K_L, K_R, K_U, K_D, K_HOP = B.K_L, B.K_R, B.K_U, B.K_D, B.K_HOP
PX, MX, PY, MY = K_R | K_D, K_L | K_U, K_L | K_D, K_R | K_U        # the pairs: +x, -x, +y, -y
NAMES = {0: "none", K_L: "L", K_R: "R", K_U: "U", K_D: "D", PX: "+x", MX: "-x", PY: "+y", MY: "-y"}
ALL8 = [K_L, K_R, K_U, K_D, PX, MX, PY, MY]
SEC = float(B.SEC_STEPS)
RUB = B.MAT_RUBBER

_argv, sys.argv = sys.argv, [sys.argv[0]]
sys.path.insert(0, HERE)
import sketch as S                                      # noqa: E402  (the layout's names)
sys.argv = _argv


def ball(c, wx, wy, vx=0, vy=0, n=0, gx=None, gy=None):
    p = B.Physics(c, play=True, mat=RUB)
    p.nstep = n
    p.poke(wx, wy, vx, vy)
    if gx is not None:
        p.gx = int(gx * 4096)
    if gy is not None:
        p.gy = int(gy * 4096)
    return p


def cell(p):
    return (p.gx >> 12, p.gy >> 12)


def at(p):
    return p.gx / 4096.0, p.gy / 4096.0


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


def landings(p, keys, n=400, most=4):
    """the ball's contacts after it first leaves the ground: [(step, (wx, wy), impact lvz)] or a FALL"""
    out, was, last = [], False, p.gvz
    nf = p.nfall
    for i in range(n):
        p.step(keys(p, i) if callable(keys) else keys)
        if p.nfall != nf:
            out.append(("FALL", i, at(p)))
            break
        if p.air:
            was = True
        if was and last < 0 and p.gvz >= 0:
            out.append((i, tuple(round(v, 1) for v in at(p)), -last))
            if len(out) >= most:
                break
        last = p.gvz
    return out


class Course:
    def __init__(self, path):
        self.path = path
        self.c = c = B.compile_course(open(path).read(), fname=path, occluders=False)
        self.rm = rm = B.rec_map(c.tiles)
        clocks = {tuple(q["at"]) for q in c.props if q["kind"] == B.PK_CLOCK}
        self.stand = sorted({k[:2] for k, t in rm.items() if t.kind in (B.KIND_FLOOR, B.KIND_GOAL)} - clocks)
        self.zof = {k[:2]: t.z0 for k, t in rm.items() if t.kind in (B.KIND_FLOOR, B.KIND_GOAL)}


def spans(ds, per):
    """the step offsets in a period as runs 'a - b' (regat/measure.py's)"""
    s = sorted(ds)
    if not s:
        return "none"
    out, a, prev = [], s[0], s[0]
    for d in s[1:] + [None]:
        if d is None or d != prev + 1:
            out.append((a, prev))
            a = d
        prev = d
    if len(out) > 1 and out[0][0] == 0 and out[-1][1] + 1 >= per:
        out = [(out[-1][0], out[0][1])] + out[1:-1]
    return ", ".join("%d - %d" % ab for ab in out)


def m_jellies(L):
    """the spring bed and the three jellies, laid down the screen: the autopilot brings the ball off the spiral
    (its real speed, +x) to the bed's column BX + LEAD, and from there ONE key is held: where it ends"""
    names = {K_D: "DOWN", PX: "+x", PY: "+y", K_R: "RIGHT", 0: "none"}
    for lead in (0, 1, 2, 3, 4):
        res = []
        for key in (K_D, PX, PY, K_R, 0):
            p = B.Physics(L.c, play=True)
            nf, out = p.nfall, "still on the bed"
            for i in range(1500):
                p.step(p.auto() if cell(p)[0] < S.BX + lead else key)
                if p.nfall != nf:
                    out = "FELL"
                    break
                if cell(p)[0] >= S.LX0 and cell(p)[1] >= S.LY0 and not p.air:
                    out = "LANDING %.1f s" % (i / SEC)
                    break
            res.append("%s %s" % (names[key], out))
        print("THE JELLIES, the key held from the bed's column BX + %d: %s" % (lead, "; ".join(res)))


def m_lace(L):
    """the liquorice lace, the slow way: the branch's run (the tool's search over its way points), and the time
    against the route's"""
    r = B.autopilot_run(L.c, "LACE")
    p = B.Physics(L.c, play=True)
    seen = set()
    for k in r["keys"]:
        p.step(k)
        seen.add(cell(p))
    lace = set(S.LACE) | {(x + 1, y) for x, y in S.LACE} | {(x + 2, y) for x, y in S.LACE}
    m = B.autopilot_run(L.c)
    print("THE LACE: the branch's run %d steps (%.2f s, %s), goal %s, %d falls, flags %s, %d of the lace's %d tiles "
          "crossed; the route's %d steps (%.2f s)" % (len(r["keys"]), len(r["keys"]) / SEC, r["how"], bool(p.goal),
                                                      p.nfall, bin(p.cksn), len(seen & lace), len(lace),
                                                      len(m["keys"]), len(m["keys"]) / SEC))


def m_whip(L):
    """the liquorice whip: off the forest's boosts into the chute at each speed, the +x pair held until the column
    WX + d and then the +y pair or DOWN (the chute's second leg), or hands off: whether it comes out on the river's
    near bank"""
    for v in (128, 256, 384):
        res = []
        for d in (1, 2, 3):
            for kn, k2 in (("+y", PY), ("DOWN", K_D)):
                p = ball(L.c, S.LX0 + 5, S.FY0 + 4, vx=v)
                r, i = run(p, lambda p, i: PX if cell(p)[0] < S.WX + d else k2, 600,
                           stop=lambda p: cell(p)[1] >= S.RY0 and not p.air)
                res.append("%s at WX+%d %s" % (kn, d, "%.2f s" % (i / SEC) if r == "stop" else r))
        p = ball(L.c, S.LX0 + 5, S.FY0 + 4, vx=v)
        r, i = run(p, 0, 600, stop=lambda p: cell(p)[1] >= S.RY0 and not p.air)
        res.append("hands off %s" % ("%.2f s" % (i / SEC) if r == "stop" else r))
        print("THE WHIP in at %d (time to the near bank): %s" % (v, "; ".join(res)))


def m_river(L):
    """the chocolate river: the +y pair held from the near bank down each column (water at RX0, RX0 + 1, RX0 + 3; the
    marshmallows at RX0 + 2, a unit over the water), hands off on the water, and a Hop onto the marshmallow"""
    for col in (S.RX0, S.RX0 + 1, S.RX0 + 2, S.RX0 + 3):
        for key, kn in ((PY, "+y held"), (0, "hands off")):
            p = ball(L.c, col, S.RY0)
            r, i = run(p, key, 1100, stop=lambda p: cell(p)[1] >= S.FB and not p.air)
            print("THE RIVER down column %d, %s: %s at %.2f s, the ball at %s" % (
                col, kn, "on the far bank" if r == "stop" else r, i / SEC, cell(p)))
    for lead in (4, 8, 12):
        p = ball(L.c, S.RX0 + 2, S.RY0 + 1)
        r, i = run(p, lambda p, i: PY | (K_HOP if i == lead else 0), 600,
                   stop=lambda p: cell(p)[1] >= S.FB and not p.air)
        print("   +y held down the marshmallow column, a Hop at step %d: %s at %.2f s, the ball at %s (z %d px)" % (
            lead, "on the far bank" if r == "stop" else r, i / SEC, cell(p), p.gz >> 8))


def m_canes(L):
    """the candy-cane run: the ball at the run's head, the pair +x held or hands off, from each speed: where it
    comes down against the icing's near edge (IX0)"""
    print("THE CANES: lip %d tiles rising %d, gap %d, drop %d; the icing's near edge x %d" % (
        S.LIP, S.LIPH, S.GAP, S.ZDROP, S.IX0))
    for v in (0, 192, 384):
        for key, kn in ((PX, "+x held"), (0, "hands off"), (MX, "-x held (braking)")):
            p = ball(L.c, S.KX, S.FB + 1, vx=v)
            ls = landings(p, key, 300, 2)
            first = ls[0] if ls else None
            mg = "%+.1f past the edge" % (first[1][0] - S.IX0) if first and first[0] != "FALL" else first
            print("   from %s at %d, %s: %s (%s)" % ((S.KX, S.FB + 1), v, kn, ls, mg))


def m_cake(L):
    """the cake: the screen's UP arrow (-x-y) held from the icing in front of S1, from each speed along the climb;
    whether it reaches the top tier (ZK[2]) and the cup, and in how long"""
    top = S.ZK[2] * 8
    ring = set(S.ring)
    for v in (0, 128, 256):
        for key, kn in ((K_U, "UP held"), (MY | MX, "-x-y")):
            p = ball(L.c, S.S1[0] + 2, S.S1[1] + 2, vx=-v, vy=-v)
            got, nf, was = None, p.nfall, None
            for i in range(900):
                p.step(key)
                if p.nfall != nf:
                    got = ("A CANDLE" if was in ring else "FELL", i)
                    break
                was = cell(p)
                if p.goal:
                    got = ("CUP", i)
                    break
                if got is None and not p.air and p.gz >> 8 >= top:
                    got = ("TOP", i)
            print("THE CAKE from %s at %d, %s: %s" % ((S.S1[0] + 2, S.S1[1] + 2), v, kn,
                                                    "%s at %.2f s, the ball at %s" % (got[0], got[1] / SEC, cell(p))
                                                    if got else "neither in 900 steps, at %s" % (cell(p),)))
    for s_, z in ((S.S1, S.ZI), (S.S2, S.ZK[0]), (S.S3, S.ZK[1])):
        p = ball(L.c, s_[0] + 1, s_[1] + 1)
        hi = 0
        for _ in range(200):
            p.step(0)
            hi = max(hi, p.gz >> 8)
        print("   the spring block at %s (%d px floor): from rest the ball tops out %d px, %.1f units over it (the "
              "next tier is 2 units up)" % (s_, z * 8, hi, (hi - z * 8) / 8.0))


def m_candles(L):
    """the candles: each popspike's UP steps in its period, and the cup's ring as the ball reaches it"""
    q = [x for x in L.c.props if x["kind"] == B.SP_KP]
    for x in q:
        per, on, seed = x["smask"] + 1, x["on"], x["sseed"]
        up = [n for n in range(per) if ((n + seed) & (per - 1)) < on]
        print("   candle %s: up %s of %d (%.2f s up, %.2f s down)" % (tuple(x["at"]), spans(up, per), per,
                                                                       on / SEC, (per - on) / SEC))
    print("THE CANDLES: %d popspikes, period %d steps (%.2f s), up %d (%.2f s), staggered 16 steps round the ring" % (
        len(q), 128, 128 / SEC, 48, 48 / SEC))


def m_held(L):
    """every arrow and pair held from rest on every tile (lode/measure.py's `held`)"""
    c = L.c
    falls, stuck = collections.defaultdict(list), []
    for k in L.stand:
        moved = 0
        for key in ALL8:
            p = ball(c, *k)
            r, _i = run(p, key, 660)
            if r == "FELL":
                falls[k].append(NAMES[key])
            moved += r != "end" or cell(p) != k
        if not moved:
            stuck.append(k)
    print("EVERY ARROW FROM REST ON EVERY TILE (%d tiles, 12 s each): tiles no arrow leaves: %s" % (len(L.stand), stuck))
    by = collections.defaultdict(list)
    for k, v in sorted(falls.items()):
        by[len(v)].append("(%d,%d)%s" % (k[0], k[1], ":" + "".join(v) if len(v) < 3 else ""))
    for n in sorted(by, reverse=True):
        print("   %d of the 8 end in a fall from: %s" % (n, " ".join(by[n])))


def m_soft(L):
    """a soft lock: a tile at rest from which no run of held arrows reaches the cup (lode/measure.py's `soft`)"""
    c = L.c
    succ = {}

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
        return cell(p)
    for k in L.stand:
        out = set()
        for key in ALL8:
            for T in (30, 70, 140, 300, 520):
                p = ball(c, *k)
                r, _i = run(p, key, T)
                out.add("GOAL" if r == "GOAL" else "FALL" if r == "FELL" else settle(p))
        succ[k] = out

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
    print("NO SOFTLOCK AT REST: %d tiles, moves of one arrow or pair held 0.5 - 9.5 s and let go: the cup with NO "
          "fall from %d, the cup or a fall from %d" % (len(succ), len(nofall), len(anyhow)))
    print("   not at all: %s" % sorted(set(succ) - anyhow))
    print("   only by a fall: %s" % sorted(anyhow - nofall))


def lace_log(path, out):
    """the branch LACE's run as a demo log, for `--guide` (KEEP's --vault, for an alternative that rejoins)"""
    c = B.compile_course(path)                          # (the FULL compile: the log carries the course's identity)
    r = B.autopilot_run(c, "LACE")
    p = B.Physics(c, play=True)
    p.tsec = 0
    for k in r["keys"]:
        p.step(k)
    if not p.goal:
        sys.exit("measure.py: the branch LACE does not finish (%s)" % r["reason"])
    fn = os.path.join(out, "BZD%s-LACE.BIN" % c.name)
    with open(fn, "wb") as f:
        f.write(bytes(B.encode_log(r["keys"], 0, c.ball, True, c.ident)))
    print("%s: %d steps (%.1f s), %d falls, %d Hops, %d flags" % (fn, len(r["keys"]), len(r["keys"]) / SEC,
                                                                p.nfall, p.nhop, p.nckpt))


SECTIONS = [("jellies", m_jellies), ("lace", m_lace), ("whip", m_whip), ("river", m_river), ("canes", m_canes),
            ("cake", m_cake), ("candles", m_candles), ("held", m_held), ("soft", m_soft)]


def main():
    a = sys.argv[1:]
    only = None
    if "--only" in a:
        i = a.index("--only")
        only = a[i + 1].split(",")
        del a[i:i + 2]
    if "--lace" in a:
        i = a.index("--lace")
        out = a[i + 1]
        del a[i:i + 2]
        return lace_log(a[0] if a else os.path.join(ROOT, "apps", "bonanza", "courses", "candy.bbc"), out)
    path = a[0] if a else os.path.join(ROOT, "apps", "bonanza", "courses", "candy.bbc")
    L = Course(path)
    for name, fn in SECTIONS:
        if only is None or name in only:
            fn(L)


if __name__ == "__main__":
    main()
