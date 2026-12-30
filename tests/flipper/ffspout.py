#!/usr/bin/env python3
"""EIGHT WAYS ON A VGA: THE WHALE'S SPOUT (FLIPPER-SPEC 126.11). Throws staged on both sides off the shipped disk (build/eightvga360.img, only read), and what is said of them is read off the
finished picture of every refresh.

    python3 tests/flipper/ffspout.py [--throws 4] [--side both|left|right] [--shift] [--late 0] [--machine os8088_xt_vga_sb_pvga1a] [--shots DIR]
    --throws  how many a side      --shift  a Shift every quarter of a second or so while the column is up      --late  how many late images a throw may have, as it goes up and in the second after

Told:
  the gap     lines with no water between the ball and the column's foot, while the ball is carried. NONE MAY
  the drain   let go, the column is one piece whose foot comes up, and is gone in time
  in parts    refreshes in which the pelican, his eyes, his skin or a gull shows part of one picture and part of another. NONE MAY
  the plate   video memory after it, everybody at rest, against the same throw with no spout drawn, wherever a column can stand: no pixel may differ
  late        images that stood longer than their two refreshes
Exit 1 when one of them fails.
"""
import argparse
import multiprocessing as mp
import os
import random
import struct
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
os.environ.setdefault("OS88_BOOTCACHE", "0")
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tests" / "flipper")]
HZ = 4772727
FINS = {"left": (4, 5, 5, 0x15, 0x37), "right": (0, 8, 2, 10, 10)}        # (which fins are won says which side it throws to: three ways)
WATCH = 1.6                                                             # (seconds after the ball is let go)


def runs(v):
    """[(first, last)] of the true ones of a list."""
    out = []
    for i, q in enumerate(v):
        if q and out and out[-1][1] == i - 1:
            out[-1][1] = i
        elif q:
            out.append([i, i])
    return out


class Look:
    """What a picture has of the water."""

    def __init__(self, G):
        import ffspout as SP
        np, S = G.np, G.S
        self.G, self.np, self.SP = G, np, SP
        way = S.model()[0].ways(140)
        self.ways = {s: [(161, 618)] + [(x / 64, y / 64 / 1.2) for _, x, y, _ in way[S.A[n]]] for s, n in (("left", "FFOP_SPOUTL"), ("right", "FFOP_SPOUTR"))}
        near = [G.a["pal"][S.SC.near(G.a["pal"], *c)] for c in S.WATER]
        self.cols = np.array(near).astype(np.int32) >> 2
        pal = (np.frombuffer(S.ball_palette(), np.uint8).reshape(-1, 3)).astype(np.int32)
        self.skin = np.array([c for c in pal if not (c == self.cols).all(1).any() and c.min() < 60 and c.max() > 12])
        self.mid = {}
        for s, p in self.ways.items():                     # a line: where the column's middle is on it, about
            m = self.mid[s] = np.full(640, -1)
            for (x0, y0), (x1, y1) in zip(p, p[1:]):
                for y in range(int(min(y0, y1)), int(max(y0, y1)) + 1):
                    if 0 <= y + SP.FOOT < 640:
                        m[y + SP.FOOT] = x0 + (x1 - x0) * (y0 - y) / ((y0 - y1) or 1)
        plate, poses = S.picture()
        fin = np.any([q != plate for v in poses.values() for q in v[:3]], 0)
        self.fin = {s: np.array([m[y] > 0 and fin[max(0, y - 2):y + 3, max(0, m[y] - 16):m[y] + 17].any() for y in range(640)]) for s, m in self.mid.items()}      # (lines on which a flipper may be before it)
        self.low = [next(i for i, row in enumerate(reversed(v)) if sum(q != 255 for q in row) > 5) for v in S.ball_pixels("vga")[1]]
        base = (np.frombuffer(G.a["pal"].tobytes(), np.uint8).reshape(-1, 3) >> 2).astype(np.int32)
        self.still = np.where(G.idx[..., None] < 48, base[G.idx], -1)

    def ball(self, at, cam):
        """How many lines the ball is off the module's box for it."""
        np, o = self.np, self.G.o
        x, y0 = 4 * at[0] - 2, at[1] + at[3] // 2 - cam
        a, b = max(0, y0 - 26), min(200, y0 + 27)
        w = (o[a:b, x:x + 24, None] == self.skin[None, None]).all(3).any(2) & (o[a:b, x:x + 24] != self.still[cam + a:cam + b, x:x + 24]).any(2)
        n = np.convolve(w.sum(1), np.ones(13), "same")
        return int(np.argmax(n)) + a - y0 if n.max() > 25 else 0

    def wet(self, side, cam, r=None, least=5, vram=None):
        """[whether the line has water], over the view: some of its three colours that are not the plate's there."""
        np, o = self.np, self.G.o
        w = (o[:, :, None] == self.cols[None, None]).all(3).any(2) & (o != self.still[cam:cam + 200]).any(2)
        if vram is not None:
            w &= np.isin(vram, self.SP.ENTRIES)
        out = []
        for y in range(200):
            x = self.mid[side][cam + y]
            out.append(x > 0 and int(w[y, max(0, int(x) - (r or (22 if cam + y > 500 else 12))):int(x) + (r or (22 if cam + y > 500 else 12)) + 1].sum()) >= least or bool(self.fin[side][cam + y]))
        return out


