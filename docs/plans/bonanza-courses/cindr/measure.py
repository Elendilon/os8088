#!/usr/bin/env python3
"""MOUNT CINDER: the MEASURED numbers of ../CINDR.md section 3, on the tool's model (tools/bbcourse.py's Physics;
never an emulator).  Host-only; nothing in `make` runs it.

    python3 measure.py [COURSE.bbc] [--only SECTION,...]
        sections: demo geysers lava stones thermal slow rim causeway eruption drops held soft

Every place it names is read off the sketch (the sketch is the source) or the compiled course.  "The pair" is
two arrows held together, which move the ball along a tile axis; "a phase" is the step of the 128-step cycle
the geysers and the rim's gust read (a play starts at 0).  `held` (every arrow from rest on every tile) and
`soft` (a finish from every tile at rest) are lode/measure.py's, with the ball a player has on each tile.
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

sys.path.insert(0, HERE)
import sketch as S                                      # noqa: E402  (the layout's names)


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


def zu(p):
    return p.gz / 2048.0                                # units (8 px; gz is 1/256 px)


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


def spans(ds, per=128):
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


def steer(dx, dy):
    """the keys a player holds to go (dx, dy) on the world axes"""
    if abs(dx) > 2 * abs(dy):
        return PX if dx > 0 else MX
    if abs(dy) > 2 * abs(dx):
        return PY if dy > 0 else MY
    return {(1, 1): K_D, (-1, -1): K_U, (1, -1): K_R, (-1, 1): K_L}[(1 if dx > 0 else -1, 1 if dy > 0 else -1)]


class Course:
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
        self.zof = {k[:2]: t.z0 for k, t in rm.items() if t.kind in (B.KIND_FLOOR, B.KIND_GOAL)}
        self.lava = {(x, y) for x in range(S.LAVA[0], S.LAVA[2]) for y in range(S.LAVA[1], S.LAVA[3])} - S.STONES

    def z(self, k):
        """a tile's floor height in units (None: no floor)"""
        return self.zof[k] / 2.0 if k in self.zof else None

    def mat_at(self, k):
        """the ball a player has on tile k (the last pad before it); a list where two can"""
        x, y = k
        z = self.z(k)
        if z is None:
            return [RUB]
        if z >= S.Z4 - 0.01 or (S.ZL - 0.01 <= z < S.Z4 and x < 27):          # the rim and the crater
            return [RUB]
        if abs(z - S.Z3) < 0.6:                                               # terrace 3: either ball of the climb
            return [GLA, RUB]
        if abs(z - S.Z2) < 0.6:                                               # terrace 2
            if x >= 29 and y <= 25:
                return [RUB, STE]                                             # the bank and the flow
            if y >= 29 and x <= 24:
                return [GLA, RUB]                                             # the glass pad's side
            return [RUB]
        return [RUB]


def onfloor(L, k, z=None):
    def f(p):
        if p.air or cell(p) != k:
            return False
        return z is None or abs(zu(p) - z) < 0.6
    return f


def m_demo(L):
    """the route demo the compile writes (the route's keys), replayed: its time and each ball change"""
    log = B.route_demo(L.c, 0)
    _K, mat, kt, fl = B.decode_log_t(log)
    p = B.Physics(L.c, play=True, mat=mat)
    marks, last = [], mat
    for i, (k, t) in enumerate(kt):
        p.step(k, t)
        if p.mat != last:
            marks.append("%.1f s %s at %s" % (i / SEC, MN[p.mat], cell(p)))
            last = p.mat
    print("THE ROUTE DEMO: %d steps (%.2f s), complete %d, falls %d, flags %d; the balls: %s" % (
        len(kt), len(kt) / SEC, fl & 1, p.nfall, p.nckpt, "; ".join(marks)))


