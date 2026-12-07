#!/usr/bin/env python3
"""PINBALL PALACE: the MEASURED numbers of ../PIN.md section 3, on the tool's model (tools/bbcourse.py's Physics
and its camera; never an emulator).  Host-only; nothing in `make` runs it.

    python3 measure.py [COURSE.bbc] [--only SECTION,...]
        sections: hop launch saucer flippers magnets ramp lock gap held exits
    python3 measure.py [COURSE.bbc] --bonus DIR
        DIR/BZDPIN-BONUS.BIN: the branch BONUS's run (rubber takes the extra ball) as a demo log, for
        `bbcourse.py --guide --log`

Every place it names is read off the compiled course (the teleports, the boosts, the see-saws, the magnets, the
gates, the plates, the popspikes, the flags, the cup), so it follows the sketch.  "An arrow" is one key (the ball
moves on the SCREEN's diagonal... which on this table is straight up, down or across the playfield); "the pair"
is two arrows held together, which move the ball along a tile axis.  "A phase" is the step of the cycle every
timer of the course reads (a play starts at 0).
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

K_L, K_R, K_U, K_D, K_HOP = B.K_L, B.K_R, B.K_U, B.K_D, B.K_HOP
PX, MX, PY, MY = K_R | K_D, K_L | K_U, K_L | K_D, K_R | K_U        # the pairs: +x, -x, +y, -y
NAMES = {0: "none", K_L: "L", K_R: "R", K_U: "U", K_D: "D", PX: "+x", MX: "-x", PY: "+y", MY: "-y"}
ALL8 = [K_L, K_R, K_U, K_D, PX, MX, PY, MY]
SEC = float(B.SEC_STEPS)
CH = {n: 1 << i for i, n in enumerate(B.GT_CHANNELS)}  # ring, plus, box, cross: a channel's bit
STEEL, RUBBER = B.MAT_STEEL, B.MAT_RUBBER
MATN = {STEEL: "steel", RUBBER: "rubber", B.MAT_GLASS: "glass"}
SO = 20


def C(a, s):
    """the sketch's screen cell (a, s): its top corner"""
    return (s + SO + a) // 2, (s + SO - a) // 2


def scr(c):
    """a world cell -> the sketch's (a, s) of its top"""
    return c[0] - c[1], c[0] + c[1] - SO


def ball(c, wx, wy, mat=STEEL, vx=0, vy=0, ch=0, n=0):
    """a ball at rest on a tile's centre at phase n, of material MAT, the channels `ch` open"""
    p = B.Physics(c, play=True)
    if p.mat != mat:
        p._setmat(mat)
    sb = p.fsl[p._fk[B.GT_KP]]
    sb[0] = ch
    for i in range(len(B.GT_CHANNELS)):
        if ch >> i & 1:
            sb[2 + i] = B.GT_AFR - 1
    p.nstep = n
    p._fhook(B.H_RESET, 1)
    p.poke(wx, wy, vx, vy)
    return p


def chans(p):
    return p.fsl[p._fk[B.GT_KP]][0]


def cell(p):
    return (p.gx >> 12, p.gy >> 12)


