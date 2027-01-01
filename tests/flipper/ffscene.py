#!/usr/bin/env python3
"""EIGHT WAYS ON A VGA: TWO THINGS THAT HAVE TO COME IN THEIR ORDER (FLIPPER-SPEC 126), read off the finished picture of every refresh.

    python3 tests/flipper/ffscene.py [lost] [moray] [fish] [flat] [duck] [idle] [breath] [attract] [--machine os8088_xt_vga_sb_pvga1a] [--shots]

  lost    three balls are lost, and the next is thrown after 0.4, 1 and 2 seconds: how long he is white, wide-eyed and open-mouthed after each, and whether he still is when he is next in the view
  moray   the moray is hit and loses its fin, as is the clam, the wreck's duck and the boy: no picture may have the fin of any of them twice - with who had it, and won - and how soon he is in his hole, and the
          fin there
  fish    the shoal is met: how soon it is struck (its colours, on the glass, where it is), and that it is gone from the glass, and not swimming again, within a second
  flat    a ball is out of breath: once the flat one is there the round one is not drawn, all the way down, and the next one is
  duck    the ball goes down and comes up again, slowly and fast: his head is under the board in no view that has his eyes above
  idle    the ball by the crab, then by the moray, who has his paddle and then has not, a few seconds each: how often the glass has them otherwise there
  breath  the moray without his paddle, whose breaths and blinks are over before they are drawn: what lies over him then is of him as he is, and never of him with the paddle
  attract a game is over that was long (its clock is put far on): the sea, the light and the currents of the show behind it go on as they did at the launch

Exit 1 when he is startled with the next ball in play, a fin is there twice, or the shoal is not struck in 6 refreshes or not gone in 80.
"""
import argparse
import multiprocessing as mp
import os
import struct
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
os.environ.setdefault("OS88_BOOTCACHE", "0")
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tests" / "flipper")]
HZ = 4772727


class Stage:
    def __init__(self, machine):
        import ffplay as P
        import ffwhole as W
        self.rig = P.Rig("ways", "vga", machine, False)
        self.g, self.m, self.G = self.rig.g, self.rig.m, W.Glass()
        self.S = self.G.S
        self.sim = self.S.sim("vga")
        self.m.pause()
        for _ in range(40):
            self.m.advance(cycles=P.TICK * 20, exact=True)
            if not self.m.read(self.g.eat("ffe_attr"), 1)[0]:
                break
            self.m.key("Enter")
        self.cams = [0]
        self.throw()

    def w(self, n, *v):
        self.m.write(self.g.eat("ffs_" + n), struct.pack("<%dH" % len(v), *(q & 0xFFFF for q in v)))

    def go(self, secs, keys=()):
        self.rig.hold(set(keys))
        self.m.advance(cycles=int(secs * HZ), exact=True)

    def throw(self):
        self.go(.5, ["ShiftLeft"])
        self.go(.4)

    def ball(self, x, y, vx=0, vy=0):
        self.m.write(self.g.eat("ffs_x"), struct.pack("<iihh", int(x), int(y), vx, vy)), self.m.write(self.g.eat("ffo_easy"), bytes(4))
        self.w("wet", self.sim.depth(int(y)))
        self.w("reg", 0)

    def look(self):
        """A refresh: the view's line on it, None when that cannot be said."""
        self.c = self.m.advance(frames=1)["cycles"]
        self.cams = (self.cams + [self.g.word(self.g.vat("ffv_cur"))])[-4:]
        b = None if self.m.read(self.g.eat("ffe_hide"), 1)[0] else (self.g.word(self.g.eat("ffe_bcx")), self.g.word(self.g.eat("ffe_bcy")))
        self.balls = (getattr(self, "balls", []) + [b])[-4:]
        self.over = [(x - 18, y - 15, x + 19, y + 16) for x, y in filter(None, self.balls)]
        return self.G.look(self.m, self.cams[::-1])