def m_geysers(L):
    """the right band's three rows: rubber from rest below the first row, the pair -y held, from each phase"""
    rows = S.GEYSER_ROWS
    y0 = rows[0] + 1
    top = rows[-1] - 1
    for lead in (0, 1):
        got = []
        for d in range(0, 128, 4):
            p = ball(L.c, 33, y0 + lead, n=d)
            r, i = run(p, MY, 400, stop=lambda p: cell(p)[1] <= top - 1 and not p.air)
            if r == "stop":
                got.append(d)
        print("THE GEYSERS (rows %s, up %d of %d steps, each row %d steps after the one below): rubber from rest at "
              "(33, %d), the pair -y, from each phase: through %d of 32 (%s)" % (
                  ",".join(map(str, rows)), S.GEYSER_ON, S.GEYSER_P, S.GEYSER_LAG, y0 + lead, len(got), spans(got)))
    # a ball that waits on the plain rows between
    got = []
    for d in range(0, 128, 4):
        p = ball(L.c, 33, y0, n=d)
        st = {"ph": 0}

        def keys(p, i, st=st):
            y = at(p)[1]
            n = p.nstep
            # go when the next row ahead is down and will stay down for 20 steps
            ahead = [r for r in rows if r < y - 0.4]
            if not ahead:
                return MY
            r = ahead[0]
            k = rows.index(r)
            seed = (S.GEYSER_S0 - S.GEYSER_LAG * k) % 128
            ok = all(((n + j + seed) & 127) >= S.GEYSER_ON for j in range(4, 26))
            return MY if ok else (PY if p.gvy < -40 else 0)
        r, i = run(p, keys, 900, stop=lambda p: cell(p)[1] <= top - 1 and not p.air)
        if r == "stop":
            got.append((d, round(i / SEC, 1)))
    print("   a player who waits on the plain rows between and goes when the next row is down: through from %d of "
          "32 phases (%s)" % (len(got), " ".join("%d:%.1fs" % g for g in got[:8])))


def m_lava(L):
    """each ball walking the flow: from rest on the bank, the pair +y"""
    x0 = 30
    for mat in (STE, RUB, GLA):
        rows = []
        for x in range(S.LAVA[0], S.LAVA[2]):
            p = ball(L.c, x, S.LAVA[1] - 1, mat=mat)
            r, i = run(p, PY, 600, stop=lambda p: cell(p)[1] >= S.LAVA[3] and not p.air)
            rows.append("x %d %s%s" % (x, "across in %.2f s" % (i / SEC) if r == "stop" else r,
                                       "" if p.mat == mat else " (as %s: the bank's pad)" % MN[p.mat]))
        print("THE LAVA FLOW, %-6s from rest on the bank, the pair +y: %s" % (MN[mat], "; ".join(rows)))
    # steel at the foot: where it ends up after the ash and the pads
    p = ball(L.c, x0, S.LAVA[1] - 1, mat=STE)
    r, i = run(p, PY, 300, stop=lambda p: p.mat != STE)
    run(p, 0, 200)
    print("   steel down the middle at full pace, then hands off: a %s ball at rest at %s, z %.1f" % (
        MN[p.mat], cell(p), zu(p)))


def m_stones(L):
    """rubber across the stones: from rest on the bank, the pair +y, a Hop when the ball is `lead` steps from
    the lava's next row; one Hop a stone"""
    stones = sorted(S.STONES, key=lambda k: k[1])
    for lead in (2, 4, 6, 8, 10):
        for start in (S.LAVA[1] - 1, S.LAVA[1] - 2):
            p = ball(L.c, 30, start)
            st = {"n": 0}

            def keys(p, i, st=st):
                if p.air:
                    return PY
                x, y = at(p)
                ahead = int(y + p.gvy * lead / 4096.0)
                if (30, ahead) in L.lava and (30, int(y)) not in L.lava:
                    st["n"] += 1
                    return PY | K_HOP
                return PY
            r, i = run(p, keys, 600, stop=lambda p: cell(p)[1] >= S.LAVA[3] and not p.air)
            print("THE STONES, rubber from rest at (30, %d), the pair +y, Hop %d steps before the lava: %s%s" % (
                start, lead, "across in %.2f s" % (i / SEC) if r == "stop" else r, " (%d Hops)" % st["n"]))
    # each hop alone, from rest on the stone before
    rows = sorted(y for (x, y) in L.lava if x == 30)
    for a, b in [((30, r - 1), (30, r + 1)) for r in rows]:
        ok = []
        for h in range(0, 40, 2):
            p = ball(L.c, *a)
            r, i = run(p, lambda p, i, h=h: PY | (K_HOP if i == h else 0), 200,
                       stop=lambda p, b=b: cell(p)[1] >= b[1] and not p.air)
            if r == "stop" and cell(p)[1] == b[1]:
                ok.append(h)
        print("   from rest on %s to %s: the Hop pressed at step %s of the push lands on it" % (a, b, spans(ok, 999)
                                                                                         if ok else "NONE"))