def zof(p):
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
        held = B.PIC_NOPLAN, B.TRAP_CHECK
        B.PIC_NOPLAN, B.TRAP_CHECK = True, False      # (the physics alone: no route search, no NO TRAP)
        try:
            self.c = c = B.compile_course(open(path).read(), fname=path, occluders=False)
        finally:
            B.PIC_NOPLAN, B.TRAP_CHECK = held
        self.rm = rm = B.rec_map(c.tiles)
        self.start = tuple(c.src.start[0])
        pr = c.props
        self.pr = pr
        self.flags = [(tuple(q["at"]), q) for q in pr if q["kind"] == B.PK_CHECKPOINT]
        self.whole = {k[:2] for k, t in rm.items() if len(k) == 2 or k[2] == 0}
        self.stand = sorted({k[:2] for k, t in rm.items() if t.kind in (B.KIND_FLOOR, B.KIND_GOAL)
                             and self.is_whole(k[:2])}
                            - {tuple(q["at"]) for q in pr if q["kind"] == B.PK_CLOCK})
        self.plates = {B.GT_CHANNELS[q["gch"]]: tuple(q["at"]) for q in pr if q["kind"] == B.GT_KP}
        self.gates = collections.defaultdict(list)
        for q in pr:
            if q["kind"] == B.GT_KG:
                self.gates[B.GT_CHANNELS[q["gch"]]].append(tuple(q["at"]))
        self.saws = [q for q in pr if q["kind"] == B.FK_TILT]
        self.spikes = [q for q in pr if q["kind"] == B.SP_KP]
        self.cup = [tuple(q["at"]) for q in pr if q["kind"] == B.PK_CUP]

    def is_whole(self, k):
        t = self.rm.get(k)
        return t is not None and getattr(t, "kind", None) in (B.KIND_FLOOR, B.KIND_GOAL, B.KIND_WALL) and \
            not getattr(t, "split", False)


# ---- the sections ------------------------------------------------------------------------------------------
def m_hop(L):
    """how high each ball's Hop (and its "and again") reaches from rest on the band"""
    c = L.c
    at = C(4, 18)
    for mat in (STEEL, RUBBER):
        best = [0, 0]
        for again in (0, 1):
            p = ball(c, *at, mat=mat)
            z0, top = zof(p), zof(p)
            for i in range(120):
                k = K_HOP if i < 2 or (again and 14 <= i < 40 and p.air) else 0
                p.step(k)
                top = max(top, zof(p))
            best[again] = top - z0
        print("THE HOP, %s, from rest on the band %s: %.2f units; with its \"and again\" %.2f" % (
            MATN[mat], at, best[0], best[1]))



def follow(L, p, cells, n, stop=None, hop=None):
    """drive P with the autopilot's ARROWS (142.6's law, Physics.auto) along the way CELLS, n steps at most;
    hop(p, i) -> True presses Space that step -> run()'s answer"""
    p.route = [B._way_point(L.c, t) for t in cells]
    p.wp = 0

    def keys(p, i):
        k = p.auto()
        return k | (K_HOP if hop and hop(p, i) else 0)
    return run(p, keys, n, stop)


def m_launch(L):
    """the PLUNGER: each ball from rest below it, the arrows up the lane: where it lands, when it is on the band"""
    c = L.c
    for mat, at in ((STEEL, L.start), (RUBBER, C(10, 46))):
        p = ball(c, *at, mat=mat)
        air, top, land = 0, 0.0, None
        band = lambda p: scr(cell(p))[1] <= 20 and scr(cell(p))[0] < 8 and not p.air
        r, i = follow(L, p, [C(10, 44), C(10, 34), C(10, 22), C(8, 18), C(4, 18)], 900, stop=band)
        print("THE PLUNGER, %s from rest at %s, the arrows up the lane: %s in %.1f s%s" % (
            MATN[mat], scr(at), "on the band at %s" % (scr(cell(p)),) if r == "stop" else r, i / SEC,
            "" if r != "FELL" else " (fell from %s)" % (scr(cell(p)),)))
    for mat in (STEEL, RUBBER):
        p = ball(c, *C(10, 44), mat=mat)
        t, top, land = 0, 0.0, None
        for i in range(400):
            p.step(0)
            if p.air:
                t += 1
            elif t and land is None:
                land = (scr(cell(p)), i)
            if land and i > land[1] + 3:
                break
        print("   the launch alone (%s, no key): %.2f s in the air, first down at %s" % (MATN[mat], t / SEC,
                                                                                     land[0] if land else "-"))


