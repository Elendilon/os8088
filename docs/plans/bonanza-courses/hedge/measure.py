#!/usr/bin/env python3
"""HEDGEHOP GARDENS: the MEASURED numbers of ../HEDGE.md section 3, on the tool's model (tools/bbcourse.py's
Physics; never an emulator).  Host-only; nothing in `make` runs it.

    python3 measure.py [COURSE.bbc] [--only SECTION,...]
        sections: ladder top tall stones haha steps sundial thorns start held soft exits
    python3 measure.py [COURSE.bbc] --gold DIR
        DIR/BZDHEDGE-GOLD.BIN: the GOLD line's run (the branch, the tool's search) as a demo log, for
        `bbcourse.py --guide --log`

`ladder` and `top` build a LAB (a strip of lawn and one hedge across it) from text, so the Hop ladder is read
on the model alone; every other section reads the course file and sketch.py's names for its places.  RUBBER
throughout.  "The pair" is two arrows held together, which move the ball along a tile axis.  A Hop is pressed
on one step ("tap"), pressed and HELD (its boost: rubber's "and again" fires when the press is held through the
landing, SPEC.md 141.17.16.4), or tapped twice.  A step is 1/54.6 s (18.3 ms).
"""
import collections
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, "..", "..", "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "tools"))
sys.path.insert(0, HERE)
import bbcourse as B                                    # noqa: E402
import sketch as S                                      # noqa: E402

K_L, K_R, K_U, K_D, H = B.K_L, B.K_R, B.K_U, B.K_D, B.K_HOP
PX, MX, PY, MY = K_R | K_D, K_L | K_U, K_L | K_D, K_R | K_U        # the pairs: +x, -x, +y, -y
NAMES = {0: "none", K_L: "L", K_R: "R", K_U: "U", K_D: "D", PX: "+x", MX: "-x", PY: "+y", MY: "-y"}
ALL8 = [K_L, K_R, K_U, K_D, PX, MX, PY, MY]
SEC = float(B.SEC_STEPS)
MS = 1000.0 / SEC
CH = {n: 1 << i for i, n in enumerate(B.GT_CHANNELS)}
COURSE = os.path.join(ROOT, "apps", "bonanza", "courses", "hedge.bbc")


def ball(c, wx, wy, vx=0, vy=0, ch=0, n=0):
    p = B.Physics(c, play=True)
    if ch and B.GT_KP in p._fk:
        sb = p.fsl[p._fk[B.GT_KP]]
        sb[0] = ch
        for i in range(len(B.GT_CHANNELS)):
            if ch >> i & 1:
                sb[2 + i] = B.GT_AFR - 1
    p.nstep = n
    p._fhook(B.H_RESET, 1)
    p.poke(wx, wy, vx, vy)
    return p


def cell(p):
    return (p.gx >> 12, p.gy >> 12)


def run(p, keys, n, stop=None):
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


def windows(ok, step=1):
    """a sorted list of the press steps that worked, as runs 'a - b' and the total in ms"""
    s = sorted(ok)
    if not s:
        return "none"
    out, a, prev = [], s[0], s[0]
    for d in s[1:] + [None]:
        if d is None or d != prev + step:
            out.append("%d - %d" % (a, prev) if a != prev else "%d" % a)
            a = d
        prev = d
    return "%s (%d ms)" % (", ".join(out), len(s) * step * MS)


# ---- the LAB: a strip of lawn, one hedge across it ---------------------------------------------------------
def lab(h, top="ice", jump=False, thick=1, far=12):
    """a strip 3 wide along x at z 3, a hedge of height h at x 20 (thick tiles), lawn `far` tiles beyond it then
    the goal; the ball starts on x 13 (seven tiles of run-up).  jump: a JUMP pickup on x 15"""
    x1 = 20 + thick
    s = ["course LAB \"lab\"", "width 128", "origin 400", "ball rubber",
         "floor rect 10 10 %d 13 flat 3" % (x1 + far + 2),
         "floor rect 20 10 %d 13 flat %g" % (x1, 3 + h)]
    if top:
        s.append("surface %s rect 20 10 %d 13" % (top, x1))
    if jump:
        s += ["uses pickups", "prop jump 15 11 for 10"]
    s += ["goal rect %d 10 %d 13 flat 3" % (x1 + far, x1 + far + 2), "start 13 11"]
    return B.compile_course("\n".join(s) + "\n", fname="lab.bbc", occluders=False)


