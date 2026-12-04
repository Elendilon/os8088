#!/usr/bin/env python3
"""ROUNDHOUSE JUNCTION: the MEASURED numbers of ../RAIL.md section 3, on the tool's model (tools/bbcourse.py's
Physics and its camera; never an emulator).  Host-only; nothing in `make` runs it.

    python3 measure.py [COURSE.bbc] [--only SECTION,...]
        sections: start crossing tunnel loop spikes incline turntable mountain coast held soft exits
    python3 measure.py [COURSE.bbc] --coast DIR
        DIR/BZDRAIL-COAST.BIN: the run to THE PIER (exit 1) as a demo log, for `bbcourse.py --guide --log`

"The pair" is two arrows held together, which move the ball along a tile axis; "a phase" is the step of the
256-step cycle the timed drawbridges, the pop-up spikes and the turntable read (a play starts at 0).  The places
are the course's cells (the .bbc's, which sketch.py writes from its design cells: x as drawn, y through its Y()).
The model is the PLAY compile (no occluders, the route search deferred: seconds), except `exits` and `--coast`,
which take the full one.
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

K_L, K_R, K_U, K_D, K_HOP = B.K_L, B.K_R, B.K_U, B.K_D, B.K_HOP
PX, MX, PY, MY = K_R | K_D, K_L | K_U, K_L | K_D, K_R | K_U        # the pairs: +x, -x, +y, -y
NAMES = {0: "none", K_L: "L", K_R: "R", K_U: "U", K_D: "D", PX: "+x", MX: "-x", PY: "+y", MY: "-y"}
ALL8 = [K_L, K_R, K_U, K_D, PX, MX, PY, MY]
SEC = float(B.SEC_STEPS)
RUBBER, STEEL = 0, 1
CH = {n: 1 << i for i, n in enumerate(B.GT_CHANNELS)}
DEFAULT = os.path.join(ROOT, "apps", "bonanza", "courses", "rail.bbc")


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


# ---- the sections --------------------------------------------------------------------------------------------
def m_exits(L):
    c = B.compile_course(open(L.path).read(), fname=L.path, occluders=False)
    for name, br in (("the summit halt", None), ("the pier", "COAST")):
        r = B.autopilot_run(c, br)
        p = B.Physics(c, play=True)
        p.tsec = 0
        for k in r["keys"]:
            p.step(k)
        print("THE RUN TO %s (%s): %s, %d steps (%.1f s), exit %s, %d falls, %d Hops, %d of %d flags, ball %s" % (
            name.upper(), "the route" if br is None else "the branch " + br,
            "at the goal" if p.goal else "NOT at a goal (%s)" % r["reason"], len(r["keys"]), len(r["keys"]) / SEC,
            p.exit if p.goal else "-", p.nfall, p.nhop, p.nckpt, len(L.flags), B.MAT_NAMES[p.mat]))


SECTIONS = collections.OrderedDict((("exits", m_exits),))


def coast(path, out):
    """the branch COAST's run (the tool's own search over its way points) as a demo log for `--guide`; refused
    unless it ends at exit 1"""
    c = B.compile_course(open(path).read(), fname=os.path.basename(path))
    r = B.autopilot_run(c, "COAST")
    p = B.Physics(c, play=True)
    p.tsec = 0
    for k in r["keys"]:
        p.step(k)
    if not p.goal or p.exit != 1:
        sys.exit("measure.py: the branch COAST does not end at exit 1 (%s, exit %s)" % (
            r["reason"] or "a goal", p.exit if p.goal else "-"))
    fn = os.path.join(out, "BZD%s-COAST.BIN" % c.name)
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
        elif a == "--coast":
            args = [x for x in args if x != sys.argv[i + 1]]
            return coast(args[0] if args else DEFAULT, sys.argv[i + 1])
    path = args[0] if args else DEFAULT
    L = Course(path)
    for name, fn in SECTIONS.items():
        if only is None or name in only:
            fn(L)
            sys.stdout.flush()


if __name__ == "__main__":
    main()