def m_saucer(L):
    """the SAUCER: each ball from rest two tiles above it, the arrows into it; the kick-out: how long in the tube,
    where it first lands and where it comes to rest, no key pressed"""
    c = L.c
    for mat in (STEEL, RUBBER):
        out = collections.Counter()
        tt = []
        for d in range(0, 128, 16):
            p = ball(c, *C(0, 30), mat=mat, n=d)
            r, i = follow(L, p, [C(0, 34)], 300, stop=lambda p: p.tube)
            if r != "stop":
                out[("never in", r)] += 1
                continue
            n, first = 0, None
            for j in range(300):
                p.step(0)
                if p.tube:
                    n += 1
                elif first is None and not p.air:
                    first = scr(cell(p))
            tt.append(n)
            out[(first, scr(cell(p)))] += 1
        print("THE SAUCER, %s, 8 phases: in the tube %s s; (first down, at rest 5 s later): %s" % (
            MATN[mat], "%.2f" % (statistics.median(tt) / SEC) if tt else "-", dict(out)))

def m_flippers(L):
    """the FLIPPERS: from rest on flag 0, the arrows along the crossing (inlane, the right flipper, the post, the
    left flipper, the left inlane) from each phase of the timer"""
    c = L.c
    f0 = L.flags[0][0]
    path = [C(6, 46), C(5, 49), C(0, 54), C(-5, 49), C(-6, 46)]
    per = L.saws[0]["tlmask"] + 1 if "tlmask" in L.saws[0] else 128
    for mat in (STEEL, RUBBER):
        ok, ts, fell = [], [], 0
        for d in range(0, per, 4):
            pass
        for d in range(0, per, 4):
            p = ball(c, *f0, mat=mat, n=d)
            r, i = follow(L, p, path, 900, stop=lambda p: scr(cell(p))[0] <= -5 and scr(cell(p))[1] <= 47 and not p.air)
            if r == "stop":
                ok.append(d)
                ts.append(i)
            fell += r == "FELL"
        print("THE FLIPPERS, %s from rest on flag 0 %s, the arrows across from phase d (of %d): across from %d of %d "
              "phases (%s), %.1f - %.1f s, median %.1f; fell %d" % (
                  MATN[mat], scr(f0), per, len(ok), per // 4, spans(ok, per), min(ts) / SEC if ts else 0,
                  max(ts) / SEC if ts else 0, statistics.median(ts) / SEC if ts else 0, fell))


def m_magnets(L):
    """the MAGNA-SAVE: a ball sent off the right flipper's outside edge, held, from each phase"""
    c = L.c
    for mat in (STEEL, RUBBER):
        res = collections.Counter()
        for at in (C(5, 49), C(4, 50)):
            for k in (K_D, K_R, PX):
                for d in range(0, 128, 16):
                    p = ball(c, *at, mat=mat, n=d)
                    r, i = run(p, k, 80)
                    res[r] += 1
        print("THE MAGNETS, %s on the right flipper's head, one arrow at the drain held 1.5 s: %s" % (MATN[mat], dict(res)))


def m_ramp(L):
    """the SPINNER and the RAMP: from rest before the plus gate, the gates open, the arrows to the lock"""
    c = L.c
    for mat in (STEEL, RUBBER):
        p = ball(c, *C(-6, 46), mat=mat, ch=CH["ring"] | CH["plus"])
        r, i = follow(L, p, [C(-6, 44), C(-6, 42), C(-10, 36), C(-10, 30), C(-10, 26), C(-10, 18), C(-8, 16)], 1200,
                      stop=lambda p: p.mat == RUBBER and scr(cell(p))[0] > 9)
        print("THE SPINNER AND THE RAMP, %s from the ring gate's tile, both lights lit: %s in %.1f s, at %s" % (
            MATN[mat], r, i / SEC, scr(cell(p))))
    p = ball(c, *C(-6, 46), mat=STEEL, ch=CH["ring"])
    r, i = follow(L, p, [C(-6, 44), C(-6, 42)], 400)
    print("   with the ring light alone (the plus gate shut): %s at %s" % ("at rest" if r == "end" else r, scr(cell(p))))