def over(c, keys, x0=13, N=400, x1=21):
    """the lab's ball from rest on x0, `keys` held: OVER (on the lawn past the hedge), TOP (came to rest on it),
    BACK, FELL"""
    p = ball(c, x0, 11)
    nf, top = p.nfall, 0
    for i in range(N):
        p.step(keys(i))
        if p.nfall != nf:
            return "FELL"
        if p.goal:
            return "OVER"
        cx = p.gx >> 12
        if 20 <= cx < x1 and not p.air:
            top += 1
        if cx >= x1 + 1 and not p.air:
            return "OVER"
    return "TOP" if 20 <= (p.gx >> 12) < x1 else "BACK"


def m_ladder(_L):
    print("THE HOP LADDER (a lab: 3 tiles wide, the hedge one tile thick, its top ice; rubber from rest seven tiles "
          "before it, the pair held; the press on step i of the run)")
    for h in (0.5, 0.75, 1.0, 1.25, 1.5, 1.75, 2.0, 2.25):
        for jump in (False, True):
            c = lab(h, jump=jump)
            rolled = over(c, lambda s: PX)
            tap = [i for i in range(0, 130) if over(c, lambda s, i=i: PX | (H if s == i else 0)) == "OVER"]
            held = [i for i in range(0, 130) if over(c, lambda s, i=i: PX | (H if s >= i else 0)) == "OVER"]
            two = sum(1 for i in range(0, 130, 2) for j in range(i + 2, i + 40, 2)
                      if over(c, lambda s, i=i, j=j: PX | (H if s in (i, j) else 0)) == "OVER")
            print("   %.2f unit%s%s: rolled %s; a TAP clears from %s; the Hop HELD from %s; two taps %d of %d" % (
                h, "" if h == 1 else "s", " (the JUMP pickup taken)" if jump else "", rolled, windows(tap),
                windows(held), two, sum(1 for i in range(0, 130, 2) for j in range(i + 2, i + 40, 2))))


def m_top(_L):
    print("A BALL THAT LANDS ON A HEDGE (the lab, 3/4 and 1 unit; the Hop held from step i, the arrows let go "
          "5 - 30 steps after the press; where it is 9 s later)")
    for h in (0.75, 1.0):
        for top in ("ice", None):
            c = lab(h, top=top)
            res = collections.Counter()
            for i in range(0, 120, 2):
                for rel in (5, 10, 15, 20, 30):
                    p = ball(c, 13, 11)
                    r, _n = run(p, lambda p, s, i=i, rel=rel: (PX if s < i + rel else 0) | (H if i <= s < i + 60 else 0), 500)
                    cx = p.gx >> 12
                    res["FELL" if r == "FELL" else "GOAL" if r == "GOAL" else "on top" if cx == 20 else
                        "over" if cx > 20 else "back"] += 1
            print("   %.2f, top %s: %s" % (h, top or "lawn", dict(res)))


# ---- the COURSE ---------------------------------------------------------------------------------------------
class Course:
    def __init__(self, path):
        self.path = path
        self.c = c = B.compile_course(open(path).read(), fname=path, occluders=False)
        self.rm = rm = B.rec_map(c.tiles)
        self.start = tuple(c.src.start[0])
        pr = c.props
        self.flags = [tuple(q["at"]) for q in pr if q["kind"] == B.PK_CHECKPOINT]
        self.stand = sorted({k[:2] for k, t in rm.items() if t.kind in (B.KIND_FLOOR, B.KIND_GOAL)}
                            - {tuple(q["at"]) for q in pr if q["kind"] == B.PK_CLOCK})


