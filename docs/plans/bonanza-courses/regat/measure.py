#!/usr/bin/env python3
"""GLACIER REGATTA: the MEASURED numbers of ../REGAT.md section 3, on the tool's model (tools/bbcourse.py's
Physics; never an emulator).  Host-only; nothing in `make` runs it.

    python3 measure.py [COURSE.bbc] [--only SECTION,...]
        sections: start reach crevasse moraine slalom thin strait floes spring drops held soft

Every place it names is read off the compiled course (the blowers, the pads, the flags, the cracks, the spring,
the cup), so it follows the sketch.  "The pair" is two arrows held together, which move the ball along a tile
axis; "a phase" is the step of the 128-step cycle the gusts read (a play starts at 0).  `held` (every arrow
from rest on every tile) and `soft` (a finish from every tile at rest) are lode/measure.py's, with the ball a
player has on each tile (the last pad or flag before it on the route).
"""
import collections
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, "..", "..", "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import bbcourse as B                                    # noqa: E402

B.PIC_NOPLAN = True                                     # (the route search is the compile's, not ours)
K_L, K_R, K_U, K_D, K_HOP = B.K_L, B.K_R, B.K_U, B.K_D, B.K_HOP
PX, MX, PY, MY = K_R | K_D, K_L | K_U, K_L | K_D, K_R | K_U        # the pairs: +x, -x, +y, -y
NAMES = {0: "none", K_L: "L", K_R: "R", K_U: "U", K_D: "D", PX: "+x", MX: "-x", PY: "+y", MY: "-y"}
ALL8 = [K_L, K_R, K_U, K_D, PX, MX, PY, MY]
SEC = float(B.SEC_STEPS)
RUB, STE, GLA = B.MAT_RUBBER, B.MAT_STEEL, B.MAT_GLASS
MN = B.MAT_NAMES


def ball(c, wx, wy, vx=0, vy=0, mat=RUB, n=0, gx=None, gy=None):
    p = B.Physics(c, play=True, mat=mat)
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
    return ", ".join("%d - %d" % ab for ab in out)


sys.path.insert(0, HERE)
import sketch as S                                      # noqa: E402  (the layout's names: the sketch is the source)


class Course:
    """the places the measurements name: the compiled course's props, and the sketch's names for the rest"""

    def __init__(self, path):
        self.path = path
        self.c = c = B.compile_course(open(path).read(), fname=path, occluders=False)
        self.rm = rm = B.rec_map(c.tiles)
        pr = c.props
        self.flags = [(tuple(q["at"]), q) for q in pr if q["kind"] == B.PK_CHECKPOINT]
        self.pads = [(tuple(q["at"]), q) for q in pr if q["kind"] == B.PK_PAD]
        clocks = {tuple(q["at"]) for q in pr if q["kind"] == B.PK_CLOCK}
        self.stand = sorted({k[:2] for k, t in rm.items() if t.kind in (B.KIND_FLOOR, B.KIND_GOAL)} - clocks)
        self.blowers = [q for q in pr if q["kind"] == B.WD_K]
        self.cracks = sorted(tuple(q["at"]) for q in pr if q["kind"] == 17)
        self.springs = [tuple(q["at"]) for q in pr if q["kind"] == B.PK_SPRING]
        self.up = [q for q in self.blowers if q["wdir"] == 4][0]
        self.tail = [q for q in self.blowers if not q["won"] and q["wdir"] in (0, 2)]
        self.cross = [q for q in self.blowers if q["won"] and q["wdir"] == 1 and q["wstr"] == S.CROSS][0]
        self.head = [q for q in self.blowers if not q["won"] and q["wdir"] == 1][0]
        self.floew = [q for q in self.blowers if q["won"] and q["wstr"] == S.FLOEW]
        self.zof = {k[:2]: t.z0 for k, t in rm.items() if t.kind in (B.KIND_FLOOR, B.KIND_GOAL)}

    def mat_at(self, k):
        """the ball a player has on tile k (the last pad before it on the route); a list where two can"""
        x, y = k
        if x < S.SX0 and y <= S.SY0 + 1 and (x, y) != (12, 10):
            return [RUB]
        if y < S.EY and x <= S.LX1:
            return [GLA]
        if S.STX0 <= x < S.STX1:
            return [STE]
        if S.RX0 <= x < S.STX0:
            return [RUB, STE]
        if S.BX0 <= x and y >= S.BY0:
            return [STE, RUB]
        return [RUB]