def lost(job):
    machine, shots = job
    s, out = Stage(machine), []
    G = s.G
    try:
        for wait in (.4, 1.0, 2.0):
            s.w("safe_t", 0), s.w("extra", 0), s.w("fed", 0), s.w("ball", 1)
            s.ball(40 * 256, 94600)
            c0 = None
            up, last, seen, thrown = set(), {}, [], None
            for _ in range(70 * 9):
                cam = s.look()
                st = s.g.word(s.g.eat("ffs_state"))
                if c0 is None and st == 1:
                    c0 = s.c
                if c0 is None:
                    continue
                t = (s.c - c0) / HZ
                s.rig.hold({"ShiftLeft"} if wait <= t < wait + .5 else set())
                if thrown is None and t > wait and st == 0:
                    thrown = t
                if cam is None:
                    continue
                skin, eyes = G.state("skin", cam, s.over, .5)[0], G.state("eyes", cam, s.over)[0]
                if skin:
                    seen.append(t)
                    if any(k == 3 and i // 7 == 1 for k, i in skin):
                        last["white"] = t
                if eyes and any(k < 3 and 6 <= i < 12 for k, i in eyes):
                    last["wide-eyed"] = t
                if thrown and t > thrown + 1.6:
                    break
            back = next((t for t in seen if t > wait + .4), None)
            out.append(("lost", wait, thrown, last, back))
            s.throw()
    finally:
        s.rig.close()
    return out


def moray(job):
    machine, shots = job
    s, out = Stage(machine), []
    G, S = s.G, s.S
    np, SC = G.np, S.SC
    try:
        import fftable
        boxes = {n: (x, y, pics) for n, x, y, pics, _ in S.stand()[1]}
        lines = [(f["y"], f["y"] + f["h"]) for f in fftable.sprites("vga")[:8]]
        for name, got, fin, where, wait in (("MORAY", 31, 7, None, 560), ("CLAM", 15, 6, "SHUT", 560), ("BOAT", 7, 5, "BOAT", 560), ("FOOT", 1, 3, "BOY", 100)):
            import ffo3
            sim = s.sim
            sim.reset(11)
            sim.kept = None
            f = ffo3.shoot(sim, dict(ffo3.CALM, air=sim.K["AIR"], got=got), where or name)
            for n, v in f.items():
                if n not in ("loose", "turn", "hint"):
                    s.m.write(s.g.eat({"waves": "ffs_wave", "wavef": "ffs_wavef"}.get(n, "ffs_" + n)), b"".join(struct.pack("<H", q & 0xFFFF) for q in (v if isinstance(v, list) else [v])))
            s.m.write(s.g.eat("fin_on"), bytes([3 | got << 2])), s.m.write(s.g.eat("fin_new"), b"\xff")
            x, y, vx, vy = f["loose"]
            s.w("state", 0), s.w("clip", 0), s.w("hold", 0)
            s.w("got", got)
            s.ball(160 * 256, wait * 307)                   # (the view comes there first, and the box is as it should be)
            for _ in range(60):
                s.ball(160 * 256, wait * 307)
                s.look()
            s.ball(x, y, vx, vy)
            bx, by, pics = boxes[name]
            c0, twice, still, there, first = None, 0, 0, None, {}
            for _ in range(70 * 6):
                cam = s.look()
                if c0 is None and s.g.word(s.g.eat("ffs_got")) != got:
                    c0 = s.c
                if c0 is None or cam is None:
                    continue
                shows = None
                for k, p in enumerate(pics):
                    q = np.argwhere(p != SC.HOLE)
                    v = p[q[:, 0], q[:, 1]]
                    z = q + (by, bx)
                    ok = (z[:, 0] >= cam) & (z[:, 0] < cam + 200) & (v < 48)
                    for x0, y0, x1, y1 in s.over:
                        ok &= ~((z[:, 1] >= x0) & (z[:, 1] < x1) & (z[:, 0] >= y0) & (z[:, 0] < y1))
                    if ok.sum() > .5 * len(q) and (G.o[z[ok, 0] - cam, z[ok, 1]] == G.art[G.k][v[ok]]).all():
                        shows = k
                t = (s.c - c0) * 1000 / HZ
                pose = s.m.read(s.g.vat("ffv_shown") + fin, 1)[0]
                won = pose != s.S.A.get("FIN_AWAY", 3)
                if shows is not None:
                    first.setdefault(shows, t)
                if won and there is None:
                    there = t
                # (ON THE GLASS: the wreck's is 450 lines over it, never in one view with it, and what the module says of a flipper out of the view may be the scene's before)
                both = won and shows == 0 and lines[fin][0] < cam + 200 and lines[fin][1] > cam
                twice += bool(both)
                still += shows is None
                if shots and t < 3000 and int(t) // 250 != int(getattr(s, "shot", -1)):
                    s.shot = int(t) // 250
                    import os88marty as M
                    import ffplay as P
                    M.write_png_rgb(str(P.OUT.parent / ("fin-%s-%d.png" % (name, s.shot))), *s.m.fbuf())
                if shots and both and twice == 1:
                    import os88marty as M
                    import ffplay as P
                    M.write_png_rgb(str(P.OUT.parent / ("twice-%s.png" % name)), *s.m.fbuf())
                if t > 3500:
                    break
            out.append(("fin", name, twice, there, first))
            s.w("state", 0), s.w("clip", 0), s.w("hold", 0)
    finally:
        s.rig.close()
    return out


def fish(job):
    import numpy as np
    machine, _ = job
    s = Stage(machine)
    m, g = s.m, s.g
    word = lambda n: struct.unpack("<h", m.read(g.eat("ffs_" + n), 2))[0]                # noqa: E731

    def box():
        m.pause()
        w, h, rgb = m.fbuf()
        a = np.frombuffer(rgb, np.uint8).reshape(h, w, 3)[::h // 200, ::w // 320].astype(int)
        y = int(line) - word_cam()
        return a[y - 10:y + 12, int(x) - 18:int(x) + 18]
    word_cam = lambda: struct.unpack("<h", m.read(g.eat("ffe_cam"), 2))[0]               # noqa: E731
    try:
        s.w("shoal_t", 0)
        for _ in range(70):
            s.ball(160 * 256, 400 * 307)
            m.advance(frames=6)
            if word("shk") > 100:
                break
        x, line = word("shx") / 64, word("shy") / 64 / 1.2
        was = box()
        s.ball(word("shx") * 4, word("shy") * 4)
        struck = gone = None
        for k in range(1, 100):
            m.advance(frames=1)
            if struck is None and (np.abs(box() - was).max(2) > 20).sum() > 330:         # (the ball alone is 200 of them)
                struck = k
            if gone is None and word("shk") == 0 and m.read(g.eat("ffov_pic"), 2)[1] == 0xFF:
                gone = k
            if gone and struck:
                break
    finally:
        s.rig.close()
    return [("fish", struck, gone)]


def flat(job):
    machine, _ = job
    s = Stage(machine)
    byte = lambda n, o=0: s.m.read(s.g.eat(n) + o, 1)[0]                                 # noqa: E731
    word = lambda n: struct.unpack("<h", s.m.read(s.g.eat("ffs_" + n), 2))[0]            # noqa: E731
    flatpic = s.S.SC.FIRST["FEATHER"] - 3                                                   # (ffocc.inc FFOG_PUFF_FLAT)
    both = there = first = 0
    try:
        for _ in range(90):
            s.ball(255 * 256, 470 * 307)
            s.look()
        s.w("safe_t", 0), s.w("extra", 0), s.w("ball", 1), s.w("air", 3)
        for k in range(330):
            s.m.advance(frames=1)
            if word("state") == 2 and byte("ffov_pic", 3) == flatpic:
                first = first or k
                there += 1
                both += k > first + 3 and not byte("ffe_hide")                          # (an image is two or three refreshes)
        s.go(.5, ["ShiftLeft"])
        s.go(.5)
        again = word("state") == 0 and not byte("ffe_hide")
    finally:
        s.rig.close()
    return [("flat", first, there, both, again)]


LOW = 458                                          # (a view that has the board and what is under it, and not his eyes)


def duck(job):
    machine, _ = job
    s = Stage(machine)
    lo, hi = (s.S.SC.FIRST[n] for n in ("PEEK", "MOUTH"))
    out = []
    try:
        for down, up in ((2.0, 2.0), (.8, .8), (3.0, .5)):
            seen = two = 0
            way = [(150 + (LOW - 150) * k / (down * 70), 500) for k in range(int(down * 70))] + [(LOW + k / 9, 400) for k in range(110)] + [(LOW + 10 - (LOW - 140) * k / (up * 70), -500) for k in range(int(up * 70))] + [(150, 0)] * 40
            for y, v in way:
                for n in ("state", "clip", "hold"):
                    s.w(n, 0)
                s.w("air", 900)
                s.ball(200 * 256, y * 307, 0, v)
                cam = s.look()
                p = struct.unpack("<H", s.m.read(s.g.vat("ffv_ls") + 16 * 4 + 10, 2))[0] if s.m.read(s.g.vat("ffv_ls") + 16 * 4 + 8, 1)[0] else 0
                if cam is not None and lo <= p < hi:
                    seen += 1
                    two += cam < 275
            out.append(("duck", down, up, seen, two))
    finally:
        s.rig.close()
    return out


def idle(job):
    import numpy as np
    machine, _ = job
    s, out = Stage(machine), []
    m, g = s.m, s.g
    try:
        for who, got, y, (x0, y0, x1, y1) in (("the crab", 0, 340, (272, 285, 316, 295)), ("the moray", 0, 520, (276, 529, 312, 555)), ("the moray without his paddle", 32, 520, (276, 529, 312, 555))):
            s.w("got", got)
            seen, last = 0, None
            for k in range(130):
                for n in ("state", "clip", "hold"):
                    s.w(n, 0)
                s.w("air", 900)
                s.ball(160 * 256, y * 307)
                m.advance(frames=5)
                m.pause()
                w, h, rgb = m.fbuf()
                c = struct.unpack("<h", m.read(g.eat("ffe_cam"), 2))[0]
                a = np.frombuffer(rgb, np.uint8).reshape(h, w, 3)[::h // 200, ::w // 320].astype(int)
                shows = tuple(m.read(g.eat("ffov_bshow") + 10, 3))
                if k > 30 and y0 >= c and y1 <= c + 200:
                    q = a[y0 - c:y1 - c, x0:x1]
                    red = (q[..., 0] > 150) & (q[..., 1] < 120) if who == "the crab" else (q[..., 0] > 200) & (q[..., 1] > 200) & (q[..., 2] < 130) | (q[..., 0] > 90) & (q[..., 1] < 40)
                    n = int(red.sum())                          # (his claws; or his eye and the inside of his mouth)
                    seen += last is not None and abs(n - last[0]) >= 4 and shows != last[1]
                    last = n, shows
            out.append(("idle", who, seen))
    finally:
        s.rig.close()
    return out


def breath(job):
    machine, _ = job
    s = Stage(machine)
    m, g = s.m, s.g
    try:
        a = g.eat("ffov_idles")
        n = (g.eat("ffov_idn") - a) // 2
        m.write(a, bytes(v for k in range(n) for v in ((2, 4), (0, 40), (1, 4), (0, 33))[k % 4]))
        s.w("got", 32)
        drawn, wrong, last = 0, 0, (0, 0, 0)
        for k in range(700):
            if k % 5 == 0:
                for q in ("state", "clip", "hold"):
                    s.w(q, 0)
                s.w("air", 900)
                s.ball(160 * 256, 520 * 307)
            m.advance(frames=1)
            m.pause()
            b = m.read(g.eat("ffov_bshow"), 13)
            now = b[1], b[11], b[12]                 # (him; his lids: 0, or the pair 1 and 2; his jaw: 0, or 3 and 4)
            if now[0] == 3 and last[0] == 3:
                drawn += now != last and (now[1] == 2 or now[2] == 4)
                wrong += any(v == 0 != u for v, u in zip(now[1:], last[1:]))
            last = now
    finally:
        s.rig.close()
    return [("breath", drawn, wrong)]


def attract(job):
    machine, _ = job
    import ffplay as P
    rig = P.Rig("ways", "vga", machine, False)
    m, g = rig.m, rig.g
    try:
        frames = lambda: m.read(g.eat("ffo_fr"), 15)                                     # noqa: E731

        def moved(secs):
            ch, was = [0] * 15, frames()
            for _ in range(int(secs * 70 / 4)):
                m.advance(frames=4); now = frames()
                ch = [n + (a != b) for n, a, b in zip(ch, was, now)]; was = now
            return ch[2:5]                                                                   # (the currents, the sea, the light under it)
        m.pause()
        first = moved(5)
        for _ in range(40):
            m.advance(cycles=P.TICK * 20, exact=True)
            if not m.read(g.eat("ffe_attr"), 1)[0]:
                break
            m.key("Enter")
        m.advance(frames=140)
        m.write(g.eat("ffs_t"), struct.pack("<H", 20000)); m.advance(frames=70)
        m.write(g.eat("ffs_state"), struct.pack("<H", 4))
        for _ in range(900):
            m.advance(frames=4)
            if m.read(g.eat("ffe_attr"), 1)[0]:
                break
        again = moved(5)
        on = m.read(g.eat("ffe_attr"), 1)[0]
    finally:
        rig.close()
    return [("attract", first, again, on)]


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("what", nargs="*", default=["lost", "moray", "fish", "flat", "duck", "idle", "breath", "attract"])
    ap.add_argument("--machine", default="os8088_xt_vga_sb_pvga1a")
    ap.add_argument("--shots", action="store_true")
    a = ap.parse_args()
    os.chdir(ROOT)
    with mp.get_context("spawn").Pool(2) as p:
        rs = [p.apply_async(globals()[w], ((a.machine, a.shots),)) for w in a.what]
        got = [q for r in rs for q in r.get()]
    ok, ducks = True, 0
    for q in got:
        if q[0] == "lost":
            _, wait, thrown, last, back = q
            bad = [k for k, t in last.items() if thrown and t > thrown]
            print("a ball lost, the next key %.1f s on, thrown at %s: white till %s, wide-eyed till %s; he is in the view again at %s%s" % (
                wait, thrown and "%.2f" % thrown, *("%.2f" % last[k] if k in last else "-" for k in ("white", "wide-eyed")), back and "%.2f" % back, "   STILL " + ", ".join(bad) if bad else ""))
            ok &= not bad
        elif q[0] == "flat":
            print("a ball goes flat: seen so after %d refreshes and for %d, the round one with it in %d of them; the next one is %sdrawn" % (*q[1:4], "" if q[4] else "NOT "))
            ok &= q[2] > 100 and not q[3] and q[4]
        elif q[0] == "idle":
            print("%s is seen otherwise %d times in seven seconds" % q[1:])
            ok &= q[2] >= 2
        elif q[0] == "attract":
            print("attract's currents, sea and light change %s times in 5 s at the launch, and %s behind a long game" % (q[1], q[2]))
            ok &= bool(q[3]) and all(b * 2 >= a > 0 for a, b in zip(q[1], q[2]))
        elif q[0] == "breath":
            print("the moray's short breaths and blinks: %d were drawn, and %d times he was put back with the paddle" % q[1:])
            ok &= q[1] >= 5 and not q[2]
        elif q[0] == "duck":
            print("down in %.1f s and up in %.1f: his head is under the board in %d views, and his eyes above are in %d of them" % q[1:])
            ok &= not q[4]
            ducks += q[3]
        elif q[0] == "fish":
            print("the shoal is struck %s refreshes after the ball met it, and away after %s" % q[1:])
            ok &= q[1] is not None and q[1] <= 6 and q[2] is not None and q[2] <= 80
        else:
            _, name, twice, there, first = q
            print("%s loses its fin: on the glass twice in %d refreshes; the fin is there at %s ms; its pictures at %s" % (name, twice, there and int(there), {k: int(v) for k, v in sorted(first.items(), key=lambda z: z[1])}))
            ok &= not twice
    ok &= ducks > 20 or "duck" not in a.what
    print("ok" if ok else "FAILED")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