def m_tall(L):
    c = L.c
    x = S.PUX
    print("THE TALL HEDGE (1.5 units, y 27): from rest on the walk at (x, 29), the pair -y held, the press on step i")
    for xx in (x - 3, x, x + 3):
        for name, keys in (("tap", lambda i: lambda p, s: MY | (H if s == i else 0)),
                           ("held", lambda i: lambda p, s: MY | (H if s >= i else 0))):
            ok = []
            for i in range(0, 60):
                p = ball(c, xx, 29)
                r, _n = run(p, keys(i), 300, stop=lambda p: cell(p)[1] <= 25 and not p.air)
                if r == "stop":
                    ok.append(i)
            print("   (%d, 29)%s, %s: over from %s" % (xx, " (over the JUMP pickup)" if xx == x else "", name, windows(ok)))
    p = ball(c, x, 29)
    r, n = run(p, MY, 300, stop=lambda p: cell(p)[1] <= 25 and not p.air)
    print("   the pair alone from (%d, 29): %s" % (x, "over" if r == "stop" else "%s on %s" % (r, cell(p))))
    # from rest on the far side, running: the walk's whole width
    for x0 in (8, 18):
        ok = []
        for i in range(0, 200, 2):
            p = ball(c, x0, 29)
            def k(p, s, i=i, x0=x0):
                return ((MX if x0 > x else PX) if s < 80 else MY) | (H if s >= i else 0)
            r, _n = run(p, k, 400, stop=lambda p: cell(p)[1] <= 25 and not p.air)
            if r == "stop":
                ok.append(i)
        print("   from (%d, 29) along the walk to the pickup, then -y, the Hop held from step i: over from %s" % (x0, windows(ok, 2)))


def m_stones(L):
    c = L.c
    st = S.STONES
    print("THE STEPPING STONES %s (flush with the water, a tile of water between): from rest on each, the pair "
          "to the next held, the press on step i" % (st,))
    for a, b in zip(st, st[1:]):
        dx, dy = b[0] - a[0], b[1] - a[1]
        key = MX if dx < 0 else PX if dx > 0 else MY if dy < 0 else PY
        res = {}
        for name, mk in (("tap", lambda i: lambda p, s: key | (H if s == i else 0)),
                         ("held", lambda i: lambda p, s: key | (H if s >= i else 0))):
            ok = []
            for i in range(0, 40):
                p = ball(c, *a)
                r, _n = run(p, mk(i), 200, stop=lambda p: cell(p) == b and not p.air)
                if r == "stop":
                    ok.append(i)
            res[name] = windows(ok)
        p = ball(c, *a)
        r, n = run(p, key, 400, stop=lambda p: cell(p) == b and not p.air)
        print("   %s -> %s: tap %s; held %s; no Hop: %s" % (a, b, res["tap"], res["held"],
                                                         "on it" if r == "stop" else "in the water at %s" % (cell(p),)))
    # the jetty: rolling from the lower garden
    ok = []
    for i in range(0, 80):
        p = ball(c, 20, S.AY)
        r, _n = run(p, lambda p, s, i=i: MX | (H if s >= i else 0), 300, stop=lambda p: cell(p) == st[0] and not p.air)
        if r == "stop":
            ok.append(i)
    print("   from rest on the jetty (20, %d), the pair -x and the Hop held from step i: onto the first stone from %s" % (S.AY, windows(ok)))
    # swimming
    p = ball(c, 20, S.AY)
    r, n = run(p, MX, 1200, stop=lambda p: cell(p)[0] <= 11)
    print("   SWIM: from rest on the jetty (20, %d), the pair -x held: %s after %.1f s at %s" % (S.AY, r, n / SEC, cell(p)))
    p = ball(c, 18, 33)
    r, n = run(p, MY, 1200, stop=lambda p: cell(p)[1] <= 29)
    print("   SWIM: from rest in the water (18, 33), the pair -y held: %s after %.1f s at %s" % (r, n / SEC, cell(p)))


