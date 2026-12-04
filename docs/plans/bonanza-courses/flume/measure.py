#!/usr/bin/env python3
"""THUNDER FLUME: the MEASURED numbers of ../FLUME.md section 3, on the tool's model (tools/bbcourse.py's Physics;
never an emulator).  Host-only; nothing in `make` runs it.

    python3 measure.py [COURSE.bbc] [--only SECTION,...]
        sections: flume trestle exit whirl sluices jam held soft size
    python3 measure.py [COURSE.bbc] --vis LOG ...     the visibility audit on recorded runs (NOTE-1526)

Every place it names is read off the sketch's own names (sketch.py is the source), so it follows the layout.
"The pair" is two arrows held together, which move the ball along a tile axis; DOWN alone moves it down the
SCREEN (+x +y).  `held` (every arrow from rest on every tile) and `soft` (a finish from every tile at rest) are
lode/measure.py's, as candy/measure.py took them.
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

_argv, sys.argv = sys.argv, [sys.argv[0]]
sys.path.insert(0, HERE)
import sketch as S                                      # noqa: E402  (the layout's names)
sys.argv = _argv


def ball(c, wx, wy, vx=0, vy=0, fx=None, fy=None):
    p = B.Physics(c, play=True)
    p.poke(int(wx), int(wy), vx, vy)
    p.gx = int((fx if fx is not None else wx + .5) * 4096)
    p.gy = int((fy if fy is not None else wy + .5) * 4096)
    return p


def cell(p):
    return (p.gx >> 12, p.gy >> 12)


def at(p):
    return round(p.gx / 4096.0, 2), round(p.gy / 4096.0, 2)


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


def first_landing(p, keys, n=300):
    """the ball's first touch-down after it leaves the ground -> ('FELL' | (x, y), the step, take-off (vx, vy))"""
    nf, was, off = p.nfall, False, None
    for i in range(n):
        p.step(keys(p, i) if callable(keys) else keys)
        if p.nfall != nf:
            return "FELL", i, off
        if p.air and not was:
            was, off = True, (p.gvx, p.gvy)
        if was and not p.air:
            return at(p), i, off
    return "none", n, off


class Course:
    def __init__(self, path):
        self.path = path
        self.c = c = B.compile_course(open(path).read(), fname=path, occluders=False)
        self.rm = rm = B.rec_map(c.tiles)
        clocks = {tuple(q["at"]) for q in c.props if q["kind"] == B.PK_CLOCK}
        self.stand = sorted({k[:2] for k, t in rm.items() if t.kind in (B.KIND_FLOOR, B.KIND_GOAL)} - clocks)


def m_flume(L):
    """the flume's corners: a ball in each leg at a speed along it, the NEXT leg's pair held, hands off, or DOWN:
    whether it comes round (on the next leg's far half) or leaves over the lip"""
    FW = S.FW
    for i in range(1, len(FW) - 1):
        (x0, y0, _a), (x1, y1, _b), (x2, y2, _c) = FW[i - 1], FW[i], FW[i + 1]
        dx, dy = (x1 > x0) - (x1 < x0), (y1 > y0) - (y1 < y0)
        nx, ny = (x2 > x1) - (x2 < x1), (y2 > y1) - (y2 < y1)
        nxt = B.PLAN_W2K[(nx, ny)]
        res = []
        for v in (192, 256, 320, 384):
            for kn, k in (("next pair", nxt), ("hands off", 0), ("DOWN", K_D)):
                sx, sy = x1 - 2 * dx - (0.5 if dy else 0) * 0, y1 - 2 * dy
                fx, fy = (sx, y0) if dx else (x0, sy)
                p = ball(L.c, int(fx), int(fy), vx=v * dx, vy=v * dy, fx=fx, fy=fy)
                r, j = run(p, k, 250, stop=lambda p: (p.gx / 4096.0 - x1) * nx + (p.gy / 4096.0 - y1) * ny >= 2)
                res.append("%d %s: %s" % (v, kn, "round %.2f s" % (j / SEC) if r == "stop" else r))
        print("THE FLUME, corner %d at %s: %s" % (i, (x1, y1), "; ".join(res)))