def on_moraine(p):
    x, y = cell(p)
    return S.MX0 <= x < S.MX0 + S.MN_ and S.MY0 <= y < S.MY0 + S.MN_ and not p.air


def m_reach(L):
    t = S.TAILWIND
    print("THE REACH, corner to corner: two fans of %d (+x and +y; glass %d a step on each axis, rubber %d, steel "
          "%d); on ice an arrow adds 1 on each axis; the cap %d an axis" % (t, 2 * t, t, t >> 2, B.VMAXG))
    for mat in (GLA, RUB, STE):
        for key, kn in ((0, "hands off"), (K_D, "the arrow down the diagonal")):
            p = ball(L.c, S.SX0, S.SY0, mat=mat)
            i0 = None
            for i in range(600):
                p.step(key)
                if i0 is None and p.gvx >= B.VMAXG and p.gvy >= B.VMAXG:
                    i0 = i
                if p.air or not (S.SX0 <= cell(p)[0] < S.SX0 + S.SN and S.SY0 <= cell(p)[1] < S.SY0 + S.SN):
                    break
            x, y = at(p)
            print("   %-6s %-27s from rest on the shelf's corner: %s; leaves the shelf at (%.1f, %.1f) moving "
                  "(%d, %d)" % (MN[mat], kn, "at the cap on both axes in %.2f s" % (i0 / SEC) if i0 is not None
                                else "never at the cap on the shelf", x, y, p.gvx, p.gvy))
    for key, kn in ((0, "hands off"), (K_D, "the arrow down the diagonal")):
        p = ball(L.c, 12, 10, mat=GLA)
        r, i = run(p, key, 900, stop=on_moraine)
        print("   glass, %s from flag 0: %s in %.2f s" % (kn, {"stop": "on the moraine", "FELL": "FELL",
                                                              "end": "still going", "GOAL": "?"}[r], i / SEC))


def fly(L, mat, x, y, v, key, hop=None, n=600):
    """a ball at (x, y) moving (v, v) down the diagonal, `key` held; Hop when x + y passes `hop`
    -> (result, steps, air steps, landing lvz, the most px it moved across the screen in the air)"""
    p = ball(L.c, int(x), int(y), mat=mat, gx=x, gy=y, vx=v, vy=v)
    nf, air, lvz, ax0, dpx = p.nfall, 0, 0, None, 0
    for i in range(n):
        k = key
        if hop is not None and sum(at(p)) >= hop and not p.air:
            k |= K_HOP
            hop = None
        was, vz = p.air, p.gvz
        p.step(k)
        if p.air:
            air += 1
            u = 16 * (at(p)[0] - at(p)[1])
            ax0 = u if ax0 is None else ax0
            dpx = max(dpx, abs(u - ax0))
        if was and not p.air:
            lvz = max(lvz, -vz)
        if p.nfall != nf:
            return "FELL", i, air, lvz, dpx
        if on_moraine(p):
            return "LANDS", i, air, lvz, dpx
    return "hangs", n, air, lvz, dpx


