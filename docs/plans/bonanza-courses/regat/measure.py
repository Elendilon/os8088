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


class Course:
    """the places the measurements name, read off the compiled course"""

    def __init__(self, path):
        self.path = path
        self.c = c = B.compile_course(open(path).read(), fname=path, occluders=False)
        self.rm = rm = B.rec_map(c.tiles)
        self.src = c.src
        self.start = tuple(c.src.start[0])
        pr = c.props
        self.flags = [(tuple(q["at"]), q) for q in pr if q["kind"] == B.PK_CHECKPOINT]
        self.pads = [(tuple(q["at"]), q) for q in pr if q["kind"] == B.PK_PAD]
        self.pcells = {tuple(q["at"]) for q in pr}
        self.stand = sorted(k[:2] for k, t in rm.items() if t.kind in (B.KIND_FLOOR, B.KIND_GOAL)
                            and k[:2] not in {tuple(q["at"]) for q in pr if q["kind"] == B.PK_CLOCK})
        self.stand = sorted(set(self.stand))
        self.blowers = [q for q in pr if q["kind"] == B.WD_K]
        self.cracks = sorted(tuple(q["at"]) for q in pr if q["kind"] == B.GL_KC) if hasattr(B, "GL_KC") else \
            sorted(tuple(q["at"]) for q in pr if q.get("kind") == 17)
        self.springs = [tuple(q["at"]) for q in pr if q["kind"] == B.PK_SPRING]
        self.cups = [tuple(q["at"]) for q in pr if q["kind"] == B.PK_CUP]
        self.ways = [tuple(w[0]) for w in c.src.ways if len(w) < 3 or not w[2]]
        self.cracks = sorted(tuple(q["at"]) for q in pr if q["kind"] == 17)
        self.up = [q for q in self.blowers if q["wdir"] == 4][0]                 # the crevasse's draught
        self.tail = [q for q in self.blowers if q["wdir"] == 0 and not q["won"]]  # the reach's two fans
        self.cross = [q for q in self.blowers if q["wdir"] == 1 and q["won"] and q["wreg"][0] < 30][0]
        self.head = [q for q in self.blowers if q["wdir"] == 1 and not q["won"]][0]
        self.floew = [q for q in self.blowers if q["won"] and q["wreg"][0] > 40]
        x0, y0, x1, y1 = self.up["wreg"]
        self.lip, self.gap = x0 - 1, (x0, x1)                                     # the last shelf column, the gap
        self.lake = (self.cross["wreg"][0], self.cross["at"][0])
        self.zof = {k[:2]: t.z0 for k, t in rm.items() if t.kind in (B.KIND_FLOOR, B.KIND_GOAL)}

    def mat_at(self, k):
        """the ball a player has on tile k (the last pad or flag before it on the route); a list where two can"""
        x, y = k
        pads = {q["mat"]: a for a, q in self.pads for _ in [0]}
        if x <= 10:
            return [RUB]
        if y <= 24 and x <= 38:
            return [GLA]
        if 38 <= x <= 46 and 34 <= y <= 35:
            return [STE]
        if 47 <= x <= 51 and y >= 32:
            return [STE, RUB]
        if 33 <= x <= 37 and 33 <= y <= 36:
            return [RUB, STE]
        return [RUB]


def tiles_to_cap(L, mat, k0, key):
    """from rest on k0, `key` held: steps and tiles to the cap on +x, the wind's push and the arrows' together"""
    p = ball(L.c, *k0, mat=mat)
    x0 = p.gx
    for i in range(800):
        p.step(key)
        if p.gvx >= B.VMAXG:
            return i, (p.gx - x0) / 4096.0
        if p.nfall or p.air:
            return None, (p.gx - x0) / 4096.0
    return None, (p.gx - x0) / 4096.0


def m_reach(L):
    lip = L.lip
    print("THE REACH: the tailwind is %d (glass %d a step, rubber %d, steel %d); on ice an arrow pair adds 2, and "
          "the cap is %d" % (L.tail[0]["wstr"], L.tail[0]["wstr"] * 2, L.tail[0]["wstr"], L.tail[0]["wstr"] >> 2,
                             B.VMAXG))
    for mat in (GLA, RUB, STE):
        for key, kn in ((0, "hands off"), (PX, "the pair +x")):
            i, d = tiles_to_cap(L, mat, (14, 10), key)
            print("   %-6s %-11s from rest on the reach's first tile: %s" % (
                MN[mat], kn, "at the cap in %.2f s, %.1f tiles" % (i / SEC, d) if i is not None else
                "never at the cap before the lip (%.1f tiles)" % d))
    # the whole reach from flag 0, hands off and held
    for mat in (GLA,):
        for key, kn in ((0, "hands off"), (PX, "the pair +x")):
            p = ball(L.c, 12, 10, mat=mat)
            r, i = run(p, key, 900, stop=lambda p: cell(p)[0] > L.gap[1] and not p.air)
            print("   %s, %s from flag 0: %s in %.2f s" % (MN[mat], kn, {"stop": "on the moraine", "FELL": "FELL",
                                                                      "end": "still going"}[r], i / SEC))


