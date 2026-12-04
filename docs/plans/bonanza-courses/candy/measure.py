#!/usr/bin/env python3
"""SUGAR RUSH: the MEASURED numbers of ../CANDY.md section 3, on the tool's model (tools/bbcourse.py's Physics;
never an emulator).  Host-only; nothing in `make` runs it.

    python3 measure.py [COURSE.bbc] [--only SECTION,...]
        sections: jellies whip river canes cake candles held soft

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


def m_canes(L):
    """the candy-cane run: the ball from rest at the run's head, the pair +x held, and where it comes down"""
    for v in (0, 192, 384):
        for key, kn in ((PX, "+x held"), (0, "hands off")):
            p = ball(L.c, S.KX, S.FB + 1, vx=v)
            print("THE CANES from %s at %d, %s: %s" % ((S.KX, S.FB + 1), v, kn, landings(p, key, 300, 3)))


SECTIONS = [("canes", m_canes)]


def main():
    a = sys.argv[1:]
    only = None
    if "--only" in a:
        i = a.index("--only")
        only = a[i + 1].split(",")
        del a[i:i + 2]
    path = a[0] if a else os.path.join(ROOT, "apps", "bonanza", "courses", "candy.bbc")
    L = Course(path)
    for name, fn in SECTIONS:
        if only is None or name in only:
            fn(L)


if __name__ == "__main__":
    main()