def m_haha(L):
    c = L.c
    print("THE HA-HA (a 2-tile ditch, the far lawn 1/2 unit lower): from rest on the lawn at (x, y0), the pair -y "
          "held, the press on step i")
    for x0 in (9, 13, 16):
        for y0 in (20, 22):
            if (x0, y0) not in L.stand:
                continue
            for name, mk in (("tap", lambda i: lambda p, s: MY | (H if s == i else 0)),
                             ("held", lambda i: lambda p, s: MY | (H if s >= i else 0))):
                ok, fell = [], 0
                for i in range(0, 80):
                    p = ball(c, x0, y0)
                    r, _n = run(p, mk(i), 300, stop=lambda p: cell(p)[1] <= 16 and not p.air)
                    ok += [i] if r == "stop" else []
                    fell += r == "FELL"
                print("   (%d, %d) %s: across from %s; %d of 80 fell" % (x0, y0, name, windows(ok), fell))
    p = ball(c, 7, 20)
    r, n = run(p, MY, 400, stop=lambda p: cell(p)[1] <= 15 and not p.air)
    print("   the bridge: from rest on (7, 20) the pair -y held: %s in %.1f s" % ("across" if r == "stop" else r, n / SEC))


def m_steps(L):
    c = L.c
    ring = CH["ring"]
    print("THE GAZEBO'S STEPS (half a unit each, the gate on the first): from rest on (13, 15), the pair -y held "
          "until the ball is on the gazebo's floor, then let go")
    for ch in (0, ring):
        p = ball(c, 13, 15, ch=ch)
        r, n = run(p, MY, 400, stop=lambda p: cell(p)[1] <= S.GZ0 + 4 and not p.air)
        print("   %s: %s at %s after %.2f s" % ("with the key" if ch else "without it", "up" if r == "stop" else r,
                                               cell(p), n / SEC))
        if r == "stop":
            r, n2 = run(p, 0, 300)
            print("      let go there: %s at %s" % (r, cell(p)))


def m_sundial(L):
    c = L.c
    tx, ty = S.TT
    hub = (tx + 1, ty + 1)
    print("THE SUNDIAL (a 3 x 3 quarter-turn table at %s, its hub %s; a quarter every 64 steps): the pair held from "
          "phase d" % (S.TT, hub))
    for a, key, stop, what in (((tx + 3, hub[1]), MX, lambda p: cell(p) == hub and not p.air, "east gate -> the hub"),
                               (hub, MX, lambda p: cell(p)[0] <= tx - 1 and not p.air, "the hub -> the west gate"),
                               ((tx + 4, hub[1]), MX, lambda p: cell(p)[0] <= tx - 1 and not p.air, "(28, 36) straight across")):
        ok, fell = [], 0
        for d in range(0, 256, 2):
            p = ball(c, *a, n=d)
            r, _n = run(p, key, 400, stop=stop)
            ok += [d] if r == "stop" else []
            fell += r == "FELL"
        print("   %s: across from %d of 128 phases (%s); fell %d" % (what, len(ok), windows(ok, 2), fell))
    left = 0
    for d in range(0, 256, 4):
        p = ball(c, *hub, n=d)
        r, _n = run(p, 0, 300)
        left += r == "end" and cell(p) == hub
    print("   a ball at rest on the hub, 5.5 s from each of 64 phases: still there on %d" % left)


def m_thorns(L):
    c = L.c
    f0 = (19, 27)
    ok = []
    for d in range(0, 256, 2):
        p = ball(c, *f0, n=d)
        r, _n = run(p, MY, 500, stop=lambda p: cell(p)[1] <= 19 and not p.air)
        ok += [d] if r == "stop" else []
    print("THE ROSE WALK: from rest on flag 1 %s, the pair -y held from phase d: through both rows of thorns from "
          "%d of 128 phases (%s)" % (f0, len(ok), windows(ok, 2)))
    for row in ((19, S.THORNS[0] + 1), (19, S.THORNS[1] + 1)):
        ok = []
        for d in range(0, 128, 2):
            p = ball(c, *row, n=d)
            r, _n = run(p, MY, 300, stop=lambda p, row=row: cell(p)[1] <= row[1] - 2 and not p.air)
            ok += [d] if r == "stop" else []
        print("   from rest on %s (the cell before a row), the pair -y from phase d: past it from %d of 64 "
              "phases (%s)" % (row, len(ok), windows(ok, 2)))