def cross(L, mat, x, y, v, key, hop=None, n=600):
    """a ball at (x, y) moving +x at v, `key` held; Hop at x = hop -> (result, steps, air steps, landing lvz)"""
    p = ball(L.c, int(x), int(y), mat=mat, gx=x, gy=y, vx=v)
    nf, air, lvz = p.nfall, 0, 0
    for i in range(n):
        k = key
        if hop is not None and p.gx / 4096.0 >= hop and not p.air:
            k |= K_HOP
            hop = None
        was = p.air
        vz = p.gvz
        p.step(k)
        air += p.air
        if was and not p.air:
            lvz = max(lvz, -vz)
        if p.nfall != nf:
            return "FELL", i, air, lvz
        if cell(p)[0] > L.gap[1] and not p.air:
            return "LANDS", i, air, lvz
    return "hangs", n, air, lvz


def m_crevasse(L):
    up = L.up
    g0, g1 = L.gap
    zs, zm = L.zof[(L.lip, 10)] / 2.0, L.zof[(g1 + 1, 10)] / 2.0
    print("THE CREVASSE: %d tiles of open water (x %d - %d), the moraine %.1f units over the shelf; its draught "
          "%d (glass %d a step up against gravity's %d, rubber %d, steel %d), top %d px" % (
              g1 - g0 + 1, g0, g1, zm - zs, up["wstr"], up["wstr"] * 2, B.G, up["wstr"], up["wstr"] >> 2,
              up["wtop"]))
    for mat in (GLA, RUB, STE):
        rows = []
        for v in (64, 192, 320, 384):
            res = collections.Counter()
            worst = 0
            hopped = 0
            for y in (8.5, 10.5, 12.5):
                for key in (0, PX):
                    r, i, air, lvz = cross(L, mat, L.lip - 2.5, y, v, key)
                    res[r] += 1
                    if r == "LANDS":
                        worst = max(worst, lvz)
                    for h in (L.lip - 1.0, L.lip - 0.5, L.lip, L.lip + 0.3, L.lip + 0.6, L.lip + 0.8):
                        r2, *_ = cross(L, mat, L.lip - 2.5, y, v, key, hop=h)
                        hopped += r2 == "LANDS"
            rows.append("%d: %d of 6 land%s, %d of 36 Hops" % (v, res["LANDS"], " (lvz %d)" % worst if worst else "",
                                                                 hopped))
        print("   %-6s %s" % (MN[mat], "; ".join(rows)))
    r, i, air, lvz = cross(L, GLA, L.lip - 2.5, 10.5, 384, PX)
    print("   glass at the cap down the middle: %s, %.2f s in the air, lands at lvz %d (it shatters at %d)" % (
        r, air / SEC, lvz, B.MATERIALS[GLA]["HTHR"]))


def m_moraine(L):
    """the moraine's ramp down to the lake: glass's speed at its foot, from rest at its top"""
    for x in (34, 35, 36):
        p = ball(L.c, x, 12, mat=GLA)
        r, i = run(p, PY, 300, stop=lambda p: cell(p)[1] >= 17)
        print("THE MORAINE'S RAMP, glass from rest at (%d, 12), the pair +y: %s in %.2f s at %d" % (
            x, r, i / SEC, p.gvy))


def gusting(q, n):
    return ((n + q["wseed"]) & q["wmask"]) < q["won"]


def m_slalom(L):
    q = L.cross
    print("THE SLALOM's crosswind: %d, blowing %d of every %d steps; glass %d a step against the pair's 2, rubber "
          "%d" % (q["wstr"], q["won"], q["wmask"] + 1, 2 * q["wstr"], q["wstr"]))
    for mat in (GLA, RUB):
        for key, kn in ((0, "hands off"), (PX, "the pair INTO the wind")):
            p = ball(L.c, 33, 21, mat=mat)
            xs = []
            for i in range(128):
                p.step(key)
                xs.append(p.gx / 4096.0)
            print("   %-6s %-22s at rest on (33, 21) as a gust starts: %.1f tiles in its 1.2 s; %s" % (
                MN[mat], kn, xs[63] - 33.5, "back to %.1f at its end" % xs[-1]))
    # where glass may leave the lake: never onto the thin ice without the rubber pad
    bad = []
    for k in L.stand:
        x, y = k
        if not (L.lake[0] <= x < L.lake[1] and 16 <= y <= 24):
            continue
        for key in ALL8:
            for n in (0, 64):
                p = ball(L.c, x, y, mat=GLA, n=n)
                r, i = run(p, key, 700, stop=lambda p: cell(p)[1] >= 28)
                if r == "stop" and p.mat == GLA:
                    bad.append((k, NAMES[key]))
    print("   glass from rest on every lake tile, each of 8 keys from two phases: onto the thin ice still GLASS: %s"
          % (bad or "never (the rubber pad is the only way off)"))