def m_crevasse(L):
    up = L.up
    zs, zm = L.zof[(S.SX0, S.SY0)] / 2.0, L.zof[(S.MX0, S.MY0)] / 2.0
    print("THE CREVASSE, corner to corner: %d tiles of open water on each axis, the moraine %.1f units over the "
          "shelf; its draught %d (glass %d a step up against gravity's %d, rubber %d, steel %d), top %d px" % (
              S.GAP, zm - zs, up["wstr"], up["wstr"] * 2, B.G, up["wstr"], up["wstr"] >> 2, up["wtop"]))
    e = S.SX0 + S.SN                      # the shelf's last column + 1; the diagonal is x - y = SX0 - SY0
    lines = [(e - 2.5 + d, e - 2.5 - (S.SX0 - S.SY0) - d) for d in (-1.5, -0.75, 0, 0.75, 1.5)]
    for mat in (GLA, RUB, STE):
        rows = []
        for v in (64, 192, 320, 384):
            res, worst, hopped, wide = collections.Counter(), 0, 0, 0
            for x, y in lines:
                for key in (0, K_D):
                    r, i, air, lvz, dpx = fly(L, mat, x, y, v, key)
                    res[r] += 1
                    if r == "LANDS":
                        worst, wide = max(worst, lvz), max(wide, dpx)
                    for h in (-1.0, -0.5, 0, 0.5, 1.0):
                        hopped += fly(L, mat, x, y, v, key, hop=x + y + 2 + h)[0] == "LANDS"
            rows.append("%d: %d of 10 land%s, %d of 50 Hops" % (v, res["LANDS"], " (lvz %d, %d px across)" % (
                worst, wide) if worst else "", hopped))
        print("   %-6s %s" % (MN[mat], "; ".join(rows)))
    r, i, air, lvz, dpx = fly(L, GLA, *lines[2], 384, K_D)
    print("   glass at the cap down the middle: %s, %.2f s in the air, %d px across the screen, lands at lvz %d (it "
          "shatters at %d)" % (r, air / SEC, dpx, lvz, B.MATERIALS[GLA]["HTHR"]))


def m_moraine(L):
    """the deep snow and the ramp down to the lake: glass's speed at the lake, from rest on the moraine"""
    for x in range(S.RX, S.RX + 3):
        p = ball(L.c, x, S.MY0 + S.MN_ - 1, mat=GLA)
        r, i = run(p, PY, 400, stop=lambda p: cell(p)[1] >= S.LY0)
        print("THE MORAINE'S RAMP, glass from rest at (%d, %d), the pair +y: %s in %.2f s at %d" % (
            x, S.MY0 + S.MN_ - 1, r, i / SEC, p.gvy))
    # the moraine's deep snow faces the lighthouse's apron across the water: can glass get there?
    cells = [k for k in L.stand if S.MX0 - S.ARM <= k[0] < S.MX0 + S.MN_ and S.MY0 - S.ARM <= k[1] < S.MY0 + S.MN_]
    got, n = [], 0
    for k in cells:
        for key in (PX, MY, K_R):
            for h in (20, 50, 90, 140):
                p = ball(L.c, *k, mat=GLA)
                r, i = run(p, lambda p, i, h=h, key=key: key | (K_HOP if i == h else 0), 400,
                           stop=lambda p: cell(p)[0] >= S.AX0 and not p.air)
                n += 1
                if r == "stop":
                    got.append((k, NAMES[key], h))
    print("   glass from rest on every moraine tile, east, north and up-right held, a Hop at 4 times: onto the "
          "apron (a short cut past the lake) %d of %d%s" % (len(got), n, ": %s" % got[:6] if got else ""))


def gusting(q, n):
    return ((n + q["wseed"]) & q["wmask"]) < q["won"]