def m_gap(L):
    """the JACKPOT: (1) the drop targets: from rest on the band (and in the middle top lane) below the gap, at
    each phase of the targets, the arrows up into the NOTCH (the gap in the lip, a whole cell at the band's
    height); (2) the cup: from rest on the band, the arrows up through the gap and a Hop pressed as the ball's
    centre crosses a screen line, alone or with its "and again" N steps later"""
    c = L.c
    per = L.spikes[0]["smask"] + 1
    notch = C(0, 14)
    for mat in (STEEL, RUBBER):
        for start in (18, 22):
            ok, pop = [], 0
            for d in range(0, per, 2):
                p = ball(c, *C(0, start), mat=mat, n=d)
                r, i = follow(L, p, [C(0, 16), notch], 400, stop=lambda p: cell(p) == notch and not p.air)
                if r == "stop":
                    ok.append(d)
                pop += r == "FELL"
            print("THE DROP TARGETS, %s from rest at (0, %d), the arrows up into the notch, %d phases of %d: in it "
                  "from %d (%s), popped %d" % (MATN[mat], start, per // 2, per, len(ok), spans(ok, per), pop))
    for mat in (STEEL, RUBBER):
        for again in (None, 2, 6, 12):
            line = []
            for trig in (17.5, 17.0, 16.5, 16.0):
                ok = []
                for d in range(0, per, 2):
                    p = ball(c, *C(0, 18), mat=mat, n=d)
                    st = {"t": None}

                    def hop(p, i, st=st, trig=trig, again=again):
                        if st["t"] is None and (p.gx + p.gy) / 4096.0 - SO <= trig + 1:
                            st["t"] = i
                        t = st["t"]
                        return t is not None and (i - t < 1 or (again is not None and i - t == again))
                    r, i = follow(L, p, [C(0, 16), notch, C(0, 12), C(0, 10)], 400, hop=hop)
                    if r == "GOAL":
                        ok.append(d)
                line.append("line %.1f: %d (%s)" % (trig, len(ok), spans(ok, per)))
            print("THE JACKPOT, %s from rest at (0, 18), the arrows up, a Hop as it crosses a line%s, %d phases of "
                  "%d: in the cup from %s" % (MATN[mat], "" if again is None else " and again %d steps later" % again,
                                             per // 2, per, "; ".join(line)))

def m_lock(L):
    """the LOCK: each ball onto the lock's pad; how long it is in the tube, where it comes out, as what"""
    c = L.c
    for mat in (STEEL, RUBBER):
        p = ball(c, *C(-10, 18), mat=mat, ch=CH["ring"] | CH["plus"])
        p.route = [B._way_point(c, C(-8, 16))]
        p.wp = 0
        gone, out = 0, None
        for i in range(600):
            p.step(p.auto() if not gone else 0)
            if p.tube:
                gone += 1
            elif gone and out is None:
                out = (i, scr(cell(p)))
            if out and i >= out[0] + 110:
                break
        print("THE LOCK, %s from rest two tiles before it: in the tube %.2f s, out at %s, 2 s later at rest on %s "
              "as %s, flags touched %d" % (MATN[mat], gone / SEC, out[1] if out else "-", scr(cell(p)), MATN[p.mat],
                                          p.nckpt))

def m_exits(L):
    c = L.c
    for name, br in (("the jackpot", None), ("the jackpot by the extra ball", "BONUS")):
        r = B.autopilot_run(c, br)
        p = B.Physics(c, play=True)
        p.tsec = 0
        for k in r["keys"]:
            p.step(k)
        print("THE RUN TO %s (%s): %s, %d steps (%.1f s), exit %s, %d falls, %d Hops, %d of %d flags, lives %s" % (
            name.upper(), "the route" if br is None else "the branch " + br,
            "at the goal" if p.goal else "NOT at a goal (%s)" % r["reason"], len(r["keys"]), len(r["keys"]) / SEC,
            p.exit if p.goal else "-", p.nfall, p.nhop, p.nckpt, len(L.flags), getattr(p, "lives", "-")))


def _held(a):
    path, k, mat, ch, phases = a
    L = _held.L if getattr(_held, "L", None) is not None and _held.L.path == path else Course(path)
    _held.L = L
    out = []
    for key in ALL8:
        for d in phases:
            p = ball(L.c, *k, mat=mat, ch=ch, n=d)
            last = [k]

            def keys(p, i, key=key):
                last[0] = cell(p)                   # (where it was the step before the fall)
                return key
            r, _i = run(p, keys, 440)
            out.append((key, r, last[0], cell(p)))
    return k, mat, out


def m_held(L):
    """every arrow from rest on every whole tile, as steel and as rubber (the lights lit), from 4 phases"""
    phases = (0, 64)
    jobs = [(L.path, k, mat, CH["ring"] | CH["plus"], phases) for k in L.stand for mat in (STEEL, RUBBER)]
    with multiprocessing.Pool(int(os.environ.get("PIN_JOBS", "2"))) as pool:
        res = pool.map(_held, jobs, chunksize=4)
    off, n = collections.Counter(), 0
    for k, mat, out in res:
        n += len(out)
        for _key, r, last, _at in out:
            if r == "FELL":
                off[(MATN[mat], scr(last))] += 1
    print("EVERY ARROW FROM REST ON EVERY WHOLE TILE: %d tiles, 8 keys held 8 s from 2 phases (0, 64), steel and rubber "
          "(%d runs); falls by the tile it fell from (sketch a, s): %d" % (len(L.stand), n, sum(off.values())))
    for (m, t), v in sorted(off.items(), key=lambda kv: -kv[1]):
        print("   %-6s %-10s %d" % (m, t, v))


def bonus(path, out):
    """the branch BONUS's run as a demo log, for `--guide`"""
    c = B.compile_course(open(path).read(), fname=path)
    r = B.autopilot_run(c, "BONUS")
    p = B.Physics(c, play=True)
    p.tsec = 0
    for k in r["keys"]:
        p.step(k)
    if not p.goal:
        sys.exit("measure.py: the branch BONUS does not finish (%s)" % r["reason"])
    fn = os.path.join(out, "BZD%s-BONUS.BIN" % c.name)
    with open(fn, "wb") as f:
        f.write(bytes(B.encode_log(r["keys"], 0, c.ball, True, c.ident)))
    print("%s: %d steps (%.1f s), exit %d, %d falls, %d Hops, %d flags" % (fn, len(r["keys"]), len(r["keys"]) / SEC,
                                                                        p.exit, p.nfall, p.nhop, p.nckpt))


def main_secs():
    return collections.OrderedDict((("hop", m_hop), ("launch", m_launch), ("saucer", m_saucer),
                                    ("flippers", m_flippers), ("magnets", m_magnets), ("ramp", m_ramp),
                                    ("lock", m_lock), ("gap", m_gap), ("held", m_held), ("exits", m_exits)))


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    only = None
    for i, a in enumerate(sys.argv):
        if a == "--only":
            only = sys.argv[i + 1].split(",")
            args = [x for x in args if x != sys.argv[i + 1]]
        elif a == "--bonus":
            args = [x for x in args if x != sys.argv[i + 1]]
            return bonus(args[0] if args else os.path.join(ROOT, "apps", "bonanza", "courses", "pin.bbc"),
                         sys.argv[i + 1])
    path = args[0] if args else os.path.join(ROOT, "apps", "bonanza", "courses", "pin.bbc")
    L = Course(path)
    for name, fn in main_secs().items():
        if only is None or name in only:
            fn(L)
            sys.stdout.flush()


if __name__ == "__main__":
    main()