def m_trestle(L):
    """the broken trestle: the ball on the rapids' diagonal BACK tiles before the corner, moving down the screen at
    V on each axis; DOWN held, hands off, or braking (UP): where it first comes down, against the far side
    (the landing's main square from (LX0, LY0), its arms GAP tiles out from the deck's edges)"""
    print("THE TRESTLE: gap %d tiles each axis, the far side %d units lower (deck z %g, far side z %g); the far "
          "side's square from %s" % (S.GAP, S.DROP, S.ZR, S.ZL, (S.LX0, S.LY0)))
    for back in (1.5, 2.5):
        for kn, k in (("DOWN held", K_D), ("hands off", 0), ("braking (UP)", K_U)):
            row = []
            for v in (384, 320, 288, 256, 224, 192, 160, 128):
                p = ball(L.c, S.RX1 - 3, S.RY1 - 3, v, v, fx=S.RX1 - back, fy=S.RY1 - back)
                land, _i, off = first_landing(p, k)
                row.append("%d %s" % (v, "FELL" if land == "FELL" else "%.1f,%.1f" % land if land != "none"
                                       else "stopped"))
            print("   from %.1f tiles back, %s: %s" % (back, kn, "; ".join(row)))
    print("   ...a HOP (Space) at the edge as well, DOWN held, the Hop pressed LEAD tiles before the corner:")
    for lead in (0.2, 0.5, 0.8):
        row = []
        for v in (256, 192, 160, 128, 96):
            p = ball(L.c, S.RX1 - 3, S.RY1 - 3, v, v, fx=S.RX1 - 2.5, fy=S.RY1 - 2.5)
            st = {"h": False}

            def k(p, i):
                if not st["h"] and not p.air and (p.gx + p.gy) / 4096.0 >= S.RX1 + S.RY1 - 2 * lead:
                    st["h"] = True
                    return K_D | K_HOP
                return K_D
            land, _i, _off = first_landing(p, k)
            row.append("%d %s" % (v, "FELL" if land == "FELL" else "%.1f,%.1f" % land))
        print("      lead %.1f: %s" % (lead, "; ".join(row)))
    print("   ...out of the flume's last taper moving +y at VY, DOWN held all the way (the boost pads, the "
          "boulders):")
    for x0 in (S.RX0 + 1.5, S.RX0 + 2.0, S.RX0 + 2.5):
        row = []
        for vy in (384, 320, 256, 192, 128):
            for kn, k in (("D", K_D), ("-", 0)):
                p = ball(L.c, x0, S.RY0, 0, vy, fx=x0, fy=S.RY0 + .3)
                land, _i, off = first_landing(p, k, 400)
                row.append("%d%s %s" % (vy, kn, "FELL" if land == "FELL" else "stopped" if land == "none"
                                        else "%.1f,%.1f" % land))
        print("      from x %.1f: %s" % (x0, "; ".join(row)))


def m_whirl(L):
    """the whirlpool and the waterfall: a ball into the bowl from its rim (slow, fast, from the far side), hands
    off: how long to the hole, where the waterfall puts it down (the pool's NW corner (QX, QY)), and when"""
    for (x, y, vx, vy, nm) in ((S.PX + 2, S.PY - 2, 0, 0, "dropped on the rim"),
                               (S.PX + 2, S.PY - 2, -200, 100, "in off the terrace at 200"),
                               (S.PX + 3, S.PY - 2, -384, 0, "in at 384"),
                               (S.PX - 3, S.PY + 1, 150, 0, "from the far side")):
        p = ball(L.c, x, y, vx, vy)
        nf, t_in, out = p.nfall, None, None
        for i in range(700):
            p.step(0)
            if p.nfall != nf:
                out = "FELL at %.2f s" % (i / SEC)
                break
            if t_in is None and cell(p)[1] >= S.WOUT[1]:
                t_in = i
            if t_in is not None and not p.air and cell(p)[1] >= S.QY and p.gz >> 8 <= S.ZW * 8 + 4:
                out = "out of the mouth at %.2f s, down in the pool at %s at %.2f s" % (t_in / SEC, at(p), i / SEC)
                break
        print("THE WHIRLPOOL, %s: %s" % (nm, out or "still at %s z %d after 700 steps" % (at(p), p.gz >> 8)))


def spans(ds, per):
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