def m_start(L):
    c = L.c
    print("THE START %s: each arrow and pair held 12 s" % (L.start,))
    for k in ALL8:
        p = ball(c, *L.start)
        r, i = run(p, k, 660)
        print("   %-2s: %s" % (NAMES[k], "FELL at %.1f s" % (i / SEC) if r == "FELL" else "at rest on %s" % (cell(p),)))


def m_held(L):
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
        by[len(v)].append(k)
    for n in sorted(by, reverse=True):
        print("   %d of the 8 end in a fall from: %s" % (n, " ".join("(%d,%d)" % k for k in by[n])))


def m_soft(L):
    c = L.c
    cells = L.stand + [f for f in L.flags if f not in L.stand]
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
    ring = CH["ring"]
    for k in cells:
        out = set()
        for key in ALL8 + [k_ | H for k_ in ALL8]:
            for T in (30, 70, 140, 300):
                p = ball(c, *k, ch=ring)
                r, _i = run(p, (lambda p, s, key=key: key if s < 12 or not key & H else key & ~H) if key & H else key, T)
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
    print("NO SOFTLOCK AT REST (the key held): %d tiles, moves of one arrow or pair (or with a Hop) held 0.5 - 5.5 s "
          "and let go: the goal with NO fall from %d, a goal or a fall from %d" % (len(succ), len(nofall), len(anyhow)))
    print("   not without a fall: %s; not at all: %s" % (sorted(set(succ) - nofall), sorted(set(succ) - anyhow)))


def m_exits(L):
    c = B.compile_course(L.path)
    for br in [None] + sorted(c.src.branches):
        r = B.autopilot_run(c, br)
        p = B.Physics(c, play=True)
        p.tsec = 0
        for k in r["keys"]:
            p.step(k)
        print("THE RUN %s: %s, %d steps (%.1f s), exit %s, %d falls, %d Hops, %d of %d flags" % (
            "(the route)" if br is None else "(the branch %s)" % br, "at the goal" if p.goal else
            "NOT at a goal (%s)" % r["reason"], len(r["keys"]), len(r["keys"]) / SEC, p.exit if p.goal else "-",
            p.nfall, p.nhop, p.nckpt, len(L.flags)))


def gold(path, out, br="GOLD"):
    c = B.compile_course(path)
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
    print("%s: %d steps (%.1f s), exit %d, %d falls, %d Hops, %d flags" % (fn, len(r["keys"]), len(r["keys"]) / SEC,
                                                                        p.exit, p.nfall, p.nhop, p.nckpt))


SECTIONS = collections.OrderedDict((("ladder", m_ladder), ("top", m_top), ("tall", m_tall), ("stones", m_stones),
                                    ("haha", m_haha), ("steps", m_steps), ("sundial", m_sundial),
                                    ("thorns", m_thorns), ("start", m_start), ("held", m_held), ("soft", m_soft),
                                    ("exits", m_exits)))


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    only = None
    for i, a in enumerate(sys.argv):
        if a == "--only":
            only = sys.argv[i + 1].split(",")
            args = [x for x in args if x != sys.argv[i + 1]]
        elif a in ("--gold", "--branch"):
            args = [x for x in args if x != sys.argv[i + 1]]
            br = "GOLD"
            if "--name" in sys.argv:
                br = sys.argv[sys.argv.index("--name") + 1]
                args = [x for x in args if x != br]
            return gold(args[0] if args else COURSE, sys.argv[i + 1], br)
    path = args[0] if args else COURSE
    L = None
    for name, fn in SECTIONS.items():
        if only is None or name in only:
            if L is None and name not in ("ladder", "top"):
                L = Course(path)
            fn(L)
            sys.stdout.flush()


if __name__ == "__main__":
    main()