def m_thermal(L):
    ups = sorted([q for q in L.blowers if q["wdir"] == B.WD_UP], key=lambda q: -q["at"][1])
    for name, q, frm, toward, zt, tgt in (
            ("THE FIRST THERMAL", ups[0], (23, 29), MY, S.Z3, lambda k: k[0] >= 21 and k[1] >= 26),
            ("THE SECOND THERMAL", ups[1], (27, 25), MX, S.Z4, lambda k: k[1] >= 22)):
        bx, by = q["at"]
        x0, y0, x1, y1 = q["wreg"]
        inreg = lambda p: x0 <= cell(p)[0] <= x1 and y0 <= cell(p)[1] <= y1
        print("%s (%d, %d): strength %d (glass %d a step against gravity's %d, rubber %d, steel %d), its top %.1f "
              "units over its floor; the landing %.0f units over it" % (
                  name, bx, by, q["wstr"], B.wind_push(GLA, q["wstr"]), B.G, B.wind_push(RUB, q["wstr"]),
                  B.wind_push(STE, q["wstr"]), (q["wtop"] - L.zof[(bx, by)] * 4) / 8.0, zt - L.z((bx, by))))
        dx, dy = bx - frm[0], by - frm[1]
        onto = steer(dx, dy)
        for mat in (GLA, RUB, STE):
            ok, n, hz = 0, 0, 0
            for v in (0, 96, 192, 288):
                for hop in (None, 2, 6, 10, 14, 20):
                    for late in (6, 12, 20, 30, 45):
                        p = ball(L.c, *frm, vx=dx * v, vy=dy * v, mat=mat)
                        top = [0.0]

                        def keys(p, i, hop=hop, late=late):
                            k = onto if i < late else toward
                            return k | (K_HOP if hop is not None and i == hop else 0)

                        def stop(p, top=top):
                            if inreg(p):
                                top[0] = max(top[0], zu(p))
                            return not p.air and tgt(cell(p)) and abs(zu(p) - zt) < 0.3
                        r, i = run(p, keys, 500, stop=stop)
                        ok += r == "stop" and p.mat == mat
                        n += 1
                        hz = max(hz, top[0])
            print("   %-6s rolled on from %s at 0 - 288, Hop at none or 5 times, steered for the landing after 6 - 45 "
                  "steps: lands up there %d of %d; highest over the updraft %.1f units (the landing is %g)" % (
                      MN[mat], frm, ok, n, hz, zt))
        for late in (5, 10, 15, 20, 30, 50, 80):
            p = ball(L.c, *frm, mat=GLA)
            r, i = run(p, lambda p, i, late=late: onto if i < late else toward, 600,
                       stop=lambda p, tgt=tgt, zt=zt: not p.air and tgt(cell(p)) and abs(zu(p) - zt) < 0.3)
            print("   glass from rest at %s, %s held, then %s from step %d: %s" % (
                frm, NAMES[onto], NAMES[toward], late, "up in %.2f s" % (i / SEC) if r == "stop" else
                "%s at %s" % (r, cell(p))))