def m_slalom(L):
    q = L.cross
    print("THE SLALOM's crosswind: %d, blowing %d of every %d steps; glass %d a step against the pair's 2, rubber "
          "%d" % (q["wstr"], q["won"], q["wmask"] + 1, 2 * q["wstr"], q["wstr"]))
    y0 = S.BOOMY + 1
    for mat in (GLA, RUB):
        for key, kn in ((0, "hands off"), (PX, "the pair INTO the wind")):
            p = ball(L.c, S.LX1 - 2, y0, mat=mat)
            xs = []
            for i in range(128):
                p.step(key)
                xs.append(p.gx / 4096.0)
            print("   %-6s %-22s at rest on the ice (%d, %d) as a gust starts: %+.1f tiles in its %.1f s; %s" % (
                MN[mat], kn, S.LX1 - 2, y0, xs[q["won"] - 1] - (S.LX1 - 1.5), q["won"] / SEC,
                "x %.1f at the cycle's end" % xs[-1]))
    bad = []
    for k in L.stand:
        x, y = k
        if not (S.LX0 <= x < S.LX1 and S.LY0 <= y < S.LY1):
            continue
        for key in ALL8:
            for n in (0, 64):
                p = ball(L.c, x, y, mat=GLA, n=n)
                r, i = run(p, key, 700, stop=lambda p: cell(p)[0] >= S.TX and not p.air)
                if r == "stop" and p.mat == GLA:
                    bad.append((k, NAMES[key]))
    print("   glass from rest on every lake tile, each of 8 keys from two phases: onto the thin ice still GLASS: %s"
          % (bad or "never (the rubber pad is the only way off)"))


def m_thin(L):
    print("THIN ICE: %d cracks; rubber breaks one 28 steps after it rolls on, steel 14; glass rolling never" %
          len(L.cracks))
    fl = (S.LX1 + 2, S.EY)
    ok = 0
    for d in range(6):
        p = ball(L.c, *fl)
        r, i = run(p, lambda p, i: 0 if i < d * 10 else PX, 500, stop=lambda p: cell(p)[0] >= S.RX0 and not p.air)
        ok += r == "stop"
    print("   rubber, the pair +x from rest on flag 1 (straight along row %d): across %d of 6 starts" % (S.EY, ok))
    for mat in (RUB, GLA, STE):
        fell = sum(run(ball(L.c, *k, mat=mat), 0, 120)[0] == "FELL" for k in L.cracks)
        print("   %-6s at rest on each crack, nothing pressed: %d of %d fall" % (MN[mat], fell, len(L.cracks)))


def m_strait(L):
    q = L.head
    print("THE STRAIT's headwind: %d (glass %d a step, rubber %d, steel %d) against the pair's 2 on ice" % (
        q["wstr"], 2 * q["wstr"], q["wstr"], q["wstr"] >> 2))
    for mat in (STE, RUB, GLA):
        p = ball(L.c, S.STX0 - 1, S.EY, mat=mat)
        r, i = run(p, PX, 1500, stop=lambda p: cell(p)[0] >= S.BX0)
        far = max(p.gx / 4096.0, 0)
        print("   %-6s from the rock's east edge, the pair +x: %s" % (
            MN[mat], "on the beach in %.1f s" % (i / SEC) if r == "stop" else "%s, at x %.1f" % (r, far)))


def steer(dx, dy):
    """the keys a player holds to go (dx, dy) on the world axes"""
    if abs(dx) > 2 * abs(dy):
        return PX if dx > 0 else MX
    if abs(dy) > 2 * abs(dx):
        return PY if dy > 0 else MY
    return {(1, 1): K_D, (-1, -1): K_U, (1, -1): K_R, (-1, 1): K_L}[(1 if dx > 0 else -1, 1 if dy > 0 else -1)]


def hop_to(L, a, b, mat, d, hop=True, lead=8, n=400):
    """from rest on tile a at phase d, steer at tile b's centre; Hop when the cell `lead` steps ahead is open
    water -> ('stop' on b | 'FELL' | 'end' | 'GOAL', step)"""
    p = ball(L.c, *a, mat=mat, n=d)
    st = {"h": not hop}

    def keys(p, i):
        x, y = at(p)
        k = steer(b[0] + .5 - x, b[1] + .5 - y)
        if not st["h"] and not p.air:
            ax, ay = int(x + p.gvx * lead / 4096.0), int(y + p.gvy * lead / 4096.0)
            if (ax, ay) not in L.zof:
                st["h"] = True
                k |= K_HOP
        return k
    return run(p, keys, n, stop=lambda p: cell(p) == b and not p.air)