def m_sluices(L):
    """the sluices: from the flag's lane at each phase, the -x pair held: through both, or into the canyon
    (KEEP's `phases`); the sluices run WEST, back under the rapids"""
    q = [x for x in L.c.props if x["kind"] == B.PK_BRIDGE] if hasattr(B, "PK_BRIDGE") else []
    print("THE SLUICES: %d timed bridges, period 128 steps (%.2f s), down %d (%.2f s); seeded 96 and %d" % (
        len(q) or 2, 128 / SEC, S.BON, S.BON / SEC, S.BSEED2))
    ok = []
    for ph in range(0, 128, 8):
        p = ball(L.c, S.AX1 - 1, S.SY, 0, 0)
        p.nstep = ph
        r, i = run(p, MX, 600, stop=lambda p: cell(p)[0] < S.TX1)
        ok.append("%d:%s" % (ph, "%.1fs" % (i / SEC) if r == "stop" else r))
    print("   from (%d, %d) at rest at phase N, the -x pair held, to the terrace: %s" % (S.AX1 - 1, S.SY, " ".join(ok)))


def m_jam(L):
    """the log jam: the pop-up logs' up steps, and the +x pair from the basin's lane (flag 3) at each phase"""
    q = [x for x in L.c.props if x["kind"] == B.SP_KP]
    seen = set()
    for x in q:
        per, on, seed = x["smask"] + 1, x["on"], x["sseed"]
        if seed in seen:
            continue
        seen.add(seed)
        up = [n for n in range(per) if ((n + seed) & (per - 1)) < on]
        print("THE LOG JAM: the logs on column %d up %s of %d" % (x["at"][0], spans(up, per), per))
    ok = []
    for ph in range(0, 128, 8):
        p = ball(L.c, S.QX + 4, S.QY, 0, 0)
        p.nstep = ph
        r, i = run(p, PX, 600, stop=lambda p: p.goal or cell(p)[0] >= S.DX0)
        ok.append("%d:%s" % (ph, "%.1fs" % (i / SEC) if r == "stop" else r))
    print("   from the flag at phase N, the +x pair held, onto the dock: %s" % " ".join(ok))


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


def m_size(L):
    """the binding size (SPEC.md 141.30.4.1, NOTE-1526): ONE part's 8-byte identity form plus the song's stored
    bytes, against 65,024; the FULL compile (occluders and all), then the song attached as the build attaches it
    (SPEC.md 141.50.3) for the shipped part and its LZ4"""
    c = B.compile_course(open(L.path).read(), fname=os.path.basename(L.path))
    forms = {r: B.one_part_len(c.model, r) for r in (4, 8)}
    nrec, nmask, nblk = len(c.model["recs"]), len(c.masks), len(c.blocks)
    song = B._music()[1][B.course_song(c)]
    B.attach_song(c, song)
    bind = forms[8] + len(song)
    print("SIZE: %d blocks, %d occluder masks of 256 (%d left), %d records; ONE part's 4-byte form %d, its 8-byte "
          "identity form %d" % (nblk, nmask, 256 - nmask, nrec, forms[4], forms[8]))
    print("   the song %s: %d bytes; THE BINDING SIZE %d + %d = %d of 65,024, %d to spare" % (
        c.src.music[0] if isinstance(c.src.music, tuple) else c.src.music, len(song), forms[8], len(song), bind, 65024 - bind, ))
    print("   with the song: the part %d bytes in RAM, LZ4 %d" % (len(c.cga), B.packed_len(c.stored, "lz4")))


def m_vis(path, logs):
    """the visibility audit on recorded runs (NOTE-1526: btop/art.py's call)"""
    c = B.compile_course(path)
    for lg in logs:
        print("VISIBILITY %s: %s" % (os.path.basename(lg), B.visibility(c, demo=open(lg, "rb").read())[0][0]))


SECTIONS = [("flume", m_flume), ("trestle", m_trestle), ("whirl", m_whirl), ("sluices", m_sluices),
            ("jam", m_jam), ("held", m_held), ("soft", m_soft), ("size", m_size)]


def main():
    a = sys.argv[1:]
    only = None
    if "--only" in a:
        i = a.index("--only")
        only = a[i + 1].split(",")
        del a[i:i + 2]
    path = os.path.join(ROOT, "apps", "bonanza", "courses", "flume.bbc")
    if a and a[0].endswith(".bbc"):
        path = a.pop(0)
    if "--vis" in a:
        return m_vis(path, a[a.index("--vis") + 1:])
    L = Course(path)
    for name, fn in SECTIONS:
        if (only is None and name != "size") or (only and name in only):
            fn(L)


if __name__ == "__main__":
    main()