def m_slow(L):
    """the slow way as rubber: the switchback's first stair, the cracked ledge rolled, the glass pad at its end"""
    log = os.path.join(ROOT, "build", "cz", "br_SLOW.BIN")
    if os.path.exists(log):                     # the SLOW branch's recorded run (ap: autopilot_run(branch="SLOW"))
        _k, mat, kt, _f = B.decode_log_t(open(log, "rb").read())
        p = B.Physics(L.c, play=True, mat=mat)
        t_pad = t_gla = None
        for i, (k, t) in enumerate(kt):
            p.step(k, t)
            if t_pad is None and cell(p) == (S.X(-2), S.Y(7)):
                t_pad = i
            if t_pad is not None and t_gla is None and p.mat == GLA and cell(p)[1] == 28:
                t_gla = i
        print("THE SLOW WAY (the SLOW branch's run): the rubber pad at step %s, glass at the ledge's end %s s later; "
              "%s, %d falls" % (t_pad, "%.1f" % ((t_gla - t_pad) / SEC) if t_gla and t_pad else "never",
                                "in the cup at %.1f s" % (p.nstep / SEC) if p.goal else "NOT in the cup", p.nfall))
    for mat in (RUB, STE):                       # the ledge rolled: from rest at its west end, the pair +x held
        for y in (27, 28):
            p = ball(L.c, 16, y, mat=mat)
            r, i = run(p, PX, 400, stop=lambda p: cell(p)[0] >= 21 and not p.air)
            print("   %-6s from rest at (16, %d), the pair +x held over the cracks: %s" % (
                MN[mat], y, "past them in %.1f s" % (i / SEC) if r == "stop" else "%s at %s" % (r, cell(p))))
    for mat in (RUB, STE, GLA):
        fell = 0
        cr = [(x, y) for x in range(17, 21) for y in (27, 28)]
        for k in cr:
            fell += run(ball(L.c, *k, mat=mat), 0, 120)[0] == "FELL"
        print("   %-6s at rest on each of the %d cracks, nothing pressed: %d fall" % (MN[mat], len(cr), fell))


def m_rim(L):
    q = [q for q in L.blowers if q["wdir"] == 3][0]
    print("THE RIM's gust (%d, %d): strength %d blowing -y toward the lava %d of every %d steps (rubber %d a step, "
          "glass %d, steel %d)" % (q["at"][0], q["at"][1], q["wstr"], q["won"], q["wmask"] + 1, q["wstr"],
                                   B.wind_push(GLA, q["wstr"]), B.wind_push(STE, q["wstr"])))
    fx, fy = 24, 26
    for mat in (RUB, GLA, STE):
        for key, kn in ((MX, "the pair -x"), (K_L, "L (the pair -x and +y)"), (0, "hands off")):
            got = []
            for d in range(0, 128, 8):
                p = ball(L.c, fx, fy, mat=mat, n=d)
                r, i = run(p, key, 500, stop=lambda p: cell(p)[0] <= 19 and not p.air)
                if r == "stop":
                    got.append(d)
            print("   %-6s from rest on flag 3 (%d, %d), %-22s: along the front to x 19 from %d of 16 phases (%s)" % (
                MN[mat], fx, fy, kn, len(got), spans(got)))
    # waiting it out: hands off at rest on the windy front, beside the lava (x 22, 23) and on the causeway's
    # column (x 21: the gust blows the ball down the causeway into the throat)
    for x in (21, 22, 23):
        out = []
        for d in (0, 32, 64, 96):
            p = ball(L.c, x, 26, n=d)
            r, i = run(p, 0, 128, stop=lambda p: p.tube)
            out.append("FELL in %.2f s" % (i / SEC) if r == "FELL" else "into the throat in %.2f s" % (i / SEC)
                       if r == "stop" else "at %s" % (cell(p),))
        print("   rubber at rest on (%d, 26), hands off for 2.3 s, from phases 0/32/64/96: %s" % (x, "; ".join(out)))