def m_floes(L):
    fl = L.floew
    print("THE FLOES, up the screen: two fans of %d (-x and -y) gusting %d of %d steps together" % (
        fl[0]["wstr"], fl[0]["won"], fl[0]["wmask"] + 1))
    F1, F2 = S.F1, S.F2
    hops = [("pad -> floe 1", (S.BX0 + 1, S.BY0 + 1), F1), ("floe 1 SE -> floe 2", (F1[2] - 1, F1[3] - 1), F2),
            ("floe 1 middle -> floe 2", (F1[0] + 2, F1[1] + 2), F2), ("pad -> floe 2", (S.BX0 + 1, S.BY0 + 1), F2)]
    for name, a, f in hops:
        b = ((f[0] + f[2]) // 2, (f[1] + f[3]) // 2)
        on = lambda p, f=f: f[0] <= cell(p)[0] < f[2] and f[1] <= cell(p)[1] < f[3] and not p.air
        for lead in (4, 8, 12):
            good = []
            for d in range(0, 128, 8):
                p = ball(L.c, *a, mat=RUB, n=d)
                st = {"h": False, "on": 0}

                def keys(p, i, st=st):
                    x, y = at(p)
                    k = steer(b[0] + .5 - x, b[1] + .5 - y)
                    if not st["h"] and not p.air:
                        ax, ay = int(x + p.gvx * lead / 4096.0), int(y + p.gvy * lead / 4096.0)
                        if (ax, ay) not in L.zof:
                            st["h"] = True
                            k |= K_HOP
                    return k

                def stop(p, st=st):
                    st["on"] = st["on"] + 1 if on(p) else 0
                    return st["on"] >= int(2 * SEC)
                if run(p, keys, int(8 * SEC), stop=stop)[0] == "stop":
                    good.append(d)
            print("   %s %s: rubber from rest, steering at %s, the Hop %d steps before the water: on the floe "
                  "2 s later in %d of 16 phases (%s)" % (name, a, b, lead, len(good), spans(good, 128)))


def m_chain(L):
    """the whole run as a player makes it: from the pad steer at the spring, Hop `lead` steps before each water"""
    sx, sy = L.springs[0]
    for lead in (4, 8, 12):
        good = []
        for d in range(0, 128, 8):
            p = ball(L.c, S.BX0 + 1, S.BY0 + 1, mat=RUB, n=d)

            def keys(p, i):
                x, y = at(p)
                k = steer(sx + .5 - x, sy + .5 - y)
                if not p.air:
                    ax, ay = int(x + p.gvx * lead / 4096.0), int(y + p.gvy * lead / 4096.0)
                    if (ax, ay) not in L.zof:
                        k |= K_HOP
                return k
            r, i = run(p, keys, int(12 * SEC), stop=lambda p: cell(p)[0] < sx - 1 and cell(p)[1] < sy - 1 and not p.air)
            if r == "stop":
                good.append((d, round(i / SEC, 1)))
        print("   THE CHAIN pad -> floe 1 -> floe 2 -> spring -> apron, steering at the spring, Hop %d steps before "
              "each water: %d of 16 phases (%s)" % (lead, len(good), " ".join("%d:%.1fs" % g for g in good)))


def m_spring(L):
    sx, sy = L.springs[0]
    for v in (0, 96, 192, 288, 384):
        for key in (0, K_U):
            p = ball(L.c, sx + 1, sy + 1, vx=-v, vy=-v, mat=RUB)
            r, i = run(p, key, 300, stop=lambda p: cell(p)[0] < sx - 1 and cell(p)[1] < sy - 1 and not p.air)
            print("   THE SPRING (%d, %d): rubber at %d on each axis toward it, %s: %s (%.2f s)" % (
                sx, sy, v, NAMES[key], "on the apron %s" % (cell(p),) if r == "stop" else r, i / SEC))


def m_held(L):
    c = L.c
    falls, stuck = collections.defaultdict(list), []
    for k in L.stand:
        for mat in L.mat_at(k):
            moved = 0
            for key in ALL8:
                p = ball(c, *k, mat=mat)
                r, _i = run(p, key, 660)
                if r == "FELL":
                    falls[(k, MN[mat])].append(NAMES[key])
                moved += r != "end" or cell(p) != k
            if not moved:
                stuck.append((k, MN[mat]))
    print("EVERY ARROW FROM REST ON EVERY TILE (%d tiles, 12 s each, the ball a player has there): tiles no arrow "
          "leaves: %s" % (len(L.stand), stuck))
    by = collections.defaultdict(list)
    for k, v in sorted(falls.items()):
        by[len(v)].append("(%d,%d)%s%s" % (k[0][0], k[0][1], k[1][0], ":" + "".join(v) if len(v) < 3 else ""))
    for n in sorted(by, reverse=True):
        print("   %d of the 8 end in a fall from: %s" % (n, " ".join(by[n])))


def m_soft(L):
    c = L.c
    cells = [(k, m) for k in L.stand for m in L.mat_at(k)]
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
        return (cell(p), p.mat)
    for k, m in cells:
        out = set()
        for key in ALL8:
            for T in (30, 70, 140, 300, 520):
                p = ball(c, *k, mat=m)
                r, _i = run(p, key, T)
                out.add("GOAL" if r == "GOAL" else "FALL" if r == "FELL" else settle(p))
        succ[(k, m)] = out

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
    print("NO SOFTLOCK AT REST: %d (tile, ball) states, moves of one arrow or pair held 0.5 - 9.5 s and let go: the "
          "cup with NO fall from %d, the cup or a fall from %d" % (len(succ), len(nofall), len(anyhow)))
    print("   not at all: %s" % sorted(set(succ) - anyhow))


def m_drops(L):
    """every edge a GLASS or STEEL ball can leave (the tiles where a player has that ball), at 128 and 384 toward
    it: where it comes down on a LOWER floor, the height it fell and whether it broke (glass) or was stunned"""
    c = L.c
    out = collections.defaultdict(list)
    for k in L.stand:
        for mat in L.mat_at(k):
            if mat not in (GLA, STE):
                continue
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                n = (k[0] + dx, k[1] + dy)
                if n in L.zof:
                    continue
                for v in (128, 384):
                    p = ball(c, *k, vx=dx * v, vy=dy * v, mat=mat)
                    z0 = L.zof[k]
                    was, landed = False, None
                    for i in range(200):
                        nf = p.nfall
                        p.step(0)
                        if p.nfall != nf:
                            break
                        if p.air:
                            was = True
                        elif was:
                            landed = cell(p)
                            break
                    if landed and landed in L.zof and L.zof[landed] < z0:
                        out[MN[mat]].append((k, landed, (z0 - L.zof[landed]) / 2.0, v, p.mat == mat))
    for mn in ("glass", "steel"):
        rows = out.get(mn, [])
        print("DROPS as %s: %d launches come down on a lower floor%s" % (mn, len(rows), "" if rows else ""))
        for k, l, dz, v, same in rows:
            print("   %s -> %s, %.1f units down at %d: %s" % (k, l, dz, v, "intact" if same else "BROKE/changed"))


SECTIONS = [("reach", m_reach), ("crevasse", m_crevasse), ("moraine", m_moraine), ("slalom", m_slalom),
            ("thin", m_thin), ("strait", m_strait), ("floes", m_floes), ("chain", m_chain), ("spring", m_spring), ("drops", m_drops), ("held", m_held),
            ("soft", m_soft)]


def main():
    a = sys.argv[1:]
    only = None
    if "--only" in a:
        i = a.index("--only")
        only = a[i + 1].split(",")
        del a[i:i + 2]
    path = a[0] if a else os.path.join(ROOT, "apps", "bonanza", "courses", "regat.bbc")
    L = Course(path)
    for name, fn in SECTIONS:
        if only is None or name in only:
            fn(L)


if __name__ == "__main__":
    main()