def stage(s, got, rnd):
    """The ball by the pit's mouth and the whale ready to have it, and the table at rest."""
    import ffo3
    sim, g, m = s.sim, s.g, s.m
    sim.reset(11)
    sim.kept = None
    f = ffo3.shoot(sim, dict(ffo3.CALM, air=sim.K["AIR"], got=got, whale=1), "SPOUT", at=(161, 598 * 1.2))
    s.rig.hold(set())
    s.w("state", 0), s.w("clip", 0), s.w("hold", 0), s.w("got", got), s.w("ball", 1)
    m.write(g.eat("fin_on"), bytes([3 | got << 2])), m.write(g.eat("fin_new"), b"\xff")
    rest(s, 60 + rnd.randrange(20))
    for k, v in f.items():
        if k not in ("loose", "turn", "hint"):
            m.write(g.eat({"waves": "ffs_wave", "wavef": "ffs_wavef"}.get(k, "ffs_" + k)), b"".join(struct.pack("<H", q & 0xFFFF) for q in (v if isinstance(v, list) else [v])))
    s.ball(*f["loose"])


def rest(s, n):
    for _ in range(n):
        s.ball(160 * 256, 560 * 307)
        s.look()


def glass(s, cam=None):
    """Video memory: the table, or the view at line `cam`."""
    np = s.G.np
    at, n = (0, 640) if cam is None else (cam, 200)
    return np.frombuffer(b"".join(bytes(q) for q in s.m.planes(80 * at, 80 * n)), np.uint8).reshape(4, -1).T.reshape(n, 320)