def m_causeway(L):
    """down the causeway from its head on the windy rim: each key held, from rest; and rolling in off the rim"""
    for key in (MY, K_U, K_L, 0):
        p = ball(L.c, S.CWX, 25)
        r, i = run(p, key, 400, stop=lambda p: p.tube)
        print("THE CAUSEWAY, rubber from rest on its head (%d, 25), %s held: %s (%.2f s)" % (
            S.CWX, NAMES[key], "in the throat" if r == "stop" else r if r != "end" else "at %s" % (cell(p),),
            i / SEC))
    # off the rim: a player steering (each step the key whose push best points at the line: a lone key pushes
    # diagonally, a pair along an axis) along the rim's middle, leaning into the gust, then down the causeway
    KV = {K_R: (1, -1), K_D: (1, 1), K_L: (-1, 1), K_U: (-1, -1), PX: (1.4, 0), MX: (-1.4, 0), PY: (0, 1.4),
          MY: (0, -1.4)}

    def steer_to(p, tx, ty, gain=10):
        x, y = p.gx / 4096.0, p.gy / 4096.0
        ax = (tx - x) - p.gvx * gain / 4096.0
        ay = (ty - y) - p.gvy * gain / 4096.0
        return max(KV, key=lambda k: KV[k][0] * ax + KV[k][1] * ay)
    for gain in (8, 12, 16):
        ok = []
        for d in range(0, 128, 8):
            p = ball(L.c, 24, 26, n=d)
            st = {"turn": False}

            def keys(p, i, st=st, gain=gain):
                if abs(p.gx / 4096.0 - (S.CWX + 0.5)) < 0.15 and abs(p.gvx) < 40:
                    st["turn"] = True
                if st["turn"]:
                    return steer_to(p, S.CWX + 0.5, 21.0, gain)
                return steer_to(p, S.CWX + 0.5, 26.5, gain)
            r, i = run(p, keys, 600, stop=lambda p: p.tube)
            ok.append((r == "stop", i))
        print("   rubber from rest on the rim's (24, 26), steered (damping %d) along the rim, then down the causeway: "
              "into the throat at %d of 16 gust phases (%s s)" % (gain, sum(o for o, i in ok),
                                                              "/".join("%.1f" % (i / SEC) for o, i in ok if o)))


def m_eruption(L):
    """the throat's teleport and the vent's launch: where the ball comes down, for each key held in the air"""
    for mat in (RUB, GLA, STE):
        for key in (0, PX, MX, PY, MY, K_D, K_U):
            p = ball(L.c, S.CWX, 24, vy=-256, mat=mat)
            air, lvz, land = 0, 0, None
            r = "end"
            for i in range(600):
                was, vz = p.air, p.gvz
                nf = p.nfall
                p.step(key if p.air or p.tube else MY)
                if p.nfall != nf:
                    r = "FELL"
                    break
                if p.air:
                    air += 1
                if was and not p.air and not p.tube and air > 20:
                    lvz, land = -vz, cell(p)
                    r = "landed"
                    break
                if p.goal:
                    r = "GOAL"
                    break
            print("THE ERUPTION, %-6s %-5s held in the air: %s%s" % (
                MN[mat], NAMES[key], r, " on %s at lvz %d (%.2f s in the air)%s" % (
                    land, lvz, air / SEC, ", now %s" % MN[p.mat] if p.mat != mat else "") if land else ""))


def m_drops(L):
    c = L.c
    out = collections.defaultdict(list)
    for k in L.stand:
        for mat in L.mat_at(k):
            if mat not in (GLA, STE):
                continue
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                nb = (k[0] + dx, k[1] + dy)
                if nb in L.zof:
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
        print("DROPS as %s: %d launches come down on a lower floor" % (mn, len(rows)))
        for k, l, dz, v, same in rows[:30]:
            print("   %s -> %s, %.1f units down at %d: %s" % (k, l, dz, v, "intact" if same else "BROKE/changed"))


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
        print("   %d of the 8 end in a fall from %d: %s" % (n, len(by[n]), " ".join(by[n][:40])))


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


SECTIONS = [("demo", m_demo), ("geysers", m_geysers), ("lava", m_lava), ("stones", m_stones),
            ("thermal", m_thermal), ("slow", m_slow), ("rim", m_rim), ("causeway", m_causeway),
            ("eruption", m_eruption), ("drops", m_drops), ("held", m_held), ("soft", m_soft)]


def main():
    a = sys.argv[1:]
    only = None
    if "--only" in a:
        i = a.index("--only")
        only = a[i + 1].split(",")
        del a[i:i + 2]
    path = a[0] if a else os.path.join(ROOT, "apps", "bonanza", "courses", "cindr.bbc")
    L = Course(path)
    for name, fn in SECTIONS:
        if only is None or name in only:
            fn(L)
            sys.stdout.flush()


if __name__ == "__main__":
    main()