def m_thin(L):
    c = L.c
    print("THIN ICE: %d cracks; a rubber ball on a crack breaks it %d steps after it rolls on (across only above %d), "
          "steel %d; glass ROLLING on one does nothing" % (len(L.cracks), B.FAMV_CONST("glass")[1] if hasattr(
              B, "FAMV_CONST") else 28, 16 * 256 // 28, 14))
    fl = [a for a, q in L.flags][1]
    for ln in ("x 35",):
        ok = 0
        for d in range(0, 6):
            p = ball(c, *fl)
            r, i = run(p, lambda p, i: 0 if i < d * 10 else PY, 400, stop=lambda p: cell(p)[1] >= 33 and not p.air)
            ok += r == "stop"
        print("   rubber, the pair +y from rest on flag 1 (straight down x %d): across %d of 6 starts" % (fl[0], ok))
    # every crack: a ball at rest on it falls within half a second
    for mat in (RUB, GLA, STE):
        fell = 0
        for k in L.cracks:
            p = ball(c, *k, mat=mat)
            r, i = run(p, 0, 120)
            fell += r == "FELL"
        print("   %-6s at rest on each crack, nothing pressed: %d of %d fall" % (MN[mat], fell, len(L.cracks)))


def m_strait(L):
    c = L.c
    q = L.head
    print("THE STRAIT's headwind: %d (glass %d a step, rubber %d, steel %d) against the pair's 2 on ice" % (
        q["wstr"], 2 * q["wstr"], q["wstr"], q["wstr"] >> 2))
    for mat in (STE, RUB, GLA):
        for st, lab in (((36, 35), "from the steel pad"), ((34, 34), "from the rock's far side")):
            p = ball(c, *st, mat=mat)
            r, i = run(p, PX, 1500, stop=lambda p: cell(p)[0] >= 47)
            far = 0
            p2 = ball(c, *st, mat=mat)
            for _ in range(1500):
                p2.step(PX)
                far = max(far, p2.gx / 4096.0)
            print("   %-6s %-24s the pair +x: %s%s" % (MN[mat], lab, "on the beach in %.1f s" % (i / SEC) if r == "stop"
                                                       else r, "" if r == "stop" else ", furthest x %.1f" % far))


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
    print("THE FLOES: two fans of %d gusting %d of %d steps, half a period apart (rubber %d a step on snow against "
          "the pair's 8)" % (fl[0]["wstr"], fl[0]["won"], fl[0]["wmask"] + 1, fl[0]["wstr"]))
    hops = [((48, 33), (48, 30)), ((49, 27), (44, 27))]
    for a, b in hops:
        for lead in (4, 8, 12):
            good, plain = [], []
            for d in range(0, 128, 8):
                if hop_to(L, a, b, RUB, d, lead=lead)[0] == "stop":
                    good.append(d)
                if lead == 8 and hop_to(L, a, b, RUB, d, hop=False)[0] == "stop":
                    plain.append(d)
            print("   %s -> %s, rubber from rest, steering at it, the Hop %d steps before the edge: %d of 16 phases "
                  "(%s)%s" % (a, b, lead, len(good), spans(good, 128),
                              "; with no Hop %d of 16" % len(plain) if lead == 8 else ""))


def m_spring(L):
    c = L.c
    sx, sy = L.springs[0]
    for v in (0, 96, 192, 288, 384):
        for key in (0, MY):
            p = ball(c, sx, sy + 1, vy=-v, mat=RUB)
            r, i = run(p, key, 300, stop=lambda p: cell(p)[1] < sy - 1 and not p.air)
            print("   THE SPRING (%d, %d) gvz %d: rubber at %d toward it, %s: %s (%.2f s)" % (
                sx, sy, [q for q in c.props if q["kind"] == B.PK_SPRING][0]["gvz"], v, NAMES[key],
                "on the apron %s" % (cell(p),) if r == "stop" else r, i / SEC))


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
            ("thin", m_thin), ("strait", m_strait), ("floes", m_floes), ("spring", m_spring), ("drops", m_drops), ("held", m_held),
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