def play(job):
    side, n, shift, machine, shots, spout = job
    import ffscene
    import os88marty as M
    s = ffscene.Stage(machine)
    m, g, G = s.m, s.g, s.G
    L, np, S = Look(G), G.np, G.S
    rnd, out = random.Random(7), []
    try:
        if not spout:
            m.write(g.eat("ffov_spout"), b"\xc3")
        for t in range(n):
            stage(s, FINS[side][t % 5], rnd)
            miss = lambda: g.word(g.eat("ffe_miss"))      # noqa: E731
            for _ in range(400):
                if g.word(g.eat("ffs_state")) == 2:
                    break
                s.look()
            else:
                raise SystemExit("ffspout: throw %d on the %s: no spout" % (t, side))
            r = dict(side=side, away=[], gaps=[], broken=[], parts=[], none=0, looks=0, late=0, after=0, foot=[])
            m0, let, c0, nxt, down = miss(), None, s.c, .15, False
            box = at = now = None
            while let is None or s.c - let < (WATCH + .8 * shift) * HZ:
                if shift and (s.c - c0) / HZ >= nxt:
                    down = not down
                    nxt = (s.c - c0) / HZ + (rnd.uniform(.08, .16) if down else rnd.uniform(.15, .4))
                    s.rig.hold({rnd.choice(["ShiftLeft", "ShiftRight"])} if down else set())
                ball = box
                cam = s.look()
                q = struct.unpack("<4H", m.read(g.vat("ffv_o"), 8))      # (the module's word for the ball: on the picture that is finished next)
                k = g.word(g.vat("ffv_nfr")) - S.A["FFB_BLUR0"]
                at, now = now, q
                box = q[1] + q[3] - (L.low[k] if 0 <= k < 24 else 0)       # the line under its last
                r["looks"] += 1
                state = g.word(g.eat("ffs_state"))
                if state != 2 and let is None:
                    let, r["late"] = s.c, miss() - m0
                    m0 = miss()
                if shots:
                    M.write_png_rgb("%s/spout-%s-%d-%03d.png" % (shots, side, t, r["looks"]), *m.fbuf())
                if cam is None:
                    continue
                if let is None and r["looks"] > 4 and at:
                    if abs(L.ball(at, cam)) > 4:
                        r["away"].append((r["looks"], cam, at[1]))      # (an image that came late: the view has gone on and the ball has not. It is so without a spout)
                        continue
                if not spout:
                    continue
                w = L.wet(side, cam) if let is None else L.wet(side, cam, 9, 9, glass(s, cam))
                w = [w[i] for i in range(200) if cam + i < L.SP.MOUTHY - 2]        # (under that it is foam)
                v = [q and not L.fin[side][cam + i] for i, q in enumerate(w)]
                if let is None:                            # from the ball's lowest line, wherever of the last images' it is on the glass, to the foot
                    if r["looks"] > 4:
                        lo = min(ball - cam, len(w))
                        dry = [cam + i for i in range(max(lo, 0), len(w)) if not w[i]]
                        top = next((cam + i for i, q in enumerate(w) if q), None)
                        r["foot"].append((r["looks"], ball, top, dry[:3], len(dry)))
                        if dry:
                            r["gaps"].append((r["looks"], cam, dry[0], len(dry)))
                else:
                    if s.balls[-1]:                        # (nor is what the ball is over a break)
                        for i in range(max(0, s.balls[-1][1] - cam - 24), min(len(w), s.balls[-1][1] - cam + 25)):
                            w[i] = True
                    k = [q for q in runs(w) if q[1] - q[0] > 2 and any(v[i] for i in range(q[0], q[1] + 1))]
                    if len(k) > 1:
                        r["broken"].append((r["looks"], cam, [(a + cam, b + cam) for a, b in k]))
                    if k and s.c - let > (2.2 if shift else 1.4) * HZ:
                        r["broken"].append((r["looks"], cam, "stands yet"))
            r["after"] = miss() - m0
            s.rig.hold(set())
            for _ in range(200):                           # (till it is played out, and everybody is where he was)
                s.w("state", 0)
                if not m.read(g.eat("ffov_jet"), 1)[0]:
                    break
                rest(s, 1)
            rest(s, 150)
            r["vram"] = glass(s).copy()
            r["loose"] = [struct.unpack_from("<Hhh", z, 10) for z in [m.read(g.vat("ffv_ls") + 16 * i, 16) for i in range(len(G.S.SC.SLOTS) - 2)] if z[8]]
            out.append(r)
    finally:
        s.rig.close()
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--throws", type=int, default=4)
    ap.add_argument("--side", default="both", choices=("both", "left", "right"))
    ap.add_argument("--shift", action="store_true")
    ap.add_argument("--late", type=float, default=0)
    ap.add_argument("--machine", default="os8088_xt_vga_sb_pvga1a")
    ap.add_argument("--shots")
    ap.add_argument("--why", action="store_true")
    a = ap.parse_args()
    sides = ("left", "right") if a.side == "both" else (a.side,)
    jobs = [(s, a.throws, a.shift, a.machine, a.shots if sp else None, sp) for sp in (True, False) for s in sides]
    with mp.Pool(min(len(jobs), 3)) as p:
        rs = p.map(play, jobs, chunksize=1)
    import numpy as np
    import ffscene  # noqa: F401
    import ffspout as SP
    import ffsurf as S
    S.describe()
    way = S.model()[0].ways(140)
    bad = 0
    plate, poses = S.picture()
    boxes = []
    for n, _ in S.FINS:
        y, x = np.nonzero(np.any([v != plate for v in poses[n]], 0))
        boxes.append((y.min(), y.max() + 1, x.min(), x.max() + 1, list(poses[n]) + [plate]))
    if os.environ.get("FF_VRAM"):
        np.save(os.environ["FF_VRAM"], np.array([[q["vram"] for q in v] for v in rs]))
    for i, side in enumerate(sides):
        r, plain = rs[i], rs[i + len(sides)]
        b = SP.band([(161, 618)] + [(x / 64, y / 64 / 1.2) for _, x, y, _ in way[S.A["FFOP_SPOUT" + side[0].upper()]]], side == "right")
        mask = np.zeros((640, 320), bool)
        for y, (x0, x1) in b.items():
            mask[max(0, y - 12):y + 24, max(0, x0 - 8):x1 + 9] = True
        gaps, broken = sum(len(q["gaps"]) for q in r), sum(len(q["broken"]) for q in r)
        off = []
        for q, p in zip(r, plain):
            d = (q["vram"] != p["vram"]) & mask
            for y0, y1, x0, x1, ps in boxes:               # (a flipper may stand otherwise, for the balls went other ways; but in one of its poses, whole)
                if d[y0:y1, x0:x1].any() and any((q["vram"][y0:y1, x0:x1] == v[y0:y1, x0:x1])[mask[y0:y1, x0:x1]].all() for v in ps):
                    d[y0:y1, x0:x1] = False
            for v in (q, p):                               # (who swims is at another place in each)
                for k, x, y in v["loose"]:
                    d[max(0, y - 24):y + 25, max(0, x - 44):x + 45] = False
            off.append(int(d.sum()))
            if off[-1] and a.why:
                y, x = np.argwhere(d).T
                print("     x %d to %d, lines %d to %d" % (x.min(), x.max(), y.min(), y.max()), q["loose"], p["loose"], [(int(u), int(v), int(q["vram"][v, u]), int(p["vram"][v, u])) for u, v in list(zip(x, y))[::max(1, len(x) // 12)]])
        late, after = sum(q["late"] for q in r), sum(q["after"] for q in r)
        n = len(r)
        print("     the ball not where it is meant: %s with, %s without" % ([len(q["away"]) for q in r], [len(q["away"]) for q in plain]))
        fail = gaps or broken or any(off) or late + after > a.late * n
        bad += bool(fail)
        print("%-5s %d throws, %d refreshes: a gap in %d, broken in %d; plate: %s pixels are not as without it; late %d going up and %d after (without it %d and %d)%s" % (
            side, n, sum(q["looks"] for q in r), gaps, broken, off, late, after, sum(q["late"] for q in plain), sum(q["after"] for q in plain), "   FAIL" if fail else ""))
        if a.why:
            for q in r:
                print("    ", q["gaps"][:12], q["broken"][:6], "away", q["away"][:9])
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
